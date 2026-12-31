"""Hasta düzeyinde değerlendirme ve eşleştirilmiş karşılaştırma (yalnızca kayıtlı skorlar; yeniden eğitim yok).

Kullanım:
  python scripts/11_hasta_duzeyi.py --modeller gbm gbm_davranissiz gru grud lr \
        --karsilastir gbm_davranissiz:gbm gbm_davranissiz:gru gbm_davranissiz:lr [--B 1000]

Girdi: results_dir/modeller/<model>_<yon>_seed<s>/skorlar.npz (06_train_model.py) ve hasta sınırları için
processed_dir/<yon>/hedef_test.npz içindeki pid (skorlar.npz'de pid varsa o kullanılır). Yalnızca hedef_test.

Eşikler (ikisi de etiket kullanmaz, 06 ile aynı): doğrulama skorlarının %5 alarm eşiği; etiketsiz uyarlanmış eşik
(hedefin adaptasyon skorlarının %5 alarm eşiği).

Çıktılar (results_dir/hasta_duzeyi/): ozet.md, ozet.json
  1) Model başına (tohum ortalaması ± std): fayda skoru, hasta düzeyinde duyarlılık / özgüllük, erken uyarı süresi
     (medyan [ÇAA], saat), sepsissiz hastada 24 saat başına yanlış alarm.
  2) Hasta gruplu bootstrap %95 GA (B tekrar; her tekrarda 5 tohumun ortalaması): AUROC, AUPRC, fayda (uyarlanmış eşik).
  3) Eşleştirilmiş karşılaştırma (aynı bootstrap örnekleri): fark, %95 GA, iki yönlü p; ayrıca her tohumda hasta düzeyinde
     McNemar (doğru sınıflandırma: septik ve yakalandı / sepsissiz ve hiç alarm yok), kesin binom testi.
"""
import argparse, json, math, os
import numpy as np
from sepsis.config import load_config, direction_slug
from sepsis.evaluation import hasta as H

ap = argparse.ArgumentParser()
ap.add_argument("--modeller", nargs="+", required=True)
ap.add_argument("--karsilastir", nargs="*", default=[], help="ModelA:ModelB (fark = A − B)")
ap.add_argument("--yonler", nargs="+", default=["A->B", "B->A"])
ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
ap.add_argument("--B", type=int, default=1000)
ap.add_argument("--alarm", type=float, default=0.05)
ap.add_argument("--tohum", type=int, default=0); ap.add_argument("--ad", default="hasta_duzeyi", help="results_dir altındaki çıktı klasörü")
ap.add_argument("--pencere", type=float, default=12.0, help="zamanında yakalama penceresi (saat, sepsis başlangıcından önce)")
args = ap.parse_args()
cfg = load_config(); rd = cfg["paths"]["results_dir"]; pdir = cfg["paths"]["processed_dir"]
out = f"{rd}/{args.ad}"; os.makedirs(out, exist_ok=True)


def hasta_sinirlari_hamdan(yon):
    """Ön işlenmiş veri yoksa: 02_preprocess.py ile aynı sıra (bölme dosyasındaki hedef_test sırası) ve ham dosyaların satır sayıları."""
    import pandas as pd
    from sepsis.data.loader import find_patient_files
    try:
        files = find_patient_files(cfg["paths"]["raw_dir"])
    except Exception:
        return None
    sp = pd.read_csv(cfg["paths"]["split_csv"]); ids = sp[(sp.yon == yon) & (sp.kume == "hedef_test")].hasta_id.tolist()
    if not ids or any(i not in files for i in ids):
        return None
    n = [sum(1 for _ in open(files[i], encoding="utf-8")) - 1 for i in ids]
    print(f"[{yon}] hasta sınırları ham veriden: {len(ids)} hasta, {sum(n)} satır", flush=True)
    return np.repeat(np.arange(len(ids), dtype=np.int32), n)


def mcnemar_p(b: int, c: int) -> float:
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    return float(min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n))


sonuc = {"ayarlar": vars(args), "yonler": {}}
md = ["# Hasta düzeyinde sonuçlar (hedef test)", "",
      f"Tohumlar: {args.seeds}. Bootstrap: hasta gruplu, B = {args.B}, her tekrarda tohum ortalaması. Eşik: doğrulama "
      f"skorlarının %{args.alarm*100:g} alarm eşiği (`dogrulama`) ve hedefin etiketsiz adaptasyon skorlarından aynı oran (`uyarlanmis`).",
      f"Fayda: PhysioNet/CinC 2019 normalize fayda skoru (1 = en iyi, 0 = hiç alarm vermemek). Zamanında yakalandı: septik hastada "
      f"[t_sepsis − {args.pencere:g}, t_sepsis + 3] saat aralığında en az bir alarm. Erken uyarı: t_sepsis − bu aralıktaki ilk alarm (saat). "
      "'Herhangi' sütunları aralık sınırı olmadan (yatışın herhangi bir saatindeki ilk alarm; sepsisle ilgisiz çok erken alarmları da sayar). "
      "Özgüllük: hiç alarm almayan sepsissiz hasta oranı.", ""]

