# Ek 12 sonucu: K2 ve öz-dikkat, PhysioNet A→B ve B→A

`gbm` = K0, `gbm_davranissiz` = K1, `gbm_duzeltilmis` = K2, `dikkat` = öz-dikkat. Koşular sonradan eklendi (Ek 12).

- K2'nin AUROC'u iki yönde de K0'dan düşük: A→B −0,024 [−0,029; −0,019], B→A −0,025 [−0,029; −0,021].
- K2 daha çok hasta yakalıyor, ancak hasta özgüllüğü daha düşük (A→B 0,934 / 0,969; B→A 0,788 / 0,886). Fayda farkı yöne göre değişiyor: +0,021 ve −0,054.
- K1, K0'a göre uyarlanmış eşikte iki yönde de daha yüksek fayda ve yakalama veriyor; AUROC farkı küçük (K0 − K1: +0,006 ve +0,003).
- Öz-dikkat K0'ı AUROC'ta geçmiyor; A→B'de 5 koşunun 3'ü aşırı öğrenme ölçütünü aşıyor.

Aşağısı betiklerin çıktısıdır.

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
| gbm_duzeltilmis | dogrulama | 0.090 ± 0.031 | 0.200 ± 0.053 | 4.5 [0.6–10.4] | 0.993 ± 0.001 | 0.08 | 0.235 ± 0.049 | 21.6 |
| gbm_duzeltilmis | uyarlanmis | 0.245 ± 0.007 | 0.457 ± 0.056 | 11.0 [3.8–12.0] | 0.934 ± 0.036 | 0.53 | 0.482 ± 0.071 | 32.2 |
| dikkat | dogrulama | 0.193 ± 0.023 | 0.340 ± 0.029 | 12.0 [5.0–12.0] | 0.971 ± 0.016 | 0.42 | 0.350 ± 0.026 | 35.4 |
| dikkat | uyarlanmis | 0.226 ± 0.014 | 0.391 ± 0.025 | 12.0 [4.8–12.0] | 0.958 ± 0.009 | 0.50 | 0.401 ± 0.028 | 33.1 |

### Bootstrap %95 güven aralıkları (hasta gruplu; tohum ortalaması)

| Model | AUROC | AUPRC | Fayda (uyarlanmış eşik) | Zamanında yakalama (uyarlanmış eşik) |
|---|---|---|---|---|
| gbm | 0.815 [0.802, 0.828] | 0.073 [0.063, 0.083] | 0.224 [0.194, 0.251] | 0.364 [0.330, 0.398] |
| gbm_davranissiz | 0.809 [0.795, 0.822] | 0.092 [0.078, 0.110] | 0.248 [0.218, 0.276] | 0.384 [0.348, 0.420] |
| gbm_duzeltilmis | 0.791 [0.777, 0.805] | 0.089 [0.076, 0.102] | 0.245 [0.217, 0.272] | 0.457 [0.425, 0.490] |
| dikkat | 0.775 [0.760, 0.790] | 0.065 [0.057, 0.074] | 0.226 [0.198, 0.252] | 0.392 [0.359, 0.422] |

### Eşleştirilmiş karşılaştırma (fark = A − B; aynı bootstrap örnekleri)

