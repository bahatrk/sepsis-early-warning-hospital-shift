# Protokol Ek 4: Sepsisli kayıtların başlangıç + 3 saatte kesilmesi

Tarih: 31 Aralık 2026. **Kilitli test açılmadan önce** yazıldı; 15 test hastanesinin dosyaları okunmadı. Ek 3'te bundan sonra yeni kol ya da model eklenmeyeceği yazılmıştı; bu ek kol ya da model eklemez, ölçülen büyüklükteki bir hatayı düzeltir ve bütün kollara aynen uygulanır.

**Hata.** PhysioNet 2019'da sepsisli kayıtlar başlangıçtan (t_sepsis) en çok 3 saat sonra biter (2.932 sepsisli kaydın tamamında denetlendi; sepsisli kayıt başına ortalama 9,4–9,6 etiketli saat). Hazırladığımız eICU verisinde etiket yatış sonuna kadar sürüyordu: doğrulama hastanelerinde sepsisli yatış başına ortalama 114 etiketli saat vardı ve bunların %91'i başlangıç + 3 saatten sonraydı. Saatlik AUROC bu nedenle erken uyarıyı değil, çoğunlukla zaten sepsisli olan hastayı tanımayı ölçüyordu.

**Görülen sonuçlar.** Kesilmemiş veriyle eğitilen bütün kolların doğrulama AUROC'u başlangıç + 3 saate kadar 0,50–0,60'tır (K0 0,520; K1 0,518; K2 0,533); kesilmemiş hâlde 0,82–0,83 idi. Kesilmiş veriyle eğitilen tek tohumlu K0 0,761, yalnızca aynı yatış saatindeki hastalar karşılaştırıldığında 0,727 verdi (yalnızca yatış saatini bilen kural: 0,631). Bu değişiklik bu sonuçlar görüldükten sonra yapıldı. Önceki eğitimlerin (Ek 1–3) sonuçları kullanılmaz.

**Yeni kural.**
- Eğitim, doğrulama ve test değerlendirmesinde sepsisli yatışın t_sepsis + 3 saatten sonraki saatleri çıkarılır.
- Etiketsiz uyarlama hastaları kesilmez, çünkü etiketleri kullanılamaz. K2'nin beklenen ölçüm değerleri bütün hastanelerde kesilmemiş, etiketsiz satırlardan hesaplanır.
- Bütün kollar (K0–K2, anchor boosting, öz-dikkat K0–K2) 5 tohumla yeniden eğitilir. Anchor boosting'in gamma değeri ve öz-dikkatin genişlik ve dropout değeri aynı kuralla yeniden seçilir; öz-dikkat K1 ve K2, K0 girdisinde seçilen ayarı kullanır.
- Yakalama, hasta özgüllüğü, yanlış alarm ve fayda skorunun tanımı değişmez; bunlar başlangıç + 3 saatten sonrasını zaten kullanmıyordu.

**Eklenen ikincil ölçüt.** Aynı yatış saatinde AUROC: yalnızca aynı yatış saatindeki sepsisli ve sepsissiz hastalar karşılaştırılır.

**Değişmeyenler.** Hastane bölmesi, etiketin başlangıç tanımı, K2'nin tanımı, durdurma kuralı, birincil ölçüt (saatlik AUROC), P1–P3 ve eşik kuralı. Etiketli saat sayısı azaldığından birincil ölçütün belirsizliği ilk protokoldeki tahminden büyük olabilir.

**Önceki eICU testi.** 24–25 Aralık'ta yapılan tam eICU testinin AUROC ve AUPRC değerleri aynı hatayı taşır (başlangıç + 3 saate kadar v2 0,511 ve 0,562; gbm 0,515 ve 0,595) ve makalede düzeltilecektir.
