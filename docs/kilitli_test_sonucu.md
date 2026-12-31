# Kilitli test sonucu: eICU, eğitimde kullanılmamış 15 hastane

Kilit 31 Aralık 2026, 18:15'te (15:15 UTC) bir kez açıldı; commit `2e098b8`. Kurallar: `docs/protokol_eicu.md` ve Ek 1–7. Aşağıdaki tablolar betiğin çıktısıdır, değiştirilmedi. **Bu noktadan sonra yapılan ve protokolde yazmayan her analiz "sonradan" diye raporlanır.**

## Önceden yazılan karşılaştırmaların sonucu

| | Soru | Sonuç |
|---|---|---|
| P1 | K2'nin AUROC'u K1'den yüksek mi? | Gösterilemedi: +0,003 [−0,008; +0,017], Holm p = 0,68 |
| P2 | K2'nin AUROC'u K0'dan yüksek mi? | Gösterilemedi: −0,006 [−0,013; +0,005], Holm p = 0,47 |
| P3 | Öz-dikkatte K2 girdisi K0 ve K1'den iyi mi? (ikincil) | K1'e göre evet: +0,026 [+0,009; +0,049]. K0'a göre gösterilemedi: +0,007 [−0,005; +0,014] |
| P4 | 24 saatte 1 yanlış alarmda K2 daha çok hasta yakalıyor mu? (ikincil) | Evet: K1'e göre +6,1 puan [+3,2; +10,0], Holm p = 0,001; K0'a göre +3,2 puan [+0,2; +5,9], Holm p = 0,037 |
| P4 destek | Hasta özgüllüğü %70 iken de öyle mi? | Hayır: K1'e göre +0,8 puan [−1,2; +3,7]; K0'a göre −1,2 puan [−4,3; +1,4] |

**Ek 7'deki kurala göre yorum:** Destek ölçütü sağlanmadığı için K2'nin yakalama kazancı "alarmların daha çok hastaya dağılması" olarak yazılır; genel bir üstünlük olarak sunulmaz.

## Betiğin çıktısı

15 hastane, 7504 yatış, 460 sepsisli, 414311 saat; sepsisli saat oranı %1.11. Sepsisli kayıtlar başlangıç + 3 saatte kesildi. 5 tohum ortalaması; köşeli parantez: %95 GA (hastane gruplu bootstrap, B = 2000).

| Yöntem | AUROC | AUPRC | Aynı yatış saatinde AUROC | Yakalama (24 saatte 1 yanlış alarm) |
|---|---|---|---|---|
| K0: sütunlar olduğu gibi | 0.755 [0.732, 0.791] | 0.037 [0.031, 0.046] | 0.731 | 0.470 [0.414, 0.564] |
| K1: sütunlar çıkarılmış | 0.747 [0.726, 0.780] | 0.035 [0.030, 0.045] | 0.720 | 0.441 [0.393, 0.517] |
| K2: hastaneye göre düzeltilmiş | 0.749 [0.725, 0.784] | 0.037 [0.031, 0.047] | 0.732 | 0.503 [0.434, 0.602] |
| Anchor boosting (gamma 1) | 0.755 [0.730, 0.791] | 0.037 [0.031, 0.046] | 0.730 | 0.477 [0.413, 0.572] |
| Anchor boosting (cezalı, gamma 2) | 0.754 [0.731, 0.791] | 0.037 [0.031, 0.046] | 0.730 | 0.472 [0.416, 0.569] |
| Öz-dikkat, K0 girdisi | 0.736 [0.710, 0.779] | 0.035 [0.030, 0.044] | 0.716 | 0.489 [0.441, 0.583] |
| Öz-dikkat, K1 girdisi | 0.717 [0.693, 0.753] | 0.030 [0.026, 0.037] | 0.688 | 0.387 [0.354, 0.443] |
| Öz-dikkat, K2 girdisi | 0.743 [0.717, 0.779] | 0.037 [0.031, 0.046] | 0.725 | 0.529 [0.480, 0.595] |
| v2, hastane A'da eğitilmiş | 0.548 [0.517, 0.583] | 0.013 [0.010, 0.015] | 0.687 | 0.113 [0.072, 0.144] |
| gbm, hastane A'da eğitilmiş | 0.549 [0.518, 0.581] | 0.012 [0.010, 0.015] | 0.689 | 0.101 [0.064, 0.129] |
| rf, hastane A'da eğitilmiş | 0.527 [0.503, 0.551] | 0.011 [0.009, 0.014] | 0.683 | 0.045 [0.029, 0.057] |
| v2, hastane B'de eğitilmiş | 0.587 [0.565, 0.604] | 0.016 [0.013, 0.020] | 0.674 | 0.245 [0.222, 0.291] |
| gbm, hastane B'de eğitilmiş | 0.614 [0.589, 0.631] | 0.018 [0.015, 0.022] | 0.685 | 0.269 [0.227, 0.308] |
| rf, hastane B'de eğitilmiş | 0.574 [0.548, 0.599] | 0.014 [0.011, 0.018] | 0.693 | 0.157 [0.129, 0.185] |

