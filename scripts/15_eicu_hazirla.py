"""eICU-CRD (tam veri ya da Demo) kayıtlarını PhysioNet/CinC 2019 biçimine çevirir: yatış başına saatlik .psv + Sepsis-3 etiketi.

Aynı kod hem eICU-CRD Demo (2.0.1, açık erişim) hem tam eICU-CRD (2.0, kimlik doğrulamalı) için çalışır. Modeller yeniden eğitilmez;
bu betik yalnızca veriyi PhysioNet 2019'un 40 değişkenine ve saatlik ızgarasına taşır. Değişken eşleştirme tablosu ESLEME sözlüğündedir
ve <cikti>/esleme.md olarak yazılır.

Izgara: yoğun bakıma kabul = 0. dakika; saat h, [60h, 60h + 60) dakika. Bir saatteki birden çok ölçümün ORTALAMASI alınır (parça parça
okunabilmesi için; PhysioNet 2019 her değişken için saatlik tek değer verir). En çok 336 saat (14 gün). ICULOS = h + 1.

Kohort: yaş >= 18; hastane yatışındaki ilk yoğun bakım yatışı (unitvisitnumber = 1); yoğun bakımda en az 8 saat.

Sepsis-3 etiketi (Reyna vd., 2020'deki tanıma yakın; eICU'ya uyarlama bu çalışmanındır):
  şüpheli enfeksiyon : kültür (microLab ya da treatment 'cultures') + antibiyotik (medication adı ya da treatment 'antibacterials');
                       antibiyotik kültürden sonraki 72 sa içinde -> t_şüphe = kültür zamanı; kültür antibiyotikten sonraki 24 sa içinde
                       -> t_şüphe = antibiyotik zamanı; en erken aday alınır.
  organ yetmezliği    : saatlik SOFA (solunum PaO2/FiO2, trombosit, bilirubin, MAP + vazopresör, GCS, kreatinin; idrar çıkışı yok).
                       Laboratuvar değerleri 24 sa ileri taşınır; ilk 6 saatte ölçülen ilk değer kabul saatine geri taşınır (kabulde
                       laboratuvarlar gelmeden SOFA'nın yapay olarak sıçramasını önlemek için). Eksik bileşen 0 puan.
  t_SOFA              : [t_şüphe − 48, t_şüphe + 24] penceresinde, pencerenin ilk saatindeki SOFA'ya göre >= 2 artışın ilk saati.
  t_sepsis            = min(t_şüphe, t_SOFA);  SepsisLabel = 1  (h >= t_sepsis − 6).
  t_sepsis < 4 sa olan yatışlar (yoğun bakıma sepsisle gelen) dışlanır.

Kullanım:  python scripts/15_eicu_hazirla.py --eicu <csv.gz klasörü> --cikti <klasör> [--en-cok-yatis N]
Çıktı:     <cikti>/psv/p<patientunitstayid>.psv, kohort.csv, esleme.md, ozet.md
           --ek-etiket ile ayrıca etiketler.csv (30 Aralık 2026; psv, kohort.csv ve eski etiket DEĞİŞMEZ)

İkinci etiket (Moor vd., 2023, eClinicalMedicine; kural yazarların açık kodundan: BorgwardtLab/multicenter-sepsis, eICU için
susp_inf(abx_min_count = 2, positive_cultures = TRUE, si_mode = "or"), ricu abx_count_win = 24 sa):
  şüpheli enfeksiyon : 24 saat içinde en az 2 antibiyotik kaydı (medication + infusionDrug) YA DA üremesi olan kültür (microLab)
  Bu çalışmanın uyarlaması: SOFA hesabı, pencere ve t_sepsis = min(t_şüphe, t_SOFA) eski etiketle aynı; SOFA artışı pencerede o ana
  kadarki en düşük değere göre; bütün şüphe olayları denenir (src/sepsis/data/eicu_etiket.py).
  t_sepsis_siki: 30 Aralık'taki ilk, yanlış uygulama (en az 2 AYRI SAAT, pencerenin ilk saatine göre artış); yalnızca kayıt için tutulur.
--etiket moor: psv'deki SepsisLabel, kohort dışlaması ve kohort.csv ikinci etikete göre yazılır (varsayılan: eski).
"""
import argparse, glob, os, re
import numpy as np, pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--eicu", required=True); ap.add_argument("--cikti", required=True)
ap.add_argument("--en-cok-saat", type=int, default=336); ap.add_argument("--en-az-saat", type=int, default=8)
ap.add_argument("--parca", type=int, default=5_000_000, help="büyük tablolar bu kadar satırlık parçalarla okunur")
ap.add_argument("--en-cok-yatis", type=int, default=None, help="deneme için: yalnızca ilk N yatış")
ap.add_argument("--kova", type=int, default=16, help="ara sonuçlar bu kadar yatış kovasına bölünür (tam eICU'da bellek için)")
ap.add_argument("--ek-etiket", action="store_true", help="Moor vd. (2023) kuralıyla ikinci etiket: etiketler.csv")
ap.add_argument("--etiket", choices=["eski", "moor"], default="eski")
args = ap.parse_args()
if args.etiket == "moor": args.ek_etiket = True
if args.ek_etiket: from sepsis.data.eicu_etiket import coklu_antibiyotik, sepsis_ani

