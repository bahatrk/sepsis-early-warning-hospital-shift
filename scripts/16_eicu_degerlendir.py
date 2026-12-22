"""Dış doğrulama: v2 ve en güçlü temel yöntem (gbm) eICU'da YENİDEN EĞİTİLMEDEN çalıştırılır (scripts/15_eicu_hazirla.py çıktısı).

Ağırlıklar ve ön işleme parametreleri web paketinden (artifacts_web/<A_B|B_A>/, commit 9ad83b5) okunur; A'da ve B'de eğitilmiş modeller
ayrı ayrı raporlanır. Ön işleme: aynı uyum kuralları (sepsis.data.uyum) + kaynak eğitim kümesinden öğrenilmiş aynı normalizasyon.

eICU hastaları (uniquepid) tohumla ikiye ayrılır: etiketsiz uyarlama kümesi (varsayılan %30; yalnızca skorları kullanılır, etiketi okunmaz)
ve test kümesi (%70; bütün metrikler burada). Eşikler:
  dogrulama  : modelin kendi kaynak doğrulama kümesinden seçilmiş eşiği (meta.json; eICU'ya bakılmadan)    -> birincil analiz
  uyarlanmis : v2'nin tanımındaki kural, eICU'nun etiketsiz uyarlama skorlarının %95 yüzdeliği (%5 bütçe)
  butce_b    : iki model için de eICU'nun etiketsiz uyarlama skorlarının (1 − b) yüzdeliği (b = %2, %5, %10)
Çakışma kontrolü (--physionet verilirse): eICU ile PhysioNet 2019 kayıtlarında ortak 6 saatlik ham hayati bulgu penceresi (MD5) aranır.

Kullanım:  python scripts/16_eicu_degerlendir.py --eicu-psv <15 çıktısı> --cikti <klasör> [--web artifacts_web]
                [--haric <yatış listesi.csv>] [--physionet <ham PhysioNet klasörü>] [--B 1000]
Çıktı:     <cikti>/ozet.md, ozet.json, skorlar.npz, cakisma.md
"""
import argparse, glob, hashlib, json, os
import numpy as np, pandas as pd
from sepsis.api.modeller import WebModel
from sepsis.data.loader import read_patient, find_patient_files
from sepsis.data.preprocess import load_params, transform
from sepsis.evaluation import hasta as H

ap = argparse.ArgumentParser()
ap.add_argument("--eicu-psv", required=True); ap.add_argument("--cikti", required=True); ap.add_argument("--web", default="artifacts_web")
ap.add_argument("--modeller", nargs="+", default=["v2", "gbm"]); ap.add_argument("--yonler", nargs="+", default=["A_B", "B_A"])
ap.add_argument("--haric", default=None, help="dışlanacak yatışlar (csv; patientunitstayid, varsa uniquepid), örn. Demo'nun patient.csv.gz dosyası")
ap.add_argument("--adaptasyon-orani", type=float, default=0.3); ap.add_argument("--butceler", type=float, nargs="+", default=[0.02, 0.05, 0.10])
ap.add_argument("--B", type=int, default=1000); ap.add_argument("--tohum", type=int, default=0); ap.add_argument("--pencere", type=float, default=12.0)
ap.add_argument("--physionet", default=None, help="ham PhysioNet 2019 klasörü (çakışma kontrolü için)")
args = ap.parse_args()
os.makedirs(args.cikti, exist_ok=True)

K = pd.read_csv(os.path.join(args.eicu_psv, "kohort.csv")).sort_values("patientunitstayid").reset_index(drop=True)
haric = set()
if args.haric:
    hr = pd.read_csv(args.haric, compression="infer"); haric = set(hr.patientunitstayid)
    hp = set(hr.uniquepid) if "uniquepid" in hr else set()                       # aynı hastanın diğer yatışları da dışlanır
    K = K[~K.patientunitstayid.isin(haric) & ~K.uniquepid.isin(hp)].reset_index(drop=True)
if K.empty: raise SystemExit("Dışlamadan sonra değerlendirilecek yatış kalmadı.")
rng = np.random.default_rng(args.tohum)
hastalar = np.array(sorted(K.uniquepid.unique())); rng.shuffle(hastalar)
adapt_h = set(hastalar[: int(round(args.adaptasyon_orani * len(hastalar)))])
K["kume"] = np.where(K.uniquepid.isin(adapt_h), "adaptasyon", "test")
print(f"eICU: {len(K)} yatış ({K.uniquepid.nunique()} hasta); uyarlama {int((K.kume == 'adaptasyon').sum())}, test {int((K.kume == 'test').sum())}"
      + (f"; {len(haric)} yatış dışlandı" if haric else ""), flush=True)

