# Deney Protokolü: Ölçüm Sıklığını Hastaneye Göre Düzeltme

Baha Türk · Danışman: Doç. Dr. Mete Yağanoğlu · 30 Aralık 2026 · Sürüm 2 · Eğitimden önce donduruldu (GitHub commit tarihi geçerlidir)

## 1. Soru ve hipotezler

Ölçüm davranışı hastaneyi ele verdiği için modelin yeni hastaneye taşınmasını zorlaştırır; ama hekimin şüphesini de taşır. Soru: Bu sütunları atmak yerine hastaneye göre düzeltmek, hiç eğitimde kullanılmamış hastanelerde başarımı artırır mı?

**P1:** Düzeltilmiş kol (K2), sütunları çıkarılmış koldan (K1) daha yüksek AUROC verir. **P2:** K2, sütunların olduğu gibi kaldığı koldan (K0) daha yüksek AUROC verir.

## 2. Veri, etiket ve hastane bölmesi

**Kohort:** eICU-CRD 2.0; 18 yaş ve üstü, hastane yatışındaki ilk yoğun bakım yatışı, en az 8 saat. Demo hastaları bütün kümelerden çıkarılır.

**Etiket (Moor vd., 2023 ve açık kodları):** Şüpheli enfeksiyon, 24 saatte en az 2 antibiyotik kaydı ya da üremesi olan kültürdür. Buna şüpheden 48 saat önce ile 24 saat sonra arasında SOFA’nın en az 2 artması eklenir. Başlangıç, PhysioNet 2019 ile tutarlı olsun diye iki zamanın erkenidir (bizim uyarlamamız). İlk 4 saatte sepsisi olanlar çıkarılır.

**Hastane ölçütü:** Sepsis oranı %15 ve üstü olan hastaneler (Moor vd.); 208 hastaneden 53’ü. Bölme, sepsisli sayısına göre tabakalı ve sabit tohumludur (20261230); model sonucuna bakılmadan bir kez üretildi.

| Grup | Hastane | Yatış | Sepsisli | Etiketsiz uyarlama | Değerlendirme (sepsisli) |
|---|---|---|---|---|---|
| Eğitim | 30 | 18.594 | 1.663 | – | 18.594 (1.663) |
| Doğrulama | 8 | 7.781 | 570 | 2.352 | 5.429 (399) |
| Kilitli test | 15 | 10.833 | 690 | 3.329 | 7.504 (460) |

Doğrulama ve test hastanelerinde hastaların yaklaşık %30’u yalnızca etiketsiz uyarlama içindir, ölçütlere girmez. Birden çok gruba düşen hastalar (766 yatış) çıkarıldı. Bölme dosyası: splits/eicu_hastane_bolme.csv, SHA-256 f5c73d98…68a85e.

## 3. Karşılaştırılacak kollar

| Kol | Tanım |
|---|---|
| K0 | LightGBM, ölçüm sütunları olduğu gibi: ölçüldü mü, son ölçümden geçen süre, son 6 saatteki ölçüm sayısı (mevcut gbm). |
| K1 | Aynı model, bu sütunlar çıkarılmış (mevcut v2’nin öznitelikleri). |
| K2 (önerilen) | Aynı model, aynı sayıda sütun; her biri hastanede beklenen değere göre düzeltilmiş (Bölüm 4). |
| Rakipler | Anchor boosting (Londschien vd., 2026) ve öz-dikkat tabanlı derin model (Moor vd., 2023’e göre kendi uygulamamız).  |
| Yeniden eğitilmeyenler | PhysioNet A ve B’de eğitilmiş v2, gbm ve rf; 5 tohum. |

K0, K1 ve K2’nin LightGBM ayarları ve satırları aynıdır; ayarlar PhysioNet’te dondurulan değerlerdir. Her kol 5 tohumla eğitilir. Aşırı öğrenme ölçütü: eğitim − doğrulama AUPRC farkı en çok 0,05.

## 4. Düzeltmenin tanımı (K2)

