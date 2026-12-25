# Değişken eşleştirme tablosu: eICU-CRD → PhysioNet/CinC 2019

Saatlik ortalama; yoğun bakıma kabul = 0. dakika. Karşılığı olmayan değişken yok; idrar çıkışı SOFA'da kullanılmadı. Ölçüm oranı: değişkenin ölçüldüğü saatlerin bütün saatlere oranı (son kohort).

| PhysioNet 2019 | eICU kaynağı | Birim | Ölçüm oranı |
|---|---|---|---|
| HR | vitalPeriodic.heartrate; nurseCharting 'Heart Rate' | /dk | 0.957 |
| O2Sat | vitalPeriodic.sao2 (nabız oksimetresi); nurseCharting 'O2 Saturation' | % | 0.891 |
| Temp | vitalPeriodic.temperature; nurseCharting 'Temperature (C)' (> 50 olan değerler °F kabul edilip °C'ye çevrilir) | °C | 0.266 |
| SBP / MAP / DBP | vitalPeriodic.systemic*(invaziv); vitalAperiodic.noninvasive*; nurseCharting Invasive/Non-Invasive BP | mmHg | 0.870 / 0.863 / 0.870 |
| Resp | vitalPeriodic.respiration; nurseCharting 'Respiratory Rate' | /dk | 0.881 |
| EtCO2 | vitalPeriodic.etco2 | mmHg | 0.033 |
| BaseExcess | lab 'Base Excess' | mEq/L | 0.014 |
| HCO3 | lab 'bicarbonate' ve 'HCO3' | mmol/L | 0.062 |
| FiO2 | lab 'FiO2'; respiratoryCharting 'FiO2', 'FIO2 (%)' (yüzde; uyum adımında kesre çevrilir) | % | 0.124 |
| pH | lab 'pH' | — | 0.017 |
| PaCO2 | lab 'paCO2' | mmHg | 0.017 |
| SaO2 | lab 'O2 Sat (%)'; respiratoryCharting 'SaO2' | % | 0.037 |
| AST | lab 'AST (SGOT)' | U/L | 0.017 |
| BUN | lab 'BUN' | mg/dL | 0.051 |
| Alkalinephos | lab 'alkaline phos.' | U/L | 0.016 |
| Calcium | lab 'calcium' (total; 'ionized calcium' alınmaz) | mg/dL | 0.049 |
| Chloride | lab 'chloride' | mmol/L | 0.051 |
| Creatinine | lab 'creatinine' | mg/dL | 0.051 |
| Bilirubin_direct | lab 'direct bilirubin' | mg/dL | 0.002 |
| Glucose | lab 'glucose' (serum; 'bedside glucose' alınmaz) | mg/dL | 0.052 |
| Lactate | lab 'lactate' | mmol/L | 0.009 |
| Magnesium | lab 'magnesium' | mg/dL | 0.028 |
| Phosphate | lab 'phosphate' | mg/dL | 0.016 |
| Potassium | lab 'potassium' | mmol/L | 0.058 |
| Bilirubin_total | lab 'total bilirubin' | mg/dL | 0.016 |
| TroponinI | lab 'troponin - I' (uyum adımında çıkarılır) | ng/mL | 0.009 |
| Hct | lab 'Hct' | % | 0.047 |
| Hgb | lab 'Hgb' | g/dL | 0.048 |
| PTT | lab 'PTT' | sn | 0.009 |
| WBC | lab 'WBC x 1000' | 10³/µL | 0.042 |
| Fibrinogen | lab 'fibrinogen' | mg/dL | 0.001 |
| Platelets | lab 'platelets x 1000' | 10³/µL | 0.041 |
| Age | patient.age ('> 89' -> 90; uyum adımında 89'a kırpılır) | yıl | — |
| Gender | patient.gender (Male 1, Female 0, diğer eksik) | — | — |
| Unit1 / Unit2 | patient.unittype: MICU -> Unit1 = 1; SICU, CSICU, CTICU -> Unit2 = 1; diğer türler (Med-Surg, Cardiac, CCU-CTICU, Neuro) eksik | — | — |
| HospAdmTime | patient.hospitaladmitoffset / 60 | sa | — |
| ICULOS | yoğun bakım saati + 1 | sa | — |
