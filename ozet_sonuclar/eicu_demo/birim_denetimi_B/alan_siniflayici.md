# Alan sınıflayıcısı: B ile eICUdemo'yi ayıran değişkenler

Girdi: her saatte son gözlenen ham değerler (eksik = NaN, LightGBM eksikliği kendisi ele alır) + Age, HospAdmTime, ICULOS, Gender, Unit1, Unit2. 3 katlı, hasta gruplu çapraz doğrulama; AUROC 0,5 = ayırt edemiyor, 1,0 = tamamen ayırıyor.

| Değişken kümesi | Alan AUROC |
|---|---|
| tum_degiskenler | 0.997 |
| yalniz_olculen_34 | 0.994 |
| yalniz_statik_ve_ikili | 0.877 |
| yalniz_olcum_maskesi_34 | 0.756 |
| statik_ve_ikili_haric_Age | 0.874 |

## Tek başına ayırt edicilik (en yüksekten) ve çıkarıldığında kalan ayırt edicilik

Son sütun eksiklikten bağımsızdır: yalnızca değişkenin o saatte ÖLÇÜLDÜĞÜ satırlarda, yalnızca değerine bakarak ayrım (birim/çözünürlük farkını gösterir; ölçüm sıklığı farkını göstermez).

| Değişken | Tek başına AUROC | Bu değişken çıkarılınca (tüm diğerleri) | Yalnızca ölçülen saatlerde, yalnızca değer |
|---|---|---|---|
| HCO3 | 0.895 | 0.996 | 0.659 |
| Chloride | 0.866 | 0.996 | 0.619 |
| Unit1 | 0.786 | 0.997 | 0.786 |
| Unit2 | 0.786 | 0.997 | 0.786 |
| ICULOS | 0.669 | 0.997 | 0.669 |
| HospAdmTime | 0.668 | 0.997 | 0.668 |
| FiO2 | 0.666 | 0.997 | 0.619 |
| BaseExcess | 0.650 | 0.997 | 0.622 |
| Resp | 0.618 | 0.997 | 0.613 |
| SaO2 | 0.608 | 0.997 | 0.601 |
| Temp | 0.593 | 0.997 | 0.586 |
| O2Sat | 0.578 | 0.997 | 0.570 |
| BUN | 0.576 | 0.997 | 0.552 |
| Creatinine | 0.575 | 0.997 | 0.552 |
| HR | 0.575 | 0.997 | 0.565 |
| Age | 0.573 | 0.997 | 0.573 |
| Calcium | 0.570 | 0.997 | 0.568 |
| MAP | 0.561 | 0.997 | 0.547 |
| Bilirubin_total | 0.560 | 0.997 | 0.588 |
| Magnesium | 0.559 | 0.997 | 0.548 |
| Alkalinephos | 0.544 | 0.997 | 0.553 |
| Hgb | 0.544 | 0.998 | 0.532 |
| pH | 0.543 | 0.997 | 0.543 |
| EtCO2 | 0.543 | 0.997 | 0.604 |
| PaCO2 | 0.543 | 0.997 | 0.570 |
| AST | 0.541 | 0.997 | 0.503 |
| SBP | 0.539 | 0.997 | 0.532 |
| DBP | 0.538 | 0.997 | 0.520 |
| Phosphate | 0.536 | 0.997 | 0.552 |
| Potassium | 0.536 | 0.997 | 0.550 |
| WBC | 0.532 | 0.997 | 0.526 |
| Hct | 0.531 | 0.997 | 0.527 |
| Glucose | 0.530 | 0.997 | 0.555 |
| PTT | 0.528 | 0.997 | 0.623 |
| Platelets | 0.525 | 0.997 | 0.509 |
| Gender | 0.519 | 0.997 | 0.519 |
| Fibrinogen | 0.515 | 0.997 | 0.462 |
| Lactate | 0.507 | 0.997 | 0.510 |
| Bilirubin_direct | 0.500 | 0.997 | 0.485 |
| TroponinI | 0.490 | 0.997 | — |
