# Birim / ölçek denetimi: bulgular (30 Kasım 2026)

**Kapsam ve test kilidi.** A'dan 4.000, B'den 4.000 hasta; hiçbiri iki yönün hiçbirinde test kümesinde değil (A: A→B'de eğitim/doğrulama ve
B→A'da adaptasyon; B: tersi). Sepsis etiketi okunmadı. Betik: `scripts/10_birim_denetimi.py`; ham çıktılar bu klasörde.

## 1. Alan sınıflayıcısı (A ile B'yi ayırt etme, hasta gruplu 3 katlı CV)

| Değişken kümesi | AUROC |
|---|---|
| Tüm değişkenler | 0,999 |
| Yalnızca 34 ölçülen değişken | 0,999 |
| Yalnızca statik + ikili (Age, HospAdmTime, ICULOS, Gender, Unit1, Unit2) | 0,968 |

Tek başına en ayırt edici değişkenler: Age 0,975; Temp 0,920; Creatinine 0,918; HCO3 0,914; Chloride 0,870; BaseExcess 0,795.
Herhangi bir tek değişken çıkarıldığında AUROC 0,998–0,999 kalıyor: ayrım tek bir değişkene bağlı değil, çok sayıda kaynaktan geliyor.

## 2. Ayrımın kaynakları

**(a) Gerçek birim karışıklığı: Calcium (B).** B'deki kalsiyum değerlerinin bir kısmı ~1,1 civarında (iyonize kalsiyum, mmol/L); geri
kalanı total kalsiyum (mg/dL, medyan ~8). A'da en küçük değer 4,5. (B p1 = 1,05, p5 = 1,13; histogramda belirgin ikinci tepe.) Hocanın
şüphesi bu değişken için doğrulandı. Ayrıca B'de 4–5,5 arasında küçük bir tepe var (iyonize kalsiyumun mg/dL karşılığı olabilir;
total kalsiyumdan ayrılamadığı için dokunulmadı).

**(b) Kayıt çözünürlüğü farkı (en büyük kaynak).** Aynı değişken bir hastanede tam sayı, diğerinde ondalıklı tutuluyor:

| Değişken | A | B |
|---|---|---|
| Age | 2 ondalık (2.865 eşsiz değer), en çok 88,99 | tam sayı (76 eşsiz), en çok 100 |
| Temp | 2 ondalık (°F'den çevrilmiş ızgara) | 1 ondalık |
| HCO3, BaseExcess, SaO2 | tam sayı | 1 ondalık |
| Creatinine, Lactate | 1 ondalık | 2 ondalık |
| MAP | ondalıklı (hesaplanmış) | tam sayı |

Ağaç tabanlı sınıflayıcı değerin ondalıklı olup olmadığını öğrenebildiği için Age tek başına 0,975 veriyor; iki hastanenin yaş
dağılımı aslında çok benzer (medyan 65 / 63).

**(c) Kesme sınırı farkı.** Age: A 89'da, B 100'de kesiliyor (B'de 100'de tepe). PTT: A 150'de kesiliyor (tepe), B 250'ye çıkıyor.

**(d) Geçersiz değerler.** FiO2'de B'de -50 ve 2 (kesir 0,21–1 olmalı).

**(e) Farklı test.** TroponinI medyanı B'de A'nınkinin ~1/20'si (5,1 / 0,26); bilinen bir birim çarpanına uymuyor. Çok seyrek
(A'da saatlerin %0,1'i).

**(f) Düzeltilemeyen gerçek uygulama farkları.** Ölçüm sıklığı: kan gazı (pH, PaCO2, HCO3, BaseExcess, FiO2) A'da çok daha sık;
EtCO2 yalnızca B'de; DBP ölçüm oranı A 0,52 / B 0,86. A'daki SaO2'nin 50–90 arasındaki uzun kuyruğu (B'de yok; muhtemelen venöz
örnekler). HospAdmTime'ın tanımı/kaydı (medyan A -2,2 sa / B -8,7 sa; A'da küçük pozitif değerler). Unit1/Unit2 eksiklik oranı.

## 3. Düzeltme (`src/sepsis/data/uyum.py`, `preprocess.birim_uyumu: true`)

Kurallar veriden parametre öğrenmez, iki hastaneye aynı uygulanır: ortak (kaba) çözünürlüğe yuvarlama; Age taban + 89'da kesme;
PTT 150'de kesme; HospAdmTime ≤ 0; Calcium < 2,5 → eksik; FiO2 yüzde → kesir, aralık dışı → eksik; TroponinI çıkarıldı.

**Dürüstlük notu.** Kurallar, test dışı hastaların dağılımlarına bakılarak belirlendi (etiketsiz). Test kümesine bakılmadı. Ancak
projenin önceki aşamalarında test sonuçları görülmüştü; bu durum raporda ayrıca belirtilir.

## 4. Düzeltmenin etkisi (aynı 8.000 hasta, aynı tohum; `../birim_denetimi_uyumlu/`)

| Ölçüm | Düzeltme öncesi | Sonrası |
|---|---|---|
| Tüm değişkenler | 0,999 | 0,999 |
| Yalnızca statik + ikili | 0,968 | 0,782 |
| Yalnızca ölçüm maskesi (34 "ölçüldü mü" göstergesi, değer yok) | 0,870 | 0,870 |

"Yalnızca ölçülen saatlerde, yalnızca değer" ile tek değişken ayrımı (eksiklikten bağımsız; birim/çözünürlük farkını gösterir):

| Değişken | Öncesi | Sonrası |
|---|---|---|
| Age | 0,975 | 0,551 |
| SaO2 | 0,953 | 0,692 |
| Creatinine | 0,935 | 0,547 |
| BaseExcess | 0,903 | 0,618 |
| Temp | 0,837 | 0,564 |
| HCO3 | 0,837 | 0,548 |
| TroponinI | 0,786 | çıkarıldı |
| Calcium | 0,656 | 0,563 |

Düzeltmeden sonra hiçbir değişkenin değer dağılımı hastaneyi 0,70'ten iyi ayırmıyor (en yüksek: HospAdmTime 0,694, SaO2 0,692).

**Yorum.** Birim ve çözünürlük kaynaklı ayrım ortadan kalktı. Toplam AUROC'un 0,999 kalmasının nedeni ölçüm alışkanlığı: hangi
değişkenin ne sıklıkla ölçüldüğü tek başına 0,870 veriyor; değerlerle birleşince (örn. HCO3 B'de neredeyse hiç ölçülmüyor:
tek başına 0,909, ama ölçüldüğünde değeri 0,548) iki hastane neredeyse tamamen ayrılıyor. Bu bir veri hatası değil, hastaneler
arası kaymanın kendisi; yüksek alan AUROC'u önem ağırlıklandırmanın neden başarısız olduğunu da açıklıyor (ESS %7–12).