### Karşılaştırmalar

| | Karşılaştırma | AUROC farkı | p | Holm p | AUPRC farkı | Yakalama farkı | Önde olduğu hastane | Wilcoxon p |
|---|---|---|---|---|---|---|---|---|
| P1 | K2 − K1 | +0.0026 [-0.008, +0.017] | 0.6790 | 0.6790 | +0.0012 [-0.000, +0.004] | +0.061 [+0.032, +0.100] | 10/15 | 0.4212 |
| P2 | K2 − K0 | -0.0058 [-0.013, +0.005] | 0.2360 | 0.4720 | -0.0001 [-0.001, +0.002] | +0.032 [+0.002, +0.059] | 9/15 | 1.0000 |
| P3a | dikkat_K2 − dikkat_K1 | +0.0262 [+0.009, +0.049] | 0.0050 | – | +0.0063 [+0.004, +0.010] | +0.142 [+0.105, +0.177] | 12/15 | 0.0256 |
| P3b | dikkat_K2 − dikkat_K0 | +0.0070 [-0.005, +0.014] | 0.3810 | – | +0.0017 [-0.001, +0.004] | +0.040 [-0.006, +0.065] | 8/15 | 0.3028 |
| ek | K2 − anchor | -0.0054 [-0.014, +0.005] | 0.2910 | – | -0.0000 [-0.001, +0.002] | +0.026 [+0.005, +0.054] | 10/15 | 0.9341 |
| ek | K2 − anchor_c | -0.0048 [-0.013, +0.006] | 0.3540 | – | +0.0001 [-0.001, +0.002] | +0.030 [-0.000, +0.060] | 10/15 | 0.7615 |
| ek | K2 − dikkat_K0 | +0.0134 [+0.002, +0.024] | 0.0280 | – | +0.0014 [-0.001, +0.005] | +0.013 [-0.047, +0.051] | 9/15 | 0.1354 |
| ek | K0 − K1 | +0.0084 [+0.002, +0.015] | 0.0090 | – | +0.0012 [-0.000, +0.003] | +0.029 [+0.013, +0.059] | 9/15 | 0.1876 |
| ek | dikkat_K0 − dikkat_K1 | +0.0191 [+0.005, +0.046] | 0.0030 | – | +0.0046 [+0.002, +0.010] | +0.102 [+0.067, +0.163] | 12/15 | 0.0833 |
| ek | v2_A − gbm_A | -0.0009 [-0.012, +0.010] | 0.8740 | – | +0.0009 [-0.000, +0.002] | +0.011 [-0.009, +0.035] | 7/15 | 0.6387 |
| ek | v2_B − gbm_B | -0.0268 [-0.032, -0.019] | 0.0005 | – | -0.0019 [-0.003, -0.001] | -0.023 [-0.038, +0.016] | 3/15 | 0.1070 |
| ek | K2 − v2_A | +0.2015 [+0.175, +0.238] | 0.0005 | – | +0.0238 [+0.018, +0.034] | +0.390 [+0.301, +0.515] | 14/15 | 0.0009 |
| ek | K2 − v2_B | +0.1622 [+0.142, +0.196] | 0.0005 | – | +0.0201 [+0.015, +0.030] | +0.257 [+0.161, +0.350] | 14/15 | 0.0043 |

