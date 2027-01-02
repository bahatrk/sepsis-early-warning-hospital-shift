# Yakın çalışmalar: okuma notları (1 Ocak 2027)

Kendi cümlelerimizle yazıldı; makaleye alınmadan önce sayılar kaynaktan yeniden denetlenecek. "Okunma" sütunu neyin okunduğunu gösterir.

| Çalışma | Okunma | Ne yaptılar? | Bizim sorumuza yakınlığı | Bizim farkımız |
|---|---|---|---|---|
| Rockenschaub vd., 2024, Crit Care Med, 10.1097/CCM.0000000000006359 | Tam metin (sonuç bölümünün sonu hariç), ekler okunmadı | Dört veri tabanı, derin öğrenme; tek veri tabanı, üçünün birleşimi ve beş genelleme yöntemi; ölüm, böbrek hasarı, sepsis | En yakın. Birleşik eğitim, en iyi tek veri tabanı düzeyinde; genelleme yöntemleri ek kazanç vermiyor. Birleştirince hasta sayısı da büyüyor, sabitlenmiyor. Kaç merkez gerektiğinin bilinmediğini, eICU'nun tek merkez sayıldığını ve ağaç modellerinin sınanmadığını yazıyorlar | eICU içindeki hastaneleri ayırıyoruz; toplam hasta sayısını sabit tutup hastane sayısını değiştiriyoruz; ağaç modeli |
| Tranchellini vd., 2026, npj Digit Med, 10.1038/s41746-026-02364-4 | Ana bölümler ve sınırlılıklar (anahtar cümle taraması) | HiRID, MIMIC-IV, eICU; etiketli hedef verinin miktarına göre beş kurulum stratejisi | Hedef hastanenin veri miktarını değiştiriyorlar. eICU'nun farklı davranışını çok merkezli çeşitlilikle açıklayabileceklerini söylüyor, sınamıyorlar. Etiket başlangıçtan sonra en çok 13 saat sürüyor | Kaynak tarafında hasta ve hastane sayısını ayırıyoruz; hedefte etiket kullanmıyoruz; etiket bitişinin sonuca etkisini ölçüyoruz |
| Londschien vd., 2026, RSS Data Sci AI, 10.1093/rssdat/udag001 (arXiv 2507.21783v2 okundu) | İlk yarı; ikinci yarı okunacak | Dokuz veri tabanı, anchor boosting; hedef hasta sayısına göre üç bölge | Kazançlar çoğunlukla %1 dolayında, en farklı hedeflerde %3–4. Hastane sayısı ile hasta sayısını ayırdıkları bir bölüm okunan kısımda yok | Yöntemlerini rakip olarak koştuk; çapa hastane; sepsis |
| Singh vd., 2022, PLOS Digit Health, 10.1371/journal.pdig.0000023 | Anahtar cümle taraması | eICU, ölüm; hastane başına 1.631, bölge başına 5.000 örnek sabit; birinden diğerine aktarım | Örneklem büyüklüğünü sabitliyorlar, ama hastane sayısını sabit toplam boyutta değiştirmiyorlar | Aynı toplam boyutta 1, 3, 10, 30 hastane |
| Johnson vd., 2018, arXiv 1812.02275 | Özet okuma | eICU, ölüm; 46 hastane, lojistik regresyon; çok hastaneli model ile yerel model | Yerel hasta sayısını değiştiriyorlar, hastane sayısını değiştirmiyorlar | Aynı |
| Moor vd., 2023, eClinicalMedicine, 10.1016/j.eclinm.2023.102124 | Anahtar cümle taraması | Dört veri tabanı, sepsis; dışarıda AUC 0,761; tahminleri birleştirme | Veriyi birleştirip yeniden eğitmek, tahminleri birleştirmekten iyi çıkmamış. Yatış düzeyinde AUC, bizim saatlik AUROC'umuzla doğrudan karşılaştırılamaz | Etiket kuralını aldık; saatlik değerlendirme |
| Futoma vd., 2021, Crit Care Explor, 10.1097/CCE.0000000000000453 | Anahtar cümle taraması | İki hastane, vazopressör; ölçüm göstergeleri | Yalnızca göstergelerle kurulan model kötü taşınıyor; eğitimde tutup değerlendirmede atmak en iyi genelleyen yol | Çok hastane; PhysioNet ile eICU'da zıt sonuç |
| "When Missingness Identifies the Hospital", 2026, ön baskı 202610.1449 | Yalnızca özet | PhysioNet A/B, ölçüm göstergeleri | Göstergeler hastaneyi neredeyse kusursuz ele veriyor, çıkarmak dış AUROC'u az değiştiriyor | Hakem denetiminden geçmedi; tam metin okunacak |
| JMIR 2026, e72083 (değerlendirme stratejisi) | Yalnızca özet | BerlinICU, MIMIC-IV; değerlendirme biçiminin etkisi | Değerlendirme biçimi aynı modelin sonucunu değiştiriyor | Etiket bitişi ve yatış saati; tam metin okunacak |
| Compton vd., 2023, MLHC (When More is Less) | Yalnızca özet | Göğüs grafisi; dış veri eklemek görevlerin %43'ünde en kötü grup başarımını düşürüyor | "Daha çok hastane her zaman iyi değil" | Tam metin okunacak |

## Hedefli tarama: "hasta sayısı mı, merkez sayısı mı?" (1 Ocak 2027)

