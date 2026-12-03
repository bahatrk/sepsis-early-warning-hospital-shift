# Hasta düzeyinde sonuçlar (hedef test)

Tohumlar: [0, 1, 2, 3, 4]. Bootstrap: hasta gruplu, B = 1000, her tekrarda tohum ortalaması. Eşik: doğrulama skorlarının %5 alarm eşiği (`dogrulama`) ve hedefin etiketsiz adaptasyon skorlarından aynı oran (`uyarlanmis`).
Fayda: PhysioNet/CinC 2019 normalize fayda skoru (1 = en iyi, 0 = hiç alarm vermemek). Zamanında yakalandı: septik hastada [t_sepsis − 12, t_sepsis + 3] saat aralığında en az bir alarm. Erken uyarı: t_sepsis − bu aralıktaki ilk alarm (saat). 'Herhangi' sütunları aralık sınırı olmadan (yatışın herhangi bir saatindeki ilk alarm; sepsisle ilgisiz çok erken alarmları da sayar). Özgüllük: hiç alarm almayan sepsissiz hasta oranı.

## A->B

### Hasta düzeyinde metrikler (tohum ortalaması ± std)

| Model | Eşik | Fayda | Zamanında yakalama | Erken uyarı, medyan [ÇAA] (sa) | Hasta özgüllüğü | Yanlış alarm / 24 sa | Yakalama (herhangi) | Erken uyarı (herhangi) |
|---|---|---|---|---|---|---|---|---|
| gbm | dogrulama | 0.127 ± 0.014 | 0.247 ± 0.020 | 11.8 [3.0–12.0] | 0.990 ± 0.001 | 0.29 | 0.270 ± 0.019 | 36.2 |
| gbm | uyarlanmis | 0.224 ± 0.002 | 0.364 ± 0.014 | 12.0 [5.6–12.0] | 0.969 ± 0.008 | 0.47 | 0.371 ± 0.016 | 38.9 |
| gbm_davranissiz | dogrulama | 0.190 ± 0.003 | 0.311 ± 0.003 | 11.8 [4.0–12.0] | 0.987 ± 0.001 | 0.26 | 0.319 ± 0.003 | 35.5 |
| gbm_davranissiz | uyarlanmis | 0.248 ± 0.002 | 0.383 ± 0.003 | 12.0 [7.5–12.0] | 0.969 ± 0.001 | 0.46 | 0.388 ± 0.004 | 38.2 |
| gru | dogrulama | 0.133 ± 0.017 | 0.231 ± 0.023 | 10.6 [3.2–12.0] | 0.992 ± 0.002 | 0.20 | 0.240 ± 0.024 | 28.5 |
| gru | uyarlanmis | 0.233 ± 0.008 | 0.438 ± 0.020 | 11.2 [3.1–12.0] | 0.911 ± 0.023 | 0.61 | 0.488 ± 0.028 | 26.2 |
| grud | dogrulama | 0.142 ± 0.008 | 0.241 ± 0.011 | 11.8 [4.4–12.0] | 0.993 ± 0.001 | 0.22 | 0.247 ± 0.012 | 33.7 |
| grud | uyarlanmis | 0.232 ± 0.005 | 0.386 ± 0.011 | 12.0 [5.3–12.0] | 0.961 ± 0.007 | 0.50 | 0.403 ± 0.014 | 32.4 |
| lr | dogrulama | 0.091 ± 0.000 | 0.228 ± 0.000 | 3.0 [0.2–10.0] | 0.983 ± 0.000 | 0.12 | 0.262 ± 0.000 | 11.0 |
| lr | uyarlanmis | 0.232 ± 0.000 | 0.521 ± 0.000 | 6.0 [2.0–12.0] | 0.872 ± 0.000 | 0.76 | 0.561 ± 0.000 | 18.5 |

### Bootstrap %95 güven aralıkları (hasta gruplu; tohum ortalaması)

| Model | AUROC | AUPRC | Fayda (uyarlanmış eşik) | Zamanında yakalama (uyarlanmış eşik) |
|---|---|---|---|---|
| gbm | 0.815 [0.802, 0.828] | 0.073 [0.063, 0.083] | 0.224 [0.194, 0.251] | 0.364 [0.330, 0.398] |
| gbm_davranissiz | 0.809 [0.795, 0.822] | 0.092 [0.078, 0.110] | 0.248 [0.218, 0.276] | 0.384 [0.348, 0.420] |
| gru | 0.772 [0.757, 0.787] | 0.076 [0.064, 0.088] | 0.233 [0.205, 0.259] | 0.439 [0.406, 0.470] |
| grud | 0.771 [0.754, 0.786] | 0.073 [0.063, 0.084] | 0.232 [0.204, 0.260] | 0.386 [0.353, 0.419] |
| lr | 0.765 [0.750, 0.780] | 0.077 [0.064, 0.091] | 0.232 [0.207, 0.258] | 0.521 [0.487, 0.556] |

