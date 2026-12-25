# Dış doğrulama: eICU (modeller yeniden eğitilmedi)

Kohort: 142099 yatış, 121219 hasta, 208 hastane. Etiketsiz uyarlama kümesi 42643 yatış (etiketi kullanılmadı); **test: 99456 yatış, 764 sepsisli**, 6507205 saat, sepsisli saat oranı %1.44 (rastgele modelin AUPRC'si).

Eşik: *dogrulama* = modelin kendi kaynak doğrulama eşiği (birincil); *uyarlanmis* = v2'nin kuralı (eICU etiketsiz skorlarının %95 yüzdeliği); *butce_b* = iki model için eICU etiketsiz skorlarının (1 − b) yüzdeliği. GA: hasta gruplu bootstrap, B = 1000. Tek tohumlu ağırlıklar (web paketi).

## Hastane A'da eğitilmiş modeller (A_B)

AUROC: v2 0.730 [0.719, 0.743], gbm 0.713 [0.701, 0.724]. AUPRC: v2 0.033 [0.029, 0.038], gbm 0.030 [0.026, 0.034].

| Model | Eşik | Eşik değeri | eICU'da alarm oranı | Fayda | Zamanında yakalama | Hasta özgüllüğü | Yanlış alarm / 24 sa |
|---|---|---|---|---|---|---|---|
| v2 | dogrulama | 0.1123 | %19.9 | -4.808 | 0.181 | 0.780 | 4.66 |
| gbm | dogrulama | 0.1171 | %22.0 | -5.370 | 0.178 | 0.740 | 5.19 |
| v2 | uyarlanmis | 0.1757 | %4.8 | -1.132 | 0.089 | 0.905 | 1.11 |
| v2 | butce_0.02 | 0.2120 | %1.9 | -0.439 | 0.048 | 0.944 | 0.44 |
| gbm | butce_0.02 | 0.1888 | %2.0 | -0.456 | 0.051 | 0.929 | 0.45 |
| v2 | butce_0.05 | 0.1757 | %4.8 | -1.132 | 0.089 | 0.905 | 1.11 |
| gbm | butce_0.05 | 0.1646 | %4.9 | -1.177 | 0.082 | 0.881 | 1.15 |
| v2 | butce_0.1 | 0.1464 | %9.7 | -2.322 | 0.130 | 0.857 | 2.26 |
| gbm | butce_0.1 | 0.1453 | %9.9 | -2.378 | 0.122 | 0.829 | 2.31 |

| Karşılaştırma | Metrik | Fark | %95 GA | p |
|---|---|---|---|---|
| v2 − gbm | AUROC | +0.018 | [+0.013, +0.022] | 0.000 |
| v2 − gbm | AUPRC | +0.003 | [+0.002, +0.005] | 0.000 |
| v2|dogrulama − gbm|dogrulama | fayda | +0.565 | [+0.505, +0.624] | 0.000 |
| v2|dogrulama − gbm|dogrulama | zamaninda_yakalama | +0.003 | [-0.010, +0.016] | 0.784 |
| v2|dogrulama − gbm|dogrulama | ozgulluk | +0.040 | [+0.039, +0.042] | 0.000 |
| v2|uyarlanmis − gbm|dogrulama | fayda | +4.248 | [+3.948, +4.568] | 0.000 |
| v2|uyarlanmis − gbm|dogrulama | zamaninda_yakalama | -0.089 | [-0.109, -0.069] | 0.000 |
| v2|uyarlanmis − gbm|dogrulama | ozgulluk | +0.165 | [+0.163, +0.167] | 0.000 |
| v2|butce_0.02 − gbm|butce_0.02 | fayda | +0.017 | [+0.000, +0.033] | 0.046 |
| v2|butce_0.02 − gbm|butce_0.02 | zamaninda_yakalama | -0.003 | [-0.014, +0.009] | 0.736 |
| v2|butce_0.02 − gbm|butce_0.02 | ozgulluk | +0.015 | [+0.013, +0.016] | 0.000 |
| v2|butce_0.05 − gbm|butce_0.05 | fayda | +0.046 | [+0.020, +0.071] | 0.000 |
| v2|butce_0.05 − gbm|butce_0.05 | zamaninda_yakalama | +0.007 | [-0.008, +0.021] | 0.402 |
| v2|butce_0.05 − gbm|butce_0.05 | ozgulluk | +0.023 | [+0.022, +0.025] | 0.000 |
| v2|butce_0.1 − gbm|butce_0.1 | fayda | +0.057 | [+0.023, +0.093] | 0.000 |
| v2|butce_0.1 − gbm|butce_0.1 | zamaninda_yakalama | +0.008 | [-0.006, +0.023] | 0.288 |
| v2|butce_0.1 − gbm|butce_0.1 | ozgulluk | +0.028 | [+0.027, +0.030] | 0.000 |

## Hastane B'da eğitilmiş modeller (B_A)

AUROC: v2 0.728 [0.715, 0.740], gbm 0.719 [0.705, 0.731]. AUPRC: v2 0.033 [0.029, 0.038], gbm 0.031 [0.027, 0.036].

| Model | Eşik | Eşik değeri | eICU'da alarm oranı | Fayda | Zamanında yakalama | Hasta özgüllüğü | Yanlış alarm / 24 sa |
|---|---|---|---|---|---|---|---|
| v2 | dogrulama | 0.0616 | %16.7 | -3.906 | 0.435 | 0.724 | 3.91 |
| gbm | dogrulama | 0.0611 | %15.2 | -3.535 | 0.445 | 0.731 | 3.55 |
| v2 | uyarlanmis | 0.1265 | %4.9 | -1.102 | 0.219 | 0.864 | 1.13 |
| v2 | butce_0.02 | 0.1870 | %1.9 | -0.420 | 0.127 | 0.919 | 0.44 |
| gbm | butce_0.02 | 0.2076 | %2.0 | -0.437 | 0.105 | 0.926 | 0.45 |
| v2 | butce_0.05 | 0.1265 | %4.9 | -1.102 | 0.219 | 0.864 | 1.13 |
| gbm | butce_0.05 | 0.1341 | %4.9 | -1.130 | 0.204 | 0.872 | 1.15 |
| v2 | butce_0.1 | 0.0846 | %9.9 | -2.289 | 0.327 | 0.794 | 2.31 |
| gbm | butce_0.1 | 0.0853 | %9.9 | -2.304 | 0.332 | 0.800 | 2.32 |

| Karşılaştırma | Metrik | Fark | %95 GA | p |
|---|---|---|---|---|
| v2 − gbm | AUROC | +0.008 | [+0.005, +0.012] | 0.000 |
| v2 − gbm | AUPRC | +0.002 | [+0.001, +0.003] | 0.000 |
| v2|dogrulama − gbm|dogrulama | fayda | -0.372 | [-0.410, -0.335] | 0.000 |
| v2|dogrulama − gbm|dogrulama | zamaninda_yakalama | -0.010 | [-0.030, +0.009] | 0.348 |
| v2|dogrulama − gbm|dogrulama | ozgulluk | -0.007 | [-0.008, -0.006] | 0.000 |
| v2|uyarlanmis − gbm|dogrulama | fayda | +2.439 | [+2.257, +2.630] | 0.000 |
| v2|uyarlanmis − gbm|dogrulama | zamaninda_yakalama | -0.227 | [-0.257, -0.197] | 0.000 |
| v2|uyarlanmis − gbm|dogrulama | ozgulluk | +0.133 | [+0.131, +0.136] | 0.000 |
| v2|butce_0.02 − gbm|butce_0.02 | fayda | +0.017 | [+0.007, +0.026] | 0.000 |
| v2|butce_0.02 − gbm|butce_0.02 | zamaninda_yakalama | +0.022 | [+0.008, +0.037] | 0.006 |
| v2|butce_0.02 − gbm|butce_0.02 | ozgulluk | -0.008 | [-0.008, -0.007] | 0.000 |
| v2|butce_0.05 − gbm|butce_0.05 | fayda | +0.027 | [+0.013, +0.043] | 0.000 |
| v2|butce_0.05 − gbm|butce_0.05 | zamaninda_yakalama | +0.014 | [-0.003, +0.030] | 0.104 |
| v2|butce_0.05 − gbm|butce_0.05 | ozgulluk | -0.008 | [-0.009, -0.007] | 0.000 |
| v2|butce_0.1 − gbm|butce_0.1 | fayda | +0.015 | [-0.005, +0.035] | 0.122 |
| v2|butce_0.1 − gbm|butce_0.1 | zamaninda_yakalama | -0.005 | [-0.024, +0.014] | 0.642 |
| v2|butce_0.1 − gbm|butce_0.1 | ozgulluk | -0.006 | [-0.008, -0.005] | 0.000 |

