# Hasta düzeyinde sonuçlar (hedef test)

Tohumlar: [0, 1, 2, 3, 4]. Bootstrap: hasta gruplu, B = 1000, her tekrarda tohum ortalaması. Eşik: doğrulama skorlarının %5 alarm eşiği (`dogrulama`) ve hedefin etiketsiz adaptasyon skorlarından aynı oran (`uyarlanmis`).
Fayda: PhysioNet/CinC 2019 normalize fayda skoru (1 = en iyi, 0 = hiç alarm vermemek). Yakalandı: ilk alarm ≤ t_sepsis + 3 sa. Erken uyarı: t_sepsis − ilk alarm (saat; yalnızca yakalanan hastalar). Özgüllük: hiç alarm almayan sepsissiz hasta oranı.

## A->B

### Hasta düzeyinde metrikler (tohum ortalaması ± std)

| Model | Eşik | Fayda | Hasta duyarlılığı | Hasta özgüllüğü | Erken uyarı, medyan [ÇAA] (sa) | Yanlış alarm / 24 sa |
|---|---|---|---|---|---|---|
| gbm | dogrulama | 0.127 ± 0.014 | 0.270 ± 0.019 | 0.990 ± 0.001 | 36.2 [9.0–93.5] | 0.29 |
| gbm | uyarlanmis | 0.224 ± 0.002 | 0.371 ± 0.016 | 0.969 ± 0.008 | 38.9 [10.8–90.3] | 0.47 |
| gbm_davranissiz | dogrulama | 0.190 ± 0.003 | 0.319 ± 0.003 | 0.987 ± 0.001 | 35.5 [8.4–83.5] | 0.26 |
| gbm_davranissiz | uyarlanmis | 0.248 ± 0.002 | 0.388 ± 0.004 | 0.969 ± 0.001 | 38.2 [10.0–87.2] | 0.46 |
| gru | dogrulama | 0.133 ± 0.017 | 0.240 ± 0.024 | 0.992 ± 0.002 | 28.5 [4.8–80.8] | 0.20 |
| gru | uyarlanmis | 0.233 ± 0.008 | 0.488 ± 0.028 | 0.911 ± 0.023 | 26.2 [4.5–70.4] | 0.61 |
| grud | dogrulama | 0.142 ± 0.008 | 0.247 ± 0.012 | 0.993 ± 0.001 | 33.7 [9.8–85.8] | 0.22 |
| grud | uyarlanmis | 0.232 ± 0.005 | 0.403 ± 0.014 | 0.961 ± 0.007 | 32.4 [5.8–81.0] | 0.50 |
| lr | dogrulama | 0.091 ± 0.000 | 0.262 ± 0.000 | 0.983 ± 0.000 | 11.0 [2.0–57.0] | 0.12 |
| lr | uyarlanmis | 0.232 ± 0.000 | 0.561 ± 0.000 | 0.872 ± 0.000 | 18.5 [3.0–65.2] | 0.76 |

### Bootstrap %95 güven aralıkları (hasta gruplu; tohum ortalaması)

| Model | AUROC | AUPRC | Fayda (uyarlanmış eşik) | Hasta duyarlılığı (uyarlanmış eşik) |
|---|---|---|---|---|
| gbm | 0.815 [0.802, 0.828] | 0.073 [0.063, 0.083] | 0.224 [0.194, 0.251] | 0.371 [0.337, 0.405] |
| gbm_davranissiz | 0.809 [0.795, 0.822] | 0.092 [0.078, 0.110] | 0.248 [0.218, 0.276] | 0.389 [0.351, 0.425] |
| gru | 0.772 [0.757, 0.787] | 0.076 [0.064, 0.088] | 0.233 [0.205, 0.259] | 0.488 [0.456, 0.519] |
| grud | 0.771 [0.754, 0.786] | 0.073 [0.063, 0.084] | 0.232 [0.204, 0.260] | 0.403 [0.369, 0.436] |
| lr | 0.765 [0.750, 0.780] | 0.077 [0.064, 0.091] | 0.232 [0.207, 0.258] | 0.561 [0.527, 0.595] |

