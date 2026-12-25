::: {custom-style="Baslik"}
Early Warning of Sepsis in the Intensive Care Unit under Cross-Hospital Distribution Shift: Unlabeled Target-Hospital Adaptation and the Role of Measurement Habits
:::

::: {custom-style="Yazar"}
Baha Türk¹, Mete Yağanoğlu¹
:::

::: {custom-style="Kurum"}
¹ Department of Computer Engineering, Faculty of Engineering, Atatürk University, Erzurum, Türkiye
:::

**Abstract** Sepsis early-warning models in the intensive care unit often perform well in the hospital where they were developed but lose substantial performance in another hospital. In this study, the source of this shift was examined on the two hospital systems (A and B) of the PhysioNet/CinC 2019 data in both directions (A→B and B→A) under a frozen, patient-level and leakage-free protocol. The differences that separate the two hospitals almost perfectly (domain-classifier AUROC 0.999) were audited at the variable level: a genuine unit mix-up in calcium and differences in recording resolution and truncation limits in several variables were found and corrected. After correction, no single variable's value separates the hospitals better than 0.70, and the remaining separation comes from measurement habits (0.870 from the measurement mask alone). As the practical counterpart of this finding, the proposed model v2 combines a LightGBM model without the features that encode measurement habits with unit harmonization and alarm-threshold adaptation using the unlabeled data of the target hospital. With patient-level bootstrap (5 seeds, 95% confidence intervals), v2 improved the target AUPRC by +0.019 [+0.009, +0.032] and the challenge utility score by +0.121 [+0.102, +0.139] over the strongest baseline in the A→B direction. In the B→A direction the initial comparison showed a 0.070 lower utility; however, the baseline's threshold selected on validation raises alarms in 10.7% of target hours. When the two models were compared at the same alarm budget in the target (2%, 5%, 10%), v2 did not fall significantly behind in utility at any budget; it increased utility by +0.009 and +0.028 at the 5% and 10% budgets in the B→A direction and by +0.061 and +0.024 at the 2% and 5% budgets in the A→B direction. Unlabeled threshold adaptation brought the target alarm rate to the budget, whereas the source validation threshold alarmed below the budget in the A→B direction and above it in the B→A direction. Thirteen models were compared on corrected data; on source validation gbm was the strongest baseline in both directions, and in the B→A direction random forest did slightly better than gbm on the target test. In the final external test without retraining (full eICU-CRD, 208 hospitals, 99,456 test stays, 764 septic), AUROC was 0.730 [0.719, 0.743] for v2 trained on A and 0.728 [0.715, 0.740] for v2 trained on B, and v2 outperformed gbm in both directions by a small but significant margin (+0.018 and +0.008). The source validation thresholds raised alarms in 15–22% of hours in eICU instead of 5%. In the equal-budget comparison, written into the code before the full eICU test, v2 was significantly ahead in utility in five of six conditions and on par in one; this difference, however, comes mostly from fewer false alarms, and timely detection is significantly higher in only one condition. Because the septic-stay rate in eICU is low (0.8%), the utility score is negative at every threshold. The PhysioNet test results were seen during development; the full eICU test was run once without changing the code, model or threshold rule.

**Keywords** sepsis; early warning; distribution shift; intensive care; cross-hospital generalization; missing data; measurement habits; alarm budget; unsupervised domain adaptation; PhysioNet/CinC 2019

# 1 Introduction

Sepsis is defined in the Third International Consensus Definitions (Sepsis-3) as life-threatening organ dysfunction caused by a dysregulated host response to infection; in clinical practice, organ dysfunction is identified by an increase of 2 points or more in the SOFA score (Singer et al., 2016). According to the Global Burden of Disease study, an estimated 48.9 million sepsis cases and 11.0 million sepsis-related deaths were recorded worldwide in 2017, corresponding to 19.7% of all deaths (Rudd et al., 2020). Delays in treatment are also associated with outcome: in a study conducted under mandated sepsis care in New York State, each hour of delay in completing the 3-hour treatment bundle was associated with 1.04-fold higher odds of in-hospital death (95% CI 1.03–1.06) (Seymour et al., 2017). Automatic warning of sepsis in intensive care unit (ICU) patients before clinical signs become apparent is therefore an important research topic.

For this purpose, the PhysioNet/Computing in Cardiology (CinC) 2019 Challenge released hourly data of ICU patients. The public training data consist of 40,336 patients from sets A and B; the hidden test data (24,819 patients) come from sets A, B and C (Reyna et al., 2019, 2020). A total of 104 teams took part and the highest final utility score was 0.360; the organizers noted that algorithms that performed well in one hospital could perform poorly in another and that cross-hospital generalizability was difficult (Reyna et al., 2020). The same problem is observed in real clinical use: in the external validation of a widely implemented proprietary sepsis model at a single academic medical center, AUROC was 0.63 and sensitivity 33% over 38,455 hospitalizations, and 67% of the sepsis hospitalizations were not flagged by the model (Wong et al., 2021).

Hospitals may differ in patient case mix, measurement habits and sepsis prevalence. In machine learning this situation is called distribution (dataset) shift; the failure of models developed in one health system to predict correctly in another is a result of such shifts, which are very common when moving from one system to another (Subbaswamy & Saria, 2020). Domain adaptation theory shows that the error in the target domain depends on the error in the source domain and on the distance between the two domains (Ben-David et al., 2010). Shift is also present in the A and B sets used in this study: the proportion of septic patients is 8.80% in set A (1,790 of 20,336 patients) and 5.71% in set B (1,142 of 20,000 patients); the proportion of sepsis-labelled hours is 2.17% and 1.41%, respectively.

Reporting cross-hospital performance correctly raises additional difficulties. First, AUPRC depends directly on the positive-class rate; comparing AUPRC values in two hospitals with different sepsis prevalence can be misleading. The positive rate should therefore be reported alongside, and AUPRC read relative to it. Second, if data are not split at the patient level or preprocessing statistics include test data, leakage occurs; in some of the challenge studies we reviewed, it is not stated whether the split was at the patient level (Table 2). Third, the number of alarms that can be raised in clinical practice is limited; evaluation under a fixed alarm rate (Jin & Lee, 2026) and reporting of the early-warning time (Moor et al., 2023) are therefore more informative than AUROC alone.

The review of related work (Section 2) shows three points. First, studies evaluating in both the A→B and B→A directions exist (Fu et al., 2019; Jin & Lee, 2026); two-directional evaluation alone is therefore not a novelty. Second, among the limited number of studies we screened, none adapts the threshold or calibration with the unlabeled data of the target hospital and reports the result under a fixed alarm budget. Third, the contribution of missingness indicators varies with the data: when A and B are merged on PhysioNet, the ablated contribution to AUROC is only 0.005 (Shahnawaj et al., 2026), whereas it is 0.037 in the MIMIC-IV stage (Jin & Lee, 2026); it has also been noted that the presence and delay of measurements should be modelled explicitly (Che et al., 2018; Jin & Lee, 2026).

The aim of this study is to establish a reproducible and leakage-free evaluation protocol for sepsis early warning under cross-hospital distribution shift on the PhysioNet/CinC 2019 A and B sets, to audit the source of the shift, and to develop a model built on that source. The contributions can be summarized as one main finding and its practical counterpart:

-   **Main finding:** The differences separating the two hospitals were audited at the variable level. A genuine unit mix-up was found only in calcium; recording-resolution and truncation differences were corrected with rules that learn no parameters from data. After correction, the remaining separation was shown to come not from the values of the variables but from measurement habits (which measurements are taken and how often), and the features encoding these habits were shown not to transfer across hospitals.

-   **Practical counterpart of the finding (v2):** Because the first version of our model (the missingness-aware GRU-D) could not be distinguished from the baseline GRU in the target hospital, a second version (v2) is proposed that combines LightGBM without the columns encoding measurement habits, unit harmonization and alarm-threshold adaptation with the unlabeled data of the target; an ablation turns each component off one at a time.

-   **Alarm-budget-aware evaluation:** A fixed threshold selected in the source hospital is shown not to preserve the alarm rate in the target, and the utility score is shown to be misleading when compared at different alarm rates; the models are additionally compared at equal alarm budgets of 2%, 5% and 10%.

-   **Independent external validation:** The models were tested without retraining on the multi-center eICU-CRD (208 hospitals). Variable mapping, unit audit and a Sepsis-3-based label were produced with scripts; the code was fixed on the openly licensed Demo version and then run once on the full data. The measurement-habit finding, the threshold drift and v2's advantage at equal budgets were also observed in this third data source.

-   **Leakage-free protocol:** A patient-level, stratified and frozen split is used, together with a check run before every training that verifies that no patient is shared between sets; preprocessing parameters are learned from training data only. Thirteen models and adaptation arms were compared in the A→B and B→A directions, each with 5 seeds and under the same overfitting criterion (training − validation AUPRC ≤ 0.05). In addition to hour-level metrics, the challenge utility score, patient-level timely detection and specificity, false alarms per 24 hours, patient-level bootstrap confidence intervals and McNemar tests are reported.

-   **Transparency:** It is stated explicitly that the test set was seen during development and that the measurement-behavior finding was emphasized afterwards, and the dates and repository versions of the test lock are given (Section 3.9).

The rest of the paper is organized as follows. Section 2 reviews related work. Section 3 presents materials and methods, Section 4 the results, Section 5 the discussion and limitations, and Section 6 the conclusions and future work.



# 2 Related Work

This section reviews studies that use the PhysioNet/CinC 2019 data or address cross-hospital generalization in sepsis early warning. The studies are grouped into challenge participants (2.1), cross-hospital and external validation (2.2), recent deep models (2.3), and missing data, distribution shift and domain adaptation (2.4). A summary is given in Table 1. Because the studies use different data splits and metrics, the values in the table are not directly comparable with one another.

**Table 1.** Summary of sepsis early-warning studies.

| Study | Method | Data and evaluation | Performance |
|:--|:--|:--|:--|
| Firoozabadi and Babaeizadeh (2019) | Ensemble of bagged decision trees (15 features) | PhysioNet 2019; trained on A, validated on B | Utility (A/B/C): 0.335 / 0.268 / −0.226; hidden test: 0.24 (rank 39) |
| Fu et al. (2019) | LightGBM + XGBoost + random forest | PhysioNet 2019; A→B, B→A, mixed A+B | AUROC: 0.744 (A→B), 0.602 (B→A), 0.792 (mixed); hidden-test utility: 0.087 |
| Pou-Prom et al. (2019) | Random forest + 2 CNNs, stacked with logistic regression | A+B merged, 80%/20% | Validation AUROC 0.809; hidden-test utility: 0.266 (31/79) |
| Abromavičius and Serackis (2019) | Gentle AdaBoost (three models by ICU length of stay) | PhysioNet 2019; split not stated | Hidden-test utility: 0.014 (rank 66); AUROC not reported |
| Moor et al. (2023) | Self-attention deep model (+ GRU, LightGBM, LASSO) | 5 ICU databases, about 156k ICU stays; internal and external validation | AUROC 0.847 (internal), 0.761 (external); early warning 3.71 → 1.75 h\* |
| Jin and Lee (2026) | LSTM, Transformer; local, FedAvg, FedProx | PhysioNet 2019 A and B; patient-level split; A↔B | LSTM (6 h): trained on A: A test 0.769, B test 0.715; trained on B: B test 0.810, A test 0.712 (AUROC) |
| Shahnawaj et al. (2026) | Temporal Transformer encoder, Platt calibration | A+B merged, patient-level 70%/15%/15% | Test AUROC 0.826, AUPRC 0.169 (BiLSTM 0.786 / 0.110; XGBoost 0.773 / 0.128) |
| Wong et al. (2021) | Proprietary sepsis model (external validation) | Single center, 38,455 hospitalizations | AUROC 0.63; sensitivity 33%; 67% of sepsis hospitalizations not flagged |

\* Values from the preprint version.

## 2.1 Challenge Participants

Firoozabadi and Babaeizadeh (2019) proposed an ensemble of bagged decision trees using 15 features and a 1:37 misclassification cost for the sepsis class. The model was trained on set A and validated on set B. The utility score was 0.335, 0.268 and −0.226 on sets A, B and C, respectively, and 0.24 (rank 39) on the hidden test set. The low score on set C was attributed to not taking the relationship with previous samples into account.

Fu et al. (2019) used a weighted ensemble of LightGBM, XGBoost and random forest. In offline evaluation, AUROC was 0.744 in the A→B direction, 0.602 in the B→A direction and 0.792 in the mixed A+B experiment; the marked drop in B→A shows that the two directions are not symmetric. The hidden-test utility score was 0.087 (75/105), and the lower online than offline performance was attributed to overfitting.

Pou-Prom et al. (2019) combined a random forest and two single-layer CNNs over 24-hour sliding windows with logistic regression. A and B were merged and split 80%/20%; whether the split was at the patient level is not stated. On the merged validation set, AUROC was 0.809 and AUPRC 0.089; on the hidden test, AUROC was 0.790, 0.807 and 0.764 for A, B and C, whereas the utility score was −0.318 on set C. This shows that AUROC can remain relatively stable across hospitals while a timing-sensitive score degrades markedly on set C.

Abromavičius and Serackis (2019) used three separate Gentle AdaBoost decision-tree ensembles according to ICU length of stay. The utility score was 0.014 (rank 66) on the full official test set and −0.078 on set C. AUROC was not reported and the training-test split was not described.

## 2.2 Cross-Hospital and External Validation

