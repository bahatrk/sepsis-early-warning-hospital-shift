"""Hasta sayısı eşitken kaynak çeşitliliği ve kaynağın kendisi (docs/protokol_ek15_kaynak.md; SONRADAN planlandı).

Kollar: A, B (PhysioNet hastaneleri), AB (yarı yarıya), eICU (30 eğitim hastanesi), eICU1 (tek eICU hastanesi). Hepsi aynı ön işleme, aynı model ayarı, sabit 300 tur.
Değerlendirme: Ek 10 ile aynı 23 eICU hastanesi. Hiçbir seçim yapılmaz. Her koşu kaydedilir, koparsa kaldığı yerden sürer. Çıktı: ozet.md (yalnızca toplu sonuç).
Kullanım: python scripts/31_kaynak_deneyi.py --aralik <json> --onbellek <npz; _test.npz ve .json yanında> --physionet <klasör> --cikti <klasör>
"""
import argparse, importlib.util, json, os, pathlib, time
import numpy as np, lightgbm as lgb, yaml
from sepsis.data.loader import find_patient_files, read_patient
from sepsis.data.preprocess import feature_names, load_params, transform
from sepsis.evaluation import hasta as H

KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b27", KOK / "scripts/27_hastane_sayisi.py"); b27 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b27); b23, b20, NV = b27.b23, b27.b20, b27.NV
KAYNAK, KOL, BOY, TUR, B_SAY = ("A", "B", "AB", "eICU", "eICU1"), ("K0", "K1"), (282, 1106, 4424, 17696), 300, 2000
OLCUT = ("AUROC", "Aynı yatış saatinde AUROC", "Yakalama (24 saatte 1 yanlış alarm)")


def physionet(klasor, ar, p, dosya):
    """A ve B'nin bütün hastaları, eICU ile AYNI ölçekleme parametreleri ve değer aralığıyla; önbelleğe yazılır"""
    if os.path.exists(dosya): Z = np.load(dosya); return {k: Z[k] for k in Z.files}
    dos = find_patient_files(klasor); ids = sorted(dos); print(f"PhysioNet: {sum(i[0] == 'A' for i in ids)} A, {sum(i[0] == 'B' for i in ids)} B hastası okunuyor", flush=True); X, y, uz, t0 = [], [], [], time.time()
    for j, i in enumerate(ids):
        f = b20.temizle(read_patient(dos[i], uyum=True), ar); X.append(transform(f, p)); y.append(f.SepsisLabel.to_numpy(np.int8)); uz.append(len(f))
        if (j + 1) % 10000 == 0: print(f"  {j + 1}/{len(ids)} ({(time.time() - t0) / 60:.1f} dk)", flush=True)
    uz = np.array(uz); D = dict(X=np.vstack(X), y=np.concatenate(y), pid=np.repeat(np.arange(len(ids)), uz), saat=np.concatenate([np.arange(n) for n in uz]), hid=np.repeat([-1 if i[0] == "A" else -2 for i in ids], uz), uy=np.zeros(uz.sum(), bool))
    np.savez(dosya + ".tmp.npz", **D); os.replace(dosya + ".tmp.npz", dosya); return D


def hazirla(D, names, tut, parca=400_000):
    """öznitelikler parça parça (bellek), yalnızca tut satırları; pid 0'dan yeniden numaralanır"""
    s = H.sinirlar(D["pid"]); F = None; on = i = 0
    while i < len(s) - 1:
        j = max(i + 1, int(np.searchsorted(s, s[i] + parca, side="right")) - 1); q = slice(s[i], s[j]); f = b20.ozellik({"X": D["X"][q], "saat": D["saat"][q]}, names)[0][tut[q]]
        if F is None: F = np.empty((int(tut.sum()), f.shape[1]), np.float32)
        F[on:on + len(f)] = f; on += len(f); i = j
    assert on == len(F); R = {k: D[k][tut] for k in ("y", "pid", "saat", "hid")}; R["pid"] = np.unique(R["pid"], return_inverse=True)[1]; R["F"] = F; return R


