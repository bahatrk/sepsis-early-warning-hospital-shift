"""K3: ölçüm davranışının hastane içi sırası (docs/protokol_eicu_ek11.md).

K2 (olcum_duzeltme.py) hastaneye özgü sürekli bir sayı çıkardığı için sonuç sütunu hastanenin kimliğini taşır. K3, "son ölçümden geçen saat" ve
"son 6 saatteki ölçüm sayısı"nı, aynı hastanenin aynı yatış saati dilimindeki ETİKETSİZ saatleri içindeki sırasına (0-1) çevirir. Eşit değerler hasta ve
değişken başına sabit bir rastgele sayı ile dağıtılır; böylece her hastanede dağılım yaklaşık düzgündür. Az verili dilimler genel dağılıma büzülür.
Maske sütunu kullanılmaz: süre = 0 zaten "bu saatte ölçüldü" demektir.
"""
import numpy as np
from sepsis.models.olcum_duzeltme import DILIM, KAPPA, dilim

UST = 200                                                                # saat; daha uzun süreler bir kutuda
_N = UST + 1


def _kutu(sure, sayi6):
    """sure: log1p(saat)"""
    return np.hstack([np.clip(np.rint(np.expm1(sure)), 0, UST), np.rint(sayi6)]).astype(np.int64)


def dagilim(sure, sayi6, saat, hid, genel=None, kappa=KAPPA):
    """{'h': hastaneler, 'F': (hastane, dilim, sütun, kutu) birikimli dağılım, 'G': (dilim, sütun, kutu) genel}. genel: eğitimden gelen G (yeni hastanede)"""
    K = _kutu(sure, sayi6); u, h = np.unique(hid, return_inverse=True); nt, V = len(DILIM) + 1, K.shape[1]; t = dilim(saat); C = np.zeros((len(u), nt, V, _N))
    for j in range(V): C[:, :, j] = np.bincount((h * nt + t) * _N + K[:, j], minlength=len(u) * nt * _N).reshape(len(u), nt, _N)
    C = np.cumsum(C, -1); n = C[..., -1:]
    G = C.sum(0) / np.maximum(n.sum(0), 1) if genel is None else genel
    return dict(h=u, F=(C + kappa * G) / (n + kappa), G=G)


def sira(sure, sayi6, saat, hid, pid, D, tohum=0):
    """(N, 2 * v) sütun; 0-1"""
    eksik = set(np.unique(hid).tolist()) - set(D["h"].tolist())
    if eksik: raise KeyError(f"dağılımı hesaplanmamış hastane: {sorted(eksik)}")
    K = _kutu(sure, sayi6); h = np.searchsorted(D["h"], hid); t = dilim(saat); _, p = np.unique(pid, return_inverse=True); U = np.random.default_rng([20270111, tohum]).random((p.max() + 1, K.shape[1]), np.float32); o = np.empty(K.shape, np.float32)
    for j in range(K.shape[1]):
        F = D["F"][:, :, j]; ust = F[h, t, K[:, j]]; alt = np.where(K[:, j] > 0, F[h, t, np.maximum(K[:, j] - 1, 0)], 0.0); o[:, j] = alt + (ust - alt) * U[p, j]
    return o
