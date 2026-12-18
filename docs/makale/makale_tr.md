::: {custom-style="Baslik"}
Hastaneler Arası Dağılım Kayması Altında Yoğun Bakımda Sepsis Erken Uyarısı: Etiketsiz Hedef Hastane Uyarlaması ve Ölçüm Alışkanlığının Rolü
:::

::: {custom-style="Yazar"}
Baha Türk¹, Mete Yağanoğlu¹
:::

::: {custom-style="Kurum"}
¹ Bilgisayar Mühendisliği Bölümü, Mühendislik Fakültesi, Atatürk Üniversitesi, Erzurum, Türkiye
:::

**Özet** Yoğun bakımda sepsis erken uyarı modelleri, geliştirildikleri hastanede iyi çalışsa da başka bir hastanede belirgin biçimde başarım kaybedebilmektedir. Bu çalışmada PhysioNet/CinC 2019 verisinin iki hastane sistemi (A ve B) üzerinde, hasta düzeyinde dondurulmuş ve sızıntısız bir protokolle A→B ve B→A yönlerinde bu kaymanın kaynağı incelenmiştir. İki hastaneyi neredeyse tümüyle ayıran farklar (alan sınıflayıcısı AUROC 0,999) değişken düzeyinde denetlenmiş; kalsiyumda gerçek bir birim karışıklığı ile birçok değişkende kayıt çözünürlüğü ve kesme sınırı farkları bulunup düzeltilmiştir. Düzeltmeden sonra hiçbir değişkenin değeri hastaneleri 0,70'ten iyi ayırmamakta, kalan ayrım ölçüm alışkanlığından gelmektedir (yalnızca ölçüm maskesi ile 0,870). Bu bulgunun pratik karşılığı olarak önerilen v2 modeli, ölçüm alışkanlığını kodlayan öznitelikleri çıkarılmış bir LightGBM'i birim uyumu ve hedef hastanenin etiketsiz verisiyle alarm eşiği uyarlamasıyla birleştirir. Hasta gruplu bootstrap ile (5 tohum, %95 güven aralığı) v2, en güçlü temel yönteme göre A→B yönünde hedef AUPRC'yi +0,019 [+0,009, +0,032] ve yarışmanın fayda skorunu +0,121 [+0,102, +0,139] artırmıştır. B→A yönünde ilk karşılaştırmada fayda −0,070 düşük çıkmıştır; ancak temel yöntemin doğrulamada seçilen eşiği hedefte saatlerin %10,7'sinde alarm üretmektedir. İki model hedefte aynı alarm bütçesinde (%2, %5, %10) karşılaştırıldığında v2 hiçbir bütçede faydada anlamlı biçimde geride kalmamış; B→A yönünde %5 ve %10 bütçelerde faydayı +0,009 ve +0,028, A→B yönünde %2 ve %5 bütçelerde +0,061 ve +0,024 artırmıştır. Etiketsiz eşik uyarlaması hedefte alarm oranını bütçeye çekerken kaynak doğrulama eşiği A→B yönünde bütçenin altında, B→A yönünde üstünde alarm üretmiştir. Bulgular yöne bağlıdır, test sonuçları geliştirme sırasında görülmüştür ve bağımsız bir veri kaynağında (eICU-CRD) doğrulanmaları gerekmektedir.

**Anahtar Kelimeler** sepsis; erken uyarı; dağılım kayması; yoğun bakım; hastaneler arası genelleme; eksik veri; ölçüm alışkanlığı; alarm bütçesi; etiketsiz alan uyarlaması; PhysioNet/CinC 2019

# 1 Giriş


Sepsis, Üçüncü Uluslararası Uzlaşı Tanımları\'nda (Sepsis-3) enfeksiyona
karşı düzensiz konak yanıtının neden olduğu, yaşamı tehdit eden organ
disfonksiyonu olarak tanımlanmıştır; klinik kullanımda organ
disfonksiyonu SOFA skorunda 2 puan veya daha fazla artışla gösterilir
(Singer vd., 2016). Küresel Hastalık Yükü çalışmasına göre 2017 yılında
dünyada yaklaşık 48,9 milyon sepsis vakası ve sepsise bağlı 11,0 milyon
ölüm bildirilmiştir; bu, tüm ölümlerin %19,7\'sine karşılık gelmektedir
(Rudd vd., 2020). Tedavideki gecikme de sonuçla ilişkilidir: New York
eyaletinde zorunlu sepsis bakımı kapsamında yapılan bir çalışmada, 3
saatlik tedavi paketinin tamamlanmasındaki her saatlik gecikme, hastane
içi ölüm odds\'unda 1,04 kat (%95 GA 1,03--1,06) artışla ilişkili
bulunmuştur (Seymour vd., 2017). Bu nedenle yoğun bakım ünitesi (YBÜ)
hastalarında sepsisin, klinik belirtiler belirginleşmeden önce otomatik
olarak uyarılması önemli bir araştırma konusudur.

Bu amaçla PhysioNet/Computing in Cardiology (CinC) 2019 yarışması, YBÜ
hastalarına ait saatlik verileri paylaşmıştır. Herkese açık eğitim
verisi A ve B kümelerinden 40.336 hastadan oluşur; gizli test verisi
(24.819 hasta) A, B ve C kümelerinden oluşur (Reyna vd., 2019, 2020).
Yarışmaya 104 takım katılmış ve en yüksek nihai fayda skoru 0,360
olmuştur; düzenleyiciler, bir hastanede iyi çalışan algoritmaların başka
bir hastanede kötü çalışabildiğini ve hastaneler arası
genellenebilirliğin zor olduğunu belirtmiştir (Reyna vd., 2020). Aynı
sorun gerçek klinik kullanımda da görülmektedir: yaygın biçimde
uygulanan tescilli bir sepsis modelinin tek bir akademik tıp
merkezindeki dış doğrulamasında, 38.455 yatışta AUROC 0,63 ve duyarlılık
%33 bulunmuş, sepsisli yatışların %67\'si model tarafından
işaretlenmemiştir (Wong vd., 2021).

Hastaneler hasta karması, ölçüm alışkanlıkları ve sepsis sıklığı
bakımından birbirinden farklılaşabilir. Makine öğrenmesinde bu durum
dağılım (veri) kayması olarak adlandırılır; bir sağlık sisteminde
geliştirilen modellerin başka bir sistemde doğru tahmin yapamaması bu
kaymaların sonucudur ve bir sistemden ötekine geçerken çok yaygındır
(Subbaswamy ve Saria, 2020). Alan uyarlama kuramı, hedef alandaki
hatanın kaynak alandaki hata ile iki alan arasındaki uzaklığa bağlı
olduğunu gösterir (Ben-David vd., 2010). Bu çalışmada kullanılan A ve B
kümelerinde de kayma görülmektedir: sepsisli hasta oranı A kümesinde
%8,80 (20.336 hastanın 1.790\'ı), B kümesinde %5,71\'dir (20.000
hastanın 1.142\'si); sepsis etiketli saatlerin oranı ise sırasıyla %2,17
ve %1,41\'dir.

Hastaneler arası başarımın doğru raporlanması ek zorluklar getirir.
Birincisi, AUPRC pozitif sınıf oranına doğrudan bağlıdır; farklı sepsis
sıklığına sahip iki hastanede AUPRC değerlerini karşılaştırmak yanıltıcı
olabilir. Bu nedenle pozitif oranının birlikte verilmesi ve AUPRC\'nin
pozitif oranına bölünerek okunması gerekir. İkincisi, veri hasta
düzeyinde ayrılmazsa veya ön işleme istatistikleri test verisini de
içerirse veri sızıntısı oluşur; incelediğimiz yarışma çalışmalarının bir
bölümünde ayrımın hasta düzeyinde olup olmadığı belirtilmemiştir (Tablo
2). Üçüncüsü, klinik kullanımda üretilebilecek alarm sayısı sınırlıdır;
bu nedenle sabit alarm oranı altında değerlendirme (Jin ve Lee, 2026) ve
erken uyarı süresinin raporlanması (Moor vd., 2023), yalnızca AUROC\'a
göre daha anlamlı bilgi verir.

İlgili çalışmaların incelenmesi (Bölüm 2) üç noktayı göstermektedir. İlk
olarak, A→B ve B→A yönlerinde değerlendirme yapan çalışmalar vardır (Fu
vd., 2019; Jin ve Lee, 2026); dolayısıyla çift yönlü değerlendirme tek
başına bir yenilik değildir. İkinci olarak, taradığımız sınırlı sayıdaki
çalışma arasında, hedef hastanenin etiketsiz verisiyle eşik veya
kalibrasyonu uyarlayan ve sonucu sabit alarm bütçesi altında raporlayan
bir çalışma bulunmamaktadır. Üçüncü olarak, eksiklik göstergelerinin
katkısı veriye göre değişmektedir: PhysioNet\'te A ve B
birleştirildiğinde ablasyonda AUROC\'a katkı yalnızca 0,005 iken
(Shahnawaj vd., 2026), MIMIC-IV aşamasında 0,037\'dir (Jin ve Lee,
2026); ölçüm varlığının ve gecikmesinin açıkça modellenmesi gerektiği de
belirtilmektedir (Che vd., 2018; Jin ve Lee, 2026).


Bu çalışmanın amacı, PhysioNet/CinC 2019 A ve B kümelerinde hastaneler arası dağılım kayması altında sepsis erken uyarısı için tekrar üretilebilir ve sızıntısız bir değerlendirme protokolü kurmak, kaymanın kaynağını denetlemek ve bu kaynağa dayanan bir model geliştirmektir. Çalışmanın katkıları, bir ana bulgu ve onun pratik karşılığı olarak şöyle özetlenebilir:

-   **Ana bulgu:** İki hastaneyi ayıran farklar değişken düzeyinde denetlenmiştir. Gerçek bir birim karışıklığı yalnızca kalsiyumda bulunmuş; kayıt çözünürlüğü ve kesme sınırı farkları veriden parametre öğrenmeyen kurallarla düzeltilmiştir. Düzeltmeden sonra kalan ayrımın değişkenlerin değerlerinden değil ölçüm alışkanlığından (hangi ölçümün ne sıklıkla yapıldığı) geldiği ve bu alışkanlığı kodlayan özniteliklerin hastaneler arasında taşınmadığı gösterilmiştir.

-   **Bulgunun pratik karşılığı (v2):** Kendi modelimizin ilk sürümü (eksiklik farkındalıklı GRU-D) hedef hastanede temel GRU'dan ayırt edilemediği için, ikinci sürüm olarak ölçüm alışkanlığını kodlayan sütunları çıkarılmış LightGBM, birim uyumu ve hedefin etiketsiz verisiyle alarm eşiği uyarlamasını birleştiren v2 önerilmiş; her bileşen tek tek kapatılarak ablasyon yapılmıştır.

-   **Alarm bütçesine duyarlı değerlendirme:** Kaynak hastanede seçilen sabit eşiğin hedefte alarm oranını koruyamadığı ve fayda skorunun farklı alarm oranlarında karşılaştırıldığında yanıltıcı olabildiği gösterilmiş; modeller %2, %5 ve %10 eşit alarm bütçelerinde ayrıca karşılaştırılmıştır.

-   **Sızıntısız protokol:** Hasta düzeyinde, tabakalı ve dondurulmuş bir bölme ve kümeler arasında hasta kesişimi olmadığını her eğitimden önce doğrulayan bir kontrol kullanılmış; ön işleme parametreleri yalnızca eğitim verisinden öğrenilmiştir. A→B ve B→A yönlerinde 13 model ve uyarlama kolu, her biri 5 tohumla ve aynı aşırı öğrenme ölçütüyle (eğitim − doğrulama AUPRC ≤ 0,05) karşılaştırılmıştır. Saat düzeyindeki metriklere ek olarak yarışmanın fayda skoru, hasta düzeyinde zamanında yakalama ve özgüllük, 24 saat başına yanlış alarm, hasta gruplu bootstrap güven aralıkları ve McNemar testi raporlanmıştır.

-   **Açıklık:** Test kümesinin geliştirme sırasında görüldüğü ve ölçüm davranışı bulgusunun sonradan öne çıktığı açıkça belirtilmiş, test kilidinin tarihleri ve depo sürümleri verilmiştir (Bölüm 3.9).