def saat_ciftleri(y, p, h, saat, nh):
    """aynı yatış saatindeki çiftler, hastane x hastane: C[i, j] = i'nin sepsisli saati j'nin sepsissiz saatinden yüksek (eşitlik 1/2); N = çift sayısı"""
    C, N = np.zeros((nh, nh)), np.zeros((nh, nh)); o = np.lexsort((p, saat)); y, p, h, s = y[o], p[o], h[o], H.sinirlar(saat[o])
    for a, b in zip(s[:-1], s[1:]):
        poz = np.flatnonzero(y[a:b] == 1)
        if len(poz) in (0, b - a): continue
        q = p[a:b]; neg = np.zeros((b - a + 1, nh)); neg[np.arange(1, b - a + 1), h[a:b]] = y[a:b] == 0; neg = np.cumsum(neg, 0)
        np.add.at(C, h[a:b][poz], (neg[np.searchsorted(q, q[poz], "left")] + neg[np.searchsorted(q, q[poz], "right")]) / 2); np.add.at(N, h[a:b][poz], np.broadcast_to(neg[-1], (len(poz), nh)))
    return C, N


def olcutler(Z, W):
    a, e = b27.olcut(Z, W); g = lambda M: ((W @ M) * W).sum(1); return np.stack([a, g(Z["C"]) / np.maximum(g(Z["S"]), 1e-12), e])