### P4: hasta yakalama (Ek 7)

| Karşılaştırma | 24 saatte 1 yanlış alarmda fark | p | Holm p | Hasta özgüllüğü %70 iken fark | p |
|---|---|---|---|---|---|
| K2 − K1 | +0.061 [+0.032, +0.100] | 0.0005 | 0.0010 | +0.008 [-0.012, +0.037] | 0.3820 |
| K2 − K0 | +0.032 [+0.002, +0.059] | 0.0370 | 0.0370 | -0.012 [-0.043, +0.014] | 0.4030 |
| dikkat_K2 − dikkat_K1 | +0.142 [+0.105, +0.177] | 0.0005 | – | +0.073 [+0.041, +0.106] | 0.0005 |
| dikkat_K2 − dikkat_K0 | +0.040 [-0.006, +0.065] | 0.1570 | – | +0.035 [-0.005, +0.055] | 0.1300 |
| K2 − anchor | +0.026 [+0.005, +0.054] | 0.0270 | – | -0.025 [-0.057, +0.014] | 0.2310 |
| K2 − anchor_c | +0.030 [-0.000, +0.060] | 0.0560 | – | -0.024 [-0.051, +0.012] | 0.2040 |
| K2 − dikkat_K0 | +0.013 [-0.047, +0.051] | 0.5850 | – | +0.038 [+0.000, +0.057] | 0.0480 |
| K0 − K1 | +0.029 [+0.013, +0.059] | 0.0005 | – | +0.020 [+0.004, +0.046] | 0.0280 |
| dikkat_K0 − dikkat_K1 | +0.102 [+0.067, +0.163] | 0.0005 | – | +0.039 [+0.016, +0.086] | 0.0020 |
| v2_A − gbm_A | +0.011 [-0.009, +0.035] | 0.2240 | – | +0.016 [-0.015, +0.031] | 0.2890 |
| v2_B − gbm_B | -0.023 [-0.038, +0.016] | 0.2410 | – | -0.043 [-0.084, -0.016] | 0.0050 |
| K2 − v2_A | +0.390 [+0.301, +0.515] | 0.0005 | – | +0.200 [+0.152, +0.247] | 0.0005 |
| K2 − v2_B | +0.257 [+0.161, +0.350] | 0.0005 | – | +0.030 [-0.005, +0.104] | 0.1160 |

| Yöntem | Yakalama, hasta özgüllüğü %70 |
|---|---|
| K0: sütunlar olduğu gibi | 0.514 [0.451, 0.604] |
| K1: sütunlar çıkarılmış | 0.494 [0.424, 0.582] |
| K2: hastaneye göre düzeltilmiş | 0.502 [0.449, 0.581] |
| Anchor boosting (gamma 1) | 0.527 [0.450, 0.621] |
| Anchor boosting (cezalı, gamma 2) | 0.526 [0.454, 0.617] |
| Öz-dikkat, K0 girdisi | 0.464 [0.421, 0.546] |
| Öz-dikkat, K1 girdisi | 0.426 [0.364, 0.503] |
| Öz-dikkat, K2 girdisi | 0.499 [0.446, 0.567] |
| v2, hastane A'da eğitilmiş | 0.302 [0.265, 0.385] |
| gbm, hastane A'da eğitilmiş | 0.286 [0.249, 0.390] |
| rf, hastane A'da eğitilmiş | 0.240 [0.193, 0.348] |
| v2, hastane B'de eğitilmiş | 0.472 [0.416, 0.523] |
| gbm, hastane B'de eğitilmiş | 0.514 [0.468, 0.569] |
| rf, hastane B'de eğitilmiş | 0.389 [0.295, 0.494] |

