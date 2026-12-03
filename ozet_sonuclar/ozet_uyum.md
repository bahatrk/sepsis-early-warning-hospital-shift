# Birim uyumu öncesi / sonrası: hedef test (5 tohum ortalaması)

Aynı bölme, aynı model ayarları, aynı 5 tohum; tek fark `preprocess.birim_uyumu: true` (src/sepsis/data/uyum.py). Eski değerler: ozet_gbm.md, ozet_gru.md, ozet_gru_digerleri_grud.md, ozet_ek_baselineler_lr_rf_et_iw.md. Yeni değerler: results_uyum/modeller/ozet.md (ozet_uyum_tam.md).

| Model | Yön | AUROC önce | AUROC sonra | Fark | AUPRC önce | AUPRC sonra | Fark |
|---|---|---|---|---|---|---|---|
| gbm | A->B | 0.814 | 0.815 | +0.001 | 0.071 | 0.072 | +0.001 |
| gbm | B->A | 0.759 | 0.763 | +0.004 | 0.077 | 0.083 | +0.006 |
| gbm_davranissiz | A->B | 0.809 | 0.809 | +0.000 | 0.092 | 0.091 | -0.001 |
| gbm_davranissiz | B->A | 0.759 | 0.761 | +0.002 | 0.087 | 0.085 | -0.002 |
| gru | A->B | 0.763 | 0.773 | +0.010 | 0.073 | 0.075 | +0.002 |
| gru | B->A | 0.739 | 0.742 | +0.003 | 0.076 | 0.078 | +0.002 |
| grud | A->B | 0.773 | 0.771 | -0.002 | 0.071 | 0.072 | +0.001 |
| grud | B->A | 0.745 | 0.747 | +0.002 | 0.075 | 0.076 | +0.001 |
| lr | A->B | 0.754 | 0.764 | +0.010 | 0.074 | 0.077 | +0.003 |
| lr | B->A | 0.732 | 0.731 | -0.001 | 0.069 | 0.067 | -0.002 |

Ölçüm davranışı bulgusu (gbm_davranissiz − gbm, hedef test AUPRC):

| Yön | Önce | Sonra |
|---|---|---|
| A->B | +0.021 | +0.019 |
| B->A | +0.010 | +0.002 |

Aşırı öğrenme ölçütü (eğitim − doğrulama AUPRC ≤ 0,05): uyumlu koşularda 50/50 çalıştırmada sağlandı (ozet_uyum_tam.md).
