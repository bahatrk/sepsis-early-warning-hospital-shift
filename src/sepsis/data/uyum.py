"""Hastaneler arası kayıt uyumlaştırması (birim / çözünürlük / kesme farkları).

Kurallar, 10_birim_denetimi.py çıktısına bakılarak YALNIZCA hiçbir yönde test kümesinde olmayan hastalardan (etiket okunmadan)
belirlendi ve her iki hastaneye AYNI şekilde, veriden parametre öğrenmeden uygulanır (sızıntı yok). Bulgular:

  1. Çözünürlük farkı: aynı değişken bir hastanede tam sayı, diğerinde ondalıklı kaydediliyor (Age: A 2 ondalık / B tam sayı;
     Temp: A °F'den çevrilmiş 2 ondalık / B 1 ondalık; HCO3, BaseExcess, SaO2: A tam sayı / B 1 ondalık; Creatinine, Lactate:
     A 1 / B 2 ondalık; MAP: A ondalıklı / B tam sayı). Ağaç tabanlı bir alan sınıflayıcısı bunu tek başına yakalıyor
     (Age tek başına AUROC 0,975; Temp 0,92). Çözüm: herkesi ortak (kaba) çözünürlüğe yuvarlamak.
  2. Kesme (üst sınır) farkı: Age A'da 89'da, B'de 100'de kesiliyor; PTT A'da 150'de kesiliyor, B'de 250'ye çıkıyor.
     Çözüm: ortak sınıra kırpmak (Age <= 89, PTT <= 150).
  3. Karışık birim: B'deki Calcium değerlerinin bir kısmı ~1,1 civarında (iyonize kalsiyum, mmol/L); geri kalanı total kalsiyum
     (mg/dL, ~8). İyonize kalsiyum totale güvenilir biçimde çevrilemediği için bu değerler eksik sayılır (< 2,5).
  4. Geçersiz değer: FiO2'de -50 ve 2 gibi değerler (kesir olmalı, 0,21–1). Aralık dışı -> eksik.
  5. Farklı test: TroponinI'nın medyanı B'de A'nınkinin ~1/20'si; bilinen bir birim çarpanına uymuyor (farklı test/assay).
     Çok seyrek ölçüldüğü (A %0,1) için tamamen çıkarılır (eksik).
  6. HospAdmTime: A'da küçük pozitif değerler var, B'de hep <= 0. Ortak sınır: <= 0.

Kapsam dışı (düzeltilemez, gerçek uygulama farkı olarak raporlanır): ölçüm sıklıkları (kan gazı A'da çok daha sık; EtCO2 yalnızca
B'de; DBP ölçüm oranı A 0,52 / B 0,86), A'daki SaO2'nin düşük kuyruğu (50–90; muhtemelen venöz örnekler) ve Unit1/Unit2 eksikliği.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

# ortak çözünürlük: ondalık basamak sayısı (iki hastaneden kaba olanı)
YUVARLA = {
    "HR": 0, "O2Sat": 0, "SBP": 0, "MAP": 0, "DBP": 0, "Resp": 0, "EtCO2": 0,
    "Temp": 1,
    "BaseExcess": 0, "HCO3": 0, "SaO2": 0, "PaCO2": 0, "Chloride": 0,
    "FiO2": 2, "pH": 2,
    "Creatinine": 1, "Lactate": 1, "Calcium": 1, "Magnesium": 1, "Phosphate": 1, "Potassium": 1,
    "Bilirubin_direct": 1, "Bilirubin_total": 1, "Hct": 1, "Hgb": 1, "PTT": 1, "WBC": 1,
    "AST": 0, "BUN": 0, "Alkalinephos": 0, "Glucose": 0, "Fibrinogen": 0, "Platelets": 0,
    "HospAdmTime": 1,
}
UST_SINIR = {"Age": 89.0, "PTT": 150.0, "HospAdmTime": 0.0}
CIKARILAN = ["TroponinI"]


def uyumla(df: pd.DataFrame) -> pd.DataFrame:
    """Ham hasta kaydını (saat x değişken) uyumlaştırır; yalnızca var olan sütunlara dokunur, yeni sütun eklemez."""
    d = df.copy()
    sayisal = [c for c in d.columns if c != "SepsisLabel" and pd.api.types.is_integer_dtype(d[c])]
    if sayisal: d[sayisal] = d[sayisal].astype(float)                                       # tümü tam sayı okunan sütunlar (değer değişmez)
    if "Calcium" in d: d.loc[d["Calcium"] < 2.5, "Calcium"] = np.nan                       # iyonize Ca (mmol/L)
    if "FiO2" in d:
        f = d["FiO2"]; d.loc[(f > 1.0) & (f <= 100.0) & (f >= 21.0), "FiO2"] = f / 100.0       # yüzde girilmiş kesir
        f = d["FiO2"]; d.loc[(f < 0.21) | (f > 1.0), "FiO2"] = np.nan
    for c in CIKARILAN:
        if c in d: d[c] = np.nan
    if "Age" in d: d["Age"] = np.floor(d["Age"])
    for c, s in UST_SINIR.items():
        if c in d: d[c] = d[c].clip(upper=s)
    for c, k in YUVARLA.items():
        if c in d: d[c] = d[c].round(k)
    return d