Moor et al. (2023) developed a self-attention-based deep model with data compiled from five ICU databases (about 156,000 ICU stays) and compared it with GRU, LightGBM, LASSO logistic regression and clinical scores. Only set B (Emory) of the challenge data was used. AUROC was 0.847 in internal and 0.761 in external validation. At a fixed sensitivity of 80%, the early-warning time fell from 3.71 to 1.75 hours; that is, in external validation the early-warning time deteriorated more than precision. The numbers are taken from the preprint version.

Wong et al. (2021) externally validated a widely implemented proprietary sepsis model at a single academic medical center (38,455 hospitalizations). AUROC was 0.63 and sensitivity 33%; 67% of sepsis hospitalizations were not flagged, and alerts were generated in 18% of all hospitalizations. This study is a clinical example showing that the performance reported by the developer may not be preserved in another hospital. In the external validation of a newer version of the same model in the emergency department, it was reported that in two thirds of cases the two model versions alerted the clinical team when the patient was already receiving sepsis treatment (Currey & Tarabichi, 2025).

Rockenschaub et al. (2023) examined deep-learning-based early-warning models in four ICU data sources. Model performance sometimes dropped by up to 0.200 in new hospitals; training on more than one data source mitigated this drop, whereas dedicated methods aimed at improving generalizability did not improve performance markedly.

Jin and Lee (2026) compared LSTM and Transformer models on the PhysioNet/CinC 2019 A and B sets under local training, FedAvg and FedProx. Data were split at the patient level within each hospital, ICULOS was removed, and the threshold was selected on the validation set and frozen. Evaluation was in the A→B and B→A directions. At a 6-hour horizon, the LSTM trained on set A had an AUROC of 0.769 on the A test and 0.715 on the B test; the LSTM trained on set B had 0.810 on the B test and 0.712 on the A test. Detection rate and early-warning time under a fixed alarm rate (5%) were reported only in the MIMIC-IV stage; AUROC and AUPRC were given in the PhysioNet stage. The authors noted that the second stage is not a true multi-center validation, that labels may be noisy, and that the presence and delay of measurements should be modelled explicitly. In the MIMIC-IV stage, adding binary missingness indicators increased AUROC by 0.037 and AUPRC by 0.014. Federated training uses the labelled data of both hospitals; it does not involve adaptation with only the unlabeled data of the target hospital.

## 2.3 Recent Deep Models

Shahnawaj et al. (2026) merged sets A and B, split them 70%/15%/15% at the patient level, and trained a temporal Transformer encoder with a 12-hour window and 92 features (including missingness indicators). On the test set, AUROC was 0.8264 and AUPRC 0.1686; 0.7859 / 0.1098 for BiLSTM-attention and 0.7731 / 0.1278 for XGBoost. Platt calibration reduced the expected calibration error (ECE) from 0.3154 to 0.0017; it is known that the calibration of modern neural networks needs to be addressed separately (C. Guo et al., 2017). The median warning time in true-positive septic patients was reported as 46.5 hours. In the ablation, removing missingness indicators reduced AUROC by only 0.005. Because A and B were merged, there is no cross-hospital evaluation; ICULOS is an input, and a warning threshold and the warning time under an alarm budget are not defined.

## 2.4 Missing Data, Distribution Shift and Domain Adaptation

In clinical time series, measurements are taken at irregular intervals and missing values are not random. Lipton et al. (2016) showed that AUC and F1 improve when RNNs model missing data directly using binary missingness indicators, and that in models trained on missingness patterns alone, which tests were ordered carries as much predictive power for some diseases as the test results themselves. Che et al. (2018) carried this idea further with the GRU-D model, proposing a mechanism that decays missing inputs between the last observed value and the population mean depending on the elapsed time. Hypothesis H1 of this study builds on these two works.

Reviews of dataset shift in health care show that the problem is far from solved. L. L. Guo et al. (2021) reported in their systematic review on temporal shift that shift was mostly measured as degradation in calibration or discrimination, that calibration degradation was more common, and that mitigation strategies, although successful in preserving calibration, were not equally successful in preserving discrimination. dos Santos Silva et al. (2025), in a recent review of 32 studies, stated that none of the proposed approaches proved generally valid across use cases. L. L. Guo et al. (2022) found that domain generalization and unsupervised domain adaptation methods did not provide a meaningful improvement over standard training under temporal shift.

In unsupervised domain adaptation for time series, Purushotham et al. (2017) proposed VRADA, built on a variational recurrent neural network and trained adversarially to capture temporal relationships that are invariant across domains. Sun and Saenko (2016) developed Deep CORAL, which aligns the covariances of the hidden representations of the source and target domains. For prior-probability (sepsis prevalence) shift, Saerens et al. (2002) proposed a method that estimates the class proportion from the unlabeled data of the target domain with the EM algorithm and corrects the classifier outputs. Ragab et al. (2023), in the AdaTime study comparing time-series domain adaptation methods, stressed that using target labels for hyperparameter selection violates the unsupervised adaptation assumption; in this study model selection was therefore done using only data from the source hospital.

## 2.5 Assessment

Table 2 summarizes the reviewed challenge and deep-model studies along the dimensions this study focuses on. It is based on the information reported in the papers; "Not stated" means that the information is not present in the paper.

**Table 2.** Comparison of the studies along cross-hospital evaluation dimensions.

| Study | Patient-level split | Cross-hospital (A↔B) | Unlabeled target adaptation | Early-warning time under an alarm budget |
|:--|:--|:--|:--|:--|
| Firoozabadi and Babaeizadeh (2019) | Not stated | Trained on A, validated on B | None | None |
| Fu et al. (2019) | Not stated | A→B and B→A | None | None |
| Pou-Prom et al. (2019) | Not stated | None (A+B merged) | None | None |
| Abromavičius and Serackis (2019) | Not stated | Not stated | None | None |
| Moor et al. (2023) | — | External validation (5 databases) | None | Time at fixed 80% sensitivity |
| Jin and Lee (2026) | Yes | A→B and B→A | None (federated, labelled) | Only in the MIMIC-IV stage |
| Shahnawaj et al. (2026) | Yes (random) | None (A+B merged) | None | Not defined |
| This study | Yes (stratified, frozen) | A→B and B→A | Threshold, calibration, normalization, CORAL, importance weighting | At a 5% alarm budget, hour and patient level; utility score, early-warning time |

—: could not be verified from the paper.

The table shows that patient-level splitting and A↔B evaluation are present in a few studies (Fu et al., 2019; Jin & Lee, 2026); however, threshold or calibration adaptation with the unlabeled data of the target hospital and evaluation under a fixed alarm budget have not been addressed together for the PhysioNet 2019 A/B shift in the studies we screened. This study targets that gap.



# 3 Materials and Methods

## 3.1 Data and Split

The two hospital systems of the PhysioNet/CinC 2019 data were used: A (20,336 patients) and B (20,000 patients), about 1.55 million hourly records in total (Reyna et al., 2020). In each experiment the model was trained in one hospital (source) and tested in the other (target); the two directions are A→B and B→A. The split was made at the patient level and stratified, generated once and frozen. The sets are given in Table 3. Labels are hourly; the hourly sepsis rate is 2.15% in source A, 1.41% in target B and 2.17% in target A (B→A).

**Table 3.** Data sets (patient counts for the A→B direction).

| Set | Hospital | Share | Patients (A→B) | Use |
|:--|:--|:--|--:|:--|
| Training | Source | 70% | 14,235 | Model training |
| Validation | Source | 15% | 3,050 | Early stopping, hyperparameter selection, alarm threshold |
| In-source test | Source | 15% | 3,051 | Same-hospital performance (reporting only) |
| Adaptation | Target | 30% | 6,000 | Unlabeled adaptation; labels are never read |
| Target test | Target | 70% | 14,000 | Cross-hospital performance (reporting only) |

A cross-set overlap check runs at the start of every training run and stops the run if any patient is shared. The number of shared patients is 0 for every pair of sets (Table 14).

## 3.2 Unit and Scale Audit

Because a domain classifier trained to distinguish the source from the unlabeled target data separated the two hospitals with an AUROC of 0.999, we audited whether this separation came from a data error (a unit or scale difference). The audit used only 4,000 A and 4,000 B patients that are not in any test set in either direction, without reading labels. For each variable, the measurement rate, percentiles, number of decimal places, integer fraction and median ratio were computed in both hospitals, and variables whose median ratio was close to known clinical unit factors (e.g. 4.008 for calcium mg/dL ↔ mmol/L) were flagged. In addition, LightGBM domain classifiers were trained with patient-grouped 3-fold cross-validation: with all variables, with static variables only, with only the "measured or not" indicators of the 34 variables, and, for each variable, with its value only in the hours in which it was measured. The last measure is independent of missingness and separates unit or resolution differences from differences in measurement frequency.

Based on the findings of the audit (Section 4.1), the following harmonization rules were defined; they are applied identically to both hospitals and learn no parameters from data: rounding values to a common resolution, the coarser of the two hospitals; flooring age to an integer and truncating it at 89; truncating PTT at 150; capping HospAdmTime at 0; treating calcium values below 2.5 (ionized calcium, mmol/L, which cannot be converted reliably to total calcium) as missing; converting FiO2 values entered as percentages to fractions and treating values outside 0.21–1 as missing; and removing TroponinI, which matches no known unit factor.

## 3.3 Preprocessing and Features

Preprocessing parameters (z-score mean and standard deviation, clipping limits, forward filling) were learned from training patients only, and the transformation is causal: at each hour, only information available up to that hour is used. For the deep models, 108 features were produced at each hour: 37 standardized values, 3 binary columns, 34 "observed" indicators and 34 "time since last measurement" columns. For the tree-based and other classical models, the mean, minimum, maximum, change and number of measurements of each variable over the last 6 hours were computed in addition (278 features). In the "behavior-free" version, the 102 columns that encode the hospital's measurement habit (observed indicator, time since last measurement, 6-hour measurement count) were removed (176 features). When unit harmonization is on, the rules are applied to the raw record before preprocessing.

## 3.4 Models

The compared models and arms are listed in Table 4. The first version of our model is grud, a missingness-aware model using GRU-D-style input and hidden-state decay (Che et al., 2018). LightGBM (Ke et al., 2017) was used for the tree models.

**Table 4.** Compared models and adaptation arms.

| Model | Description | Role |
|:--|:--|:--|
| gru | Causal (unidirectional) GRU, 108 features | Deep-learning baseline |
| gru_ozelliksiz | Same GRU without missingness indicators (40 features) | Ablation |
| gru_maskdrop | GRU; indicator columns zeroed per patient with probability 0.5 during training | Own-model candidate |
| grud | GRU-D: input and hidden-state decay | Own model v1 |
| grud_decaysiz | GRU-D with decay mechanisms off | Ablation |
| gru_coral | GRU + Deep CORAL; hidden-representation alignment with unlabeled target data (λ = 10, 100, 1000) | Unlabeled adaptation |
| gbm | LightGBM, 278 features | Tree baseline (strongest baseline) |
| gbm_davranissiz | LightGBM without measurement-behavior columns (176 features) | Measurement-behavior test |
| gbm_davranissiz_iw | gbm_davranissiz + importance weighting | Unlabeled adaptation |
| lr, rf, et, mlp | Logistic regression, random forest, ExtraTrees, multilayer perceptron; 278 features | Additional baselines |
| **v2** | gbm_davranissiz + unit harmonization + unlabeled threshold adaptation | **Own model v2** |

## 3.5 Own Model v2 and Ablation

v2 consists of three original components: (1) unit harmonization (Section 3.2), (2) removal of the measurement-behavior columns and (3) unlabeled threshold adaptation (Section 3.7). In the ablation each component was turned off one at a time: v2 − harmonization, v2 − behavior removal (all 278 features) and v2 − threshold adaptation (validation threshold). The strongest baseline is the gbm model, which has the highest AUROC on the source validation set and contains none of the components of v2 (A→B 0.800; B→A 0.857; Table 6). In the previous version this choice was defined by the target-test AUROC; because that is a selection made by looking at test data, the definition was changed to the validation set, and the selected model did not change. Both its harmonized and unharmonized versions are reported. All arms were trained with the same split, the same LightGBM settings (4 leaves, leaves with at least 5000 samples, L2 = 10, learning rate 0.05, at most 300 rounds), the same early-stopping rule (validation AUPRC, patience of 5 checkpoints, training − validation gap ≤ 0.05) and the same 5 seeds. The arms differ only in the component turned on or off.

## 3.6 Overfitting Control and Model Selection

All models were trained with the same split, the same 5 seeds (0–4) and in both directions. The following measures were applied:

-   **Early stopping:** On validation AUPRC, patience of 5 epochs (5 checkpoints for tree models).

-   **Dropout and weight decay:** Dropout 0.2; weight decay 0.3 with AdamW (Loshchilov & Hutter, 2017). Weight decay was scanned between 1e-4 and 2.0 on the validation set only.

-   **Data augmentation in training only:** Jitter, scaling and offset (Iwana & Uchida, 2021) were applied only to training inputs; they were not included in the main model because they showed no benefit on validation.

-   **Tree and classical models:** Shallow trees and strong regularization in LightGBM; a small regularization grid for the other models. Settings were selected using training and validation data only.

-   **Criterion:** Among the epochs or checkpoints with a training − validation AUPRC gap ≤ 0.05, the one with the highest validation AUPRC is selected. This is a selection rule: it stops the model at the point before memorization begins.

## 3.7 Alarm Threshold and Unlabeled Adaptation

