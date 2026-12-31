# Protokol Ek 9: Eğitim hastanesi sayısı ve ölçüm sütunları

Tarih: 31 Aralık 2026. **Kilitli test açıldıktan ve sonuçları görüldükten sonra**, bu deney çalıştırılmadan önce yazıldı. Makalede "sonradan planlanan deney" olarak belirtilir; keşfe yöneliktir.

**Soru.** Kilitli testte, 30 hastaneyle eğitilen modelde ölçüm davranışı sütunlarını çıkarmak (K1) başarımı düşürdü. Bu, eğitimdeki hastane sayısına bağlı mı? Beklenti: tek hastanede model o hastanenin ölçüm alışkanlığını öğrenir ve sütunlar taşınmaz; hastane sayısı arttıkça taşınabilir bilgi ayrışır.

**Eğitim.** 30 eğitim hastanesinden 1, 3, 10 ve 30 hastanelik kümeler; her sayı için 10 çekim. Hastane sayısı artınca hasta sayısı da arttığı için iki düzen vardır:

- **Eşit (birincil):** Her modelin toplam yatış sayısı aynıdır (M) ve hastanelere olabildiğince eşit dağıtılır. M, en büyük onuncu eğitim hastanesinin yatış sayısıdır; tek hastanelik kümeler en büyük 10 hastanedir. Her çekim 2 kez (farklı hasta örneği ve tohum) yinelenir.
- **Doğal (ikincil):** Seçilen hastanelerin bütün yatışları kullanılır; her çekim bir kez, 30 hastane iki tohumla.

**Model.** K0, K1, K2; LightGBM ayarları ana deneydekiyle aynıdır. İki fark: yaprak başına en az örnek sayısı satır sayısıyla orantılı küçültülür (en az 100); tur sayısı 300'de sabittir, doğrulama ile seçilmez. 100 ve 600 tur duyarlılık olarak verilir. K2'nin beklenen değerleri yalnızca o koşunun eğitim hastalarından ve değerlendirme hastanelerinin etiketsiz uyarlama hastalarından hesaplanır.

**Değerlendirme.** Eğitime hiç girmeyen 23 hastane (8 doğrulama ve 15 test), uyarlama hastaları hariç, başlangıç + 3 saatte kesilmiş. Bu hastanelerde hiçbir seçim yapılmaz.

**Birincil karşılaştırma (tek).** Eşit düzende etkileşim: 30 hastanedeki (K0 − K1) AUROC farkı eksi 1 hastanedeki (K0 − K1) farkı. %95 güven aralığı (B = 2000) hem değerlendirme hastaneleri hem eğitim çekimleri yeniden örneklenerek bulunur.

**Yorum kuralı.**
- Aralık sıfırın üstündeyse: sütunların değeri hastane sayısıyla artar.
- "Az hastanede çıkarmak daha iyidir" ancak 1 hastanede (K0 − K1) aralığı sıfırın altındaysa yazılır.
- "Az hastanede düzeltme işe yarar" ancak 1 hastanede hem (K2 − K0) hem (K2 − K1) aralığı sıfırın üstündeyse yazılır.
- Aralık sıfırı içeriyorsa etkinin gösterilemediği yazılır. Sonuç ne olursa olsun raporlanır ve deney değiştirilip yinelenmez.

**Sınırlar.** Tek hastanelik kümeler yalnızca büyük hastanelerdir. 30 hastanede çekimler aynı hastaneleri içerir, yalnızca hastalar değişir. K0 ile K1 farkının kilitli testteki yönü önceden bilinmektedir.
