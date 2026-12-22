"""Web uygulaması uçtan uca: küçük modeller paketlenir (her tür: lgbm, sk, gru, grud), uçlar denenir; ayrıca paketleme betiği."""
import json, os, shutil, subprocess, sys
from pathlib import Path
import joblib, lightgbm as lgb, numpy as np, pytest, torch, yaml
from sklearn.linear_model import LogisticRegression
from sepsis.data.loader import find_patient_files, read_patient
from sepsis.data.preprocess import fit_params, transform, save_params, feature_names
from sepsis.data.uyum import uyumla
from sepsis.models.gbm import build_features
from sepsis.models.gru import CausalGRU
from sepsis.models.grud import GRUD, grud_indices

ROOT = Path(__file__).resolve().parents[1]
H = {"hidden": 8, "layers": 1, "dropout": 0.0}


def _paket(raw_dir, kok: Path):
    files = sorted(find_patient_files(raw_dir).values())[:60]
    frames = [uyumla(read_patient(f)) for f in files]
    params = fit_params(frames); params["birim_uyumu"] = True; names = feature_names()
    Xs = [transform(f, params) for f in frames]; y = np.concatenate([f.SepsisLabel for f in frames])
    d = kok / "A_B"; d.mkdir(parents=True)
    save_params(params, str(d / "parametreler.json")); json.dump(names, open(d / "ozellikler.json", "w"))
    for ad, dav in (("v2", False), ("gbm", True)):
        F = np.vstack([build_features(x, np.arange(len(x)), names, davranis=dav)[0] for x in Xs])
        (d / ad).mkdir(); lgb.train({"objective": "binary", "num_leaves": 4, "verbose": -1}, lgb.Dataset(F, label=y), 5).save_model(str(d / ad / "model.txt"))
        json.dump({"ad": ad, "tur": "lgbm", "davranis": dav, "esik": 0.02, "en_iyi_tur": 5, "esik_turu": "uyarlanmis" if ad == "v2" else "dogrulama",
                   "metrikler": {"hedef_AUROC": [0.8, 0.01]}}, open(d / ad / "meta.json", "w"))
    F = np.vstack([build_features(x, np.arange(len(x)), names, davranis=True)[0] for x in Xs])
    (d / "lr").mkdir(); joblib.dump(LogisticRegression(max_iter=100).fit(F, y), d / "lr" / "model.joblib")
    json.dump({"ad": "lr", "tur": "sk", "davranis": True, "esik": 0.05}, open(d / "lr" / "meta.json", "w"))
    for ad, m in (("gru", CausalGRU(len(names), **H)), ("grud", GRUD(grud_indices(names), H["hidden"], H["dropout"]))):
        (d / ad).mkdir(); torch.save({"state_dict": m.state_dict(), "n_features": len(names), "keep": list(range(len(names))), "cfg": H}, d / ad / "model.pt")
        json.dump({"ad": ad, "tur": ad, "esik": 0.5}, open(d / ad / "meta.json", "w"))
    m = GRUD(grud_indices(names), H["hidden"], H["dropout"], decay_x=False, decay_h=False); (d / "grud_decaysiz").mkdir()
    torch.save({"state_dict": m.state_dict(), "n_features": len(names), "keep": list(range(len(names))), "cfg": H}, d / "grud_decaysiz" / "model.pt")
    json.dump({"ad": "grud_decaysiz", "tur": "grud", "curume": False, "esik": 0.5}, open(d / "grud_decaysiz" / "meta.json", "w"))
    shutil.copy(files[0], d / "ornek_sepsissiz_test.psv")
    return files


@pytest.fixture()
def istemci(raw_dir, tmp_path, monkeypatch):
    files = _paket(raw_dir, tmp_path / "web")
    monkeypatch.setenv("WEB_DIR", str(tmp_path / "web"))
    from importlib import reload
    import sepsis.api.main as m; reload(m)
    from fastapi.testclient import TestClient
    return TestClient(m.app), files


def test_saglik_modeller_ve_ana_sayfa(istemci):
    c, _ = istemci
    assert c.get("/").status_code == 200
    assert set(c.get("/saglik").json()["yonler"]["A_B"]) == {"v2", "gbm", "lr", "gru", "grud", "grud_decaysiz"}
    ms = c.get("/modeller").json()["A_B"]
    assert [m["ad"] for m in ms["modeller"]] == ["v2", "gbm", "lr", "grud", "grud_decaysiz", "gru"] and ms["ornekler"] == ["ornek_sepsissiz_test.psv"]