OLCULEN = ['HR', 'O2Sat', 'Temp', 'SBP', 'MAP', 'DBP', 'Resp', 'EtCO2', 'BaseExcess', 'HCO3', 'FiO2', 'pH', 'PaCO2', 'SaO2', 'AST',
           'BUN', 'Alkalinephos', 'Calcium', 'Chloride', 'Creatinine', 'Bilirubin_direct', 'Glucose', 'Lactate', 'Magnesium',
           'Phosphate', 'Potassium', 'Bilirubin_total', 'TroponinI', 'Hct', 'Hgb', 'PTT', 'WBC', 'Fibrinogen', 'Platelets']
SUTUNLAR = OLCULEN + ["Age", "Gender", "Unit1", "Unit2", "HospAdmTime", "ICULOS", "SepsisLabel"]
YARDIMCI = ["_PaO2", "_GCS", "_VAZO2", "_VAZO3"]       # yalnızca SOFA için (psv'ye yazılmaz)

# ---- değişken eşleştirme: (tablo, sütun ya da ad) -> PhysioNet değişkeni ----
VP = {"heartrate": "HR", "sao2": "O2Sat", "temperature": "Temp", "systemicsystolic": "SBP", "systemicmean": "MAP",
      "systemicdiastolic": "DBP", "respiration": "Resp", "etco2": "EtCO2"}
VA = {"noninvasivesystolic": "SBP", "noninvasivemean": "MAP", "noninvasivediastolic": "DBP"}
NC = {"Heart Rate": "HR", "Respiratory Rate": "Resp", "O2 Saturation": "O2Sat", "Temperature (C)": "Temp",
      "Non-Invasive BP Systolic": "SBP", "Non-Invasive BP Mean": "MAP", "Non-Invasive BP Diastolic": "DBP",
      "Invasive BP Systolic": "SBP", "Invasive BP Mean": "MAP", "Invasive BP Diastolic": "DBP", "GCS Total": "_GCS"}
RC = {"FiO2": "FiO2", "FIO2 (%)": "FiO2", "SaO2": "SaO2"}
LAB = {"Base Excess": "BaseExcess", "bicarbonate": "HCO3", "HCO3": "HCO3", "FiO2": "FiO2", "pH": "pH", "paCO2": "PaCO2",
       "O2 Sat (%)": "SaO2", "AST (SGOT)": "AST", "BUN": "BUN", "alkaline phos.": "Alkalinephos", "calcium": "Calcium",
       "chloride": "Chloride", "creatinine": "Creatinine", "direct bilirubin": "Bilirubin_direct", "glucose": "Glucose",
       "lactate": "Lactate", "magnesium": "Magnesium", "phosphate": "Phosphate", "potassium": "Potassium",
       "total bilirubin": "Bilirubin_total", "troponin - I": "TroponinI", "Hct": "Hct", "Hgb": "Hgb", "PTT": "PTT",
       "WBC x 1000": "WBC", "fibrinogen": "Fibrinogen", "platelets x 1000": "Platelets", "paO2": "_PaO2"}