| A − B | Metrik | Fark [%95 GA] | p (iki yönlü, bootstrap) |
|---|---|---|---|
| gbm_duzeltilmis − gbm | AUROC | -0.0239 [-0.0293, -0.0186] | 0.000 |
| gbm_duzeltilmis − gbm | AUPRC | +0.0157 [+0.0088, +0.0234] | 0.000 |
| gbm_duzeltilmis − gbm | fayda (uyarlanmış eşik) | +0.0214 [+0.0101, +0.0324] | 0.000 |
| gbm_duzeltilmis − gbm | zamanında yakalama (uyarlanmış eşik) | +0.0928 [+0.0784, +0.1083] | 0.000 |
| gbm_duzeltilmis − gbm_davranissiz | AUROC | -0.0180 [-0.0236, -0.0125] | 0.000 |
| gbm_duzeltilmis − gbm_davranissiz | AUPRC | -0.0037 [-0.0131, +0.0046] | 0.460 |
| gbm_duzeltilmis − gbm_davranissiz | fayda (uyarlanmış eşik) | -0.0027 [-0.0127, +0.0076] | 0.584 |
| gbm_duzeltilmis − gbm_davranissiz | zamanında yakalama (uyarlanmış eşik) | +0.0734 [+0.0576, +0.0909] | 0.000 |
| dikkat − gbm | AUROC | -0.0396 [-0.0495, -0.0299] | 0.000 |
| dikkat − gbm | AUPRC | -0.0077 [-0.0137, -0.0026] | 0.002 |
| dikkat − gbm | fayda (uyarlanmış eşik) | +0.0024 [-0.0079, +0.0131] | 0.654 |
| dikkat − gbm | zamanında yakalama (uyarlanmış eşik) | +0.0272 [+0.0115, +0.0421] | 0.002 |
| gbm − gbm_davranissiz | AUROC | +0.0059 [+0.0004, +0.0119] | 0.036 |
| gbm − gbm_davranissiz | AUPRC | -0.0194 [-0.0319, -0.0087] | 0.000 |
| gbm − gbm_davranissiz | fayda (uyarlanmış eşik) | -0.0241 [-0.0347, -0.0127] | 0.000 |
| gbm − gbm_davranissiz | zamanında yakalama (uyarlanmış eşik) | -0.0194 [-0.0313, -0.0081] | 0.000 |

McNemar (hasta düzeyinde doğru sınıflandırma, uyarlanmış eşik; tohum başına kesin binom p):

| A − B | Tohum | Yalnız A doğru | Yalnız B doğru | p |
|---|---|---|---|---|
| gbm_duzeltilmis − gbm | 0 | 191 | 664 | 6.55e-62 |
| gbm_duzeltilmis − gbm | 1 | 55 | 134 | 8.56e-09 |
| gbm_duzeltilmis − gbm | 2 | 277 | 1487 | 6.61e-200 |
| gbm_duzeltilmis − gbm | 3 | 201 | 429 | 5.94e-20 |
| gbm_duzeltilmis − gbm | 4 | 232 | 150 | 3.19e-05 |
| gbm_duzeltilmis − gbm_davranissiz | 0 | 154 | 620 | 5.09e-67 |
| gbm_duzeltilmis − gbm_davranissiz | 1 | 94 | 95 | 1 |
| gbm_duzeltilmis − gbm_davranissiz | 2 | 226 | 1446 | 1.34e-217 |
| gbm_duzeltilmis − gbm_davranissiz | 3 | 147 | 415 | 1.44e-30 |
| gbm_duzeltilmis − gbm_davranissiz | 4 | 99 | 174 | 6.62e-06 |
| dikkat − gbm | 0 | 146 | 497 | 1.14e-45 |
| dikkat − gbm | 1 | 115 | 207 | 3.31e-07 |
| dikkat − gbm | 2 | 171 | 222 | 0.0116 |
| dikkat − gbm | 3 | 237 | 313 | 0.00136 |
| dikkat − gbm | 4 | 298 | 308 | 0.715 |
| gbm − gbm_davranissiz | 0 | 113 | 106 | 0.685 |
| gbm − gbm_davranissiz | 1 | 143 | 65 | 6.63e-08 |
| gbm − gbm_davranissiz | 2 | 113 | 123 | 0.558 |
| gbm − gbm_davranissiz | 3 | 116 | 156 | 0.0179 |
| gbm − gbm_davranissiz | 4 | 87 | 244 | 2.22e-18 |

## B->A

### Hasta düzeyinde metrikler (tohum ortalaması ± std)

