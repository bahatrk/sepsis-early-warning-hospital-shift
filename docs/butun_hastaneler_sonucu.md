# PhysioNet'te eğitilmiş modeller: bütün eICU hastaneleri (Ek 13 sonucu)

- Etiketi yeterli 53 hastanede AUROC 0,52–0,60; 15 kilitli hastanedeki sonuçla uyumlu. Makalenin önceki sürümündeki 0,71–0,73 değerlerinin yerine bu tablo geçer.
- B'de eğitilen v2, gbm'den kötü (−0,023 [−0,026; −0,020]; 86 hastanenin 3'ünde önde). A'da eğitilende fark çok küçük.
- **Ölçüm sıklığı uzaklığı ile başarım kaybı arasında tutarlı bir ilişki gösterilemedi:** 6 modelin 5'inde güven aralığı sıfırı içeriyor; yalnızca B'de eğitilen rf'de +0,37 [+0,17; +0,57]. Aynı yatış saatinde bakılınca o da kayboluyor.

Aşağısı betiğin çıktısıdır.

Düzeltilmiş etiket, başlangıç + 3 saatte kesme; 208 hastane, 136116 yatış, 5018 sepsisli. 5 tohum ortalaması; %95 GA: hastane gruplu bootstrap (B = 2000).

## Bütün hastaneler: 208 hastane, 136116 yatış, 5018 sepsisli

| Model | Eğitim hastanesi | AUROC | Yakalama (24 saatte 1 yanlış alarm) |
|---|---|---|---|
| v2 | A | 0.527 [0.512, 0.541] | 0.097 [0.086, 0.109] |
| gbm | A | 0.527 [0.512, 0.540] | 0.093 [0.082, 0.102] |
| rf | A | 0.509 [0.495, 0.523] | 0.049 [0.037, 0.059] |
| v2 | B | 0.567 [0.548, 0.583] | 0.207 [0.182, 0.229] |
| gbm | B | 0.592 [0.573, 0.608] | 0.211 [0.183, 0.238] |
| rf | B | 0.547 [0.529, 0.564] | 0.130 [0.114, 0.144] |

| Fark | AUROC | Yakalama |
|---|---|---|
| v2 − gbm, A | +0.0004 [-0.0041, +0.0050] | +0.0047 [-0.0010, +0.0113] |
| v2 − rf, A | +0.0176 [+0.0126, +0.0231] | +0.0480 [+0.0370, +0.0608] |
| v2 − gbm, B | -0.0252 [-0.0283, -0.0223] | -0.0039 [-0.0152, +0.0064] |
| v2 − rf, B | +0.0191 [+0.0128, +0.0257] | +0.0774 [+0.0622, +0.0914] |

## Etiketi yeterli hastaneler (kabulde dahil sepsis ≥ %15): 53 hastane, 37974 yatış, 2996 sepsisli

| Model | Eğitim hastanesi | AUROC | Yakalama (24 saatte 1 yanlış alarm) |
|---|---|---|---|
| v2 | A | 0.542 [0.526, 0.557] | 0.102 [0.087, 0.115] |
| gbm | A | 0.537 [0.521, 0.553] | 0.093 [0.078, 0.104] |
| rf | A | 0.521 [0.504, 0.536] | 0.053 [0.039, 0.062] |
| v2 | B | 0.572 [0.552, 0.591] | 0.232 [0.200, 0.258] |
| gbm | B | 0.596 [0.573, 0.615] | 0.242 [0.209, 0.269] |
| rf | B | 0.555 [0.535, 0.574] | 0.136 [0.119, 0.149] |

| Fark | AUROC | Yakalama |
|---|---|---|
| v2 − gbm, A | +0.0051 [+0.0000, +0.0107] | +0.0090 [+0.0030, +0.0161] |
| v2 − rf, A | +0.0214 [+0.0157, +0.0281] | +0.0489 [+0.0345, +0.0657] |
| v2 − gbm, B | -0.0233 [-0.0259, -0.0198] | -0.0107 [-0.0181, -0.0021] |
| v2 − rf, B | +0.0170 [+0.0076, +0.0287] | +0.0959 [+0.0725, +0.1167] |

## Diğer hastaneler: 155 hastane, 98142 yatış, 2022 sepsisli

| Model | Eğitim hastanesi | AUROC | Yakalama (24 saatte 1 yanlış alarm) |
|---|---|---|---|
| v2 | A | 0.528 [0.507, 0.546] | 0.106 [0.084, 0.123] |
| gbm | A | 0.528 [0.508, 0.545] | 0.101 [0.083, 0.116] |
| rf | A | 0.511 [0.491, 0.527] | 0.056 [0.037, 0.076] |
| v2 | B | 0.573 [0.548, 0.593] | 0.213 [0.180, 0.243] |
| gbm | B | 0.600 [0.573, 0.621] | 0.213 [0.175, 0.248] |
| rf | B | 0.551 [0.526, 0.571] | 0.131 [0.106, 0.156] |

| Fark | AUROC | Yakalama |
|---|---|---|
| v2 − gbm, A | -0.0001 [-0.0072, +0.0071] | +0.0048 [-0.0053, +0.0143] |
| v2 − rf, A | +0.0176 [+0.0095, +0.0245] | +0.0496 [+0.0336, +0.0645] |
| v2 − gbm, B | -0.0271 [-0.0314, -0.0224] | +0.0000 [-0.0169, +0.0141] |
| v2 − rf, B | +0.0215 [+0.0116, +0.0317] | +0.0825 [+0.0607, +0.1008] |

## Hastane başına (86 hastane, en az 10 sepsisli)

| Model | AUROC ortanca [ÇAA] | Aynı yatış saatinde ortanca [ÇAA] |
|---|---|---|
| v2_A | 0.559 [0.530, 0.590] | 0.700 [0.655, 0.737] |
| gbm_A | 0.554 [0.522, 0.594] | 0.703 [0.666, 0.740] |
| rf_A | 0.534 [0.510, 0.579] | 0.702 [0.668, 0.733] |
| v2_B | 0.589 [0.545, 0.629] | 0.676 [0.639, 0.723] |
| gbm_B | 0.605 [0.571, 0.650] | 0.687 [0.648, 0.725] |
| rf_B | 0.573 [0.537, 0.615] | 0.694 [0.657, 0.725] |

v2 > gbm olan hastane (A'de eğitim): 51/86
v2 > gbm olan hastane (B'de eğitim): 3/86

## Ölçüm sıklığı ile başarım kaybı (Spearman, hastane başına)

Kayıp = kaynak içi test AUROC − hastanedeki AUROC. Uzaklık = 34 değişkenin saatlik ölçülme oranlarının kaynak hastaneden ortalama mutlak farkı.

| Model | Uzaklık – kayıp | Uzaklık – kayıp (aynı yatış saatinde AUROC) | Toplam sıklık – kayıp |
|---|---|---|---|
| v2_A (kaynak içi 0.810) | +0.06 [-0.16, +0.26] | +0.06 [-0.17, +0.28] | +0.11 [-0.10, +0.33] |
| gbm_A (kaynak içi 0.815) | +0.15 [-0.07, +0.36] | +0.15 [-0.08, +0.37] | +0.14 [-0.07, +0.34] |
| rf_A (kaynak içi 0.799) | +0.12 [-0.10, +0.34] | +0.08 [-0.15, +0.30] | +0.21 [-0.01, +0.41] |
| v2_B (kaynak içi 0.831) | +0.19 [-0.04, +0.39] | +0.03 [-0.17, +0.25] | -0.05 [-0.27, +0.19] |
| gbm_B (kaynak içi 0.844) | +0.20 [-0.03, +0.41] | +0.07 [-0.15, +0.27] | -0.03 [-0.26, +0.19] |
| rf_B (kaynak içi 0.838) | +0.37 [+0.17, +0.57] | +0.20 [-0.01, +0.39] | +0.09 [-0.13, +0.31] |

Saatte ölçülen ortalama değişken sayısı: kaynak A 7.0, kaynak B 6.5; eICU hastaneleri ortanca 6.8 [6.4, 7.2]
