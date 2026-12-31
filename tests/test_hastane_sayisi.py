import importlib.util, pathlib
import numpy as np
from sklearn.metrics import roc_auc_score
sp = importlib.util.spec_from_file_location("b27", pathlib.Path(__file__).parents[1] / "scripts/27_hastane_sayisi.py"); b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b)


def test_dagit_ve_plan():
    assert b.dagit([100, 10, 100], 90).sum() == 90 and b.dagit([100, 10, 100], 90)[1] == 10 and b.dagit([50], 50)[0] == 50
    boy = {i: 100 + 37 * i for i in range(30)}; L, M = b.plan(boy); assert M == sorted(boy.values())[-10]
    assert len({tuple(x[4]) for x in L if x[1] == 1}) == 10 and all(len(set(x[4])) == x[1] and sum(boy[h] for h in x[4]) >= M for x in L) and b.plan(boy) == (L, M)


def test_olcut_dogrudan_hesapla_ayni():
    r = np.random.default_rng(0); n = 40000; y = (r.random(n) < .03).astype(int); h = r.integers(0, 5, n); p = (r.normal(size=n) + y).astype(np.float32); ns = y == 0
    en, he = (r.normal(size=300) + 1).astype(np.float32), r.integers(0, 5, 300); Z = b.histogram(y, p, h, 5, en, he, ns); auc, yk = b.olcut(Z, np.array([[1.] * 5, [2, 0, 1, 1, 1]]))
    assert abs(auc[0] - roc_auc_score(y, p)) < 1e-3 and abs(yk[0] - (en > np.quantile(p[ns], 1 - 1 / 24)).mean()) < .012
    w = np.array([2, 0, 1, 1, 1])[h]; assert abs(auc[1] - roc_auc_score(np.repeat(y, w), np.repeat(p, w))) < 1e-3


def test_izgara_plani():
    boy = {i: int(3000 * .85 ** i) + 60 for i in range(30)}; L, _ = b.plan_izgara(boy); bu = sorted(boy.values(), reverse=True)
    assert {int(x[0][4:]) for x in L} == {bu[9] // 2, bu[9], bu[4], 2 * bu[4], 4 * bu[4]} and max(int(x[0][4:]) for x in L if x[1] == 1) == bu[4]
    assert all(sum(boy[h] for h in x[4]) >= int(x[0][4:]) for x in L) and abs(b.etkin([10, 10, 10]) - 3) < 1e-9 and b.etkin([5]) == 1