Makalenin geri kalanı şöyle düzenlenmiştir: Bölüm 2'de ilgili çalışmalar incelenmiştir. Bölüm 3'te materyal ve metot, Bölüm 4'te bulgular, Bölüm 5'te tartışma ve sınırlılıklar, Bölüm 6'da sonuç ve gelecek çalışmalar sunulmuştur.


# 2 İlgili Çalışmalar
Bu bölümde PhysioNet/CinC 2019 verisini kullanan veya sepsis erken
uyarısında hastaneler arası genellemeyi ele alan çalışmalar
incelenmiştir. Çalışmalar; yarışma katılımcıları (2.1), hastaneler arası
ve dış doğrulama (2.2), son dönem derin modeller (2.3) ile eksik veri,
dağılım kayması ve alan uyarlaması (2.4) olarak gruplandırılmıştır.
Özetleri Tablo 1\'de verilmiştir. Çalışmalar farklı veri bölmeleri ve
metrikler kullandığından tablodaki değerler birbirleriyle doğrudan
karşılaştırılamaz.

**Tablo 1.** Sepsis erken uyarısı çalışmalarının özeti.

  -------------------------------------------------------------------------
  **Çalışma**    **Yöntem**        **Veri ve         **Başarım**
                                   değerlendirme**   
  -------------- ----------------- ----------------- ----------------------
  Firoozabadi ve Torbalanmış karar PhysioNet 2019;   Fayda (A/B/C): 0,335 /
  Babaeizadeh    ağaçları          A\'da eğitim,     0,268 / −0,226; gizli
  (2019)         topluluğu (15     B\'de doğrulama   test: 0,24 (39. sıra)
                 öznitelik)                          

  Fu vd. (2019)  LightGBM +        PhysioNet 2019;   AUROC: 0,744 (A→B),
                 XGBoost +         A→B, B→A, karışık 0,602 (B→A), 0,792
                 rastgele orman    A+B               (karışık); gizli test
                                                     fayda: 0,087

  Pou-Prom vd.   Rastgele orman +  A+B birleşik,     Doğrulama AUROC 0,809;
  (2019)         2 CNN, lojistik   %80/%20           gizli test fayda:
                 regresyonla                         0,266 (31/79)
                 topluluk                            

  Abromavičius   Gentle AdaBoost   PhysioNet 2019;   Gizli test fayda:
  ve Serackis    (YBÜ süresine     ayrım             0,014 (66. sıra);
  (2019)         göre üç model)    belirtilmemiş     AUROC raporlanmamış

  Moor vd.       Self-attention    5 YBÜ veri        AUROC 0,847 (iç),
  (2023)         derin model (+    tabanı, yaklaşık  0,761 (dış); erken
                 GRU, LightGBM,    156 bin YBÜ       uyarı 3,71 → 1,75
                 LASSO)            yatışı; iç ve dış saat\*
                                   doğrulama         

  Jin ve Lee     LSTM,             PhysioNet 2019 A  LSTM (6 sa): A\'da
  (2026)         Transformer;      ve B; hasta       eğitim: A testi 0,769,
                 yerel, FedAvg,    düzeyinde bölme;  B testi 0,715; B\'de
                 FedProx           A↔B               eğitim: B testi 0,810,
                                                     A testi 0,712 (AUROC)

  Shahnawaj vd.  Zamansal          A+B birleşik,     Test AUROC 0,826,
  (2026)         Transformer       hasta düzeyinde   AUPRC 0,169 (BiLSTM
                 kodlayıcı, Platt  %70/%15/%15       0,786 / 0,110; XGBoost
                 kalibrasyonu                        0,773 / 0,128)

  Wong vd.       Tescilli sepsis   Tek merkez,       AUROC 0,63; duyarlılık
  (2021)         modeli (dış       38.455 yatış      %33; sepsisli
                 doğrulama)                          yatışların %67\'si
                                                     işaretlenmedi
  -------------------------------------------------------------------------

\* Ön baskı sürümündeki değerler.

## 2.1 Yarışma Katılımcıları
Firoozabadi ve Babaeizadeh (2019), 15 öznitelik ve sepsis sınıfı için
1:37 yanlış sınıflama maliyeti kullanan, torbalanmış karar ağaçları
topluluğu önermiştir. Model A kümesinde eğitilmiş, B kümesinde
doğrulanmıştır. Fayda skoru A, B ve C kümelerinde sırasıyla 0,335, 0,268
ve −0,226 bulunmuş; gizli test kümesinde 0,24 (39. sıra) elde
edilmiştir. C kümesindeki düşük skor, önceki örneklerle ilişkinin
dikkate alınmamasına bağlanmıştır.

Fu vd. (2019), LightGBM, XGBoost ve rastgele ormanın ağırlıklı
topluluğunu kullanmıştır. Çevrimdışı değerlendirmede A→B yönünde AUROC
0,744, B→A yönünde 0,602 ve karışık A+B deneyinde 0,792 bulunmuştur; B→A
yönündeki belirgin düşüş, iki yönün simetrik olmadığını göstermektedir.
Gizli test kümesinde fayda skoru 0,087 olmuş (75/105), çevrimiçi
başarımın çevrimdışından düşük olması aşırı öğrenmeye bağlanmıştır.

Pou-Prom vd. (2019), 24 saatlik kayan pencereler üzerinde rastgele orman
ve iki tek katmanlı CNN\'i lojistik regresyonla birleştirmiştir. A ve B
birleştirilip %80/%20 bölünmüş; ayrımın hasta düzeyinde olup olmadığı
belirtilmemiştir. Birleşik doğrulama kümesinde AUROC 0,809 ve AUPRC
0,089 bulunmuş; gizli testte AUROC A, B ve C için 0,790, 0,807 ve 0,764
iken fayda skoru C kümesinde −0,318\'dir. Bu, AUROC\'un hastaneler
arasında göreli kararlı kalırken zamanlamaya duyarlı skorun C kümesinde
belirgin biçimde bozulabildiğini göstermektedir.

Abromavičius ve Serackis (2019), YBÜ\'de kalış süresine göre üç ayrı
Gentle AdaBoost karar ağacı topluluğu kullanmıştır. Resmî tam test
kümesinde fayda skoru 0,014 (66. sıra), C kümesinde −0,078 bulunmuştur.
AUROC raporlanmamış ve eğitim-test ayrımı anlatılmamıştır.

## 2.2 Hastaneler Arası ve Dış Doğrulama
Moor vd. (2023), beş YBÜ veri tabanından (yaklaşık 156 bin YBÜ yatışı)
derlenen veriyle self-attention tabanlı derin bir model geliştirmiş ve
GRU, LightGBM, LASSO lojistik regresyon ile klinik skorlarla
karşılaştırmıştır. Yarışma verisinden yalnızca B kümesi (Emory)
kullanılmıştır. İç doğrulamada AUROC 0,847, dış doğrulamada 0,761
bulunmuştur. Sabit %80 duyarlılıkta erken uyarı süresi 3,71 saatten 1,75
saate düşmüştür; yani dış doğrulamada erken uyarı süresi, kesinlikten
daha fazla kötüleşmiştir. Sayılar ön baskı sürümünden alınmıştır.

Wong vd. (2021), yaygın biçimde uygulanan tescilli bir sepsis modelini
tek bir akademik tıp merkezinde (38.455 yatış) dış doğrulamıştır. AUROC
0,63, duyarlılık %33 bulunmuş, sepsisli yatışların %67\'si
işaretlenmemiş, yatışların %18\'inde uyarı üretilmiştir. Bu çalışma,
geliştirici tarafından bildirilen başarımın başka bir hastanede
korunmayabildiğini gösteren klinik bir örnektir. Aynı modelin güncel
sürümünün acil servisteki dış doğrulamasında da iki model sürümünün,
vakaların üçte ikisinde klinik ekibi hasta zaten sepsis tedavisi alırken
uyardığı bildirilmiştir (Currey ve Tarabichi, 2025).

Rockenschaub vd. (2023), dört YBÜ veri kaynağında derin öğrenme tabanlı
erken uyarı modellerini incelemiştir. Modellerin başarımı yeni
hastanelerde bazen 0,200\'e varan oranda düşmüş; eğitimde birden fazla
veri kaynağı kullanmak bu düşüşü hafifletmiş, genellenebilirliği
artırmaya yönelik özel yöntemler ise başarımı belirgin biçimde
iyileştirmemiştir.

Jin ve Lee (2026), PhysioNet/CinC 2019 A ve B kümelerinde LSTM ve
Transformer modellerini yerel eğitim, FedAvg ve FedProx ile
karşılaştırmıştır. Veri her hastane içinde hasta düzeyinde bölünmüş,
ICULOS çıkarılmış, eşik doğrulama kümesinde seçilip dondurulmuştur.
Değerlendirme A→B ve B→A yönlerindedir. 6 saatlik ufukta, A kümesinde
eğitilen LSTM A testinde AUROC 0,769, B testinde 0,715; B kümesinde
eğitilen LSTM B testinde 0,810, A testinde 0,712 bulunmuştur. Sabit
alarm oranı (%5) altında tespit oranı ve erken uyarı süresi yalnızca
MIMIC-IV aşamasında raporlanmıştır; PhysioNet aşamasında AUROC ve AUPRC
verilmiştir. Yazarlar, ikinci aşamanın gerçek çok merkezli doğrulama
olmadığını, etiketlerin gürültülü olabileceğini ve ölçüm
varlığı/gecikmesinin açıkça modellenmesi gerektiğini belirtmiştir.
MIMIC-IV aşamasında ikili eksiklik göstergeleri eklenmesi AUROC\'u
0,037, AUPRC\'yi 0,014 artırmıştır. Federatif eğitim, iki hastanenin
etiketli verisini kullanır; hedef hastanenin yalnızca etiketsiz
verisiyle uyarlama içermez.

## 2.3 Son Dönem Derin Modeller
Shahnawaj vd. (2026), A ve B kümelerini birleştirip hasta düzeyinde
%70/%15/%15 bölerek, 12 saatlik pencere ve 92 öznitelikle (eksiklik
göstergeleri dahil) zamansal bir Transformer kodlayıcı eğitmiştir. Test
kümesinde AUROC 0,8264 ve AUPRC 0,1686 bulunmuş; BiLSTM-dikkat için
0,7859 / 0,1098, XGBoost için 0,7731 / 0,1278\'dir. Platt kalibrasyonu
beklenen kalibrasyon hatasını (ECE) 0,3154\'ten 0,0017\'ye düşürmüştür;
modern sinir ağlarının kalibrasyonunun ayrıca ele alınması gerektiği
bilinmektedir (C. Guo vd., 2017). Doğru pozitif septik hastalarda
ortanca uyarı süresi 46,5 saat olarak bildirilmiştir. Ablasyonda
eksiklik göstergeleri çıkarıldığında AUROC yalnızca 0,005 düşmüştür. A
ve B birleştirildiğinden hastaneler arası değerlendirme yoktur; ICULOS
girdidir ve uyarı eşiği ile alarm bütçesi altında uyarı süresi
tanımlanmamıştır.

## 2.4 Eksik Veri, Dağılım Kayması ve Alan Uyarlaması
Klinik zaman serilerinde ölçümler düzensiz aralıklarla alınır ve eksik
değerler rastgele değildir. Lipton vd. (2016), RNN\'lerin ikili eksiklik
göstergelerini kullanarak eksik veriyi doğrudan modellediğinde AUC ve
F1\'in iyileştiğini; yalnızca eksiklik desenleriyle eğitilen modellerde,
bazı hastalıklar için hangi testlerin istendiğinin test sonuçlarının
kendisi kadar tahmin gücü taşıdığını göstermiştir. Che vd. (2018), bu
fikri GRU-D modeliyle ileri taşımış; eksik girdileri son gözlenen değer
ile popülasyon ortalaması arasında, geçen süreye bağlı olarak çürüten
bir mekanizma önermiştir. Bu çalışmanın H1 hipotezi bu iki çalışmaya
dayanmaktadır.