dosya = lambda i: os.path.join(args.eicu_psv, "psv", f"p{i}.psv")
V = ["HR", "O2Sat", "SBP", "MAP", "DBP", "Resp"]                                   # çakışma kontrolü imzası


def imzalar(df):
    """6 saatlik ham hayati bulgu pencereleri (en az 4 değişkeni ölçülmüş saatler), MD5."""
    x = df[V].round(0).to_numpy(); ok = np.isfinite(x).sum(1) >= 4; out = set()
    for t in range(len(x) - 5):
        if ok[t:t + 6].all(): out.add(hashlib.md5(np.nan_to_num(x[t:t + 6], nan=-1).astype(np.int32).tobytes()).digest()[:12])
    return out
tam_imza = lambda df: hashlib.md5(df[V].round(0).to_csv(index=False).encode()).hexdigest()


# ---- 1) skorlar: yatışlar tek tek okunur, LightGBM tahmini toplu yapılır (tam eICU'da bellek ve süre için) ----
from sepsis.models.gbm import build_features
yonler = {}
for yon in args.yonler:
    d = os.path.join(args.web, yon); names = json.load(open(os.path.join(d, "ozellikler.json"), encoding="utf-8"))
    yonler[yon] = (load_params(os.path.join(d, "parametreler.json")), names, {ad: WebModel(os.path.join(d, ad), names) for ad in args.modeller})
toplanan = {(yon, k): {"y": [], "pid": [], **{ad: [] for ad in args.modeller}} for yon in args.yonler for k in ("adaptasyon", "test")}
E, E_tam = {}, {}
sira = {"adaptasyon": 0, "test": 0}


def tahmin_et(yon, kume, tampon):
    params, names, ms = yonler[yon]
    for ad, m in ms.items():
        if m.tur == "lgbm":
            F = np.vstack([build_features(X, np.arange(len(X)), names, davranis=bool(m.meta.get("davranis", False)))[0] for X in tampon])
            toplanan[(yon, kume)][ad].append(m.m.predict(F, num_iteration=m.meta.get("en_iyi_tur")))
        else:
            toplanan[(yon, kume)][ad].append(np.concatenate([m.risk(X) for X in tampon]))


for kume in ("adaptasyon", "test"):
    ids = K.loc[K.kume == kume, "patientunitstayid"].tolist(); tampon = {yon: [] for yon in args.yonler}
    for j, i in enumerate(ids):
        df = read_patient(dosya(i), uyum=True)                                     # aynı uyum kuralları
        if args.physionet:
            for h in imzalar(df): E.setdefault(h, i)
            E_tam[tam_imza(df)] = i
        for yon in args.yonler:
            toplanan[(yon, kume)]["y"].append(df.SepsisLabel.to_numpy(np.int8)); toplanan[(yon, kume)]["pid"].append(np.full(len(df), j))
            tampon[yon].append(transform(df, yonler[yon][0]))
            if len(tampon[yon]) == 2000 or j == len(ids) - 1:
                tahmin_et(yon, kume, tampon[yon]); tampon[yon] = []
        if (j + 1) % 20000 == 0: print(f"  {kume}: {j + 1}/{len(ids)}", flush=True)
skor = {}
for (yon, kume), dct in toplanan.items():
    skor[(yon, kume)] = {k: np.concatenate(v) for k, v in dct.items()}
for yon in args.yonler: skor[(yon, "meta")] = {ad: m.meta for ad, m in yonler[yon][2].items()}
print("skorlar hazır", flush=True)
np.savez_compressed(os.path.join(args.cikti, "skorlar.npz"),
                    **{f"{yon}_{k}_{a}": v for (yon, k), dct in skor.items() if k != "meta" for a, v in dct.items()})

# ---- 2) eşikler ve metrikler (yalnızca eICU test kümesi) ----
def esikler(yon):
    me, ad = skor[(yon, "meta")], skor[(yon, "adaptasyon")]
    e = {("v2", "dogrulama"): me["v2"]["esik_dogrulama"], ("gbm", "dogrulama"): me["gbm"]["esik_dogrulama"],
         ("v2", "uyarlanmis"): float(np.quantile(ad["v2"], 0.95))}
    for b in args.butceler:
        for m in ("v2", "gbm"): e[(m, f"butce_{b:g}")] = float(np.quantile(ad[m], 1 - b))
    return e

