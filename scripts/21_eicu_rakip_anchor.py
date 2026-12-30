"""Rakip yöntem 1: anchor boosting (Londschien vd., 2026; yazarların 'anchorboosting' paketi). docs/protokol_eicu.md, Bölüm 3.

Çapa (anchor) = hastane kimliği (30 eğitim hastanesi, one-hot). Öznitelikler K0 ile aynı (ölçüm sütunları olduğu gibi). Ağaç ayarları K0–K2 ile aynı;
yalnızca kayıp farklıdır (probit çapa kaybı). min_gain_to_split = 0,1 yazarların önerisidir.
gamma {1, 2, 4, 8} içinden tohum 0 ile, tur sayısı (en çok 1000, 10'ar) her koşuda doğrulama AUPRC'siyle seçilir; gamma = 1 çapa cezası yok demektir.
Kilitli test hastaneleri okunmaz.

Kullanım: python scripts/21_eicu_rakip_anchor.py --moor-psv <..> --haric <..> --cikti <klasör> [--onbellek <dosya.npz>]
"""
import argparse, importlib.util, json, os, pathlib, time
import numpy as np, pandas as pd, yaml
from sklearn.metrics import roc_auc_score, average_precision_score
from sepsis.data.preprocess import feature_names

KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b20", KOK / "scripts/20_eicu_uc_kol.py"); b20 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b20)


def veri(psv, haric, bolme, onbellek=None):
    """eğitim ve doğrulama satırları (X, y, pid, saat, hid, uy); önbellek varsa oradan. Kilitli test yüklenmez."""
    if onbellek and os.path.exists(onbellek):
        Z = np.load(onbellek); return tuple({k[2:]: Z[k] for k in Z.files if k.startswith(o)} for o in ("e_", "d_"))
    K = b20.kohort(psv, haric, bolme); Ke, Kd = K[K.grup == "egitim"], K[K.grup == "dogrulama"]
    E, params = b20.yukle(Ke, psv, None); D, _ = b20.yukle(Kd, psv, params)
    if onbellek: np.savez(onbellek, **{f"e_{k}": v for k, v in E.items()}, **{f"d_{k}": v for k, v in D.items()})
    return E, D