Sağlıkta veri kayması üzerine yapılan derlemeler, sorunun çözülmüş
olmaktan uzak olduğunu göstermektedir. L. L. Guo vd. (2021), zamansal
kayma üzerine sistematik derlemelerinde kaymanın çoğunlukla
kalibrasyonda ya da ayırt edicilikte bozulma olarak ölçüldüğünü,
kalibrasyon bozulmasının daha yaygın olduğunu ve azaltma stratejilerinin
kalibrasyonu korumada başarılı olsa da ayırt ediciliği korumada aynı
ölçüde başarılı olmadığını bildirmiştir. dos Santos Silva vd. (2025), 32
çalışmayı inceledikleri güncel derlemede, önerilen yaklaşımlar arasında
hiçbirinin farklı kullanım durumlarında genel geçer çıkmadığını
belirtmiştir. L. L. Guo vd. (2022) ise zamansal kayma altında alan
genelleme ve etiketsiz alan uyarlama yöntemlerinin standart eğitime göre
anlamlı bir iyileşme sağlamadığını bulmuştur.

Zaman serileri için etiketsiz alan uyarlaması alanında Purushotham vd.
(2017), varyasyonel tekrarlayan bir sinir ağı üzerine kurulu ve alanlar
arasında değişmeyen zamansal ilişkileri yakalamak için çekişmeli
eğitilen VRADA modelini önermiştir. Sun ve Saenko (2016) ise kaynak ve
hedef alanın gizli temsillerinin kovaryanslarını hizalayan Deep CORAL
yöntemini geliştirmiştir. Önsel olasılık (sepsis oranı) kayması için
Saerens vd. (2002), hedef alanın etiketsiz verisinden sınıf oranını EM
algoritmasıyla kestirip sınıflayıcı çıktılarını düzelten bir yöntem
önermiştir. Ragab vd. (2023), zaman serisi alan uyarlaması yöntemlerini
karşılaştırdıkları AdaTime çalışmasında, hiperparametre seçiminde hedef
etiketlerin kullanılmasının etiketsiz uyarlama varsayımını bozduğunu
vurgulamıştır; bu çalışmada model seçimi bu nedenle yalnızca kaynak
hastanenin verisiyle yapılmıştır.

## 2.5 Değerlendirme
Tablo 2, incelenen yarışma ve derin model çalışmalarını bu çalışmanın
odaklandığı boyutlara göre özetlemektedir. Makalelerde raporlanan
bilgiye göre hazırlanmıştır; \"Belirtilmemiş\", ilgili bilginin makalede
bulunmadığını gösterir.

**Tablo 2.** Çalışmaların hastaneler arası değerlendirme boyutlarına
göre karşılaştırması.

  --------------------------------------------------------------------------------
  **Çalışma**     **Hasta         **Hastaneler    **Etiketsiz hedef **Alarm
                  düzeyinde       arası (A↔B)**   uyarlaması**      bütçeli erken
                  bölme**                                           uyarı süresi**
  --------------- --------------- --------------- ----------------- --------------
  Firoozabadi ve  Belirtilmemiş   A\'da eğitim,   Yok               Yok
  Babaeizadeh                     B\'de doğrulama                   
  (2019)                                                            

  Fu vd. (2019)   Belirtilmemiş   A→B ve B→A      Yok               Yok

  Pou-Prom vd.    Belirtilmemiş   Yok (A+B        Yok               Yok
  (2019)                          birleşik)                         

  Abromavičius ve Belirtilmemiş   Belirtilmemiş   Yok               Yok
  Serackis (2019)                                                   

  Moor vd. (2023) ---             Dış doğrulama   Yok               Sabit %80
                                  (5 veri tabanı)                   duyarlılıkta
                                                                    süre

  Jin ve Lee      Evet            A→B ve B→A      Yok (federatif,   Yalnızca
  (2026)                                          etiketli)         MIMIC-IV
                                                                    aşamasında

  Shahnawaj vd.   Evet (rastgele) Yok (A+B        Yok               Tanımlı değil
  (2026)                          birleşik)                         

  Bu çalışma      Evet (tabakalı, A→B ve B→A      Eşik,             %5 alarm
                  dondurulmuş)                    kalibrasyon,      bütçesinde
                                                  normalizasyon,    saat ve hasta
                                                  CORAL, önem       düzeyinde;
                                                  ağırlıklandırma   fayda skoru,
                                                                    erken uyarı
                                                                    süresi
  --------------------------------------------------------------------------------

\-\-\-: Bu bilgi makaleden doğrulanamadı.

Tablodan çıkan sonuç şudur: hasta düzeyinde bölme ve A↔B değerlendirmesi
birkaç çalışmada vardır (Fu vd., 2019; Jin ve Lee, 2026); ancak hedef
hastanenin etiketsiz verisiyle eşik veya kalibrasyon uyarlaması ve sabit
alarm bütçesi altında değerlendirme, taradığımız çalışmalarda PhysioNet
2019 A/B kayması için birlikte ele alınmamıştır. Bu çalışma bu boşluğu
hedeflemektedir.


# 3 Materyal ve Metot

## 3.1 Veri ve Bölme

PhysioNet/CinC 2019 verisindeki iki hastane sistemi kullanılmıştır: A (20.336 hasta) ve B (20.000 hasta); toplam yaklaşık 1,55 milyon saatlik kayıt (Reyna vd., 2020). Her deneyde model bir hastanede (kaynak) eğitilip öteki hastanede (hedef) test edilmiştir; iki yön A→B ve B→A'dır. Bölme hasta düzeyinde ve tabakalı yapılmış, bir kez üretilip dondurulmuştur. Kümeler Tablo 3'te verilmiştir. Etiket saat düzeyindedir; saatlik sepsis oranı kaynak A'da %2,15, hedef B'de %1,41, hedef A'da (B→A) %2,17'dir.

**Tablo 3.** Veri kümeleri (hasta sayıları A→B yönü için).

| Küme | Hastane | Pay | Hasta (A→B) | Kullanım |
|:--|:--|:--|--:|:--|
| Eğitim | Kaynak | %70 | 14.235 | Model eğitimi |
| Doğrulama | Kaynak | %15 | 3.050 | Erken durdurma, hiperparametre seçimi, alarm eşiği |
| Kaynak içi test | Kaynak | %15 | 3.051 | Aynı hastanede başarım (yalnızca raporlama) |
| Adaptasyon | Hedef | %30 | 6.000 | Etiketsiz uyarlama; etiketleri hiç okunmaz |
| Hedef test | Hedef | %70 | 14.000 | Hastaneler arası başarım (yalnızca raporlama) |

Kümeler arası kesişim kontrolü her eğitim koşusunun başında çalışmakta, ortak hasta bulunursa koşu durdurulmaktadır. Bütün küme çiftlerinde ortak hasta sayısı 0'dır (Tablo 14).

## 3.2 Birim ve Ölçek Denetimi

Kaynak ile hedefin etiketsiz verisini ayırt etmek üzere eğitilen alan sınıflayıcısı iki hastaneyi AUROC 0,999 ile ayırdığından, bu ayrımın bir veri hatasından (birim veya ölçek farkı) gelip gelmediği denetlenmiştir. Denetim yalnızca hiçbir yönde test kümesinde bulunmayan 4.000 A ve 4.000 B hastasıyla, etiketler okunmadan yapılmıştır. Her değişken için iki hastanede ölçüm oranı, yüzdelikler, ondalık basamak sayısı, tam sayı oranı ve medyan oranı hesaplanmış; medyan oranı bilinen klinik birim çarpanlarına (örneğin kalsiyum için mg/dL ↔ mmol/L, 4,008) yakın olan değişkenler işaretlenmiştir. Ayrıca hasta gruplu 3 katlı çapraz doğrulamayla LightGBM alan sınıflayıcıları eğitilmiştir: bütün değişkenlerle, yalnızca statik değişkenlerle, yalnızca 34 değişkenin "ölçüldü mü" göstergesiyle ve her değişken için yalnızca ölçüldüğü saatlerdeki değeriyle. Son ölçüm eksiklikten bağımsızdır ve birim ya da çözünürlük farkını, ölçüm sıklığı farkından ayırır.

Denetimin bulgularına göre (Bölüm 4.1) her iki hastaneye aynı biçimde uygulanan ve veriden parametre öğrenmeyen şu uyumlaştırma kuralları tanımlanmıştır: değerlerin iki hastanenin kaba olanı olan ortak çözünürlüğe yuvarlanması; yaşın tam sayıya indirilip 89'da kesilmesi; PTT'nin 150'de kesilmesi; HospAdmTime'ın 0 ile sınırlanması; 2,5'in altındaki kalsiyum değerlerinin (iyonize kalsiyum, mmol/L; totale güvenilir biçimde çevrilemez) eksik sayılması; FiO2'nin yüzde girilmiş değerlerinin kesre çevrilmesi ve 0,21–1 dışındaki değerlerin eksik sayılması; bilinen bir birim çarpanına uymayan TroponinI'nın çıkarılması.

## 3.3 Ön İşleme ve Öznitelikler

Ön işleme parametreleri (z-skor ortalaması ve standart sapması, kırpma sınırları, ileri doldurma) yalnızca eğitim hastalarından öğrenilmiştir ve dönüşüm nedenseldir: her saatte yalnızca o saate kadar gelen bilgi kullanılır. Derin modeller için her saatte 108 öznitelik üretilmiştir: 37 standartlaştırılmış değer, 3 ikili sütun, 34 "gözlendi" göstergesi ve 34 "son ölçümden bu yana geçen süre" sütunu. Ağaç ve diğer klasik modeller için bunlara ek olarak her değişkenin son 6 saatteki ortalaması, en küçük ve en büyük değeri, değişimi ve ölçüm sayısı hesaplanmıştır (278 öznitelik). "Davranışsız" sürümde hastanenin ölçüm alışkanlığını kodlayan 102 sütun (gözlendi göstergesi, son ölçüm süresi, 6 saatlik ölçüm sayısı) çıkarılmıştır (176 öznitelik). Birim uyumu açık olduğunda kurallar ham kayda, ön işlemeden önce uygulanır.

## 3.4 Modeller

Karşılaştırılan modeller ve kollar Tablo 4'te verilmiştir. Kendi modelimizin ilk sürümü, GRU-D tarzı girdi ve gizli durum çürümesi kullanan eksiklik farkındalıklı grud modelidir (Che vd., 2018). Ağaç modelleri için LightGBM (Ke vd., 2017) kullanılmıştır.

**Tablo 4.** Karşılaştırılan modeller ve uyarlama kolları.

| Model | Açıklama | Rol |
|:--|:--|:--|
| gru | Nedensel (tek yönlü) GRU, 108 öznitelik | Derin öğrenme temel modeli |
| gru_ozelliksiz | Aynı GRU, eksiklik göstergeleri çıkarılmış (40 öznitelik) | Ablasyon |
| gru_maskdrop | GRU; eğitimde gösterge sütunları hasta başına 0,5 olasılıkla sıfırlanıyor | Kendi model adayı |
| grud | GRU-D: girdi ve gizli durum çürümesi | Kendi model v1 |
| grud_decaysiz | GRU-D, çürüme mekanizmaları kapalı | Ablasyon |
| gru_coral | GRU + Deep CORAL; hedefin etiketsiz verisiyle gizli temsil hizalama (λ = 10, 100, 1000) | Etiketsiz uyarlama |
| gbm | LightGBM, 278 öznitelik | Ağaç temel modeli (en güçlü temel yöntem) |
| gbm_davranissiz | LightGBM, ölçüm davranışı sütunları çıkarılmış (176 öznitelik) | Ölçüm davranışı testi |
| gbm_davranissiz_iw | gbm_davranissiz + önem ağırlıklandırma | Etiketsiz uyarlama |
| lr, rf, et, mlp | Lojistik regresyon, rastgele orman, ExtraTrees, çok katmanlı algılayıcı; 278 öznitelik | Ek temel modeller |
| **v2** | gbm_davranissiz + birim uyumu + etiketsiz eşik uyarlaması | **Kendi model v2** |

## 3.5 Kendi Model v2 ve Ablasyon

