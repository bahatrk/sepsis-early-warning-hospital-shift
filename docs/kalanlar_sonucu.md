# Ek 14 sonucu: kalan parçalar ve yatış saatinin etkisi

## PhysioNet → eICU düşüşünün yatış saatiyle ilişkisi

Kaynak içi test (PhysioNet) ile kilitli 15 eICU hastanesi. Aynı yatış saatinde AUROC, yalnızca yatışın aynı saatindeki hastaları karşılaştırır. Son sütun: düşüşün, saat sabitlenince kaybolan payı (betimsel; güven aralığı hesaplanmadı).

| Model | AUROC | Düşüş | Aynı yatış saatinde AUROC | Düşüş | Kaybolan pay |
|---|---|---|---|---|---|
| gbm_A | 0.815 → 0.549 | 0.266 | 0.760 → 0.689 | 0.071 | %73 |
| v2_A | 0.810 → 0.548 | 0.262 | 0.754 → 0.687 | 0.067 | %74 |
| rf_A | 0.799 → 0.527 | 0.272 | 0.748 → 0.683 | 0.065 | %76 |
| gbm_B | 0.844 → 0.614 | 0.230 | 0.796 → 0.685 | 0.111 | %52 |
| v2_B | 0.831 → 0.587 | 0.244 | 0.780 → 0.674 | 0.106 | %57 |
| rf_B | 0.838 → 0.574 | 0.264 | 0.788 → 0.693 | 0.095 | %64 |

## Düzeltilmiş veriyle yinelenen son parçalar

5 tohum; %95 GA hasta gruplu bootstrap (B = 500). Hedef test daha önce açılmıştı; seçim yapılmadı.

### Deep CORAL λ ve hastane bazlı normalizasyon (gru'ya göre, hedef test)

| Yöntem | Yön | Doğrulama AUPRC | AUROC (gru) | AUROC farkı | AUPRC farkı |
|---|---|---|---|---|---|
| CORAL λ = 1 (var olan) | A->B | 0.0976 | 0.801 (0.773) | +0.029 [+0.019, +0.037] | +0.012 [+0.007, +0.017] |
| CORAL λ = 10 | A->B | 0.0959 | 0.799 (0.773) | +0.026 [+0.017, +0.035] | +0.011 [+0.005, +0.017] |
| CORAL λ = 100 | A->B | 0.0953 | 0.789 (0.773) | +0.017 [+0.010, +0.022] | +0.014 [+0.008, +0.020] |
| CORAL λ = 1000 | A->B | 0.0956 | 0.793 (0.773) | +0.021 [+0.014, +0.028] | +0.013 [+0.007, +0.019] |
| Hastane bazlı normalizasyon | A->B | – | 0.772 (0.773) | -0.000 [-0.002, +0.001] | +0.000 [-0.001, +0.002] |
| *Doğrulamanın seçtiği λ* | A->B | CORAL λ = 1 (var olan) | | | |
| CORAL λ = 1 (var olan) | B->A | 0.1249 | 0.743 (0.742) | +0.001 [+0.000, +0.002] | +0.001 [+0.001, +0.002] |
| CORAL λ = 10 | B->A | 0.1248 | 0.742 (0.742) | -0.001 [-0.002, +0.000] | +0.001 [+0.000, +0.002] |
| CORAL λ = 100 | B->A | 0.1264 | 0.737 (0.742) | -0.006 [-0.008, -0.003] | -0.004 [-0.006, -0.002] |
| CORAL λ = 1000 | B->A | 0.1285 | 0.731 (0.742) | -0.012 [-0.015, -0.009] | -0.012 [-0.016, -0.010] |
| Hastane bazlı normalizasyon | B->A | – | 0.741 (0.742) | -0.001 [-0.003, +0.000] | -0.001 [-0.002, -0.000] |
| *Doğrulamanın seçtiği λ* | B->A | CORAL λ = 1000 | | | |

### EM ile hedef sepsis oranı kestirimi (saat düzeyi, %)

| Model | Yön | EM kestirimi (tohumlar) | Gerçek |
|---|---|---|---|
| gbm | A->B | 0.00, 0.00, 0.00, 0.00, 0.00 | 1.41 |
| gbm | B->A | 29.66, 41.72, 43.29, 34.37, 43.08 | 2.17 |
| gbm_davranissiz | A->B | 0.00, 0.00, 0.00, 0.00, 0.00 | 1.41 |
| gbm_davranissiz | B->A | 26.93, 27.02, 25.89, 25.58, 25.47 | 2.17 |
| gru | A->B | 0.00, 0.00, 0.00, 0.00, 0.00 | 1.41 |
| gru | B->A | 5.14, 12.08, 6.59, 16.86, 5.96 | 2.17 |

### PhysioNet'te aynı yatış saatinde AUROC