def plan(boy, havuz, boylar, cekim):
    """(kaynak, M, çekim, tek hastanenin numarası) listesi; eICU1 yalnızca en az 5 hastane M yatışa sahipse (Ek 10 ile aynı kural)"""
    ad = sorted(boy, key=lambda h: (-boy[h], h)); L = []
    for M in boylar:
        n = cekim if M <= 4424 else max(2, cekim // 2)
        for k in KAYNAK[:4]:
            if min(havuz["A"], havuz["B"]) * 2 >= M if k == "AB" else havuz[k] >= M: L += [(k, M, c, None) for c in range(n)]
        uy = [h for h in ad if boy[h] >= M][:n]
        if len(uy) >= 5: L += [("eICU1", M, c, int(h)) for c, h in enumerate(uy)]
    return L


def ozet(L, yol, nh, say):
    r = np.random.default_rng(0); W = np.stack([np.ones(nh)] + [np.bincount(r.integers(0, nh, nh), minlength=nh) for _ in range(B_SAY)]).astype(float); O = {}
    for k in KOL:
        for kay, M in dict.fromkeys(x[:2] for x in L):
            A = np.stack([olcutler(np.load(yol(*x, k)), W) for x in L if x[:2] == (kay, M)]); c = np.vstack([np.arange(len(A)), r.integers(0, len(A), (B_SAY, len(A)))]); O[k, kay, M] = np.stack([A[c[b], :, b].mean(0) for b in range(B_SAY + 1)], 1)
    f = lambda x, g=95: f"{x[0]:+.4f} [{np.percentile(x[1:], (100 - g) / 2):+.4f}; {np.percentile(x[1:], (100 + g) / 2):+.4f}]"; Ms = sorted({x[1] for x in L}); md = []
    ort = lambda k, kay, ms: np.mean([O[k, kay, M] for M in ms], 0); tam = [M for M in Ms if all((KOL[0], q, M) in O for q in KAYNAK[:4])]; bir = [M for M in Ms if (KOL[0], "eICU1", M) in O and M in tam]
    md += ["", "## Ana karşılaştırmalar", "", f"{len(tam)} boyutun ortalaması ({', '.join(map(str, tam))} yatış). Birincil ikisinde %97,5, diğerlerinde %95 güven aralığı.", "", "| Karşılaştırma | Yöntem | " + " | ".join(OLCUT) + " |", "|---|---|---|---|---|"]
    for k in KOL:
        X = {q: ort(k, q, tam) for q in KAYNAK[:4]}; b = k == "K0"
        for ad, d, bi in (("S1: A+B − tek kaynak ortalaması", X["AB"] - (X["A"] + X["B"]) / 2, b), ("S2: eICU − A+B", X["eICU"] - X["AB"], b), ("A+B − A", X["AB"] - X["A"], 0), ("A+B − B", X["AB"] - X["B"], 0), ("eICU − A", X["eICU"] - X["A"], 0), ("eICU − B", X["eICU"] - X["B"], 0)):
            md.append(f"| {ad}{' **← birincil**' if bi else ''} | {k} | " + " | ".join(f(d[i], 97.5 if bi else 95) for i in range(3)) + " |")
        if bir:
            for ad, x, z in (("eICU (30 hastane) − tek eICU hastanesi", "eICU", "eICU1"), ("tek eICU hastanesi − A+B", "eICU1", "AB")): d = ort(k, x, bir) - ort(k, z, bir); md.append(f"| {ad}; yalnızca {', '.join(map(str, bir))} | {k} | " + " | ".join(f(d[i]) for i in range(3)) + " |")
    for i, ad in enumerate(OLCUT):
        for k in KOL:
            md += ["", f"## {ad}, {k}", "", "| Yatış | " + " | ".join(KAYNAK) + " |", "|---|" + "---|" * len(KAYNAK)]
            md += [f"| {M} | " + " | ".join(f"{O[k, q, M][i][0]:.3f} [{np.percentile(O[k, q, M][i][1:], 2.5):.3f}; {np.percentile(O[k, q, M][i][1:], 97.5):.3f}]" if (k, q, M) in O else "–" for q in KAYNAK) + " |" for M in Ms]
    u = max(tam); md += ["", f"## Kaç eICU yatışı {u} PhysioNet yatışına denk? (K0; eICU'nun M yatışı − A+B'nin {u} yatışı)", "", "| eICU yatışı | " + " | ".join(OLCUT) + " |", "|---|---|---|---|"] + [f"| {M} | " + " | ".join(f(O["K0", "eICU", M][i] - O["K0", "AB", u][i]) for i in range(3)) + " |" for M in Ms if ("K0", "eICU", M) in O]
    md += ["", "## Eğitim kümeleri (çekimlerin ortalaması)", "", "| Kaynak | Yatış | Çekim | Sepsisli yatış | Yatış başına saat |", "|---|---|---|---|---|"]
    for q, M in dict.fromkeys(x[:2] for x in L): v = np.array([say[x] for x in L if x[:2] == (q, M)]); md.append(f"| {q} | {M} | {len(v)} | {v[:, 0].mean():.0f} | {v[:, 1].mean() / M:.0f} |")
    return md


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); [ap.add_argument(x, required=True) for x in ("--aralik", "--onbellek", "--physionet", "--cikti")]; [ap.add_argument(x) for x in ("--moor-psv", "--haric")]
    ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv")); ap.add_argument("--boylar", type=int, nargs="+", default=list(BOY)); ap.add_argument("--cekim", type=int, default=10); ap.add_argument("--prova", action="store_true", help="küçük yapay veride kod denemesi; PhysioNet hasta sayısı denetlenmez"); a = ap.parse_args()
    eks = [f for f in (a.aralik, a.onbellek, a.onbellek + ".json", a.onbellek.replace(".npz", "_test.npz")) if not os.path.exists(f)]
    if eks: raise SystemExit("dosya bulunamadı: " + ", ".join(eks))
    os.makedirs(a.cikti, exist_ok=True); t0 = time.time(); names = feature_names(True); cfg = yaml.safe_load(open(KOK / "configs/default.yaml", encoding="utf-8"))["gbm"]; par = load_params(a.onbellek + ".json")
    P = physionet(a.physionet, json.load(open(a.aralik)), par, a.onbellek.replace(".npz", "_physionet.npz")); nA, nB = (len(np.unique(P["pid"][P["hid"] == x])) for x in (-1, -2))
    if not a.prova and (nA, nB) != (20336, 20000): raise SystemExit(f"PhysioNet hasta sayısı beklenen değil: A {nA} (20336), B {nB} (20000)")
    P = hazirla(P, names, b20.gecerli(P)); print(f"PhysioNet hazır: A {nA}, B {nB} hasta ({(time.time() - t0) / 60:.1f} dk)", flush=True)
    E, D = b20.veri(None, None, None, a.onbellek); E = hazirla(E, names, b20.gecerli(E)); T = b27.test_verisi(a, a.onbellek.replace(".npz", "_test.npz")); T["pid"] = T["pid"] + D["pid"].max() + 1; V = {k: np.concatenate([D[k], T[k]]) for k in D}; del D, T; V = hazirla(V, names, ~V["uy"] & b20.gecerli(V))
    if set(np.unique(E["hid"])) & set(np.unique(V["hid"])): raise SystemExit("eğitim ve değerlendirme hastaneleri kesişiyor")
    y, pid, saat = V["y"].astype(int), V["pid"], V["saat"]; hu, h = np.unique(V["hid"], return_inverse=True); nh = len(hu); z = H.sinirlar(pid); se = np.maximum.reduceat(y, z[:-1]) > 0; ns = ~np.repeat(se, np.diff(z)); he = h[z[:-1]][se]
    Q = {"P": P, "E": E}; sn = {k: H.sinirlar(q["pid"]) for k, q in Q.items()}; hs = {k: q["hid"][sn[k][:-1]] for k, q in Q.items()}; boy = {int(x): int(n) for x, n in zip(*np.unique(hs["E"], return_counts=True))}
    L = plan(boy, {"A": nA, "B": nB, "eICU": len(hs["E"])}, a.boylar, a.cekim); yol = lambda q, M, c, _, k: f"{a.cikti}/{q}_{M}_c{c}_{k}.npz"; say = {}
    print(f"eICU eğitim havuzu {len(boy)} hastane, {len(hs['E'])} yatış | değerlendirme {nh} hastane, {len(z) - 1} yatış, {se.sum()} sepsisli | {len(L) * len(KOL)} koşu | hazırlık {(time.time() - t0) / 60:.1f} dk", flush=True); t1, yap, kal = time.time(), 0, sum(x[1] for x in L if not all(os.path.exists(yol(*x, k)) for k in KOL)); top = 0
    for no, x in enumerate(L):
        q, M, c, tek = x; r = np.random.default_rng([20270102, KAYNAK.index(q), M, c]); d = "E" if q.startswith("eICU") else "P"; hv = lambda *i: np.flatnonzero(np.isin(hs[d], i)); al = lambda i, n: r.choice(i, n, replace=False)
        sec = np.sort({"A": lambda: al(hv(-1), M), "B": lambda: al(hv(-2), M), "AB": lambda: np.r_[al(hv(-1), M // 2), al(hv(-2), M - M // 2)], "eICU": lambda: al(np.arange(len(hs["E"])), M), "eICU1": lambda: al(hv(tek), M)}[q]())
        i = np.concatenate([np.arange(sn[d][j], sn[d][j + 1]) for j in sec]); ye = Q[d]["y"][i]; say[x] = (int((np.add.reduceat(ye, np.r_[0, np.cumsum(sn[d][sec + 1] - sn[d][sec])[:-1]].astype(int)) > 0).sum()), len(i))
        if all(os.path.exists(yol(*x, k)) for k in KOL): continue
        p = dict(objective="binary", learning_rate=cfg["lr"], num_leaves=cfg["num_leaves"], max_depth=cfg["max_depth"], min_child_samples=max(100, round(cfg["min_child_samples"] * len(i) / b27.TAM_SAAT)), feature_fraction=cfg["feature_fraction"],
                 bagging_fraction=cfg["bagging_fraction"], bagging_freq=1, lambda_l2=cfg["lambda_l2"], max_bin=cfg.get("max_bin", 63), seed=1000 * c, n_jobs=os.cpu_count(), verbose=-1, deterministic=True, force_row_wise=True); au = []
        for k in KOL:
            s = slice(None) if k == "K0" else slice(None, -3 * NV); b = lgb.train(p, lgb.Dataset(Q[d]["F"][i][:, s], label=ye, params=p), num_boost_round=TUR); pt = b.predict(V["F"][:, s], raw_score=True).astype(np.float32)
            if np.ptp(pt) == 0: raise SystemExit(f"model hiç bölünme yapmadı: {x} {k}")
            Z = b27.histogram(y, pt, h, nh, b23.pencere_en_cok(y, pid, pt), he, ns); C, S = saat_ciftleri(y, pt, h, saat, nh); au.append(olcutler({**Z, "C": C, "S": S}, np.ones((1, nh)))[:2, 0])
            np.savez_compressed(yol(*x, k) + ".tmp.npz", **{u: v.astype(np.int32) for u, v in Z.items()}, C=C, S=S); os.replace(yol(*x, k) + ".tmp.npz", yol(*x, k))
        yap += 1; top += M; print(f"[{no + 1}/{len(L)}] {q} {M} yatış, çekim {c}: AUROC K0 {au[0][0]:.3f} K1 {au[1][0]:.3f} | aynı saatte {au[0][1]:.3f} {au[1][1]:.3f}", flush=True)
        if yap % 20 == 0: print(f"   geçen süre {(time.time() - t1) / 60:.0f} dk; iş yükünün %{100 * top / kal:.0f}'i bitti", flush=True)
    md = ["# Hasta sayısı eşitken: kaynak çeşitliliği mi, kaynağın kendisi mi?", "", f"Sonradan planlandı (Ek 15). Değerlendirme: eğitime girmeyen {nh} eICU hastanesi, {len(z) - 1} yatış, {se.sum()} sepsisli; {len(L)} eğitim kümesi. Güven aralığı: değerlendirme hastaneleri ve eğitim çekimleri birlikte yeniden örneklendi (B = {B_SAY}).",
          "K0: ölçüm sütunlarıyla, K1: ölçüm sütunları olmadan. A, B: PhysioNet hastaneleri; A+B: yarı yarıya; eICU: 30 eğitim hastanesi; eICU1: tek eICU hastanesi."] + ozet(L, yol, nh, say)
    open(f"{a.cikti}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md)); print(f"toplam {(time.time() - t0) / 60:.0f} dk")