v2 üç özgün bileşenden oluşur: (1) birim uyumu (Bölüm 3.2), (2) ölçüm davranışı sütunlarının çıkarılması ve (3) etiketsiz eşik uyarlaması (Bölüm 3.7). Ablasyonda her bileşen tek tek kapatılmıştır: v2 − uyum, v2 − davranış çıkarma (bütün 278 öznitelik) ve v2 − eşik uyarlaması (doğrulama eşiği). En güçlü temel yöntem, hedef testte en yüksek AUROC'u veren ve hiçbir bileşeni içermeyen gbm modelidir; birim uyumlu ve uyumsuz iki sürümü de raporlanmıştır. Bütün kollar aynı bölmeyle, aynı LightGBM ayarlarıyla (4 yaprak, en az 5000 örnekli yapraklar, L2 = 10, öğrenme oranı 0,05, en fazla 300 tur), aynı erken durdurma kuralıyla (doğrulama AUPRC'si, 5 kontrol noktası sabır, eğitim − doğrulama farkı ≤ 0,05) ve aynı 5 tohumla eğitilmiştir. Kollar yalnızca açılan ya da kapatılan bileşende ayrılır.

## 3.6 Aşırı Öğrenme Önlemleri ve Model Seçimi

Bütün modeller aynı bölmeyle, aynı 5 tohumla (0–4) ve iki yönde eğitilmiştir. Uygulanan önlemler şunlardır:

-   **Erken durdurma:** Doğrulama AUPRC'sine göre, sabır 5 epoch (ağaç modellerinde 5 kontrol noktası).

-   **Dropout ve weight decay:** Dropout 0,2; AdamW (Loshchilov ve Hutter, 2017) ile weight decay 0,3. Weight decay 1e-4 ile 2,0 arasında yalnızca doğrulama kümesinde tarandı.

-   **Veri artırma yalnızca eğitimde:** Gürültü, ölçekleme ve ofset (Iwana ve Uchida, 2021) yalnızca eğitim girdilerine uygulandı; doğrulamada fayda göstermediği için ana modele alınmadı.

-   **Ağaç ve klasik modeller:** LightGBM'de sığ ağaçlar ve güçlü düzenlileştirme; diğer modellerde küçük bir düzenlileştirme ızgarası. Ayarlar yalnızca eğitim ve doğrulamayla seçildi.

-   **Ölçüt:** Eğitim − doğrulama AUPRC farkı ≤ 0,05 olan epoch ya da kontrol noktaları arasından en yüksek doğrulama AUPRC'si seçilir. Bu bir seçim kuralıdır: modeli ezberleme başlamadan önceki noktada durdurur.

## 3.7 Alarm Eşiği ve Etiketsiz Uyarlama

Alarm eşiği, doğrulama saatlerinin %5'i alarm üretecek şekilde belirlenmiştir (alarm bütçesi). Etiketsiz eşik uyarlamasında eşik, hedef hastanenin etiketsiz adaptasyon kümesindeki skorların %95 yüzdeliğine çekilir; böylece hedefte de saatlerin yaklaşık %5'i alarm verir. Olasılık kalibrasyonu için kaynak doğrulamasında Platt ölçekleme yapılmış, hedefin etiketsiz verisinden EM ile sepsis oranı kestirilerek önsel olasılık düzeltmesi uygulanmıştır (Saerens vd., 2002). Hastane bazlı normalizasyonda 34 ölçülen değişken hedef hastanenin etiketsiz istatistikleriyle standartlaştırılmıştır. Deep CORAL'da (Sun ve Saenko, 2016) her eğitim adımında hedeften etiketsiz hastalar alınarak gizli temsillerin kovaryansları hizalanmıştır. Önem ağırlıklandırmada kaynak ile hedefi ayırt eden bir alan sınıflayıcısı eğitilmiş ve kaynak satırları hedefe benzerlikleriyle ağırlıklandırılmıştır. Hiçbir yöntemde hedef etiketleri ne parametre kestirmek ne de yöntem seçmek için kullanılmamıştır (Ragab vd., 2023).

**Eşit alarm bütçesi analizi.** Eşik kaynak hastanede seçildiğinde hedefte gerçekleşen alarm oranı kendiliğinden değişir; farklı alarm oranlarındaki iki modelin fayda ve yakalama farkı, model farkıyla bütçe farkını birbirine karıştırır. Bu nedenle v2 ile en güçlü temel yöntem (gbm) ayrıca %2, %5 ve %10 alarm bütçelerinde karşılaştırılmıştır. Her b bütçesi için iki eşik kaynağı kullanılmıştır: hedef eşiği (hedefin etiketsiz adaptasyon skorlarının 1 − b yüzdeliği; iki model hedefte yaklaşık aynı oranda alarm verir) ve doğrulama eşiği (kaynak doğrulama skorlarının 1 − b yüzdeliği). Analiz yeniden eğitim içermez; Bölüm 3.5'teki kollarla kaydedilmiş skorlar kullanılmış, hedef etiketleri yalnızca raporlamada kullanılmıştır (`scripts/14_alarm_butcesi.py`).

## 3.8 Değerlendirme

AUROC ve AUPRC saat düzeyinde hesaplanmıştır; AUPRC pozitif oranına bağlı olduğundan pozitif oranı da verilmiştir. Alarm eşiğinde sınıf bazında precision, recall ve F1 ile macro ve weighted ortalamalar, karışıklık matrisi ve kalibrasyon için ECE ve Brier skoru raporlanmıştır.

Hasta düzeyinde dört ölçü kullanılmıştır. **Fayda skoru**, yarışmanın normalize fayda skorudur (Reyna vd., 2020): SepsisLabel sepsis başlangıcından (t~sepsis~) 6 saat önce 1 olur; doğru alarmın faydası t~sepsis~ − 12'den t~sepsis~ − 6'ya kadar 0'dan 1'e çıkar ve t~sepsis~ + 3'te 0'a iner, t~sepsis~ − 6'dan sonra kaçırılan her saat −2'ye kadar cezalandırılır, sepsis olmayan hastada her yanlış alarm −0,05'tir; toplam "hiç alarm vermemek" 0, "en iyi" 1 olacak şekilde normalize edilir. **Zamanında yakalama**, septik hastalardan [t~sepsis~ − 12, t~sepsis~ + 3] saat aralığında en az bir alarm alanların oranıdır; **erken uyarı süresi** bu aralıktaki ilk alarmın t~sepsis~'ten kaç saat önce olduğudur. **Hasta özgüllüğü**, hiç alarm almayan sepsissiz hastaların oranıdır; ayrıca sepsissiz hastalarda 24 saat başına yanlış alarm sayısı verilmiştir.

Bütün sonuçlar 5 tohumun ortalaması ± standart sapmasıdır. Belirsizlik için hasta gruplu bootstrap (Efron ve Tibshirani, 1994; B = 1000; hastalar yerine koyularak örneklenir, her tekrarda 5 tohumun ortalaması alınır) ile %95 güven aralıkları (GA) hesaplanmıştır. İki model, aynı bootstrap örnekleri üzerinde farkları alınarak eşleştirilmiş biçimde karşılaştırılmış; iki yönlü p değeri farkın sıfırın iki yanında kalan payından hesaplanmıştır. Ek olarak hasta düzeyinde doğru sınıflandırma (septik ve zamanında yakalandı; sepsissiz ve hiç alarm yok) üzerinden her tohumda kesin binom McNemar testi (McNemar, 1947) uygulanmıştır.

## 3.9 Test Kilidi

Model, alarm eşiği ve hiperparametre seçimleri yalnızca kaynak hastanenin doğrulama kümesi (eşik uyarlaması ve kalibrasyon için ek olarak hedef hastanenin etiketsiz adaptasyon kümesi) kullanılarak yapılmıştır; ön işleme parametreleri yalnızca eğitim hastalarından öğrenilmiş, birim uyumu kuralları test dışı hastaların etiketsiz dağılımlarından belirlenmiştir. Kaynak içi test ve hedef test kümeleri hiçbir seçimde girdi olarak kullanılmamıştır. Bununla birlikte, eğitim betiği her koşuda test sonuçlarını da yazdığından **test sonuçları geliştirme sürecinde araştırmacılar tarafından görülmüş** ve hangi deney kollarının deneneceğine, hangi bulgunun öne çıkarılacağına dair kararlar bu bilgiyle verilmiştir. gbm_davranissiz kolu gbm ile birlikte sonuçlar görülmeden tasarlanmış, ancak ölçüm davranışı bulgusunun ana katkı olarak öne çıkarılması sonuçlar görüldükten sonra olmuştur. v2 de hedef test sonuçları daha önce görülmüş bileşenlerden oluşturulmuştur; bu nedenle v2 ile temel yöntemin karşılaştırması önceden belirlenmiş bir değerlendirme değildir. Test sonuçları iyimser olabilir. Önlem olarak bütün kollar ve desteklenmeyen hipotezler raporlanmış, yapılandırma dondurulmuş ve bulgunun bağımsız bir veri kaynağında doğrulanması planlanmıştır (Bölüm 4.9 ve 6).

**Kilit tarihleri ve depo sürümleri.** Hasta düzeyindeki bölme 2 Kasım 2026'da dondurulmuştur (commit 120bf16). Birim uyumu kuralları, v2'nin tanımı, ablasyon kolları ve değerlendirme kodu 2 Aralık 2026'da dondurulmuş ve test kilidi belgesi (`docs/test_kilidi.md`) aynı sürümde depoya eklenmiştir (commit 58532a4). Bölüm 4.2, 4.4 ve 4.6'daki sonuçlar bu yapılandırmayla üretilmiş; web uygulamasındaki model ağırlıkları 3 Aralık 2026'da paketlenmiştir (commit 9ad83b5). Kilitten sonra model, öznitelik, eşik kuralı ya da hiperparametre değiştirilmemiştir. Eşit alarm bütçesi analizi (Bölüm 4.5) kilitten sonra, danışman isteğiyle 18 Aralık 2026'da eklenmiştir (commit fcf5c25); kayıtlı skorları yeniden değerlendirdiği için sonradan yapılmış (post hoc) bir analiz olarak okunmalıdır.



# 4 Bulgular

## 4.1 Birim ve Ölçek Denetimi

