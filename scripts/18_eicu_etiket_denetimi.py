"""eICU etiket denetimi (30 Aralık 2026; danışman geri bildirimi madde 1 ve 8). SONRADAN yapılan analizdir.

Model eğitilmez, eşik seçilmez: 16'nın kaydettiği skorlar (skorlar.npz) farklı etiket ve hastane alt kümelerinde yeniden değerlendirilir.
  1) hastane bazında kültür / antibiyotik kaydı oranı ve iki etikete göre sepsis oranı
  2) eski etiketle, kültür oranı >= %5, %10, %20 olan hastaneler (sınırlar sonuç görülmeden yazıldı)
  3) yeni etiketle (Moor vd., 2023 kuralı; 15 --ek-etiket) bütün hastaneler ve yeni etikete göre sepsis oranı >= %15 olan hastaneler
     (oran, yoğun bakıma sepsisle gelenler dahil bütün uygun yatışlar üzerinden; Moor vd. eşiği)
GA: hastane gruplu bootstrap. AUROC ve AUPRC 4000 sıra dilimiyle (yaklaşık) hesaplanır.
Not: eski etikete göre yoğun bakıma sepsisle gelen yatışların skoru yoktur; yeni etiketin değerlendirmesi de bunları içermez.

Kullanım: python scripts/18_eicu_etiket_denetimi.py --eicu-psv <15 çıktısı> --etiketler <15 --etiket moor>/etiketler.csv --skorlar <skorlar.npz> --haric <Demo patient.csv.gz> --cikti <klasör>
"""
import argparse, json, os
import numpy as np, pandas as pd
from sepsis.evaluation import hasta as H

ap = argparse.ArgumentParser()
ap.add_argument("--eicu-psv", required=True, help="ESKİ etiketli 15 çıktısı (kohort.csv)")
ap.add_argument("--etiketler", required=True, help="15 --etiket moor çıktısındaki etiketler.csv"); ap.add_argument("--skorlar", required=True); ap.add_argument("--cikti", required=True)
ap.add_argument("--haric", default=None); ap.add_argument("--web", default="artifacts_web")
ap.add_argument("--adaptasyon-orani", type=float, default=0.3); ap.add_argument("--tohum", type=int, default=0)
ap.add_argument("--B", type=int, default=1000); ap.add_argument("--pencere", type=float, default=12.0)
args = ap.parse_args(); os.makedirs(args.cikti, exist_ok=True)

# ---- 16 ile aynı kohort sırası ve uyarlama/test ayrımı ----
K = pd.read_csv(f"{args.eicu_psv}/kohort.csv").sort_values("patientunitstayid").reset_index(drop=True)
E = pd.read_csv(args.etiketler)
if args.haric:
    hr = pd.read_csv(args.haric); hp = set(hr.uniquepid)
    dis = lambda d: d[~d.patientunitstayid.isin(set(hr.patientunitstayid)) & ~d.uniquepid.isin(hp)].reset_index(drop=True)
    K, E = dis(K), dis(E)
rng = np.random.default_rng(args.tohum)
hs = np.array(sorted(K.uniquepid.unique())); rng.shuffle(hs)
adapt = set(hs[: int(round(args.adaptasyon_orani * len(hs)))])
T = K[~K.uniquepid.isin(adapt)].reset_index(drop=True)
T = T.merge(E[["patientunitstayid", "t_sepsis_yeni"]], on="patientunitstayid", how="left", validate="one_to_one")

# ---- 1) hastane tablosu ----
E["eski"], E["yeni"] = E.t_sepsis_eski.notna(), E.t_sepsis_yeni.notna()
E["yeni_yb"] = E.t_sepsis_yeni >= 4; E["eski_yb"] = E.t_sepsis_eski >= 4
Hs = E.groupby("hospitalid").agg(yatis=("saat", "size"), kultur=("kultur_var", "mean"), abx=("abx_var", "mean"), abx_coklu=("abx_coklu", "mean"),
                                 eski=("eski", "mean"), yeni=("yeni", "mean"), eski_yb=("eski_yb", "sum"), yeni_yb=("yeni_yb", "sum"))
Hs.to_csv(f"{args.cikti}/hastane.csv")                                       # yalnızca Drive'da kalır; paylaşılmaz
kume = {"eski etiket, bütün hastaneler": ("eski", Hs.index)}
for e in (.05, .10, .20): kume[f"eski etiket, kültür oranı >= %{100 * e:.0f}"] = ("eski", Hs.index[Hs.kultur >= e])
kume["yeni etiket, bütün hastaneler"] = ("yeni", Hs.index)
kume["yeni etiket, sepsis oranı >= %15 hastaneler"] = ("yeni", Hs.index[Hs.yeni >= .15])

md = ["# eICU etiket denetimi (sonradan; model ve eşik değişmedi)", "", f"Uygun yatış: {len(E)}, hastane: {len(Hs)}, test yatışı: {len(T)}.", "",
      "## Hastaneler arası dağılım", "", "| Oran (hastane bazında) | en düşük | %25 | medyan | %75 | en yüksek |", "|---|---|---|---|---|---|"]
