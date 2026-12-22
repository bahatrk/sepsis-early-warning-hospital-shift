"""Birim / ölçek denetimi: iki hastane (A, B) arasında değişken dağılımlarını karşılaştırır, olası birim farklarını işaretler ve
iki hastaneyi ayırt eden alan sınıflayıcısında hangi değişkenlerin ayrımı sağladığını ölçer.

TEST KİLİDİ: Yalnızca HİÇBİR yönde test kümesinde olmayan hastalar kullanılır:
  A hastaneden: A->B'de (egitim|dogrulama) VE B->A'da adaptasyon olan hastalar,
  B hastaneden: B->A'da (egitim|dogrulama) VE A->B'de adaptasyon olan hastalar.
Sepsis etiketi okunmaz (SepsisLabel sütunu yüklenmez).

Çıktılar (results/birim_denetimi/):
  rapor.md                 değişken başına istatistik + birim şüphesi işaretleri
  istatistik.csv           aynı tablo, makine okunur
  histogramlar_*.png       iki hastanenin dağılımları üst üste
  alan_siniflayici.md      hastane ayrımı: tüm değişkenler, değişken grupları, tek değişken, bir-değişken-çıkar
Kullanım:  python scripts/10_birim_denetimi.py [--max-hasta 4000] [--uyum]
           python scripts/10_birim_denetimi.py --uyum --dis <psv klasörü> --dis-ad eICU --kaynak A   (dış veri: kaynak hastane ile karşılaştırma)
  --dis  : ikinci grup olarak B yerine bir dış veri setinin PhysioNet biçimindeki .psv dosyaları (örn. 15_eicu_hazirla.py çıktısı)
           kullanılır; birinci grup --kaynak hastanenin test dışı hastalarıdır. Çıktı: results/birim_denetimi_<dis-ad>_<kaynak>/
  --uyum : ham kayıtlara önce sepsis.data.uyum.uyumla uygulanır; çıktılar results/birim_denetimi_uyumlu/ altına yazılır
           (düzeltmeden sonra alan ayrımının ne kadar düştüğünü görmek için; aynı hastalar, aynı tohum).
"""
import argparse, os, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sepsis.config import load_config
from sepsis.data.loader import find_patient_files, read_patient
from sepsis.data.preprocess import MEASURED, BINARY

STATIK = ["Age", "HospAdmTime", "ICULOS"]
# Bilinen birim dönüşüm çarpanları (ad, çarpan): B'deki medyan / A'daki medyan bu çarpana (ya da tersine) yakınsa şüpheli
CARPANLAR = [("mg/dL <-> mmol/L (Ca)", 4.008), ("yüzde <-> kesir", 100.0), ("mg/dL <-> mmol/L (glukoz)", 18.02),
             ("g/dL <-> g/L", 10.0), ("mg/dL <-> µmol/L (kreatinin)", 88.4), ("mg/dL <-> µmol/L (bilirubin)", 17.1),
             ("mmol/L <-> mg/dL (laktat)", 9.01), ("mg/dL <-> mmol/L (Mg)", 2.43), ("mg/dL <-> mmol/L (fosfat)", 3.10),
             ("mg/dL <-> g/L (fibrinojen)", 100.0), ("ng/mL <-> ng/L", 1000.0), ("°C <-> °F", None)]

ap = argparse.ArgumentParser(); ap.add_argument("--max-hasta", type=int, default=4000); ap.add_argument("--tohum", type=int, default=0)
ap.add_argument("--uyum", action="store_true")
ap.add_argument("--dis", default=None); ap.add_argument("--dis-ad", default="dis"); ap.add_argument("--kaynak", default="A", choices=["A", "B"])
args = ap.parse_args()
cfg = load_config(); files = find_patient_files(cfg["paths"]["raw_dir"])
alt = f"birim_denetimi_{args.dis_ad}_{args.kaynak}" if args.dis else ("birim_denetimi_uyumlu" if args.uyum else "birim_denetimi")
out = os.path.join(cfg["paths"]["results_dir"], alt); os.makedirs(out, exist_ok=True)
AD1, AD2 = (args.kaynak, args.dis_ad) if args.dis else ("A", "B")          # rapordaki grup adları (içeride "A" / "B")