Tablo 5, alan sınıflayıcısının düzeltme öncesi ve sonrası sonuçlarını vermektedir. Düzeltme öncesinde yalnızca yaş, hastaneyi 0,975 AUROC ile ayırmaktadır; oysa iki hastanenin yaş dağılımı çok benzerdir (medyan 65 ve 63). Ayrımın nedeni kayıt biçimidir: A yaşı iki ondalıkla (en çok 88,99), B tam sayı olarak (en çok 100) kaydetmektedir. Benzer çözünürlük farkları vücut sıcaklığında (A'da Fahrenheit'tan çevrilmiş iki ondalık, B'de bir ondalık), HCO3, BaseExcess ve SaO2'de (A tam sayı, B bir ondalık) ve kreatinin ile laktatta bulunmuştur. Gerçek bir birim karışıklığı yalnızca kalsiyumda görülmüştür: B'deki kalsiyum değerlerinin bir bölümü 1,1 civarındadır (iyonize kalsiyum, mmol/L), geri kalanı total kalsiyumdur (mg/dL, medyan 8,2) (Şekil 1). TroponinI'nın medyanı B'de A'nınkinin yaklaşık 1/20'sidir ve bilinen bir birim çarpanına uymamaktadır. PTT A'da 150'de kesilmekte, FiO2'de B'de geçersiz değerler (−50, 2) bulunmaktadır.

**Tablo 5.** Alan sınıflayıcısı (A ile B'yi ayırt etme) AUROC değerleri, birim uyumu öncesi ve sonrası. Son bölümde değişken yalnızca ölçüldüğü saatlerde, yalnızca değeriyle kullanılmıştır (eksiklikten bağımsız).

| Girdi | Öncesi | Sonrası |
|:--|--:|--:|
| Bütün değişkenler | 0,999 | 0,999 |
| Yalnızca statik ve ikili değişkenler | 0,968 | 0,782 |
| Yalnızca ölçüm maskesi (34 "ölçüldü mü" göstergesi, değer yok) | 0,870 | 0,870 |
| *Tek değişken, yalnızca değer:* Age | 0,975 | 0,551 |
| SaO2 | 0,953 | 0,692 |
| Creatinine | 0,935 | 0,547 |
| BaseExcess | 0,903 | 0,618 |
| Temp | 0,837 | 0,564 |
| HCO3 | 0,837 | 0,548 |
| TroponinI | 0,786 | çıkarıldı |
| Calcium | 0,656 | 0,563 |

Düzeltmeden sonra hiçbir değişkenin değeri hastaneleri 0,70'ten iyi ayırmamaktadır (en yüksek HospAdmTime 0,694 ve SaO2 0,692). Bütün değişkenlerle AUROC'un 0,999 kalmasının nedeni ölçüm alışkanlığıdır: hiçbir değere bakmadan yalnızca hangi değişkenin hangi saatte ölçüldüğü bilgisi 0,870 vermektedir. Örneğin HCO3 tek başına 0,909 ile ayırmaktadır, çünkü B onu saatlerin yalnızca %0,2'sinde ölçmektedir (A'da %8,1); ölçüldüğü saatlerde değeri ise yalnızca 0,548 ile ayırmaktadır. Kan gazı değişkenleri A'da çok daha sık ölçülmekte, EtCO2 yalnızca B'de bulunmaktadır. Kalan ayrım bir veri hatası değil, iki hastanenin klinik uygulama farkıdır ve hastaneler arası kaymanın kendisidir. A'daki SaO2 değerlerinin 50–90 arasındaki uzun kuyruğu (muhtemelen venöz örnekler) da düzeltilemeyen bir tanım farkı olarak raporlanmıştır.

![](img/hist1.png){width="6.3in"}

**Şekil 1.** Test dışı 4.000 A ve 4.000 B hastasında değişken dağılımları (birim uyumu öncesi; ilk 20 değişken). Calcium'da B'nin 1,1 civarındaki ikinci tepesi (iyonize kalsiyum) ve SaO2'de A'nın uzun düşük kuyruğu görülmektedir.

## 4.2 Düzeltilmiş Veriyle Eğitim, Doğrulama ve Test Sonuçları

Ana modeller birim uyumu açık olarak aynı bölme, ayarlar ve 5 tohumla yeniden eğitilmiştir (Tablo 6). Aşırı öğrenme ölçütü 50 koşunun 50'sinde sağlanmıştır. Hastaneler arası geçişte AUROC, kaynak içi testten hedef teste A→B yönünde en fazla 0,027 (GRU), B→A yönünde 0,081–0,091 düşmektedir. Hedef hastanede AUROC'ta en iyi model gbm, AUPRC'de gbm_davranissiz'dır.

**Tablo 6.** Birim uyumlu veriyle eğitim, doğrulama ve test sonuçları (AUROC / AUPRC; 5 tohum ortalaması, hedef testte ± standart sapma).

| Model | Yön | Eğitim | Doğrulama | Kaynak içi test | Hedef test | Eğitim − doğr. AUPRC |
|:--|:--|:--|:--|:--|:--|--:|
| gbm | A→B | 0,837 / 0,140 | 0,800 / 0,091 | 0,815 / 0,108 | 0,815 ± 0,001 / 0,072 ± 0,003 | 0,049 |
| gbm_davranissiz | A→B | 0,835 / 0,144 | 0,794 / 0,095 | 0,810 / 0,114 | 0,809 ± 0,001 / 0,091 ± 0,002 | 0,049 |
| gru | A→B | 0,852 / 0,133 | 0,790 / 0,096 | 0,799 / 0,102 | 0,773 ± 0,012 / 0,075 ± 0,007 | 0,037 |
| grud | A→B | 0,843 / 0,131 | 0,790 / 0,090 | 0,800 / 0,101 | 0,771 ± 0,011 / 0,072 ± 0,004 | 0,042 |
| lr | A→B | 0,815 / 0,117 | 0,771 / 0,091 | 0,791 / 0,098 | 0,764 ± 0,000 / 0,077 ± 0,000 | 0,026 |
| gbm | B→A | 0,874 / 0,169 | 0,857 / 0,130 | 0,844 / 0,156 | 0,763 ± 0,004 / 0,083 ± 0,003 | 0,039 |
| gbm_davranissiz | B→A | 0,865 / 0,159 | 0,844 / 0,118 | 0,831 / 0,143 | 0,761 ± 0,003 / 0,085 ± 0,003 | 0,041 |
| gru | B→A | 0,882 / 0,157 | 0,854 / 0,125 | 0,830 / 0,156 | 0,742 ± 0,007 / 0,078 ± 0,002 | 0,032 |
| grud | B→A | 0,876 / 0,148 | 0,854 / 0,112 | 0,827 / 0,142 | 0,747 ± 0,004 / 0,076 ± 0,005 | 0,036 |
| lr | B→A | 0,841 / 0,143 | 0,841 / 0,103 | 0,822 / 0,147 | 0,731 ± 0,000 / 0,067 ± 0,000 | 0,041 |

Saatlik sepsis oranı hedef B'de %1,41, hedef A'da %2,17'dir; rastgele bir modelin AUPRC'si bu orana eşittir. Lojistik regresyon deterministik olduğundan tohumlar arası sapması sıfırdır.

Birim uyumu, hedef test sonuçlarını AUROC'ta en fazla ±0,010, AUPRC'de en fazla ±0,006 değiştirmiştir (Tablo 7); değişimler tohumlar arası değişkenlikle aynı büyüklüktedir. Bu nedenle birim uyumu yalnızca ana modeller için yeniden koşulmuş, diğer kollar (Tablo 4) düzeltme öncesi veriyle raporlanmıştır. Ölçüm davranışı sütunlarını çıkarmanın hedef AUPRC'ye etkisi (gbm_davranissiz − gbm) A→B yönünde +0,021'den +0,019'a inerek korunmuş, B→A yönünde ise +0,010'dan +0,002'ye düşmüştür.

**Tablo 7.** Birim uyumu öncesi ve sonrası hedef test sonuçları (5 tohum ortalaması).

| Model | Yön | AUROC öncesi | AUROC sonrası | AUPRC öncesi | AUPRC sonrası |
|:--|:--|--:|--:|--:|--:|
| gbm | A→B | 0,814 | 0,815 | 0,071 | 0,072 |
| gbm_davranissiz | A→B | 0,809 | 0,809 | 0,092 | 0,091 |
| gru | A→B | 0,763 | 0,773 | 0,073 | 0,075 |
| grud | A→B | 0,773 | 0,771 | 0,071 | 0,072 |
| lr | A→B | 0,754 | 0,764 | 0,074 | 0,077 |
| gbm | B→A | 0,759 | 0,763 | 0,077 | 0,083 |
| gbm_davranissiz | B→A | 0,759 | 0,761 | 0,087 | 0,085 |
| gru | B→A | 0,739 | 0,742 | 0,076 | 0,078 |
| grud | B→A | 0,745 | 0,747 | 0,075 | 0,076 |
| lr | B→A | 0,732 | 0,731 | 0,069 | 0,067 |

## 4.3 Kendi Modelin İlk Sürümü (GRU-D) ve Diğer Kollar

Kendi modelimizin ilk sürümü olan eksiklik farkındalıklı GRU-D, hedef testte temel GRU'dan ayırt edilememiştir (A→B 0,771'e karşı 0,773, B→A 0,747'ye karşı 0,742 AUROC). Düzeltme öncesi veriyle yapılan diğer kolların sonuçları da benzerdir: gösterge sütunlarını rastgele sıfırlayan maskdrop ve çürümesiz GRU-D, GRU'dan tohumlar arası değişkenlik içinde ayrılmıştır. GRU'da ölçüm göstergelerini çıkarmak (gru_ozelliksiz) hedef AUPRC'yi A→B yönünde düşürmüş (0,073 → 0,065), B→A yönünde artırmıştır (0,076 → 0,081). Bu sonuçlar, eksiklik bilgisini model içinde daha iyi kullanmanın hastaneler arası geçişte kazanç sağlamadığını göstermiş ve ikinci sürümün tasarımını belirlemiştir.

Dört ek temel modelin sonuçları Tablo 8'de verilmiştir (düzeltme öncesi veri). MLP'nin ilk düzenlileştirme ızgarası eğitim − doğrulama farkını hiçbir koşuda 0,05'in altına indirememiş, daha güçlü düzenlileştirmeyle yeniden eğitilmiştir. Hedef hastanede en zayıf ve kayma kaybı en büyük model MLP'dir.

**Tablo 8.** Ek temel modeller ve önem ağırlıklandırma (AUROC / AUPRC, 5 tohum ortalaması; düzeltme öncesi veri).

| Model | Yön | Doğrulama | Kaynak içi test | Hedef test | Eğitim − doğr. (maks.) |
|:--|:--|:--|:--|:--|--:|
| lr | A→B | 0,771 / 0,091 | 0,790 / 0,098 | 0,754 / 0,074 | 0,026 |
| rf | A→B | 0,781 / 0,075 | 0,801 / 0,102 | 0,811 / 0,058 | 0,035 |
| et | A→B | 0,777 / 0,077 | 0,798 / 0,085 | 0,808 / 0,063 | 0,034 |
| mlp | A→B | 0,742 / 0,085 | 0,752 / 0,083 | 0,731 / 0,060 | 0,022 |
| gbm_davranissiz_iw | A→B | 0,763 / 0,087 | 0,781 / 0,091 | 0,768 / 0,069 | 0,036 |
| lr | B→A | 0,841 / 0,104 | 0,822 / 0,149 | 0,732 / 0,069 | 0,040 |
| rf | B→A | 0,850 / 0,096 | 0,838 / 0,104 | 0,760 / 0,089 | 0,041 |
| et | B→A | 0,830 / 0,085 | 0,816 / 0,090 | 0,730 / 0,070 | 0,028 |
| mlp | B→A | 0,809 / 0,095 | 0,795 / 0,123 | 0,677 / 0,049 | 0,048 |
| gbm_davranissiz_iw | B→A | 0,832 / 0,120 | 0,814 / 0,116 | 0,745 / 0,082 | 0,017 |

## 4.4 Kendi Model v2 ve Ablasyon

Tablo 9, v2'yi, her bileşeni tek tek kapatılmış kollarını ve en güçlü temel yöntemi vermektedir. AUROC ve AUPRC eşikten bağımsızdır; bu nedenle yalnızca eşiği farklı olan kolların (v2 ve v2 − eşik uyarlaması) AUROC/AUPRC değerleri aynıdır.

**Tablo 9.** v2 ve ablasyon kolları, hedef test (5 tohum ortalaması ± standart sapma). Alarm: hedefte alarm veren saatlerin oranı. YA/24 sa: sepsissiz hastalarda 24 saat başına yanlış alarm.

| Kol | Yön | AUROC | AUPRC | Fayda | Zamanında yakalama | Hasta özgüllüğü | YA/24 sa | Alarm |
|:--|:--|:--|:--|:--|:--|:--|--:|--:|
| **v2** | A→B | 0,809 ± 0,001 | 0,091 ± 0,002 | 0,248 ± 0,002 | 0,383 ± 0,003 | 0,969 ± 0,001 | 0,46 | %4,9 |
| v2 − uyum | A→B | 0,809 ± 0,001 | 0,092 ± 0,002 | 0,248 ± 0,001 | 0,390 ± 0,005 | 0,966 ± 0,001 | 0,46 | %4,9 |
| v2 − davranış çıkarma | A→B | 0,815 ± 0,001 | 0,072 ± 0,003 | 0,224 ± 0,002 | 0,364 ± 0,014 | 0,969 ± 0,008 | 0,47 | %4,8 |
| v2 − eşik uyarlaması | A→B | 0,809 ± 0,001 | 0,091 ± 0,002 | 0,190 ± 0,003 | 0,311 ± 0,003 | 0,987 ± 0,001 | 0,26 | %3,0 |
| gbm (temel, uyumlu) | A→B | 0,815 ± 0,001 | 0,072 ± 0,003 | 0,127 ± 0,014 | 0,247 ± 0,020 | 0,990 ± 0,001 | 0,29 | %2,6 |
| gbm (temel, uyumsuz) | A→B | 0,814 ± 0,001 | 0,071 ± 0,001 | 0,121 ± 0,012 | 0,240 ± 0,017 | 0,990 ± 0,001 | 0,26 | %2,5 |
| **v2** | B→A | 0,761 ± 0,003 | 0,085 ± 0,003 | 0,205 ± 0,008 | 0,471 ± 0,006 | 0,852 ± 0,008 | 0,52 | %5,1 |
| v2 − uyum | B→A | 0,759 ± 0,003 | 0,087 ± 0,002 | 0,209 ± 0,008 | 0,471 ± 0,004 | 0,853 ± 0,006 | 0,50 | %5,1 |
| v2 − davranış çıkarma | B→A | 0,763 ± 0,004 | 0,083 ± 0,003 | 0,196 ± 0,010 | 0,432 ± 0,007 | 0,886 ± 0,006 | 0,50 | %4,9 |
| v2 − eşik uyarlaması | B→A | 0,761 ± 0,003 | 0,085 ± 0,003 | 0,258 ± 0,006 | 0,562 ± 0,011 | 0,781 ± 0,016 | 0,88 | %7,5 |
| gbm (temel, uyumlu) | B→A | 0,763 ± 0,004 | 0,083 ± 0,003 | 0,275 ± 0,014 | 0,617 ± 0,050 | 0,746 ± 0,037 | 1,51 | %10,7 |
| gbm (temel, uyumsuz) | B→A | 0,759 ± 0,004 | 0,077 ± 0,003 | 0,258 ± 0,016 | 0,630 ± 0,023 | 0,731 ± 0,015 | 1,66 | %10,8 |

Eşleştirilmiş farklar Tablo 10'da verilmiştir. A→B yönünde v2, en güçlü temel yönteme göre AUPRC'yi, fayda skorunu ve zamanında yakalamayı anlamlı biçimde artırmakta, bunun karşılığında hasta özgüllüğünü 0,020 ve AUROC'u 0,006 düşürmektedir. Bileşenlerden ölçüm davranışı sütunlarının çıkarılması AUPRC'ye, eşik uyarlaması ise fayda skoruna katkı vermektedir; birim uyumunun etkisi anlamlı değildir. B→A yönünde v2'nin AUROC ve AUPRC farkı anlamlı değildir; fayda skoru ve zamanında yakalama düşük, özgüllük yüksektir. Bu yönde eşik uyarlaması faydayı düşürmekte, ölçüm davranışı sütunlarının çıkarılması ise aynı alarm bütçesinde faydayı (+0,009) ve zamanında yakalamayı (+0,039) artırmaktadır.

**Tablo 10.** Eşleştirilmiş farklar, hedef test (A − B; hasta gruplu bootstrap, B = 1000, köşeli parantezde %95 GA).

| Karşılaştırma | Yön | AUROC | AUPRC | Fayda | Zamanında yakalama | Hasta özgüllüğü |
|:--|:--|:--|:--|:--|:--|:--|
| v2 − gbm (temel, uyumlu) | A→B | −0,006 [−0,012, −0,000] | **+0,019 [+0,009, +0,032]** | **+0,121 [+0,102, +0,139]** | **+0,137 [+0,116, +0,158]** | −0,020 [−0,022, −0,018] |
| v2 − gbm (temel, uyumsuz) | A→B | −0,005 [−0,011, +0,001] | +0,021 [+0,010, +0,034] | +0,128 [+0,108, +0,146] | +0,144 [+0,123, +0,166] | −0,021 [−0,023, −0,018] |
| v2 − (v2 − uyum) | A→B | +0,000 [−0,001, +0,001] | −0,001 [−0,003, +0,001] | −0,001 [−0,004, +0,003] | −0,007 [−0,012, −0,003] | +0,003 [+0,002, +0,004] |
| v2 − (v2 − davranış çıkarma) | A→B | −0,006 [−0,012, −0,000] | +0,019 [+0,009, +0,032] | +0,024 [+0,013, +0,035] | +0,019 [+0,008, +0,031] | +0,001 [−0,001, +0,002] |
| v2 − (v2 − eşik uyarlaması) | A→B | 0 | 0 | +0,058 [+0,044, +0,073] | +0,073 [+0,057, +0,089] | −0,018 [−0,020, −0,016] |
| v2 − gbm (temel, uyumlu) | B→A | −0,003 [−0,006, +0,001] | +0,002 [−0,001, +0,005] | **−0,070 [−0,082, −0,058]** | **−0,146 [−0,161, −0,131]** | **+0,106 [+0,102, +0,111]** |
| v2 − gbm (temel, uyumsuz) | B→A | +0,002 [−0,002, +0,006] | +0,008 [+0,005, +0,012] | −0,053 [−0,066, −0,041] | −0,159 [−0,176, −0,142] | +0,122 [+0,117, +0,127] |
| v2 − (v2 − uyum) | B→A | +0,001 [+0,000, +0,002] | −0,002 [−0,003, −0,001] | −0,004 [−0,008, −0,001] | +0,000 [−0,006, +0,007] | −0,001 [−0,003, +0,001] |
| v2 − (v2 − davranış çıkarma) | B→A | −0,003 [−0,006, +0,001] | +0,002 [−0,001, +0,005] | +0,009 [+0,001, +0,017] | +0,039 [+0,026, +0,053] | −0,034 [−0,037, −0,031] |
| v2 − (v2 − eşik uyarlaması) | B→A | 0 | 0 | −0,053 [−0,059, −0,047] | −0,091 [−0,102, −0,081] | +0,071 [+0,068, +0,075] |

Şekil 2–4'te v2'nin A→B yönünde tohum 0 koşusuna ait eğitim ve doğrulama eğrileri, ROC ve PR eğrileri ve hedef testte uyarlanmış eşikteki karışıklık matrisi; Tablo 11'de sınıf bazında rapor verilmiştir. Bu koşuda seçilen ağaç turu 160'tır; eğitim − doğrulama AUPRC farkı bu noktada 0,050 sınırına ulaşmaktadır. Sepsis saatleri nadir olduğundan accuracy (0,946) tek başına bilgi vermemektedir; bu nedenle dengeli accuracy, AUROC ve AUPRC de çizilmiştir.

![](img/v2_egriler.png){width="6.3in"}

**Şekil 2.** v2 eğitim ve doğrulama eğrileri (kayıp, accuracy, dengeli accuracy, AUROC, AUPRC ve eğitim − doğrulama farkı); A→B, tohum 0. Noktalı dikey çizgi seçilen ağaç turunu gösterir.

![](img/v2_rocpr.png){width="6.2in"}

**Şekil 3.** v2 ROC ve PR eğrileri (doğrulama, kaynak içi test, hedef test); A→B, tohum 0.

**Tablo 11.** v2 saat düzeyinde sınıflandırma raporu, hedef test (A→B, tohum 0). Uyarlanmış eşik 0,0766: hedefin etiketsiz adaptasyon saatlerinin %5'i alarm verecek şekilde seçilmiştir; hedef testte gerçekleşen alarm oranı %4,95'tir.

| Sınıf | Precision | Recall | F1 | Destek (saat) |
|:--|--:|--:|--:|--:|
| sepsis_yok | 0,9900 | 0,9545 | 0,9719 | 525.321 |
| sepsis_var | 0,0931 | 0,3258 | 0,1448 | 7.533 |
| Macro ortalama | 0,5415 | 0,6401 | 0,5583 | 532.854 |
| Weighted ortalama | 0,9773 | 0,9456 | 0,9602 | 532.854 |

Sınıf bazında ROC AUC 0,809'dur (iki sınıflı problemde iki sınıfın AUC değeri aynıdır). Doğrulama eşiğinde (0,1123) aynı koşunun hedefte gerçekleşen alarm oranı %2,99, sepsis_var için precision 0,113, recall 0,238 ve F1 0,153'tür.

![](img/v2_karisiklik.png){width="3.4in"}

**Şekil 4.** v2 hedef test karışıklık matrisi, uyarlanmış eşikte (A→B, tohum 0).

## 4.5 Alarm Bütçesi Analizi

Tablo 12 ve Şekil 5, v2 ile en güçlü temel yöntemi (gbm) hedef hastanede aynı alarm bütçesinde karşılaştırmaktadır. %5 bütçedeki değerler Tablo 9 ve 10 ile tutarlıdır: v2'nin hedef eşiği Tablo 9'daki uyarlanmış eşik, gbm'in doğrulama eşiği Tablo 9'daki temel yöntem eşiğidir.

**Tablo 12.** Eşit alarm bütçesinde v2 − gbm farkları, hedef test (5 tohum ortalaması; köşeli parantezde hasta gruplu bootstrap %95 GA, B = 1000). Hedef eşiği: hedefin etiketsiz adaptasyon skorlarının 1 − b yüzdeliği. Doğrulama eşiği sütunu, kaynak doğrulamasında aynı bütçeyle seçilen eşiğin hedefte gerçekleşen alarm oranıdır.

| Yön | Bütçe | Hedefte alarm, hedef eşiği (v2 / gbm) | Hedefte alarm, doğrulama eşiği (v2 / gbm) | Fayda, hedef eşiği (v2 / gbm) | Fayda farkı | Zamanında yakalama farkı | Hasta özgüllüğü farkı |
|:--|:--|:--|:--|:--|:--|:--|:--|
| A→B | %2 | %2,3 / %2,0 | %0,6 / %0,7 | 0,164 / 0,104 | +0,061 [+0,045, +0,077] | +0,063 [+0,047, +0,081] | −0,001 [−0,002, +0,000] |
| A→B | %5 | %4,9 / %4,8 | %3,0 / %2,6 | 0,248 / 0,224 | +0,024 [+0,013, +0,035] | +0,019 [+0,008, +0,031] | +0,001 [−0,001, +0,002] |
| A→B | %10 | %9,7 / %9,7 | %6,8 / %6,2 | 0,324 / 0,331 | −0,007 [−0,017, +0,003] | −0,019 [−0,037, −0,002] | +0,020 [+0,017, +0,023] |
| B→A | %2 | %2,1 / %2,0 | %2,7 / %3,5 | 0,114 / 0,114 | +0,000 [−0,007, +0,008] | +0,014 [−0,000, +0,027] | −0,014 [−0,016, −0,012] |
| B→A | %5 | %5,1 / %4,9 | %7,5 / %10,7 | 0,205 / 0,196 | +0,009 [+0,001, +0,017] | +0,039 [+0,026, +0,052] | −0,034 [−0,037, −0,031] |
| B→A | %10 | %10,1 / %9,9 | %16,9 / %22,9 | 0,300 / 0,272 | +0,028 [+0,018, +0,038] | +0,034 [+0,020, +0,049] | −0,055 [−0,059, −0,051] |

Üç sonuç öne çıkmaktadır. Birincisi, kaynak doğrulamasında seçilen eşik hedefte bütçeyi korumamaktadır: %5 bütçe hedeflendiğinde gbm A→B yönünde saatlerin %2,6'sında, B→A yönünde %10,7'sinde alarm vermekte; %10 bütçede B→A yönündeki oran %22,9'a çıkmaktadır. Etiketsiz hedef eşiği ise iki modelde ve iki yönde alarm oranını bütçenin 0,3 puan yakınında tutmaktadır.

İkincisi, B→A yönünde Tablo 10'daki −0,070'lik fayda farkı bütçe farkından kaynaklanmaktadır. İki model hedefte aynı oranda alarm verdiğinde v2, %2 bütçede temel yöntemle aynı faydayı almakta (+0,000 [−0,007, +0,008]), %5 ve %10 bütçelerde ise faydayı +0,009 ve +0,028, zamanında yakalamayı +0,039 ve +0,034 artırmaktadır. Bunun bedeli hasta özgüllüğünde 0,014–0,055'lik düşüştür: saat başına alarm oranı aynı olduğu hâlde v2 alarmlarını daha fazla hastaya dağıtmaktadır.

Üçüncüsü, A→B yönündeki üstünlük bütçe küçüldükçe büyümektedir. v2 faydayı %2 bütçede +0,061, %5 bütçede +0,024 artırmakta, %10 bütçede temel yöntemden ayrılmamaktadır (−0,007 [−0,017, +0,003]); bu bütçede zamanında yakalama 0,019 düşük, hasta özgüllüğü 0,020 yüksektir. Yanlış alarm yükünün sınırlı tutulması gereken klinik kullanımda düşük bütçeler daha gerçekçi olduğundan, kazancın düşük bütçede yoğunlaşması önemlidir.

Bütçe sabitlenmediğinde fayda skoru daha çok alarm veren eşiği ödüllendirmektedir. B→A yönünde v2'nin kendi doğrulama eşiği de (%5 bütçede hedefte %7,5 alarm) hedef eşiğinden daha yüksek fayda almaktadır (fark −0,053 [−0,059, −0,047]); A→B yönünde ise az alarm veren doğrulama eşiği faydayı düşürmektedir (+0,058 [+0,044, +0,073]). Bu nedenle fayda skoru ve zamanında yakalama, gerçekleşen alarm oranı ve hasta özgüllüğüyle birlikte okunmalıdır.

![](img/alarm_butcesi_tr.png){width="6.3in"}

**Şekil 5.** Hedefte gerçekleşen alarm oranına göre fayda skoru ve zamanında yakalama (5 tohum ortalaması; hata çubukları hasta gruplu bootstrap %95 GA). Düz çizgi: hedef eşiği; noktalı çizgi: doğrulama eşiği. Her çizgide noktalar soldan sağa %2, %5 ve %10 bütçelere karşılık gelmektedir.

## 4.6 Hasta Düzeyinde Sonuçlar

Tablo 13, beş ana modelin hasta gruplu bootstrap güven aralıklarını vermektedir (uyarlanmış eşikte). A→B yönünde gbm_davranissiz, AUPRC'de bütün modelleri anlamlı biçimde geçmektedir (gbm'e göre +0,019, GRU'ya göre +0,017, GRU-D'ye göre +0,020, lojistik regresyona göre +0,015; hepsinde p < 0,03). Fayda skorunda gbm ve GRU-D'ye göre fark anlamlı, GRU ve lojistik regresyona göre anlamlı değildir. B→A yönünde gbm_davranissiz, GRU, GRU-D ve lojistik regresyonu AUROC, AUPRC ve faydada anlamlı biçimde geçmekte, gbm'den AUROC ve AUPRC'de ayrılmamaktadır.