| Model | Yön | Kaynak içi test | Aynı saatte | Hedef test | Aynı saatte |
|---|---|---|---|---|---|
| gbm_davranissiz | A->B | 0.810 | 0.754 | 0.809 | 0.742 |
| gbm_davranissiz | B->A | 0.831 | 0.780 | 0.761 | 0.660 |
| gbm | A->B | 0.815 | 0.760 | 0.815 | 0.746 |
| gbm | B->A | 0.844 | 0.796 | 0.763 | 0.669 |
| rf | A->B | 0.799 | 0.748 | 0.812 | 0.742 |
| rf | B->A | 0.838 | 0.788 | 0.765 | 0.662 |

## Hedef test, 15 model (PhysioNet, 5 tohum)

| Model | Yön | Küme | AUROC | AUPRC | AUPRC / oran |
|---|---|---|---|---|---|
| gbm (n=5) | A->B | hedef_test | 0.815 ± 0.001 | 0.072 ± 0.003 | 5.1 |
| gbm (n=5) | B->A | hedef_test | 0.763 ± 0.004 | 0.083 ± 0.003 | 3.8 |
| gbm_davranissiz (n=5) | A->B | hedef_test | 0.809 ± 0.001 | 0.091 ± 0.002 | 6.4 |
| gbm_davranissiz (n=5) | B->A | hedef_test | 0.761 ± 0.003 | 0.085 ± 0.003 | 3.9 |
| gbm_duzeltilmis (n=5) | A->B | hedef_test | 0.791 ± 0.008 | 0.088 ± 0.003 | 6.2 |
| gbm_duzeltilmis (n=5) | B->A | hedef_test | 0.738 ± 0.006 | 0.065 ± 0.006 | 3.0 |
| gbm_davranissiz_iw (n=5) | A->B | hedef_test | 0.761 ± 0.003 | 0.066 ± 0.003 | 4.7 |
| gbm_davranissiz_iw (n=5) | B->A | hedef_test | 0.741 ± 0.004 | 0.077 ± 0.006 | 3.6 |
| rf (n=5) | A->B | hedef_test | 0.812 ± 0.002 | 0.059 ± 0.001 | 4.2 |
| rf (n=5) | B->A | hedef_test | 0.765 ± 0.003 | 0.090 ± 0.002 | 4.2 |
| et (n=5) | A->B | hedef_test | 0.810 ± 0.001 | 0.064 ± 0.002 | 4.5 |
| et (n=5) | B->A | hedef_test | 0.731 ± 0.003 | 0.073 ± 0.002 | 3.4 |
| mlp (n=5) | A->B | hedef_test | 0.744 ± 0.013 | 0.065 ± 0.005 | 4.6 |
| mlp (n=5) | B->A | hedef_test | 0.677 ± 0.022 | 0.050 ± 0.007 | 2.3 |
| lr (n=5) | A->B | hedef_test | 0.764 ± 0.000 | 0.077 ± 0.000 | 5.4 |
| lr (n=5) | B->A | hedef_test | 0.731 ± 0.000 | 0.067 ± 0.000 | 3.1 |
| gru (n=5) | A->B | hedef_test | 0.773 ± 0.012 | 0.075 ± 0.007 | 5.3 |
| gru (n=5) | B->A | hedef_test | 0.742 ± 0.007 | 0.078 ± 0.002 | 3.6 |
| gru_ozelliksiz (n=5) | A->B | hedef_test | 0.766 ± 0.010 | 0.066 ± 0.003 | 4.7 |
| gru_ozelliksiz (n=5) | B->A | hedef_test | 0.738 ± 0.003 | 0.079 ± 0.003 | 3.6 |
| gru_maskdrop (n=5) | A->B | hedef_test | 0.778 ± 0.020 | 0.078 ± 0.006 | 5.5 |
| gru_maskdrop (n=5) | B->A | hedef_test | 0.754 ± 0.010 | 0.082 ± 0.003 | 3.8 |
| gru_coral (n=5) | A->B | hedef_test | 0.801 ± 0.012 | 0.086 ± 0.004 | 6.1 |
| gru_coral (n=5) | B->A | hedef_test | 0.743 ± 0.009 | 0.079 ± 0.003 | 3.6 |
| grud (n=5) | A->B | hedef_test | 0.771 ± 0.011 | 0.072 ± 0.004 | 5.1 |
| grud (n=5) | B->A | hedef_test | 0.747 ± 0.004 | 0.076 ± 0.005 | 3.5 |
| grud_decaysiz (n=5) | A->B | hedef_test | 0.778 ± 0.003 | 0.074 ± 0.003 | 5.3 |
| grud_decaysiz (n=5) | B->A | hedef_test | 0.741 ± 0.006 | 0.072 ± 0.004 | 3.3 |
| dikkat (n=5) | A->B | hedef_test | 0.775 ± 0.010 | 0.065 ± 0.008 | 4.6 |
| dikkat (n=5) | B->A | hedef_test | 0.762 ± 0.006 | 0.078 ± 0.004 | 3.6 |
