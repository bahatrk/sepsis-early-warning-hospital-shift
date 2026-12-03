"""Kendi model v2 (LightGBM tabanlı) ve ablasyon: her özgün bileşen tek tek kapatılır.

v2 = LightGBM + (1) birim uyumu + (2) ölçüm davranışı sütunları çıkarılmış öznitelikler + (3) etiketsiz eşik uyarlaması.
Bütün kollar aynı bölme, aynı LightGBM ayarları ve aynı erken durdurma kuralı (doğrulama AUPRC, 06_train_model.py), aynı tohumlarla
eğitildi; kollar yalnızca açılan/kapatılan bileşende ayrılır. Eşik ve hiperparametre seçimi yalnızca doğrulama/etiketsiz adaptasyon
verisiyle yapılır; hedef test yalnızca raporlanır.

Kollar (varsayılan klasörler Colab düzenine göre; --kok ile değiştirilebilir):
  v2_tam            results_uyum      / gbm_davranissiz / uyarlanmış eşik
  v2_-uyum          results_gbm_final2/ gbm_davranissiz / uyarlanmış eşik    (birim uyumu kapalı)
  v2_-davranissiz   results_uyum      / gbm             / uyarlanmış eşik    (ölçüm davranışı sütunları açık)
  v2_-esik          results_uyum      / gbm_davranissiz / doğrulama eşiği    (eşik uyarlaması kapalı)
  temel_gbm         results_uyum      / gbm             / doğrulama eşiği    (en güçlü temel yöntem: hiçbir bileşen yok + uyum)
  temel_gbm_ham     results_gbm_final2/ gbm             / doğrulama eşiği    (hiçbir bileşen yok)

Kullanım:  python scripts/12_ablasyon.py [--kok /content/drive/MyDrive/sepsis] [--B 1000] [--seeds 0 1 2 3 4]
Çıktı:     <kok>/results_uyum/ablasyon/ozet.md, ozet.json
"""
import argparse, json, os
import numpy as np
from sepsis.config import load_config, direction_slug
from sepsis.evaluation import hasta as H

ap = argparse.ArgumentParser()
ap.add_argument("--kok", default="/content/drive/MyDrive/sepsis")
ap.add_argument("--yonler", nargs="+", default=["A->B", "B->A"])
ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
ap.add_argument("--B", type=int, default=1000)
ap.add_argument("--alarm", type=float, default=0.05)
ap.add_argument("--pencere", type=float, default=12.0)
ap.add_argument("--tohum", type=int, default=0)
args = ap.parse_args()
cfg = load_config()

KOLLAR = [("v2_tam", "results_uyum", "gbm_davranissiz", "uyarlanmis"),
          ("v2_-uyum", "results_gbm_final2", "gbm_davranissiz", "uyarlanmis"),
          ("v2_-davranissiz", "results_uyum", "gbm", "uyarlanmis"),
          ("v2_-esik", "results_uyum", "gbm_davranissiz", "dogrulama"),
          ("temel_gbm", "results_uyum", "gbm", "dogrulama"),
          ("temel_gbm_ham", "results_gbm_final2", "gbm", "dogrulama")]
KARSI = [("v2_tam", "temel_gbm"), ("v2_tam", "temel_gbm_ham"), ("v2_tam", "v2_-uyum"), ("v2_tam", "v2_-davranissiz"), ("v2_tam", "v2_-esik")]
out = f"{args.kok}/results_uyum/ablasyon"; os.makedirs(out, exist_ok=True)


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


sonuc = {"ayarlar": vars(args), "kollar": KOLLAR, "yonler": {}}
md = ["# Kendi model v2 ve ablasyon (hedef test)", "",
      "v2 = LightGBM + birim uyumu + ölçüm davranışı sütunları çıkarılmış öznitelikler + etiketsiz eşik uyarlaması. Her kolda tek bileşen "
      "kapatılır; aynı bölme, aynı LightGBM ayarları ve erken durdurma, aynı tohumlar " + str(args.seeds) + ". AUROC/AUPRC eşikten bağımsızdır; "
      f"fayda, zamanında yakalama ([t_sepsis − {args.pencere:g}, t_sepsis + 3] sa), özgüllük ve yanlış alarm kolun eşiğiyle hesaplanır. "
      f"GA: hasta gruplu bootstrap, B = {args.B}, her tekrarda tohum ortalaması; eşleştirilmiş farklar aynı bootstrap örnekleriyle.", ""]

