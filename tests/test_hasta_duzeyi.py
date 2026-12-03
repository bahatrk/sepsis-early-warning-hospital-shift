import json, os, subprocess, sys
from pathlib import Path
import numpy as np, yaml
from sklearn.metrics import roc_auc_score, average_precision_score
from sepsis.evaluation import hasta as H


def test_fayda_elle_hesap():
    lab = np.r_[np.zeros(6), np.ones(14)].astype(bool)          # t_sepsis = 6 + 6 = 12, n = 20
    best = np.zeros(20, bool); best[0:16] = True
    assert abs(H._fayda(lab, best) - 7.5) < 1e-9                  # 3,5 (erken rampa) + 4 (geç rampa)
    assert abs(H._fayda(lab, np.zeros(20, bool)) + 10.0) < 1e-9  # kaçırma cezası
    assert abs(H._fayda(np.zeros(10, bool), np.ones(10, bool)) + 0.5) < 1e-9   # 10 yanlış alarm × −0,05
    y = np.r_[lab, np.zeros(10)].astype(np.int8); pid = np.r_[np.zeros(20), np.ones(10)].astype(int)
    o, b, i = H.hasta_faydalari(y, np.r_[best, np.zeros(10, bool)], pid)
    assert H.normalize_fayda(o, b, i) == 1.0
    o, b, i = H.hasta_faydalari(y, np.zeros(30, bool), pid)
    assert H.normalize_fayda(o, b, i) == 0.0


def test_erken_uyari_ve_yakalama():
    y = np.r_[np.zeros(6), np.ones(14), np.zeros(10)].astype(np.int8); pid = np.r_[np.zeros(20), np.ones(10)].astype(int)
    alarm = np.zeros(30, bool); alarm[8] = True; alarm[25] = True     # septikte saat 8 (t_sepsis 12 → 4 sa erken); sepsissizde 1 yanlış alarm
    oz = H.hasta_ozeti(y, alarm, pid); m = H.hasta_metrikleri(oz)
    assert oz["erken_uyari"][0] == 4 and m["hasta_duyarlilik"] == 1.0 and m["hasta_ozgulluk"] == 0.0
    assert abs(m["yanlis_alarm_24s"] - 2.4) < 1e-9


def test_agirlikli_auc_sklearn_ile_ayni():
    r = np.random.default_rng(0); y = (r.random(3000) < 0.1).astype(float); p = r.random(3000) + y * 0.3
    o = H.sirala(p)
    a, ap_ = H.agirlikli_auc(y[o], np.ones(3000))
    assert abs(a - roc_auc_score(y, p)) < 1e-9 and abs(ap_ - average_precision_score(y, p)) < 1e-9
    w = r.integers(0, 3, 3000).astype(float)                       # tam sayı ağırlık = satır tekrarı
    a, ap_ = H.agirlikli_auc(y[o], w[o]); rep = np.repeat(np.arange(3000), w.astype(int))
    assert abs(a - roc_auc_score(y[rep], p[rep])) < 1e-9 and abs(ap_ - average_precision_score(y[rep], p[rep])) < 1e-9
    q = np.round(p, 1)                                             # çok sayıda eşit skor (GBM gibi)
    o = H.sirala(q); son = H.grup_sinirlari(q[o])
    a, ap_ = H.agirlikli_auc(y[o], w[o], son)
    assert abs(a - roc_auc_score(y[rep], q[rep])) < 1e-9 and abs(ap_ - average_precision_score(y[rep], q[rep])) < 1e-9


