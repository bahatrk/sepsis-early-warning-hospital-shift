# Alan sınıflayıcısı: A ile eICUdemo'yi ayıran değişkenler

Girdi: her saatte son gözlenen ham değerler (eksik = NaN, LightGBM eksikliği kendisi ele alır) + Age, HospAdmTime, ICULOS, Gender, Unit1, Unit2. 3 katlı, hasta gruplu çapraz doğrulama; AUROC 0,5 = ayırt edemiyor, 1,0 = tamamen ayırıyor.

| Değişken kümesi | Alan AUROC |
|---|---|
| tum_degiskenler | 0.993 |
| yalniz_olculen_34 | 0.987 |
| yalniz_statik_ve_ikili | 0.898 |
| yalniz_olcum_maskesi_34 | 0.846 |
| statik_ve_ikili_haric_Age | 0.894 |

## Tek başına ayırt edicilik (en yüksekten) ve çıkarıldığında kalan ayırt edicilik

Son sütun eksiklikten bağımsızdır: yalnızca değişkenin o saatte ÖLÇÜLDÜĞÜ satırlarda, yalnızca değerine bakarak ayrım (birim/çözünürlük farkını gösterir; ölçüm sıklığı farkını göstermez).

| Değişken | Tek başına AUROC | Bu değişken çıkarılınca (tüm diğerleri) | Yalnızca ölçülen saatlerde, yalnızca değer |
|---|---|---|---|
| HospAdmTime | 0.785 | 0.992 | 0.785 |
| DBP | 0.766 | 0.987 | 0.634 |
| PTT | 0.729 | 0.991 | 0.669 |
| FiO2 | 0.691 | 0.992 | 0.698 |
| Unit1 | 0.686 | 0.993 | 0.686 |
| Unit2 | 0.686 | 0.993 | 0.686 |
| ICULOS | 0.680 | 0.991 | 0.680 |
| BaseExcess | 0.659 | 0.993 | 0.696 |
| Phosphate | 0.652 | 0.991 | 0.586 |
| SaO2 | 0.625 | 0.992 | 0.743 |
| pH | 0.617 | 0.993 | 0.570 |
| Bilirubin_total | 0.612 | 0.993 | 0.577 |
| AST | 0.611 | 0.993 | 0.594 |
| Hct | 0.609 | 0.993 | 0.621 |
| Temp | 0.608 | 0.993 | 0.603 |
| Alkalinephos | 0.608 | 0.993 | 0.524 |
| Magnesium | 0.607 | 0.993 | 0.522 |
| PaCO2 | 0.604 | 0.993 | 0.581 |
| O2Sat | 0.588 | 0.993 | 0.585 |
| Hgb | 0.587 | 0.993 | 0.608 |
| MAP | 0.580 | 0.993 | 0.577 |
| HCO3 | 0.580 | 0.993 | 0.579 |
| Potassium | 0.571 | 0.994 | 0.597 |
| Calcium | 0.569 | 0.991 | 0.514 |
| Age | 0.560 | 0.993 | 0.560 |
| Resp | 0.559 | 0.993 | 0.568 |
| SBP | 0.552 | 0.993 | 0.533 |
| BUN | 0.548 | 0.993 | 0.537 |
| Chloride | 0.544 | 0.993 | 0.545 |
| Glucose | 0.541 | 0.993 | 0.555 |
| Lactate | 0.539 | 0.993 | 0.533 |
| Creatinine | 0.538 | 0.993 | 0.518 |
| EtCO2 | 0.533 | 0.992 | — |
| Fibrinogen | 0.527 | 0.993 | 0.447 |
| Bilirubin_direct | 0.524 | 0.993 | 0.460 |
| WBC | 0.524 | 0.993 | 0.529 |
| HR | 0.520 | 0.993 | 0.515 |
| Platelets | 0.510 | 0.993 | 0.509 |
| Gender | 0.507 | 0.993 | 0.507 |
| TroponinI | 0.498 | 0.993 | — |