for yon in args.yonler:
    slug = direction_slug(yon); pid = pid_bul(slug, yon)
    sn = H.sinirlar(pid); n_h = len(sn) - 1; satir_hasta = np.repeat(np.arange(n_h), np.diff(sn))
    W = H.bootstrap_agirliklari(n_h, args.B, args.tohum)
    y0 = None; boot = {}; tablo = {}
    for ad, rd, model, esik in KOLLAR:
        seeds = []; met = {k: np.full((args.B, len(args.seeds)), np.nan) for k in ("AUROC", "AUPRC", "fayda", "zamaninda_yakalama", "ozgulluk")}
        rows = []
        for j, s in enumerate(args.seeds):
            f = f"{args.kok}/{rd}/modeller/{model}_{slug}_seed{s}/skorlar.npz"
            if not os.path.exists(f):
                print(f"[eksik] {f}"); continue
            z = np.load(f); y = z["hedef_test_y"].astype(np.int8); p = z["hedef_test_p"].astype(np.float64)
            assert len(y) == len(pid), f"{f}: satır sayısı hasta sınırlarıyla uyuşmuyor"
            if y0 is None: y0 = y
            assert np.array_equal(y, y0), f"{f}: satır sırası/etiketler diğer kollardan farklı"
            src = z["adaptasyon_p"] if esik == "uyarlanmis" else z["dogrulama_p"]
            thr = float(np.quantile(src, 1 - args.alarm)); alarm = p >= thr
            obs, best, ina = H.hasta_faydalari(y, alarm, pid); oz = H.hasta_ozeti(y, alarm, pid, pencere=args.pencere)
            r = H.hasta_metrikleri(oz); r["fayda"] = H.normalize_fayda(obs, best, ina); r["alarm_orani"] = float(alarm.mean())
            o = H.sirala(p); ys = y[o].astype(np.float64); hs = satir_hasta[o]; son = H.grup_sinirlari(p[o])
            r["AUROC"], r["AUPRC"] = H.agirlikli_auc(ys, np.ones(len(ys)), son); rows.append(r); seeds.append(s)
            sp_, ns_ = oz["septik"], ~oz["septik"]; hic = (oz["alarm_sayisi"] == 0)
            for b in range(args.B):
                w = W[b]
                met["AUROC"][b, j], met["AUPRC"][b, j] = H.agirlikli_auc(ys, w[hs], son)
                met["fayda"][b, j] = H.normalize_fayda(obs, best, ina, w)
                met["zamaninda_yakalama"][b, j] = (w * oz["yakalandi"])[sp_].sum() / w[sp_].sum()
                met["ozgulluk"][b, j] = (w * hic)[ns_].sum() / w[ns_].sum()
        if not rows: continue
        tablo[ad] = rows; boot[ad] = {k: np.nanmean(v, 1) for k, v in met.items()}
        print(f"[{yon}] {ad}: {len(rows)} tohum", flush=True)

    f2 = lambda rs, k: f"{np.mean([r[k] for r in rs]):.3f} ± {np.std([r[k] for r in rs]):.3f}"
    md += [f"## {yon}", "", "### Kollar (tohum ortalaması ± std)", "",
           "| Kol | Uyum | Davranış sütunları | Eşik | n | AUROC | AUPRC | Fayda | Zamanında yakalama | Erken uyarı medyan (sa) | Özgüllük | Yanlış alarm / 24 sa |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for ad, rd, model, esik in KOLLAR:
        if ad not in tablo: continue
        rs = tablo[ad]
        md.append(f"| {ad} | {'açık' if rd == 'results_uyum' else 'kapalı'} | {'çıkarıldı' if model == 'gbm_davranissiz' else 'var'} | {esik} | {len(rs)} | "
                  f"{f2(rs, 'AUROC')} | {f2(rs, 'AUPRC')} | {f2(rs, 'fayda')} | {f2(rs, 'hasta_duyarlilik')} | "
                  f"{np.mean([r['erken_uyari_medyan'] for r in rs]):.1f} | {f2(rs, 'hasta_ozgulluk')} | {np.mean([r['yanlis_alarm_24s'] for r in rs]):.2f} |")
    md += ["", "### Eşleştirilmiş farklar (A − B; hasta gruplu bootstrap %95 GA, iki yönlü p)", "",
           "| A − B | AUROC | AUPRC | Fayda | Zamanında yakalama | Özgüllük |", "|---|---|---|---|---|---|"]
    karsi = []
    for a, b_ in KARSI:
        if a not in boot or b_ not in boot: continue
        hucre = []
        for k in ("AUROC", "AUPRC", "fayda", "zamaninda_yakalama", "ozgulluk"):
            d = boot[a][k] - boot[b_][k]; d = d[np.isfinite(d)]
            p = float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean())))
            lo, hi = np.percentile(d, [2.5, 97.5])
            hucre.append(f"{d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}] p={p:.3f}")
            karsi.append(dict(a=a, b=b_, metrik=k, fark=float(d.mean()), ga=[float(lo), float(hi)], p=p))
        md.append(f"| {a} − {b_} | " + " | ".join(hucre) + " |")
    md.append("")
    sonuc["yonler"][yon] = {"tohum_metrikleri": tablo, "karsilastirma": karsi,
                            "bootstrap": {a: {k: [float(np.nanmean(v)), float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))] for k, v in b.items()} for a, b in boot.items()}}

open(f"{out}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(sonuc, open(f"{out}/ozet.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=float)
print("\n".join(md)); print(f"Çıktılar: {out}")
