"""Sepsis başlangıç anı ve etiket süresi denetimi (30 Aralık 2026). Kilitli 15 test hastanesi OKUNMAZ.

1) PhysioNet 2019: sepsisli kayıtlar başlangıçtan (t_sepsis) kaç saat sonra bitiyor, başlangıç yatışın kaçıncı saatinde?
2) eICU (30 eğitim + 8 doğrulama hastanesi, Moor etiketi): başlangıç saati; başlangıcı şüphe mi SOFA mı belirliyor?
3) Fizyoloji: sepsislilerin yaşamsal bulguları, AYNI yatış saatindeki sepsissizlerden başlangıca doğru ayrılıyor mu? (z farkı; iki veri kaynağı)
4) Öğrenilebilirlik: kayıtlar başlangıç + 3 saatte kesilip K0 LightGBM eğitilirse doğrulama hastanelerinde AUROC ne olur? Yalnızca yatış saatini bilen
   bir kuralla ve aynı yatış saati içinde karşılaştırmayla birlikte (saate göre eşleştirilmiş AUROC).

Kullanım: python scripts/24_baslangic_denetimi.py --onbellek <uc_kol_onbellek.npz> --moor-psv <..> --haric <..> --physionet <sepsis_s3> --cikti <klasör>
"""
import argparse, importlib.util, os, pathlib
import numpy as np, pandas as pd, yaml
from sklearn.metrics import roc_auc_score, average_precision_score
from sepsis.data.loader import find_patient_files, read_patient
from sepsis.data.preprocess import feature_names
from sepsis.models.gbm import train_gbm_erken

KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b21", KOK / "scripts/21_eicu_rakip_anchor.py"); b21 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b21); b20 = b21.b20
FIZ = ["HR", "Resp", "Temp", "MAP", "O2Sat", "WBC", "Lactate", "Creatinine", "Platelets"]; KAY = [-12, -6, -3, 0, 3]


def baslangic(y, pid):
    """satır başına t_sepsis'e göre saat farkı (sepsissizde -10**6); hasta başına t_sepsis (sepsissizde nan) ve kayıt uzunluğu"""
    s = np.r_[np.flatnonzero(np.r_[True, pid[1:] != pid[:-1]]), len(pid)]; n = np.diff(s)
    t = np.array([np.argmax(y[i:j]) + 6.0 if y[i:j].any() else np.nan for i, j in zip(s[:-1], s[1:])]); saat = np.arange(len(pid)) - np.repeat(s[:-1], n)
    f = saat - np.repeat(t, n); return np.where(np.isnan(f), -10.0 ** 6, f), t, n, saat


def saatli_auc(y, p, saat):
    """yalnızca aynı yatış saatindeki sepsisli-sepsissiz çiftleri"""
    a = w = 0.0
    for h in np.unique(saat[y == 1]):
        m = saat == h; k = int(y[m].sum()); q = int(m.sum()) - k
        if q: a += roc_auc_score(y[m], p[m]) * k * q; w += k * q
    return a / w


