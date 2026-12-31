# Protokol Ek 10: Hasta sayısı mı, hastane sayısı mı?

Tarih: 31 Aralık 2026. **Ek 9'un sonucu görüldükten sonra**, bu deney çalıştırılmadan önce yazıldı. Soru Ek 9 verisinde fark edildiği için bu deney bağımsız bir doğrulama değildir; aynı hastanelerde, daha geniş bir düzende yapılan bir sınamadır ve makalede böyle yazılır.

**Ek 9'da görülen.** Toplam hasta sayısı sabitken (564 yatış) 1, 3, 10 ve 30 hastaneyle eğitilen K0'ın AUROC'u 0,654; 0,657; 0,660; 0,657'dir. Bütün hastalar kullanıldığında 0,679'dan 0,754'e çıkar. Koşulara uydurulan doğrusal modelde hasta sayısının iki katına çıkması +0,022, hastane sayısının iki katına çıkması yaklaşık 0 AUROC getirir. Tek bir küçük boyutta görüldüğü için daha büyük eğitim kümelerinde de geçerli olup olmadığı bilinmemektedir.

**Düzen.** Toplam yatış sayısı beş düzeydedir: en büyük onuncu hastanenin yarısı ve kendisi; en büyük beşinci hastanenin kendisi, 2 ve 4 katı. Her düzeyde 1, 3, 10 ve 30 hastane, 10'ar rastgele küme. Tek hastane yalnızca en az 5 hastane o sayıda yatışa sahipse kullanılır. Yatışlar hastanelere olabildiğince eşit dağıtılır; eşitsizlik "etkin hastane sayısı" (1 / payların kareleri toplamı) ile hesaba katılır. Model, tur sayısı ve değerlendirme Ek 9 ile aynıdır.

**Birincil karşılaştırma (tek).** K0 AUROC'u için doğrusal model: log2(toplam yatış) ve log2(etkin hastane sayısı). Hasta etkisi eksi hastane etkisi; %95 güven aralığı değerlendirme hastaneleri ve eğitim çekimleri birlikte yeniden örneklenerek (B = 2000).

**Yorum kuralı.**
- Aralık sıfırın üstündeyse: yeni hastanedeki başarımda hasta sayısı hastane sayısından daha belirleyicidir.
- "Hastane çeşitliliğinin ortalama başarıma katkısı küçüktür" ancak hastane etkisinin aralığı tümüyle −0,005 ile +0,005 arasındaysa yazılır (hasta etkisinin yaklaşık dörtte biri).
- "Hastane çeşitliliği etkisizdir" hiçbir durumda yazılmaz; çekimler arası standart sapma ve en kötü çekim ayrıca verilir, çünkü çeşitlilik kötü sonuç riskini azaltıyor olabilir.
- Sonuç ne olursa olsun raporlanır; deney değiştirilip yinelenmez.

**Sınırlar.** Tek hastanelik kümeler büyük hastanelerdir. Bütün hastaneler aynı veri tabanından ve ülkeden gelir. Sonuç bu model ailesi ve sepsis görevi için geçerlidir.