for yon in args.yonler:
    slug = direction_slug(yon)
    pid_ref = np.load(f"{pdir}/{slug}/hedef_test.npz")["pid"] if os.path.exists(f"{pdir}/{slug}/hedef_test.npz") else hasta_sinirlari_hamdan(yon)
    veri = {}
    for m in args.modeller:
        for s in args.seeds:
            f = f"{rd}/modeller/{m}_{slug}_seed{s}/skorlar.npz"
            if not os.path.exists(f):
                print(f"[eksik] {f}"); continue
            z = np.load(f)
            pid = z["hedef_test_pid"] if "hedef_test_pid" in z.files else pid_ref
            assert pid is not None, f"{slug}: hasta sınırları yok (processed_dir/{slug}/hedef_test.npz veya skorlar.npz içinde pid)"
            assert len(pid) == len(z["hedef_test_y"]), f"{m} {slug} seed {s}: satır sayısı pid ile uyuşmuyor"
            veri[(m, s)] = dict(y=z["hedef_test_y"].astype(np.int8), p=z["hedef_test_p"].astype(np.float64), pid=pid,
                                esik={"dogrulama": float(np.quantile(z["dogrulama_p"], 1 - args.alarm)),
                                      "uyarlanmis": float(np.quantile(z["adaptasyon_p"], 1 - args.alarm)) if "adaptasyon_p" in z.files else np.nan})
    if not veri:
        continue
    modeller = [m for m in args.modeller if any((m, s) in veri for s in args.seeds)]
    any_v = next(iter(veri.values())); y0, pid0 = any_v["y"], any_v["pid"]
    sn = H.sinirlar(pid0); n_h = len(sn) - 1; satir_hasta = np.repeat(np.arange(n_h), np.diff(sn))
    for v in veri.values():
        assert np.array_equal(v["y"], y0), "modeller arasında satır sırası/etiket farklı: eşleştirme yapılamaz"

    # tohum başına hasta düzeyinde metrikler
    tablo = {}; on = {}
    for (m, s), v in veri.items():
        for e in ("dogrulama", "uyarlanmis"):
            if not np.isfinite(v["esik"][e]): continue
            alarm = v["p"] >= v["esik"][e]
            obs, best, ina = H.hasta_faydalari(y0, alarm, pid0)
            oz = H.hasta_ozeti(y0, alarm, pid0, pencere=args.pencere)
            r = H.hasta_metrikleri(oz); r["fayda"] = H.normalize_fayda(obs, best, ina)
            rh = H.hasta_metrikleri(H.hasta_ozeti(y0, alarm, pid0))                  # pencere yok: yatışın herhangi bir saati
            r.update({f"{k}_herhangi": v for k, v in rh.items() if k.startswith(("hasta_duyarlilik", "erken_uyari"))})
            tablo.setdefault((m, e), []).append(r)
            on[(m, s, e)] = dict(obs=obs, best=best, ina=ina, oz=oz)

    # bootstrap (aynı hasta örnekleri tüm modeller için)
    W = H.bootstrap_agirliklari(n_h, args.B, args.tohum)
    boot = {}
    for m in modeller:
        seeds = [s for s in args.seeds if (m, s) in veri]
        auroc = np.zeros((args.B, len(seeds))); auprc = np.zeros_like(auroc); fay = np.full_like(auroc, np.nan); duy = np.full_like(auroc, np.nan)
        for j, s in enumerate(seeds):
            v = veri[(m, s)]; o = H.sirala(v["p"]); ys = y0[o].astype(np.float64); hs = satir_hasta[o]; son = H.grup_sinirlari(v["p"][o])
            k = on.get((m, s, "uyarlanmis"))
            for b in range(args.B):
                auroc[b, j], auprc[b, j] = H.agirlikli_auc(ys, W[b][hs], son)
                if k is not None:
                    fay[b, j] = H.normalize_fayda(k["obs"], k["best"], k["ina"], W[b])
                    sp = k["oz"]["septik"]; duy[b, j] = (W[b] * k["oz"]["yakalandi"])[sp].sum() / W[b][sp].sum()
        boot[m] = {"AUROC": auroc.mean(1), "AUPRC": auprc.mean(1), "fayda (uyarlanmış eşik)": fay.mean(1),
                   "zamanında yakalama (uyarlanmış eşik)": duy.mean(1)}
        print(f"[bootstrap] {yon} {m} bitti", flush=True)

    ys_ = {}
    md += [f"## {yon}", "", "### Hasta düzeyinde metrikler (tohum ortalaması ± std)", "",
           "| Model | Eşik | Fayda | Zamanında yakalama | Erken uyarı, medyan [ÇAA] (sa) | Hasta özgüllüğü | Yanlış alarm / 24 sa | Yakalama (herhangi) | Erken uyarı (herhangi) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for m in modeller:
        for e in ("dogrulama", "uyarlanmis"):
            rs = tablo.get((m, e))
            if not rs: continue
            f = lambda k: f"{np.mean([r[k] for r in rs]):.3f} ± {np.std([r[k] for r in rs]):.3f}"
            eu = f"{np.mean([r['erken_uyari_medyan'] for r in rs]):.1f} [{np.mean([r['erken_uyari_q1'] for r in rs]):.1f}–{np.mean([r['erken_uyari_q3'] for r in rs]):.1f}]"
            euh = f"{np.mean([r['erken_uyari_medyan_herhangi'] for r in rs]):.1f}"
            md.append(f"| {m} | {e} | {f('fayda')} | {f('hasta_duyarlilik')} | {eu} | {f('hasta_ozgulluk')} | "
                      f"{np.mean([r['yanlis_alarm_24s'] for r in rs]):.2f} | {f('hasta_duyarlilik_herhangi')} | {euh} |")
            ys_[f"{m}|{e}"] = rs
    md += ["", "### Bootstrap %95 güven aralıkları (hasta gruplu; tohum ortalaması)", "",
           "| Model | AUROC | AUPRC | Fayda (uyarlanmış eşik) | Zamanında yakalama (uyarlanmış eşik) |", "|---|---|---|---|---|"]
    ga = lambda a: f"{np.nanmean(a):.3f} [{np.nanpercentile(a, 2.5):.3f}, {np.nanpercentile(a, 97.5):.3f}]"
    for m in modeller:
        b = boot[m]; md.append(f"| {m} | {ga(b['AUROC'])} | {ga(b['AUPRC'])} | {ga(b['fayda (uyarlanmış eşik)'])} | {ga(b['zamanında yakalama (uyarlanmış eşik)'])} |")

    karsi = []
    if args.karsilastir:
        md += ["", "### Eşleştirilmiş karşılaştırma (fark = A − B; aynı bootstrap örnekleri)", "",
               "| A − B | Metrik | Fark [%95 GA] | p (iki yönlü, bootstrap) |", "|---|---|---|---|"]
        for c in args.karsilastir:
            a, b_ = c.split(":")
            if a not in boot or b_ not in boot: continue
            for k in boot[a]:
                dif = boot[a][k] - boot[b_][k]; dif = dif[np.isfinite(dif)]
                if not len(dif): continue
                p = float(min(1.0, 2 * min((dif <= 0).mean(), (dif >= 0).mean())))
                md.append(f"| {a} − {b_} | {k} | {dif.mean():+.4f} [{np.percentile(dif, 2.5):+.4f}, {np.percentile(dif, 97.5):+.4f}] | {p:.3f} |")
                karsi.append(dict(a=a, b=b_, metrik=k, fark=float(dif.mean()), ga=[float(np.percentile(dif, 2.5)), float(np.percentile(dif, 97.5))], p=p))
        md += ["", "McNemar (hasta düzeyinde doğru sınıflandırma, uyarlanmış eşik; tohum başına kesin binom p):", "",
               "| A − B | Tohum | Yalnız A doğru | Yalnız B doğru | p |", "|---|---|---|---|---|"]
        for c in args.karsilastir:
            a, b_ = c.split(":")
            for s in args.seeds:
                ka, kb = on.get((a, s, "uyarlanmis")), on.get((b_, s, "uyarlanmis"))
                if ka is None or kb is None: continue
                dogru = lambda oz: np.where(oz["septik"], oz["yakalandi"], oz["alarm_sayisi"] == 0)
                da, db = dogru(ka["oz"]), dogru(kb["oz"])
                b1, c1 = int((da & ~db).sum()), int((~da & db).sum())
                md.append(f"| {a} − {b_} | {s} | {b1} | {c1} | {mcnemar_p(b1, c1):.3g} |")
                karsi.append(dict(a=a, b=b_, metrik="mcnemar", tohum=s, yalniz_a=b1, yalniz_b=c1, p=mcnemar_p(b1, c1)))
    md.append("")
    sonuc["yonler"][yon] = {"hasta_sayisi": n_h, "septik_hasta": int(H.hasta_ozeti(y0, np.zeros(len(y0), bool), pid0)["septik"].sum()),
                            "tohum_metrikleri": ys_, "bootstrap": {m: {k: [float(np.nanmean(v)), float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]
                                                                           for k, v in boot[m].items()} for m in boot},
                            "karsilastirma": karsi}

open(f"{out}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(sonuc, open(f"{out}/ozet.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("\n".join(md))
print(f"Çıktılar: {out}")
