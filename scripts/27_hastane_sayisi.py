"""Kaç hastaneyle eğitince ölçüm sütunları işe yarar? (docs/protokol_eicu_ek9.md; kilitli test açıldıktan SONRA planlandı)
--izgara: hasta sayısı mı hastane sayısı mı? (docs/protokol_eicu_ek10.md)

Eğitim: 30 eğitim hastanesinden alt kümeler. Değerlendirme: eğitime hiç girmeyen 23 hastane (8 doğrulama + 15 test), uyarlama hastaları hariç.
esit : toplam yatış sayısı M sabit, hastane sayısı 1, 3, 10, 30 (birincil)  |  dogal : seçilen hastanelerin bütün yatışları (ikincil)
Tur sayısı sabit (300); hiçbir seçim yapılmaz. Her koşu kaydedilir, koparsa kaldığı yerden sürer. Çıktı: ozet.md (yalnızca toplu sonuç).
Kullanım: python scripts/27_hastane_sayisi.py --moor-psv <..> --haric <..> --aralik <json> --onbellek <npz> --cikti <klasör>
"""
import argparse, importlib.util, json, os, pathlib, time
import numpy as np, lightgbm as lgb, yaml
from sepsis.data.loader import read_patient
from sepsis.data.preprocess import feature_names, load_params, transform
from sepsis.evaluation import hasta as H
from sepsis.models import olcum_duzeltme as OD

KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b23", KOK / "scripts/23_eicu_kilitli_test.py"); b23 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b23); b20 = b23.b20; NV = b20.NV
SAYI, CEKIM, TEKRAR, TUR, EK_TUR, NB, B_SAY = (1, 3, 10, 30), 10, 2, 300, (100, 600), 4000, 2000
KOL = ("K0", "K1", "K2"); TAM_SAAT = 1_062_254            # 30 hastanenin eğitim saati; yaprak alt sınırı satır sayısıyla orantılı küçülür


def test_verisi(a, dosya):
    """15 test hastanesinin ön işlenmiş satırları; önbelleğe yazılır (yalnızca Drive'da kalır)"""
    if os.path.exists(dosya): Z = np.load(dosya); return {k: Z[k] for k in Z.files}
    K = b20.kohort(a.moor_psv, a.haric, a.bolme); K = K[K.grup == "test"].reset_index(drop=True); ar = json.load(open(a.aralik)); p = load_params(a.onbellek + ".json")
    F = [b20.temizle(read_patient(f"{a.moor_psv}/psv/p{i}.psv", uyum=True), ar) for i in K.patientunitstayid]; uz = np.array([len(f) for f in F])
    T = dict(X=np.vstack([transform(f, p) for f in F]), y=np.concatenate([f.SepsisLabel.to_numpy(np.int8) for f in F]), pid=np.repeat(np.arange(len(F)), uz), saat=np.concatenate([np.arange(n) for n in uz]),
             hid=np.repeat(K.hospitalid.to_numpy(), uz), uy=np.repeat(K.uy.to_numpy(), uz)); np.savez(dosya + ".tmp.npz", **T); os.replace(dosya + ".tmp.npz", dosya); return T


