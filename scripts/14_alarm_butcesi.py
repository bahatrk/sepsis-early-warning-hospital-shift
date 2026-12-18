"""Alarm bütçesi analizi: v2 ile en güçlü temel yöntemi (gbm) EŞİT alarm bütçesinde karşılaştırır (%2, %5, %10).

Neden: ablasyonda (12_ablasyon.py) temel gbm doğrulama eşiğini kullanıyor; bu eşik B→A'da hedefte saatlerin ~%10,7'sinde alarm
veriyor, v2 ise ~%5'inde. Farklı alarm oranındaki iki modelin fayda/yakalama farkı model farkı ile bütçe farkını karıştırır.
Burada her bütçe b için iki eşik kaynağı kullanılır:
  hedef      eşik = hedefin etiketsiz adaptasyon skorlarının (1 − b) yüzdeliği   → iki model hedefte aynı alarm oranında
  dogrulama  eşik = kaynak doğrulama skorlarının (1 − b) yüzdeliği             → ablasyondaki "doğrulama eşiği" (b = %5)
Eşikler yalnızca doğrulama/etiketsiz adaptasyon verisinden gelir; hedef test etiketleri yalnızca raporlamada kullanılır.

Kollar (her b için):  v2_hedef (= v2), gbm_hedef, v2_dogrulama, gbm_dogrulama
  v2 = gbm_davranissiz (results_uyum), gbm = gbm (results_uyum); aynı tohumlar, aynı skor dosyaları (06_train_model.py).
Eşleştirilmiş farklar: v2_hedef − gbm_hedef (eşit hedef bütçesi), v2_hedef − gbm_dogrulama, v2_hedef − v2_dogrulama.
GA: hasta gruplu bootstrap (aynı örnekler bütün kollarda), her tekrarda tohum ortalaması.

Kullanım:  python scripts/14_alarm_butcesi.py [--kok /content/drive/MyDrive/sepsis] [--butceler 0.02 0.05 0.10] [--B 1000]
Çıktı:     <kok>/results_uyum/alarm_butcesi/ozet.md, ozet.json, butce.png
"""
import argparse, json, os
import numpy as np
from sepsis.config import load_config, direction_slug
from sepsis.evaluation import hasta as H

ap = argparse.ArgumentParser()
ap.add_argument("--kok", default="/content/drive/MyDrive/sepsis")
ap.add_argument("--yonler", nargs="+", default=["A->B", "B->A"])
ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
ap.add_argument("--butceler", type=float, nargs="+", default=[0.02, 0.05, 0.10])
ap.add_argument("--B", type=int, default=1000)
ap.add_argument("--pencere", type=float, default=12.0)
ap.add_argument("--tohum", type=int, default=0)
ap.add_argument("--sonuc_dizini", default="results_uyum")
args = ap.parse_args()
cfg = load_config()

MODELLER = {"v2": "gbm_davranissiz", "gbm": "gbm"}
KAYNAKLAR = {"hedef": "adaptasyon_p", "dogrulama": "dogrulama_p"}
KOLLAR = [(m, k) for m in MODELLER for k in KAYNAKLAR]                     # (v2, hedef), (v2, dogrulama), (gbm, hedef), (gbm, dogrulama)
KARSI = [(("v2", "hedef"), ("gbm", "hedef")), (("v2", "hedef"), ("gbm", "dogrulama")), (("v2", "hedef"), ("v2", "dogrulama"))]
METRIK = ("fayda", "zamaninda_yakalama", "ozgulluk")
out = f"{args.kok}/{args.sonuc_dizini}/alarm_butcesi"; os.makedirs(out, exist_ok=True)
ad = lambda kol: f"{kol[0]}_{kol[1]}"


def pid_bul(slug, yon):
    for d in (cfg["paths"]["processed_dir"], "/content/processed_uyum", "/content/processed"):
        f = f"{d}/{slug}/hedef_test.npz"
        if os.path.exists(f): return np.load(f)["pid"]
    import pandas as pd
    from sepsis.data.loader import find_patient_files
    files = find_patient_files(cfg["paths"]["raw_dir"])
    sp = pd.read_csv(cfg["paths"]["split_csv"]); ids = sp[(sp.yon == yon) & (sp.kume == "hedef_test")].hasta_id.tolist()
    n = [sum(1 for _ in open(files[i], encoding="utf-8")) - 1 for i in ids]
    return np.repeat(np.arange(len(ids), dtype=np.int32), n)


