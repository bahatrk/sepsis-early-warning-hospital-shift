import numpy as np
from sepsis.models import olcum_duzeltme as OD
from sepsis.models.gbm import WIN


def veri(seed=0, hastane=(1, 2), oran=(.2, .8), n=60, T=30, v=3):
    r = np.random.default_rng(seed); M, S, C, s, h = [], [], [], [], []
    for a, o in zip(hastane, oran):
        for _ in range(n):
            m = (r.random((T, v)) < o).astype(np.float32); son = np.full(v, np.nan); d = np.zeros((T, v))
            for t in range(T):
                son[m[t] > 0] = t; d[t] = np.where(np.isnan(son), t + 1, t - son)
            M.append(m); S.append(np.log1p(d)); s.append(np.arange(T)); h.append(np.full(T, a))
            C.append(np.stack([m[max(0, t - WIN + 1):t + 1].sum(0) for t in range(T)]))
    return [np.concatenate(x) for x in (M, S, C, s, h)]


def test_hastane_farki_gider():
    M, S, C, s, h = veri(); G = OD.genel(M, S, s); B = OD.hastane(M, S, s, h, G, kappa=0.0); Z = OD.duzelt(M, S, C, s, h, B)
    fark = lambda A: np.abs(A[h == 1].mean(0) - A[h == 2].mean(0)).max()
    assert fark(C) > 2 and fark(Z[:, :3]) < 1e-3 and fark(Z[:, 6:]) < .05


def test_hastane_ici_bilgi_kalir():
    M, S, C, s, h = veri(); G = OD.genel(M, S, s); Z = OD.duzelt(M, S, C, s, h, OD.hastane(M, S, s, h, G))
    k = (h == 1) & (s == 20)
    assert np.corrcoef(C[k, 0], Z[k, 6])[0, 1] > .999                    # aynı hastane ve saatte sıralama değişmez


def test_gelecege_bakmaz():
    M, S, C, s, h = veri(); G = OD.genel(M, S, s); B = OD.hastane(M, S, s, h, G); Z = OD.duzelt(M, S, C, s, h, B); k = 17
    assert np.allclose(OD.duzelt(M[:k], S[:k], C[:k], s[:k], h[:k], B), Z[:k])


def test_buzulme_ve_eksik_hastane():
    M, S, C, s, h = veri(n=1); G = OD.genel(M, S, s); B = OD.hastane(M, S, s, h, G, kappa=1e9)
    assert np.allclose(B[1]["r"], G["r"], atol=1e-5)
    try: OD.duzelt(M, S, C, s, np.full(len(s), 9), B); assert False
    except KeyError: pass
