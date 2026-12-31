# Ek 12: Üç kol ve öz-dikkat, PhysioNet A→B ve B→A

Tarih: 1 Ocak 2027. PhysioNet hedef testleri 13 modelle daha önce açılmıştı; bu koşular **sonradan** eklenmiştir ve ana tabloyu tamamlamak içindir. Yeni hipotez sınanmaz, sonuca göre ayar değiştirilmez.

- **K0 = `gbm`, K1 = `gbm_davranissiz`:** var olan koşular, değişmez.
- **K2 = `gbm_duzeltilmis`:** aynı LightGBM ayarı ve seçim kuralı; beklenen sıklık kaynakta eğitim hastalarından, hedefte etiketsiz uyarlama hastalarından.
- **Öz-dikkat = `dikkat`:** eICU'daki mimari ve eğitim (Ek 6); genişlik ve dropout yön başına yalnızca doğrulamada, tohum 0 ile seçilir.
- **Anchor boosting uygulanmaz:** yöntem eğitimde birden çok hastane ister; burada tek kaynak hastane var. Ana tabloda "uygulanamaz" yazılır.
- 5 tohum, iki yön; eşikler ve hasta gruplu bootstrap var olan tablolarla aynı.