The alarm threshold was set so that 5% of validation hours raise an alarm (the alarm budget). In unlabeled threshold adaptation, the threshold is moved to the 95th percentile of the scores on the unlabeled adaptation set of the target hospital, so that about 5% of hours raise an alarm in the target as well. For probability calibration, Platt scaling was fitted on source validation, and a prior-probability correction was applied by estimating the sepsis rate from the unlabeled target data with EM (Saerens et al., 2002). In per-hospital normalization, the 34 measured variables were standardized with the unlabeled statistics of the target hospital. In Deep CORAL (Sun & Saenko, 2016), unlabeled target patients were sampled at every training step and the covariances of the hidden representations were aligned. In importance weighting, a domain classifier separating source from target was trained and source rows were weighted by their similarity to the target. In no method were target labels used, either to estimate parameters or to select methods (Ragab et al., 2023).

**Equal alarm-budget analysis.** When the threshold is selected in the source hospital, the alarm rate realized in the target changes by itself; the utility and detection difference between two models at different alarm rates conflates the model difference with the budget difference. v2 and the strongest baseline (gbm) were therefore additionally compared at alarm budgets of 2%, 5% and 10%. For each budget b two threshold sources were used: the target threshold (the 1 − b quantile of the unlabeled target adaptation scores; both models raise alarms at approximately the same rate in the target) and the validation threshold (the 1 − b quantile of the source validation scores). The analysis involves no retraining; the scores saved for the arms of Section 3.5 were used, and target labels were used only for reporting (`scripts/14_alarm_butcesi.py`).

## 3.8 Evaluation

AUROC and AUPRC were computed at the hour level; since AUPRC depends on the positive rate, the positive rate is also given. At the alarm threshold, per-class precision, recall and F1 with macro and weighted averages, the confusion matrix, and ECE and Brier score for calibration are reported.

Four patient-level measures were used. The **utility score** is the normalized utility score of the challenge (Reyna et al., 2020): SepsisLabel becomes 1 six hours before sepsis onset (t~sepsis~); the reward of a correct alarm rises from 0 to 1 between t~sepsis~ − 12 and t~sepsis~ − 6 and falls to 0 at t~sepsis~ + 3, each missed hour after t~sepsis~ − 6 is penalized down to −2, and each false alarm in a non-septic patient costs −0.05; the total is normalized so that "never alarm" is 0 and "best" is 1. **Timely detection** is the fraction of septic patients with at least one alarm in the interval [t~sepsis~ − 12, t~sepsis~ + 3] hours; the **early-warning time** is how many hours before t~sepsis~ the first alarm in this interval occurs. **Patient specificity** is the fraction of non-septic patients who never receive an alarm; the number of false alarms per 24 hours in non-septic patients is also given.

All results are the mean ± standard deviation over 5 seeds. For uncertainty, 95% confidence intervals (CI) were computed with a patient-level bootstrap (Efron & Tibshirani, 1994; B = 1000; patients are resampled with replacement and the 5 seeds are averaged in each replicate). Two models were compared in a paired manner by taking differences on the same bootstrap samples; the two-sided p value was computed from the share of differences on either side of zero. In addition, an exact binomial McNemar test (McNemar, 1947) was applied in each seed on patient-level correct classification (septic and detected in time; non-septic and never alarmed).

## 3.9 Test Lock

Model, alarm-threshold and hyperparameter selection used only the validation set of the source hospital (plus the unlabeled adaptation set of the target hospital for threshold adaptation and calibration); preprocessing parameters were learned from training patients only, and the harmonization rules were derived from the unlabeled distributions of patients outside the test sets. The in-source test and target test sets were never used as an input to any selection. However, because the training script also writes test results in every run, **the test results were seen by the authors during development**, and decisions about which experimental arms to try and which finding to emphasize were made with this knowledge. The gbm_davranissiz arm was designed together with gbm before any results were seen, but emphasizing the measurement-behavior finding as the main contribution happened after the results were seen. v2 was also assembled from components whose target-test results had been seen earlier; the comparison of v2 with the baseline is therefore not a pre-specified evaluation. Test estimates may be optimistic. As safeguards, all arms and unsupported hypotheses are reported, the configuration has been frozen, and the final model has been tested once on an independent data source (the full eICU-CRD) (Section 4.9).

**Lock dates and repository versions.** The patient-level split was frozen on 2 November 2026 (commit 120bf16). The unit-harmonization rules, the definition of v2, the ablation arms and the evaluation code were frozen on 2 December 2026, and the test-lock document (`docs/test_kilidi.md`) was added to the repository in the same version (commit 58532a4). The results in Sections 4.2, 4.4 and 4.6 were produced with this configuration; the model weights used in the web application were packaged on 3 December 2026 (commit 9ad83b5). No model, feature, threshold rule or hyperparameter was changed after the lock. The equal alarm-budget analysis (Section 4.5) was added after the lock, on 18 December 2026 (commit fcf5c25); because it re-evaluates saved scores, it should be read as a post hoc analysis. In addition, after the lock: the eight models previously reported on uncorrected data were retrained on corrected data on 22 December 2026 with unchanged training code and settings, and the eICU conversion and evaluation code was developed on the eICU-CRD Demo (commit ef30159). The definition of the strongest baseline was changed from the target test to source validation, and the selected model did not change (Section 3.5). The full eICU-CRD test was run once on 24–25 December 2026 with the code fixed on the Demo (commit ef30159), without changing the code, model or threshold rule; the equal-budget comparison was already defined in this code. The inspection of the overlap finding in this test and the sensitivity analysis with the matched stays removed were added after the results were seen (Section 4.9).



# 4 Results

## 4.1 Unit and Scale Audit

Table 5 gives the results of the domain classifier before and after correction. Before correction, age alone separates the hospitals with an AUROC of 0.975, even though the age distributions of the two hospitals are very similar (medians 65 and 63). The separation comes from the recording format: A records age with two decimals (maximum 88.99) and B as an integer (maximum 100). Similar resolution differences were found in body temperature (two decimals converted from Fahrenheit in A, one decimal in B), in HCO3, BaseExcess and SaO2 (integers in A, one decimal in B), and in creatinine and lactate. A genuine unit mix-up was seen only in calcium: part of the calcium values in B are around 1.1 (ionized calcium, mmol/L) while the rest are total calcium (mg/dL, median 8.2) (Figure 1). The median of TroponinI in B is about 1/20 of that in A and matches no known unit factor. PTT is truncated at 150 in A, and FiO2 contains invalid values in B (−50, 2).

**Table 5.** Domain-classifier (A vs B) AUROC before and after unit harmonization. In the last block, a variable is used only in the hours in which it was measured and only through its value (independent of missingness).

| Input | Before | After |
|:--|--:|--:|
| All variables | 0.999 | 0.999 |
| Static and binary variables only | 0.968 | 0.782 |
| Measurement mask only (34 "measured or not" indicators, no values) | 0.870 | 0.870 |
| *Single variable, value only:* Age | 0.975 | 0.551 |
| SaO2 | 0.953 | 0.692 |
| Creatinine | 0.935 | 0.547 |
| BaseExcess | 0.903 | 0.618 |
| Temp | 0.837 | 0.564 |
| HCO3 | 0.837 | 0.548 |
| TroponinI | 0.786 | removed |
| Calcium | 0.656 | 0.563 |

After correction, no variable's value separates the hospitals better than 0.70 (the highest are HospAdmTime 0.694 and SaO2 0.692). The AUROC with all variables stays at 0.999 because of measurement habits: knowing only which variable was measured in which hour, without looking at any value, gives 0.870. For example, HCO3 alone separates the hospitals with 0.909 because B measures it in only 0.2% of hours (8.1% in A); in the hours in which it is measured, its value separates them with only 0.548. Blood-gas variables are measured much more often in A, and EtCO2 is present only in B. The remaining separation is not a data error but a difference in clinical practice between the two hospitals, and it is the cross-hospital shift itself. The long tail of SaO2 values between 50 and 90 in A (probably venous samples) is also reported as a definitional difference that cannot be corrected.

![](img/hist1.png){width="6.3in"}

**Figure 1.** Variable distributions in 4,000 A and 4,000 B patients outside the test sets (before harmonization; first 20 variables). The second peak of B around 1.1 in Calcium (ionized calcium) and the long low tail of A in SaO2 are visible.

## 4.2 Training, Validation and Test Results on Corrected Data

All 13 models in the comparison were trained with unit harmonization on, using the same split, settings and 5 seeds (Table 6). The overfitting criterion was met in 130 of 130 runs. In the cross-hospital transfer, AUROC drops from the in-source test to the target test by at most 0.029 in the A→B direction (GRU family; it rises slightly for rf, et and gru_coral) and by 0.043–0.115 for every model in the B→A direction. On source validation, the baseline with the highest AUROC is gbm in both directions (A→B 0.800; B→A 0.857). On the target test, the best model in the A→B direction is gbm in AUROC and gbm_davranissiz in AUPRC. In the B→A direction, random forest (rf) is slightly above gbm (0.763 / 0.083) and gbm_davranissiz (0.761 / 0.085) on the target test in both AUROC (0.765) and AUPRC (0.090); this difference is not visible on source validation (rf 0.851 / 0.101; gbm 0.857 / 0.130).

**Table 6.** Validation and test results of the 13 models on harmonized data (AUROC / AUPRC; mean of 5 seeds, ± standard deviation on the target test). The last column is the seed mean of the training − validation AUPRC gap (criterion ≤ 0.05).

