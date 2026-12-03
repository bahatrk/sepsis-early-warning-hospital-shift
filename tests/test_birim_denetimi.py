import json, os, subprocess, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_birim_denetimi_calisir_ve_test_hastasi_kullanmaz(raw_dir, tmp_path):
    cfg = yaml.safe_load(open(ROOT / "configs/default.yaml", encoding="utf-8"))
    cfg["paths"].update(raw_dir=raw_dir, split_csv=str(tmp_path / "bolme.csv"), processed_dir=str(tmp_path / "proc"),
                        artifacts_dir=str(tmp_path / "art"), results_dir=str(tmp_path / "res"))
    (tmp_path / "cfg.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    env = {**os.environ, "SEPSIS_CONFIG": str(tmp_path / "cfg.yaml"), "PYTHONPATH": str(ROOT / "src")}
    run = lambda *a: subprocess.run([sys.executable, *a], cwd=ROOT, env=env, check=True, capture_output=True, text=True)
    run("scripts/01_make_split.py")
    r = run("scripts/10_birim_denetimi.py")
    out = tmp_path / "res" / "birim_denetimi"
    for f in ("rapor.md", "istatistik.csv", "alan_siniflayici.md", "alan_siniflayici.json", "histogramlar_1.png"):
        assert (out / f).exists(), f
    j = json.load(open(out / "alan_siniflayici.json"))
    assert 0.0 <= j["alan"]["tum_degiskenler"] <= 1.0 and "Calcium" in j["tek"]
    assert "test kümesinde değil" in r.stdout
    assert "yalniz_olcum_maskesi_34" in j["alan"] and "tek_gozlenen" in j
    run("scripts/10_birim_denetimi.py", "--uyum")
    ju = json.load(open(tmp_path / "res" / "birim_denetimi_uyumlu" / "alan_siniflayici.json"))
    assert ju["uyum"] is True and 0.0 <= ju["alan"]["tum_degiskenler"] <= 1.0