# ---- test kilidi: hiçbir yönde test kümesinde olmayan hastalar ----
sp = pd.read_csv(cfg["paths"]["split_csv"])
k = sp.pivot_table(index="hasta_id", columns="yon", values="kume", aggfunc="first")
h = sp.drop_duplicates("hasta_id").set_index("hasta_id")["hastane"]
k["hastane"] = h
secA = k[(k.hastane == "A") & k["A->B"].isin(["egitim", "dogrulama"]) & (k["B->A"] == "adaptasyon")].index.tolist()
secB = k[(k.hastane == "B") & k["B->A"].isin(["egitim", "dogrulama"]) & (k["A->B"] == "adaptasyon")].index.tolist()
test_ids = set(sp[sp.kume.isin(["kaynak_ici_test", "hedef_test"])].hasta_id)
assert not (set(secA) | set(secB)) & test_ids, "test hastası denetime girdi"
rng = np.random.default_rng(args.tohum)
secA = list(rng.permutation(secA)[: args.max_hasta]); secB = list(rng.permutation(secB)[: args.max_hasta])
if args.dis:                                                              # 1. grup: kaynak hastane; 2. grup: dış veri
    import glob as _g
    secA = secA if args.kaynak == "A" else secB
    dis_dosya = sorted(_g.glob(os.path.join(args.dis, "*.psv"))); dis_dosya = list(rng.permutation(dis_dosya)[: args.max_hasta])
    files.update({f"D_{os.path.basename(f)[:-4]}": f for f in dis_dosya}); secB = [f"D_{os.path.basename(f)[:-4]}" for f in dis_dosya]
print(f"Denetim hastaları: {AD1} {len(secA)}, {AD2} {len(secB)} (hiçbiri test kümesinde değil)")

cols = MEASURED + STATIK + BINARY
def oku(ids, hastane):
    fr = []
    for i in ids:
        d = read_patient(files[i], columns=cols, uyum=args.uyum); d["hasta"] = i; d["hastane"] = hastane; d["saat"] = np.arange(len(d)); fr.append(d)
    return pd.concat(fr, ignore_index=True)
D = pd.concat([oku(secA, "A"), oku(secB, "B")], ignore_index=True)

# ---- 1) değişken istatistikleri ----
def ondalik(x):
    """Değerlerin tipik ondalık basamak sayısı (yuvarlama/çözünürlük farkını görmek için)."""
    s = pd.Series(x).dropna().head(20000).map(lambda v: len(f"{v:.6f}".rstrip("0").split(".")[1]) if "." in f"{v:.6f}".rstrip("0") else 0)
    return float(s.median()) if len(s) else np.nan

satir = []
for c in MEASURED + STATIK + BINARY:
    r = {"degisken": c}
    for hh in ("A", "B"):
        x = D.loc[D.hastane == hh, c]
        v = x.dropna()
        r[f"{hh}_olcum_orani"] = float(x.notna().mean())
        r[f"{hh}_n"] = int(v.size)
        if v.size:
            q = v.quantile([0.01, 0.05, 0.5, 0.95, 0.99]).to_numpy()
            r.update({f"{hh}_p1": q[0], f"{hh}_p5": q[1], f"{hh}_medyan": q[2], f"{hh}_p95": q[3], f"{hh}_p99": q[4],
                      f"{hh}_min": float(v.min()), f"{hh}_maks": float(v.max()), f"{hh}_tam_sayi_orani": float((v == v.round()).mean()),
                      f"{hh}_ondalik": ondalik(v.to_numpy()), f"{hh}_essiz": int(v.nunique())})
    mA, mB = r.get("A_medyan", np.nan), r.get("B_medyan", np.nan)
    oran = (mB / mA) if (mA and np.isfinite(mA) and mA != 0 and np.isfinite(mB)) else np.nan
    r["medyan_orani_B_A"] = oran
    # aralık çakışması: iki hastanenin p5–p95 aralıkları ne kadar örtüşüyor
    if "A_p5" in r and "B_p5" in r:
        lo, hi = max(r["A_p5"], r["B_p5"]), min(r["A_p95"], r["B_p95"])
        gen = max(r["A_p95"], r["B_p95"]) - min(r["A_p5"], r["B_p5"])
        r["p5_p95_ortusme"] = max(0.0, hi - lo) / gen if gen > 0 else 1.0
    r["supheler"] = []
    if np.isfinite(oran) and oran > 0:
        for ad, f in CARPANLAR:
            if f and (abs(np.log(oran / f)) < np.log(1.35) or abs(np.log(oran * f)) < np.log(1.35)):
                r["supheler"].append(f"medyan oranı {oran:.3g} ≈ {ad}")
    if r.get("p5_p95_ortusme", 1) < 0.25: r["supheler"].append(f"p5–p95 aralıkları az örtüşüyor ({r['p5_p95_ortusme']:.2f})")
    for hh in ("A", "B"):   # aynı hastane içinde iki ayrı ölçek (karışık birim) şüphesi: p99/p1 oranı çok büyük ve medyandan uzak bir küme
        if r.get(f"{hh}_p1", 0) > 0 and r.get(f"{hh}_p99", 0) / r[f"{hh}_p1"] > 50 and c not in ("TroponinI", "Bilirubin_direct", "Bilirubin_total", "AST", "Alkalinephos", "Lactate", "Creatinine", "WBC", "Platelets", "Glucose", "Fibrinogen", "HospAdmTime", "ICULOS", "EtCO2", "PTT"):
            r["supheler"].append(f"{dict(A=AD1, B=AD2)[hh]} içinde çok geniş yayılım (p99/p1 = {r[f'{hh}_p99'] / r[f'{hh}_p1']:.0f}) — karışık birim olabilir")
    if abs(r.get("A_olcum_orani", 0) - r.get("B_olcum_orani", 0)) > 0.5 * max(r.get("A_olcum_orani", 0), r.get("B_olcum_orani", 0), 1e-9):
        r["supheler"].append(f"ölçüm oranı çok farklı ({AD1} {r['A_olcum_orani']:.3f}, {AD2} {r['B_olcum_orani']:.3f})")
    satir.append(r)