**Tablo 13.** Hasta gruplu bootstrap %95 GA (B = 1000, tohum ortalaması; fayda ve zamanında yakalama uyarlanmış eşikte).

| Model | Yön | AUROC | AUPRC | Fayda | Zamanında yakalama |
|:--|:--|:--|:--|:--|:--|
| gbm | A→B | 0,815 [0,802, 0,828] | 0,073 [0,063, 0,083] | 0,224 [0,194, 0,251] | 0,364 [0,330, 0,398] |
| gbm_davranissiz (v2) | A→B | 0,809 [0,795, 0,822] | 0,092 [0,078, 0,110] | 0,248 [0,218, 0,276] | 0,384 [0,348, 0,420] |
| gru | A→B | 0,772 [0,757, 0,787] | 0,076 [0,064, 0,088] | 0,233 [0,205, 0,259] | 0,439 [0,406, 0,470] |
| grud | A→B | 0,771 [0,754, 0,786] | 0,073 [0,063, 0,084] | 0,232 [0,204, 0,260] | 0,386 [0,353, 0,419] |
| lr | A→B | 0,765 [0,750, 0,780] | 0,077 [0,064, 0,091] | 0,232 [0,207, 0,258] | 0,521 [0,487, 0,556] |
| gbm | B→A | 0,763 [0,752, 0,775] | 0,084 [0,077, 0,092] | 0,195 [0,178, 0,213] | 0,432 [0,406, 0,458] |
| gbm_davranissiz (v2) | B→A | 0,761 [0,749, 0,772] | 0,086 [0,078, 0,094] | 0,205 [0,187, 0,223] | 0,471 [0,445, 0,496] |
| gru | B→A | 0,742 [0,731, 0,752] | 0,078 [0,072, 0,085] | 0,186 [0,170, 0,203] | 0,447 [0,422, 0,473] |
| grud | B→A | 0,747 [0,736, 0,757] | 0,076 [0,070, 0,083] | 0,190 [0,173, 0,208] | 0,407 [0,382, 0,434] |
| lr | B→A | 0,730 [0,719, 0,742] | 0,067 [0,062, 0,073] | 0,158 [0,141, 0,175] | 0,465 [0,436, 0,494] |

