# Ek 15: Hasta sayısı eşitken kaynak çeşitliliği ve kaynağın kendisi

Tarih: 1 Ocak 2027. Koşudan önce yazıldı. **Sonradan planlandı:** kilitli test, Ek 9, Ek 10 ve hedefli literatür taraması görüldükten sonra.

**Neden.** Ek 10'da, aynı veri tabanındaki (eICU) hastane sayısını artırmanın ortalama başarıma katkısı sıfıra yakın çıktı. Tarama ise eşit veri miktarında birden çok kurumla eğitmenin yararlı olduğunu bildiren çalışmalar buldu (docs/literatur_notlari.md). İki açıklama ayrılacak: (1) yarar, farklı kaynakları birleştirmekten gelir; (2) asıl belirleyici, eğitim verisinin hedefle aynı kaynaktan gelmesidir.

**Önceden bilinen.** PhysioNet'in tamamıyla eğitilmiş modellerin eICU'da AUROC'u 0,53–0,61, eICU ile eğitilenlerinki 0,62–0,75 idi. Bu yüzden S2'nin yönü büyük ölçüde bellidir; yeni olan büyüklüğü, aynı yatış saatinde sürüp sürmediği ve hasta karşılığıdır. S1'in sonucu bilinmemektedir.

**Kollar.** A ve B: PhysioNet hastaneleri. A+B: yarı yarıya. eICU: 30 eğitim hastanesinden rastgele. eICU1: tek eICU hastanesi (en az 5 hastanenin yettiği boyutlarda). Toplam yatış 282, 1.106, 4.424 ve 17.696; ilk üçünde 10, sonuncuda 5 rastgele çekim. Ön işleme (eICU ölçekleme parametreleri, Ek 5 aralıkları), model ayarları ve 300 tur bütün kollarda aynıdır. K0 ve K1 eğitilir; hiçbir ayar ya da model seçilmez. PhysioNet'in bütün hastaları eğitimde kullanılır; hiçbir PhysioNet hastası değerlendirmeye girmez.

**Değerlendirme.** Ek 10 ile aynı 23 eICU hastanesi. Ölçütler: AUROC (birincil), aynı yatış saatinde AUROC, 24 saatte 1 yanlış alarmda yakalama. Hastaneler ve çekimler birlikte yeniden örneklenir (B = 2000).

**İki birincil karşılaştırma** (K0 AUROC, dört boyutun ortalaması; çoklu karşılaştırma için %97,5 güven aralığı):
- **S1, kaynak çeşitliliği:** A+B eksi (A ile B'nin ortalaması).
- **S2, kaynağın kendisi:** eICU eksi A+B.

**Yorum kuralı.**
- S1 aralığı sıfırın üstündeyse: "iki farklı kaynağı birleştirmek, görülmemiş üçüncü kaynakta yarar sağladı". Tümüyle −0,005 ile +0,005 arasındaysa: "katkısı küçüktür". Diğer durumda: "gösterilemedi". Karışımın A'dan ve B'den farkı ayrıca verilir; yalnızca zayıf kaynağı geçiyorsa bu açıkça yazılır.
- S2 aralığı hem AUROC'ta hem aynı yatış saatinde sıfırın üstündeyse: "hedefle aynı kaynaktan gelen hastalar, aynı sayıdaki yabancı hastadan daha değerlidir". Yalnızca AUROC'ta üstündeyse fark yatış saatiyle açıklanır ve böyle yazılır.
- "Belirleyici olan hastane sayısı değil kaynaktır" ancak S2 kuralı sağlanır ve tek eICU hastanesi eksi A+B farkının %95 aralığı da (282 ve 1.106 yatış) sıfırın üstündeyse yazılır.
- Sonuç ne olursa olsun raporlanır; deney değiştirilip yinelenmez. Başka deney eklenmez.

**Sınırlar.** "Kaynak"; ülke içi hasta yapısını, kayıt sistemini ve etiket üretimini birlikte içerir, bu deney bunları ayıramaz. PhysioNet'in etiketi yarışmanın, eICU'nunki Moor vd.'nin kurallarıyla üretilmiştir. Yalnızca iki yabancı kaynak vardır. Ölçekleme parametreleri eICU eğitim hastanelerindendir; eksik değerin yerine konan sayıyı da bu belirler. Kollarda sepsis oranı farklıdır; sepsisli sayısı tabloda verilir.
