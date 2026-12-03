# Alan sınıflayıcısı: A ile B'yi ayıran değişkenler

Girdi: her saatte son gözlenen ham değerler (eksik = NaN, LightGBM eksikliği kendisi ele alır) + Age, HospAdmTime, ICULOS, Gender, Unit1, Unit2. 3 katlı, hasta gruplu çapraz doğrulama; AUROC 0,5 = ayırt edemiyor, 1,0 = tamamen ayırıyor.

| Değişken kümesi | Alan AUROC |
|---|---|
| tum_degiskenler | 0.999 |
| yalniz_olculen_34 | 0.998 |
| yalniz_statik_ve_ikili | 0.782 |
| yalniz_olcum_maskesi_34 | 0.870 |
| statik_ve_ikili_haric_Age | 0.770 |

## Tek başına ayırt edicilik (en yüksekten) ve çıkarıldığında kalan ayırt edicilik

Son sütun eksiklikten bağımsızdır: yalnızca değişkenin o saatte ÖLÇÜLDÜĞÜ satırlarda, yalnızca değerine bakarak ayrım (birim/çözünürlük farkını gösterir; ölçüm sıklığı farkını göstermez).

| Değişken | Tek başına AUROC | Bu değişken çıkarılınca (tüm diğerleri) | Yalnızca ölçülen saatlerde, yalnızca değer |
|---|---|---|---|
| HCO3 | 0.909 | 0.999 | 0.548 |
| Chloride | 0.870 | 0.999 | 0.570 |
| BaseExcess | 0.785 | 0.999 | 0.618 |
| DBP | 0.750 | 0.997 | 0.634 |
| PTT | 0.732 | 0.999 | 0.550 |
| HospAdmTime | 0.694 | 0.999 | 0.694 |
| FiO2 | 0.694 | 0.999 | 0.652 |
| pH | 0.655 | 0.999 | 0.520 |
| PaCO2 | 0.654 | 0.999 | 0.556 |
| MAP | 0.641 | 0.999 | 0.635 |
| Hct | 0.640 | 0.999 | 0.633 |
| Hgb | 0.619 | 0.999 | 0.625 |
| Resp | 0.608 | 0.999 | 0.593 |
| Unit1 | 0.600 | 0.999 | 0.600 |
| Unit2 | 0.600 | 0.999 | 0.600 |
| Temp | 0.595 | 0.999 | 0.564 |
| Phosphate | 0.594 | 0.999 | 0.516 |
| SaO2 | 0.583 | 0.999 | 0.692 |
| EtCO2 | 0.581 | 0.998 | — |
| WBC | 0.580 | 0.999 | 0.562 |
| Calcium | 0.574 | 0.999 | 0.563 |
| SBP | 0.572 | 0.999 | 0.572 |
| Bilirubin_total | 0.569 | 0.999 | 0.595 |
| Creatinine | 0.569 | 0.999 | 0.547 |
| HR | 0.565 | 0.999 | 0.562 |
| Potassium | 0.564 | 0.999 | 0.539 |
| Magnesium | 0.564 | 0.999 | 0.526 |
| BUN | 0.563 | 0.999 | 0.520 |
| Age | 0.551 | 0.999 | 0.551 |
| Alkalinephos | 0.549 | 0.999 | 0.553 |
| Platelets | 0.547 | 0.999 | 0.524 |
| Lactate | 0.544 | 0.999 | 0.538 |
| AST | 0.540 | 0.999 | 0.602 |
| O2Sat | 0.521 | 0.999 | 0.516 |
| Bilirubin_direct | 0.521 | 0.999 | 0.480 |
| ICULOS | 0.517 | 0.999 | 0.517 |
| Glucose | 0.513 | 0.999 | 0.529 |
| Fibrinogen | 0.507 | 0.999 | 0.516 |
| Gender | 0.504 | 0.999 | 0.504 |
| TroponinI | 0.497 | 0.999 | — |
