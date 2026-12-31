# Protokol Ek 7: Hasta yakalama için doğrulayıcı karşılaştırma (P4)

Tarih: 31 Aralık 2026. **Kilitli test açılmadan önce**, doğrulama hastanelerindeki prova sonucu görüldükten sonra yazıldı.

**Doğrulamada görülen.** K2'nin AUROC'u K0 ve K1'den yüksek değildir (0,754; 0,760; 0,753). Buna karşılık 24 saatte 1 yanlış alarmda zamanında yakalama K2'de 0,584, K0'da 0,497, K1'de 0,473'tür. Bu ölçüt protokolde ikincil olarak tanımlıydı; fark doğrulama verisinde görüldüğü için orada kanıt sayılmaz ve kilitli testte sınanır.

**P4.** Kilitli testte 24 saatte 1 yanlış alarmda K2'nin zamanında yakalaması K1'den ve K0'dan yüksektir. İki karşılaştırma kendi içinde Holm ile düzeltilir; iki yönlü, %5. P4 ikincildir: P1 ve P2 (AUROC) birincil kalır ve sonuçları önce verilir.

**Destek ölçütü.** K2'nin alarmları daha çok sayıda hastaya dağılıyor olabilir (doğrulamada etiketsiz eşikte hasta özgüllüğü 0,694; K0 0,716). Bu nedenle yakalama, bütün kollarda hasta özgüllüğü %70 iken de karşılaştırılır. P4'ün yararlı bir üstünlük sayılması için bu farkın da aynı yönde ve güven aralığının sıfırın üstünde olması gerekir; değilse kazanç "alarmların daha çok hastaya dağılması" olarak yazılır.

**Hesap düzeltmesi.** Önceki sürümde yakalamanın güven aralığında eşik sabit tutuluyordu. Artık her hastane yeniden örneklemesinde eşik yeniden bulunur. Nokta tahminleri değişmez; provadaki eski aralıklar kullanılmaz.

**Kilit.** Bu ekten sonra model, girdi, eşik ya da ölçüt değiştirilmez. Prova aynı sürümle yinelenir, kilitli test bir kez açılır ve sonuç yönü ne olursa olsun raporlanır.