VAZO3 = re.compile(r"norepinephrine|levophed|epinephrine|adrenalin|phenylephrine|neosynephrine|vasopressin", re.I)
VAZO2 = re.compile(r"dopamine|dobutamine", re.I)
ANTIBIYOTIK = re.compile(
    r"cillin|cef|ceph|penem|vancomycin|zosyn|unasyn|rocephin|ancef|maxipime|merrem|primaxin|invanz|levaquin|levofloxacin|"
    r"ciprofloxacin|cipro\b|moxifloxacin|avelox|azithromycin|zithromax|clindamycin|cleocin|metronidazole|flagyl|doxycycline|"
    r"linezolid|zyvox|daptomycin|cubicin|gentamicin|tobramycin|amikacin|aztreonam|azactam|bactrim|sulfamethoxazole|"
    r"trimethoprim|nitrofurantoin|macrobid|rifampin|tigecycline|tygacil|colistin|polymyxin|erythromycin|minocycline|"
    r"fosfomycin|ceftaroline|teflaro", re.I)

ESLEME_MD = [("HR", "vitalPeriodic.heartrate; nurseCharting 'Heart Rate'", "/dk"),
             ("O2Sat", "vitalPeriodic.sao2 (nabız oksimetresi); nurseCharting 'O2 Saturation'", "%"),
             ("Temp", "vitalPeriodic.temperature; nurseCharting 'Temperature (C)' (> 50 olan değerler °F kabul edilip °C'ye çevrilir)", "°C"),
             ("SBP / MAP / DBP", "vitalPeriodic.systemic*(invaziv); vitalAperiodic.noninvasive*; nurseCharting Invasive/Non-Invasive BP", "mmHg"),
             ("Resp", "vitalPeriodic.respiration; nurseCharting 'Respiratory Rate'", "/dk"),
             ("EtCO2", "vitalPeriodic.etco2", "mmHg"),
             ("BaseExcess", "lab 'Base Excess'", "mEq/L"), ("HCO3", "lab 'bicarbonate' ve 'HCO3'", "mmol/L"),
             ("FiO2", "lab 'FiO2'; respiratoryCharting 'FiO2', 'FIO2 (%)' (yüzde; uyum adımında kesre çevrilir)", "%"),
             ("pH", "lab 'pH'", "—"), ("PaCO2", "lab 'paCO2'", "mmHg"),
             ("SaO2", "lab 'O2 Sat (%)'; respiratoryCharting 'SaO2'", "%"),
             ("AST", "lab 'AST (SGOT)'", "U/L"), ("BUN", "lab 'BUN'", "mg/dL"), ("Alkalinephos", "lab 'alkaline phos.'", "U/L"),
             ("Calcium", "lab 'calcium' (total; 'ionized calcium' alınmaz)", "mg/dL"), ("Chloride", "lab 'chloride'", "mmol/L"),
             ("Creatinine", "lab 'creatinine'", "mg/dL"), ("Bilirubin_direct", "lab 'direct bilirubin'", "mg/dL"),
             ("Glucose", "lab 'glucose' (serum; 'bedside glucose' alınmaz)", "mg/dL"), ("Lactate", "lab 'lactate'", "mmol/L"),
             ("Magnesium", "lab 'magnesium'", "mg/dL"), ("Phosphate", "lab 'phosphate'", "mg/dL"), ("Potassium", "lab 'potassium'", "mmol/L"),
             ("Bilirubin_total", "lab 'total bilirubin'", "mg/dL"), ("TroponinI", "lab 'troponin - I' (uyum adımında çıkarılır)", "ng/mL"),
             ("Hct", "lab 'Hct'", "%"), ("Hgb", "lab 'Hgb'", "g/dL"), ("PTT", "lab 'PTT'", "sn"), ("WBC", "lab 'WBC x 1000'", "10³/µL"),
             ("Fibrinogen", "lab 'fibrinogen'", "mg/dL"), ("Platelets", "lab 'platelets x 1000'", "10³/µL"),
             ("Age", "patient.age ('> 89' -> 90; uyum adımında 89'a kırpılır)", "yıl"), ("Gender", "patient.gender (Male 1, Female 0, diğer eksik)", "—"),
             ("Unit1 / Unit2", "patient.unittype: MICU -> Unit1 = 1; SICU, CSICU, CTICU -> Unit2 = 1; diğer türler (Med-Surg, Cardiac, CCU-CTICU, Neuro) eksik", "—"),
             ("HospAdmTime", "patient.hospitaladmitoffset / 60", "sa"), ("ICULOS", "yoğun bakım saati + 1", "sa")]


def oku(ad, sutunlar, parca=None):
    yol = [p for p in glob.glob(os.path.join(args.eicu, "*")) if os.path.basename(p).lower().startswith(ad.lower() + ".csv")]
    if not yol: raise FileNotFoundError(f"{ad}.csv(.gz) bulunamadı: {args.eicu}")
    return pd.read_csv(yol[0], usecols=sutunlar, chunksize=parca, low_memory=False)