### Eşleştirilmiş karşılaştırma (fark = A − B; aynı bootstrap örnekleri)

| A − B | Metrik | Fark [%95 GA] | p (iki yönlü, bootstrap) |
|---|---|---|---|
| gbm_davranissiz − gbm | AUROC | -0.0059 [-0.0119, -0.0004] | 0.036 |
| gbm_davranissiz − gbm | AUPRC | +0.0194 [+0.0087, +0.0319] | 0.000 |
| gbm_davranissiz − gbm | fayda (uyarlanmış eşik) | +0.0241 [+0.0127, +0.0347] | 0.000 |
| gbm_davranissiz − gbm | hasta duyarlılığı (uyarlanmış eşik) | +0.0176 [+0.0067, +0.0294] | 0.000 |
| gbm_davranissiz − gru | AUROC | +0.0365 [+0.0255, +0.0473] | 0.000 |
| gbm_davranissiz − gru | AUPRC | +0.0168 [+0.0046, +0.0306] | 0.004 |
| gbm_davranissiz − gru | fayda (uyarlanmış eşik) | +0.0148 [-0.0030, +0.0323] | 0.124 |
| gbm_davranissiz − gru | hasta duyarlılığı (uyarlanmış eşik) | -0.0995 [-0.1248, -0.0748] | 0.000 |
| gbm_davranissiz − grud | AUROC | +0.0382 [+0.0280, +0.0497] | 0.000 |
| gbm_davranissiz − grud | AUPRC | +0.0195 [+0.0105, +0.0304] | 0.000 |
| gbm_davranissiz − grud | fayda (uyarlanmış eşik) | +0.0156 [+0.0004, +0.0307] | 0.042 |
| gbm_davranissiz − grud | hasta duyarlılığı (uyarlanmış eşik) | -0.0143 [-0.0341, +0.0063] | 0.210 |
| gbm_davranissiz − lr | AUROC | +0.0443 [+0.0337, +0.0551] | 0.000 |
| gbm_davranissiz − lr | AUPRC | +0.0150 [+0.0015, +0.0295] | 0.026 |
| gbm_davranissiz − lr | fayda (uyarlanmış eşik) | +0.0155 [-0.0089, +0.0392] | 0.198 |
| gbm_davranissiz − lr | hasta duyarlılığı (uyarlanmış eşik) | -0.1720 [-0.2033, -0.1399] | 0.000 |

McNemar (hasta düzeyinde doğru sınıflandırma, uyarlanmış eşik; tohum başına kesin binom p):

| A − B | Tohum | Yalnız A doğru | Yalnız B doğru | p |
|---|---|---|---|---|
| gbm_davranissiz − gbm | 0 | 104 | 112 | 0.634 |
| gbm_davranissiz − gbm | 1 | 66 | 142 | 1.46e-07 |
| gbm_davranissiz − gbm | 2 | 121 | 112 | 0.6 |
| gbm_davranissiz − gbm | 3 | 154 | 116 | 0.0242 |
| gbm_davranissiz − gbm | 4 | 241 | 89 | 2.51e-17 |
| gbm_davranissiz − gru | 0 | 916 | 260 | 4.91e-86 |
| gbm_davranissiz − gru | 1 | 834 | 248 | 1.43e-74 |
| gbm_davranissiz − gru | 2 | 958 | 289 | 4.98e-84 |
| gbm_davranissiz − gru | 3 | 621 | 266 | 1.88e-33 |
| gbm_davranissiz − gru | 4 | 1585 | 363 | 1.58e-181 |
| gbm_davranissiz − grud | 0 | 510 | 264 | 6.59e-19 |
| gbm_davranissiz − grud | 1 | 393 | 241 | 1.69e-09 |
| gbm_davranissiz − grud | 2 | 295 | 247 | 0.0434 |
| gbm_davranissiz − grud | 3 | 186 | 235 | 0.0192 |
| gbm_davranissiz − grud | 4 | 364 | 252 | 7.33e-06 |
| gbm_davranissiz − lr | 0 | 1447 | 288 | 1.59e-185 |
| gbm_davranissiz − lr | 1 | 1447 | 278 | 2.25e-190 |
| gbm_davranissiz − lr | 2 | 1433 | 282 | 2.73e-185 |
| gbm_davranissiz − lr | 3 | 1424 | 299 | 2.68e-175 |
| gbm_davranissiz − lr | 4 | 1457 | 329 | 5.02e-169 |

