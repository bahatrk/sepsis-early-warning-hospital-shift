# Protokol Ek 8: Ek analizlerde sonradan belirlenen ayrıntılar

Tarih: 31 Aralık 2026. **Kilitli test açıldıktan sonra**, bu analizler çalıştırılmadan önce yazıldı. Analizlerin kendisi protokolün 6. bölümünde önceden tanımlıydı; aşağıdaki ayrıntılar orada yoktu ve makalede "sonradan" diye belirtilir. Hiçbiri birincil sonucu değiştirmez.

- **Yalnızca antibiyotik kuralı:** Üreyen kültürü olan yatışlar çıkarılır; kalanlarda etiket yalnızca antibiyotik kayıtlarından gelir.
- **Cerrahi yoğun bakım:** SICU, CSICU, CTICU ve CCU-CTICU.
- **Alt gruplar:** eICU `hospital` tablosundaki yatak sayısı, bölge ve eğitim hastanesi alanları. 3'ten az hastane ya da 20'den az sepsisli hasta varsa sonuç verilmez.
- **Eski etiket:** Kültür oranı en az %20 olan test hastaneleri. Yeni etikete göre kabulde sepsisli sayılıp dışlanmış yatışlar geri alınmaz.
- **Kalibrasyon:** Platt ölçeklemesi yalnızca 8 doğrulama hastanesinde kurulur ve test hastanelerine değiştirilmeden uygulanır.
- **Alarm susturma:** Süre (3, 6, 12 saat) doğrulama hastanelerinde K0 ile seçilir: yakalama kaybı en çok 1 puan olan en uzun süre.
- **Etkili değişkenler:** Doğrulama hastanelerinde SHAP; seçimde kullanılmaz.
- **Çoklu karşılaştırma:** Alt küme sonuçlarına düzeltme uygulanmaz; keşfe yöneliktir.
