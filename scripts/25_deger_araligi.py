"""Değer aralıkları (docs/protokol_eicu_ek5.md): PhysioNet 2019 EĞİTİM hastalarında (A ve B; hiçbir test kümesi yok) her değişkenin en küçük ve en büyük değeri.
eICU'da bu aralığın dışındaki değerler eksik sayılır. Etiket ve model sonucu okunmaz. eICU özeti yalnızca eğitim hastanelerinden.
Kullanım: python scripts/25_deger_araligi.py --physionet <sepsis_s3> --moor-psv <..> --haric <..> --cikti <aralik.json>"""
import argparse, importlib.util, json, os, pathlib
import numpy as np, pandas as pd
from sepsis.data.loader import find_patient_files, read_patient
from sepsis.data.preprocess import MEASURED
KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b20", KOK / "scripts/20_eicu_uc_kol.py"); b20 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b20)
ap = argparse.ArgumentParser()
for x in ("--physionet", "--moor-psv", "--haric", "--cikti"): ap.add_argument(x, required=True)
ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv")); ap.add_argument("--splits", default=str(KOK / "splits/bolme.csv")); a = ap.parse_args()
S = pd.read_csv(a.splits); dos = find_patient_files(a.physionet); ids = [i for i in S[S.kume == "egitim"].hasta_id.unique() if i in dos]
en = np.full(34, np.inf); cok = np.full(34, -np.inf); kare = np.zeros((3, 34))
for i in ids: x = read_patient(dos[i], uyum=True)[MEASURED].to_numpy(float); en, cok = np.fmin(en, np.fmin.reduce(x, 0)), np.fmax(cok, np.fmax.reduce(x, 0)); m = np.isfinite(x); z = np.where(m, x, 0); kare += [m.sum(0), z.sum(0), (z ** 2).sum(0)]
ar = {c: [float(u), float(v)] for c, u, v in zip(MEASURED, en, cok) if np.isfinite(u)}; os.makedirs(os.path.dirname(a.cikti) or ".", exist_ok=True); json.dump(ar, open(a.cikti, "w"), indent=1)
K = b20.kohort(a.moor_psv, a.haric, a.bolme); K = K[K.grup == "egitim"]; K = K.sample(min(6000, len(K)), random_state=0)
X = pd.concat([read_patient(f"{a.moor_psv}/psv/p{i}.psv", uyum=True)[MEASURED] for i in K.patientunitstayid]); T = b20.temizle(X, ar); std = lambda n, t, k: np.sqrt(np.maximum(k / n - (t / n) ** 2, 0)); fs = dict(zip(MEASURED, std(np.maximum(kare[0], 1), kare[1], kare[2])))
print(f"PhysioNet eğitim hastası {len(ids)}; eICU örneği {len(K)} yatış\n\n| Değişken | Aralık (PhysioNet) | eICU %0,1 / medyan / %99,9 | Çıkarılan | std eICU önce | sonra | std PhysioNet |\n|---|---|---|---|---|---|---|")
for c in ar:
    n = X[c].notna().sum()
    if n: q = X[c].quantile([.001, .5, .999]); print(f"| {c} | {ar[c][0]:g} – {ar[c][1]:g} | {q.iloc[0]:.4g} / {q.iloc[1]:.4g} / {q.iloc[2]:.4g} | %{100 * (1 - T[c].notna().sum() / n):.2f} | {X[c].std():.3g} | {T[c].std():.3g} | {fs[c]:.3g} |")
