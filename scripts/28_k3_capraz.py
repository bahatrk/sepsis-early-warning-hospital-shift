"""K2'nin parmak izi denetimi ve K3 (docs/protokol_eicu_ek11.md). Yalnızca 30 eğitim + 8 doğrulama hastanesi; 15 test hastanesi OKUNMAZ.

Hastane gruplu 5 katlı çapraz doğrulama, 2 bölme; dışarıda kalan hastanede beklenen değerler rastgele %30 etiketsiz hastadan. Tur sayısı 300, seçim yok.
Kullanım: python scripts/28_k3_capraz.py --onbellek <uc_kol_onbellek_ek5.npz> --cikti <klasör>
"""
import argparse, importlib.util, os, pathlib, time
import numpy as np, lightgbm as lgb, yaml
from sklearn.metrics import roc_auc_score
from sepsis.data.preprocess import feature_names
from sepsis.evaluation import hasta as H
from sepsis.models import olcum_duzeltme as OD, olcum_sira as OS

KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b27", KOK / "scripts/27_hastane_sayisi.py"); b27 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b27); b20, b23, NV = b27.b20, b27.b23, b27.NV
KOL, KAT, BOLME, TUR, B_SAY = ("K0", "K1", "K2", "K3"), 5, 2, 300, 2000


def birlesik(L, W):
    """katların birleşik ölçütü: yalnızca aynı kattaki (aynı modelin) çiftleri; eşik kat başına. (AUROC, yakalama)"""
    u = pn = yk = e = 0
    for Z in L:
        P, N, E, R = (W @ Z[k].astype(float) for k in "PNER"); u = u + (P * (np.cumsum(N, 1) - N / 2)).sum(1); pn = pn + P.sum(1) * N.sum(1)
        R, E = np.cumsum(R[:, ::-1], 1), np.cumsum(E[:, ::-1], 1); j = np.maximum((R <= R[:, -1:] / 24).sum(1) - 1, 0); yk = yk + E[np.arange(len(W)), j]; e = e + E[:, -1]
    return np.stack([u / np.maximum(pn, 1e-12), yk / np.maximum(e, 1e-12)])


def uyarlama_sec(hs, r, oran=.30):
    """hastane başına rastgele %30 etiketsiz hasta, en az 1 (yatış başına maske)"""
    o = np.zeros(len(hs), bool)
    for h in np.unique(hs): i = np.flatnonzero(hs == h); o[r.choice(i, max(1, round(oran * len(i))), replace=False)] = True
    return o


