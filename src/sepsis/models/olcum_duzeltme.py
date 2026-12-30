"""K2: ölçüm davranışı sütunlarının hastaneye göre düzeltilmesi (docs/protokol_eicu.md, Bölüm 4; 30 Aralık 2026'da donduruldu).

Beklenen değerler yalnızca ETİKETSİZ veriden hesaplanır: hastane h, yatış saati dilimi t, değişken v için
  r[h,t,v]  = (ölçülen saat sayısı + KAPPA * r_genel[t,v]) / (saat sayısı + KAPPA)
  g[h,t,v]  = son ölçümden geçen sürenin (saat) aynı biçimde büzülmüş ortalaması
r_genel ve g_genel eğitim hastanelerinin toplu ortalamasıdır. Düzeltilmiş sütunlar (K0'daki sütunların yerine, aynı sayıda):
  maske: M − r;   son 6 saatteki sayı: (C − E) / sqrt(E + 0,5), E = son 6 saatin r toplamı;   süre: log[(d + 1) / (g + 1)]
"""
import numpy as np
from sepsis.models.gbm import WIN, _lagged

DILIM = np.array([6, 12, 24, 48, 96])                                    # 0–5, 6–11, 12–23, 24–47, 48–95, 96+
KAPPA = 200.0


def dilim(saat):
    return np.searchsorted(DILIM, saat, side="right")


def _topla(A, t, h, n_h):
    k = h * (len(DILIM) + 1) + t; n_k = n_h * (len(DILIM) + 1)
    return np.stack([np.bincount(k, weights=A[:, j], minlength=n_k) for j in range(A.shape[1])], 1).reshape(n_h, len(DILIM) + 1, -1), \
        np.bincount(k, minlength=n_k).reshape(n_h, len(DILIM) + 1, 1).astype(float)


def genel(M, sure, saat):
    """eğitim satırlarından toplu ortalamalar; sure = log1p(son ölçümden geçen saat) (ön işlemedeki sütun)"""
    h = np.zeros(len(saat), int); sM, n = _topla(M, dilim(saat), h, 1); sD, _ = _topla(np.expm1(sure), dilim(saat), h, 1)
    return {"r": (sM / np.maximum(n, 1))[0], "g": (sD / np.maximum(n, 1))[0]}


def hastane(M, sure, saat, hid, G, kappa=KAPPA):
    """hastane başına büzülmüş beklenen değerler: {hospitalid: {"r": (dilim, v), "g": (dilim, v)}}"""
    u, h = np.unique(hid, return_inverse=True)
    sM, n = _topla(M, dilim(saat), h, len(u)); sD, _ = _topla(np.expm1(sure), dilim(saat), h, len(u))
    r = (sM + kappa * G["r"]) / (n + kappa); g = (sD + kappa * G["g"]) / (n + kappa)
    return {int(a): {"r": r[i], "g": g[i]} for i, a in enumerate(u)}


def duzelt(M, sure, sayi6, saat, hid, B):
    """(N, 3 * v) düzeltilmiş sütunlar. Satırlar hasta içinde ardışık ve saat sıralı olmalı; yalnızca o ana kadarki satırlar kullanılır."""
    eksik = set(np.unique(hid).tolist()) - set(B)
    if eksik: raise KeyError(f"beklenen değeri hesaplanmamış hastane: {sorted(eksik)}")
    u, h = np.unique(hid, return_inverse=True); t = dilim(saat)
    R = np.stack([B[int(a)]["r"] for a in u])[h, t].astype(np.float32)
    g = np.stack([np.log1p(B[int(a)]["g"]) for a in u])[h, t].astype(np.float32)
    E = np.zeros_like(R)
    for j in range(WIN): E += np.where((saat >= j)[:, None], _lagged(R, j), 0.0)
    return np.hstack([M - R, sure - g, (sayi6 - E) / np.sqrt(E + 0.5)]).astype(np.float32)