def fizyoloji(V, y, f, saat):
    """başlangıca göre her kaymada: sepsisli ortalaması − aynı yatış saatindeki sepsissiz ortalaması (z birimi)"""
    ns = f < -10 ** 5; mx = int(saat.max()) + 1; n = np.bincount(saat[ns], minlength=mx); O = np.stack([np.bincount(saat[ns], weights=V[ns, j], minlength=mx) for j in range(V.shape[1])], 1) / np.maximum(n, 1)[:, None]
    return [(V[m] - O[saat[m]]).mean(0) if (m := (f == k) & (n[saat] > 20)).any() else np.full(V.shape[1], np.nan) for k in KAY]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--onbellek", required=True); ap.add_argument("--moor-psv", required=True); ap.add_argument("--haric", required=True); ap.add_argument("--physionet", required=True); ap.add_argument("--cikti", required=True)
    ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv")); ap.add_argument("--splits", default=str(KOK / "splits/bolme.csv")); ap.add_argument("--deneme", action="store_true")
    a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True); md = ["# Başlangıç anı ve etiket süresi denetimi (kilitli test okunmadı)", ""]
    q = lambda x: " / ".join(f"{v:.0f}" for v in np.nanpercentile(x, [10, 25, 50, 75, 90])); names = feature_names(True); iv = [names.index(c) for c in FIZ]
    # 1) PhysioNet
    dos = find_patient_files(a.physionet); sat = {"A": [], "B": []}
    for i, f in dos.items():
        y = pd.read_csv(f, sep="|", usecols=["SepsisLabel"]).SepsisLabel.to_numpy()
        if y.any(): t = int(np.argmax(y)) + 6; sat[i[0]].append((t, len(y) - 1 - t, int(y.sum()), int(np.argmax(y)) == 0))
    md += ["## 1) PhysioNet 2019: sepsisli kayıtlar", "", "| Hastane | Sepsisli | Kayıt sonu − başlangıç (saat), en çok | Tam 3 saat olan | Etiketli saat (ort.) | Başlangıç saati (%10/25/50/75/90) | İlk saatten etiketli |", "|---|---|---|---|---|---|---|"]
    for h, x in sat.items():
        if x: x = np.array(x, float); md.append(f"| {h} | {len(x)} | {x[:, 1].max():.0f} | %{100 * (x[:, 1] == 3).mean():.1f} | {x[:, 2].mean():.1f} | {q(x[:, 0])} | %{100 * x[:, 3].mean():.1f} |")
    # 2) eICU
    K = b20.kohort(a.moor_psv, a.haric, a.bolme); K = K[(K.grup != "test") & (K.sepsis == 1)]; E, D = b20.veri(a.moor_psv, a.haric, a.bolme, a.onbellek)
    md += ["", "## 2) eICU, Moor etiketi: eğitim ve doğrulama hastaneleri", "", f"Sepsisli {len(K)}. Başlangıç saati (%10/25/50/75/90): {q(K.t_sepsis)}. Şüphe zamanı: {q(K.t_suphe)}.",
           f"Başlangıcı şüphe belirleyen (şüphe SOFA artışından önce ya da aynı saatte): %{100 * (K.t_sepsis == K.t_suphe).mean():.0f}. Şüphe zamanı yatıştan önce: %{100 * (K.t_suphe < 0).mean():.0f}."]
    # 3) fizyoloji
    fe, te, _, se = baslangic(E["y"], E["pid"]); S = pd.read_csv(a.splits); T = [("eICU (eğitim hastaneleri)", fizyoloji(E["X"][:, iv], E["y"], fe, se))]; r = np.random.default_rng(0)
    for yon, h in (("A->B", "A"), ("B->A", "B")):
        ids = [i for i in S[(S.yon == yon) & (S.kume == "egitim")].hasta_id if i in dos]
        if not ids: continue
        ids = r.permutation(ids)[:6000]; F = [read_patient(dos[i], uyum=True) for i in ids]; o = pd.concat([f[FIZ] for f in F]); mu, sd = o.mean(), o.std()
        V = np.vstack([((f[FIZ].ffill() - mu) / sd).clip(-5, 5).fillna(0).to_numpy() for f in F]); y = np.concatenate([f.SepsisLabel.to_numpy() for f in F]); f, _, _, s = baslangic(y, np.repeat(np.arange(len(F)), [len(x) for x in F])); T.append((f"PhysioNet {h} (eğitim)", fizyoloji(V, y, f, s)))
    md += ["", "## 3) Sepsisli − aynı yatış saatindeki sepsissiz (z farkı)", "", "| Veri | Başlangıca göre saat | " + " | ".join(FIZ) + " |", "|---|---|" + "---|" * len(FIZ)]
    for ad, L in T: md += [f"| {ad} | {k:+d} | " + " | ".join(f"{v:+.2f}" for v in x) + " |" for k, x in zip(KAY, L)]
    # 4) öğrenilebilirlik
    cfg = yaml.safe_load(open(KOK / "configs/default.yaml", encoding="utf-8"))["gbm"]; cfg["threads"] = os.cpu_count()
    if a.deneme: cfg["min_child_samples"] = 50
    Fe, _ = b20.ozellik(E, names); Fd, _ = b20.ozellik(D, names); fd, _, _, sd_ = baslangic(D["y"], D["pid"]); me, mdg = fe <= 3, (fd <= 3) & ~D["uy"]; ye, yd = E["y"][me], D["y"][mdg]
    m, h = train_gbm_erken(Fe[me], ye, Fd[mdg], yd, cfg, 0); p = m.predict(Fd[mdg], num_iteration=m.best_it); pe = m.predict(Fe[me], num_iteration=m.best_it); s = sd_[mdg]
    oran = np.bincount(se[me], weights=ye, minlength=400) / np.maximum(np.bincount(se[me], minlength=400), 1); ps = oran[s]
    md += ["", "## 4) Kayıtlar başlangıç + 3 saatte kesilince: K0, tek tohum, doğrulama hastaneleri", "", f"Eğitim {me.sum()} saat (sepsisli %{100 * ye.mean():.2f}), doğrulama {mdg.sum()} saat (sepsisli %{100 * yd.mean():.2f}); tur {m.best_it}.", "",
           "| Model | AUROC | AUPRC | Aynı yatış saatinde AUROC |", "|---|---|---|---|", f"| K0, kesilmiş veriyle eğitim | {roc_auc_score(yd, p):.3f} | {average_precision_score(yd, p):.4f} | {saatli_auc(yd, p, s):.3f} |",
           f"| yalnızca yatış saati | {roc_auc_score(yd, ps):.3f} | {average_precision_score(yd, ps):.4f} | 0.500 |", f"| K0, eğitim kümesinde | {roc_auc_score(ye, pe):.3f} | {average_precision_score(ye, pe):.4f} | – |"]
    t = "\n".join(md) + "\n"; open(f"{a.cikti}/baslangic_denetimi.md", "w", encoding="utf-8").write(t); print(t)