| Model | Eşik | Fayda | Zamanında yakalama | Erken uyarı, medyan [ÇAA] (sa) | Hasta özgüllüğü | Yanlış alarm / 24 sa | Yakalama (herhangi) | Erken uyarı (herhangi) |
|---|---|---|---|---|---|---|---|---|
| gbm | dogrulama | 0.275 ± 0.014 | 0.617 ± 0.050 | 10.7 [3.2–12.0] | 0.746 ± 0.037 | 1.51 | 0.678 ± 0.046 | 31.7 |
| gbm | uyarlanmis | 0.196 ± 0.010 | 0.432 ± 0.007 | 9.2 [2.2–12.0] | 0.886 ± 0.006 | 0.50 | 0.500 ± 0.012 | 33.0 |
| gbm_davranissiz | dogrulama | 0.258 ± 0.006 | 0.562 ± 0.011 | 10.4 [2.6–12.0] | 0.781 ± 0.016 | 0.88 | 0.636 ± 0.015 | 31.6 |
| gbm_davranissiz | uyarlanmis | 0.205 ± 0.008 | 0.471 ± 0.006 | 8.6 [2.0–12.0] | 0.852 ± 0.008 | 0.52 | 0.552 ± 0.013 | 32.0 |
| gbm_duzeltilmis | dogrulama | 0.214 ± 0.019 | 0.680 ± 0.027 | 7.6 [2.2–12.0] | 0.622 ± 0.035 | 1.92 | 0.766 ± 0.023 | 29.4 |
| gbm_duzeltilmis | uyarlanmis | 0.141 ± 0.016 | 0.495 ± 0.020 | 5.8 [0.5–11.2] | 0.788 ± 0.025 | 0.77 | 0.605 ± 0.022 | 28.8 |
| dikkat | dogrulama | 0.260 ± 0.026 | 0.634 ± 0.036 | 9.2 [2.8–12.0] | 0.714 ± 0.033 | 1.20 | 0.701 ± 0.036 | 29.4 |
| dikkat | uyarlanmis | 0.189 ± 0.010 | 0.508 ± 0.027 | 7.8 [1.8–12.0] | 0.831 ± 0.026 | 0.56 | 0.577 ± 0.041 | 29.4 |

### Bootstrap %95 güven aralıkları (hasta gruplu; tohum ortalaması)

| Model | AUROC | AUPRC | Fayda (uyarlanmış eşik) | Zamanında yakalama (uyarlanmış eşik) |
|---|---|---|---|---|
| gbm | 0.763 [0.752, 0.775] | 0.084 [0.077, 0.092] | 0.195 [0.178, 0.213] | 0.432 [0.406, 0.458] |
| gbm_davranissiz | 0.761 [0.749, 0.772] | 0.086 [0.078, 0.094] | 0.205 [0.187, 0.223] | 0.471 [0.445, 0.496] |
| gbm_duzeltilmis | 0.738 [0.727, 0.749] | 0.065 [0.060, 0.071] | 0.141 [0.127, 0.156] | 0.494 [0.469, 0.519] |
| dikkat | 0.762 [0.751, 0.772] | 0.079 [0.073, 0.085] | 0.189 [0.173, 0.205] | 0.508 [0.483, 0.533] |

### Eşleştirilmiş karşılaştırma (fark = A − B; aynı bootstrap örnekleri)

| A − B | Metrik | Fark [%95 GA] | p (iki yönlü, bootstrap) |
|---|---|---|---|
| gbm_duzeltilmis − gbm | AUROC | -0.0250 [-0.0291, -0.0208] | 0.000 |
| gbm_duzeltilmis − gbm | AUPRC | -0.0188 [-0.0230, -0.0150] | 0.000 |
| gbm_duzeltilmis − gbm | fayda (uyarlanmış eşik) | -0.0541 [-0.0638, -0.0447] | 0.000 |
| gbm_duzeltilmis − gbm | zamanında yakalama (uyarlanmış eşik) | +0.0627 [+0.0454, +0.0800] | 0.000 |
| gbm_duzeltilmis − gbm_davranissiz | AUROC | -0.0223 [-0.0278, -0.0167] | 0.000 |
| gbm_duzeltilmis − gbm_davranissiz | AUPRC | -0.0205 [-0.0252, -0.0162] | 0.000 |
| gbm_duzeltilmis − gbm_davranissiz | fayda (uyarlanmış eşik) | -0.0634 [-0.0765, -0.0514] | 0.000 |
| gbm_duzeltilmis − gbm_davranissiz | zamanında yakalama (uyarlanmış eşik) | +0.0236 [+0.0026, +0.0433] | 0.034 |
| dikkat − gbm | AUROC | -0.0011 [-0.0096, +0.0072] | 0.794 |
| dikkat − gbm | AUPRC | -0.0051 [-0.0106, -0.0000] | 0.050 |
| dikkat − gbm | fayda (uyarlanmış eşik) | -0.0064 [-0.0179, +0.0057] | 0.286 |
| dikkat − gbm | zamanında yakalama (uyarlanmış eşik) | +0.0763 [+0.0574, +0.0969] | 0.000 |
| gbm − gbm_davranissiz | AUROC | +0.0027 [-0.0011, +0.0064] | 0.142 |
| gbm − gbm_davranissiz | AUPRC | -0.0017 [-0.0046, +0.0011] | 0.278 |
| gbm − gbm_davranissiz | fayda (uyarlanmış eşik) | -0.0093 [-0.0174, -0.0006] | 0.030 |
| gbm − gbm_davranissiz | zamanında yakalama (uyarlanmış eşik) | -0.0391 [-0.0525, -0.0257] | 0.000 |