sonuc = {"ayarlar": vars(args), "yonler": {}}
md = ["# Alarm bütçesi analizi (hedef test)", "",
      "v2 (gbm_davranissiz + birim uyumu) ile en güçlü temel yöntem gbm (birim uyumu açık), aynı alarm bütçesinde. Eşik kaynağı "
      "*hedef*: hedefin etiketsiz adaptasyon skorlarının (1 − b) yüzdeliği (iki model hedefte aynı alarm oranında); *dogrulama*: kaynak "
      "doğrulama skorlarının (1 − b) yüzdeliği. Zamanında yakalama: [t_sepsis − " f"{args.pencere:g}, t_sepsis + 3] sa içinde alarm. "
      f"Tohumlar {args.seeds}; GA: hasta gruplu bootstrap, B = {args.B}, her tekrarda tohum ortalaması, eşleştirilmiş.", ""]
grafik = {}

for yon in args.yonler:
    slug = direction_slug(yon); pid = pid_bul(slug, yon)
    sn = H.sinirlar(pid); n_h = len(sn) - 1
    W = H.bootstrap_agirliklari(n_h, args.B, args.tohum)                         # (B, n_hasta), bütün kollarda aynı
    skor = {}
    for m, model in MODELLER.items():
        for s in args.seeds:
            f = f"{args.kok}/{args.sonuc_dizini}/modeller/{model}_{slug}_seed{s}/skorlar.npz"
            if os.path.exists(f): skor[(m, s)] = np.load(f)
            else: print(f"[eksik] {f}")
    y0 = None
    for z in skor.values():
        y = z["hedef_test_y"].astype(np.int8)
        assert len(y) == len(pid), "satır sayısı hasta sınırlarıyla uyuşmuyor"
        if y0 is None: y0 = y
        assert np.array_equal(y, y0), "satır sırası/etiketler modeller arasında farklı"
    y = y0
    oz0 = H.hasta_ozeti(y, np.zeros(len(y), bool), pid, pencere=args.pencere); sp_, ns_ = oz0["septik"], ~oz0["septik"]
    Wsp, Wns = W[:, sp_], W[:, ns_]
    yon_sonuc = {}
    for b in args.butceler:
        tablo, boot = {}, {}
        for kol in KOLLAR:
            rows, met = [], {k: [] for k in METRIK}
            for s in args.seeds:
                if (kol[0], s) not in skor: continue
                z = skor[(kol[0], s)]; p = z["hedef_test_p"].astype(np.float64)
                thr = float(np.quantile(z[KAYNAKLAR[kol[1]]], 1 - b)); alarm = p >= thr
                obs, best, ina = H.hasta_faydalari(y, alarm, pid); oz = H.hasta_ozeti(y, alarm, pid, pencere=args.pencere)
                r = H.hasta_metrikleri(oz); r["fayda"] = H.normalize_fayda(obs, best, ina)
                r["alarm_orani"] = float(alarm.mean()); r["esik"] = thr; rows.append(r)
                hic = (oz["alarm_sayisi"] == 0).astype(float)
                met["fayda"].append((W @ (obs - ina)) / (W @ (best - ina)))
                met["zamaninda_yakalama"].append((Wsp @ oz["yakalandi"][sp_].astype(float)) / Wsp.sum(1))
                met["ozgulluk"].append((Wns @ hic[ns_]) / Wns.sum(1))
            if not rows: continue
            tablo[ad(kol)] = rows; boot[ad(kol)] = {k: np.mean(v, 0) for k, v in met.items()}
        karsi = []
        for a, c in KARSI:
            if ad(a) not in boot or ad(c) not in boot: continue
            for k in METRIK:
                d = boot[ad(a)][k] - boot[ad(c)][k]
                lo, hi = np.percentile(d, [2.5, 97.5]); p = float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean())))
                karsi.append(dict(a=ad(a), b=ad(c), metrik=k, fark=float(d.mean()), ga=[float(lo), float(hi)], p=p))
        yon_sonuc[f"{b:g}"] = dict(tohum_metrikleri=tablo, karsilastirma=karsi,
                                   bootstrap={k: {m: [float(v.mean()), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
                                                  for m, v in d.items()} for k, d in boot.items()})
        print(f"[{yon}] bütçe %{100 * b:g} tamam", flush=True)
    sonuc["yonler"][yon] = yon_sonuc

    f2 = lambda rs, k, c=3: f"{np.mean([r[k] for r in rs]):.{c}f} ± {np.std([r[k] for r in rs]):.{c}f}"
    md += [f"## {yon}", "", "### Kollar (tohum ortalaması ± std)", "",
           "| Bütçe | Kol | Eşik kaynağı | Hedefte alarm oranı | Fayda | Zamanında yakalama | Özgüllük | Yanlış alarm / 24 sa | Erken uyarı medyan (sa) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for b, ys in yon_sonuc.items():
        for kol in KOLLAR:
            rs = ys["tohum_metrikleri"].get(ad(kol))
            if not rs: continue
            md.append(f"| %{100 * float(b):g} | {kol[0]} | {kol[1]} | %{100 * np.mean([r['alarm_orani'] for r in rs]):.1f} | {f2(rs, 'fayda')} | "
                      f"{f2(rs, 'hasta_duyarlilik')} | {f2(rs, 'hasta_ozgulluk')} | {np.mean([r['yanlis_alarm_24s'] for r in rs]):.2f} | "
                      f"{np.nanmean([r['erken_uyari_medyan'] for r in rs]):.1f} |")
    md += ["", "### Eşleştirilmiş farklar (hasta gruplu bootstrap %95 GA, iki yönlü p)", "",
           "| Bütçe | A − B | Fayda | Zamanında yakalama | Özgüllük |", "|---|---|---|---|---|"]
    for b, ys in yon_sonuc.items():
        for a, c in KARSI:
            h = [x for x in ys["karsilastirma"] if x["a"] == ad(a) and x["b"] == ad(c)]
            if not h: continue
            hucre = {x["metrik"]: f"{x['fark']:+.3f} [{x['ga'][0]:+.3f}, {x['ga'][1]:+.3f}] p={x['p']:.3f}" for x in h}
            md.append(f"| %{100 * float(b):g} | {ad(a)} − {ad(c)} | " + " | ".join(hucre[k] for k in METRIK) + " |")
    md.append("")
    grafik[yon] = yon_sonuc

open(f"{out}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(sonuc, open(f"{out}/ozet.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=float)

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, len(grafik), figsize=(5 * len(grafik), 7), squeeze=False)
stil = {"v2_hedef": ("v2, hedef eşiği", "C0", "-"), "gbm_hedef": ("gbm, hedef eşiği", "C1", "-"),
        "v2_dogrulama": ("v2, doğrulama eşiği", "C0", ":"), "gbm_dogrulama": ("gbm, doğrulama eşiği", "C1", ":")}
for j, (yon, ys) in enumerate(grafik.items()):
    for i, (k, et) in enumerate((("fayda", "Fayda (normalize)"), ("zamaninda_yakalama", "Zamanında yakalama"))):
        a = ax[i, j]
        for kolad, (lbl, renk, cizgi) in stil.items():
            xs, ms, los, his = [], [], [], []
            for b, d in ys.items():
                if kolad not in d["bootstrap"]: continue
                al = np.mean([r["alarm_orani"] for r in d["tohum_metrikleri"][kolad]])
                m, lo, hi = d["bootstrap"][kolad][k]; xs.append(100 * al); ms.append(m); los.append(m - lo); his.append(hi - m)
            if xs:
                o = np.argsort(xs)
                a.errorbar(np.array(xs)[o], np.array(ms)[o], yerr=[np.array(los)[o], np.array(his)[o]], color=renk, ls=cizgi,
                           marker="o", ms=4, capsize=3, label=lbl)
        a.set_title(f"{yon}: {et}"); a.set_xlabel("Hedefte alarm verilen saat oranı (%)"); a.set_ylabel(et); a.grid(alpha=0.3)
        if i == 0 and j == 0: a.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{out}/butce.png", dpi=200); plt.close(fig)
print("\n".join(md)); print(f"Çıktılar: {out}")
