# Protokol Ek 6: Öz-dikkat modelinde yığınların oluşturulması

Tarih: 31 Aralık 2026. **Kilitli test açılmadan önce**, Ek 4–5 koşularının doğrulama sonuçları görüldükten sonra yazıldı.

**Bulgu.** Ek 4–5 kurallarıyla eğitilen öz-dikkat modelinde K1 ve K2 girdisinin 10 koşusunun tamamında eğitim kaybı düşmek yerine yükseldi (ör. 2,42 → 3,57) ve en iyi dönem çoğunlukla 1 ya da 2 oldu. Doğrulama AUROC'u: K0 0,723, K1 0,639, K2 0,665. Bu, optimizasyon hatasıdır; girdilerin karşılaştırılmasında kullanılamaz.

**Neden.** Eğitim yığınları benzer uzunluktaki yatışlardan oluşturuluyordu. Sepsisli kayıtlar başlangıç + 3 saatte kesilince (Ek 4) uzunluk etiketle ilişkili hâle geldi ve yığınlar arasında sepsisli saat oranı çok değişti. Yapay veride (zayıf sinyal, tek tohum, 10 dönem) aynı davranış yeniden üretildi: uzunluğa göre yığında kayıp 2,36 → 2,55, rastgele yığında 1,37 → 0,85. Moor vd. (2023) kodunda da eğitim yığınları rastgeledir.

**Kural.** Eğitim yığınları rastgele yatışlardan oluşturulur. Başka hiçbir ayar değişmez. Üç girdi de (K0, K1, K2) aynı biçimde yeniden eğitilir; genişlik ve dropout yine K0 girdisinde seçilir. Eğitim kaybı yükselen koşu çıktıda işaretlenir. Testte yalnızca bu sürüm kullanılır; sonuç ne olursa olsun öz-dikkat modeli bir daha değiştirilmez. Önceki koşular silinmez, bu belgedeki sayılarla raporlanır.

LightGBM kolları (K0–K2) ve anchor boosting etkilenmez; birincil karşılaştırmalar (P1, P2) değişmez.