### Birincil eşik: etiketsiz uyarlama skorlarının %95 yüzdeliği

| Yöntem | Alarm oranı | Zamanında yakalama | Hasta özgüllüğü | Yanlış alarm / 24 sa | Fayda |
|---|---|---|---|---|---|
| K0: sütunlar olduğu gibi | %4.9 | 0.483 | 0.722 | 1.06 | 0.101 |
| K1: sütunlar çıkarılmış | %4.9 | 0.461 | 0.725 | 1.07 | 0.099 |
| K2: hastaneye göre düzeltilmiş | %4.8 | 0.511 | 0.695 | 1.03 | 0.099 |
| Anchor boosting (gamma 1) | %4.9 | 0.494 | 0.724 | 1.06 | 0.102 |
| Anchor boosting (cezalı, gamma 2) | %5.0 | 0.497 | 0.722 | 1.07 | 0.103 |
| Öz-dikkat, K0 girdisi | %4.9 | 0.503 | 0.666 | 1.08 | 0.093 |
| Öz-dikkat, K1 girdisi | %5.1 | 0.415 | 0.708 | 1.12 | 0.072 |
| Öz-dikkat, K2 girdisi | %5.1 | 0.550 | 0.655 | 1.11 | 0.110 |
| v2, hastane A'da eğitilmiş | %3.5 | 0.103 | 0.928 | 0.81 | -0.040 |
| gbm, hastane A'da eğitilmiş | %3.7 | 0.094 | 0.910 | 0.87 | -0.054 |
| rf, hastane A'da eğitilmiş | %4.2 | 0.045 | 0.923 | 1.01 | -0.080 |
| v2, hastane B'de eğitilmiş | %3.2 | 0.201 | 0.910 | 0.70 | -0.002 |
| gbm, hastane B'de eğitilmiş | %3.5 | 0.223 | 0.910 | 0.74 | 0.005 |
| rf, hastane B'de eğitilmiş | %3.7 | 0.147 | 0.928 | 0.78 | -0.019 |

### Doğrulama eşiği

| Yöntem | Alarm oranı | Zamanında yakalama | Hasta özgüllüğü | Yanlış alarm / 24 sa | Fayda |
|---|---|---|---|---|---|
| K0: sütunlar olduğu gibi | %6.0 | 0.531 | 0.683 | 1.29 | 0.108 |
| K1: sütunlar çıkarılmış | %5.9 | 0.506 | 0.691 | 1.28 | 0.104 |
| K2: hastaneye göre düzeltilmiş | %5.0 | 0.528 | 0.685 | 1.08 | 0.102 |
| Anchor boosting (gamma 1) | %5.9 | 0.539 | 0.689 | 1.28 | 0.112 |
| Anchor boosting (cezalı, gamma 2) | %5.9 | 0.539 | 0.688 | 1.27 | 0.110 |
| Öz-dikkat, K0 girdisi | %6.2 | 0.559 | 0.618 | 1.37 | 0.101 |
| Öz-dikkat, K1 girdisi | %5.8 | 0.439 | 0.684 | 1.27 | 0.072 |
| Öz-dikkat, K2 girdisi | %5.9 | 0.578 | 0.626 | 1.29 | 0.115 |
| v2, hastane A'da eğitilmiş | %15.2 | 0.212 | 0.820 | 3.54 | -0.253 |
| gbm, hastane A'da eğitilmiş | %17.3 | 0.190 | 0.782 | 4.11 | -0.314 |
| rf, hastane A'da eğitilmiş | %16.4 | 0.138 | 0.801 | 3.92 | -0.319 |
| v2, hastane B'de eğitilmiş | %13.5 | 0.390 | 0.775 | 3.05 | -0.125 |
| gbm, hastane B'de eğitilmiş | %12.4 | 0.441 | 0.764 | 2.76 | -0.073 |
| rf, hastane B'de eğitilmiş | %16.9 | 0.258 | 0.778 | 3.90 | -0.260 |
