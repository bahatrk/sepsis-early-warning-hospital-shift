# eICU etiket denetimi (sonradan; model ve eşik değişmedi)

Uygun yatış: 146678, hastane: 208, test yatışı: 99456.

## Hastaneler arası dağılım

| Oran (hastane bazında) | en düşük | %25 | medyan | %75 | en yüksek |
|---|---|---|---|---|---|
| kültür kaydı olan yatış | %0.0 | %1.0 | %9.4 | %23.0 | %87.4 |
| antibiyotik kaydı olan yatış | %0.0 | %35.0 | %48.4 | %58.7 | %89.6 |
| 24 saatte >= 2 antibiyotik kaydı | %0.0 | %0.0 | %7.6 | %29.9 | %62.6 |
| sepsis, eski etiket | %0.0 | %0.0 | %2.5 | %7.7 | %40.0 |
| sepsis, yeni etiket | %0.0 | %0.0 | %6.5 | %15.4 | %43.5 |

Hiç kültür kaydı olmayan hastane: 47 (yatışların %22.7'i); kültür oranı < %5: 84 hastane (yatışların %45.3'i).
Hastane bazında kültür oranı ile eski etiketli sepsis oranı arasında Spearman korelasyonu: 0.84; antibiyotik kaydı ile yeni etiketli sepsis oranı: 0.47.

| Etiket | Sepsisli yatış (bütün) | Yoğun bakımda başlayan (>= 4 sa) |
|---|---|---|
| eski | 5653 (%3.9) | 1074 |
| yeni | 15580 (%10.6) | 5018 |
| ikisinde de | 1850 | 207 |