T = pd.DataFrame(satir); T["supheler"] = T["supheler"].map(lambda s: "; ".join(s))
T.to_csv(os.path.join(out, "istatistik.csv"), index=False)

f3 = lambda v: "—" if pd.isna(v) else (f"{v:.3g}")
md = ["# Birim / ölçek denetimi" + (" (uyumlaştırılmış veri)" if args.uyum else "") + (f": {AD1} ile {AD2}" if args.dis else ""), "",
      f"Hastalar: {AD1} {len(secA)}, {AD2} {len(secB)} — PhysioNet hastalarının hiçbiri herhangi bir yönde test kümesinde değil; etiket okunmadı.", "",
      "## Şüpheli değişkenler", ""]
sup = T[T.supheler != ""]
md += [f"- **{r.degisken}**: {r.supheler}" for r in sup.itertuples()] or ["- (yok)"]
md += ["", "## Tüm değişkenler", "",
       f"| Değişken | {AD1} ölçüm oranı | {AD2} ölçüm oranı | {AD1} p1 / medyan / p99 | {AD2} p1 / medyan / p99 | Medyan oranı {AD2}/{AD1} | {AD1} ondalık | {AD2} ondalık | {AD1} tam sayı oranı | {AD2} tam sayı oranı |",
       "|---|---|---|---|---|---|---|---|---|---|"]
for r in T.itertuples():
    g = lambda a: getattr(r, a, np.nan)
    md.append(f"| {r.degisken} | {f3(g('A_olcum_orani'))} | {f3(g('B_olcum_orani'))} | {f3(g('A_p1'))} / {f3(g('A_medyan'))} / {f3(g('A_p99'))} | "
              f"{f3(g('B_p1'))} / {f3(g('B_medyan'))} / {f3(g('B_p99'))} | {f3(g('medyan_orani_B_A'))} | {f3(g('A_ondalik'))} | {f3(g('B_ondalik'))} | "
              f"{f3(g('A_tam_sayi_orani'))} | {f3(g('B_tam_sayi_orani'))} |")

# ---- 2) histogramlar ----
degs = MEASURED + STATIK
for parca, grup in enumerate([degs[i:i + 20] for i in range(0, len(degs), 20)]):
    fig, axs = plt.subplots(4, 5, figsize=(20, 14)); axs = axs.ravel()
    for ax, c in zip(axs, grup):
        a, b = D.loc[D.hastane == "A", c].dropna(), D.loc[D.hastane == "B", c].dropna()
        if a.empty and b.empty: ax.set_visible(False); continue
        lo, hi = np.nanpercentile(np.r_[a, b], [0.5, 99.5])
        bins = np.linspace(lo, hi if hi > lo else lo + 1, 60)
        ax.hist(a, bins=bins, density=True, alpha=0.5, label=AD1); ax.hist(b, bins=bins, density=True, alpha=0.5, label=AD2)
        ax.set_title(c); ax.legend(fontsize=8)
    for ax in axs[len(grup):]: ax.set_visible(False)
    plt.tight_layout(); plt.savefig(os.path.join(out, f"histogramlar_{parca + 1}.png"), dpi=90); plt.close(fig)

# ---- 3) alan sınıflayıcısı: hangi değişkenler hastaneleri ayırıyor? (hasta gruplu çapraz doğrulama) ----
import lightgbm as lgb
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score
D = D.sort_values(["hasta", "saat"])
deger = D.groupby("hasta")[MEASURED].ffill()           # son gözlenen değer (nedensel)
X_all = pd.concat([deger, D[STATIK + BINARY]], axis=1)
y = (D.hastane == "B").astype(int).to_numpy(); g = D.hasta.to_numpy()
sub = rng.choice(len(D), size=min(400_000, len(D)), replace=False)   # hız için saat alt örneği (hasta grupları korunur)