PubMed (4 sorgu, 50'den fazla kaydın başlık ve özeti), web ve arXiv/medRxiv (8 sorgu). Sistematik derleme değildir.

**Sonuç: soru yeni değil.** Toplam veri miktarı sabitken kaynak çeşitliliğini sınayan çalışmalar var ve çoğu çeşitliliğin yararlı olduğunu buluyor:

| Çalışma | Alan | Okunma | Bulgu | Bizden farkı |
|---|---|---|---|---|
| Burger vd., ICareFM, medRxiv 2025.07.25.25331635 (yeni sürüm) | Yoğun bakım | Anahtar bölümler; ek okunmadı | 250.000 yatışta boyutu eşitlenmiş karşılaştırma: çok kurumlu model, yalnızca Charité ile eğitilenden daha iyi taşınıyor (%39 kazanma, %22 kaybetme; yerel uyarlamayla %57, %20) | Tek boyut, tek merkez; farklı ülke ve veri tabanları; kaç hastane olduğu ve sepsis sonucu verilmiyor. Hakem denetiminden geçmedi |
| Tayebi Arasteh vd., 2023, PMC10730705 | Göğüs grafisi | Anahtar bölümler | 60.000 görüntü eşit: dış başarım çeşitliliğe bağlı; en iyi tek merkezle fark bazı testlerde anlamsız | Görüntü; beş kurum |
| Vali-Betts vd. (digitalcommons uthmed_docs/1938) | Patoloji görüntüsü | Yalnızca özet | Üç kaynaktan 684 görüntü, tek kaynaktan 760 görüntüden iyi | Görüntü; küçük veri |
| Prostat PET, 2024, 10.1186/s13014-024-02491-w | Görüntü | Yalnızca özet | Eşit veri miktarında çok merkezli eğitim daha iyi | Görüntü |
| Savalli vd., 2024, 10.1371/journal.pdig.0000699 | COVID-19, tablo verisi, 14 hastane | Yalnızca özet | Hastanelerin çoğunda yerel eğitim, birleştirmekten iyi; küçük hastanelerde birleştirmek iyi | Boyut sabitlenmiyor |

**Bizde farklı olan:** hastane sayısını 1–30 arasında kademeli değiştirmek, beş toplam boyutta, aynı veri tabanının içinde, ağaç modeliyle ve sepsiste. Sonuç ters yönde: aynı veri tabanındaki hastane çeşitliliğinin katkısı yaklaşık sıfır.

**Olası uzlaşma (hipotez, sınanmadı):** literatürdeki yarar, hastaneler arası değil veri tabanları/ülkeler arası çeşitlilikten geliyor olabilir. Destekleyen gözlem: eICU'dan tek hastane ve 564 yatışla eğitilen K0 23 hastanede 0,654; PhysioNet'in yaklaşık 14.000 hastasıyla eğitilen modeller 15 kilitli eICU hastanesinde 0,53–0,61. Değerlendirme kümeleri, etiket tanımı ve yatış saati etkisi farklı olduğundan doğrudan karşılaştırma değildir.

Ayrıca: 10.1016/j.jbi.2025.104887 (yalnızca özet) eICU'da yalnızca klinisyen davranışına dayanan bir kötüleşme modelinin test hastanelerinin %94'üne taşındığını bildiriyor; "ölçüm sütunları eICU içinde taşınıyor" bulgumuzla uyumlu.

## Hedefli tarama: yatış saati (2 Ocak 2027)

Ek 15 sonucu görüldükten sonra yapıldı; 3 web ve 3 PubMed sorgusu. Sistematik değildir.

**Bilinen:** Yatış saatinin sepsis modellerinde kestirme yol olabildiği yeni bir bulgu değildir; makalede öyle sunulmaz.

- **Do vd., 2026, J Med Internet Res, 10.2196/72083 (PMC13058531; ilgili bölümler okundu). En yakın çalışma.** MIMIC-IV'te eğitilen model BerlinICU'da sınanıyor (0,84 → 0,67). Kontrol hastalarının süresini sepsis başlangıcına eşlemek iç testte AUROC'u 0,06 düşürüyor, BerlinICU'da neredeyse değiştirmiyor; eşlemeyle aradaki fark 0,11. Bizden farkı: tek eğitim kaynağı; eğitim boyutu ve kaynak çeşitliliği değişmiyor; aktarım kaybının ne kadarının yatış saatiyle ilişkili olduğu sorulmuyor. Yazarlar klinik kullanımı eşlemesiz değerlendirmenin daha iyi yansıttığını savunuyor: tartışmada yanıtlanmalı (biz iki ölçütü de veriyoruz; aynı saat ölçütü tanı için, genel ölçüt kullanım için).
- **SepsisFlow, arXiv 2611.13661 (özetleyici araçla; doğrudan okunmadı, makaleye girmeden okunmalı).** Yalnızca yaş, cinsiyet, birim ve yatış saati kullanan bir referans model ekliyor; dış testteki düşüşü yatış saatine ayırmıyor.
- **Front Med 2026, 10.3389/fmed.2026.2004920 (yalnızca arama özeti).** PhysioNet'te geçen süreyi eklemenin AUROC'u yükselttiğini ve bunun kayıt uzunluğundan doğduğunu bildiriyor.
- **medRxiv 2025.06.26.25330281 (yalnızca arama özeti).** Vaka–kontrol eşlemesi ve sepsis; okunmalı.

**Rastlanmayan (bu sorgularda):** hasta sayısı eşitken yabancı kaynağın dezavantajını yatış saatiyle ilişkili ve ilişkisiz olarak ayıran bir deney. "İlk" denmez.