def egit(Fe, ye, A, Fd, yd, cfg, gamma, tohum, tur=1000, adim=10):
    from anchorboosting import AnchorBooster
    m = AnchorBooster(gamma=gamma, objective="binary", num_boost_round=tur, learning_rate=cfg["lr"], max_depth=cfg["max_depth"], num_leaves=cfg["num_leaves"],
                      min_child_samples=cfg["min_child_samples"], feature_fraction=cfg["feature_fraction"], bagging_fraction=cfg["bagging_fraction"], bagging_freq=1,
                      min_gain_to_split=0.1, max_bin=cfg.get("max_bin", 63), seed=tohum, num_threads=cfg["threads"], verbose=-1,
                      dataset_params={"params": {"max_bin": cfg.get("max_bin", 63), "min_data_in_leaf": cfg["min_child_samples"], "verbose": -1}})
    m.fit(Fe, ye.astype(np.int64), Z=A); b, n = m.booster_, m.booster_.num_trees()
    f, eg = np.zeros(len(yd)), []
    for i in range(0, n, adim):
        k = min(adim, n - i); f += b.predict(Fd, start_iteration=i, num_iteration=k, raw_score=True); eg.append((i + k, float(average_precision_score(yd, f))))
    it = max(eg, key=lambda t: t[1])[0]
    return m, it, eg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--moor-psv", required=True); ap.add_argument("--haric", required=True); ap.add_argument("--cikti", required=True); ap.add_argument("--onbellek")
    ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv")); ap.add_argument("--tohumlar", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--gamalar", type=float, nargs="+", default=[1, 2, 4, 8]); ap.add_argument("--deneme", action="store_true")
    a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True); t0 = time.time()
    cfg = yaml.safe_load(open(KOK / "configs/default.yaml", encoding="utf-8"))["gbm"]; cfg["threads"] = os.cpu_count(); tur = 1000
    if a.deneme: cfg["min_child_samples"] = 50; tur = 60
    E, D = veri(a.moor_psv, a.haric, a.bolme, a.onbellek); names = feature_names(True)
    Fe, _ = b20.ozellik(E, names); Fd, _ = b20.ozellik(D, names); dg = ~D["uy"]; Fd = Fd[dg]; ye, yd = E["y"], D["y"][dg]
    hs, hi = np.unique(E["hid"], return_inverse=True); A = np.eye(len(hs))[hi]
    print(f"veri hazır ({(time.time() - t0) / 60:.1f} dk): eğitim {Fe.shape}, {len(hs)} hastane; doğrulama {len(yd)} saat, {len(np.unique(D['hid']))} hastane", flush=True)

    def kos(g, s):
        o = f"{a.cikti}/anchor_g{g:g}_s{s}"
        if os.path.exists(f"{o}/meta.json"): return json.load(open(f"{o}/meta.json", encoding="utf-8"))
        t1 = time.time(); m, it, eg = egit(Fe, ye, A, Fd, yd, cfg, g, s, tur); os.makedirs(o, exist_ok=True)
        pe, pd_ = (m.booster_.predict(F, num_iteration=it, raw_score=True) + m.init_score_ for F in (Fe, Fd))                      # probit ölçeğinde skor
        r = dict(kol="anchor", gamma=g, tohum=s, tur=int(it), init=float(m.init_score_), egitim_auroc=roc_auc_score(ye, pe), dog_auroc=roc_auc_score(yd, pd_),
                 egitim_auprc=average_precision_score(ye, pe), dog_auprc=average_precision_score(yd, pd_), esik_dogrulama=float(np.quantile(pd_, .95)), dakika=(time.time() - t1) / 60)
        m.booster_.save_model(f"{o}/model.txt", num_iteration=it); np.savez_compressed(f"{o}/skor_dogrulama.npz", y=yd, p=pd_.astype(np.float32), pid=D["pid"][dg], hid=D["hid"][dg])
        json.dump(eg, open(f"{o}/egri.json", "w")); json.dump(r, open(f"{o}/meta.json", "w", encoding="utf-8"), indent=1)
        print(f"gamma {g:g} s{s}: tur {it}, AUROC {r['egitim_auroc']:.3f}/{r['dog_auroc']:.3f}, AUPRC {r['egitim_auprc']:.3f}/{r['dog_auprc']:.3f} ({r['dakika']:.1f} dk)", flush=True)
        return r

    G = [kos(g, 0) for g in a.gamalar]; g = max(G, key=lambda r: r["dog_auprc"])["gamma"]
    T = pd.DataFrame([kos(g, s) for s in a.tohumlar]); f = lambda c: f"{T[c].mean():.4f} ± {T[c].std():.4f}"
    md = ["# Rakip 1: anchor boosting, eğitim ve doğrulama (kilitli test açılmadı)", "", "| gamma (tohum 0) | Tur | Doğrulama AUROC | Doğrulama AUPRC |", "|---|---|---|---|"]
    md += [f"| {r['gamma']:g} | {r['tur']} | {r['dog_auroc']:.4f} | {r['dog_auprc']:.4f} |" for r in G]
    md += ["", f"Seçilen gamma: **{g:g}** (doğrulama AUPRC).", "", "| Kol | Tur | Eğitim AUROC | Doğrulama AUROC | Eğitim AUPRC | Doğrulama AUPRC |", "|---|---|---|---|---|---|",
           f"| anchor boosting ({len(T)} tohum) | {T.tur.min()}–{T.tur.max()} | {f('egitim_auroc')} | {f('dog_auroc')} | {f('egitim_auprc')} | {f('dog_auprc')} |"]
    json.dump({"gamma": g}, open(f"{a.cikti}/secim.json", "w")); open(f"{a.cikti}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md)); print(f"toplam {(time.time() - t0) / 60:.0f} dk")