MASKE = D[MEASURED].notna().astype(np.float32).add_suffix("_gozlendi")    # yalnızca "bu saatte ölçüldü mü" (değer yok)
X_all = pd.concat([X_all, MASKE], axis=1)

def alan_auc(kolonlar, satirlar=None):
    """satirlar: yalnızca bu satırlarda (örn. değişkenin o saatte ölçüldüğü satırlar) değerlendir."""
    s_ = sub if satirlar is None else np.intersect1d(sub, satirlar)
    if len(np.unique(y[s_])) < 2 or len(np.unique(g[s_])) < 6: return float("nan")
    X = X_all[kolonlar].to_numpy(dtype=np.float32)[s_]; yy, gg = y[s_], g[s_]
    p = np.zeros(len(yy))
    for tr, te in GroupKFold(n_splits=3).split(X, yy, gg):
        m = lgb.train(dict(objective="binary", learning_rate=0.1, num_leaves=15, min_child_samples=500, verbose=-1, seed=0,
                           n_jobs=2, feature_fraction=0.8), lgb.Dataset(X[tr], label=yy[tr]), num_boost_round=100)
        p[te] = m.predict(X[te])
    return float(roc_auc_score(yy, p))

hepsi = MEASURED + STATIK + BINARY
sonuc = {"tum_degiskenler": alan_auc(hepsi), "yalniz_olculen_34": alan_auc(MEASURED), "yalniz_statik_ve_ikili": alan_auc(STATIK + BINARY),
         "yalniz_olcum_maskesi_34": alan_auc(list(MASKE.columns)),
         "statik_ve_ikili_haric_Age": alan_auc([c for c in STATIK + BINARY if c != "Age"])}
tek = {c: alan_auc([c]) for c in hepsi}
# değer dağılımı farkı (eksiklikten bağımsız): yalnızca değişkenin O SAATTE ölçüldüğü satırlar, girdi yalnızca değer
olc = {c: np.flatnonzero(D[c].notna().to_numpy()) for c in MEASURED}
tek_gozlenen = {c: alan_auc([c], olc[c]) for c in MEASURED}
tek_gozlenen.update({c: tek[c] for c in STATIK + BINARY})
cikar = {c: alan_auc([x for x in hepsi if x != c]) for c in hepsi}
md2 = [f"# Alan sınıflayıcısı: {AD1} ile {AD2}'yi ayıran değişkenler", "",
       "Girdi: her saatte son gözlenen ham değerler (eksik = NaN, LightGBM eksikliği kendisi ele alır) + Age, HospAdmTime, ICULOS, Gender, Unit1, Unit2. "
       "3 katlı, hasta gruplu çapraz doğrulama; AUROC 0,5 = ayırt edemiyor, 1,0 = tamamen ayırıyor.", "",
       "| Değişken kümesi | Alan AUROC |", "|---|---|"] + [f"| {k} | {v:.3f} |" for k, v in sonuc.items()] + [
       "", "## Tek başına ayırt edicilik (en yüksekten) ve çıkarıldığında kalan ayırt edicilik", "",
       "Son sütun eksiklikten bağımsızdır: yalnızca değişkenin o saatte ÖLÇÜLDÜĞÜ satırlarda, yalnızca değerine bakarak ayrım "
       "(birim/çözünürlük farkını gösterir; ölçüm sıklığı farkını göstermez).", "",
       "| Değişken | Tek başına AUROC | Bu değişken çıkarılınca (tüm diğerleri) | Yalnızca ölçülen saatlerde, yalnızca değer |", "|---|---|---|---|"]
fmt = lambda v: "—" if not np.isfinite(v) else f"{v:.3f}"
for c in sorted(hepsi, key=lambda c: -tek[c]):
    md2.append(f"| {c} | {fmt(tek[c])} | {fmt(cikar[c])} | {fmt(tek_gozlenen[c])} |")
open(os.path.join(out, "rapor.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
open(os.path.join(out, "alan_siniflayici.md"), "w", encoding="utf-8").write("\n".join(md2) + "\n")
json.dump({"alan": sonuc, "tek": tek, "cikar": cikar, "tek_gozlenen": tek_gozlenen, "uyum": args.uyum}, open(os.path.join(out, "alan_siniflayici.json"), "w"), indent=1)
print("\n".join(md[:12 + len(sup)])); print("\n".join(md2[:14]))
print(f"Çıktılar: {out}")
