import importlib.util, pathlib
import numpy as np
from sepsis.evaluation import hasta as H
sp = importlib.util.spec_from_file_location("b23", pathlib.Path(__file__).parents[1] / "scripts/23_eicu_kilitli_test.py"); b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b)


def test_hizli_yakalama_ve_yanlis_alarm():
    r = np.random.default_rng(0); y, pid, p = [], [], []
    for i in range(200):
        T = int(r.integers(8, 60)); q = np.zeros(T, int)
        if r.random() < .3: q[int(r.integers(0, T)):] = 1
        y.append(q); pid.append(np.full(T, i)); p.append(r.random(T))
    y, pid, p = map(np.concatenate, (y, pid, p)); s = H.sinirlar(pid); sep = np.maximum.reduceat(y, s[:-1]) > 0
    ns = ~np.repeat(sep, np.diff(s)); t = float(np.quantile(p[ns], 1 - 1 / 24)); m = H.hasta_metrikleri(H.hasta_ozeti(y, p > t, pid, pencere=12.0))
    assert abs((b.pencere_en_cok(y, pid, p) > t).mean() - m["hasta_duyarlilik"]) < 1e-12 and abs(m["yanlis_alarm_24s"] - 1) < .02
