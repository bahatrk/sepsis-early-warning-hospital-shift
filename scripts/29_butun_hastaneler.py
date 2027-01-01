"""PhysioNet'te eğitilmiş v2, gbm, rf (A ve B, 5 tohum) bütün eICU hastanelerinde; düzeltilmiş (Moor) etiket, başlangıç + 3 saatte kesme. Model eğitilmez.

Hastane başına AUROC, aynı yatış saatinde AUROC, ölçüm sıklığı ve kaynağa uzaklık. Ayrıntı: docs/protokol_ek13_butun_hastaneler.md
Hastane grupları parça parça işlenir ve kaydedilir; koparsa kaldığı yerden sürer. hastane.csv ve parca_*.npz paylaşılmaz; ozet.md paylaşılabilir.
Kullanım: python scripts/29_butun_hastaneler.py --moor-psv <..> --haric <..> --aralik <json> --physionet <sepsis_s3>
"""
import argparse, importlib.util, json, os, pathlib, time
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
from sepsis.data.loader import find_patient_files, read_patient
from sepsis.data.preprocess import MEASURED, feature_names, load_params, transform
from sepsis.evaluation import hasta as H

KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b27", KOK / "scripts/27_hastane_sayisi.py"); b27 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b27); b20, b23, NV, NB = b27.b20, b27.b23, b27.NV, b27.NB
KES = np.linspace(-14, 6, NB - 1); ADLAR = {"v2": "v2", "gbm": "gbm", "rf": "rf"}; YON = (("A_B", "A"), ("B_A", "B")); EN_AZ, B_SAY = 10, 2000
AR = PS = None


def oku(i):
    f = b20.temizle(read_patient(f"{AR[1]}/psv/p{i}.psv", uyum=True), AR[0]); m = f[MEASURED].notna().to_numpy(); return [transform(f, p) for p in PS], f.SepsisLabel.to_numpy(np.int8), m.sum(0), len(f)


def kaynak_say(yol): m = read_patient(yol, uyum=True)[MEASURED].notna().to_numpy(); return m.sum(0), len(m)


def logit(p): p = np.clip(np.asarray(p, float), 1e-7, 1 - 1e-7); return np.log(p / (1 - p)).astype(np.float32)