def test_cok_modelli_tahmin(istemci):
    c, files = istemci
    r = c.post("/tahmin", data={"yon": "A_B", "modeller": "v2,gbm,lr,gru,grud,grud_decaysiz"}, files={"dosya": ("p.psv", open(files[0], "rb").read())}).json()
    n = len(read_patient(files[0]))
    assert len(r["saat"]) == n and len(r["sonuclar"]) == 6 and len(r["etiket"]) == n
    for s in r["sonuclar"]:
        assert len(s["risk"]) == n and all(0 <= v <= 1 for v in s["risk"]) and s["alarm_saat_sayisi"] == sum(s["alarm"])


def test_ornek_ve_hatalar(istemci):
    c, files = istemci
    assert c.get("/ornek/A_B/ornek_sepsissiz_test.psv").status_code == 200
    assert c.get("/ornek/A_B/../../etc/passwd").status_code == 404
    assert c.post("/tahmin", data={"yon": "A_B", "modeller": "yok"}, files={"dosya": ("p.psv", open(files[0], "rb").read())}).status_code == 400
    assert c.post("/tahmin", data={"yon": "X_Y"}, files={"dosya": ("p.psv", open(files[0], "rb").read())}).status_code == 400
    assert c.post("/tahmin", files={"dosya": ("k.psv", b"a|b\n1|2\n")}).status_code == 400


def test_sepsisli_hasta_erken_uyari_alani(istemci, tmp_path):
    c, files = istemci
    import pandas as pd
    df = read_patient(files[0]).copy(); df["SepsisLabel"] = 0; df.loc[df.index[min(10, len(df) - 1):], "SepsisLabel"] = 1
    b = df.to_csv(sep="|", index=False).encode()
    r = c.post("/tahmin", data={"yon": "A_B", "modeller": "v2"}, files={"dosya": ("s.psv", b)}).json()
    assert r["sepsis_baslangic_saati"] == min(10, len(df) - 1) + 7 and "zamaninda_yakaladi" in r["sonuclar"][0]


def test_paketleme_betigi(raw_dir, tmp_path):
    cfg = yaml.safe_load(open(ROOT / "configs/default.yaml", encoding="utf-8"))
    cfg["paths"].update(raw_dir=raw_dir, split_csv=str(tmp_path / "b.csv"), processed_dir=str(tmp_path / "p"),
                        artifacts_dir=str(tmp_path / "art"), results_dir=str(tmp_path / "res"))
    cfg["preprocess"]["birim_uyumu"] = True
    (tmp_path / "c.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    env = {**os.environ, "SEPSIS_CONFIG": str(tmp_path / "c.yaml"), "PYTHONPATH": str(ROOT / "src")}
    subprocess.run([sys.executable, "scripts/01_make_split.py"], cwd=ROOT, env=env, check=True, capture_output=True)
    b = lgb.train({"objective": "binary", "verbose": -1}, lgb.Dataset(np.random.rand(200, 3), label=np.r_[np.zeros(190), np.ones(10)]), 3)
    for s, a in ((0, 0.10), (1, 0.12)):
        d = tmp_path / "res" / "modeller" / f"gbm_davranissiz_A_B_seed{s}"; d.mkdir(parents=True)
        json.dump({"dogrulama": {"AUPRC": a}, "en_iyi_epoch": 2, "esik": 0.1, "hedef_test": {"AUROC": 0.8, "AUPRC": 0.09},
                   "kaynak_ici_test": {"AUROC": 0.81}, "hedef_uyarlama": {"uyarlanmis_esik": {"esik": 0.07}}}, open(d / "sonuc.json", "w"))
        (tmp_path / "art" / "gbm_davranissiz" / "A_B").mkdir(parents=True, exist_ok=True); b.save_model(str(tmp_path / "art" / "gbm_davranissiz" / "A_B" / f"seed{s}.txt"))
    (tmp_path / "res" / "hasta_duzeyi").mkdir()
    json.dump({"yonler": {"A->B": {"tohum_metrikleri": {"gbm_davranissiz|uyarlanmis": [{"fayda": 0.25, "hasta_duyarlilik": 0.38, "hasta_ozgulluk": 0.97, "yanlis_alarm_24s": 0.46}]}}}},
              open(tmp_path / "res" / "hasta_duzeyi" / "ozet.json", "w"))
    r = subprocess.run([sys.executable, "scripts/13_web_modeli.py", "--yonler", "A->B", "--cikti", str(tmp_path / "web")],
                       cwd=ROOT, env=env, check=True, capture_output=True, text=True)
    meta = json.load(open(tmp_path / "web" / "A_B" / "v2" / "meta.json", encoding="utf-8"))
    assert meta["tohum"] == 1 and meta["esik"] == 0.07 and meta["tur"] == "lgbm"          # en yüksek doğrulama AUPRC
    assert meta["metrikler"]["fayda"][0] == 0.25 and meta["metrikler"]["tohum_sayisi"] == 2
    assert "[atlandı] A->B gbm" in r.stdout                                              # dosyası olmayan model atlanır
    assert (tmp_path / "web" / "A_B" / "parametreler.json").exists()
