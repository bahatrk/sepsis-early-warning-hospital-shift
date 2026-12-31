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


def test_yakalama_ozyukleme_esigi_yeniden_bulur():
    r = np.random.default_rng(1); nh = 6; hr = r.integers(0, nh, 6000); ref = r.normal(size=6000) + hr * .3; he = r.integers(0, nh, 300); en = r.normal(size=300) + 1 + he * .3
    W = np.stack([np.ones(nh)] + [np.bincount(r.integers(0, nh, nh), minlength=nh) for _ in range(30)]).astype(float); g, B = b.yakalama_ozyukleme(en, he, ref, hr, 1 / 24, W)
    assert abs(B[0] - g) < .01                                               # ağırlıklar 1 iken gözlenen değer
    for w, x in zip(W, B):                                                   # doğrudan çoğaltarak hesap
        rr = np.repeat(ref, w[hr].astype(int)); ee = np.repeat(en, w[he].astype(int)); assert abs((ee > np.quantile(rr, 1 - 1 / 24)).mean() - x) < .012