def dagit(boy, M):
    """M yatışı hastanelere olabildiğince eşit dağıtır (hiçbiri kendi yatış sayısını aşmaz)"""
    boy = np.asarray(boy); n = np.zeros(len(boy), int)
    if boy.sum() < M: raise ValueError("yetersiz yatış")
    while n.sum() < M:
        ac = np.flatnonzero(n < boy); pay = max(1, (M - n.sum()) // len(ac))
        for i in ac:
            if n.sum() >= M: break
            n[i] += min(pay, boy[i] - n[i], M - n.sum())
    return n


def plan(boy):
    """boy: {hastane: yatış}. (tür, hastane sayısı, çekim, tekrar, hastaneler) listesi ve M; yalnızca yatış sayılarına bakar"""
    ad = np.array(sorted(boy, key=lambda h: (-boy[h], h))); n1 = min(CEKIM, len(ad)); M = boy[ad[n1 - 1]]; r = np.random.default_rng(20261231); L = []
    for n in SAYI:
        n = min(n, len(ad)); kum = []
        while len(kum) < n1:
            k = [ad[len(kum)]] if n == 1 else sorted(r.choice(ad, n, replace=False))
            if sum(boy[h] for h in k) >= M: kum.append([int(h) for h in k])
        L += [("esit", n, c, t, k) for c, k in enumerate(kum) for t in range(TEKRAR)] + [("dogal", n, c, 0, k) for c, k in enumerate(kum[:2] if n == len(ad) else kum)]
    return L, M


def plan_izgara(boy):
    """Ek 10: toplam yatış x hastane sayısı ızgarası. Tek hastane yalnızca en az 5 hastane M yatışa sahipse."""
    ad = np.array(sorted(boy, key=lambda h: (-boy[h], h))); bu = [boy[h] for h in ad]; m1, m2 = bu[min(9, len(bu) - 1)], bu[min(4, len(bu) - 1)]; r = np.random.default_rng(20270101); L = []
    for M in (m1 // 2, m1, m2, 2 * m2, 4 * m2):
        for n in SAYI:
            n = min(n, len(ad)); uy = [h for h in ad if boy[h] >= M]
            if n == 1: kum = [[int(h)] for h in uy[:CEKIM]] if len(uy) >= 5 else []
            else:
                kum, den = [], 0
                while len(kum) < CEKIM and den < 5000:
                    den += 1; k = sorted(int(h) for h in r.choice(ad, n, replace=False))
                    if sum(boy[h] for h in k) >= M: kum.append(k)
            L += [(f"esit{M}", n, c, 0, k) for c, k in enumerate(kum)] if len(kum) >= 5 else []
    return L, m1


def etkin(al):
    """etkin hastane sayısı: 1 / toplam(pay²)"""
    q = np.asarray(al) / np.sum(al); return float(1 / (q ** 2).sum())


def ozet_izgara(L, klasor, nh, boy):
    r = np.random.default_rng(0); W = np.stack([np.ones(nh)] + [np.bincount(r.integers(0, nh, nh), minlength=nh) for _ in range(B_SAY)]).astype(float)
    M = np.array([int(x[0][4:]) for x in L]); n = np.array([x[1] for x in L]); ef = np.array([etkin(dagit([boy[h] for h in x[4]], m)) for x, m in zip(L, M)]); hu = {}; g = np.array([hu.setdefault((x[0], x[1]), len(hu)) for x in L])
    A = {k: np.stack([np.stack(olcut(np.load(f"{klasor}/{t}_n{m}_c{c}_t{u}_{k}.npz"), W)) for t, m, c, u, _ in L]) for k in KOL}                    # (koşu, ölçüt, B+1)
    sec = [np.arange(len(L))] + [np.concatenate([r.choice(np.flatnonzero(g == j), (g == j).sum()) for j in range(len(hu))]) for _ in range(B_SAY)]
    X = np.stack([np.ones(len(L)), np.log2(M), np.log2(ef)], 1); f = lambda x, d=4: f"{x[0]:+.{d}f} [{np.percentile(x[1:], 2.5):+.{d}f}, {np.percentile(x[1:], 97.5):+.{d}f}]"; md = []
    for i, ad in enumerate(("AUROC", "Yakalama (24 saatte 1 yanlış alarm)")):
        md += ["", f"## {ad}", "", "| Yöntem | Hasta sayısı 2 katına çıkınca | Etkin hastane sayısı 2 katına çıkınca | Hasta etkisi − hastane etkisi |", "|---|---|---|---|"]
        for k in KOL:
            b = np.stack([np.linalg.lstsq(X[s], A[k][s, i, j], rcond=None)[0] for j, s in enumerate(sec)]); md.append(f"| {k} | {f(b[:, 1])} | {f(b[:, 2])} | {f(b[:, 1] - b[:, 2])}{' **← birincil**' if (k, i) == ('K0', 0) else ''} |")
        md += ["", "K0; hücre: ortalama (çekimler arası standart sapma; en kötü çekim)", "", "| Toplam yatış | " + " | ".join(f"{x} hastane" for x in sorted(set(n))) + " |", "|---|" + "---|" * len(set(n))]
        for m in sorted(set(M)): md.append(f"| {m} | " + " | ".join((lambda q: f"{q.mean():.3f} ({q.std(ddof=1):.3f}; {q.min():.3f})" if len(q) else "–")(A["K0"][(M == m) & (n == x), i, 0]) for x in sorted(set(n))) + " |")
        md += ["", "| Toplam yatış | K0 − K1 | K2 − K1 | K2 − K0 |", "|---|---|---|---|"]
        for m in sorted(set(M)): md.append(f"| {m} | " + " | ".join(f(np.array([(A[x][s][M[s] == m, i, j] - A[z][s][M[s] == m, i, j]).mean() for j, s in enumerate(sec)])) for x, z in (("K0", "K1"), ("K2", "K1"), ("K2", "K0"))) + " |")
    m = max((x for x in set(M) if ((M == x) & (n == 1)).any())); c = lambda x: np.array([A["K0"][s][(M[s] == m) & (n[s] == x), 0, j].mean() for j, s in enumerate(sec)]); return md + ["", f"Tek hastanenin bulunduğu en büyük boyutta ({m} yatış) K0 AUROC farkı, {max(n)} hastane − 1 hastane: {f(c(max(n)) - c(1))}"]


def histogram(y, p, h, nh, en, he, ns):
    """hastane x skor dilimi sayımları: sepsisli saat, sepsissiz saat, sepsisli hastanın pencere skoru, sepsissiz HASTANIN saatleri"""
    kes = np.unique(np.quantile(p, np.r_[np.linspace(0, .9, NB // 2)[1:], np.linspace(.9, 1, NB // 2)[1:-1]])); d = np.searchsorted(kes, p, side="right"); say = lambda i, g: np.bincount(g * NB + i, minlength=nh * NB).reshape(nh, NB)
    return dict(P=say(d[y == 1], h[y == 1]), N=say(d[y == 0], h[y == 0]), E=say(np.searchsorted(kes, en, side="right"), he), R=say(d[ns], h[ns]))


def olcut(Z, W):
    """ağırlıklı (AUROC, 24 saatte 1 yanlış alarmda yakalama); W: (B, hastane)"""
    P, N, E, R = (W @ Z[k].astype(float) for k in "PNER"); auc = (P * (np.cumsum(N, 1) - N / 2)).sum(1) / np.maximum(P.sum(1) * N.sum(1), 1e-12)
    R, E = np.cumsum(R[:, ::-1], 1), np.cumsum(E[:, ::-1], 1); j = np.maximum((R <= R[:, -1:] / 24).sum(1) - 1, 0); return auc, E[np.arange(len(W)), j] / np.maximum(E[:, -1], 1e-12)


def ozet(L, klasor, nh):
    r = np.random.default_rng(0); W = np.stack([np.ones(nh)] + [np.bincount(r.integers(0, nh, nh), minlength=nh) for _ in range(B_SAY)]).astype(float); md = []
    for tur, bas in (("esit", "## Eşit yatış sayısı (birincil)"), ("dogal", "## Doğal yatış sayısı (ikincil)")):
        A = {}
        for n in sorted({x[1] for x in L}):
            cek = sorted({x[2] for x in L if x[0] == tur and x[1] == n}); sec = np.vstack([np.arange(len(cek)), r.integers(0, len(cek), (B_SAY, len(cek)))])            # 0. satır: gözlenen; diğerleri çekimlerin yeniden örneklenmesi
            for k in KOL:
                q = [np.mean([olcut(np.load(f"{klasor}/{t}_n{m}_c{c}_t{u}_{k}.npz"), W) for t, m, c, u, _ in L if (t, m, c) == (tur, n, c0)], 0) for c0 in cek]; q = np.stack(q)       # (çekim, ölçüt, B+1)
                A[n, k] = np.stack([q[sec[b], :, b].mean(0) for b in range(B_SAY + 1)], 1)
        f = lambda x: f"{x[0]:+.4f} [{np.percentile(x[1:], 2.5):+.4f}, {np.percentile(x[1:], 97.5):+.4f}]"; ns = sorted({n for n, _ in A})
        for i, ad in enumerate(("AUROC", "Yakalama (24 saatte 1 yanlış alarm)")):
            md += ["", bas + f": {ad}", "", "| Hastane | K0 | K1 | K2 | K0 − K1 | K2 − K1 | K2 − K0 |", "|---|---|---|---|---|---|---|"]
            md += [f"| {n} | " + " | ".join(f"{A[n, k][i][0]:.4f}" for k in KOL) + " | " + " | ".join(f(A[n, x][i] - A[n, z][i]) for x, z in (("K0", "K1"), ("K2", "K1"), ("K2", "K0"))) + " |" for n in ns]
            D = lambda x, z: f((A[ns[-1], x][i] - A[ns[-1], z][i]) - (A[1, x][i] - A[1, z][i]))
            md += ["", f"Etkileşim, {ns[-1]} hastane − 1 hastane: (K0 − K1) {D('K0', 'K1')}" + (" **← birincil**" if tur == "esit" and i == 0 else "") + f"; (K2 − K1) {D('K2', 'K1')}; (K2 − K0) {D('K2', 'K0')}"]
        md += ["", "Tur sayısına duyarlılık (K0 − K1 ortalama AUROC farkı):", "", "| Hastane | " + " | ".join(f"{t} tur" for t in EK_TUR) + " | 300 tur, aynı yatış saatinde |", "|---|" + "---|" * (len(EK_TUR) + 1)]
        for n in ns:
            g = lambda s: np.mean([float(np.load(f"{klasor}/{t}_n{m}_c{c}_t{u}_K0.npz")[s]) - float(np.load(f"{klasor}/{t}_n{m}_c{c}_t{u}_K1.npz")[s]) for t, m, c, u, _ in L if (t, m) == (tur, n)]); md.append(f"| {n} | " + " | ".join(f"{g(f'auc{t}'):+.4f}" for t in EK_TUR) + f" | {g('saatli'):+.4f} |")
    return md


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); [ap.add_argument(x, required=True) for x in ("--moor-psv", "--haric", "--aralik", "--onbellek", "--cikti")]
    ap.add_argument("--izgara", action="store_true", help="Ek 10"); ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv")); a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True); t0 = time.time(); names = feature_names(True)
    cfg = yaml.safe_load(open(KOK / "configs/default.yaml", encoding="utf-8"))["gbm"]
    E, D = b20.veri(None, None, None, a.onbellek); T = test_verisi(a, a.onbellek.replace(".npz", "_test.npz")); T["pid"] = T["pid"] + D["pid"].max() + 1; V = {k: np.concatenate([D[k], T[k]]) for k in D}; del D, T
    Fe, Fv = b20.ozellik(E, names)[0], b20.ozellik(V, names)[0]; del E["X"], V["X"]; ge, gv = b20.gecerli(E), ~V["uy"] & b20.gecerli(V); s = H.sinirlar(E["pid"]); hs = E["hid"][s[:-1]]; boy = {int(h): int(n) for h, n in zip(*np.unique(hs, return_counts=True))}
    y, pid, hid, saat = V["y"][gv].astype(int), V["pid"][gv], V["hid"][gv], V["saat"][gv]; hu, h = np.unique(hid, return_inverse=True); nh = len(hu); z = H.sinirlar(pid); se = np.maximum.reduceat(y, z[:-1]) > 0; ns = ~np.repeat(se, np.diff(z)); he = h[z[:-1]][se]
    L, M = (plan_izgara if a.izgara else plan)(boy); json.dump(dict(M=M, plan=L), open(f"{a.cikti}/plan.json", "w"))
    print(f"eğitim havuzu {len(boy)} hastane, {len(hs)} yatış | değerlendirme {nh} hastane, {len(z) - 1} yatış, {se.sum()} sepsisli | {"toplam yatış: " + ", ".join(sorted({x[0][4:] for x in L}, key=int)) if a.izgara else f"eşit kolda M = {M} yatış"} | {len(L) * 3} koşu | hazırlık {(time.time() - t0) / 60:.1f} dk", flush=True)
    sut = lambda F, m: (F[m, -3 * NV:-2 * NV], F[m, -2 * NV:-NV]); t1, yap = time.time(), 0
    for no, (tur, n, c, t, kum) in enumerate(L):
        yol = lambda k: f"{a.cikti}/{tur}_n{n}_c{c}_t{t}_{k}.npz"
        if all(os.path.exists(yol(k)) for k in KOL): continue
        r = np.random.default_rng([20261231, n, c, t] + ([int(tur[4:])] if a.izgara else [])); ys = [np.flatnonzero(hs == x) for x in kum]; al = dagit([len(q) for q in ys], int(tur[4:] or M)) if tur.startswith("esit") else [len(q) for q in ys]
        sec = np.zeros(len(hs), bool); sec[np.concatenate([r.choice(q, m, replace=False) for q, m in zip(ys, al)])] = True; m = sec[E["pid"]]; mt = m & ge; ye = E["y"][mt]
        if ye.sum() == 0: raise SystemExit(f"sepsisli saat yok: {tur} n={n} c={c}")
        G = OD.genel(*sut(Fe, m), E["saat"][m]); B = OD.hastane(*sut(Fe, m), E["saat"][m], E["hid"][m], G); u = V["uy"]; B.update(OD.hastane(*sut(Fv, u), V["saat"][u], V["hid"][u], G))      # etiketsiz
        p = dict(objective="binary", learning_rate=cfg["lr"], num_leaves=cfg["num_leaves"], max_depth=cfg["max_depth"], min_child_samples=max(100, round(cfg["min_child_samples"] * mt.sum() / TAM_SAAT)), feature_fraction=cfg["feature_fraction"],
                 bagging_fraction=cfg["bagging_fraction"], bagging_freq=1, lambda_l2=cfg["lambda_l2"], max_bin=cfg.get("max_bin", 63), seed=1000 * c + t, n_jobs=os.cpu_count(), verbose=-1, deterministic=True, force_row_wise=True)
        Qe = {k: v[m] for k, v in E.items()}; satir = []
        for k in KOL:
            Xe = b20.kol_matrisi(k, Fe[m], Qe, B)[ge[m]]; Xv = b20.kol_matrisi(k, Fv, V, B)[gv]; b = lgb.train(p, lgb.Dataset(Xe, label=ye, params=p), num_boost_round=max(EK_TUR)); rs = {}; f = np.zeros(len(y)); on = 0
            for q in sorted((TUR, *EK_TUR)): f = f + b.predict(Xv, start_iteration=on, num_iteration=q - on, raw_score=True); on = q; rs[q] = f
            if np.ptp(rs[TUR]) == 0: raise SystemExit(f"model hiç bölünme yapmadı: {tur} n={n} c={c} {k}")
            pt = rs[TUR].astype(np.float32); Z = histogram(y, pt, h, nh, b23.pencere_en_cok(y, pid, pt), he, ns); au = float(olcut(Z, np.ones((1, nh)))[0][0]); satir.append(au)
            np.savez_compressed(yol(k) + ".tmp.npz", **{q: x.astype(np.int32) for q, x in Z.items()}, saatli=b23.saatli_auc(y, pt, saat), sepsisli=int(np.maximum.reduceat(E["y"][m], H.sinirlar(E["pid"][m])[:-1]).sum()), **{f"auc{q}": b23.roc_auc_score(y, rs[q]) for q in EK_TUR}); os.replace(yol(k) + ".tmp.npz", yol(k)); del Xe, Xv
        yap += 1; print(f"[{no + 1}/{len(L)}] {tur} n={n} çekim {c} tekrar {t}: {sec.sum()} yatış; AUROC K0 {satir[0]:.3f} K1 {satir[1]:.3f} K2 {satir[2]:.3f} | kalan ~{(time.time() - t1) / yap * (len(L) - no - 1) / 60:.0f} dk", flush=True)
    if a.izgara:
        md = ["# Hasta sayısı mı, hastane sayısı mı?", "", f"Ek 9 sonucu görüldükten sonra planlandı (Ek 10). Değerlendirme: eğitime girmeyen {nh} hastane, {len(z) - 1} yatış, {se.sum()} sepsisli; {len(L)} eğitim kümesi. %95 GA: değerlendirme hastaneleri ve eğitim çekimleri birlikte yeniden örneklendi (B = {B_SAY})."] + ozet_izgara(L, a.cikti, nh, boy)
        open(f"{a.cikti}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md)); print(f"toplam {(time.time() - t0) / 60:.0f} dk"); raise SystemExit
    md = ["# Eğitim hastanesi sayısı ve ölçüm sütunları", "", f"Kilitli test açıldıktan sonra planlandı (Ek 9). Değerlendirme: eğitime girmeyen {nh} hastane, {len(z) - 1} yatış, {se.sum()} sepsisli. Eşit kolda her model {M} yatışla eğitildi. %95 GA: hem değerlendirme hastaneleri hem eğitim çekimleri yeniden örneklendi (B = {B_SAY})."] + ozet(L, a.cikti, nh)
    open(f"{a.cikti}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md)); print(f"toplam {(time.time() - t0) / 60:.0f} dk")
