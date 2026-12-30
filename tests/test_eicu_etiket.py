import numpy as np
from sepsis.data.eicu_etiket import coklu_antibiyotik, sepsis_ani


def test_ayni_saatte_iki_kayit_sayilir():
    assert coklu_antibiyotik([5, 5]).tolist() == [5]
    assert coklu_antibiyotik([5]).tolist() == []
    assert coklu_antibiyotik([]).tolist() == []


def test_pencere_24_saat():
    assert coklu_antibiyotik([0, 24]).tolist() == [0]
    assert coklu_antibiyotik([0, 25]).tolist() == []


def test_sofa_tabani():
    s = np.array([3, 1, 1, 3, 3])                       # düşüp yeniden yükseliyor
    assert sepsis_ani(s, [4]) == 3                      # kümülatif en düşük değere göre artış
    assert sepsis_ani(s, [4], taban="ilk") is None      # ilk saate göre artış yok


def test_olay_disinda_none():
    assert sepsis_ani(np.array([0, 0, 3]), []) is None
    assert sepsis_ani(np.array([0, 0, 3]), [500]) is None