def test_betik_uc_uca(tmp_path):
    r = np.random.default_rng(1); pid = np.repeat(np.arange(60), 30); y = np.zeros(len(pid), np.int8)
    for h in range(0, 60, 5): y[h * 30 + 15: h * 30 + 30] = 1
    root = Path(__file__).resolve().parents[1]; rd = tmp_path / "res"; pdir = tmp_path / "proc"
    (pdir / "A_B").mkdir(parents=True); np.savez(pdir / "A_B" / "hedef_test.npz", pid=pid)
    for m, guc in (("iyi", 2.0), ("kotu", 0.3)):
        for s in (0, 1):
            d = rd / "modeller" / f"{m}_A_B_seed{s}"; d.mkdir(parents=True)
            p = r.random(len(y)) + guc * y
            np.savez(d / "skorlar.npz", hedef_test_y=y, hedef_test_p=p, dogrulama_p=r.random(500) + 0.5, adaptasyon_p=p[:800])
    cfg = yaml.safe_load(open(root / "configs/default.yaml", encoding="utf-8"))
    cfg["paths"].update(results_dir=str(rd), processed_dir=str(pdir))
    (tmp_path / "c.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    env = {**os.environ, "SEPSIS_CONFIG": str(tmp_path / "c.yaml"), "PYTHONPATH": str(root / "src")}
    subprocess.run([sys.executable, "scripts/11_hasta_duzeyi.py", "--modeller", "iyi", "kotu", "--karsilastir", "iyi:kotu",
                    "--yonler", "A->B", "--seeds", "0", "1", "--B", "50"], cwd=root, env=env, check=True, capture_output=True, text=True)
    j = json.load(open(rd / "hasta_duzeyi" / "ozet.json", encoding="utf-8"))["yonler"]["A->B"]
    assert j["hasta_sayisi"] == 60 and j["septik_hasta"] == 12
    k = [c for c in j["karsilastirma"] if c["metrik"] == "AUROC"][0]
    assert k["fark"] > 0 and k["ga"][0] > 0 and k["p"] < 0.05


def test_sinirlar_hamdan_onislemeyle_ayni(raw_dir, tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load(open(root / "configs/default.yaml", encoding="utf-8"))
    cfg["paths"].update(raw_dir=raw_dir, split_csv=str(tmp_path / "b.csv"), processed_dir=str(tmp_path / "proc"),
                        artifacts_dir=str(tmp_path / "art"), results_dir=str(tmp_path / "res"))
    (tmp_path / "c.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    env = {**os.environ, "SEPSIS_CONFIG": str(tmp_path / "c.yaml"), "PYTHONPATH": str(root / "src")}
    run = lambda *a: subprocess.run([sys.executable, *a], cwd=root, env=env, check=True, capture_output=True, text=True)
    run("scripts/01_make_split.py"); run("scripts/02_preprocess.py", "A->B")
    pid_proc = np.load(tmp_path / "proc" / "A_B" / "hedef_test.npz")["pid"]
    monkeypatch.setattr(sys, "argv", ["x", "--modeller", "yok"]); monkeypatch.setenv("SEPSIS_CONFIG", str(tmp_path / "c.yaml"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("m11", root / "scripts/11_hasta_duzeyi.py"); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert np.array_equal(m.hasta_sinirlari_hamdan("A->B"), pid_proc)


def test_pencere_cok_erken_alarmi_saymaz():
    y = np.r_[np.zeros(40), np.ones(10)].astype(np.int8); pid = np.zeros(50, int)   # t_sepsis = 46
    alarm = np.zeros(50, bool); alarm[2] = True; alarm[40] = True
    assert H.hasta_ozeti(y, alarm, pid)["erken_uyari"][0] == 44                      # pencere yok: saat 2'deki ilgisiz alarm
    assert H.hasta_ozeti(y, alarm, pid, pencere=12)["erken_uyari"][0] == 6           # pencere: saat 40
    a2 = np.zeros(50, bool); a2[2] = True
    assert not H.hasta_ozeti(y, a2, pid, pencere=12)["yakalandi"][0]


def test_ablasyon_betigi(tmp_path):
    r = np.random.default_rng(2); pid = np.repeat(np.arange(40), 30); y = np.zeros(len(pid), np.int8)
    for h in range(0, 40, 4): y[h * 30 + 15: h * 30 + 30] = 1
    root = Path(__file__).resolve().parents[1]; kok = tmp_path / "kok"; pdir = tmp_path / "proc"
    (pdir / "A_B").mkdir(parents=True); np.savez(pdir / "A_B" / "hedef_test.npz", pid=pid)
    for rd, model, guc in (("results_uyum", "gbm_davranissiz", 2.0), ("results_uyum", "gbm", 1.0),
                           ("results_gbm_final2", "gbm_davranissiz", 1.5), ("results_gbm_final2", "gbm", 0.8)):
        for s in (0, 1, 2):
            d = kok / rd / "modeller" / f"{model}_A_B_seed{s}"; d.mkdir(parents=True)
            p = r.random(len(y)) + guc * y
            np.savez(d / "skorlar.npz", hedef_test_y=y, hedef_test_p=p, dogrulama_p=r.random(500) + 0.4, adaptasyon_p=p[:600])
    cfg = yaml.safe_load(open(root / "configs/default.yaml", encoding="utf-8")); cfg["paths"].update(processed_dir=str(pdir))
    (tmp_path / "c.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    env = {**os.environ, "SEPSIS_CONFIG": str(tmp_path / "c.yaml"), "PYTHONPATH": str(root / "src")}
    subprocess.run([sys.executable, "scripts/12_ablasyon.py", "--kok", str(kok), "--yonler", "A->B", "--seeds", "0", "1", "2", "--B", "40"],
                   cwd=root, env=env, check=True, capture_output=True, text=True)
    j = json.load(open(kok / "results_uyum" / "ablasyon" / "ozet.json", encoding="utf-8"))["yonler"]["A->B"]
    assert set(j["tohum_metrikleri"]) == {"v2_tam", "v2_-uyum", "v2_-davranissiz", "v2_-esik", "temel_gbm", "temel_gbm_ham"}
    k = [c for c in j["karsilastirma"] if c["a"] == "v2_tam" and c["b"] == "temel_gbm_ham" and c["metrik"] == "AUROC"][0]
    assert k["fark"] > 0 and k["p"] < 0.05