| Model | Direction | Validation | In-source test | Target test AUROC | Target test AUPRC | Train − val. AUPRC |
|:--|:--|:--|:--|:--|:--|--:|
| lr | A→B | 0.771 / 0.091 | 0.791 / 0.098 | 0.764 ± 0.000 | 0.077 ± 0.000 | 0.026 |
| rf | A→B | 0.780 / 0.075 | 0.799 / 0.101 | 0.812 ± 0.002 | 0.059 ± 0.001 | 0.034 |
| et | A→B | 0.778 / 0.078 | 0.799 / 0.086 | 0.810 ± 0.001 | 0.064 ± 0.002 | 0.032 |
| mlp | A→B | 0.750 / 0.085 | 0.759 / 0.086 | 0.744 ± 0.013 | 0.065 ± 0.005 | 0.019 |
| gbm | A→B | 0.800 / 0.091 | 0.815 / 0.108 | 0.815 ± 0.001 | 0.072 ± 0.003 | 0.049 |
| gbm_davranissiz (v2's model) | A→B | 0.794 / 0.095 | 0.810 / 0.114 | 0.809 ± 0.001 | 0.091 ± 0.002 | 0.049 |
| gbm_davranissiz_iw | A→B | 0.756 / 0.087 | 0.768 / 0.092 | 0.761 ± 0.003 | 0.066 ± 0.003 | 0.032 |
| gru | A→B | 0.790 / 0.096 | 0.799 / 0.102 | 0.773 ± 0.012 | 0.075 ± 0.007 | 0.037 |
| gru_ozelliksiz | A→B | 0.767 / 0.089 | 0.776 / 0.097 | 0.766 ± 0.010 | 0.066 ± 0.003 | 0.042 |
| gru_maskdrop | A→B | 0.790 / 0.094 | 0.807 / 0.104 | 0.778 ± 0.020 | 0.078 ± 0.006 | 0.038 |
| gru_coral | A→B | 0.789 / 0.098 | 0.795 / 0.101 | 0.801 ± 0.012 | 0.086 ± 0.004 | 0.042 |
| grud | A→B | 0.790 / 0.090 | 0.800 / 0.101 | 0.771 ± 0.011 | 0.072 ± 0.004 | 0.042 |
| grud_decaysiz | A→B | 0.790 / 0.091 | 0.793 / 0.105 | 0.778 ± 0.003 | 0.074 ± 0.003 | 0.046 |
| lr | B→A | 0.841 / 0.103 | 0.822 / 0.147 | 0.731 ± 0.000 | 0.067 ± 0.000 | 0.041 |
| rf | B→A | 0.851 / 0.101 | 0.838 / 0.105 | 0.765 ± 0.003 | 0.090 ± 0.002 | 0.031 |
| et | B→A | 0.830 / 0.086 | 0.815 / 0.094 | 0.731 ± 0.003 | 0.073 ± 0.002 | 0.021 |
| mlp | B→A | 0.804 / 0.093 | 0.792 / 0.123 | 0.677 ± 0.022 | 0.050 ± 0.007 | 0.030 |
| gbm | B→A | 0.857 / 0.130 | 0.844 / 0.156 | 0.763 ± 0.004 | 0.083 ± 0.003 | 0.039 |
| gbm_davranissiz (v2's model) | B→A | 0.844 / 0.118 | 0.831 / 0.143 | 0.761 ± 0.003 | 0.085 ± 0.003 | 0.041 |
| gbm_davranissiz_iw | B→A | 0.834 / 0.115 | 0.815 / 0.116 | 0.741 ± 0.004 | 0.077 ± 0.006 | 0.031 |
| gru | B→A | 0.854 / 0.125 | 0.830 / 0.156 | 0.742 ± 0.007 | 0.078 ± 0.002 | 0.032 |
| gru_ozelliksiz | B→A | 0.815 / 0.079 | 0.781 / 0.103 | 0.738 ± 0.003 | 0.079 ± 0.003 | 0.029 |
| gru_maskdrop | B→A | 0.853 / 0.114 | 0.828 / 0.140 | 0.754 ± 0.010 | 0.082 ± 0.003 | 0.033 |
| gru_coral | B→A | 0.854 / 0.125 | 0.828 / 0.156 | 0.743 ± 0.009 | 0.079 ± 0.003 | 0.031 |
| grud | B→A | 0.854 / 0.112 | 0.827 / 0.142 | 0.747 ± 0.004 | 0.076 ± 0.005 | 0.036 |
| grud_decaysiz | B→A | 0.849 / 0.111 | 0.820 / 0.142 | 0.741 ± 0.006 | 0.072 ± 0.004 | 0.044 |

The hourly sepsis rate is 1.41% in target B and 2.17% in target A; the AUPRC of a random model equals this rate. Logistic regression is deterministic, so its standard deviation across seeds is zero.

Unit harmonization changed the target-test results by at most ±0.010 in AUROC and ±0.006 in AUPRC (Table 7); the changes are of the same size as the variability across seeds. Table 7 covers the five models that also had a harmonized version before the correction; the other eight models are reported on the corrected data only. The effect of removing the measurement-behavior columns on target AUPRC (gbm_davranissiz − gbm) was preserved in the A→B direction, going from +0.021 to +0.019, whereas in the B→A direction it fell from +0.010 to +0.002.

**Table 7.** Target-test results before and after unit harmonization (mean of 5 seeds).

| Model | Dir. | AUROC before | AUROC after | AUPRC before | AUPRC after |
|:--|:--|--:|--:|--:|--:|
| gbm | A→B | 0.814 | 0.815 | 0.071 | 0.072 |
| gbm_davranissiz | A→B | 0.809 | 0.809 | 0.092 | 0.091 |
| gru | A→B | 0.763 | 0.773 | 0.073 | 0.075 |
| grud | A→B | 0.773 | 0.771 | 0.071 | 0.072 |
| lr | A→B | 0.754 | 0.764 | 0.074 | 0.077 |
| gbm | B→A | 0.759 | 0.763 | 0.077 | 0.083 |
| gbm_davranissiz | B→A | 0.759 | 0.761 | 0.087 | 0.085 |
| gru | B→A | 0.739 | 0.742 | 0.076 | 0.078 |
| grud | B→A | 0.745 | 0.747 | 0.075 | 0.076 |
| lr | B→A | 0.732 | 0.731 | 0.069 | 0.067 |

## 4.3 First Version of Our Model (GRU-D) and Other Arms

The missingness-aware GRU-D, the first version of our model, could not be distinguished from the baseline GRU on the target test (AUROC 0.771 vs 0.773 in A→B, 0.747 vs 0.742 in B→A). The other GRU arms behave similarly: gru_maskdrop, which randomly zeroes the indicator columns (A→B 0.778, B→A 0.754), and GRU-D without decay (A→B 0.778, B→A 0.742) differ from GRU within the variability across seeds. Removing the measurement indicators in GRU (gru_ozelliksiz) lowered the target AUPRC in the A→B direction (0.075 → 0.066) and left it unchanged in the B→A direction (0.078 → 0.079). These results showed that making better use of missingness information inside the model does not bring a gain in cross-hospital transfer, and they shaped the design of the second version.

Patient-level results are given in Table 8. At the adapted threshold (5% alarms in the target), v2 has the highest utility in the A→B direction (0.248); the utility of all models lies between 0.196 and 0.248. Logistic regression and MLP spread their alarms over more patients at the same alarm rate, so their timely detection is high (0.52–0.54) and their patient specificity low (0.83–0.87). In the B→A direction, rf has the highest utility at the adapted threshold (0.261; v2 0.205); in this direction rf also has the highest patient specificity (0.941) and the fewest false alarms (0.23 per 24 hours). Because utility at the validation threshold depends on the alarm rate each model realizes in the target (Section 4.5), the comparison should use the adapted-threshold column. The first regularization grid of the MLP did not bring the training − validation gap below 0.05, and it was trained with stronger regularization; MLP is the weakest model in the target hospital.

**Table 8.** Patient-level target-test results of the 13 models (mean of 5 seeds). Validation threshold: the 5% alarm threshold of the source validation scores; adapted threshold: the 95th percentile of the unlabeled target adaptation scores (5% alarms in the target). FA / 24 h: false alarms per 24 hours in non-septic patients.

| Model | Direction | Utility, validation threshold | Utility, adapted threshold | Timely detection, adapted | Patient specificity, adapted | FA / 24 h, adapted |
|:--|:--|--:|--:|--:|--:|--:|
| lr | A→B | 0.091 | 0.232 | 0.521 | 0.872 | 0.76 |
| rf | A→B | 0.076 | 0.202 | 0.307 | 0.979 | 0.44 |
| et | A→B | 0.124 | 0.215 | 0.337 | 0.981 | 0.45 |
| mlp | A→B | 0.089 | 0.196 | 0.540 | 0.832 | 0.79 |
| gbm | A→B | 0.127 | 0.224 | 0.364 | 0.969 | 0.47 |
| gbm_davranissiz (v2: adapted-threshold column) | A→B | 0.190 | 0.248 | 0.383 | 0.969 | 0.46 |
| gbm_davranissiz_iw | A→B | 0.195 | 0.236 | 0.399 | 0.950 | 0.50 |
| gru | A→B | 0.133 | 0.233 | 0.438 | 0.911 | 0.61 |
| gru_ozelliksiz | A→B | 0.180 | 0.224 | 0.351 | 0.967 | 0.49 |
| gru_maskdrop | A→B | 0.116 | 0.234 | 0.417 | 0.945 | 0.53 |
| gru_coral | A→B | 0.194 | 0.227 | 0.426 | 0.930 | 0.61 |
| grud | A→B | 0.142 | 0.232 | 0.386 | 0.961 | 0.50 |
| grud_decaysiz | A→B | 0.147 | 0.233 | 0.388 | 0.961 | 0.50 |
| lr | B→A | 0.263 | 0.158 | 0.466 | 0.795 | 0.69 |
| rf | B→A | 0.243 | 0.261 | 0.419 | 0.941 | 0.23 |
| et | B→A | 0.134 | 0.184 | 0.488 | 0.794 | 0.59 |
| mlp | B→A | 0.174 | 0.104 | 0.429 | 0.752 | 0.80 |
| gbm | B→A | 0.275 | 0.196 | 0.432 | 0.886 | 0.50 |
| gbm_davranissiz (v2: adapted-threshold column) | B→A | 0.258 | 0.205 | 0.471 | 0.852 | 0.52 |
| gbm_davranissiz_iw | B→A | 0.270 | 0.193 | 0.457 | 0.850 | 0.54 |
| gru | B→A | 0.195 | 0.187 | 0.447 | 0.853 | 0.56 |
| gru_ozelliksiz | B→A | 0.251 | 0.211 | 0.345 | 0.927 | 0.42 |
| gru_maskdrop | B→A | 0.222 | 0.204 | 0.406 | 0.890 | 0.47 |
| gru_coral | B→A | 0.196 | 0.189 | 0.448 | 0.856 | 0.55 |
| grud | B→A | 0.253 | 0.190 | 0.407 | 0.874 | 0.53 |
| grud_decaysiz | B→A | 0.239 | 0.174 | 0.393 | 0.872 | 0.55 |

## 4.4 Own Model v2 and Ablation

Table 9 gives v2, its arms with each component turned off one at a time, and the strongest baseline. AUROC and AUPRC do not depend on the threshold; arms that differ only in the threshold (v2 and v2 − threshold adaptation) therefore have the same AUROC/AUPRC.

**Table 9.** v2 and ablation arms, target test (mean ± standard deviation over 5 seeds). Alarm: fraction of target hours with an alarm. FA/24 h: false alarms per 24 hours in non-septic patients.

| Arm | Dir. | AUROC | AUPRC | Utility | Timely detection | Patient specificity | FA/24 h | Alarm |
|:--|:--|:--|:--|:--|:--|:--|--:|--:|
| **v2** | A→B | 0.809 ± 0.001 | 0.091 ± 0.002 | 0.248 ± 0.002 | 0.383 ± 0.003 | 0.969 ± 0.001 | 0.46 | 4.9% |
| v2 − harmonization | A→B | 0.809 ± 0.001 | 0.092 ± 0.002 | 0.248 ± 0.001 | 0.390 ± 0.005 | 0.966 ± 0.001 | 0.46 | 4.9% |
| v2 − behavior removal | A→B | 0.815 ± 0.001 | 0.072 ± 0.003 | 0.224 ± 0.002 | 0.364 ± 0.014 | 0.969 ± 0.008 | 0.47 | 4.8% |
| v2 − threshold adaptation | A→B | 0.809 ± 0.001 | 0.091 ± 0.002 | 0.190 ± 0.003 | 0.311 ± 0.003 | 0.987 ± 0.001 | 0.26 | 3.0% |
| gbm (baseline, harmonized) | A→B | 0.815 ± 0.001 | 0.072 ± 0.003 | 0.127 ± 0.014 | 0.247 ± 0.020 | 0.990 ± 0.001 | 0.29 | 2.6% |
| gbm (baseline, unharmonized) | A→B | 0.814 ± 0.001 | 0.071 ± 0.001 | 0.121 ± 0.012 | 0.240 ± 0.017 | 0.990 ± 0.001 | 0.26 | 2.5% |
| **v2** | B→A | 0.761 ± 0.003 | 0.085 ± 0.003 | 0.205 ± 0.008 | 0.471 ± 0.006 | 0.852 ± 0.008 | 0.52 | 5.1% |
| v2 − harmonization | B→A | 0.759 ± 0.003 | 0.087 ± 0.002 | 0.209 ± 0.008 | 0.471 ± 0.004 | 0.853 ± 0.006 | 0.50 | 5.1% |
| v2 − behavior removal | B→A | 0.763 ± 0.004 | 0.083 ± 0.003 | 0.196 ± 0.010 | 0.432 ± 0.007 | 0.886 ± 0.006 | 0.50 | 4.9% |
| v2 − threshold adaptation | B→A | 0.761 ± 0.003 | 0.085 ± 0.003 | 0.258 ± 0.006 | 0.562 ± 0.011 | 0.781 ± 0.016 | 0.88 | 7.5% |
| gbm (baseline, harmonized) | B→A | 0.763 ± 0.004 | 0.083 ± 0.003 | 0.275 ± 0.014 | 0.617 ± 0.050 | 0.746 ± 0.037 | 1.51 | 10.7% |
| gbm (baseline, unharmonized) | B→A | 0.759 ± 0.004 | 0.077 ± 0.003 | 0.258 ± 0.016 | 0.630 ± 0.023 | 0.731 ± 0.015 | 1.66 | 10.8% |

Paired differences are given in Table 10. In the A→B direction, v2 significantly improves AUPRC, utility score and timely detection over the strongest baseline, at the cost of a 0.020 decrease in patient specificity and a 0.006 decrease in AUROC. Among the components, removing the measurement-behavior columns contributes to AUPRC and threshold adaptation to the utility score; the effect of unit harmonization is not significant. In the B→A direction the AUROC and AUPRC differences of v2 are not significant; the utility score and timely detection are lower and specificity is higher. In this direction threshold adaptation lowers the utility, whereas removing the measurement-behavior columns increases utility (+0.009) and timely detection (+0.039) at the same alarm budget.

**Table 10.** Paired differences, target test (A − B; patient-level bootstrap, B = 1000, 95% CI in brackets).

| Comparison | Dir. | AUROC | AUPRC | Utility | Timely detection | Patient specificity |
|:--|:--|:--|:--|:--|:--|:--|
| v2 − gbm (baseline, harmonized) | A→B | −0.006 [−0.012, −0.000] | **+0.019 [+0.009, +0.032]** | **+0.121 [+0.102, +0.139]** | **+0.137 [+0.116, +0.158]** | −0.020 [−0.022, −0.018] |
| v2 − gbm (baseline, unharmonized) | A→B | −0.005 [−0.011, +0.001] | +0.021 [+0.010, +0.034] | +0.128 [+0.108, +0.146] | +0.144 [+0.123, +0.166] | −0.021 [−0.023, −0.018] |
| v2 − (v2 − harmonization) | A→B | +0.000 [−0.001, +0.001] | −0.001 [−0.003, +0.001] | −0.001 [−0.004, +0.003] | −0.007 [−0.012, −0.003] | +0.003 [+0.002, +0.004] |
| v2 − (v2 − behavior removal) | A→B | −0.006 [−0.012, −0.000] | +0.019 [+0.009, +0.032] | +0.024 [+0.013, +0.035] | +0.019 [+0.008, +0.031] | +0.001 [−0.001, +0.002] |
| v2 − (v2 − threshold adaptation) | A→B | 0 | 0 | +0.058 [+0.044, +0.073] | +0.073 [+0.057, +0.089] | −0.018 [−0.020, −0.016] |
| v2 − gbm (baseline, harmonized) | B→A | −0.003 [−0.006, +0.001] | +0.002 [−0.001, +0.005] | **−0.070 [−0.082, −0.058]** | **−0.146 [−0.161, −0.131]** | **+0.106 [+0.102, +0.111]** |
| v2 − gbm (baseline, unharmonized) | B→A | +0.002 [−0.002, +0.006] | +0.008 [+0.005, +0.012] | −0.053 [−0.066, −0.041] | −0.159 [−0.176, −0.142] | +0.122 [+0.117, +0.127] |
| v2 − (v2 − harmonization) | B→A | +0.001 [+0.000, +0.002] | −0.002 [−0.003, −0.001] | −0.004 [−0.008, −0.001] | +0.000 [−0.006, +0.007] | −0.001 [−0.003, +0.001] |
| v2 − (v2 − behavior removal) | B→A | −0.003 [−0.006, +0.001] | +0.002 [−0.001, +0.005] | +0.009 [+0.001, +0.017] | +0.039 [+0.026, +0.053] | −0.034 [−0.037, −0.031] |
| v2 − (v2 − threshold adaptation) | B→A | 0 | 0 | −0.053 [−0.059, −0.047] | −0.091 [−0.102, −0.081] | +0.071 [+0.068, +0.075] |

Figures 2–4 show, for the seed-0 run of v2 in the A→B direction, the training and validation curves, the ROC and PR curves, and the confusion matrix on the target test at the adapted threshold; Table 11 gives the per-class report. In this run the selected boosting round is 160, where the training − validation AUPRC gap reaches the 0.050 limit. Since sepsis hours are rare, accuracy (0.946) is not informative on its own; balanced accuracy, AUROC and AUPRC are therefore also plotted.

![](img/v2_egriler.png){width="6.3in"}

**Figure 2.** v2 training and validation curves (loss, accuracy, balanced accuracy, AUROC, AUPRC and training − validation gap); A→B, seed 0. The dotted vertical line marks the selected boosting round. (Axis labels in Turkish: "eğitim" training, "doğrulama" validation, "seçilen" selected, "ağaç turu" boosting round.)

![](img/v2_rocpr.png){width="6.2in"}

**Figure 3.** v2 ROC and PR curves (validation, in-source test, target test); A→B, seed 0.

**Table 11.** v2 hour-level classification report, target test (A→B, seed 0). Adapted threshold 0.0766: chosen so that 5% of the unlabeled target adaptation hours raise an alarm; the realized alarm rate on the target test is 4.95%.

| Class | Precision | Recall | F1 | Support (hours) |
|:--|--:|--:|--:|--:|
| no_sepsis | 0.9900 | 0.9545 | 0.9719 | 525,321 |
| sepsis | 0.0931 | 0.3258 | 0.1448 | 7,533 |
| Macro average | 0.5415 | 0.6401 | 0.5583 | 532,854 |
| Weighted average | 0.9773 | 0.9456 | 0.9602 | 532,854 |

The per-class ROC AUC is 0.809 (in a two-class problem both classes have the same AUC). At the validation threshold (0.1123), the realized alarm rate of the same run on the target is 2.99%, and precision, recall and F1 for the sepsis class are 0.113, 0.238 and 0.153.

![](img/v2_karisiklik.png){width="3.4in"}

**Figure 4.** v2 target-test confusion matrix at the adapted threshold (A→B, seed 0). Rows: true class; columns: predicted class ("sepsis yok" no sepsis, "sepsis var" sepsis).

## 4.5 Alarm-Budget Analysis

Table 12 and Figure 5 compare v2 with the strongest baseline (gbm) at the same alarm budget in the target hospital. The values at the 5% budget are consistent with Tables 9 and 10: the target threshold of v2 is the adapted threshold of Table 9, and the validation threshold of gbm is the baseline threshold of Table 9.

**Table 12.** v2 − gbm differences at equal alarm budgets, target test (mean of 5 seeds; patient-level bootstrap 95% CI in brackets, B = 1000). Target threshold: the 1 − b quantile of the unlabeled target adaptation scores. The validation-threshold column gives the alarm rate realized in the target by the threshold selected on source validation with the same budget.

| Direction | Budget | Target alarms, target threshold (v2 / gbm) | Target alarms, validation threshold (v2 / gbm) | Utility, target threshold (v2 / gbm) | Utility difference | Timely-detection difference | Patient-specificity difference |
|:--|:--|:--|:--|:--|:--|:--|:--|
| A→B | 2% | 2.3% / 2.0% | 0.6% / 0.7% | 0.164 / 0.104 | +0.061 [+0.045, +0.077] | +0.063 [+0.047, +0.081] | −0.001 [−0.002, +0.000] |
| A→B | 5% | 4.9% / 4.8% | 3.0% / 2.6% | 0.248 / 0.224 | +0.024 [+0.013, +0.035] | +0.019 [+0.008, +0.031] | +0.001 [−0.001, +0.002] |
| A→B | 10% | 9.7% / 9.7% | 6.8% / 6.2% | 0.324 / 0.331 | −0.007 [−0.017, +0.003] | −0.019 [−0.037, −0.002] | +0.020 [+0.017, +0.023] |
| B→A | 2% | 2.1% / 2.0% | 2.7% / 3.5% | 0.114 / 0.114 | +0.000 [−0.007, +0.008] | +0.014 [−0.000, +0.027] | −0.014 [−0.016, −0.012] |
| B→A | 5% | 5.1% / 4.9% | 7.5% / 10.7% | 0.205 / 0.196 | +0.009 [+0.001, +0.017] | +0.039 [+0.026, +0.052] | −0.034 [−0.037, −0.031] |
| B→A | 10% | 10.1% / 9.9% | 16.9% / 22.9% | 0.300 / 0.272 | +0.028 [+0.018, +0.038] | +0.034 [+0.020, +0.049] | −0.055 [−0.059, −0.051] |

Three results stand out. First, the threshold selected on source validation does not preserve the budget in the target: when a 5% budget is targeted, gbm raises alarms in 2.6% of hours in the A→B direction and in 10.7% in the B→A direction; at the 10% budget the B→A rate rises to 22.9%. The unlabeled target threshold, in contrast, keeps the alarm rate within 0.3 percentage points of the budget for both models and both directions.

Second, the −0.070 utility difference in the B→A direction in Table 10 arises from the budget difference. When the two models raise alarms at the same rate in the target, v2 obtains the same utility as the baseline at the 2% budget (+0.000 [−0.007, +0.008]) and increases utility by +0.009 and +0.028 and timely detection by +0.039 and +0.034 at the 5% and 10% budgets. The cost is a 0.014–0.055 drop in patient specificity: although the hourly alarm rate is the same, v2 spreads its alarms over more patients.

Third, the advantage in the A→B direction grows as the budget shrinks. v2 increases utility by +0.061 at the 2% budget and by +0.024 at the 5% budget, and does not differ from the baseline at the 10% budget (−0.007 [−0.017, +0.003]); at this budget timely detection is 0.019 lower and patient specificity 0.020 higher. Because low budgets are more realistic in clinical use, where the false-alarm burden must be kept limited, the concentration of the gain at low budgets matters.

When the budget is not fixed, the utility score rewards the threshold that raises more alarms. In the B→A direction, v2's own validation threshold (7.5% target alarms at the 5% budget) also obtains a higher utility than the target threshold (difference −0.053 [−0.059, −0.047]); in the A→B direction, the validation threshold, which raises fewer alarms, lowers utility (+0.058 [+0.044, +0.073]). The utility score and timely detection should therefore be read together with the realized alarm rate and patient specificity.

![](img/alarm_butcesi_en.png){width="6.3in"}

**Figure 5.** Utility score and timely detection as a function of the alarm rate realized in the target (mean of 5 seeds; error bars are patient-level bootstrap 95% CIs). Solid line: target threshold; dotted line: validation threshold. On each line the points correspond, from left to right, to the 2%, 5% and 10% budgets.

## 4.6 Patient-Level Results

Table 13 gives the patient-level bootstrap confidence intervals of the five main models (at the adapted threshold). In the A→B direction gbm_davranissiz significantly outperforms all models in AUPRC (+0.019 over gbm, +0.017 over GRU, +0.020 over GRU-D, +0.015 over logistic regression; p < 0.03 in all). In the utility score the difference is significant against gbm and GRU-D and not significant against GRU and logistic regression. In the B→A direction gbm_davranissiz significantly outperforms GRU, GRU-D and logistic regression in AUROC, AUPRC and utility, and does not differ from gbm in AUROC and AUPRC.

**Table 13.** Patient-level bootstrap 95% CI (B = 1000, seed average; utility and timely detection at the adapted threshold).

| Model | Dir. | AUROC | AUPRC | Utility | Timely detection |
|:--|:--|:--|:--|:--|:--|
| gbm | A→B | 0.815 [0.802, 0.828] | 0.073 [0.063, 0.083] | 0.224 [0.194, 0.251] | 0.364 [0.330, 0.398] |
| gbm_davranissiz (v2) | A→B | 0.809 [0.795, 0.822] | 0.092 [0.078, 0.110] | 0.248 [0.218, 0.276] | 0.384 [0.348, 0.420] |
| gru | A→B | 0.772 [0.757, 0.787] | 0.076 [0.064, 0.088] | 0.233 [0.205, 0.259] | 0.439 [0.406, 0.470] |
| grud | A→B | 0.771 [0.754, 0.786] | 0.073 [0.063, 0.084] | 0.232 [0.204, 0.260] | 0.386 [0.353, 0.419] |
| lr | A→B | 0.765 [0.750, 0.780] | 0.077 [0.064, 0.091] | 0.232 [0.207, 0.258] | 0.521 [0.487, 0.556] |
| gbm | B→A | 0.763 [0.752, 0.775] | 0.084 [0.077, 0.092] | 0.195 [0.178, 0.213] | 0.432 [0.406, 0.458] |
| gbm_davranissiz (v2) | B→A | 0.761 [0.749, 0.772] | 0.086 [0.078, 0.094] | 0.205 [0.187, 0.223] | 0.471 [0.445, 0.496] |
| gru | B→A | 0.742 [0.731, 0.752] | 0.078 [0.072, 0.085] | 0.186 [0.170, 0.203] | 0.447 [0.422, 0.473] |
| grud | B→A | 0.747 [0.736, 0.757] | 0.076 [0.070, 0.083] | 0.190 [0.173, 0.208] | 0.407 [0.382, 0.434] |
| lr | B→A | 0.730 [0.719, 0.742] | 0.067 [0.062, 0.073] | 0.158 [0.141, 0.175] | 0.465 [0.436, 0.494] |

In the patient-level McNemar test (adapted threshold, exact binomial test per seed), gbm_davranissiz correctly classified significantly more patients (p < 0.05) than GRU and logistic regression in five of five seeds and than GRU-D in four seeds in the A→B direction (in one seed the result against GRU-D is reversed). Against gbm the result depends on the seed: gbm_davranissiz is significantly ahead in two seeds, gbm in one, and the difference is not significant in two. In the B→A direction gbm correctly classified more patients in five of five seeds, because gbm_davranissiz raises alarms in more non-septic patients (patient specificity 0.852 vs 0.886).

The median windowed early-warning time is 12 hours in all GBM arms in the A→B direction; this is the upper limit of the window and indicates that in most timely detected patients the alarm was already on 12 hours before sepsis onset. In the B→A direction the median for v2 is 8.6 hours (interquartile range 2.0–12.0).

The output of the cross-set overlap check is given in Table 14.

**Table 14.** Cross-set overlap check (A→B; runs at the start of every run and stops it if there is overlap).

| Set pair | Shared patients | Set pair | Shared patients |
|:--|--:|:--|--:|
| training ∩ validation | 0 | validation ∩ adaptation | 0 |
| training ∩ in-source test | 0 | validation ∩ target test | 0 |
| training ∩ adaptation | 0 | in-source test ∩ adaptation | 0 |
| training ∩ target test | 0 | in-source test ∩ target test | 0 |
| validation ∩ in-source test | 0 | adaptation ∩ target test | 0 |

## 4.7 Unlabeled Adaptation Results

The results of the methods tried with the unlabeled data of the target hospital are summarized in Table 15 (EM, hospital-wise normalization and the CORAL λ sweep on uncorrected data; the 5-seed CORAL and importance-weighting arms on corrected data). Threshold adaptation does not change ranking quality; it ensures compliance with the alarm budget: the validation threshold uses half of the budget in the target in the A→B direction and twice the budget for the LightGBM models in the B→A direction, whereas the adapted threshold brings the alarm rate to 5% in both directions. The raw output of GRU cannot be read as a probability because it is trained with a weighted loss (target ECE 0.20–0.30); Platt scaling fitted on source validation reduces the target ECE to 0.002–0.006. LightGBM is trained without weighting and is already nearly calibrated. The failure of EM was repeated in all model families. This is consistent with the review reporting that calibration can be preserved while discrimination cannot (L. L. Guo et al., 2021).

**Table 15.** Target-test results of the unlabeled adaptation methods (5 seeds).

| Method | Where the unlabeled data are used | Result |
|:--|:--|:--|
| Threshold adaptation | Alarm threshold, 95th percentile of target scores | Alarm rate brought to 5% in both directions; utility increases in A→B and decreases in B→A (Table 10) |
| EM prior correction | Estimate of the target sepsis rate | Failed: the estimate collapsed to 0 in A→B and was 10–40% in B→A (true 2.2%) |
| Per-hospital normalization | Mean and standard deviation of 34 measured variables | Ineffective: AUROC A→B +0.004, B→A −0.003 |
| Deep CORAL (λ = 10, 100, 1000) | Hidden-representation covariance during training | Sweep: A→B AUROC +0.024 to +0.027; B→A harm grows with λ (λ = 1000: −0.014). Corrected data (gru_coral − gru): A→B AUROC +0.028, AUPRC +0.011; B→A +0.001 / +0.001 |
| Importance weighting | Source–target domain classifier | Harmful (corrected data, gbm_davranissiz_iw − gbm_davranissiz): AUROC A→B −0.048, B→A −0.020; effective sample 7–12% because the domain AUROC is 0.999 |

In CORAL the pre-specified rule was to select the λ with the highest source validation AUPRC; in the B→A direction this rule selects λ = 1000, the most harmful arm. The difficulty of selecting hyperparameters without target labels in unsupervised adaptation is known (Ragab et al., 2023). The failure of importance weighting is explained by the finding in Section 4.1: because the difference in measurement habits separates the two hospitals almost completely, the weights pile up at the extremes.



## 4.8 Web Application

Our model v2 and all 13 models of Table 6 were made available and selectable through a web application (FastAPI; local run instructions are in the repository README). The user selects the direction (A→B or B→A) and one or more models and uploads a patient record (.psv); the application shows the hourly risk curves of the selected models in one plot (raw risk or risk / threshold), the first alarm hour and number of alarms of each model and, if the file contains labels, how many hours before sepsis onset it warned. The target-test performance of the selected models (same source as Tables 6, 9 and 12) is shown side by side on the same page. For each model the seed was selected by validation AUPRC only; the example patients shown come from the unlabeled adaptation set of the target hospital, not from the test set. The application is a research prototype, not a clinical decision tool.

![](img/web_AB_sepsisli.png){width="3.7in"}

**Figure 6.** Web application, A→B direction, septic example patient (sepsis onset at hour 104 of a 107-hour record), all 13 models selected, risk / threshold view. All thirteen models detect the patient in time; v2 raises the first alarm (hour 55, 49 hours before onset), while random forest and Extra Trees warn at hours 91–92. (Interface in Turkish.)

![](img/web_BA_sepsissiz.png){width="4.4in"}

**Figure 7.** Web application, B→A direction, non-septic example patient (37 hours), four models selected (v2, gbm, importance-weighted gbm, GRU-D), risk / threshold view. No model raises a false alarm; the table below shows the target-test performance of the selected models. (Interface in Turkish.)

## 4.9 External Validation (eICU-CRD)

The data set designated for external validation is the multi-center eICU Collaborative Research Database (eICU-CRD; Pollard et al., 2018). Access to these data requires PhysioNet credentialing and a data use agreement. The credentialing application was submitted on 30 November 2026 and approved on 22 December 2026. While access was pending, all conversion code was developed on the openly licensed eICU-CRD Demo (version 2.0.1; 2,520 ICU stays from 186 hospitals), which requires no application. Because the code was developed by looking at the Demo, the Demo does not count as an independent test, and its results are given as a preliminary external test. The final model was tested once, without changing the code, on 24–25 December 2026 on the full eICU-CRD (version 2.0) with all stays of the Demo patients removed; these data were not used for selecting any model, threshold or code.

**Method.** The eICU tables were mapped to the 40 variables and the hourly grid of PhysioNet 2019 with a mapping table (Table 16; `scripts/15_eicu_hazirla.py`). No variable lacks a counterpart. Cohort: age 18 or over, the first ICU stay of the hospital admission, at least 8 hours in the ICU; at most 336 hours are used. The sepsis label was derived close to the Sepsis-3-based definition of PhysioNet 2019 (Reyna et al., 2020): suspected infection is a culture together with an antibiotic (the antibiotic within 72 hours after the culture or the culture within 24 hours after the antibiotic), and organ dysfunction is an increase of at least 2 points in hourly SOFA in the window from 48 hours before to 24 hours after suspicion; t_sepsis is the earlier of the two times and the label is 1 from t_sepsis − 6 hours. Stays that arrived in the ICU with sepsis (t_sepsis < 4 hours) were excluded. The unit audit was performed with the script of this study (`scripts/10_birim_denetimi.py`); only temperature contained °F records, which were converted to °C. The models were not retrained; the web-application weights and the normalization learned from the source training set were used (commit 9ad83b5). In the primary analysis the threshold is the model's own source validation threshold; for the adapted threshold in the definition of v2, 30% of eICU patients (uniquepid) were set aside as an adaptation set whose labels are not read, and the metrics were computed on the remaining 70% (`scripts/16_eicu_degerlendir.py`).

**Table 16.** Variable mapping table: eICU-CRD → PhysioNet/CinC 2019 (hourly mean; ICU admission = minute 0). Measurement rate: share of all hours in which the variable is measured (Demo cohort).

| PhysioNet 2019 | eICU source | Unit | Measurement rate (Demo) |
|:--|:--|:--|--:|
| HR | vitalPeriodic.heartrate; nurseCharting 'Heart Rate' | /min | 0.957 |
| O2Sat | vitalPeriodic.sao2 (pulse oximetry); nurseCharting 'O2 Saturation' | % | 0.891 |
| Temp | vitalPeriodic.temperature; nurseCharting 'Temperature (C)' (values > 50 treated as °F and converted to °C) | °C | 0.266 |
| SBP / MAP / DBP | vitalPeriodic.systemic*(invasive); vitalAperiodic.noninvasive*; nurseCharting Invasive/Non-Invasive BP | mmHg | 0.870 / 0.863 / 0.870 |
| Resp | vitalPeriodic.respiration; nurseCharting 'Respiratory Rate' | /min | 0.881 |
| EtCO2 | vitalPeriodic.etco2 | mmHg | 0.033 |
| BaseExcess | lab 'Base Excess' | mEq/L | 0.014 |
| HCO3 | lab 'bicarbonate' and 'HCO3' | mmol/L | 0.062 |
| FiO2 | lab 'FiO2'; respiratoryCharting 'FiO2', 'FIO2 (%)' (percent; converted to a fraction in harmonization) | % | 0.124 |
| pH | lab 'pH' | — | 0.017 |
| PaCO2 | lab 'paCO2' | mmHg | 0.017 |
| SaO2 | lab 'O2 Sat (%)'; respiratoryCharting 'SaO2' | % | 0.037 |
| AST | lab 'AST (SGOT)' | U/L | 0.017 |
| BUN | lab 'BUN' | mg/dL | 0.051 |
| Alkalinephos | lab 'alkaline phos.' | U/L | 0.016 |
| Calcium | lab 'calcium' (total; 'ionized calcium' not used) | mg/dL | 0.049 |
| Chloride | lab 'chloride' | mmol/L | 0.051 |
| Creatinine | lab 'creatinine' | mg/dL | 0.051 |
| Bilirubin_direct | lab 'direct bilirubin' | mg/dL | 0.002 |
| Glucose | lab 'glucose' (serum; 'bedside glucose' not used) | mg/dL | 0.052 |
| Lactate | lab 'lactate' | mmol/L | 0.009 |
| Magnesium | lab 'magnesium' | mg/dL | 0.028 |
| Phosphate | lab 'phosphate' | mg/dL | 0.016 |
| Potassium | lab 'potassium' | mmol/L | 0.058 |
| Bilirubin_total | lab 'total bilirubin' | mg/dL | 0.016 |
| TroponinI | lab 'troponin - I' (removed in harmonization) | ng/mL | 0.009 |
| Hct | lab 'Hct' | % | 0.047 |
| Hgb | lab 'Hgb' | g/dL | 0.048 |
| PTT | lab 'PTT' | s | 0.009 |
| WBC | lab 'WBC x 1000' | 10³/µL | 0.042 |
| Fibrinogen | lab 'fibrinogen' | mg/dL | 0.001 |
| Platelets | lab 'platelets x 1000' | 10³/µL | 0.041 |
| Age | patient.age ('> 89' -> 90; clipped to 89 in harmonization) | years | — |
| Gender | patient.gender (Male 1, Female 0, other missing) | — | — |
| Unit1 / Unit2 | patient.unittype: MICU -> Unit1 = 1; SICU, CSICU, CTICU -> Unit2 = 1; other types (Med-Surg, Cardiac, CCU-CTICU, Neuro) missing | — | — |
| HospAdmTime | patient.hospitaladmitoffset / 60 | h | — |
| ICULOS | ICU hour + 1 | h | — |

**Overlap check.** No common 6-hour raw vital-sign window (MD5) with at least 4 vital signs measured was found between the 40,336 PhysioNet 2019 records and the 1,900 Demo stays, and no record had an identical vital-sign sequence. In the 142,099 stays of the full eICU-CRD (6,989,671 windows with at least 4 vital signs measured), however, the evaluation script reported that 2 PhysioNet records share windows with 2 eICU stays and that records with identical vital-sign sequences exist. An inspection carried out after the results were seen (`scripts/17_eicu_cakisma_incele.py`) showed that the identical sequences are not a genuine overlap: two PhysioNet records (9 and 10 hours) have no vital sign measured in any hour, and they matched 23 eICU stays of the same length with no vital signs as empty sequences. The two pairs sharing windows are two non-septic records from B and one non-septic test stay each in eICU hospitals 197 and 198. Each pair shares only one window and the record lengths differ (45 vs 51 and 32 vs 33 hours); nevertheless, these records may belong to the same patients. Both PhysioNet records are in the training set of the models trained on B. When all 25 matched eICU stays (19 in the test set, 6 in the adaptation set) are removed, AUROC, AUPRC and the threshold metrics are practically unchanged (largest change 0.0001 in AUROC and 0.001 in utility).

**Unit audit and domain separation.** A domain classifier that looks only at a variable's value in the hours where it is measured separated the Demo from A and from B with an AUROC of at most 0.79 (HospAdmTime; ≤ 0.75 for laboratory variables). With all variables the separation is 0.993 (A) and 0.997 (B), and with the measurement mask alone 0.846 and 0.756. On the full eICU-CRD (4,000 non-test patients from each source), the separation is 0.990 (A) and 0.998 (B) with all variables, 0.839 and 0.770 with the measurement mask alone, and 0.892 and 0.863 with static and binary variables alone. Almost all variables flagged as suspicious differ in measurement rate; for example, glucose is measured in 12.1% of hours in A, 22.5% in B and 5.5% in eICU. The differences in HospAdmTime and ICULOS come from the cohort definition and length of stay, and the difference in Unit1/Unit2 from counting mixed ICU types in eICU as missing. The scale difference in direct bilirubin was also seen in the Demo and arises because A differs from the other two sources. The finding of Section 4.1 recurs in eICU: the measurement mask alone separates the data sources clearly.

**Preliminary external test results (Demo).** The final cohort has 1,900 stays (1,626 patients); only 12 of them are septic (0.6%), and 63 stays that arrived in the ICU with sepsis were excluded. The test set has 1,345 stays and 7 septic stays (septic-hour rate 1.28%). The results are given in Table 17. Discrimination drops markedly compared with the source hospitals: for models trained on A, AUROC is 0.670 [0.542, 0.729] for v2 and 0.634 [0.522, 0.689] for gbm; for models trained on B, 0.710 [0.536, 0.809] and 0.694 [0.504, 0.793]. The v2 − gbm AUROC difference is +0.035 [−0.001, +0.067] for models trained on A and +0.016 [−0.028, +0.044] for models trained on B. The models' own validation thresholds raise alarms in 11.2–19.3% of hours in eICU instead of 5%; the threshold drift observed between the two hospitals (Section 4.5) is also seen in a third data source. The unlabeled adapted threshold brings the alarm rate to 4.3–5.3%. Because there are only 7 septic stays, timely detection (0/7 and 1/7) and the utility score (negative, because the false-alarm penalty dominates when septic patients are few) are too uncertain to interpret.

**Table 17.** Preliminary external test results on the eICU-CRD Demo (models not retrained; test set 1,345 stays, 7 septic; patient-level bootstrap 95% CI in brackets, B = 1000). Validation: the model's own source validation threshold; adapted: the 95th percentile of the scores in the unlabeled eICU adaptation set.

| Trained on | Model | Threshold | AUROC | AUPRC | Alarm rate in eICU | Patient specificity | FA / 24 h |
|:--|:--|:--|:--|:--|--:|--:|--:|
| A | v2 | validation | 0.670 [0.542, 0.729] | 0.019 [0.004, 0.042] | 15.6% | 0.806 | 3.76 |
| A | v2 | adapted | (same) | (same) | 4.3% | 0.910 | 1.04 |
| A | gbm | validation | 0.634 [0.522, 0.689] | 0.016 [0.004, 0.036] | 19.3% | 0.764 | 4.65 |
| B | v2 | validation | 0.710 [0.536, 0.809] | 0.024 [0.004, 0.060] | 13.4% | 0.759 | 3.14 |
| B | v2 | adapted | (same) | (same) | 5.3% | 0.861 | 1.27 |
| B | gbm | validation | 0.694 [0.504, 0.793] | 0.023 [0.003, 0.057] | 11.2% | 0.778 | 2.66 |


**Final external test results (full eICU-CRD).** The cohort steps are: 200,859 stays → age 18 or over 200,234 → first ICU stay of the hospital admission 157,883 → at least 8 hours in the ICU 148,737 → after excluding 4,648 stays that arrived in the ICU with sepsis, 144,089 stays (122,853 patients, 208 hospitals). Of these, 1,089 are septic (0.8%) and the septic-hour rate is 1.44%. Culture records exist for 16,538 stays, antibiotic records for 70,390 and suspected infection for 9,146. After removing all stays of the Demo patients (2,520), the remaining 142,099 stays (121,219 patients) were split into an unlabeled adaptation set of 42,643 stays and a test set of 99,456 stays (764 septic; 6,507,205 hours; septic-hour rate, and hence the AUPRC of a random model, 1.44%). The single-seed weights of the web package were used. The results are given in Table 18 and the v2 − gbm differences in Table 19.

Discrimination drops relative to the within-source test (v2: 0.810 on A, 0.831 on B; Table 6), but less than in the preliminary Demo test. For models trained on A, AUROC is 0.730 [0.719, 0.743] for v2 and 0.713 [0.701, 0.724] for gbm; for models trained on B, 0.728 [0.715, 0.740] and 0.719 [0.705, 0.731]. AUPRC is 0.030–0.033, 2.1–2.3 times that of a random model. On the PhysioNet target test, the AUROC of v2 and gbm was similar (A→B 0.809 vs 0.815, B→A 0.761 vs 0.763; Table 6). In eICU, by contrast, v2 is ahead in both directions by a small but significant margin: +0.018 [+0.013, +0.022] and +0.008 [+0.005, +0.012] in AUROC, +0.003 and +0.002 in AUPRC.

The source validation thresholds raise alarms in 15.2–22.0% of hours in eICU instead of the intended 5%. The threshold drift seen between the two hospitals in Section 4.5 appears in the third data source in both directions and is larger. At these thresholds, timely detection is 0.18 for models trained on A and 0.44–0.45 for models trained on B; 22–28% of non-septic patients receive at least one alarm, and non-septic patients have 3.5–5.2 false alarms per 24 hours. At their own validation thresholds the utility difference favors v2 for models trained on A (+0.565) and gbm for models trained on B (−0.372); these differences also come largely from the two models' different alarm rates in eICU (19.9% vs 22.0% and 16.7% vs 15.2%). The unlabeled adapted threshold brought the alarm rate to 4.8–4.9%, reduced false alarms to 1.1 per 24 hours and raised patient specificity by +0.165 and +0.133 relative to gbm's validation threshold. In exchange, timely detection fell to 0.089 and 0.219 (differences −0.089 and −0.227). In eICU, therefore, adaptation did not increase detection; it brought the alarm load to the budget.

The normalized utility score is negative at every threshold (Table 18). Because a model that never alarms scores 0, every threshold in eICU obtains a lower utility than never alarming. The reason is the low septic-stay rate (0.8% in eICU versus about 7% in PhysioNet 2019; Reyna et al., 2020): the denominator of the normalization stays small, so the false-alarm penalties in non-septic stays lower the score markedly. In eICU, utility differences therefore give a meaningful comparison only at the same alarm rate; the large utility difference between v2's adapted threshold and gbm's validation threshold (+4.25 and +2.44) comes mostly from the difference in alarm rate.

The equal alarm-budget comparison had been written into the evaluation code before the full eICU test (commit ef30159); it is therefore a pre-specified test of the post hoc analysis of Section 4.5. At the same alarm rate, v2 trained on A is ahead in utility at all three budgets (2%: +0.017 [+0.000, +0.033], p = 0.046; 5%: +0.046; 10%: +0.057). For these models patient specificity is also 0.015–0.028 higher, and the difference in timely detection is not significant. For models trained on B, v2 is ahead in utility at the 2% and 5% budgets (+0.017 and +0.027), and the difference at 10% is not significant (+0.015 [−0.005, +0.035]); at the 2% budget timely detection is +0.022 higher, while patient specificity is 0.006–0.008 lower at all three budgets. The PhysioNet pattern thus recurs in eICU: v2 is ahead in five of six conditions, on par in one, and behind in none. The differences are small, and the 2% budget difference for models trained on A is borderline. This advantage should be interpreted with caution: because the thresholds were selected on the unlabeled adaptation set, the alarm rates realized on the test set are not exactly equal (A: 1.9% vs 2.0%, 4.8% vs 4.9%, 9.7% vs 9.9%; B: 1.9% vs 2.0%, with equal rounded values at the other two budgets), and v2 raises slightly fewer false alarms per 24 hours in all six conditions (Table 18). Because the utility score is in the negative range, raising fewer alarms increases it by itself, whereas the difference in timely detection is significant in only one of six conditions. According to an approximate post hoc calculation from the rounded values in Table 18, more than half of the utility difference in all six conditions is explained by this difference in the number of false alarms (about nine tenths at the 5% and 10% budgets for models trained on A); because of rounding, this share is uncertain at the 2% budget and at the 10% budget for models trained on B. The strongest evidence in favor of v2 in eICU is therefore the threshold-free difference in AUROC and AUPRC.

**Table 18.** Final external test results on the full eICU-CRD (models not retrained; test set 99,456 stays, 764 septic; single-seed web weights). Validation: the model's own source validation threshold; adapted: v2's rule, the 95th percentile of the unlabeled eICU adaptation scores; budget b: the (1 − b) quantile of the unlabeled adaptation scores for both models (v2's 5% budget is the same as the adapted threshold). AUROC: v2 trained on A 0.730 [0.719, 0.743], gbm 0.713 [0.701, 0.724]; v2 trained on B 0.728 [0.715, 0.740], gbm 0.719 [0.705, 0.731]. AUPRC: 0.033, 0.030, 0.033, 0.031.

| Trained on | Model | Threshold | Alarm rate in eICU | Utility | Timely detection | Patient specificity | FA / 24 h |
|:--|:--|:--|--:|--:|--:|--:|--:|
| A | v2 | validation | 19.9% | −4.808 | 0.181 | 0.780 | 4.66 |
| A | gbm | validation | 22.0% | −5.370 | 0.178 | 0.740 | 5.19 |
| A | v2 | adapted (5%) | 4.8% | −1.132 | 0.089 | 0.905 | 1.11 |
| A | gbm | budget 5% | 4.9% | −1.177 | 0.082 | 0.881 | 1.15 |
| A | v2 | budget 2% | 1.9% | −0.439 | 0.048 | 0.944 | 0.44 |
| A | gbm | budget 2% | 2.0% | −0.456 | 0.051 | 0.929 | 0.45 |
| A | v2 | budget 10% | 9.7% | −2.322 | 0.130 | 0.857 | 2.26 |
| A | gbm | budget 10% | 9.9% | −2.378 | 0.122 | 0.829 | 2.31 |
| B | v2 | validation | 16.7% | −3.906 | 0.435 | 0.724 | 3.91 |
| B | gbm | validation | 15.2% | −3.535 | 0.445 | 0.731 | 3.55 |
| B | v2 | adapted (5%) | 4.9% | −1.102 | 0.219 | 0.864 | 1.13 |
| B | gbm | budget 5% | 4.9% | −1.130 | 0.204 | 0.872 | 1.15 |
| B | v2 | budget 2% | 1.9% | −0.420 | 0.127 | 0.919 | 0.44 |
| B | gbm | budget 2% | 2.0% | −0.437 | 0.105 | 0.926 | 0.45 |
| B | v2 | budget 10% | 9.9% | −2.289 | 0.327 | 0.794 | 2.31 |
| B | gbm | budget 10% | 9.9% | −2.304 | 0.332 | 0.800 | 2.32 |

**Table 19.** v2 − gbm differences on the full eICU-CRD (patient-level bootstrap, B = 1000; 95% CI in brackets). Bold: CI excludes zero.

| Comparison | Metric | Trained on A | Trained on B |
|:--|:--|:--|:--|
| threshold-free | AUROC | **+0.018 [+0.013, +0.022]** | **+0.008 [+0.005, +0.012]** |
| threshold-free | AUPRC | **+0.003 [+0.002, +0.005]** | **+0.002 [+0.001, +0.003]** |
| v2 validation − gbm validation | utility | **+0.565 [+0.505, +0.624]** | **−0.372 [−0.410, −0.335]** |
| v2 adapted − gbm validation | utility | **+4.248 [+3.948, +4.568]** | **+2.439 [+2.257, +2.630]** |
| v2 adapted − gbm validation | timely detection | **−0.089 [−0.109, −0.069]** | **−0.227 [−0.257, −0.197]** |
| v2 adapted − gbm validation | patient specificity | **+0.165 [+0.163, +0.167]** | **+0.133 [+0.131, +0.136]** |
| equal budget 2% | utility | **+0.017 [+0.000, +0.033]** | **+0.017 [+0.007, +0.026]** |
| equal budget 5% | utility | **+0.046 [+0.020, +0.071]** | **+0.027 [+0.013, +0.043]** |
| equal budget 10% | utility | **+0.057 [+0.023, +0.093]** | +0.015 [−0.005, +0.035] |
| equal budget 2% | timely detection | −0.003 [−0.014, +0.009] | **+0.022 [+0.008, +0.037]** |
| equal budget 5% | timely detection | +0.007 [−0.008, +0.021] | +0.014 [−0.003, +0.030] |
| equal budget 10% | timely detection | +0.008 [−0.006, +0.023] | −0.005 [−0.024, +0.014] |
| equal budget 2% / 5% / 10% | patient specificity | **+0.015 / +0.023 / +0.028** | **−0.008 / −0.008 / −0.006** |

# 5 Discussion

## 5.1 Status of the Hypotheses

**Table 20.** Status of the hypotheses.

| Hypothesis | Status | Evidence |
|:--|:--|:--|
| H1: A missingness-aware encoder improves target AUPRC over the baseline GRU | Not supported | GRU-D and maskdrop could not be distinguished from GRU on the target test (Section 4.3). |
| H2a: Unlabeled threshold adaptation increases the share of sepsis detected at a fixed alarm budget | Supported in A→B; not in B→A or in eICU | A→B: timely detection +0.073, utility +0.058. B→A: because the validation threshold alarms above the budget in the target (7.5%), adaptation lowers detection by 0.091 and raises specificity by 0.071; the adapted threshold brings the alarm rate to the budget (5.1%) (Section 4.5). In eICU the validation thresholds alarm above the budget in both directions, so adaptation lowers detection (−0.089, −0.227) and raises specificity (Table 19). |
| H2b: Unlabeled calibration reduces calibration error | Not supported | The error is reduced by Platt scaling with source labels; the unlabeled EM step degrades calibration. |
| H3 (post hoc): Removing the measurement-behavior columns improves target performance | Supported in A→B, weak in B→A | A→B: AUPRC +0.019, utility +0.024 (CI excludes zero). B→A: AUPRC +0.002 (not significant), utility +0.009 [+0.001, +0.017]. The B→A effect shrank after unit harmonization. |
| H4 (post hoc in PhysioNet; pre-specified in eICU): At an equal alarm budget, v2 obtains a higher utility than the strongest baseline | Partly supported in PhysioNet, largely supported in eICU | A→B: supported at the 2% and 5% budgets (+0.061, +0.024), no difference at 10%. B→A: supported at the 5% and 10% budgets (+0.009, +0.028), no difference at 2%. v2 is not significantly behind at any budget (Table 12). Full eICU: supported at all three budgets for models trained on A (+0.017, +0.046, +0.057) and at 2% and 5% for models trained on B (+0.017, +0.027); no difference at 10% (Table 19). The difference comes mostly from fewer false alarms; the detection difference is significant in only one condition. |
| H5: v2's advantage over the baseline is preserved on an independent data source | Supported (small effect) | Full eICU-CRD (99,456 test stays, 764 septic): v2 − gbm AUROC +0.018 [+0.013, +0.022] for models trained on A, +0.008 [+0.005, +0.012] for models trained on B; AUPRC +0.003 and +0.002 (Table 19). In the preliminary Demo test the difference was uncertain (Table 17). |

## 5.2 Does Our Model v2 Outperform the Baseline?

In the initial comparison (Table 10), v2 significantly outperformed the strongest baseline in AUPRC, utility score and timely detection in the A→B direction; in the B→A direction it could not be distinguished in AUPRC and fell behind in utility. The equal alarm-budget analysis (Section 4.5) shows that most of this directional difference comes from the threshold rather than the model. The baseline's threshold selected on validation produces alarms in about half the budget (2.6%) in the A→B direction and twice the budget (10.7%) in the B→A direction. Because the utility score rewards a correct alarm by up to +1 while penalizing a false alarm by only −0.05, a threshold that raises more alarms obtains a higher utility. When both models raise alarms at the same rate in the target, v2 does not fall significantly behind in utility at any budget; it is significantly ahead in four of the six direction–budget comparisons and on par in the other two. The cost is a 0.014–0.055 drop in patient specificity in the B→A direction.

The contribution of this study is therefore not a new model that outperforms the baseline under every condition, but a finding and its practical counterpart. The finding is that the differences separating the two hospitals are largely measurement habits rather than unit errors, and that features encoding these habits do not transfer across hospitals. v2 turns this finding into practice in two steps: it removes the columns that encode measurement habits, and it brings the target alarm rate to the budget using target data that need no labels. The second step is related to the same problem: in a hospital with different measurement habits and patient mix, the score distribution shifts, so a fixed threshold selected in the source cannot preserve the budget in the target. It is also shown that the utility score can be misleading when compared at different alarm rates; the utility score should therefore be reported together with the realized alarm rate, patient specificity and the number of false alarms, and preferably at an equal budget.

Extending the comparison to 13 models did not change this interpretation but added a limit. In the B→A direction, random forest is slightly better than gbm and v2 on the target test in AUROC, AUPRC and utility at the adapted threshold (utility 0.261 vs 0.205); because this advantage is not visible on source validation, it is not a model that could have been selected in advance, and it shows that which model will be best in the target cannot be predicted from source data. The final external test on the full eICU-CRD (Section 4.9) confirmed two points. Thresholds selected in the source produced 3–4 times the budgeted alarms in the new data source, and unlabeled threshold adaptation brought the alarm rate to the budget. At the same alarm budget, v2 obtained a higher utility than the baseline in five of six conditions and was on par in one. Because this comparison was defined before the full eICU test, it tests the pattern found post hoc in PhysioNet in a pre-specified way on independent data. However, because the realized alarm rates are not exactly equal and the detection difference is significant in only one condition, this advantage should be read as raising slightly fewer false alarms rather than detecting more sepsis. In threshold-free discrimination, too, v2 is significantly ahead in both directions; the difference, however, is small (+0.008–0.018 AUROC) and was obtained with single-seed weights.

The finding is consistent with the observation of Lipton et al. (2016) that missingness patterns carry a strong signal within the same data, and with the observation in the challenge report that algorithms learning hospital-specific data-collection habits performed poorly in another hospital (Reyna et al., 2020). In line with reviews in the literature (dos Santos Silva et al., 2025; L. L. Guo et al., 2022; Rockenschaub et al., 2023), none of the general-purpose adaptation methods tried provided a consistent gain in both directions.

## 5.3 Limitations

-   **The test set was seen during development.** The measurement-behavior finding and the components of v2 were emphasized after the test results had been seen (Section 3.9). Target-test estimates may be optimistic.

-   **There are only two hospitals for training.** In PhysioNet the finding is direction-dependent and shrank in the B→A direction after unit harmonization. The external test on the full eICU-CRD supports the finding in both directions; however, the differences are small and the models were tested on only one external data source.

-   **Only v2 and gbm were tested in eICU, with one seed.** The external test used the single-seed weights of the web package; the other 11 models and seed-to-seed variability were not evaluated in eICU. The patient-level bootstrap reflects only the uncertainty from patient sampling.

-   **The two data sets may share patients.** The overlap check showed that two non-septic records from B share one 6-hour raw vital-sign window each with two eICU test stays; these records may belong to the same patients and are in the training set of the models trained on B. The inspection was done after the results were seen; removing these stays does not change the results (Section 4.9). Because the check only captures identical rounded values, shared patients recorded differently may have been missed.

-   **The sepsis label in eICU is not identical to that of PhysioNet 2019.** It is derived from culture, antibiotic and SOFA records; because culture records are sparse in eICU (16,538 stays in the full data), the sepsis rate is low (0.8%), urine output is not used in SOFA, and only vasopressor use rather than dose is considered. The utility scores in eICU are therefore not directly comparable with those in PhysioNet and are negative at every threshold.

-   **The equal alarm-budget analysis was performed after the test lock.** The analysis re-evaluates saved scores without changing any model, feature or threshold rule; however, because it was added after the test results were known, it is a post hoc analysis. In addition, because v2 spreads its alarms over more patients at the same hourly budget, patient specificity is 0.014–0.055 lower in the B→A direction.

-   **Unit harmonization was rerun only for the main models.** The other arms are reported on uncorrected data; since the change in the main models was at most 0.010 AUROC, their results are not expected to change.

-   **Some differences could not be corrected.** Ionized calcium values cannot be converted to total calcium and were treated as missing; the low tail of SaO2 in A (probably venous samples) was left as it is.

-   **The early-warning time is saturated under the windowed definition.** In the A→B direction the median reaches the upper limit of the window, 12 hours.

-   **Source validation is blind to shift.** In CORAL the pre-specified selection rule chose the most harmful λ in the B→A direction.

-   **The 0.05 criterion is a selection rule.** In many runs the gap is around 0.049; the model is stopped when it reaches the memorization limit.

-   **No correction for multiple comparisons.** Because many models, metrics and directions were compared, the confidence intervals and p values hold for individual comparisons; borderline differences (e.g. B→A utility +0.009, p = 0.03) should be read with caution.

-   **Indirect missingness information.** Because missing values are filled with the source mean and forward filling, missingness information may remain indirectly in the behavior-free model.

# 6 Conclusions and Future Work

In this study a leakage-free evaluation protocol for sepsis early warning under cross-hospital distribution shift was established on the PhysioNet/CinC 2019 A and B sets, and the source of the differences separating the two hospitals was audited. A genuine unit mix-up in calcium and recording-resolution differences in several variables were found and corrected; after correction, the remaining separation was shown to come from measurement habits. The correction did not change the main results. The first version of our model (GRU-D) did not deliver the expected gain in the target hospital. The second version (v2), the practical counterpart of the finding, increased the target AUPRC by +0.019 and the utility score by +0.121 over the strongest baseline in the A→B direction. The equal alarm-budget analysis showed that the negative utility difference in the B→A direction arises because the baseline raises twice the budgeted number of alarms in the target: at the same budget, v2 did not fall significantly behind under any condition and was ahead in four of six. Among the 13 models compared on corrected data, gbm is the strongest baseline on source validation; in the B→A direction random forest did slightly better on the target test. In the final external test without retraining (full eICU-CRD, 208 hospitals, 764 septic test stays), AUROC dropped to 0.71–0.73, and thresholds selected in the source failed to preserve the alarm budget in a third data source as well. v2, however, outperformed the baseline in AUROC in both directions and in utility in five of the six pre-specified equal-budget conditions, by small but significant margins; the utility difference comes mostly from fewer false alarms. Because timely detection at the adapted threshold is low (0.09 and 0.22) and utility is negative, the model in its current form is not suitable for clinical use. The findings are limited to two training hospitals and a single external data source, and the differences are small.

The following work is planned:

1.  **Leave-hospitals-out on eICU:** after freezing the protocol before looking at results, training the models on part of the eICU hospitals and testing them on unseen hospitals, together with the other models and seeds, to examine whether multi-center training improves transfer to a new hospital. How performance varies across the 208 eICU hospitals will also be examined.

2.  **Additional external validation on MIMIC-IV:** because MIMIC-IV comes from the same center as hospital system A (Beth Israel Deaconess Medical Center; Reyna et al., 2020), it is not independent for models trained on A; it should be interpreted as a different period of the same center and used with a detailed overlap check.

3.  **Representation independent of measurement habits:** Instead of removing the measurement-behavior columns entirely, developing a representation that strips out their hospital-specific part.

4.  **Patient-level alarm distribution:** Reducing the specificity loss caused by v2 spreading its alarms over more patients at the same hourly budget, e.g. with a per-patient alarm limit, and examining the early-warning time with wider windows.

Code, experiment scripts and summary results: https://github.com/bahatrk/sepsis-early-warning-hospital-shift


# References

::: {custom-style="Kaynakca"}
Abromavičius, V., & Serackis, A. (2019, September). Sepsis prediction
model based on vital signs related features. In *2019 Computing in
Cardiology (CinC)*. IEEE.

Ben-David, S., Blitzer, J., Crammer, K., Kulesza, A., Pereira, F., &
Vaughan, J. W. (2010). A theory of learning from different domains.
*Machine Learning, 79*(1), 151--175.

Che, Z., Purushotham, S., Cho, K., Sontag, D., & Liu, Y. (2018).
Recurrent neural networks for multivariate time series with missing
values. *Scientific Reports, 8*(1), 6085.

Currey, D., & Tarabichi, Y. (2025). External validation of a widely
available, localizable sepsis early detection model in the emergency
department setting. *The American Journal of Emergency Medicine, 97*,
147--151.

dos Santos Silva, G. F., Barcellos Filho, F. N., Wichmann, R. M., da
Silva Junior, F. C., & Chiavegatto Filho, A. D. P. (2025). Strategies
for detecting and mitigating dataset shift in machine learning for
health predictions: A systematic review. *Journal of Biomedical
Informatics, 170*, 104902.

Efron, B., & Tibshirani, R. J. (1994). *An introduction to the bootstrap*. Chapman and Hall/CRC.

Firoozabadi, R., & Babaeizadeh, S. (2019, September). An ensemble of
bagged decision trees for early prediction of sepsis. In *2019 Computing
in Cardiology (CinC)*. IEEE.

Fu, M., Yuan, J., Lu, M., Hong, P., & Zeng, M. (2019, September). An
ensemble machine learning model for the early detection of sepsis from
clinical data. In *2019 Computing in Cardiology (CinC)*. IEEE.

Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017, July). On
calibration of modern neural networks. In *International Conference on
Machine Learning* (pp. 1321--1330). PMLR.

Guo, L. L., Pfohl, S. R., Fries, J., Posada, J., Fleming, S. L.,
Aftandilian, C., \... & Sung, L. (2021). Systematic review of approaches
to preserve machine learning performance in the presence of temporal
dataset shift in clinical medicine. *Applied Clinical Informatics,
12*(04), 808--815.

Guo, L. L., Pfohl, S. R., Fries, J., Johnson, A. E., Posada, J.,
Aftandilian, C., \... & Sung, L. (2022). Evaluation of domain
generalization and adaptation on improving model robustness to temporal
dataset shift in clinical medicine. *Scientific Reports, 12*(1), 2726.

Iwana, B. K., & Uchida, S. (2021). An empirical survey of data
augmentation for time series classification with neural networks. *PLOS
ONE, 16*(7), e0254841.

Jin, H., & Lee, H. (2026). Leakage-aware federated learning for ICU
sepsis early warning: Fixed alert-rate evaluation on PhysioNet/CinC 2019
and MIMIC-IV. *Applied Sciences, 16*(6), 2735.

Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., \... & Liu, T.
Y. (2017). LightGBM: A highly efficient gradient boosting decision tree.
*Advances in Neural Information Processing Systems, 30*.

Lipton, Z. C., Kale, D., & Wetzel, R. (2016). Directly modeling missing
data in sequences with RNNs: Improved classification of clinical time
series. In *Machine Learning for Healthcare Conference* (pp. 253--270).
PMLR.

Loshchilov, I., & Hutter, F. (2017). Decoupled weight decay
regularization. *arXiv preprint arXiv:1711.05101*.

McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika, 12*(2), 153--157.

Moor, M., Bennett, N., Plečko, D., Horn, M., Rieck, B., Meinshausen, N.,
\... & Borgwardt, K. (2023). Predicting sepsis using deep learning
across international sites: A retrospective development and validation
study. *eClinicalMedicine, 62*, 102124.

Pollard, T. J., Johnson, A. E. W., Raffa, J. D., Celi, L. A., Mark, R. G., & Badawi, O. (2018). The eICU Collaborative Research Database, a freely available multi-center database for critical care research. *Scientific Data, 5*, 180178.

Pou-Prom, C., Yang, Z., Sidhaye, M., & Dai, D. (2019, September).
Development of an early warning system for sepsis. In *2019 Computing in
Cardiology (CinC)*. IEEE.

Purushotham, S., Carvalho, W., Nilanon, T., & Liu, Y. (2017).
Variational recurrent adversarial deep domain adaptation. In
*International Conference on Learning Representations*.

Ragab, M., Eldele, E., Tan, W. L., Foo, C. S., Chen, Z., Wu, M., \... &
Li, X. (2023). ADATIME: A benchmarking suite for domain adaptation on
time series data. *ACM Transactions on Knowledge Discovery from Data,
17*(8), 1--18.

Reyna, M., Josef, C., Jeter, R., Shashikumar, S., Moody, B., Westover,
M. B., Sharma, A., Nemati, S., & Clifford, G. D. (2019). *Early
prediction of sepsis from clinical data: The PhysioNet/Computing in
Cardiology Challenge 2019* (version 1.0.0) \[Data set\]. PhysioNet.
https://physionet.org/content/challenge-2019/1.0.0/

Reyna, M. A., Josef, C. S., Jeter, R., Shashikumar, S. P., Westover, M.
B., Nemati, S., Clifford, G. D., & Sharma, A. (2020). Early prediction
of sepsis from clinical data: The PhysioNet/Computing in Cardiology
Challenge 2019. *Critical Care Medicine, 48*(2), 210--217.

Rockenschaub, P., Hilbert, A., Kossen, T., von Dincklage, F., Madai, V.
I., & Frey, D. (2023). Generalisability of deep learning-based early
warning in the intensive care unit: A retrospective empirical
evaluation. *arXiv preprint arXiv:2303.15354*.

Rudd, K. E., Johnson, S. C., Agesa, K. M., Shackelford, K. A., Tsoi, D.,
Kievlan, D. R., \... & Naghavi, M. (2020). Global, regional, and
national sepsis incidence and mortality, 1990--2017: Analysis for the
Global Burden of Disease Study. *The Lancet, 395*(10219), 200--211.

Saerens, M., Latinne, P., & Decaestecker, C. (2002). Adjusting the
outputs of a classifier to new a priori probabilities: A simple
procedure. *Neural Computation, 14*(1), 21--41.

Seymour, C. W., Gesten, F., Prescott, H. C., Friedrich, M. E., Iwashyna,
T. J., Phillips, G. S., \... & Levy, M. M. (2017). Time to treatment and
mortality during mandated emergency care for sepsis. *New England
Journal of Medicine, 376*(23), 2235--2244.

Shahnawaj, M., Hellol, H. I., Hasan, M. H., Uddin, R., Hossain, N. M.,
Arif, S. B., & Akhtar, S. (2026). DeepTemporal-Sepsis: A calibrated
transformer framework for early ICU sepsis prediction with Grad-CAM
temporal phenotyping. *BioMedInformatics, 6*(4), 40.

Singer, M., Deutschman, C. S., Seymour, C. W., Shankar-Hari, M., Annane,
D., Bauer, M., \... & Angus, D. C. (2016). The third international
consensus definitions for sepsis and septic shock (Sepsis-3). *JAMA,
315*(8), 801--810.

Subbaswamy, A., & Saria, S. (2020). From development to deployment:
Dataset shift, causality, and shift-stable models in health AI.
*Biostatistics, 21*(2), 345--352.

Sun, B., & Saenko, K. (2016). Deep CORAL: Correlation alignment for deep
domain adaptation. In *European Conference on Computer Vision* (pp.
443--450). Springer International Publishing.

Wong, A., Otles, E., Donnelly, J. P., Krumm, A., McCullough, J.,
DeTroyer-Cooley, O., \... & Singh, K. (2021). External validation of a
widely implemented proprietary sepsis prediction model in hospitalized
patients. *JAMA Internal Medicine, 181*(8), 1065--1070.
:::
