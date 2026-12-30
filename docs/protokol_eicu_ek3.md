# Protokol Ek 3: Üç kolun öz-dikkat modelinde sınanması

Tarih: 30 Aralık 2026. **Kilitli test açılmadan önce** yazıldı; 15 test hastanesinin dosyaları okunmadı. Birincil ölçüt ve P1, P2 hipotezleri (LightGBM, K0–K2) değişmez.

**Ek 2'nin sonucu.** Kayıtlı ilk sürümde dikkat katmanları etkisizdi (kapatılınca AUROC düşüşü 0,0000). Model kurala göre bir kez yeniden eğitildi; yeni sürümde katmanlar kullanılıyor (ortalama düşüş 0,018). Doğrulama AUROC / AUPRC (5 tohum): öz-dikkat 0,835 ± 0,003 / 0,477 ± 0,008; K2 (LightGBM) 0,833 ± 0,001 / 0,467 ± 0,001. Öz-dikkat modeli doğrulamada K2'den az farkla iyidir. Testte bu sürüm kullanılır.

**Eklenen ikincil analiz (P3).** Hastaneye göre düzeltme bir model değil, girdi dönüşümüdür; bu nedenle modelden bağımsız olması beklenir. Öz-dikkat modeli aynı üç girdiyle karşılaştırılır: K0 (sütunlar olduğu gibi, eğitildi), K1 (çıkarılmış), K2 (hastaneye göre düzeltilmiş). **P3:** Öz-dikkat modelinde K2 girdisi, K0 ve K1 girdisinden yüksek AUROC verir.

- Ayarlar K0 girdisinde seçilenlerdir (genişlik 64, dropout 0,3); K1 ve K2 için ayar taraması yapılmaz. 5 tohum.
- Bu analiz doğrulama sonuçları görüldükten sonra eklendi ve ikincildir. P1 ve P2'nin Holm düzeltmesine girmez; güven aralığıyla ayrıca raporlanır.
- Sonuç ne olursa olsun bütün kollar raporlanır. Bundan sonra yeni kol ya da model eklenmeyecektir; sıradaki adım kilitli testtir.
