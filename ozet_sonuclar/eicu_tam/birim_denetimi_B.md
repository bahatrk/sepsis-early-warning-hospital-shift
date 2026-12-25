# Birim / ölçek denetimi (uyumlaştırılmış veri): B ile eICU

Hastalar: B 4000, eICU 4000 — PhysioNet hastalarının hiçbiri herhangi bir yönde test kümesinde değil; etiket okunmadı.

## Şüpheli değişkenler

- **EtCO2**: ölçüm oranı çok farklı (B 0.077, eICU 0.036)
- **BaseExcess**: ölçüm oranı çok farklı (B 0.002, eICU 0.018)
- **HCO3**: ölçüm oranı çok farklı (B 0.002, eICU 0.068)
- **FiO2**: ölçüm oranı çok farklı (B 0.023, eICU 0.171)
- **SaO2**: ölçüm oranı çok farklı (B 0.019, eICU 0.040)
- **Chloride**: ölçüm oranı çok farklı (B 0.006, eICU 0.053)
- **Glucose**: ölçüm oranı çok farklı (B 0.225, eICU 0.055)
- **Fibrinogen**: ölçüm oranı çok farklı (B 0.005, eICU 0.002)
- **HospAdmTime**: medyan oranı 0.46 ≈ mg/dL <-> mmol/L (Mg)
- **ICULOS**: medyan oranı 2 ≈ mg/dL <-> mmol/L (Mg)
- **Unit1**: ölçüm oranı çok farklı (B 0.708, eICU 0.221)
- **Unit2**: ölçüm oranı çok farklı (B 0.708, eICU 0.221)


# Alan sınıflayıcısı: B ile eICU'yi ayıran değişkenler

Girdi: her saatte son gözlenen ham değerler (eksik = NaN, LightGBM eksikliği kendisi ele alır) + Age, HospAdmTime, ICULOS, Gender, Unit1, Unit2. 3 katlı, hasta gruplu çapraz doğrulama; AUROC 0,5 = ayırt edemiyor, 1,0 = tamamen ayırıyor.

| Değişken kümesi | Alan AUROC |
|---|---|
| tum_degiskenler | 0.998 |
| yalniz_olculen_34 | 0.995 |
| yalniz_statik_ve_ikili | 0.863 |
| yalniz_olcum_maskesi_34 | 0.770 |
| statik_ve_ikili_haric_Age | 0.863 |

## Tek başına ayırt edicilik (en yüksekten) ve çıkarıldığında kalan ayırt edicilik

