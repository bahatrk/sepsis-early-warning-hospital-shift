# Dış doğrulama: eICU (modeller yeniden eğitilmedi)

Kohort: 1900 yatış, 1626 hasta, 186 hastane. Etiketsiz uyarlama kümesi 555 yatış (etiketi kullanılmadı); **test: 1345 yatış, 7 sepsisli**, 77383 saat, sepsisli saat oranı %1.28 (rastgele modelin AUPRC'si).

Eşik: *dogrulama* = modelin kendi kaynak doğrulama eşiği (birincil); *uyarlanmis* = v2'nin kuralı (eICU etiketsiz skorlarının %95 yüzdeliği); *butce_b* = iki model için eICU etiketsiz skorlarının (1 − b) yüzdeliği. GA: hasta gruplu bootstrap, B = 1000. Tek tohumlu ağırlıklar (web paketi).

## Hastane A'da eğitilmiş modeller (A_B)

AUROC: v2 0.670 [0.542, 0.729], gbm 0.634 [0.522, 0.689]. AUPRC: v2 0.019 [0.004, 0.042], gbm 0.016 [0.004, 0.036].

| Model | Eşik | Eşik değeri | eICU'da alarm oranı | Fayda | Zamanında yakalama | Hasta özgüllüğü | Yanlış alarm / 24 sa |
|---|---|---|---|---|---|---|---|
| v2 | dogrulama | 0.1123 | %15.6 | -5.100 | 0.000 | 0.806 | 3.76 |
| gbm | dogrulama | 0.1171 | %19.3 | -6.310 | 0.000 | 0.764 | 4.65 |
| v2 | uyarlanmis | 0.1623 | %4.3 | -1.413 | 0.000 | 0.910 | 1.04 |
| v2 | butce_0.02 | 0.1981 | %1.5 | -0.509 | 0.000 | 0.947 | 0.38 |
| gbm | butce_0.02 | 0.1850 | %1.6 | -0.537 | 0.000 | 0.939 | 0.40 |
| v2 | butce_0.05 | 0.1623 | %4.3 | -1.413 | 0.000 | 0.910 | 1.04 |
| gbm | butce_0.05 | 0.1603 | %4.5 | -1.491 | 0.000 | 0.892 | 1.10 |
| v2 | butce_0.1 | 0.1357 | %8.8 | -2.900 | 0.000 | 0.860 | 2.14 |
| gbm | butce_0.1 | 0.1394 | %9.9 | -3.241 | 0.000 | 0.824 | 2.39 |

| Karşılaştırma | Metrik | Fark | %95 GA | p |
|---|---|---|---|---|
| v2 − gbm | AUROC | +0.035 | [-0.001, +0.067] | 0.052 |
| v2 − gbm | AUPRC | +0.002 | [-0.000, +0.007] | 0.120 |
| v2|dogrulama − gbm|dogrulama | fayda | +1.444 | [+0.526, +3.837] | 0.000 |
| v2|dogrulama − gbm|dogrulama | zamaninda_yakalama | +0.000 | [+0.000, +0.000] | 1.000 |
| v2|dogrulama − gbm|dogrulama | ozgulluk | +0.042 | [+0.030, +0.056] | 0.000 |
| v2|uyarlanmis − gbm|dogrulama | fayda | +5.860 | [+2.630, +15.659] | 0.000 |
| v2|uyarlanmis − gbm|dogrulama | zamaninda_yakalama | +0.000 | [+0.000, +0.000] | 1.000 |
| v2|uyarlanmis − gbm|dogrulama | ozgulluk | +0.147 | [+0.128, +0.167] | 0.000 |
| v2|butce_0.02 − gbm|butce_0.02 | fayda | +0.034 | [-0.110, +0.208] | 0.656 |
| v2|butce_0.02 − gbm|butce_0.02 | zamaninda_yakalama | +0.000 | [+0.000, +0.000] | 1.000 |
| v2|butce_0.02 − gbm|butce_0.02 | ozgulluk | +0.008 | [-0.001, +0.017] | 0.110 |
| v2|butce_0.05 − gbm|butce_0.05 | fayda | +0.094 | [-0.214, +0.512] | 0.564 |
| v2|butce_0.05 − gbm|butce_0.05 | zamaninda_yakalama | +0.000 | [+0.000, +0.000] | 1.000 |
| v2|butce_0.05 − gbm|butce_0.05 | ozgulluk | +0.019 | [+0.007, +0.031] | 0.000 |
| v2|butce_0.1 − gbm|butce_0.1 | fayda | +0.408 | [-0.027, +1.193] | 0.070 |
| v2|butce_0.1 − gbm|butce_0.1 | zamaninda_yakalama | +0.000 | [+0.000, +0.000] | 1.000 |
| v2|butce_0.1 − gbm|butce_0.1 | ozgulluk | +0.036 | [+0.023, +0.049] | 0.000 |

## Hastane B'da eğitilmiş modeller (B_A)

AUROC: v2 0.710 [0.536, 0.809], gbm 0.694 [0.504, 0.793]. AUPRC: v2 0.024 [0.004, 0.060], gbm 0.023 [0.003, 0.057].

| Model | Eşik | Eşik değeri | eICU'da alarm oranı | Fayda | Zamanında yakalama | Hasta özgüllüğü | Yanlış alarm / 24 sa |
|---|---|---|---|---|---|---|---|
| v2 | dogrulama | 0.0616 | %13.4 | -4.204 | 0.143 | 0.759 | 3.14 |
| gbm | dogrulama | 0.0611 | %11.2 | -3.563 | 0.143 | 0.778 | 2.66 |
| v2 | uyarlanmis | 0.1026 | %5.3 | -1.703 | 0.143 | 0.861 | 1.27 |
| v2 | butce_0.02 | 0.1576 | %2.0 | -0.670 | 0.000 | 0.921 | 0.49 |
| gbm | butce_0.02 | 0.1726 | %2.0 | -0.627 | 0.000 | 0.933 | 0.46 |
| v2 | butce_0.05 | 0.1026 | %5.3 | -1.703 | 0.143 | 0.861 | 1.27 |
| gbm | butce_0.05 | 0.1069 | %5.0 | -1.597 | 0.000 | 0.863 | 1.18 |
| v2 | butce_0.1 | 0.0691 | %10.8 | -3.425 | 0.143 | 0.783 | 2.56 |
| gbm | butce_0.1 | 0.0664 | %10.0 | -3.191 | 0.143 | 0.790 | 2.39 |

| Karşılaştırma | Metrik | Fark | %95 GA | p |
|---|---|---|---|---|
| v2 − gbm | AUROC | +0.016 | [-0.028, +0.044] | 0.400 |
| v2 − gbm | AUPRC | +0.001 | [-0.004, +0.007] | 0.634 |
| v2|dogrulama − gbm|dogrulama | fayda | -0.764 | [-1.985, -0.308] | 0.000 |
| v2|dogrulama − gbm|dogrulama | zamaninda_yakalama | +0.000 | [+0.000, +0.000] | 1.000 |
| v2|dogrulama − gbm|dogrulama | ozgulluk | -0.019 | [-0.032, -0.008] | 0.002 |
| v2|uyarlanmis − gbm|dogrulama | fayda | +2.229 | [+0.991, +5.886] | 0.000 |
| v2|uyarlanmis − gbm|dogrulama | zamaninda_yakalama | +0.000 | [+0.000, +0.000] | 1.000 |
| v2|uyarlanmis − gbm|dogrulama | ozgulluk | +0.083 | [+0.067, +0.097] | 0.000 |
| v2|butce_0.02 − gbm|butce_0.02 | fayda | -0.048 | [-0.230, +0.091] | 0.418 |
| v2|butce_0.02 − gbm|butce_0.02 | zamaninda_yakalama | +0.000 | [+0.000, +0.000] | 1.000 |
| v2|butce_0.02 − gbm|butce_0.02 | ozgulluk | -0.013 | [-0.020, -0.005] | 0.006 |
| v2|butce_0.05 − gbm|butce_0.05 | fayda | -0.125 | [-0.423, +0.058] | 0.216 |
| v2|butce_0.05 − gbm|butce_0.05 | zamaninda_yakalama | +0.142 | [+0.000, +0.500] | 0.748 |
| v2|butce_0.05 − gbm|butce_0.05 | ozgulluk | -0.002 | [-0.012, +0.007] | 0.698 |
| v2|butce_0.1 − gbm|butce_0.1 | fayda | -0.277 | [-0.786, -0.042] | 0.010 |
| v2|butce_0.1 − gbm|butce_0.1 | zamaninda_yakalama | +0.000 | [+0.000, +0.000] | 1.000 |
| v2|butce_0.1 − gbm|butce_0.1 | ozgulluk | -0.008 | [-0.019, +0.003] | 0.206 |

PhysioNet 2019 kaydı: 40336; eICU yatışı: 1900; eICU'da en az 4 hayati bulgusu ölçülmüş 6 saatlik pencere: 78143.
Ortak 6 saatlik ham hayati bulgu penceresi (HR, O2Sat, SBP, MAP, DBP, Resp; MD5) içeren PhysioNet kaydı: **0**, eICU yatışı: **0**; hayati bulgu dizisi birebir aynı kayıt: **0**.