## B->A

### Hasta düzeyinde metrikler (tohum ortalaması ± std)

| Model | Eşik | Fayda | Hasta duyarlılığı | Hasta özgüllüğü | Erken uyarı, medyan [ÇAA] (sa) | Yanlış alarm / 24 sa |
|---|---|---|---|---|---|---|
| gbm | dogrulama | 0.275 ± 0.014 | 0.678 ± 0.046 | 0.746 ± 0.037 | 31.7 [7.8–75.2] | 1.51 |
| gbm | uyarlanmis | 0.196 ± 0.010 | 0.500 ± 0.012 | 0.886 ± 0.006 | 33.0 [8.6–75.5] | 0.50 |
| gbm_davranissiz | dogrulama | 0.258 ± 0.006 | 0.636 ± 0.015 | 0.781 ± 0.016 | 31.6 [7.6–77.0] | 0.88 |
| gbm_davranissiz | uyarlanmis | 0.205 ± 0.008 | 0.552 ± 0.013 | 0.852 ± 0.008 | 32.0 [8.0–76.5] | 0.52 |
| gru | dogrulama | 0.195 ± 0.011 | 0.534 ± 0.019 | 0.839 ± 0.014 | 30.6 [5.8–74.2] | 0.63 |
| gru | uyarlanmis | 0.187 ± 0.005 | 0.513 ± 0.010 | 0.853 ± 0.007 | 31.0 [6.0–74.4] | 0.56 |
| grud | dogrulama | 0.253 ± 0.009 | 0.608 ± 0.028 | 0.749 ± 0.025 | 31.6 [7.2–77.8] | 1.27 |
| grud | uyarlanmis | 0.190 ± 0.017 | 0.454 ± 0.016 | 0.874 ± 0.010 | 33.1 [7.3–78.8] | 0.53 |
| lr | dogrulama | 0.263 ± 0.000 | 0.806 ± 0.000 | 0.509 ± 0.000 | 31.0 [8.0–76.0] | 3.13 |
| lr | uyarlanmis | 0.158 ± 0.000 | 0.537 ± 0.000 | 0.795 ± 0.000 | 31.0 [6.0–78.0] | 0.69 |

### Bootstrap %95 güven aralıkları (hasta gruplu; tohum ortalaması)

| Model | AUROC | AUPRC | Fayda (uyarlanmış eşik) | Hasta duyarlılığı (uyarlanmış eşik) |
|---|---|---|---|---|
| gbm | 0.763 [0.752, 0.775] | 0.084 [0.077, 0.092] | 0.195 [0.178, 0.213] | 0.500 [0.474, 0.527] |
| gbm_davranissiz | 0.761 [0.749, 0.772] | 0.086 [0.078, 0.094] | 0.205 [0.187, 0.223] | 0.552 [0.526, 0.578] |
| gru | 0.742 [0.731, 0.752] | 0.078 [0.072, 0.085] | 0.186 [0.170, 0.203] | 0.513 [0.487, 0.539] |
| grud | 0.747 [0.736, 0.757] | 0.076 [0.070, 0.083] | 0.190 [0.173, 0.208] | 0.453 [0.428, 0.481] |
| lr | 0.730 [0.719, 0.742] | 0.067 [0.062, 0.073] | 0.158 [0.141, 0.175] | 0.537 [0.508, 0.564] |

### Eşleştirilmiş karşılaştırma (fark = A − B; aynı bootstrap örnekleri)

