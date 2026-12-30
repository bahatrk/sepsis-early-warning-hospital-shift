"""eICU için ikinci sepsis etiketi: Moor vd. (2023) kuralı.

Kaynak kod: BorgwardtLab/multicenter-sepsis (susp_inf(abx_min_count = 2, positive_cultures = TRUE, si_mode = "or"); sep3(si_window = "any"))
ve eth-mds/ricu (abx_count_win = 24 sa; delta_fun = delta_cummin). Antibiyotik KAYITLARI sayılır: aynı saatteki iki kayıt 2 sayılır.
Uyarlama: SOFA bu çalışmanın hesabıdır (15) ve başlangıç, PhysioNet 2019 ile tutarlı olsun diye min(t_şüphe, t_SOFA)'dır.
"""
import numpy as np


def coklu_antibiyotik(kayit_saatleri, en_az=2, pencere=24):
    """kayit_saatleri: her antibiyotik kaydının saati (tekrarlı olabilir). Bu saatten başlayan pencerede en az `en_az` kayıt olan saatler."""
    a = np.sort(np.asarray(kayit_saatleri, float)); s = np.unique(a)
    n = np.searchsorted(a, s + pencere, side="right") - np.searchsorted(a, s, side="left")
    return s[n >= en_az]


def sepsis_ani(sofa, olaylar, once=48, sonra=24, artis=2, taban="cummin"):
    """Bütün şüphe olayları içinde en erken min(t_şüphe, t_SOFA); yoksa None. taban: 'cummin' (Moor vd.) ya da 'ilk' (eski etiket)."""
    L, en = len(sofa), None
    for ts in olaylar:
        a0, a1 = int(max(0, np.floor(ts - once))), int(min(L - 1, np.floor(ts + sonra)))
        if a0 > a1: continue
        p = np.asarray(sofa[a0:a1 + 1], float)
        k = np.flatnonzero(p - (np.minimum.accumulate(p) if taban == "cummin" else p[0]) >= artis)
        if len(k): en = float(min(ts, a0 + k[0])) if en is None else float(min(en, ts, a0 + k[0]))
    return en