### Eşleştirilmiş karşılaştırma (fark = A − B; aynı bootstrap örnekleri)

| A − B | Metrik | Fark [%95 GA] | p (iki yönlü, bootstrap) |
|---|---|---|---|
| gbm_davranissiz − gbm | AUROC | -0.0059 [-0.0119, -0.0004] | 0.036 |
| gbm_davranissiz − gbm | AUPRC | +0.0194 [+0.0087, +0.0319] | 0.000 |
| gbm_davranissiz − gbm | fayda (uyarlanmış eşik) | +0.0241 [+0.0127, +0.0347] | 0.000 |
| gbm_davranissiz − gbm | zamanında yakalama (uyarlanmış eşik) | +0.0194 [+0.0081, +0.0313] | 0.000 |
| gbm_davranissiz − gru | AUROC | +0.0365 [+0.0255, +0.0473] | 0.000 |
| gbm_davranissiz − gru | AUPRC | +0.0168 [+0.0046, +0.0306] | 0.004 |
| gbm_davranissiz − gru | fayda (uyarlanmış eşik) | +0.0148 [-0.0030, +0.0323] | 0.124 |
| gbm_davranissiz − gru | zamanında yakalama (uyarlanmış eşik) | -0.0549 [-0.0797, -0.0293] | 0.000 |
| gbm_davranissiz − grud | AUROC | +0.0382 [+0.0280, +0.0497] | 0.000 |
| gbm_davranissiz − grud | AUPRC | +0.0195 [+0.0105, +0.0304] | 0.000 |
| gbm_davranissiz − grud | fayda (uyarlanmış eşik) | +0.0156 [+0.0004, +0.0307] | 0.042 |
| gbm_davranissiz − grud | zamanında yakalama (uyarlanmış eşik) | -0.0026 [-0.0226, +0.0175] | 0.790 |
| gbm_davranissiz − lr | AUROC | +0.0443 [+0.0337, +0.0551] | 0.000 |
| gbm_davranissiz − lr | AUPRC | +0.0150 [+0.0015, +0.0295] | 0.026 |
| gbm_davranissiz − lr | fayda (uyarlanmış eşik) | +0.0155 [-0.0089, +0.0392] | 0.198 |
| gbm_davranissiz − lr | zamanında yakalama (uyarlanmış eşik) | -0.1372 [-0.1698, -0.1037] | 0.000 |

McNemar (hasta düzeyinde doğru sınıflandırma, uyarlanmış eşik; tohum başına kesin binom p):

| A − B | Tohum | Yalnız A doğru | Yalnız B doğru | p |
|---|---|---|---|---|
| gbm_davranissiz − gbm | 0 | 106 | 113 | 0.685 |
| gbm_davranissiz − gbm | 1 | 65 | 143 | 6.63e-08 |
| gbm_davranissiz − gbm | 2 | 123 | 113 | 0.558 |
| gbm_davranissiz − gbm | 3 | 156 | 116 | 0.0179 |
| gbm_davranissiz − gbm | 4 | 244 | 87 | 2.22e-18 |
| gbm_davranissiz − gru | 0 | 924 | 238 | 9.09e-96 |
| gbm_davranissiz − gru | 1 | 842 | 224 | 1.08e-84 |
| gbm_davranissiz − gru | 2 | 969 | 263 | 2.81e-95 |
| gbm_davranissiz − gru | 3 | 629 | 243 | 3.71e-40 |
| gbm_davranissiz − gru | 4 | 1602 | 331 | 1.76e-199 |
| gbm_davranissiz − grud | 0 | 514 | 253 | 2.52e-21 |
| gbm_davranissiz − grud | 1 | 398 | 235 | 9.54e-11 |
| gbm_davranissiz − grud | 2 | 296 | 238 | 0.0136 |
| gbm_davranissiz − grud | 3 | 186 | 232 | 0.0276 |
| gbm_davranissiz − grud | 4 | 364 | 244 | 1.29e-06 |
| gbm_davranissiz − lr | 0 | 1459 | 272 | 4.58e-196 |
| gbm_davranissiz − lr | 1 | 1459 | 264 | 3.97e-200 |
| gbm_davranissiz − lr | 2 | 1446 | 266 | 3.87e-196 |
| gbm_davranissiz − lr | 3 | 1437 | 284 | 3.22e-185 |
| gbm_davranissiz − lr | 4 | 1470 | 313 | 6.37e-179 |