| A − B | Metrik | Fark [%95 GA] | p (iki yönlü, bootstrap) |
|---|---|---|---|
| gbm_davranissiz − gbm | AUROC | -0.0027 [-0.0064, +0.0011] | 0.142 |
| gbm_davranissiz − gbm | AUPRC | +0.0017 [-0.0011, +0.0046] | 0.278 |
| gbm_davranissiz − gbm | fayda (uyarlanmış eşik) | +0.0093 [+0.0006, +0.0174] | 0.030 |
| gbm_davranissiz − gbm | hasta duyarlılığı (uyarlanmış eşik) | +0.0521 [+0.0395, +0.0641] | 0.000 |
| gbm_davranissiz − gru | AUROC | +0.0183 [+0.0085, +0.0279] | 0.000 |
| gbm_davranissiz − gru | AUPRC | +0.0077 [+0.0025, +0.0137] | 0.006 |
| gbm_davranissiz − gru | fayda (uyarlanmış eşik) | +0.0184 [+0.0047, +0.0315] | 0.008 |
| gbm_davranissiz − gru | hasta duyarlılığı (uyarlanmış eşik) | +0.0387 [+0.0157, +0.0604] | 0.000 |
| gbm_davranissiz − grud | AUROC | +0.0139 [+0.0049, +0.0227] | 0.002 |
| gbm_davranissiz − grud | AUPRC | +0.0096 [+0.0042, +0.0154] | 0.000 |
| gbm_davranissiz − grud | fayda (uyarlanmış eşik) | +0.0151 [+0.0015, +0.0285] | 0.022 |
| gbm_davranissiz − grud | hasta duyarlılığı (uyarlanmış eşik) | +0.0986 [+0.0765, +0.1208] | 0.000 |
| gbm_davranissiz − lr | AUROC | +0.0302 [+0.0209, +0.0395] | 0.000 |
| gbm_davranissiz − lr | AUPRC | +0.0183 [+0.0128, +0.0241] | 0.000 |
| gbm_davranissiz − lr | fayda (uyarlanmış eşik) | +0.0470 [+0.0335, +0.0604] | 0.000 |
| gbm_davranissiz − lr | hasta duyarlılığı (uyarlanmış eşik) | +0.0148 [-0.0100, +0.0408] | 0.250 |

McNemar (hasta düzeyinde doğru sınıflandırma, uyarlanmış eşik; tohum başına kesin binom p):

| A − B | Tohum | Yalnız A doğru | Yalnız B doğru | p |
|---|---|---|---|---|
| gbm_davranissiz − gbm | 0 | 314 | 879 | 2.58e-62 |
| gbm_davranissiz − gbm | 1 | 317 | 621 | 1.83e-23 |
| gbm_davranissiz − gbm | 2 | 310 | 685 | 3.43e-33 |
| gbm_davranissiz − gbm | 3 | 256 | 656 | 3.63e-41 |
| gbm_davranissiz − gbm | 4 | 433 | 667 | 1.77e-12 |
| gbm_davranissiz − gru | 0 | 1147 | 1107 | 0.411 |
| gbm_davranissiz − gru | 1 | 1190 | 990 | 2e-05 |
| gbm_davranissiz − gru | 2 | 1035 | 1151 | 0.0139 |
| gbm_davranissiz − gru | 3 | 1032 | 1163 | 0.00551 |
| gbm_davranissiz − gru | 4 | 1212 | 1014 | 2.94e-05 |
| gbm_davranissiz − grud | 0 | 1007 | 1194 | 7.28e-05 |
| gbm_davranissiz − grud | 1 | 1030 | 1033 | 0.965 |
| gbm_davranissiz − grud | 2 | 963 | 1174 | 5.46e-06 |
| gbm_davranissiz − grud | 3 | 824 | 1284 | 1.05e-23 |
| gbm_davranissiz − grud | 4 | 1137 | 1078 | 0.218 |
| gbm_davranissiz − lr | 0 | 1580 | 896 | 2.07e-43 |
| gbm_davranissiz − lr | 1 | 1628 | 779 | 2.37e-68 |
| gbm_davranissiz − lr | 2 | 1611 | 915 | 4.96e-44 |
| gbm_davranissiz − lr | 3 | 1573 | 894 | 5.99e-43 |
| gbm_davranissiz − lr | 4 | 1674 | 770 | 2.79e-76 |

