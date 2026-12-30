# Protokol Ek 2: Rakip yöntemlerin uygulanması

Tarih: 30 Aralık 2026. **Kilitli test açılmadan önce** yazıldı; 15 test hastanesinin dosyaları okunmadı. K0, K1, K2, bölme, etiket ve ölçütler değişmez.

**1. Anchor boosting.** Çapa, hastane kimliğidir. Doğrulamada en iyi ceza ayarı gamma = 1 çıktı; bu, çapa cezasının olmadığı anlamına gelir ve yöntem K0'a çok yaklaşır. Yöntemin kendisi de sınansın diye cezalı ayarların en iyisi (gamma = 2) de 5 tohumla eğitildi. Testte ikisi de raporlanır; ana tablodaki satır, seçim kuralının verdiği gamma = 1'dir. Doğrulama AUROC / AUPRC: gamma = 1 0,827 / 0,451; gamma = 2 0,825 / 0,446.

**2. Öz-dikkat modeli.** İlk eğitimde (commit 562f585) doğrulama AUROC'u 0,825, AUPRC'si 0,458 oldu; ancak genişlik ve dropout sonucu değiştirmedi ve eğitim AUROC'u (0,813) doğrulamadan düşük kaldı. Bu, ağırlık azalmasının ReZero katsayılarını sıfıra yakın tutup dikkat katmanlarını etkisiz bıraktığını düşündürdü. Uygulama hatası olup olmadığı şu kuralla belirlenir (kural, tanı sonucu görülmeden yazıldı):

- Kayıtlı 5 modelde dikkat katmanları kapatılır (`scripts/22b_dikkat_tani.py`). Doğrulama AUROC'u ortalama **0,002'den az** düşerse katmanlar kullanılmıyor sayılır ve model, ağırlık azalması ReZero katsayılarına ve sapmalara uygulanmadan (AdamW, 1e-2) yeniden eğitilir. Testte yeni sürüm kullanılır.
- Düşüş 0,002 ya da daha fazlaysa ilk sürüm kalır.
- Yeniden eğitim yalnızca bir kez yapılır; sonucu K2'den iyi çıksa da değiştirilmez. İki sürümün doğrulama sonucu da raporlanır.

**3. Boş cinsiyet.** eICU'da cinsiyeti boş olan az sayıda yatış vardır (eğitim kümesinde ya da doğrulamada 388 saat). Ağaç modelleri boş değeri kendisi ele alır; öz-dikkat modelinde 0,5 verilir.
