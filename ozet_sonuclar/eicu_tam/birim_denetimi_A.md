# Birim / ölçek denetimi (uyumlaştırılmış veri): A ile eICU

Hastalar: A 4000, eICU 4000 — PhysioNet hastalarının hiçbiri herhangi bir yönde test kümesinde değil; etiket okunmadı.

## Şüpheli değişkenler

- **EtCO2**: ölçüm oranı çok farklı (A 0.000, eICU 0.036)
- **BaseExcess**: ölçüm oranı çok farklı (A 0.105, eICU 0.018)
- **pH**: ölçüm oranı çok farklı (A 0.114, eICU 0.024)
- **PaCO2**: ölçüm oranı çok farklı (A 0.088, eICU 0.024)
- **SaO2**: p5–p95 aralıkları az örtüşüyor (0.24)
- **Bilirubin_direct**: medyan oranı 0.231 ≈ mg/dL <-> mmol/L (Ca)
- **Glucose**: ölçüm oranı çok farklı (A 0.121, eICU 0.055)
- **Lactate**: ölçüm oranı çok farklı (A 0.034, eICU 0.011)
- **Magnesium**: ölçüm oranı çok farklı (A 0.079, eICU 0.031)
- **Phosphate**: ölçüm oranı çok farklı (A 0.051, eICU 0.020)
- **Hct**: ölçüm oranı çok farklı (A 0.117, eICU 0.051)
- **PTT**: ölçüm oranı çok farklı (A 0.048, eICU 0.013)
- **Fibrinogen**: ölçüm oranı çok farklı (A 0.007, eICU 0.002)
- **HospAdmTime**: medyan oranı 1.82 ≈ mg/dL <-> mmol/L (Mg)
- **ICULOS**: medyan oranı 1.9 ≈ mg/dL <-> mmol/L (Mg); p5–p95 aralıkları az örtüşüyor (0.24)
- **Unit1**: ölçüm oranı çok farklı (A 0.508, eICU 0.221)
- **Unit2**: ölçüm oranı çok farklı (A 0.508, eICU 0.221)


# Alan sınıflayıcısı: A ile eICU'yi ayıran değişkenler

Girdi: her saatte son gözlenen ham değerler (eksik = NaN, LightGBM eksikliği kendisi ele alır) + Age, HospAdmTime, ICULOS, Gender, Unit1, Unit2. 3 katlı, hasta gruplu çapraz doğrulama; AUROC 0,5 = ayırt edemiyor, 1,0 = tamamen ayırıyor.

| Değişken kümesi | Alan AUROC |
|---|---|
| tum_degiskenler | 0.990 |
| yalniz_olculen_34 | 0.980 |
| yalniz_statik_ve_ikili | 0.892 |
| yalniz_olcum_maskesi_34 | 0.839 |
| statik_ve_ikili_haric_Age | 0.886 |

## Tek başına ayırt edicilik (en yüksekten) ve çıkarıldığında kalan ayırt edicilik

