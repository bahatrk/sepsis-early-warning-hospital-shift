# v2 ve ablasyon: yorum (2 Aralık 2026)

Kaynak: `ozet.md` (5 tohum, hasta gruplu bootstrap B = 1000). Bütün kollar aynı bölme, aynı LightGBM ayarları ve aynı erken durdurma
kuralıyla eğitildi; kollar yalnızca açılıp kapatılan bileşende ayrılır. En güçlü temel yöntem: `temel_gbm` (tüm öznitelikler,
doğrulama eşiği; hedef testte en yüksek AUROC).

## Bileşenlerin katkısı (v2_tam − bileşen kapalı)

| Bileşen | A→B | B→A |
|---|---|---|
| Ölçüm davranışı sütunlarının çıkarılması | AUPRC +0,019 [+0,009, +0,032], fayda +0,024 [+0,013, +0,035]; AUROC −0,006 | AUPRC +0,002 (anlamlı değil), fayda +0,009 [+0,001, +0,017], yakalama +0,039, özgüllük −0,034 |
| Etiketsiz eşik uyarlaması | fayda +0,058 [+0,044, +0,073], yakalama +0,073; özgüllük −0,018 | fayda −0,053 [−0,059, −0,047], yakalama −0,091; özgüllük +0,071 |
| Birim uyumu | hiçbir metrikte anlamlı değil (AUPRC −0,001, fayda −0,001) | çok küçük: AUPRC −0,002, fayda −0,004 |

## v2 en güçlü temel yöntemi geçiyor mu?

- **A→B: evet.** AUPRC +0,019 [+0,009, +0,032], fayda +0,121 [+0,102, +0,139], zamanında yakalama +0,137; bedeli özgüllükte −0,020
  ve AUROC'ta −0,006 [−0,012, −0,0004].
- **B→A: hayır.** AUROC ve AUPRC farkı anlamlı değil; fayda −0,070 [−0,082, −0,058], zamanında yakalama −0,146; özgüllük +0,106.

## Neden B→A'da geçmiyor? (madde 6)

1. **Alarm bütçeleri farklı.** Temel yöntemin doğrulama eşiği hedefte (A) saatlerin %10,7'sinde alarm veriyor (hedeflenen %5'in iki
   katı); v2'nin uyarlanmış eşiği %5,1'de kalıyor. Fayda skoru doğru alarmı +1'e kadar ödüllendirirken yanlış alarmı yalnızca −0,05
   cezalandırdığı için daha çok alarm veren eşik daha yüksek fayda alıyor. Temel yöntemin "üstünlüğü" ayırt etme gücünden değil,
   hedefte kendiliğinden kayan (ve önceden bilinemeyen) alarm oranından geliyor: özgüllüğü 0,746'ya, yanlış alarm 24 saatte 1,51'e çıkıyor.
2. **Aynı alarm bütçesinde v2 hâlâ önde.** Eşik bütçesi eşitlendiğinde (her iki kol da uyarlanmış eşik, ~%5) ölçüm davranışı
   sütunlarını çıkarmak B→A'da da faydayı +0,009 ve zamanında yakalamayı +0,039 artırıyor; AUPRC farkı ise anlamlı değil.
3. **Eşik uyarlamasının amacı alarm bütçesini korumak.** Uyarlanmış eşik hedefte alarm oranını iki yönde de %5'e sabitliyor
   (A→B: %2,6 → %4,9; B→A: %10,7 → %5,1). Fayda skoru tek başına bu bütçe kontrolünü cezalandırıyor; bu yüzden raporda fayda,
   özgüllük ve 24 saat başına yanlış alarm birlikte verilmeli.
4. **Birim uyumu performansı değiştirmiyor.** Beklenen bir sonuç: bulunan farklar çoğunlukla ondalık hassasiyeti ve kesme sınırıydı
   ve kalsiyum gibi düzeltilen değişkenler modelde önemli değil. Bu bileşenin değeri performans değil, karşılaştırmanın geçerliliği.

## Ölçüm notu

Pencereli erken uyarı süresinin medyanı A→B'de 12 saate (pencerenin üst sınırı) dayanıyor: zamanında yakalanan hastaların çoğunda
alarm, sepsis başlangıcından 12 saat önce zaten açık. Bu metrik bu pencerede doygun; erken uyarıyı "pencere başında alarm açık olan
hasta oranı" veya daha geniş pencereyle de raporlamak gerekebilir.