for c, ad in (("kultur", "kültür kaydı olan yatış"), ("abx", "antibiyotik kaydı olan yatış"), ("abx_coklu", "24 saatte >= 2 antibiyotik kaydı"),
              ("eski", "sepsis, eski etiket"), ("yeni", "sepsis, yeni etiket")):
    md.append(f"| {ad} | " + " | ".join(f"%{100 * q:.1f}" for q in Hs[c].quantile([0, .25, .5, .75, 1])) + " |")
md += ["", f"Hiç kültür kaydı olmayan hastane: {(Hs.kultur == 0).sum()} (yatışların %{100 * Hs.yatis[Hs.kultur == 0].sum() / len(E):.1f}'i); "
       f"kültür oranı < %5: {(Hs.kultur < .05).sum()} hastane (yatışların %{100 * Hs.yatis[Hs.kultur < .05].sum() / len(E):.1f}'i).",
       f"Hastane bazında kültür oranı ile eski etiketli sepsis oranı arasında Spearman korelasyonu: {Hs.kultur.corr(Hs.eski, method='spearman'):.2f}; "
       f"antibiyotik kaydı ile yeni etiketli sepsis oranı: {Hs.abx.corr(Hs.yeni, method='spearman'):.2f}.", "",
       "| Etiket | Sepsisli yatış (bütün) | Yoğun bakımda başlayan (>= 4 sa) |", "|---|---|---|",
       f"| eski | {E.eski.sum()} (%{100 * E.eski.mean():.1f}) | {E.eski_yb.sum()} |", f"| yeni | {E.yeni.sum()} (%{100 * E.yeni.mean():.1f}) | {E.yeni_yb.sum()} |",
       f"| ikisinde de | {(E.eski & E.yeni).sum()} | {(E.eski_yb & E.yeni_yb).sum()} |", "",
       "Yoğun bakımda başlayan eski etiketli sepsislerin yeni etikete göre durumu: " +
       "; ".join(f"{a} {int((E.eski_yb & k).sum())}" for a, k in (("yoğun bakımda başlayan", E.yeni_yb), ("kabulde sepsisli (< 4 sa)", E.yeni & ~E.yeni_yb),
       ("sepsis değil, şüphe olayı var", ~E.yeni & ((E.abx_coklu + E.ureme_var) > 0)), ("sepsis değil, şüphe olayı yok", ~E.yeni & ((E.abx_coklu + E.ureme_var) == 0)))) + ".",
       f"İlk (yanlış) uygulamayla sayılar: sepsisli {E.t_sepsis_siki.notna().sum()}, yoğun bakımda başlayan {(E.t_sepsis_siki >= 4).sum()}.",
       f"Yeni etikete göre sepsis oranı >= %15 olan hastane: {(Hs.yeni >= .15).sum()} (yatışların %{100 * Hs.yatis[Hs.yeni >= .15].sum() / len(E):.1f}'i); hiç sepsisi olmayan: {(Hs.yeni == 0).sum()}.", ""]

# ---- 2-3) kayıtlı skorların yeniden değerlendirilmesi ----
Z = np.load(args.skorlar); N = 4000
def auc_ap(P, Q):
    """P, Q: (…, dilim) pozitif ve negatif sayıları, artan skor"""
    p, q = P.sum(-1), Q.sum(-1)
    auc = (P * (np.cumsum(Q, -1) - Q / 2)).sum(-1) / (p * q)
    tp, fp = np.cumsum(P[..., ::-1], -1), np.cumsum(Q[..., ::-1], -1)
    ap = (P[..., ::-1] * tp / np.maximum(tp + fp, 1)).sum(-1) / p
    return auc, ap
def h_metrik(y, pid, p, thr):
    a = p >= thr; o, b, i = H.hasta_faydalari(y, a, pid); z = H.hasta_ozeti(y, a, pid, pencere=args.pencere); r = H.hasta_metrikleri(z)
    ya = [v for k, v in r.items() if k.startswith("yanlis")]
    return dict(fayda=float(H.normalize_fayda(o, b, i)), alarm=float(a.mean()), yakalama=float(z["yakalandi"][z["septik"]].mean()),
                ozgulluk=float((z["alarm_sayisi"] == 0)[~z["septik"]].mean()), yanlis_alarm=float(ya[0]) if ya else None)