def metrik(y, p, pid, thr, W=None):
    from sklearn.metrics import roc_auc_score, average_precision_score
    alarm = p >= thr; obs, best, ina = H.hasta_faydalari(y, alarm, pid); oz = H.hasta_ozeti(y, alarm, pid, pencere=args.pencere)
    r = H.hasta_metrikleri(oz); r["fayda"] = H.normalize_fayda(obs, best, ina); r["alarm_orani"] = float(alarm.mean()); r["esik"] = float(thr)
    r["AUROC"] = float(roc_auc_score(y, p)) if 0 < y.sum() < len(y) else float("nan")
    r["AUPRC"] = float(average_precision_score(y, p)) if y.sum() > 0 else float("nan")
    boot = None
    if W is not None:
        sp, ns = oz["septik"], ~oz["septik"]; hic = (oz["alarm_sayisi"] == 0).astype(float)
        boot = {"fayda": (W @ (obs - ina)) / (W @ (best - ina)),
                "zamaninda_yakalama": (W[:, sp] @ oz["yakalandi"][sp].astype(float)) / W[:, sp].sum(1),
                "ozgulluk": (W[:, ns] @ hic[ns]) / W[:, ns].sum(1)}
    return r, boot, oz

sonuc = {"ayarlar": {k: v for k, v in vars(args).items()}, "kohort": {}, "yonler": {}}
T = skor[(args.yonler[0], "test")]; n_h = len(H.sinirlar(T["pid"])) - 1
oz0 = H.hasta_ozeti(T["y"], np.zeros(len(T["y"]), bool), T["pid"])
sonuc["kohort"] = {"yatis": int(len(K)), "hasta": int(K.uniquepid.nunique()), "hastane": int(K.hospitalid.nunique()),
                   "test_yatis": int(n_h), "test_sepsisli": int(oz0["septik"].sum()), "test_saat": int(len(T["y"])),
                   "test_sepsis_saat_orani": float(T["y"].mean()), "uyarlama_yatis": int((K.kume == "adaptasyon").sum()),
                   "uyarlama_sepsisli_okunmadi": True, "tum_sepsisli": int(K.sepsis.sum())}
W = H.bootstrap_agirliklari(n_h, args.B, args.tohum)

# AUROC / AUPRC bootstrap (ağırlıklı, eşitlik farkında) için yardımcı
def auc_boot(y, p, pid):
    o = H.sirala(p); ys = y[o].astype(np.float64); hs = pid[o]; son = H.grup_sinirlari(p[o])
    out = np.array([H.agirlikli_auc(ys, W[b][hs], son) for b in range(args.B)]); return {"AUROC": out[:, 0], "AUPRC": out[:, 1]}

for yon in args.yonler:
    T = skor[(yon, "test")]; e = esikler(yon); kol, boot = {}, {}
    for (m, tur), thr in e.items():
        r, b, _ = metrik(T["y"], T[m], T["pid"], thr, W); kol[f"{m}|{tur}"] = r; boot[f"{m}|{tur}"] = b
    ab = {m: auc_boot(T["y"], T[m], T["pid"]) for m in ("v2", "gbm")}
    fark = []
    def ekle(a, c, k, d):
        lo, hi = np.nanpercentile(d, [2.5, 97.5]); p = float(min(1.0, 2 * min(np.nanmean(d <= 0), np.nanmean(d >= 0))))
        fark.append(dict(a=a, b=c, metrik=k, fark=float(np.nanmean(d)), ga=[float(lo), float(hi)], p=p))
    for k in ("AUROC", "AUPRC"): ekle("v2", "gbm", k, ab["v2"][k] - ab["gbm"][k])
    ciftler = [("v2|dogrulama", "gbm|dogrulama"), ("v2|uyarlanmis", "gbm|dogrulama")] + [(f"v2|butce_{b:g}", f"gbm|butce_{b:g}") for b in args.butceler]
    for a, c in ciftler:
        for k in ("fayda", "zamaninda_yakalama", "ozgulluk"): ekle(a, c, k, boot[a][k] - boot[c][k])
    sonuc["yonler"][yon] = {"kollar": kol, "farklar": fark, "auc_ga": {m: {k: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]
                                                                            for k, v in d.items()} for m, d in ab.items()}}
    print(f"[{yon}] metrikler hazır", flush=True)

# ---- 3) çakışma kontrolü (MD5) ----
cakisma_md = ["# Çakışma kontrolü: eICU ile PhysioNet 2019", ""]
if args.physionet:
    files = find_patient_files(args.physionet); ortak, tam = {}, set()
    for pid_, f in files.items():
        df = pd.read_csv(f, sep="|", usecols=V)
        for h in imzalar(df):
            if h in E: ortak.setdefault(pid_, set()).add(E[h])
        if tam_imza(df) in E_tam: tam.add(E_tam[tam_imza(df)])
    tam = len(tam)
    sonuc["cakisma"] = {"physionet_kayit": len(files), "eicu_yatis": int(len(K)), "eicu_6sa_pencere": len(E),
                        "ortak_pencereli_physionet_kaydi": len(ortak), "ortak_pencereli_eicu_yatisi": len({j for s in ortak.values() for j in s}),
                        "birebir_ayni_kayit": tam}
    cakisma_md += [f"PhysioNet 2019 kaydı: {len(files)}; eICU yatışı: {len(K)}; eICU'da en az 4 hayati bulgusu ölçülmüş 6 saatlik pencere: {len(E)}.",
                   f"Ortak 6 saatlik ham hayati bulgu penceresi (HR, O2Sat, SBP, MAP, DBP, Resp; MD5) içeren PhysioNet kaydı: **{len(ortak)}**, "
                   f"eICU yatışı: **{sonuc['cakisma']['ortak_pencereli_eicu_yatisi']}**; hayati bulgu dizisi birebir aynı kayıt: **{tam}**."]