McNemar (hasta düzeyinde doğru sınıflandırma, uyarlanmış eşik; tohum başına kesin binom p):

| A − B | Tohum | Yalnız A doğru | Yalnız B doğru | p |
|---|---|---|---|---|
| gbm_duzeltilmis − gbm | 0 | 255 | 1878 | 5.78e-305 |
| gbm_duzeltilmis − gbm | 1 | 242 | 1493 | 9.16e-220 |
| gbm_duzeltilmis − gbm | 2 | 225 | 802 | 1.81e-76 |
| gbm_duzeltilmis − gbm | 3 | 267 | 1328 | 3.99e-169 |
| gbm_duzeltilmis − gbm | 4 | 224 | 1700 | 1.68e-280 |
| gbm_duzeltilmis − gbm_davranissiz | 0 | 423 | 1443 | 6.77e-130 |
| gbm_duzeltilmis − gbm_davranissiz | 1 | 440 | 1375 | 1.03e-111 |
| gbm_duzeltilmis − gbm_davranissiz | 2 | 540 | 725 | 2.19e-07 |
| gbm_duzeltilmis − gbm_davranissiz | 3 | 514 | 1160 | 2.07e-57 |
| gbm_duzeltilmis − gbm_davranissiz | 4 | 365 | 1608 | 1.53e-185 |
| dikkat − gbm | 0 | 654 | 1407 | 5.03e-63 |
| dikkat − gbm | 1 | 666 | 1811 | 2.17e-121 |
| dikkat − gbm | 2 | 760 | 1164 | 2.93e-20 |
| dikkat − gbm | 3 | 696 | 1317 | 4.09e-44 |
| dikkat − gbm | 4 | 752 | 958 | 6.94e-07 |
| gbm − gbm_davranissiz | 0 | 899 | 296 | 4.92e-71 |
| gbm − gbm_davranissiz | 1 | 636 | 320 | 8.42e-25 |
| gbm − gbm_davranissiz | 2 | 702 | 310 | 1.37e-35 |
| gbm − gbm_davranissiz | 3 | 667 | 252 | 5.9e-44 |
| gbm − gbm_davranissiz | 4 | 674 | 441 | 3.11e-12 |