# ---- 1) kohort ----
P = oku("patient", ["patientunitstayid", "uniquepid", "hospitalid", "gender", "age", "unittype", "hospitaladmitoffset",
                    "unitdischargeoffset", "unitvisitnumber"])
P["yas"] = pd.to_numeric(P.age.replace({"> 89": "90"}), errors="coerce")
adim = [("eICU yatışı", len(P))]
P = P[P.yas >= 18]; adim.append(("yaş >= 18", len(P)))
P = P[P.unitvisitnumber == 1]; adim.append(("hastane yatışındaki ilk yoğun bakım yatışı", len(P)))
P = P[P.unitdischargeoffset >= 60 * args.en_az_saat]; adim.append((f"yoğun bakımda >= {args.en_az_saat} sa", len(P)))
P = P.sort_values("patientunitstayid")
if args.en_cok_yatis: P = P.head(args.en_cok_yatis)
P["L"] = np.minimum(np.ceil(P.unitdischargeoffset / 60).astype(int), args.en_cok_saat)
YATIS = set(P.patientunitstayid); print(f"kohort: {len(P)} yatış", flush=True)

# ---- 2) saatlik ortalamalar (parça parça; toplam ve sayı diske, yatış kovalarına bölünerek yazılır -> bellek sınırlı) ----
import shutil
ARA = os.path.join(args.cikti, "_ara"); shutil.rmtree(ARA, ignore_errors=True)
for k in range(args.kova): os.makedirs(f"{ARA}/k{k}")
tampon, sayac_parca = [], [0]
def ekle(df, stay, ofset, deger, degisken):
    d = pd.DataFrame({"s": df[stay].to_numpy(), "h": np.floor_divide(pd.to_numeric(df[ofset], errors="coerce"), 60),
                      "v": degisken, "x": pd.to_numeric(df[deger], errors="coerce")})
    d = d[d.s.isin(YATIS) & (d.h >= 0) & (d.h < args.en_cok_saat) & d.x.notna()]
    if degisken == "Temp": d["x"] = d.x.where(d.x <= 50, (d.x - 32) / 1.8)          # birim denetimi: bazı kayıtlar °F
    if len(d): tampon.append(d.groupby(["s", "h", "v"]).x.agg(["sum", "count"]).reset_index())

def birlestir():
    global tampon
    if not tampon: return
    t = pd.concat(tampon, ignore_index=True); tampon = []
    for k, g in t.groupby(t.s % args.kova): g.to_pickle(f"{ARA}/k{k}/{sayac_parca[0]}.pkl")
    sayac_parca[0] += 1

for ch in oku("vitalPeriodic", ["patientunitstayid", "observationoffset"] + list(VP), args.parca):
    for c, v in VP.items(): ekle(ch, "patientunitstayid", "observationoffset", c, v)
    birlestir(); print("  vitalPeriodic parça", flush=True)
for ch in oku("vitalAperiodic", ["patientunitstayid", "observationoffset"] + list(VA), args.parca):
    for c, v in VA.items(): ekle(ch, "patientunitstayid", "observationoffset", c, v)
    birlestir()
for ch in oku("nurseCharting", ["patientunitstayid", "nursingchartoffset", "nursingchartcelltypevalname", "nursingchartvalue"], args.parca):
    ch = ch[ch.nursingchartcelltypevalname.isin(NC)]
    for ad, g in ch.groupby("nursingchartcelltypevalname"): ekle(g, "patientunitstayid", "nursingchartoffset", "nursingchartvalue", NC[ad])
    birlestir(); print("  nurseCharting parça", flush=True)
for ch in oku("respiratoryCharting", ["patientunitstayid", "respchartoffset", "respchartvaluelabel", "respchartvalue"], args.parca):
    ch = ch[ch.respchartvaluelabel.isin(RC)].copy()
    ch["respchartvalue"] = ch.respchartvalue.astype(str).str.replace("%", "", regex=False)
    for ad, g in ch.groupby("respchartvaluelabel"): ekle(g, "patientunitstayid", "respchartoffset", "respchartvalue", RC[ad])
    birlestir()
