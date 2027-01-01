# Ek 13: PhysioNet'te eğitilmiş modeller bütün eICU hastanelerinde

Tarih: 1 Ocak 2027. Koşudan önce yazıldı; kilitli test açılmış olduğu için makalede **sonradan** diye belirtilir. Model eğitilmez, eşik seçilmez. Amaç, makalenin önceki sürümündeki geçersiz 208 hastane sonucunu düzeltilmiş etiketle yinelemek ve hastane düzeyinde şekillerin verisini üretmektir.

- **Modeller:** v2, gbm, rf; hastane A ve B'de eğitilmiş, 5 tohum.
- **Veri:** düzeltilmiş (Moor) etiket, başlangıç + 3 saatte kesme, aralık dışı değerler eksik (Ek 4–5); eICU Demo hastaları hariç. Sonuç üç grupta verilir: bütün hastaneler, etiketi yeterli 53 hastane (kabulde dahil sepsis ≥ %15), diğerleri. **Ana okuma etiketi yeterli hastanelerdir;** diğerlerinde sepsisliler negatif sayılmış olabilir.
- **Hastane başına analiz:** en az 10 sepsisli hastası olan hastaneler; AUROC ve aynı yatış saatinde AUROC.
- **Ölçüm sıklığı ile başarım kaybı:** kayıp = kaynak içi test AUROC − hastanedeki AUROC. Uzaklık = 34 değişkenin saatlik ölçülme oranlarının kaynak hastanenin eğitim hastalarından ortalama mutlak farkı. Spearman korelasyonu, hastane yeniden örneklemeli %95 GA. Keşfe yöneliktir; nedensel yorum yapılmaz, çoklu karşılaştırma düzeltmesi uygulanmaz.
