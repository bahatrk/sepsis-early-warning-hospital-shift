"""LightGBM model.txt dosyası CRLF satır sonlarıyla kaydedilmiş olsa da web kataloğu yükleyebilmeli (Windows + Git autocrlf)."""
import numpy as np
import pytest

lgb = pytest.importorskip("lightgbm")
from sepsis.api.modeller import lgbm_yukle


def test_crlf_model_yuklenir(tmp_path):
    r = np.random.default_rng(0); X = r.normal(size=(400, 5)); y = (X[:, 0] + r.normal(size=400) > 0).astype(int)
    m = lgb.train({"objective": "binary", "verbose": -1, "num_leaves": 4}, lgb.Dataset(X, y), num_boost_round=20)
    lf = tmp_path / "lf.txt"; m.save_model(str(lf))
    crlf = tmp_path / "crlf.txt"; crlf.write_bytes(lf.read_bytes().replace(b"\n", b"\r\n"))
    assert np.allclose(lgbm_yukle(str(crlf)).predict(X), m.predict(X))
    assert np.allclose(lgbm_yukle(str(lf)).predict(X), m.predict(X))