js = {"kumeler": {}}; hid, hin = np.unique(T.hospitalid.to_numpy(), return_inverse=True); rb = np.random.default_rng(1)
W = np.stack([np.bincount(rb.integers(0, len(hid), len(hid)), minlength=len(hid)) for _ in range(args.B)]).astype(float)
for yon, ad in (("A_B", "Hastane A'da eğitilmiş"), ("B_A", "Hastane B'de eğitilmiş")):
    y0, pid = Z[f"{yon}_test_y"].astype(int), Z[f"{yon}_test_pid"].astype(int)
    assert pid.max() + 1 == len(T) and (np.diff(pid) >= 0).all(), "yatış sırası uyuşmuyor"
    bas = np.r_[0, np.flatnonzero(np.diff(pid)) + 1]; uz = np.diff(np.r_[bas, len(pid)])
    assert np.array_equal(np.maximum.reduceat(y0, bas), T.sepsis.to_numpy()), "eski etiket uyuşmuyor"
    saat = np.arange(len(pid)) - np.repeat(bas, uz)
    ty = T.t_sepsis_yeni.to_numpy(); y1 = (saat >= np.floor(np.where(np.isnan(ty), np.inf, ty))[pid] - 6).astype(int)
    S = {m: Z[f"{yon}_test_{m}"] for m in ("v2", "gbm")}
    D = {m: np.searchsorted(np.unique(np.quantile(s, np.linspace(0, 1, N + 1)[1:-1])), s, side="right") for m, s in S.items()}
    esik = {m: json.load(open(f"{args.web}/{yon}/{m}/meta.json", encoding="utf-8"))["esik_dogrulama"] for m in S}
    but = {m: float(np.quantile(Z[f"{yon}_adaptasyon_{m}"], .95)) for m in S}
    md += [f"## {ad} modeller", "", "| Etiket ve hastaneler | Hastane | Yatış | Sepsisli | Saat oranı | AUROC v2 | AUROC gbm | Fark v2 − gbm | AUPRC v2 / gbm |", "|---|---|---|---|---|---|---|---|---|"]
    ikinci = []
    for ka, (et, hh) in kume.items():
        tut = T.hospitalid.isin(set(hh)).to_numpy().copy()
        if et == "yeni": tut &= ~(ty < 4)                                    # yeni etikete göre sepsisle gelen
        m = tut[pid]; y = (y1 if et == "yeni" else y0)[m]; pp = pid[m]
        if y.sum() == 0 or y.sum() == len(y): continue
        h = hin[pp]; r = {}
        for mo in S:
            i = h * N + D[mo][m]
            P = np.bincount(i[y == 1], minlength=len(hid) * N).reshape(len(hid), N).astype(float)
            Q = np.bincount(i[y == 0], minlength=len(hid) * N).reshape(len(hid), N).astype(float)
            nokta = auc_ap(P.sum(0), Q.sum(0)); bt = np.concatenate([np.stack(auc_ap(w @ P, w @ Q), 1) for w in np.array_split(W, 20)])
            r[mo] = (nokta, bt)
        ga = lambda x: "[" + ", ".join(f"{v:+.3f}" if (x < 0).any() else f"{v:.3f}" for v in np.nanpercentile(x, [2.5, 97.5])) + "]"
        _, tekil = np.unique(pp, return_inverse=True); sep = int(np.maximum.reduceat(y, np.r_[0, np.flatnonzero(np.diff(pp)) + 1]).sum())
        a, b = r["v2"], r["gbm"]; f = a[1][:, 0] - b[1][:, 0]; fl, fu = np.nanpercentile(f, [2.5, 97.5])
        md.append(f"| {ka} | {len(np.unique(h))} | {tut.sum()} | {sep} | %{100 * y.mean():.2f} | {a[0][0]:.3f} {ga(a[1][:, 0])} | {b[0][0]:.3f} {ga(b[1][:, 0])} | "
                  f"{a[0][0] - b[0][0]:+.3f} [{fl:+.3f}, {fu:+.3f}] | {a[0][1]:.3f} / {b[0][1]:.3f} |")
        o = {}
        for mo, t, ta in (("v2", esik["v2"], "doğrulama"), ("gbm", esik["gbm"], "doğrulama"), ("v2", but["v2"], "etiketsiz %5"), ("gbm", but["gbm"], "etiketsiz %5")):
            x = o[f"{mo}|{ta}"] = h_metrik(y, tekil, S[mo][m], t)
            ikinci.append(f"| {ka} | {mo} | {ta} | %{100 * x['alarm']:.1f} | {x['fayda']:.3f} | {x['yakalama']:.3f} | {x['ozgulluk']:.3f} | {x['yanlis_alarm']:.2f} |")
        js["kumeler"][f"{yon}|{ka}"] = dict(hastane=int(len(np.unique(h))), yatis=int(tut.sum()), sepsisli=sep, auroc_v2=a[0][0], auroc_gbm=b[0][0], fark_ga=[fl, fu], esikler=o)
        print(f"[{yon}] {ka}", flush=True)
    md += ["", "| Etiket ve hastaneler | Model | Eşik | Alarm oranı | Fayda | Zamanında yakalama | Hasta özgüllüğü | YA / 24 sa |", "|---|---|---|---|---|---|---|---|"] + ikinci + [""]
open(f"{args.cikti}/etiket_denetimi.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(js, open(f"{args.cikti}/etiket_denetimi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
print("\n".join(md))