for ch in oku("lab", ["patientunitstayid", "labresultoffset", "labname", "labresult"], args.parca):
    ch = ch[ch.labname.isin(LAB)]
    for ad, g in ch.groupby("labname"): ekle(g, "patientunitstayid", "labresultoffset", "labresult", LAB[ad])
    birlestir(); print("  lab parça", flush=True)
for ch in oku("infusionDrug", ["patientunitstayid", "infusionoffset", "drugname", "drugrate"], args.parca):
    ch = ch.copy(); ch["oran"] = pd.to_numeric(ch.drugrate, errors="coerce")
    ch = ch[ch.oran > 0]
    for rgx, v in ((VAZO3, "_VAZO3"), (VAZO2, "_VAZO2")):
        g = ch[ch.drugname.astype(str).str.contains(rgx)].assign(bir=1.0)
        if len(g): ekle(g, "patientunitstayid", "infusionoffset", "bir", v)
    birlestir()

# ---- 3) enfeksiyon şüphesi olayları (dakika) ----
kultur, abx, ureyen, uyg = [], [], [], []                                  # ureyen, uyg: yalnızca ikinci etiket için
try:
    m = oku("microLab", ["patientunitstayid", "culturetakenoffset", "organism"])
    kultur.append(m[["patientunitstayid", "culturetakenoffset"]].rename(columns={"culturetakenoffset": "t"}))
    ureyen.append(m.loc[m.organism.notna() & (m.organism.astype(str).str.strip().str.lower() != "no growth"),
                        ["patientunitstayid", "culturetakenoffset"]].rename(columns={"culturetakenoffset": "t"}))
except FileNotFoundError: pass
for ch in oku("treatment", ["patientunitstayid", "treatmentoffset", "treatmentstring"], args.parca):
    ts = ch.treatmentstring.astype(str).str.lower()
    kultur.append(ch.loc[ts.str.contains(r"\|cultures"), ["patientunitstayid", "treatmentoffset"]].rename(columns={"treatmentoffset": "t"}))
    abx.append(ch.loc[ts.str.contains("antibacterials"), ["patientunitstayid", "treatmentoffset"]].rename(columns={"treatmentoffset": "t"}))
for ch in oku("medication", ["patientunitstayid", "drugstartoffset", "drugname", "drugordercancelled"], args.parca):
    ch = ch[(ch.drugordercancelled.astype(str).str.lower() != "yes") & ch.drugname.astype(str).str.contains(ANTIBIYOTIK)]
    abx.append(ch[["patientunitstayid", "drugstartoffset"]].rename(columns={"drugstartoffset": "t"})); uyg.append(abx[-1])
if args.ek_etiket:
    for ch in oku("infusionDrug", ["patientunitstayid", "infusionoffset", "drugname"], args.parca):
        uyg.append(ch.loc[ch.drugname.astype(str).str.contains(ANTIBIYOTIK), ["patientunitstayid", "infusionoffset"]].rename(columns={"infusionoffset": "t"}))
K = pd.concat(kultur); K = K[K.patientunitstayid.isin(YATIS)].groupby("patientunitstayid").t.apply(lambda s: np.sort(s.dropna().to_numpy() / 60))
A = pd.concat(abx); A = A[A.patientunitstayid.isin(YATIS)].groupby("patientunitstayid").t.apply(lambda s: np.sort(s.dropna().to_numpy() / 60))


def saatler(l):
    """yatış -> kayıt saatleri (sıralı, tekrarlı)"""
    t = pd.concat(l) if l else pd.DataFrame({"patientunitstayid": [], "t": []})
    t = t[t.patientunitstayid.isin(YATIS) & t.t.notna()]
    return t.assign(t=np.floor(t.t / 60)).groupby("patientunitstayid").t.apply(lambda s: np.sort(s.to_numpy())).to_dict()
UY, UR = (saatler(uyg), saatler(ureyen)) if args.ek_etiket else ({}, {})
BOS = np.array([])


def t_suphe(k, a):
    aday = [tc for tc in k if ((a >= tc) & (a <= tc + 72)).any()] + [ta for ta in a if ((k >= ta) & (k <= ta + 24)).any()]
    return min(aday) if aday else None


def puan(x, sinirlar, artan=True):
    """sinirlar: 1..4 puanın eşikleri. artan=True: değer büyüdükçe puan artar."""
    p = np.zeros(len(x))
    for i, s in enumerate(sinirlar, 1):
        p = np.where((x >= s) if artan else (x < s), i, p)
    return np.where(np.isnan(x), 0, p)


