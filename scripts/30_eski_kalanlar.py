"""Düzeltilmiş (birim uyumlu) veriyle yinelenmemiş son parçalar (docs/protokol_ek14_kalanlar.md): CORAL λ taraması, hastane bazlı normalizasyon, EM;
ayrıca PhysioNet'te aynı yatış saatinde AUROC (kayıtlı skorlardan). Ön koşul: SEPSIS_CONFIG = configs/colab_uyum.yaml ve results_uyum'daki 5 tohumlu koşular.

CORAL: yalnızca λ farklı, yeniden eğitim (GPU). Hastane normalizasyonu: yeniden eğitim YOK; kayıtlı gru modellerine hedef girdisi, hedefin etiketsiz uyarlama
hastalarının ortalama/std'siyle verilir. Çıktı: results_uyum/eski_kalanlar/ozet.md
"""
import argparse, json, os, subprocess, sys, time
import numpy as np, torch, yaml
from sepsis.config import direction_slug, load_config
from sepsis.data.sequences import load_sequences
from sepsis.evaluation import hasta as H
from sepsis.models.gru import CausalGRU, predict
import importlib.util, pathlib
KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b23", KOK / "scripts/23_eicu_kilitli_test.py"); b23 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b23)

ap = argparse.ArgumentParser(); ap.add_argument("--tohumlar", type=int, nargs="+", default=[0, 1, 2, 3, 4]); ap.add_argument("--lamda", type=float, nargs="+", default=[10, 100, 1000]); ap.add_argument("--B", type=int, default=500); ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
a = ap.parse_args(); t0 = time.time(); cfg = load_config(); rd, pd_ = cfg["paths"]["results_dir"], cfg["paths"]["processed_dir"]; out = f"{rd}/eski_kalanlar"; os.makedirs(out, exist_ok=True); YON = ("A->B", "B->A")
assert cfg["preprocess"].get("birim_uyumu"), "birim_uyumu kapalı: SEPSIS_CONFIG=configs/colab_uyum.yaml olmalı"
oku = lambda d, m, y, s: json.load(open(f"{d}/modeller/{m}_{direction_slug(y)}_seed{s}/sonuc.json", encoding="utf-8")); skor = lambda d, m, y, s: np.load(f"{d}/modeller/{m}_{direction_slug(y)}_seed{s}/skorlar.npz")

pidler = lambda z, k, y: z[f"{k}_pid"] if f"{k}_pid" in z.files else np.load(f"{pd_}/{direction_slug(y)}/{k}.npz")["pid"]          # eski skor dosyalarında pid yok


def calistir(betik, c, *arg):
    yol = f"{cfg['paths']['processed_dir'].rstrip('/')}_kalan.yaml"; yaml.safe_dump(c, open(yol, "w", encoding="utf-8"), allow_unicode=True); subprocess.run([sys.executable, "-W", "ignore", str(KOK / "scripts" / betik), *arg], check=True, env={**os.environ, "SEPSIS_CONFIG": yol}, stdout=subprocess.DEVNULL)


# --- 1) CORAL λ: ayarlar kayıtlı gru koşusundan; yalnızca λ değişir ---
h = oku(rd, "gru", YON[0], 0)["hiperparametre"]; ek = {k: v for k, v in h.items() if k not in ("alarm_rate", "coral")}; kol = {}
for l in a.lamda:
    c = json.loads(json.dumps(cfg)); c["gru"] = {**c["gru"], **ek, "coral": float(l)}; c["paths"]["results_dir"] = f"{rd}_coral{l:g}"; c["paths"]["artifacts_dir"] = f"{cfg['paths']['artifacts_dir']}_coral{l:g}"; kol[l] = c["paths"]["results_dir"]
    for y in YON:
        for s in a.tohumlar:
            if os.path.exists(f"{kol[l]}/modeller/gru_coral_{direction_slug(y)}_seed{s}/sonuc.json"): print(f"CORAL λ={l:g} {y} s{s}: var, atlandı", flush=True); continue
            t1 = time.time(); calistir("06_train_model.py", c, y, "--model", "gru_coral", "--seed", str(s), "--device", a.device); print(f"CORAL λ={l:g} {y} s{s}: bitti ({(time.time() - t1) / 60:.1f} dk)", flush=True)
    assert oku(kol[l], "gru_coral", YON[0], a.tohumlar[0])["hiperparametre"]["coral"] == float(l)

# --- 2) Hastane bazlı normalizasyon: aynı modeller, yalnızca hedef girdisi değişir ---
hp = f"{pd_.rstrip('/')}_hnorm"; c = json.loads(json.dumps(cfg)); c["paths"]["processed_dir"] = hp; HN = {}
for y in YON:
    sl = direction_slug(y)
    if not os.path.exists(f"{hp}/{sl}/hedef_test.npz"): calistir("02_preprocess.py", c, y, "--hedef-norm", "adaptasyon")
    dz = {k: load_sequences(f"{p}/{sl}/hedef_test.npz") for k, p in (("ham", pd_), ("hnorm", hp))}
    for s in a.tohumlar:
        q = torch.load(f"{cfg['paths']['artifacts_dir']}/gru/{sl}/seed{s}.pt", map_location=a.device, weights_only=False); m = CausalGRU(q["n_features"], q["cfg"]["hidden"], q["cfg"]["layers"], q["cfg"]["dropout"]).to(a.device); m.load_state_dict(q["state_dict"]); z = skor(rd, "gru", y, s)
        P = {k: predict(m, [x[:, q["keep"]] for x in X], Y, device=a.device)[1] for k, (X, Y) in dz.items()}; f = float(np.abs(P["ham"] - z["hedef_test_p"]).max())
        if f > 5e-3: raise SystemExit(f"gru {y} s{s}: kayıtlı skor yeniden üretilemedi (fark {f:.4f})")
        HN[y, s] = P["hnorm"]
    print(f"hastane normalizasyonu {y}: bitti", flush=True)