else:
    cakisma_md.append("PhysioNet ham verisi verilmedi (--physionet); bu çalıştırmada çakışma kontrolü yapılmadı.")
if haric: cakisma_md.append(f"\nDışlanan yatış (--haric): {len(haric)}; değerlendirilen kohortta bunların hiçbiri yok: "
                           f"{not (set(K.patientunitstayid) & haric)}.")
open(os.path.join(args.cikti, "cakisma.md"), "w", encoding="utf-8").write("\n".join(cakisma_md) + "\n")
json.dump(sonuc, open(os.path.join(args.cikti, "ozet.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=float)

# ---- 4) rapor ----
k = sonuc["kohort"]; f3 = lambda v: "—" if v is None or not np.isfinite(v) else f"{v:.3f}"
md = ["# Dış doğrulama: eICU (modeller yeniden eğitilmedi)", "",
      f"Kohort: {k['yatis']} yatış, {k['hasta']} hasta, {k['hastane']} hastane. Etiketsiz uyarlama kümesi {k['uyarlama_yatis']} yatış "
      f"(etiketi kullanılmadı); **test: {k['test_yatis']} yatış, {k['test_sepsisli']} sepsisli**, {k['test_saat']} saat, "
      f"sepsisli saat oranı %{100 * k['test_sepsis_saat_orani']:.2f} (rastgele modelin AUPRC'si).", "",
      "Eşik: *dogrulama* = modelin kendi kaynak doğrulama eşiği (birincil); *uyarlanmis* = v2'nin kuralı (eICU etiketsiz skorlarının %95 "
      "yüzdeliği); *butce_b* = iki model için eICU etiketsiz skorlarının (1 − b) yüzdeliği. GA: hasta gruplu bootstrap, B = "
      f"{args.B}. Tek tohumlu ağırlıklar (web paketi).", ""]
for yon, ys in sonuc["yonler"].items():
    kay = "A" if yon.startswith("A") else "B"
    md += [f"## Hastane {kay}'da eğitilmiş modeller ({yon})", "",
           f"AUROC: v2 {f3(ys['kollar']['v2|dogrulama']['AUROC'])} [{f3(ys['auc_ga']['v2']['AUROC'][0])}, {f3(ys['auc_ga']['v2']['AUROC'][1])}], "
           f"gbm {f3(ys['kollar']['gbm|dogrulama']['AUROC'])} [{f3(ys['auc_ga']['gbm']['AUROC'][0])}, {f3(ys['auc_ga']['gbm']['AUROC'][1])}]. "
           f"AUPRC: v2 {f3(ys['kollar']['v2|dogrulama']['AUPRC'])} [{f3(ys['auc_ga']['v2']['AUPRC'][0])}, {f3(ys['auc_ga']['v2']['AUPRC'][1])}], "
           f"gbm {f3(ys['kollar']['gbm|dogrulama']['AUPRC'])} [{f3(ys['auc_ga']['gbm']['AUPRC'][0])}, {f3(ys['auc_ga']['gbm']['AUPRC'][1])}].", "",
           "| Model | Eşik | Eşik değeri | eICU'da alarm oranı | Fayda | Zamanında yakalama | Hasta özgüllüğü | Yanlış alarm / 24 sa |",
           "|---|---|---|---|---|---|---|---|"]
    for ad, r in ys["kollar"].items():
        m, tur = ad.split("|")
        md.append(f"| {m} | {tur} | {r['esik']:.4f} | %{100 * r['alarm_orani']:.1f} | {f3(r['fayda'])} | {f3(r['hasta_duyarlilik'])} | "
                  f"{f3(r['hasta_ozgulluk'])} | {r['yanlis_alarm_24s']:.2f} |")
    md += ["", "| Karşılaştırma | Metrik | Fark | %95 GA | p |", "|---|---|---|---|---|"]
    md += [f"| {x['a']} − {x['b']} | {x['metrik']} | {x['fark']:+.3f} | [{x['ga'][0]:+.3f}, {x['ga'][1]:+.3f}] | {x['p']:.3f} |" for x in ys["farklar"]]
    md.append("")
md += ["\n".join(cakisma_md[2:])]
open(os.path.join(args.cikti, "ozet.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md)); print(f"Çıktılar: {args.cikti}")