def sofa(D):
    lab = D[["_PaO2", "FiO2", "Platelets", "Bilirubin_total", "Creatinine", "_GCS", "MAP"]].copy()
    ilk = lab.iloc[:6].bfill().iloc[0]                                   # ilk 6 saatin ilk değeri kabul saatine
    lab.iloc[0] = lab.iloc[0].fillna(ilk)
    lab = lab.ffill(limit=24)
    fio2 = lab.FiO2.where(lab.FiO2 <= 1, lab.FiO2 / 100).where(lambda f: (f >= 0.21) & (f <= 1))
    pf = (lab._PaO2 / fio2).to_numpy()
    s = puan(-pf, [-400, -300, -200, -100])                               # < 400:1, < 300:2, < 200:3, < 100:4
    s += puan(-lab.Platelets.to_numpy(), [-150, -100, -50, -20])
    s += puan(lab.Bilirubin_total.to_numpy(), [1.2, 2.0, 6.0, 12.0])
    s += puan(lab.Creatinine.to_numpy(), [1.2, 2.0, 3.5, 5.0])
    gcs = lab._GCS.to_numpy(); s += np.where(np.isnan(gcs), 0, np.select([gcs < 6, gcs < 10, gcs < 13, gcs < 15], [4, 3, 2, 1], 0))
    kv = np.where(lab.MAP.to_numpy() < 70, 1, 0)
    kv = np.maximum(kv, np.where(D._VAZO2.ffill(limit=1).fillna(0).to_numpy() > 0, 2, 0))
    kv = np.maximum(kv, np.where(D._VAZO3.ffill(limit=1).fillna(0).to_numpy() > 0, 3, 0))
    return s + kv


# ---- 4) yatış başına dosya (kova kova) ----
os.makedirs(f"{args.cikti}/psv", exist_ok=True)
sayac = {"sepsisli": 0, "sepsissiz": 0, "kabulde_sepsis_dislandi": 0}; kayit = []; ek = []; olcum = dict.fromkeys(OLCULEN, 0)
for k in range(args.kova):
    pk = glob.glob(f"{ARA}/k{k}/*.pkl")
    if pk:
        t = pd.concat([pd.read_pickle(f) for f in pk], ignore_index=True).groupby(["s", "h", "v"])[["sum", "count"]].sum()
        S = (t["sum"] / t["count"]).unstack("v")
    else:
        S = pd.DataFrame(index=pd.MultiIndex.from_tuples([], names=["s", "h"]))
    stays_k = set(S.index.get_level_values(0))
    for r in P[P.patientunitstayid % args.kova == k].itertuples():
        L = int(r.L); idx = pd.RangeIndex(L)
        D = (S.loc[r.patientunitstayid] if r.patientunitstayid in stays_k else pd.DataFrame()).reindex(idx)
        for c in OLCULEN + YARDIMCI:
            if c not in D: D[c] = np.nan
        ts = t_suphe(K.get(r.patientunitstayid, np.array([])), A.get(r.patientunitstayid, np.array([])))
        t_sep = None
        if ts is not None:
            sf = sofa(D); a0, a1 = int(max(0, np.floor(ts - 48))), int(min(L - 1, np.floor(ts + 24)))
            if a0 <= a1:
                art = np.flatnonzero(sf[a0:a1 + 1] - sf[a0] >= 2)
                if len(art): t_sep = min(ts, a0 + art[0])
        if args.ek_etiket:
            i = r.patientunitstayid; a, ur = UY.get(i, BOS), np.unique(UR.get(i, BOS)); cok = coklu_antibiyotik(a)
            au = np.unique(a); siki = au[:-1][np.diff(au) <= 24] if len(au) > 1 else BOS
            olay = np.unique(np.concatenate([cok, ur])); sf2 = sofa(D) if len(olay) else np.zeros(L)
            t_yeni = sepsis_ani(sf2, olay)
            ek.append(dict(patientunitstayid=i, uniquepid=r.uniquepid, hospitalid=r.hospitalid, saat=L,
                           kultur_var=int(len(K.get(i, BOS)) > 0), ureme_var=int(len(ur) > 0), abx_var=int(len(A.get(i, BOS)) > 0),
                           abx_coklu=int(len(cok) > 0), t_sepsis_eski=t_sep, t_sepsis_yeni=t_yeni,
                           t_sepsis_siki=sepsis_ani(sf2, np.unique(np.concatenate([siki, ur])), taban="ilk")))
            if args.etiket == "moor": t_sep, ts = t_yeni, (olay.min() if len(olay) else None)
        if t_sep is not None and t_sep < 4:
            sayac["kabulde_sepsis_dislandi"] += 1; continue
        y = np.zeros(L, int)
        if t_sep is not None: y[max(0, int(np.floor(t_sep)) - 6):] = 1
        sayac["sepsisli" if y.any() else "sepsissiz"] += 1
        O = D[OLCULEN].copy()
        for c in OLCULEN: olcum[c] += int(O[c].notna().sum())
        O["Age"] = r.yas; O["Gender"] = {"Male": 1, "Female": 0}.get(r.gender, np.nan)
        O["Unit1"] = 1.0 if r.unittype == "MICU" else (0.0 if r.unittype in ("SICU", "CSICU", "CTICU") else np.nan)
        O["Unit2"] = 1.0 if r.unittype in ("SICU", "CSICU", "CTICU") else (0.0 if r.unittype == "MICU" else np.nan)
        O["HospAdmTime"] = r.hospitaladmitoffset / 60; O["ICULOS"] = np.arange(1, L + 1); O["SepsisLabel"] = y
        O[SUTUNLAR].to_csv(f"{args.cikti}/psv/p{r.patientunitstayid}.psv", sep="|", index=False, float_format="%.4g")
        kayit.append(dict(patientunitstayid=r.patientunitstayid, uniquepid=r.uniquepid, hospitalid=r.hospitalid, saat=L,
                          sepsis=int(y.any()), sepsis_saat=int(y.sum()), t_suphe=ts, t_sepsis=t_sep))
    print(f"  kova {k + 1}/{args.kova}", flush=True)