Hasta düzeyinde McNemar testinde (uyarlanmış eşik, tohum başına kesin binom testi) gbm_davranissiz, A→B yönünde GRU ve lojistik regresyona göre beş tohumun beşinde, GRU-D'ye göre dördünde anlamlı (p < 0,05) olarak daha çok hastayı doğru sınıflandırmıştır (GRU-D'ye göre bir tohumda sonuç tersidir). gbm'e göre sonuç tohuma bağlıdır: iki tohumda gbm_davranissiz, bir tohumda gbm anlamlı olarak öndedir, iki tohumda fark anlamlı değildir. B→A yönünde gbm, beş tohumun beşinde daha çok hastayı doğru sınıflandırmıştır; bunun nedeni gbm_davranissiz'ın daha çok sepsissiz hastada alarm vermesidir (hasta özgüllüğü 0,852'ye karşı 0,886).

Pencereli erken uyarı süresinin medyanı A→B yönünde bütün GBM kollarında 12 saattir; bu, pencerenin üst sınırıdır ve zamanında yakalanan hastaların çoğunda alarmın sepsis başlangıcından 12 saat önce zaten açık olduğunu gösterir. B→A yönünde medyan v2'de 8,6 saattir (çeyrekler arası 2,0–12,0).

Kümeler arası kesişim kontrolünün çıktısı Tablo 14'te verilmiştir.

**Tablo 14.** Kümeler arası kesişim kontrolü (A→B; her koşunun başında çalışır, kesişim varsa koşuyu durdurur).

| Küme çifti | Ortak hasta | Küme çifti | Ortak hasta |
|:--|--:|:--|--:|
| eğitim ∩ doğrulama | 0 | doğrulama ∩ adaptasyon | 0 |
| eğitim ∩ kaynak içi test | 0 | doğrulama ∩ hedef test | 0 |
| eğitim ∩ adaptasyon | 0 | kaynak içi test ∩ adaptasyon | 0 |
| eğitim ∩ hedef test | 0 | kaynak içi test ∩ hedef test | 0 |
| doğrulama ∩ kaynak içi test | 0 | adaptasyon ∩ hedef test | 0 |

## 4.7 Etiketsiz Uyarlama Sonuçları

Hedef hastanenin etiketsiz verisiyle denenen yöntemlerin sonuçları Tablo 15'te özetlenmiştir (düzeltme öncesi veri). Eşik uyarlaması sıralama kalitesini değiştirmez, alarm bütçesine uyumu sağlar: doğrulama eşiği hedefte A→B yönünde bütçenin yarısını, B→A yönünde LightGBM modellerinde iki katını kullanırken uyarlanmış eşik iki yönde de alarm oranını %5'e çekmektedir. GRU'nun ham çıktısı ağırlıklı kayıpla eğitildiği için olasılık olarak okunamaz (hedefte ECE 0,20–0,30); kaynak doğrulamasında yapılan Platt ölçekleme hedefte de ECE'yi 0,002–0,006'ya indirmektedir. LightGBM ağırlıksız eğitildiğinden zaten neredeyse kalibredir. EM'in başarısızlığı bütün model ailelerinde tekrarlanmıştır. Bu sonuç, kalibrasyonun korunabildiği hâlde ayırt ediciliğin korunamadığını bildiren derlemeyle tutarlıdır (L. L. Guo vd., 2021).

**Tablo 15.** Etiketsiz uyarlama yöntemlerinin hedef test sonuçları (5 tohum).

| Yöntem | Etiketsiz veri nerede kullanılıyor | Sonuç |
|:--|:--|:--|
| Eşik uyarlaması | Alarm eşiği, hedef skorlarının %95 yüzdeliği | Alarm oranı iki yönde %5'e çekiliyor; fayda A→B'de artıyor, B→A'da düşüyor (Tablo 10) |
| EM ile önsel olasılık düzeltmesi | Hedef sepsis oranının kestirimi | Başarısız: kestirim A→B'de 0'a çöktü, B→A'da %10–40 çıktı (gerçek %2,2) |
| Hastane bazlı normalizasyon | 34 ölçülen değişkenin ortalama ve standart sapması | Etkisiz: AUROC A→B +0,004, B→A −0,003 |
| Deep CORAL (λ = 10, 100, 1000) | Eğitimde gizli temsil kovaryansı | A→B: AUROC +0,024 ile +0,027. B→A: λ büyüdükçe zarar artıyor (λ = 1000: −0,014) |
| Önem ağırlıklandırma | Kaynak–hedef alan sınıflayıcısı | Zararlı: AUROC A→B −0,040, B→A −0,014; alan AUROC 0,999 nedeniyle etkin örneklem %7–12 |

CORAL'da önceden belirlenen kural, kaynak doğrulama AUPRC'si en yüksek λ'yı seçmekti; bu kural B→A yönünde en zararlı kol olan λ = 1000'i seçmektedir. Etiketsiz uyarlamada hedef etiketi olmadan hiperparametre seçmenin güçlüğü bilinmektedir (Ragab vd., 2023). Önem ağırlıklandırmanın başarısızlığı Bölüm 4.1'deki bulguyla açıklanmaktadır: ölçüm alışkanlığı farkı iki hastaneyi neredeyse tümüyle ayırdığından ağırlıklar uçlara yığılmaktadır.



## 4.8 Web Uygulaması

Kendi model v2 ve karşılaştırma modelleri (gbm, GRU-D, GRU, lojistik regresyon) bir web uygulamasıyla kullanılabilir hâle getirilmiştir (FastAPI; yerel çalıştırma talimatı depodaki README'dedir). Kullanıcı yönü (A→B veya B→A) ve bir ya da birkaç modeli seçer, bir hasta kaydı (.psv) yükler; uygulama seçili modellerin saatlik risk eğrilerini aynı grafikte (ham risk veya risk / eşik), her modelin ilk alarm saatini, alarm sayısını ve dosyada etiket varsa sepsisten kaç saat önce uyardığını gösterir. Aynı sayfada seçili modellerin hedef test başarımı (Tablo 9 ve 13 ile aynı kaynak) yan yana verilir. Her model için tohum yalnızca doğrulama AUPRC'sine göre seçilmiştir; gösterimdeki örnek hastalar hedef hastanenin etiketsiz adaptasyon kümesindendir, test kümesinden değildir. Uygulama bir araştırma prototipidir; klinik karar aracı değildir.

![](img/web_AB_sepsisli.png){width="5.6in"}

**Şekil 6.** Web uygulaması, A→B yönü, sepsisli örnek hasta (sepsis başlangıcı 107 saatlik kaydın 104. saati), risk / eşik görünümü. Beş model de hastayı zamanında yakalamaktadır; ilk alarmı v2 vermektedir (55. saat, başlangıçtan 49 saat önce).

![](img/web_BA_sepsissiz.png){width="5.6in"}

**Şekil 7.** Web uygulaması, B→A yönü, sepsissiz örnek hasta, risk / eşik görünümü. Yalnızca lojistik regresyon yanlış alarm vermektedir (37 saatin 6'sında); bu, Tablo 13'deki düşük hasta özgüllüğüyle tutarlıdır.

## 4.9 Dış Doğrulama (eICU-CRD)

Dış doğrulama için belirlenen veri seti, çok merkezli eICU Collaborative Research Database'dir (eICU-CRD; Pollard vd., 2018). Bu veriye erişim PhysioNet kimlik doğrulaması ve veri kullanım sözleşmesi gerektirmektedir. Kimlik doğrulama başvurusu 30 Kasım 2026'da yapılmış, CITI "Data or Specimens Only Research" eğitimi tamamlanmış ve referans onayı 8 Aralık 2026'da verilmiştir; 18 Aralık 2026 itibarıyla başvuru PhysioNet'in son inceleme aşamasındadır. Bu nedenle bu sürümde dış doğrulama sonucu bulunmamaktadır.

Erişim sağlandığında uygulanacak protokol, sonuçlar görülmeden önce burada sabitlenmiştir:

-   **Modeller:** v2 ve en güçlü temel yöntem (gbm), web uygulamasındaki ağırlıklarla (commit 9ad83b5) yeniden eğitilmeden çalıştırılacaktır. A'da ve B'de eğitilmiş modeller ayrı ayrı raporlanacaktır.

-   **Ön işleme:** Aynı ön işleme adımları ve kaynak eğitim kümesinden öğrenilmiş aynı normalizasyon parametreleri kullanılacaktır.

-   **Eşik:** gbm için kaynak doğrulamada seçilmiş eşik kullanılacaktır. v2'nin eşiği aynı kuralla (1 − b yüzdeliği) yalnızca eICU'nun etiketsiz bir alt kümesinin skorlarından seçilecek; bu alt küme raporlanan test hastalarından ayrı tutulacaktır. Ek olarak iki model eşit alarm bütçesinde (%2, %5, %10) karşılaştırılacaktır.

-   **Değişken eşleştirme ve birim denetimi:** eICU değişkenleri PhysioNet 2019'un 40 değişkenine bir eşleştirme tablosuyla aktarılacak, karşılığı olmayan değişkenler eksik sayılacak ve tablo makalede verilecektir. Birim ve ölçek denetimi bu çalışmadaki betikle (`scripts/10_birim_denetimi.py`) aynı şekilde yapılacaktır.

-   **Etiket:** Sepsis etiketi, PhysioNet 2019'daki Sepsis-3 tabanlı tanıma (Reyna vd., 2020) en yakın biçimde şüpheli enfeksiyon ve SOFA artışı üzerinden türetilecek; tanımdaki farklar raporlanacaktır.

-   **Çakışma kontrolü:** eICU ile PhysioNet 2019 verisinin aynı hasta kaydını içermediği, saatlik kayıtların özet değerleri (MD5) ve kayıt benzerliği ile denetlenecektir.

-   **Raporlama:** Başarım düşse de sonuçlar bu alt başlık altında olduğu gibi raporlanacaktır.

# 5 Tartışma

## 5.1 Hipotezlerin Durumu

**Tablo 16.** Hipotezlerin durumu.

| Hipotez | Durum | Kanıt |
|:--|:--|:--|
| H1: Eksiklik farkındalıklı kodlayıcı hedef AUPRC'yi temel GRU'ya göre artırır | Desteklenmedi | GRU-D ve maskdrop hedef testte GRU'dan ayırt edilemedi (Bölüm 4.3). |
| H2a: Etiketsiz eşik uyarlaması sabit alarm bütçesinde yakalanan sepsis payını artırır | A→B'de destekleniyor, B→A'da desteklenmiyor | A→B: zamanında yakalama +0,073, fayda +0,058. B→A: doğrulama eşiği hedefte bütçenin üstünde (%7,5) alarm verdiğinden uyarlama yakalamayı −0,091 düşürüyor, özgüllüğü +0,071 artırıyor; uyarlanmış eşik alarm oranını bütçeye (%5,1) çekiyor (Bölüm 4.5). |
| H2b: Etiketsiz kalibrasyon kalibrasyon hatasını düşürür | Desteklenmedi | Hata kaynak etiketli Platt ölçeklemeyle düşüyor; etiketsiz EM adımı kalibrasyonu bozuyor. |
| H3 (sonradan): Ölçüm davranışı sütunlarını çıkarmak hedef başarımı artırır | A→B'de destekleniyor, B→A'da zayıf | A→B: AUPRC +0,019, fayda +0,024 (GA sıfırı içermiyor). B→A: AUPRC +0,002 (anlamlı değil), fayda +0,009 [+0,001, +0,017]. Birim uyumundan sonra B→A etkisi küçüldü. |
| H4 (sonradan): Eşit alarm bütçesinde v2, en güçlü temel yöntemden daha yüksek fayda alır | Kısmen destekleniyor | A→B: %2 ve %5 bütçede destekleniyor (+0,061, +0,024), %10'da fark yok. B→A: %5 ve %10 bütçede destekleniyor (+0,009, +0,028), %2'de fark yok. Hiçbir bütçede v2 anlamlı biçimde geride değil (Tablo 12). |

## 5.2 Kendi Model v2 Temel Yöntemi Geçiyor mu?

İlk karşılaştırmada (Tablo 10) v2, en güçlü temel yöntemi A→B yönünde AUPRC, fayda skoru ve zamanında yakalamada anlamlı biçimde geçmiş; B→A yönünde AUPRC'de ayırt edilememiş ve faydada geride kalmıştır. Eşit alarm bütçesi analizi (Bölüm 4.5), bu yön farkının büyük kısmının modelden değil eşikten geldiğini göstermektedir. Temel yöntemin doğrulamada seçilen eşiği hedefte A→B yönünde bütçenin yaklaşık yarısında (%2,6), B→A yönünde iki katında (%10,7) alarm üretmektedir. Fayda skoru doğru alarmı +1'e kadar ödüllendirirken yanlış alarmı yalnızca −0,05 ile cezalandırdığından, daha çok alarm veren eşik daha yüksek fayda almaktadır. İki model hedefte aynı oranda alarm verdiğinde v2 hiçbir bütçede faydada anlamlı biçimde geride kalmamakta, altı yön–bütçe karşılaştırmasının dördünde anlamlı olarak önde, ikisinde ise temel yöntemle eşit olmaktadır. Bunun bedeli B→A yönünde hasta özgüllüğündeki 0,014–0,055'lik düşüştür.

Dolayısıyla çalışmanın katkısı, her koşulda temel yöntemi geçen yeni bir model değil, bir bulgu ve bu bulgunun pratik karşılığıdır. Bulgu şudur: iki hastaneyi ayıran farklar birim hatası değil büyük ölçüde ölçüm alışkanlığıdır ve bu alışkanlığı kodlayan öznitelikler hastaneler arasında taşınmamaktadır. v2 bu bulguyu iki adımda uygulamaya çevirir: ölçüm alışkanlığını kodlayan sütunları çıkarır ve hedefteki alarm oranını, hedefin etiket gerektirmeyen verisiyle bütçeye çeker. İkinci adım da aynı sorunla ilişkilidir: ölçüm alışkanlığı ve hasta karışımı farklı olan bir hastanede skor dağılımı kaydığından, kaynakta seçilen sabit eşik hedefte bütçeyi koruyamamaktadır. Ayrıca fayda skorunun farklı alarm oranlarında karşılaştırıldığında yanıltıcı olabildiği gösterilmiştir; bu nedenle fayda skoru, gerçekleşen alarm oranı, hasta özgüllüğü ve yanlış alarm sayısıyla birlikte, mümkünse eşit bütçede raporlanmalıdır.

Bulgu, Lipton vd. (2016)'nin eksiklik desenlerinin aynı veri içinde güçlü bir sinyal taşıdığı gözlemiyle ve yarışma raporundaki, bir hastaneye özgü veri toplama alışkanlıklarını öğrenen algoritmaların başka hastanede kötü sonuç verdiği gözlemiyle (Reyna vd., 2020) tutarlıdır. Literatürdeki derlemelerle uyumlu olarak (dos Santos Silva vd., 2025; L. L. Guo vd., 2022; Rockenschaub vd., 2023), denenen genel amaçlı uyarlama yöntemlerinin hiçbiri iki yönde birden tutarlı bir kazanç sağlamamıştır.

## 5.3 Sınırlılıklar

-   **Test kümesi geliştirme sırasında görülmüştür.** Ölçüm davranışı bulgusu ve v2'nin bileşenleri, test sonuçları görüldükten sonra öne çıkarılmıştır (Bölüm 3.9). Hedef test sonuçları iyimser olabilir.

-   **Yalnızca iki hastane vardır.** Bulgu yöne bağlıdır ve birim uyumundan sonra B→A yönünde küçülmüştür. Doğrulanması bağımsız bir veri kaynağı gerektirmektedir; eICU-CRD ile dış doğrulama, erişim onayı beklendiği için bu sürümde yer almamaktadır (Bölüm 4.9).

-   **Eşit alarm bütçesi analizi test kilidinden sonra yapılmıştır.** Analiz model, öznitelik ya da eşik kuralı değiştirmeden kayıtlı skorları yeniden değerlendirmektedir; ancak test sonuçları bilindikten sonra eklendiğinden sonradan yapılmış (post hoc) bir analizdir. Ayrıca aynı saat bütçesinde v2 alarmlarını daha fazla hastaya dağıttığından B→A yönünde hasta özgüllüğü 0,014–0,055 düşüktür.

-   **Birim uyumu yalnızca ana modeller için yeniden koşulmuştur.** Diğer kollar düzeltme öncesi veriyle raporlanmıştır; ana modellerde değişim en fazla 0,010 AUROC olduğundan sonuçların değişmesi beklenmemektedir.

-   **Bazı farklar düzeltilememiştir.** Kalsiyumun iyonize değerleri totale çevrilemediği için eksik sayılmış, A'daki SaO2'nin düşük kuyruğu (muhtemelen venöz örnekler) olduğu gibi bırakılmıştır.

-   **Erken uyarı süresi pencereli tanımda doygundur.** A→B yönünde medyan pencerenin üst sınırı olan 12 saate dayanmaktadır.

-   **Kaynak doğrulaması kaymaya karşı kördür.** CORAL'da önceden belirlenen seçim kuralı B→A yönünde en zararlı λ'yı seçmiştir.

-   **0,05 ölçütü bir seçim kuralıdır.** Birçok koşuda fark 0,049 civarındadır; model ezberleme sınırına gelince durdurulmaktadır.

-   **Çoklu karşılaştırma düzeltmesi yapılmamıştır.** Çok sayıda model, metrik ve yön karşılaştırıldığından güven aralıkları ve p değerleri tek tek karşılaştırmalar için geçerlidir; sınırda kalan farklar (ör. B→A fayda +0,009, p = 0,03) temkinli okunmalıdır.

-   **Dolaylı eksiklik bilgisi.** Eksik değerler kaynak ortalamasıyla ve ileri doldurmayla tamamlandığından davranışsız modelde de eksiklik bilgisi dolaylı olarak kalabilir.

# 6 Sonuç ve Gelecek Çalışmalar

Bu çalışmada PhysioNet/CinC 2019 A ve B kümelerinde hastaneler arası dağılım kayması altında sepsis erken uyarısı için sızıntısız bir değerlendirme protokolü kurulmuş ve iki hastaneyi ayıran farkların kaynağı denetlenmiştir. Kalsiyumda gerçek bir birim karışıklığı ve birçok değişkende kayıt çözünürlüğü farkı bulunmuş ve düzeltilmiştir; düzeltmeden sonra kalan ayrımın ölçüm alışkanlığından geldiği gösterilmiştir. Düzeltme ana sonuçları değiştirmemiştir. Kendi modelimizin ilk sürümü (GRU-D) hedef hastanede beklenen kazancı sağlamamıştır. Bulgunun pratik karşılığı olan ikinci sürüm (v2), A→B yönünde en güçlü temel yönteme göre hedef AUPRC'yi +0,019 ve fayda skorunu +0,121 artırmıştır. B→A yönündeki olumsuz fayda farkının, temel yöntemin hedefte bütçenin iki katı alarm vermesinden kaynaklandığı eşit alarm bütçesi analiziyle gösterilmiştir: aynı bütçede v2 hiçbir koşulda anlamlı biçimde geride kalmamış, altı koşulun dördünde önde olmuştur. Bulgular iki hastaneyle sınırlıdır ve bağımsız bir veri kaynağında doğrulanmalıdır.

Sonraki aşamada şu çalışmalar planlanmaktadır:

1.  **Üçüncü veri kaynağı:** Ölçüm davranışı bulgusunun eICU-CRD ve MIMIC-IV verisinde, bu çalışmada dondurulmuş ayarlarla sınanması. PhysioNet kimlik doğrulama başvurusu ve CITI eğitimi 30 Kasım 2026'da tamamlanmış, referans onayı 8 Aralık 2026'da alınmıştır; başvuru son inceleme aşamasındadır. Uygulanacak protokol Bölüm 4.9'da sabitlenmiştir.

2.  **Ölçüm alışkanlığından bağımsız temsil:** Ölçüm davranışı sütunlarını tümüyle çıkarmak yerine, hastaneye özgü kısmı ayıklayan bir temsilin geliştirilmesi.

3.  **Hasta düzeyinde alarm dağılımı:** v2'nin aynı saat bütçesinde alarmlarını daha fazla hastaya dağıtmasından kaynaklanan özgüllük kaybının, hasta başına alarm sınırı gibi yöntemlerle azaltılması ve erken uyarı süresinin daha geniş pencerelerle incelenmesi.

Kod, deney betikleri ve özet sonuçlar: https://github.com/bahatrk/sepsis-early-warning-hospital-shift


# Kaynaklar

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
Cardiology Challenge 2019* (version 1.0.0) \[Veri seti\]. PhysioNet.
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
