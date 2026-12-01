# Alan sınıflayıcısı: A ile B'yi ayıran değişkenler

Girdi: her saatte son gözlenen ham değerler (eksik = NaN, LightGBM eksikliği kendisi ele alır) + Age, HospAdmTime, ICULOS, Gender, Unit1, Unit2. 3 katlı, hasta gruplu çapraz doğrulama; AUROC 0,5 = ayırt edemiyor, 1,0 = tamamen ayırıyor.

| Değişken kümesi | Alan AUROC |
|---|---|
| tum_degiskenler | 0.999 |
| yalniz_olculen_34 | 0.999 |
| yalniz_statik_ve_ikili | 0.968 |
| yalniz_olcum_maskesi_34 | 0.870 |
| statik_ve_ikili_haric_Age | 0.815 |

## Tek başına ayırt edicilik (en yüksekten) ve çıkarıldığında kalan ayırt edicilik

Son sütun eksiklikten bağımsızdır: yalnızca değişkenin o saatte ÖLÇÜLDÜĞÜ satırlarda, yalnızca değerine bakarak ayrım (birim/çözünürlük farkını gösterir; ölçüm sıklığı farkını göstermez).

| Değişken | Tek başına AUROC | Bu değişken çıkarılınca (tüm diğerleri) | Yalnızca ölçülen saatlerde, yalnızca değer |
|---|---|---|---|
| Age | 0.975 | 0.999 | 0.975 |
| Temp | 0.920 | 0.999 | 0.837 |
| Creatinine | 0.918 | 0.999 | 0.935 |
| HCO3 | 0.914 | 0.999 | 0.837 |
| Chloride | 0.870 | 0.999 | 0.568 |
| BaseExcess | 0.795 | 0.999 | 0.903 |
| HospAdmTime | 0.752 | 0.999 | 0.752 |
| DBP | 0.751 | 0.998 | 0.636 |
| PTT | 0.736 | 0.999 | 0.551 |
| SaO2 | 0.732 | 0.999 | 0.953 |
| FiO2 | 0.694 | 0.999 | 0.665 |
| Lactate | 0.694 | 0.999 | 0.815 |
| MAP | 0.679 | 0.999 | 0.671 |
| PaCO2 | 0.673 | 0.999 | 0.625 |
| pH | 0.655 | 0.999 | 0.520 |
| Hct | 0.640 | 0.999 | 0.633 |
| TroponinI | 0.634 | 0.999 | 0.786 |
| Hgb | 0.619 | 0.999 | 0.625 |
| Resp | 0.614 | 0.999 | 0.600 |
| Calcium | 0.609 | 0.999 | 0.656 |
| Unit1 | 0.600 | 0.999 | 0.600 |
| Unit2 | 0.600 | 0.999 | 0.600 |
| Phosphate | 0.594 | 0.999 | 0.515 |
| EtCO2 | 0.581 | 0.999 | — |
| WBC | 0.580 | 0.999 | 0.562 |
| Potassium | 0.576 | 0.999 | 0.569 |
| SBP | 0.576 | 0.999 | 0.576 |
| Bilirubin_total | 0.569 | 0.999 | 0.595 |
| Magnesium | 0.565 | 0.999 | 0.526 |
| HR | 0.565 | 0.999 | 0.561 |
| BUN | 0.563 | 0.999 | 0.520 |
| Alkalinephos | 0.549 | 0.999 | 0.554 |
| Platelets | 0.547 | 0.999 | 0.524 |
| AST | 0.541 | 0.999 | 0.602 |
| O2Sat | 0.529 | 0.999 | 0.526 |
| Bilirubin_direct | 0.521 | 0.999 | 0.480 |
| ICULOS | 0.517 | 0.999 | 0.517 |
| Glucose | 0.513 | 0.999 | 0.530 |
| Fibrinogen | 0.507 | 0.999 | 0.516 |
| Gender | 0.504 | 0.999 | 0.504 |
