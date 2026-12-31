# Protokol Ek 11: K2'nin tasarım kusuru ve K3

Tarih: 31 Aralık 2026. **Kilitli test ve Ek 9–10 sonuçları görüldükten sonra**, bu deney çalıştırılmadan önce yazıldı.

**Kusur.** K2, ölçümden hastanenin beklenen sıklığını çıkarır (M − r). r her hastanede ve yatış saati diliminde farklı, sürekli bir sayı olduğundan sonuç sütunu hastanenin kimliğini taşır; yöntem silmek istediği bilgiyi geri koyar. Yapay veride tek bir saatin ölçüm sütunlarından hastane K0'da %70, K2'de %100 doğrulukla bilindi. Kilitli test öncesinde K2'nin aşırı öğrenme farkının 5 koşunun 4'ünde 0,05'i aşması bununla uyumludur. Bu denetim eğitimden önce yapılmalıydı, yapılmadı.

**K3.** "Son ölçümden geçen saat" ve "son 6 saatteki ölçüm sayısı", aynı hastanenin aynı yatış saati dilimindeki etiketsiz saatler içindeki sırasına (0–1) çevrilir. Eşit değerler hasta ve değişken başına sabit bir rastgele sayıyla dağıtılır. Az verili dilimler genel dağılıma büzülür (κ = 200, K2 ile aynı). Maske sütunu kullanılmaz; süre = 0 aynı bilgiyi taşır.

**Veri.** Yalnızca 30 eğitim ve 8 doğrulama hastanesi. 15 test hastanesi okunmaz ve K3 orada denenmez.

**Düzen.** Hastane gruplu 5 katlı çapraz doğrulama, 2 bölme; K0, K1, K2, K3. Dışarıda kalan hastanede beklenen değerler rastgele %30 hastadan etiketsiz hesaplanır, değerlendirme kalan %70'te yapılır. Model Ek 9 ile aynıdır; tur sayısı 300, seçim yok.

**Denetim.** Tek bir saatin ölçüm sütunlarından hastaneyi bilme doğruluğu (K0, K2, K3) gerçek veride ölçülür.

**Birincil karşılaştırma (tek).** K3 − K0, birleşik AUROC; %95 güven aralığı hastane gruplu bootstrap (B = 2000).

**Karar kuralı.**
- Aralık sıfırın üstündeyse K3, bu projede hiç kullanılmamış bir veride (MIMIC-IV) bir kez sınanır. O sınama yapılmadan K3 üstün diye yazılmaz.
- Değilse K3 bırakılır; kusur ve bu sonuç makalede yazılır. Başka bir düzeltme denenmez.
- K2'nin kilitli test sonucu değişmez ve olduğu gibi raporlanır.

## Düzeltme (31 Aralık 2026, 23:30; karşılaştırma sonucu görülmeden önce)

**Parmak izi denetiminin gerçek veri sonucu yukarıdaki "Kusur" açıklamasını desteklemedi.** Tek bir saatin ölçüm sütunlarından hastaneyi bilme: K0 %31,8, K2 %19,6, K3 %5,4 (şans %2,6). Yani K2, aynı sınıflayıcının çıkarabildiği hastane bilgisini K0'a göre azaltmıştır; yapay verideki %100 gerçek veride görülmedi. K2'nin üstün çıkmaması bu kusurla açıklanamaz. K3, hastane bilgisini en çok silen kol olduğu için deney önceden yazıldığı gibi sürdürülür; birincil karşılaştırma ve karar kuralı değişmedi.

**Kod düzeltmesi.** Uyarlama hastaları bütün yatışlar arasından %30 olasılıkla seçildiğinden çok küçük bir hastaneye hiç uyarlama hastası düşmedi ve çalışma ilk katta durdu. Seçim artık hastane başına %30, en az 1 hastadır. İlk katın yarım kalan çıktıları kullanılmaz; hiçbir AUROC görülmedi.