## B->A

### Hasta düzeyinde metrikler (tohum ortalaması ± std)

| Model | Eşik | Fayda | Zamanında yakalama | Erken uyarı, medyan [ÇAA] (sa) | Hasta özgüllüğü | Yanlış alarm / 24 sa | Yakalama (herhangi) | Erken uyarı (herhangi) |
|---|---|---|---|---|---|---|---|---|
| gbm | dogrulama | 0.275 ± 0.014 | 0.617 ± 0.050 | 10.7 [3.2–12.0] | 0.746 ± 0.037 | 1.51 | 0.678 ± 0.046 | 31.7 |
| gbm | uyarlanmis | 0.196 ± 0.010 | 0.432 ± 0.007 | 9.2 [2.2–12.0] | 0.886 ± 0.006 | 0.50 | 0.500 ± 0.012 | 33.0 |
| gbm_davranissiz | dogrulama | 0.258 ± 0.006 | 0.562 ± 0.011 | 10.4 [2.6–12.0] | 0.781 ± 0.016 | 0.88 | 0.636 ± 0.015 | 31.6 |
| gbm_davranissiz | uyarlanmis | 0.205 ± 0.008 | 0.471 ± 0.006 | 8.6 [2.0–12.0] | 0.852 ± 0.008 | 0.52 | 0.552 ± 0.013 | 32.0 |
| gru | dogrulama | 0.195 ± 0.011 | 0.466 ± 0.022 | 8.5 [1.8–12.0] | 0.839 ± 0.014 | 0.63 | 0.534 ± 0.019 | 30.6 |
| gru | uyarlanmis | 0.187 ± 0.005 | 0.447 ± 0.005 | 8.5 [1.6–12.0] | 0.853 ± 0.007 | 0.56 | 0.513 ± 0.010 | 31.0 |
| grud | dogrulama | 0.253 ± 0.009 | 0.560 ± 0.024 | 11.2 [3.0–12.0] | 0.749 ± 0.025 | 1.27 | 0.608 ± 0.028 | 31.6 |
| grud | uyarlanmis | 0.190 ± 0.017 | 0.407 ± 0.011 | 9.7 [2.0–12.0] | 0.874 ± 0.010 | 0.53 | 0.454 ± 0.016 | 33.1 |
| lr | dogrulama | 0.263 ± 0.000 | 0.761 ± 0.000 | 10.0 [3.0–12.0] | 0.509 ± 0.000 | 3.13 | 0.806 ± 0.000 | 31.0 |
| lr | uyarlanmis | 0.158 ± 0.000 | 0.466 ± 0.000 | 7.0 [1.0–12.0] | 0.795 ± 0.000 | 0.69 | 0.537 ± 0.000 | 31.0 |

### Bootstrap %95 güven aralıkları (hasta gruplu; tohum ortalaması)

| Model | AUROC | AUPRC | Fayda (uyarlanmış eşik) | Zamanında yakalama (uyarlanmış eşik) |
|---|---|---|---|---|
| gbm | 0.763 [0.752, 0.775] | 0.084 [0.077, 0.092] | 0.195 [0.178, 0.213] | 0.432 [0.406, 0.458] |
| gbm_davranissiz | 0.761 [0.749, 0.772] | 0.086 [0.078, 0.094] | 0.205 [0.187, 0.223] | 0.471 [0.445, 0.496] |
| gru | 0.742 [0.731, 0.752] | 0.078 [0.072, 0.085] | 0.186 [0.170, 0.203] | 0.447 [0.422, 0.473] |
| grud | 0.747 [0.736, 0.757] | 0.076 [0.070, 0.083] | 0.190 [0.173, 0.208] | 0.407 [0.382, 0.434] |
| lr | 0.730 [0.719, 0.742] | 0.067 [0.062, 0.073] | 0.158 [0.141, 0.175] | 0.465 [0.436, 0.494] |