shutil.rmtree(ARA, ignore_errors=True)
pd.DataFrame(kayit).to_csv(f"{args.cikti}/kohort.csv", index=False)
if args.ek_etiket: pd.DataFrame(ek).sort_values("patientunitstayid").to_csv(f"{args.cikti}/etiketler.csv", index=False)

KH = pd.DataFrame(kayit)
md = ["# eICU → PhysioNet 2019 dönüşümü", "", "## Kohort", "", "| Adım | Yatış |", "|---|---|"] + [f"| {a} | {n} |" for a, n in adim] + [
      f"| yoğun bakıma sepsisle gelen (t_sepsis < 4 sa) dışlandı | −{sayac['kabulde_sepsis_dislandi']} |",
      f"| **son kohort** | **{len(KH)}** |", "",
      f"Sepsisli yatış: **{sayac['sepsisli']}** (%{100 * sayac['sepsisli'] / max(1, len(KH)):.1f}); sepsissiz: {sayac['sepsissiz']}; "
      f"hasta (uniquepid): {KH.uniquepid.nunique()}; hastane: {KH.hospitalid.nunique()}; toplam saat: {KH.saat.sum()}; "
      f"sepsisli saat oranı: %{100 * KH.sepsis_saat.sum() / max(1, KH.saat.sum()):.2f}.",
      "", "Kültür kaydı olan yatış: " f"{K.size}; antibiyotik kaydı olan yatış: {A.size}; enfeksiyon şüphesi olan yatış: {KH.t_suphe.notna().sum()}."]
open(f"{args.cikti}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
olc = {c: olcum[c] / max(1, KH.saat.sum()) for c in OLCULEN}
es = ["# Değişken eşleştirme tablosu: eICU-CRD → PhysioNet/CinC 2019", "",
      "Saatlik ortalama; yoğun bakıma kabul = 0. dakika. Karşılığı olmayan değişken yok; idrar çıkışı SOFA'da kullanılmadı. "
      "Ölçüm oranı: değişkenin ölçüldüğü saatlerin bütün saatlere oranı (son kohort).", "",
      "| PhysioNet 2019 | eICU kaynağı | Birim | Ölçüm oranı |", "|---|---|---|---|"]
for ad, kaynak, birim in ESLEME_MD:
    oran = " / ".join(f"{olc[a]:.3f}" for a in ad.split(" / ") if a in olc) or "—"
    es.append(f"| {ad} | {kaynak} | {birim} | {oran} |")
open(f"{args.cikti}/esleme.md", "w", encoding="utf-8").write("\n".join(es) + "\n")
print("\n".join(md)); print(f"Çıktılar: {args.cikti}")