| Model | Yön | Küme | AUROC (ort ± std) | AUPRC (ort ± std) | AUPRC / oran |
|---|---|---|---|---|---|
| gbm_duzeltilmis (n=5) | A->B | egitim | 0.840 ± 0.002 | 0.143 ± 0.002 | 6.5 |
| gbm_duzeltilmis (n=5) | A->B | dogrulama | 0.804 ± 0.001 | 0.093 ± 0.002 | 4.4 |
| gbm_duzeltilmis (n=5) | A->B | kaynak_ici_test | 0.816 ± 0.002 | 0.107 ± 0.003 | 5.0 |
| gbm_duzeltilmis (n=5) | A->B | hedef_test | 0.791 ± 0.008 | 0.088 ± 0.003 | 6.2 |
| gbm_duzeltilmis (n=5) | B->A | egitim | 0.875 ± 0.002 | 0.173 ± 0.005 | 12.2 |
| gbm_duzeltilmis (n=5) | B->A | dogrulama | 0.860 ± 0.002 | 0.124 ± 0.004 | 8.8 |
| gbm_duzeltilmis (n=5) | B->A | kaynak_ici_test | 0.844 ± 0.002 | 0.157 ± 0.004 | 11.2 |
| gbm_duzeltilmis (n=5) | B->A | hedef_test | 0.738 ± 0.006 | 0.065 ± 0.006 | 3.0 |
| dikkat (n=5) | A->B | egitim | 0.877 ± 0.026 | 0.161 ± 0.029 | 7.4 |
| dikkat (n=5) | A->B | dogrulama | 0.800 ± 0.006 | 0.100 ± 0.003 | 4.7 |
| dikkat (n=5) | A->B | kaynak_ici_test | 0.811 ± 0.004 | 0.105 ± 0.007 | 4.9 |
| dikkat (n=5) | A->B | hedef_test | 0.775 ± 0.010 | 0.065 ± 0.008 | 4.6 |
| dikkat (n=5) | B->A | egitim | 0.896 ± 0.009 | 0.169 ± 0.013 | 11.9 |
| dikkat (n=5) | B->A | dogrulama | 0.854 ± 0.008 | 0.132 ± 0.004 | 9.3 |
| dikkat (n=5) | B->A | kaynak_ici_test | 0.838 ± 0.003 | 0.160 ± 0.004 | 11.4 |
| dikkat (n=5) | B->A | hedef_test | 0.762 ± 0.006 | 0.078 ± 0.004 | 3.6 |

Aşırı öğrenme ölçütü (eğitim − doğrulama AUPRC ≤ 0,05):

| Model | Yön | Ortalama fark | Ölçütü aşan çalıştırma |
|---|---|---|---|
| gbm_duzeltilmis | A->B | 0.049 | 0 / 5 |
| gbm_duzeltilmis | B->A | 0.049 | 1 / 5 |
| dikkat | A->B | 0.060 | 3 / 5 |
| dikkat | B->A | 0.038 | 1 / 5 |

Hedef test, etiketsiz eşik uyarlaması (ort ± std; iki eşik de doğrulamadaki %5 alarm oranını hedefler):

| Model | Yön | Eşik | Gerçekleşen alarm oranı | Precision | Recall | F1 | Dengeli acc. |
|---|---|---|---|---|---|---|---|
| gbm_duzeltilmis | A->B | dogrulama_esigi | 0.009 ± 0.005 | 0.179 ± 0.050 | 0.104 ± 0.043 | 0.120 ± 0.030 | 0.548 ± 0.019 |
| gbm_duzeltilmis | A->B | uyarlanmis_esik | 0.050 ± 0.001 | 0.093 ± 0.002 | 0.327 ± 0.008 | 0.145 ± 0.003 | 0.640 ± 0.004 |
| gbm_duzeltilmis | B->A | dogrulama_esigi | 0.109 ± 0.014 | 0.069 ± 0.005 | 0.345 ± 0.032 | 0.114 ± 0.006 | 0.620 ± 0.011 |
| gbm_duzeltilmis | B->A | uyarlanmis_esik | 0.049 ± 0.000 | 0.087 ± 0.008 | 0.196 ± 0.017 | 0.121 ± 0.011 | 0.575 ± 0.009 |
| dikkat | A->B | dogrulama_esigi | 0.040 ± 0.008 | 0.092 ± 0.007 | 0.259 ± 0.038 | 0.135 ± 0.008 | 0.611 ± 0.016 |
| dikkat | A->B | uyarlanmis_esik | 0.049 ± 0.001 | 0.089 ± 0.003 | 0.307 ± 0.016 | 0.138 ± 0.006 | 0.631 ± 0.008 |
| dikkat | B->A | dogrulama_esigi | 0.089 ± 0.014 | 0.088 ± 0.003 | 0.362 ± 0.046 | 0.142 ± 0.003 | 0.640 ± 0.017 |
| dikkat | B->A | uyarlanmis_esik | 0.049 ± 0.001 | 0.106 ± 0.004 | 0.241 ± 0.011 | 0.147 ± 0.006 | 0.598 ± 0.005 |