# --- tablolar ---
def fark(y, A, B):
    """hasta gruplu bootstrap; A, B: tohum başına skor listesi. {ölçüt: (A ort, B ort, fark, alt, üst)}"""
    z = skor(rd, "gru", y, a.tohumlar[0]); yy, pid = z["hedef_test_y"].astype(float), pidler(z, "hedef_test", y); sn = H.sinirlar(pid); hs = np.repeat(np.arange(len(sn) - 1), np.diff(sn)); W = np.vstack([np.ones(len(sn) - 1), H.bootstrap_agirliklari(len(sn) - 1, a.B, 0)]); o = []
    for L in (A, B):
        r = []
        for p in L: p = np.asarray(p, float); i = H.sirala(p); g = H.grup_sinirlari(p[i]); r.append([H.agirlikli_auc(yy[i], w[hs[i]], g) for w in W])
        o.append(np.mean(r, 0))
    d = o[0] - o[1]; return {ad: (o[0][0, j], o[1][0, j], d[0, j], *np.percentile(d[1:, j], [2.5, 97.5])) for j, ad in enumerate(("AUROC", "AUPRC"))}


lam0 = oku(rd, "gru_coral", YON[0], a.tohumlar[0])["hiperparametre"].get("coral"); md = ["# Düzeltilmiş veriyle yinelenen son parçalar", "", f"{len(a.tohumlar)} tohum; %95 GA hasta gruplu bootstrap (B = {a.B}). Hedef test daha önce açılmıştı; seçim yapılmadı.", "", "## Deep CORAL λ ve hastane bazlı normalizasyon (gru'ya göre, hedef test)", "", "| Yöntem | Yön | Doğrulama AUPRC | AUROC (gru) | AUROC farkı | AUPRC farkı |", "|---|---|---|---|---|---|"]
for y in YON:
    G = [skor(rd, "gru", y, s)["hedef_test_p"] for s in a.tohumlar]; L = [(f"CORAL λ = {lam0:g} (var olan)", rd)] * (lam0 not in a.lamda) + [(f"CORAL λ = {l:g}", kol[l]) for l in a.lamda]; en = []
    yz = lambda ad, dv, r: f"| {ad} | {y} | {dv} | {r['AUROC'][0]:.3f} ({r['AUROC'][1]:.3f}) | " + " | ".join(f"{r[k][2]:+.3f} [{r[k][3]:+.3f}, {r[k][4]:+.3f}]" for k in ("AUROC", "AUPRC")) + " |"
    for ad, d in L: dv = np.mean([oku(d, "gru_coral", y, s)["dogrulama"]["AUPRC"] for s in a.tohumlar]); en.append((dv, ad)); md.append(yz(ad, f"{dv:.4f}", fark(y, [skor(d, "gru_coral", y, s)["hedef_test_p"] for s in a.tohumlar], G)))
    md.append(yz("Hastane bazlı normalizasyon", "–", fark(y, [HN[y, s] for s in a.tohumlar], G))); md.append(f"| *Doğrulamanın seçtiği λ* | {y} | {max(en)[1]} | | | |"); print("tablo:", y, flush=True)
md += ["", "## EM ile hedef sepsis oranı kestirimi (saat düzeyi, %)", "", "| Model | Yön | EM kestirimi (tohumlar) | Gerçek |", "|---|---|---|---|"]
for m in ("gbm", "gbm_davranissiz", "gru"):
    for y in YON: J = [oku(rd, m, y, s) for s in a.tohumlar]; md.append(f"| {m} | {y} | " + ", ".join(f"{100 * j['kalibrasyon']['oncul']['hedef_em']:.2f}" for j in J) + f" | {100 * J[0]['hedef_test']['pozitif_orani']:.2f} |")
md += ["", "## PhysioNet'te aynı yatış saatinde AUROC", "", "| Model | Yön | Kaynak içi test | Aynı saatte | Hedef test | Aynı saatte |", "|---|---|---|---|---|---|"]
for m in ("gbm_davranissiz", "gbm", "rf"):
    for y in YON:
        r = []
        for s in a.tohumlar:
            z = skor(rd, m, y, s)
            for k in ("kaynak_ici_test", "hedef_test"): p, yy, pid = z[f"{k}_p"], z[f"{k}_y"].astype(int), pidler(z, k, y); assert len(pid) == len(p); sn = H.sinirlar(pid); st = np.arange(len(pid)) - np.repeat(sn[:-1], np.diff(sn)); r += [b23.roc_auc_score(yy, p), b23.saatli_auc(yy, p, st)]
        r = np.reshape(r, (-1, 4)).mean(0); md.append(f"| {m} | {y} | " + " | ".join(f"{x:.3f}" for x in r) + " |")
open(f"{out}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md)); print(f"toplam {(time.time() - t0) / 60:.0f} dk")