def parmak_izi(X, hid, yari, r, ust=2000):
    """tek bir saatin ölçüm sütunlarından hastaneyi bilme: hastane başına dengeli doğruluk (hastaların yarısında eğitilir, öbür yarısında sınanır)"""
    u, h = np.unique(hid, return_inverse=True); al = lambda m: np.concatenate([r.permutation(np.flatnonzero(m & (h == i)))[:ust] for i in range(len(u))]); a, b = al(yari), al(~yari)
    m = lgb.train(dict(objective="multiclass", num_class=len(u), num_leaves=8, learning_rate=.05, min_child_samples=50, max_bin=255, verbose=-1, n_jobs=os.cpu_count(), seed=0), lgb.Dataset(X[a], h[a]), 40); d = m.predict(X[b]).argmax(1) == h[b]
    return float(np.mean([d[h[b] == i].mean() for i in np.unique(h[b])])), 1 / len(u)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--onbellek", required=True); ap.add_argument("--cikti", required=True); a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True); t0 = time.time()
    cfg = yaml.safe_load(open(KOK / "configs/default.yaml", encoding="utf-8"))["gbm"]; E, D = b20.veri(None, None, None, a.onbellek); D["pid"] = D["pid"] + E["pid"].max() + 1; V = {k: np.concatenate([E[k], D[k]]) for k in E}; del E, D
    F = b20.ozellik(V, feature_names(True))[0]; del V["X"]; V["uy"] = np.zeros(len(V["y"]), bool); g = b20.gecerli(V); s = H.sinirlar(V["pid"]); hs = V["hid"][s[:-1]]; hu = np.unique(hs); r = np.random.default_rng(20270111); uyh = uyarlama_sec(hs, r); uy = np.repeat(uyh, np.diff(s)); nh = len(hu); hx = np.searchsorted(hu, V["hid"])
    M, sr, c6, taban = F[:, -3 * NV:-2 * NV], F[:, -2 * NV:-NV], F[:, -NV:], F[:, :-3 * NV]; print(f"{nh} hastane, {len(hs)} yatış | hazırlık {(time.time() - t0) / 60:.1f} dk", flush=True)
    G = OD.genel(M, sr, V["saat"]); X2 = OD.duzelt(M, sr, c6, V["saat"], V["hid"], OD.hastane(M, sr, V["saat"], V["hid"], G)); X3 = OS.sira(sr, c6, V["saat"], V["hid"], V["pid"], OS.dagilim(sr, c6, V["saat"], V["hid"])); yari = np.repeat(r.random(len(hs)) < .5, np.diff(s))
    iz = {k: parmak_izi(X, V["hid"], yari, np.random.default_rng(0)) for k, X in (("K0", F[:, -3 * NV:]), ("K2", X2), ("K3", X3))}; del X2, X3
    print("parmak izi (tek saatten hastaneyi bilme): " + ", ".join(f"{k} %{100 * v[0]:.1f}" for k, v in iz.items()) + f" | şans %{100 / nh:.1f}", flush=True); fark = {k: [] for k in KOL}; t1 = time.time(); yap = 0
    for b in range(BOLME):
        kat = np.random.default_rng([20270111, b]).permutation(nh) % KAT
        for f in range(KAT):
            dis = kat[hx] == f; ic = ~dis; yol = lambda k: f"{a.cikti}/s2_b{b}_f{f}_{k}.npz"
            if not all(os.path.exists(yol(k)) for k in KOL):
                e, z = ic & g, dis & ~uy & g; u = dis & uy; y, pid = V["y"][z].astype(int), V["pid"][z]; q = H.sinirlar(pid); se = np.maximum.reduceat(y, q[:-1]) > 0; ns = ~np.repeat(se, np.diff(q)); he = hx[z][q[:-1]][se]; ye = V["y"][e].astype(int)
                G = OD.genel(M[ic], sr[ic], V["saat"][ic]); B = OD.hastane(M[ic], sr[ic], V["saat"][ic], V["hid"][ic], G); B.update(OD.hastane(M[u], sr[u], V["saat"][u], V["hid"][u], G)); De = OS.dagilim(sr[ic], c6[ic], V["saat"][ic], V["hid"][ic]); Dz = OS.dagilim(sr[u], c6[u], V["saat"][u], V["hid"][u], De["G"])
                p = dict(objective="binary", learning_rate=cfg["lr"], num_leaves=cfg["num_leaves"], max_depth=cfg["max_depth"], min_child_samples=max(100, round(cfg["min_child_samples"] * e.sum() / b27.TAM_SAAT)), feature_fraction=cfg["feature_fraction"], bagging_fraction=cfg["bagging_fraction"], bagging_freq=1,
                         lambda_l2=cfg["lambda_l2"], max_bin=cfg.get("max_bin", 63), seed=10 * b + f, n_jobs=os.cpu_count(), verbose=-1, deterministic=True, force_row_wise=True)
                def matris(k, m, son, dag):
                    if k == "K0": return F[son]
                    if k == "K1": return taban[son]
                    x = OD.duzelt(M[m], sr[m], c6[m], V["saat"][m], V["hid"][m], B) if k == "K2" else OS.sira(sr[m], c6[m], V["saat"][m], V["hid"][m], V["pid"][m], dag); return np.hstack([taban[son], x[son[m]]])
                for k in KOL:
                    if os.path.exists(yol(k)): continue
                    Xe = matris(k, ic, e, De); m = lgb.train(p, lgb.Dataset(Xe, label=ye, params=p), TUR); ae = roc_auc_score(ye, m.predict(Xe)); del Xe; x = m.predict(matris(k, dis & ~uy, z, Dz)).astype(np.float32)
                    np.savez_compressed(yol(k) + ".tmp.npz", **{o: v.astype(np.int32) for o, v in b27.histogram(y, x, hx[z], nh, b23.pencere_en_cok(y, pid, x), he, ns).items()}, egitim=ae, dis=roc_auc_score(y, x)); os.replace(yol(k) + ".tmp.npz", yol(k))
                yap += 1; kl = BOLME * KAT - (b * KAT + f + 1); print(f"[bölme {b + 1} kat {f + 1}] " + " ".join(f"{k} {float(np.load(yol(k))['dis']):.3f}" for k in KOL) + f" | kalan ~{(time.time() - t1) / yap * kl / 60:.0f} dk", flush=True)
            for k in KOL: Z = np.load(yol(k)); fark[k].append((float(Z["egitim"]), float(Z["dis"])))
    r = np.random.default_rng(0); W = np.stack([np.ones(nh)] + [np.bincount(r.integers(0, nh, nh), minlength=nh) for _ in range(B_SAY)]).astype(float)
    A = {k: np.mean([birlesik([np.load(f"{a.cikti}/s2_b{b}_f{f}_{k}.npz") for f in range(KAT)], W) for b in range(BOLME)], 0) for k in KOL}; ga = lambda x, d=4: f"{x[0]:+.{d}f} [{np.percentile(x[1:], 2.5):+.{d}f}, {np.percentile(x[1:], 97.5):+.{d}f}]"
    md = ["# K2'nin parmak izi ve K3", "", f"{nh} eğitim ve doğrulama hastanesi, {len(hs)} yatış; hastane gruplu {KAT} katlı çapraz doğrulama, {BOLME} bölme. Test hastaneleri okunmadı. %95 GA: hastane gruplu bootstrap (B = {B_SAY}).", "",
          "| Kol | Tek saatten hastaneyi bilme | Eğitim AUROC | Dış hastane AUROC | Fark | Birleşik AUROC | Yakalama (24 saatte 1 yanlış alarm) |", "|---|---|---|---|---|---|---|"]
    for k in KOL: q = np.mean(fark[k], 0); md.append(f"| {k} | {f'%{100 * iz[k][0]:.1f}' if k in iz else '–'} | {q[0]:.4f} | {q[1]:.4f} | {q[0] - q[1]:.4f} | {A[k][0, 0]:.4f} | {A[k][1, 0]:.4f} |")
    md += ["", f"Şans düzeyi: %{100 / nh:.1f}", "", "| Karşılaştırma | AUROC farkı | Yakalama farkı |", "|---|---|---|"] + [f"| {x} − {z} | {ga(A[x][0] - A[z][0])}{' **← birincil**' if (x, z) == ('K3', 'K0') else ''} | {ga(A[x][1] - A[z][1])} |" for x, z in (("K3", "K0"), ("K3", "K2"), ("K3", "K1"), ("K2", "K0"), ("K0", "K1"))]
    open(f"{a.cikti}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md)); print(f"toplam {(time.time() - t0) / 60:.0f} dk")
