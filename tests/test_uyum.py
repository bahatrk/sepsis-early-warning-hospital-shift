import numpy as np, pandas as pd
from sepsis.data.uyum import uyumla


def test_uyumla_kurallari():
    df = pd.DataFrame({"Age": [88.99, 100.0], "Temp": [36.67, 37.04], "Calcium": [1.12, 8.3], "FiO2": [-50.0, 40.0],
                       "TroponinI": [0.3, 5.1], "PTT": [32.24, 249.0], "HospAdmTime": [0.19, -8.734], "HCO3": [23.5, 24.0],
                       "HR": [80.0, np.nan], "SepsisLabel": [0, 1]})
    d = uyumla(df)
    assert d.Age.tolist() == [88.0, 89.0]                       # taban + 89'da kesme
    assert d.Temp.tolist() == [36.7, 37.0]
    assert np.isnan(d.Calcium[0]) and d.Calcium[1] == 8.3      # iyonize Ca -> eksik
    assert np.isnan(d.FiO2[0]) and d.FiO2[1] == 0.4             # geçersiz -> eksik, yüzde -> kesir
    assert d.TroponinI.isna().all()
    assert d.PTT.tolist() == [32.2, 150.0]
    assert d.HospAdmTime.tolist() == [0.0, -8.7]
    assert d.HCO3.tolist() == [24.0, 24.0]                      # bankacı yuvarlaması değil: 23.5 -> 24 (round half even da 24)
    assert np.isnan(d.HR[1]) and d.SepsisLabel.tolist() == [0, 1]   # eksik korunur, etiket dokunulmaz
    assert list(d.columns) == list(df.columns)
    assert df.Age[0] == 88.99                                   # girdi değişmez


def test_uyumla_eksik_sutunlarda_calisir():
    d = uyumla(pd.DataFrame({"HR": [70.4]}))
    assert d.HR.tolist() == [70.0]