def parca(K, a, names, model):
    """hastane başına özet; model(ad, yön, tohum, F) -> olasılık"""
    with Pool(os.cpu_count()) as q: L = q.map(oku, K.patientunitstayid.tolist(), chunksize=50)
    uz = np.array([x[3] for x in L]); R = dict(y=np.concatenate([x[1] for x in L]), pid=np.repeat(np.arange(len(L)), uz), saat=np.concatenate([np.arange(n) for n in uz]), hid=np.repeat(K.hospitalid.to_numpy(), uz), uy=np.zeros(uz.sum(), bool))
    g = b20.gecerli(R); y, pid, saat = R["y"][g].astype(int), R["pid"][g], R["saat"][g]; hu, h = np.unique(R["hid"][g], return_inverse=True); z = H.sinirlar(pid); se = np.maximum.reduceat(y, z[:-1]) > 0; ns = ~np.repeat(se, np.diff(z)); he = h[z[:-1]][se]; hh = h[z[:-1]]
    o = dict(h=hu, yatis=np.bincount(hh, minlength=len(hu)), sepsisli=np.bincount(hh[se], minlength=len(hu)), saat=np.bincount(h, minlength=len(hu)), olcum=np.stack([np.sum([L[j][2] for j in np.flatnonzero(K.hospitalid.to_numpy() == x)], 0) for x in hu]), tum_saat=np.array([uz[K.hospitalid.to_numpy() == x].sum() for x in hu]))
    for j, (yon, harf) in enumerate(YON):
        from sepsis.models.gbm import build_features
        X = np.vstack([x[0][j] for x in L]); F, _ = build_features(X, R["saat"], names, davranis=True); del X; F = F[g]
        for ad in ADLAR:
            A, S, T = [], [], []
            for s in a.tohumlar:
                p = logit(model(ad, yon, s, F)); Z = {}
                d = np.searchsorted(KES, p, side="right"); say = lambda i, q: np.bincount(q * NB + i, minlength=len(hu) * NB).reshape(len(hu), NB).astype(np.int32)
                Z = dict(P=say(d[y == 1], h[y == 1]), N=say(d[y == 0], h[y == 0]), E=say(np.searchsorted(KES, b23.pencere_en_cok(y, pid, p), side="right"), he), R=say(d[ns], h[ns])); T.append(Z)
                A.append([roc_auc_score(y[h == i], p[h == i]) if 0 < y[h == i].sum() < (h == i).sum() else np.nan for i in range(len(hu))]); S.append([b23.saatli_auc(y[h == i], p[h == i], saat[h == i]) if 0 < y[h == i].sum() < (h == i).sum() else np.nan for i in range(len(hu))])
            o[f"auc_{ad}_{harf}"], o[f"saatli_{ad}_{harf}"] = np.array(A), np.array(S)
            for k in "PNER": o[f"{k}_{ad}_{harf}"] = np.stack([t[k] for t in T])
        del F
    return o


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); [ap.add_argument(x, required=True) for x in ("--moor-psv", "--haric", "--aralik", "--physionet")]
    ap.add_argument("--kok", default="/content/drive/MyDrive/sepsis"); ap.add_argument("--web", default=str(KOK / "artifacts_web")); ap.add_argument("--splits", default=str(KOK / "splits/bolme.csv")); ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv")); ap.add_argument("--boy", type=int, default=6000); ap.add_argument("--tohumlar", type=int, nargs="+", default=[0, 1, 2, 3, 4]); a = ap.parse_args()
    c = f"{a.kok}/eicu_butun_hastaneler"; os.makedirs(c, exist_ok=True); t0 = time.time(); names = feature_names(True); AR = (json.load(open(a.aralik)), a.moor_psv); PS = [load_params(f"{a.web}/{y}/parametreler.json") for y, _ in YON]
    K = pd.read_csv(f"{a.moor_psv}/kohort.csv"); d = pd.read_csv(a.haric); K = K[~K.uniquepid.isin(set(d.uniquepid)) & ~K.patientunitstayid.isin(set(d.patientunitstayid))].sort_values(["hospitalid", "patientunitstayid"]).reset_index(drop=True)
    n = K.groupby("hospitalid").size(); gr = (n.cumsum().shift(fill_value=0) // a.boy).rename("g"); K["g"] = K.hospitalid.map(gr); gl = sorted(K.g.unique()); print(f"{K.hospitalid.nunique()} hastane, {len(K)} yatış, {int(K.sepsis.sum())} sepsisli; {len(gl)} parça", flush=True)
    M, IT = {}, {}
    for ad, (kayit, uzn, dav) in b23.FIZ.items():
        for yon, _ in YON:
            for s in a.tohumlar:
                f = f"{a.kok}/artifacts_uyum/{kayit}/{yon}/seed{s}{uzn}"; j = json.load(open(f"{a.kok}/results_uyum/modeller/{kayit}_{yon}_seed{s}/sonuc.json", encoding="utf-8")); IT[ad, yon, s] = (int(j["en_iyi_epoch"]), float(j["kaynak_ici_test"]["AUROC"]))
                if uzn == ".txt": M[ad, yon, s] = b23.booster(f)
                else: import joblib; M[ad, yon, s] = joblib.load(f); setattr(M[ad, yon, s], "n_jobs", os.cpu_count()) if hasattr(M[ad, yon, s], "n_jobs") else None
    def model(ad, yon, s, F):
        X = F if b23.FIZ[ad][2] else F[:, :-3 * NV]
        if ad != "rf": return M[ad, yon, s].predict(X, num_iteration=IT[ad, yon, s][0])
        return np.concatenate([M[ad, yon, s].predict_proba(X[i:i + 200000])[:, 1] for i in range(0, len(X), 200000)])
    t1, yap = time.time(), 0
    for i, q in enumerate(gl):
        f = f"{c}/parca_{q:03d}.npz"
        if os.path.exists(f): print(f"[{i + 1}/{len(gl)}] var, atlandı", flush=True); continue
        np.savez_compressed(f + ".tmp.npz", **parca(K[K.g == q].reset_index(drop=True), a, names, model)); os.replace(f + ".tmp.npz", f); yap += 1; print(f"[{i + 1}/{len(gl)}] bitti | kalan ~{(time.time() - t1) / yap * (len(gl) - i - 1) / 60:.0f} dk", flush=True)
    Z = [np.load(f"{c}/parca_{q:03d}.npz") for q in gl]; al = lambda k, eks=0: np.concatenate([z[k] for z in Z], eks)
    kf = f"{c}/kaynak_olcum.json"
    if not os.path.exists(kf):
        sb = pd.read_csv(a.splits); ds = find_patient_files(a.physionet); o = {}
        for yon, harf in YON:
            with Pool(os.cpu_count()) as p: L = p.map(kaynak_say, [ds[i] for i in sb[(sb.yon == yon.replace("_", "->")) & (sb.kume == "egitim")].hasta_id if i in ds], chunksize=100)
            o[harf] = (np.sum([x[0] for x in L], 0) / sum(x[1] for x in L)).tolist()
        json.dump(o, open(kf, "w"))
    src = json.load(open(kf)); oran = al("olcum") / al("tum_saat")[:, None]; T = pd.DataFrame(dict(hospitalid=al("h"), yatis=al("yatis"), sepsisli=al("sepsisli"), siklik=oran.sum(1))); uyg = set(pd.read_csv(a.bolme).hospitalid); T["uygun"] = T.hospitalid.isin(uyg)
    for _, h in YON: T[f"uzaklik_{h}"] = np.abs(oran - np.array(src[h])).mean(1)
    kol = [f"{x}_{h}" for _, h in YON for x in ADLAR]
    for k in kol: T[f"auc_{k}"], T[f"saatli_{k}"] = np.nanmean(al(f"auc_{k}", 1), 0) if len(a.tohumlar) else 0, np.nanmean(al(f"saatli_{k}", 1), 0)
    T.to_csv(f"{c}/hastane.csv", index=False); r = np.random.default_rng(0); md = ["# PhysioNet'te eğitilmiş modeller: bütün eICU hastaneleri", "", f"Düzeltilmiş etiket, başlangıç + 3 saatte kesme; {len(T)} hastane, {T.yatis.sum()} yatış, {T.sepsisli.sum()} sepsisli. 5 tohum ortalaması; %95 GA: hastane gruplu bootstrap (B = {B_SAY}).", ""]
    ga = lambda x, n=3, art="": f"{x[0]:{art}.{n}f} [{np.nanpercentile(x[1:], 2.5):{art}.{n}f}, {np.nanpercentile(x[1:], 97.5):{art}.{n}f}]"
    for ad, m in (("Bütün hastaneler", np.ones(len(T), bool)), ("Etiketi yeterli hastaneler (kabulde dahil sepsis ≥ %15)", T.uygun.to_numpy()), ("Diğer hastaneler", ~T.uygun.to_numpy())):
        i = np.flatnonzero(m)
        if not len(i): continue
        W = np.stack([np.ones(len(i))] + [np.bincount(r.integers(0, len(i), len(i)), minlength=len(i)) for _ in range(B_SAY)]).astype(float); A = {k: np.mean([b27.olcut({q: al(f"{q}_{k}", 1)[s][i] for q in "PNER"}, W) for s in range(len(a.tohumlar))], 0) for k in kol}
        md += [f"## {ad}: {len(i)} hastane, {T.yatis[m].sum()} yatış, {T.sepsisli[m].sum()} sepsisli", "", "| Model | Eğitim hastanesi | AUROC | Yakalama (24 saatte 1 yanlış alarm) |", "|---|---|---|---|"] + [f"| {ADLAR[k[:-2]]} | {k[-1]} | {ga(A[k][0])} | {ga(A[k][1])} |" for k in kol]
        md += ["", "| Fark | AUROC | Yakalama |", "|---|---|---|"] + [f"| v2 − {x}, {h} | {ga(A[f'v2_{h}'][0] - A[f'{x}_{h}'][0], 4, '+')} | {ga(A[f'v2_{h}'][1] - A[f'{x}_{h}'][1], 4, '+')} |" for h in "AB" for x in ("gbm", "rf")] + [""]
    U = T[(T.sepsisli >= EN_AZ)]; md += [f"## Hastane başına ({len(U)} hastane, en az {EN_AZ} sepsisli)", "", "| Model | AUROC ortanca [ÇAA] | Aynı yatış saatinde ortanca [ÇAA] |", "|---|---|---|"] + [f"| {k} | " + " | ".join((lambda q: f"{q[.5]:.3f} [{q[.25]:.3f}, {q[.75]:.3f}]")(U[f"{t}_{k}"].quantile([.25, .5, .75])) for t in ("auc", "saatli")) + " |" for k in kol]
    md += [""] + [f"v2 > gbm olan hastane ({h}'de eğitim): {(U[f'auc_v2_{h}'] > U[f'auc_gbm_{h}']).sum()}/{len(U)}" for h in "AB"]
    md += ["", "## Ölçüm sıklığı ile başarım kaybı (Spearman, hastane başına)", "", "Kayıp = kaynak içi test AUROC − hastanedeki AUROC. Uzaklık = 34 değişkenin saatlik ölçülme oranlarının kaynak hastaneden ortalama mutlak farkı.", "", "| Model | Uzaklık – kayıp | Uzaklık – kayıp (aynı yatış saatinde AUROC) | Toplam sıklık – kayıp |", "|---|---|---|---|"]
    for k in kol:
        ic = np.mean([IT[k[:-2], dict((h, y) for y, h in YON)[k[-1]], s][1] for s in a.tohumlar]); x = U[f"uzaklik_{k[-1]}"].to_numpy(); q = []
        for u, v in ((x, ic - U[f"auc_{k}"].to_numpy()), (x, ic - U[f"saatli_{k}"].to_numpy()), (U.siklik.to_numpy(), ic - U[f"auc_{k}"].to_numpy())): ix = [np.arange(len(U))] + [r.integers(0, len(U), len(U)) for _ in range(B_SAY)]; q.append(ga(np.array([spearmanr(u[j], v[j]).statistic for j in ix]), 2, "+"))
        md.append(f"| {k} (kaynak içi {ic:.3f}) | " + " | ".join(q) + " |")
    md += ["", f"Saatte ölçülen ortalama değişken sayısı: kaynak A {sum(src['A']):.1f}, kaynak B {sum(src['B']):.1f}; eICU hastaneleri ortanca {U.siklik.median():.1f} [{U.siklik.quantile(.25):.1f}, {U.siklik.quantile(.75):.1f}]"]
    open(f"{c}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md)); print(f"toplam {(time.time() - t0) / 60:.0f} dk")
