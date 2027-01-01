# Ek 14: Düzeltilmiş veriyle yinelenen son parçalar

Tarih: 1 Ocak 2027. Koşudan önce yazıldı. Makalenin önceki sürümünde EM, hastane bazlı normalizasyon ve CORAL λ taraması birim düzeltmesinden önceki veriyle verilmişti. PhysioNet hedef testleri daha önce açılmıştır; sonuçlar **sonradan** diye belirtilir ve hiçbir seçimde kullanılmaz.

- **Deep CORAL:** λ = 10, 100, 1000; ayarlar kayıtlı `gru` koşusuyla aynı, yalnızca λ değişir; 5 tohum, iki yön, yeniden eğitim. Kural değişmedi: birincil λ, kaynak doğrulama AUPRC'si en yüksek olandır.
- **Hastane bazlı normalizasyon:** yeniden eğitim yok. Kayıtlı `gru` modellerine hedef girdisi, hedef hastanenin etiketsiz uyarlama hastalarının ortalama ve standart sapmasıyla verilir. Önce modelin kayıtlı skorları yeniden üretip üretmediği denetlenir.
- **EM:** düzeltilmiş veriyle eğitilmiş modellerin kayıtlı kestirimleri derlenir.
- **Aynı yatış saatinde AUROC:** PhysioNet'in kaynak içi ve hedef testinde kayıtlı skorlardan hesaplanır; eICU'daki değerlerin karşılaştırma noktasıdır.
