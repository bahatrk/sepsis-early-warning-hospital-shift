# Alan sınıflayıcısı: A ile B'yi ayıran değişkenler

Girdi: her saatte son gözlenen ham değerler (eksik = NaN, LightGBM eksikliği kendisi ele alır) + Age, HospAdmTime, ICULOS, Gender, Unit1, Unit2. 3 katlı, hasta gruplu çapraz doğrulama; AUROC 0,5 = ayırt edemiyor, 1,0 = tamamen ayırıyor.

| Değişken kümesi | Alan AUROC |
|---|---|
| tum_degiskenler | 0.999 |
| yalniz_olculen_34 | 0.999 |
| yalniz_statik_ve_ikili | 0.968 |

## Tek başına ayırt edicilik (en yüksekten) ve çıkarıldığında kalan ayırt edicilik

| Değişken | Tek başına AUROC | Bu değişken çıkarılınca (tüm diğerleri) |
|---|---|---|
| Age | 0.975 | 0.999 |
| Temp | 0.920 | 0.999 |
| Creatinine | 0.918 | 0.999 |
| HCO3 | 0.914 | 0.999 |
| Chloride | 0.870 | 0.999 |
| BaseExcess | 0.795 | 0.999 |
| HospAdmTime | 0.752 | 0.999 |
| DBP | 0.751 | 0.998 |
| PTT | 0.736 | 0.999 |
| SaO2 | 0.732 | 0.999 |
| FiO2 | 0.694 | 0.999 |
| Lactate | 0.694 | 0.999 |
| MAP | 0.679 | 0.999 |
| PaCO2 | 0.673 | 0.999 |
| pH | 0.655 | 0.999 |
| Hct | 0.640 | 0.999 |
| TroponinI | 0.634 | 0.999 |
| Hgb | 0.619 | 0.999 |
| Resp | 0.614 | 0.999 |
| Calcium | 0.609 | 0.999 |
| Unit1 | 0.600 | 0.999 |
| Unit2 | 0.600 | 0.999 |
| Phosphate | 0.594 | 0.999 |
| EtCO2 | 0.581 | 0.999 |
| WBC | 0.580 | 0.999 |
| Potassium | 0.576 | 0.999 |
| SBP | 0.576 | 0.999 |
| Bilirubin_total | 0.569 | 0.999 |
| Magnesium | 0.565 | 0.999 |
| HR | 0.565 | 0.999 |
| BUN | 0.563 | 0.999 |
| Alkalinephos | 0.549 | 0.999 |
| Platelets | 0.547 | 0.999 |
| AST | 0.541 | 0.999 |
| O2Sat | 0.529 | 0.999 |
| Bilirubin_direct | 0.521 | 0.999 |
| ICULOS | 0.517 | 0.999 |
| Glucose | 0.513 | 0.999 |
| Fibrinogen | 0.507 | 0.999 |
| Gender | 0.504 | 0.999 |