Hastane h, değişken v ve yatış saati dilimi t (0–5, 6–11, 12–23, 24–47, 48–95, 96+) için beklenen ölçüm oranı r, yalnızca o hastanenin etiketsiz verisinden hesaplanır. Az veride kararlı olsun diye eğitim hastanelerinin ortalamasına 200 saat ağırlıkla çekilir.

**Ölçüldü mü:** M − r. **Son 6 saatteki sayı:** (C − E) / √(E + 0,5); E, son 6 saatin r toplamıdır. **Son ölçümden geçen süre:** log[(d + 1) / (o hastane ve dilimdeki ortalama d + 1)]. Eğitim hastanelerinde kendi eğitim hastaları, doğrulama ve test hastanelerinde yalnızca uyarlama hastaları kullanılır.

## 5. Ölçütler ve karar kuralı

**Birincil ölçüt:** Kilitli 15 hastanede saatlik AUROC farkı; 5 tohumun ortalaması. Hastane gruplu bootstrap (B = 2000), iki hipotez için Holm düzeltmesi. %95 güven aralığı sıfırın üstündeyse hipotez desteklenir. 15 hastane bootstrap için az olduğundan hastane bazında eşleştirilmiş Wilcoxon testi de verilir.

**İkincil ölçütler:** 24 saatte 1 yanlış alarmda zamanında yakalama (sepsisten 12 saat önce ile 3 saat sonra arası); etiketsiz %5 bütçe eşiğinde yakalama, yanlış alarm ve fayda; AUPRC; kalibrasyon; hastane başına AUROC.

**Eşik kuralı:** Her kol için birincil eşik, o hastanelerin etiketsiz uyarlama skorlarının %95 yüzdeliğidir (%5 alarm bütçesi; 15 test hastanesi için ortak tek eşik). Ayrıca doğrulama hastanelerinde seçilen eşik verilir. Test etiketiyle eşik seçilmez; 24 saatte 1 yanlış alarm noktası yalnızca kolları aynı yükte karşılaştırmak içindir.

**Örneklem:** Eski modellerdeki değişkenliğe göre yaklaşık 0,01 ve üstü AUROC farkı görülebilir (%80 güç). Yakalamada ancak 4–7 puanlık fark görülebildiği için birincil ölçüt AUROC seçildi.

## 6. Önceden tanımlı ek analizler

(a) Cerrahi yoğun bakımlar hariç; koruyucu antibiyotik sepsis sanılabilir. (b) Yalnızca antibiyotik kuralı, üreyen kültür olmadan. (c) Eski etiketle, kültür oranı %20 ve üstü hastaneler. (d) Alt gruplar: hastane büyüklüğü, bölge, eğitim hastanesi. (e) Alarmdan sonra 3, 6 ya da 12 saat susturma; süre doğrulama hastanelerinde seçilir. (f) Üç kolun PhysioNet A→B ve B→A sonuçları. (g) MIMIC-IV ek analizi; A hastanesiyle aynı merkezden geldiği için bağımsız test sayılmaz.

## 7. Test kuralı ve açıklanacak sınırlar

**Kilitli test:** Bütün kod eğitim ve doğrulama hastanelerinde bitirilir, commit numarası kaydedilir, 15 hastane bir kez açılır. Sonuç olumsuz olsa da raporlanır. Protokolden her sapma tarihiyle yazılır.

**Bu veri “hiç görülmemiş” değildir:** PhysioNet’te eğitilmiş v2 ve gbm’nin eICU’daki toplu sonuçları 25 ve 30 Aralık 2026’da görüldü; bu 15 hastane de o toplamın içindeydi. Burada eğitilecek modellerin sonucu ise görülmedi. Makalede “eğitimde kullanılmamış hastaneler” denecektir.

**Etiketin sınırı:** Yeni etiket de kayda bağlıdır; 68 hastanede hiç sepsis görünmemektedir. Sonuçlar yalnızca kaydı yeterli hastaneler için geçerlidir ve %15 ölçütü bu hastanelerde sepsis oranını yükseltir.

## 8. Değişiklik kuralı

Danışman geri bildirimiyle gelen değişiklik, kilitli test açılmadan önce tarihli bir ek olarak yazılır; ilk sürüm depoda kalır. Test açıldıktan sonra yapılan her şey “sonradan” diye etiketlenir.