Hedef test, olasılık kalibrasyonu (ort ± std). `platt_em`: kaynakta Platt + hedefin etiketsiz verisinden EM öncül düzeltmesi; `platt_oracle_oncul` tanı amaçlıdır (gerçek hedef oranını kullanır):

| Model | Yön | Biçim | ECE | Brier | Brier becerisi | Ort. tahmin | Hedef oranı: EM kestirimi / gerçek |
|---|---|---|---|---|---|---|---|
| gbm_duzeltilmis | A->B | ham | 0.0085 ± 0.0016 | 0.0135 ± 0.0001 | 0.0308 ± 0.0039 | 0.0218 ± 0.0012 |  |
| gbm_duzeltilmis | A->B | platt | 0.0077 ± 0.0015 | 0.0135 ± 0.0001 | 0.0309 ± 0.0040 | 0.0194 ± 0.0010 |  |
| gbm_duzeltilmis | A->B | platt_em | 0.0141 ± 0.0000 | 0.0141 ± 0.0000 | -0.0143 ± 0.0001 | 0.0000 ± 0.0000 | 0.0000 / 0.0141 |
| gbm_duzeltilmis | A->B | platt_oracle_oncul | 0.0060 ± 0.0005 | 0.0136 ± 0.0000 | 0.0264 ± 0.0035 | 0.0129 ± 0.0007 |  |
| gbm_duzeltilmis | B->A | ham | 0.0082 ± 0.0024 | 0.0212 ± 0.0002 | 0.0013 ± 0.0115 | 0.0298 ± 0.0025 |  |
| gbm_duzeltilmis | B->A | platt | 0.0059 ± 0.0017 | 0.0210 ± 0.0002 | 0.0063 ± 0.0102 | 0.0266 ± 0.0023 |  |
| gbm_duzeltilmis | B->A | platt_em | 0.5990 ± 0.0901 | 0.4151 ± 0.1008 | -18.5940 ± 4.7563 | 0.6206 ± 0.0901 | 0.6229 / 0.0217 |
| gbm_duzeltilmis | B->A | platt_oracle_oncul | 0.0180 ± 0.0033 | 0.0220 ± 0.0005 | -0.0394 ± 0.0229 | 0.0397 ± 0.0033 |  |
| dikkat | A->B | ham | 0.1844 ± 0.0537 | 0.0972 ± 0.0230 | -5.9740 ± 1.6485 | 0.1979 ± 0.0549 |  |
| dikkat | A->B | platt | 0.0033 ± 0.0014 | 0.0136 ± 0.0001 | 0.0248 ± 0.0058 | 0.0163 ± 0.0014 |  |
| dikkat | A->B | platt_em | 0.0141 ± 0.0000 | 0.0141 ± 0.0000 | -0.0143 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 / 0.0141 |
| dikkat | A->B | platt_oracle_oncul | 0.0033 ± 0.0009 | 0.0136 ± 0.0000 | 0.0266 ± 0.0027 | 0.0109 ± 0.0009 |  |
| dikkat | B->A | ham | 0.2830 ± 0.0642 | 0.1737 ± 0.0402 | -7.1997 ± 1.8979 | 0.3046 ± 0.0642 |  |
| dikkat | B->A | platt | 0.0068 ± 0.0017 | 0.0208 ± 0.0002 | 0.0171 ± 0.0077 | 0.0213 ± 0.0027 |  |
| dikkat | B->A | platt_em | 0.1584 ± 0.0662 | 0.0767 ± 0.0333 | -2.6221 ± 1.5699 | 0.1800 ± 0.0663 | 0.1808 / 0.0217 |
| dikkat | B->A | platt_oracle_oncul | 0.0129 ± 0.0027 | 0.0216 ± 0.0005 | -0.0176 ± 0.0220 | 0.0315 ± 0.0039 |  |
