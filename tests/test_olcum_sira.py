import numpy as np
from sepsis.models import olcum_duzeltme as OD, olcum_sira as OS


def veri(n=60000, nh=6, V=3):
    r = np.random.default_rng(0); hid = r.integers(0, nh, n) * 7; saat = r.integers(0, 120, n); pid = np.arange(n); q = r.random((nh, V)) * .6 + .1
    return np.log1p(r.geometric(q[hid // 7]) - 1).astype(np.float32), r.binomial(6, q[hid // 7]).astype(np.float32), saat, hid, pid


def test_her_hastanede_duzgun_dagilim_ve_sira_korunur():
    s, c, saat, hid, pid = veri(); x = OS.sira(s, c, saat, hid, pid, OS.dagilim(s, c, saat, hid, kappa=1e-9)); assert x.min() >= 0 and x.max() <= 1
    for h in np.unique(hid): assert np.abs(np.quantile(x[hid == h], [.1, .5, .9], axis=0) - np.array([.1, .5, .9])[:, None]).max() < .03
    m = (hid == 7) & (OD.dilim(saat) == 2); a, b = c[m, 0], x[m, 3]; assert all(b[a == i].max() <= b[a == i + 1].min() + 1e-6 for i in range(6) if (a == i).any() and (a == i + 1).any())


def test_yeni_hastane_yalniz_referanstan():
    s, c, saat, hid, pid = veri(); e = hid != 14; u = (hid == 14) & (pid % 3 == 0); G = OS.dagilim(s[e], c[e], saat[e], hid[e])["G"]; D = OS.dagilim(s[u], c[u], saat[u], hid[u], G); z = (hid == 14) & ~u
    x = OS.sira(s[z], c[z], saat[z], hid[z], pid[z], D); assert abs(x.mean() - .5) < .02
    try: OS.sira(s[e], c[e], saat[e], hid[e], pid[e], D); assert False
    except KeyError: pass


def test_uyarlama_her_hastanede_en_az_bir_hasta():
    import importlib.util, pathlib
    sp = importlib.util.spec_from_file_location("b28", pathlib.Path(__file__).parents[1] / "scripts/28_k3_capraz.py"); b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b)
    hs = np.repeat([5, 9, 151], [1000, 40, 2]); u = b.uyarlama_sec(hs, np.random.default_rng(0)); assert [u[hs == h].sum() for h in (5, 9, 151)] == [300, 12, 1]