Yoğun bakımda başlayan eski etiketli sepsislerin yeni etikete göre durumu: yoğun bakımda başlayan 207; kabulde sepsisli (< 4 sa) 66; sepsis değil, şüphe olayı var 24; sepsis değil, şüphe olayı yok 777.
İlk (yanlış) uygulamayla sayılar: sepsisli 11631, yoğun bakımda başlayan 3780.
Yeni etikete göre sepsis oranı >= %15 olan hastane: 53 (yatışların %30.6'i); hiç sepsisi olmayan: 68.

## Hastane A'da eğitilmiş modeller

| Etiket ve hastaneler | Hastane | Yatış | Sepsisli | Saat oranı | AUROC v2 | AUROC gbm | Fark v2 − gbm | AUPRC v2 / gbm |
|---|---|---|---|---|---|---|---|---|
| eski etiket, bütün hastaneler | 208 | 99456 | 764 | %1.44 | 0.730 [0.712, 0.746] | 0.713 [0.696, 0.728] | +0.017 [+0.010, +0.024] | 0.033 / 0.030 |
| eski etiket, kültür oranı >= %5 | 124 | 53048 | 739 | %2.55 | 0.737 [0.721, 0.752] | 0.720 [0.705, 0.734] | +0.017 [+0.009, +0.024] | 0.061 / 0.055 |
| eski etiket, kültür oranı >= %10 | 103 | 39325 | 684 | %3.14 | 0.733 [0.714, 0.746] | 0.714 [0.698, 0.727] | +0.019 [+0.011, +0.025] | 0.072 / 0.064 |
| eski etiket, kültür oranı >= %20 | 66 | 23584 | 566 | %4.38 | 0.734 [0.716, 0.746] | 0.715 [0.699, 0.727] | +0.019 [+0.011, +0.025] | 0.100 / 0.087 |
| yeni etiket, bütün hastaneler | 208 | 93024 | 3369 | %6.99 | 0.764 [0.751, 0.776] | 0.748 [0.736, 0.758] | +0.017 [+0.012, +0.021] | 0.177 / 0.158 |
| yeni etiket, sepsis oranı >= %15 hastaneler | 53 | 26354 | 2059 | %14.45 | 0.777 [0.760, 0.790] | 0.757 [0.741, 0.770] | +0.020 [+0.017, +0.023] | 0.345 / 0.310 |

| Etiket ve hastaneler | Model | Eşik | Alarm oranı | Fayda | Zamanında yakalama | Hasta özgüllüğü | YA / 24 sa |
|---|---|---|---|---|---|---|---|
| eski etiket, bütün hastaneler | v2 | doğrulama | %19.9 | -4.808 | 0.181 | 0.780 | 4.66 |
| eski etiket, bütün hastaneler | gbm | doğrulama | %22.0 | -5.370 | 0.178 | 0.740 | 5.19 |
| eski etiket, bütün hastaneler | v2 | etiketsiz %5 | %4.8 | -1.132 | 0.089 | 0.905 | 1.11 |
| eski etiket, bütün hastaneler | gbm | etiketsiz %5 | %4.9 | -1.177 | 0.082 | 0.881 | 1.15 |
| eski etiket, kültür oranı >= %5 | v2 | doğrulama | %19.2 | -2.460 | 0.184 | 0.781 | 4.41 |
| eski etiket, kültür oranı >= %5 | gbm | doğrulama | %21.5 | -2.808 | 0.180 | 0.736 | 4.99 |
| eski etiket, kültür oranı >= %5 | v2 | etiketsiz %5 | %4.4 | -0.536 | 0.089 | 0.910 | 0.99 |
| eski etiket, kültür oranı >= %5 | gbm | etiketsiz %5 | %4.8 | -0.588 | 0.083 | 0.885 | 1.08 |
| eski etiket, kültür oranı >= %10 | v2 | doğrulama | %19.2 | -1.914 | 0.181 | 0.780 | 4.39 |
| eski etiket, kültür oranı >= %10 | gbm | doğrulama | %22.2 | -2.265 | 0.180 | 0.733 | 5.13 |
| eski etiket, kültür oranı >= %10 | v2 | etiketsiz %5 | %4.4 | -0.417 | 0.085 | 0.911 | 0.98 |
| eski etiket, kültür oranı >= %10 | gbm | etiketsiz %5 | %5.0 | -0.481 | 0.080 | 0.883 | 1.12 |
| eski etiket, kültür oranı >= %20 | v2 | doğrulama | %19.5 | -1.322 | 0.182 | 0.784 | 4.36 |
| eski etiket, kültür oranı >= %20 | gbm | doğrulama | %22.1 | -1.556 | 0.178 | 0.741 | 5.03 |
| eski etiket, kültür oranı >= %20 | v2 | etiketsiz %5 | %4.6 | -0.287 | 0.083 | 0.913 | 0.99 |
| eski etiket, kültür oranı >= %20 | gbm | etiketsiz %5 | %5.1 | -0.333 | 0.080 | 0.887 | 1.13 |
| yeni etiket, bütün hastaneler | v2 | doğrulama | %18.3 | -0.624 | 0.197 | 0.812 | 3.81 |
| yeni etiket, bütün hastaneler | gbm | doğrulama | %20.7 | -0.751 | 0.191 | 0.770 | 4.47 |
| yeni etiket, bütün hastaneler | v2 | etiketsiz %5 | %4.2 | -0.117 | 0.088 | 0.927 | 0.82 |
| yeni etiket, bütün hastaneler | gbm | etiketsiz %5 | %4.5 | -0.135 | 0.097 | 0.904 | 0.93 |
| yeni etiket, sepsis oranı >= %15 hastaneler | v2 | doğrulama | %18.6 | -0.153 | 0.186 | 0.826 | 3.22 |
| yeni etiket, sepsis oranı >= %15 hastaneler | gbm | doğrulama | %21.3 | -0.217 | 0.179 | 0.780 | 4.03 |
| yeni etiket, sepsis oranı >= %15 hastaneler | v2 | etiketsiz %5 | %4.3 | -0.019 | 0.077 | 0.938 | 0.66 |
| yeni etiket, sepsis oranı >= %15 hastaneler | gbm | etiketsiz %5 | %4.5 | -0.024 | 0.088 | 0.914 | 0.77 |

## Hastane B'de eğitilmiş modeller

| Etiket ve hastaneler | Hastane | Yatış | Sepsisli | Saat oranı | AUROC v2 | AUROC gbm | Fark v2 − gbm | AUPRC v2 / gbm |
|---|---|---|---|---|---|---|---|---|
| eski etiket, bütün hastaneler | 208 | 99456 | 764 | %1.44 | 0.728 [0.706, 0.748] | 0.719 [0.698, 0.738] | +0.008 [+0.002, +0.014] | 0.033 / 0.031 |
| eski etiket, kültür oranı >= %5 | 124 | 53048 | 739 | %2.55 | 0.737 [0.716, 0.753] | 0.732 [0.712, 0.748] | +0.005 [-0.001, +0.010] | 0.061 / 0.058 |
| eski etiket, kültür oranı >= %10 | 103 | 39325 | 684 | %3.14 | 0.734 [0.712, 0.752] | 0.729 [0.710, 0.744] | +0.005 [-0.000, +0.011] | 0.074 / 0.071 |
| eski etiket, kültür oranı >= %20 | 66 | 23584 | 566 | %4.38 | 0.731 [0.710, 0.748] | 0.725 [0.704, 0.741] | +0.006 [+0.001, +0.011] | 0.099 / 0.096 |
| yeni etiket, bütün hastaneler | 208 | 93024 | 3369 | %6.99 | 0.760 [0.744, 0.773] | 0.753 [0.737, 0.766] | +0.007 [+0.003, +0.011] | 0.174 / 0.170 |
| yeni etiket, sepsis oranı >= %15 hastaneler | 53 | 26354 | 2059 | %14.45 | 0.773 [0.754, 0.787] | 0.764 [0.747, 0.778] | +0.008 [+0.005, +0.011] | 0.349 / 0.342 |

| Etiket ve hastaneler | Model | Eşik | Alarm oranı | Fayda | Zamanında yakalama | Hasta özgüllüğü | YA / 24 sa |
|---|---|---|---|---|---|---|---|
| eski etiket, bütün hastaneler | v2 | doğrulama | %16.7 | -3.906 | 0.435 | 0.724 | 3.91 |
| eski etiket, bütün hastaneler | gbm | doğrulama | %15.2 | -3.535 | 0.445 | 0.731 | 3.55 |
| eski etiket, bütün hastaneler | v2 | etiketsiz %5 | %4.9 | -1.102 | 0.219 | 0.864 | 1.13 |
| eski etiket, bütün hastaneler | gbm | etiketsiz %5 | %4.9 | -1.130 | 0.204 | 0.872 | 1.15 |
| eski etiket, kültür oranı >= %5 | v2 | doğrulama | %16.2 | -1.942 | 0.441 | 0.730 | 3.71 |
| eski etiket, kültür oranı >= %5 | gbm | doğrulama | %14.2 | -1.675 | 0.449 | 0.743 | 3.24 |
| eski etiket, kültür oranı >= %5 | v2 | etiketsiz %5 | %4.7 | -0.523 | 0.222 | 0.870 | 1.05 |
| eski etiket, kültür oranı >= %5 | gbm | etiketsiz %5 | %4.6 | -0.517 | 0.207 | 0.881 | 1.04 |
| eski etiket, kültür oranı >= %10 | v2 | doğrulama | %15.9 | -1.448 | 0.428 | 0.730 | 3.60 |
| eski etiket, kültür oranı >= %10 | gbm | doğrulama | %13.7 | -1.221 | 0.439 | 0.745 | 3.10 |
| eski etiket, kültür oranı >= %10 | v2 | etiketsiz %5 | %4.5 | -0.376 | 0.216 | 0.874 | 1.00 |
| eski etiket, kültür oranı >= %10 | gbm | etiketsiz %5 | %4.3 | -0.354 | 0.199 | 0.886 | 0.94 |
| eski etiket, kültür oranı >= %20 | v2 | doğrulama | %16.6 | -1.001 | 0.419 | 0.724 | 3.68 |
| eski etiket, kültür oranı >= %20 | gbm | doğrulama | %14.6 | -0.850 | 0.436 | 0.738 | 3.22 |
| eski etiket, kültür oranı >= %20 | v2 | etiketsiz %5 | %4.7 | -0.249 | 0.214 | 0.872 | 1.01 |
| eski etiket, kültür oranı >= %20 | gbm | etiketsiz %5 | %4.4 | -0.232 | 0.198 | 0.885 | 0.96 |
| yeni etiket, bütün hastaneler | v2 | doğrulama | %15.5 | -0.424 | 0.414 | 0.761 | 3.20 |
| yeni etiket, bütün hastaneler | gbm | doğrulama | %13.9 | -0.355 | 0.434 | 0.767 | 2.85 |
| yeni etiket, bütün hastaneler | v2 | etiketsiz %5 | %4.5 | -0.089 | 0.209 | 0.892 | 0.86 |
| yeni etiket, bütün hastaneler | gbm | etiketsiz %5 | %4.5 | -0.096 | 0.200 | 0.900 | 0.87 |
| yeni etiket, sepsis oranı >= %15 hastaneler | v2 | doğrulama | %15.5 | -0.023 | 0.397 | 0.769 | 2.57 |
| yeni etiket, sepsis oranı >= %15 hastaneler | gbm | doğrulama | %14.0 | 0.000 | 0.414 | 0.772 | 2.29 |
| yeni etiket, sepsis oranı >= %15 hastaneler | v2 | etiketsiz %5 | %4.5 | 0.021 | 0.196 | 0.905 | 0.63 |
| yeni etiket, sepsis oranı >= %15 hastaneler | gbm | etiketsiz %5 | %4.3 | 0.020 | 0.189 | 0.912 | 0.60 |