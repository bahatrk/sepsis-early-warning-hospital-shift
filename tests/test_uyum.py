import numpy as np, pandas as pd
from sepsis.data.uyum import uyumla


def test_uyumla_kurallari():
    df = pd.DataFrame({"Age": [88.99, 100.0], "Temp": [36.67, 37.04], "Calcium": [1.12, 8.3], "FiO2": [-50.0, 40.0],
                       "TroponinI": [0.3, 5.1], "PTT": [32.24, 249.0], "HospAdmTime": [0.19, -8.734], "HCO3": [23.5, 24.0],
                       "HR": [80.0, np.nan], "SepsisLabel": [0, 1]})
    d = uyumla(df)
    assert d.Age.tolist() == [88.0, 89.0]                       # taban + 89'da kesme
    assert d.Temp.tolist() == [36.7, 37.0]
    assert np.isnan(d.Calcium[0]) and d.Calcium[1] == 8.3      # iyonize Ca -> eksik
    assert np.isnan(d.FiO2[0]) and d.FiO2[1] == 0.4             # geçersiz -> eksik, yüzde -> kesir
    assert d.TroponinI.isna().all()
    assert d.PTT.tolist() == [32.2, 150.0]
    assert d.HospAdmTime.tolist() == [0.0, -8.7]
    assert d.HCO3.tolist() == [24.0, 24.0]                      # bankacı yuvarlaması değil: 23.5 -> 24 (round half even da 24)
    assert np.isnan(d.HR[1]) and d.SepsisLabel.tolist() == [0, 1]   # eksik korunur, etiket dokunulmaz
    assert list(d.columns) == list(df.columns)
    assert df.Age[0] == 88.99                                   # girdi değişmez


def test_uyumla_eksik_sutunlarda_calisir():
    d = uyumla(pd.DataFrame({"HR": [70.4]}))
    assert d.HR.tolist() == [70.0]


def test_onisleme_uyum_acik_calisir(raw_dir, tmp_path):
    import json, os, subprocess, sys, yaml
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load(open(root / "configs/default.yaml", encoding="utf-8"))
    cfg["paths"].update(raw_dir=raw_dir, split_csv=str(tmp_path / "bolme.csv"), processed_dir=str(tmp_path / "proc"),
                        artifacts_dir=str(tmp_path / "art"), results_dir=str(tmp_path / "res"))
    cfg["preprocess"]["birim_uyumu"] = True
    (tmp_path / "cfg.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    env = {**os.environ, "SEPSIS_CONFIG": str(tmp_path / "cfg.yaml"), "PYTHONPATH": str(root / "src")}
    run = lambda *a: subprocess.run([sys.executable, *a], cwd=root, env=env, check=True, capture_output=True, text=True)
    run("scripts/01_make_split.py")
    r = run("scripts/02_preprocess.py", "A->B")
    assert "Birim uyumu: açık" in r.stdout
    assert json.load(open(tmp_path / "proc" / "A_B" / "parametreler.json"))["birim_uyumu"] is True
