# Protokol Ek 5: eICU'da aralık dışı değerler

Tarih: 31 Aralık 2026. **Kilitli test açılmadan önce** yazıldı. Ek 4'ten sonra hiçbir model eğitilmedi; eğitim betiğinin ölçek denetimi çalışmayı durdurdu.

**Bulgu.** Ölçekleme parametrelerinde (eICU eğitim hastaneleri) sıcaklığın standart sapması PhysioNet'inkinin 14,3 katı, ortalama arter basıncınınki 3,5 katıdır; diğer yaşamsal bulgularda oran 1,05–1,15'tir. Bu, fizyolojik olmayan kayıtları gösterir. z-puanı bu uç değerlerle hesaplandığından sıcaklık bilgisi özellikle öz-dikkat modelinde büyük ölçüde kaybolur; uç değerler ileri taşındığından ağaç modelleri de etkilenir.

**Kural.** Her değişken için PhysioNet 2019 eğitim hastalarında (A ve B; test kümeleri hariç) görülen en küçük ve en büyük değer bulunur (`scripts/25_deger_araligi.py`). eICU'da bu aralığın dışındaki değer eksik sayılır; sınırlar elle seçilmez, etiket ve model sonucu kullanılmaz. Temizlik ileri taşımadan önce yapılır; eğitim, doğrulama ve test hastanelerine ve PhysioNet'te eğitilmiş modellerin eICU girdisine aynen uygulanır.

**Denetim.** Temizlikten sonra ana yaşamsal bulguların standart sapması PhysioNet'inkinin yarısı ile iki katı arasında değilse eğitim başlamaz. Diğer bütün kurallar Ek 4'teki gibidir.