### Eşleştirilmiş karşılaştırma (fark = A − B; aynı bootstrap örnekleri)

| A − B | Metrik | Fark [%95 GA] | p (iki yönlü, bootstrap) |
|---|---|---|---|
| gbm_davranissiz − gbm | AUROC | -0.0027 [-0.0064, +0.0011] | 0.142 |
| gbm_davranissiz − gbm | AUPRC | +0.0017 [-0.0011, +0.0046] | 0.278 |
| gbm_davranissiz − gbm | fayda (uyarlanmış eşik) | +0.0093 [+0.0006, +0.0174] | 0.030 |
| gbm_davranissiz − gbm | zamanında yakalama (uyarlanmış eşik) | +0.0391 [+0.0257, +0.0525] | 0.000 |
| gbm_davranissiz − gru | AUROC | +0.0183 [+0.0085, +0.0279] | 0.000 |
| gbm_davranissiz − gru | AUPRC | +0.0077 [+0.0025, +0.0137] | 0.006 |
| gbm_davranissiz − gru | fayda (uyarlanmış eşik) | +0.0184 [+0.0047, +0.0315] | 0.008 |
| gbm_davranissiz − gru | zamanında yakalama (uyarlanmış eşik) | +0.0240 [+0.0026, +0.0457] | 0.032 |
| gbm_davranissiz − grud | AUROC | +0.0139 [+0.0049, +0.0227] | 0.002 |
| gbm_davranissiz − grud | AUPRC | +0.0096 [+0.0042, +0.0154] | 0.000 |
| gbm_davranissiz − grud | fayda (uyarlanmış eşik) | +0.0151 [+0.0015, +0.0285] | 0.022 |
| gbm_davranissiz − grud | zamanında yakalama (uyarlanmış eşik) | +0.0642 [+0.0440, +0.0848] | 0.000 |
| gbm_davranissiz − lr | AUROC | +0.0302 [+0.0209, +0.0395] | 0.000 |
| gbm_davranissiz − lr | AUPRC | +0.0183 [+0.0128, +0.0241] | 0.000 |
| gbm_davranissiz − lr | fayda (uyarlanmış eşik) | +0.0470 [+0.0335, +0.0604] | 0.000 |
| gbm_davranissiz − lr | zamanında yakalama (uyarlanmış eşik) | +0.0054 [-0.0193, +0.0300] | 0.720 |

McNemar (hasta düzeyinde doğru sınıflandırma, uyarlanmış eşik; tohum başına kesin binom p):

| A − B | Tohum | Yalnız A doğru | Yalnız B doğru | p |
|---|---|---|---|---|
| gbm_davranissiz − gbm | 0 | 296 | 899 | 4.92e-71 |
| gbm_davranissiz − gbm | 1 | 320 | 636 | 8.42e-25 |
| gbm_davranissiz − gbm | 2 | 310 | 702 | 1.37e-35 |
| gbm_davranissiz − gbm | 3 | 252 | 667 | 5.9e-44 |
| gbm_davranissiz − gbm | 4 | 441 | 674 | 3.11e-12 |
| gbm_davranissiz − gru | 0 | 1136 | 1127 | 0.866 |
| gbm_davranissiz − gru | 1 | 1199 | 996 | 1.6e-05 |
| gbm_davranissiz − gru | 2 | 1022 | 1161 | 0.00313 |
| gbm_davranissiz − gru | 3 | 1014 | 1182 | 0.000363 |
| gbm_davranissiz − gru | 4 | 1211 | 1017 | 4.29e-05 |
| gbm_davranissiz − grud | 0 | 974 | 1223 | 1.18e-07 |
| gbm_davranissiz − grud | 1 | 1012 | 1041 | 0.537 |
| gbm_davranissiz − grud | 2 | 932 | 1181 | 6.62e-08 |
| gbm_davranissiz − grud | 3 | 774 | 1305 | 1.47e-31 |
| gbm_davranissiz − grud | 4 | 1123 | 1082 | 0.394 |
| gbm_davranissiz − lr | 0 | 1575 | 914 | 2.07e-40 |
| gbm_davranissiz − lr | 1 | 1630 | 787 | 4.14e-67 |
| gbm_davranissiz − lr | 2 | 1603 | 923 | 4.41e-42 |
| gbm_davranissiz − lr | 3 | 1569 | 910 | 2.48e-40 |
| gbm_davranissiz − lr | 4 | 1684 | 777 | 3.02e-76 |

