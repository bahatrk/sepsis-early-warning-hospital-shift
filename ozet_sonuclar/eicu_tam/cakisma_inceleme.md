# Tam eICU çakışma incelemesi ve duyarlılık analizi (sonradan)

eICU yatış numaraları yazılmamıştır. PhysioNet bölmesi: splits/bolme.csv (donmuş, 120bf16).

| Çift | PhysioNet kaydı | PhysioNet saat (hayati ölçülen) | PhysioNet bölmesi | PhysioNet sepsis | eICU kümesi | eICU hastane | eICU saat | eICU sepsis | Ortak 6 sa pencere | Birebir aynı |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | test | 141 | 9 | 0 | 0 | True |
| 2 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | test | 188 | 9 | 0 | 0 | True |
| 3 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | test | 267 | 9 | 0 | 0 | True |
| 4 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | test | 357 | 9 | 0 | 0 | True |
| 5 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | test | 419 | 9 | 0 | 0 | True |
| 6 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | test | 419 | 9 | 0 | 0 | True |
| 7 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | test | 438 | 9 | 0 | 0 | True |
| 8 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | adaptasyon | 438 | 9 | 0 | 0 | True |
| 9 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | test | 433 | 9 | 0 | 0 | True |
| 10 | A_p016238 | 9 (0) | A->B: kaynak_ici_test; B->A: hedef_test | 0 | test | 434 | 9 | 0 | 0 | True |
| 11 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | test | 142 | 10 | 0 | 0 | True |
| 12 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | test | 188 | 10 | 0 | 0 | True |
| 13 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | test | 188 | 10 | 0 | 0 | True |
| 14 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | adaptasyon | 188 | 10 | 0 | 0 | True |
| 15 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | test | 188 | 10 | 0 | 0 | True |
| 16 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | test | 283 | 10 | 0 | 0 | True |
| 17 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | test | 398 | 10 | 0 | 0 | True |
| 18 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | adaptasyon | 407 | 10 | 0 | 0 | True |
| 19 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | test | 419 | 10 | 0 | 0 | True |
| 20 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | adaptasyon | 420 | 10 | 0 | 0 | True |
| 21 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | adaptasyon | 434 | 10 | 0 | 0 | True |
| 22 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | test | 428 | 10 | 0 | 0 | True |
| 23 | B_p108590 | 10 (0) | A->B: hedef_test; B->A: dogrulama | 0 | adaptasyon | 458 | 10 | 0 | 0 | True |
| 24 | B_p111370 | 45 (41) | A->B: hedef_test; B->A: egitim | 0 | test | 198 | 51 | 0 | 1 | False |
| 25 | B_p117330 | 32 (27) | A->B: hedef_test; B->A: egitim | 0 | test | 197 | 33 | 0 | 1 | False |

## Duyarlılık: çakışan eICU yatışları çıkarıldığında (nokta tahminleri)

| Yön | Kol | Tümü: AUROC / AUPRC veya fayda / zamanında yakalama / özgüllük / alarm oranı | Çıkarıldı |
|---|---|---|---|
| A_B | v2|dogrulama | -4.808 / 0.181 / 0.780 / %19.9 (n=99456, sepsisli 764) | -4.808 / 0.181 / 0.780 / %19.9 (n=99437, sepsisli 764) |
| A_B | gbm|dogrulama | -5.370 / 0.178 / 0.740 / %22.0 (n=99456, sepsisli 764) | -5.370 / 0.178 / 0.740 / %22.0 (n=99437, sepsisli 764) |
| A_B | v2|uyarlanmis | -1.132 / 0.089 / 0.905 / %4.8 (n=99456, sepsisli 764) | -1.132 / 0.089 / 0.905 / %4.8 (n=99437, sepsisli 764) |
| A_B | v2|butce_0.02 | -0.439 / 0.048 / 0.944 / %1.9 (n=99456, sepsisli 764) | -0.439 / 0.048 / 0.944 / %1.9 (n=99437, sepsisli 764) |
| A_B | gbm|butce_0.02 | -0.456 / 0.051 / 0.929 / %2.0 (n=99456, sepsisli 764) | -0.456 / 0.051 / 0.929 / %2.0 (n=99437, sepsisli 764) |
| A_B | v2|butce_0.05 | -1.132 / 0.089 / 0.905 / %4.8 (n=99456, sepsisli 764) | -1.132 / 0.089 / 0.905 / %4.8 (n=99437, sepsisli 764) |
| A_B | gbm|butce_0.05 | -1.177 / 0.082 / 0.881 / %4.9 (n=99456, sepsisli 764) | -1.177 / 0.082 / 0.881 / %4.9 (n=99437, sepsisli 764) |
| A_B | v2|butce_0.1 | -2.322 / 0.130 / 0.857 / %9.7 (n=99456, sepsisli 764) | -2.322 / 0.130 / 0.857 / %9.7 (n=99437, sepsisli 764) |
| A_B | gbm|butce_0.1 | -2.378 / 0.122 / 0.829 / %9.9 (n=99456, sepsisli 764) | -2.378 / 0.122 / 0.829 / %9.9 (n=99437, sepsisli 764) |
| A_B | v2|AUC | 0.7305 / 0.0329 | 0.7305 / 0.0329 |
| A_B | gbm|AUC | 0.7130 / 0.0298 | 0.7130 / 0.0298 |
| B_A | v2|dogrulama | -3.906 / 0.435 / 0.724 / %16.7 (n=99456, sepsisli 764) | -3.906 / 0.435 / 0.724 / %16.7 (n=99437, sepsisli 764) |
| B_A | gbm|dogrulama | -3.535 / 0.445 / 0.731 / %15.2 (n=99456, sepsisli 764) | -3.535 / 0.445 / 0.731 / %15.2 (n=99437, sepsisli 764) |
| B_A | v2|uyarlanmis | -1.102 / 0.219 / 0.864 / %4.9 (n=99456, sepsisli 764) | -1.102 / 0.219 / 0.864 / %4.9 (n=99437, sepsisli 764) |
| B_A | v2|butce_0.02 | -0.420 / 0.127 / 0.919 / %1.9 (n=99456, sepsisli 764) | -0.420 / 0.127 / 0.919 / %1.9 (n=99437, sepsisli 764) |
| B_A | gbm|butce_0.02 | -0.437 / 0.105 / 0.926 / %2.0 (n=99456, sepsisli 764) | -0.437 / 0.105 / 0.926 / %2.0 (n=99437, sepsisli 764) |
| B_A | v2|butce_0.05 | -1.102 / 0.219 / 0.864 / %4.9 (n=99456, sepsisli 764) | -1.102 / 0.219 / 0.864 / %4.9 (n=99437, sepsisli 764) |
| B_A | gbm|butce_0.05 | -1.130 / 0.204 / 0.872 / %4.9 (n=99456, sepsisli 764) | -1.130 / 0.204 / 0.872 / %4.9 (n=99437, sepsisli 764) |
| B_A | v2|butce_0.1 | -2.289 / 0.327 / 0.794 / %9.9 (n=99456, sepsisli 764) | -2.288 / 0.327 / 0.794 / %9.9 (n=99437, sepsisli 764) |
| B_A | gbm|butce_0.1 | -2.304 / 0.332 / 0.800 / %9.9 (n=99456, sepsisli 764) | -2.304 / 0.332 / 0.800 / %9.9 (n=99437, sepsisli 764) |
| B_A | v2|AUC | 0.7275 / 0.0331 | 0.7275 / 0.0331 |
| B_A | gbm|AUC | 0.7191 / 0.0312 | 0.7190 / 0.0312 |