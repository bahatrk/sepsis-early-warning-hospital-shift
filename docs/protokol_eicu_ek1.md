# Protokol Ek 1: Durdurma kuralı

Tarih: 30 Aralık 2026. **Kilitli test açılmadan önce** yazıldı; 15 test hastanesinin dosyaları okunmadı. İlk protokol (commit 77fb83b) değiştirilmeden depoda durur.

**Neden:** İlk eğitimde (commit 4d5bc69) tur sayısı, eğitim ile doğrulama arasındaki AUPRC farkı en çok 0,05 olacak biçimde seçildi. Bu kural 15 koşunun 9'unda modeli 300 turun 10. turunda durdurdu (K0: 5/5, K2: 4/5; K1: 40–50 tur). Eğitim ve doğrulama kümeleri farklı hastanelerden geldiğinden AUPRC farkı yalnızca aşırı öğrenmeyi değil, hastanelerin sepsis oranı farkını da yansıtır. Aynı koşularda AUROC farkı en çok 0,014'tür. Bu durumda kollar farklı eğitim aşamalarında karşılaştırılmış olur.

**Görülen doğrulama sonuçları (AUROC, 5 tohum):** K0 0,774 ± 0,007; K1 0,802 ± 0,002; K2 0,792 ± 0,011. Bu değişiklik bu sonuçlar görüldükten sonra yapılmıştır; üç kola aynen uygulanır.

**Yeni kural:** Ağaçlar en çok 1000 tura kadar eklenir. Her 10 turda doğrulama AUPRC'si ölçülür; en yüksek olduğu tur seçilir, 100 tur boyunca iyileşme olmazsa eğitim durur. Diğer bütün LightGBM ayarları aynıdır.

**Aşırı öğrenme ölçütü:** Eğitim − doğrulama AUROC farkı en çok 0,05; AUROC sepsis oranından doğrudan etkilenmez. AUPRC farkı da raporlanır. Ölçütü aşan koşu çıkarılmaz, sayısı yazılır.

**Değişmeyenler:** Hastane bölmesi, etiket, K2'nin tanımı, birincil ölçüt, eşik kuralı ve test kuralı. Bu ekten sonra kollarda ayar değişikliği yapılmayacaktır.
