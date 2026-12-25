# Test kilidi ve seçimlerin yapıldığı kümeler

Bu belge hocanın 9 Aralık listesindeki 3. madde içindir: model, eşik ve hiperparametre seçimlerinin nerede yapıldığını ve test
kümesine daha önce bakıldığını açıkça kaydeder. Makalenin Materyal ve Metot (TR/EN) ve Kısıtlılıklar bölümlerine buradan aktarılır.

## 1. Kümeler

Hasta düzeyinde, dondurulmuş bölme (`splits/bolme.csv`, `scripts/01_make_split.py`). Her yönde: kaynak hastanede eğitim / doğrulama /
kaynak içi test; hedef hastanede etiketsiz adaptasyon / hedef test. Bir hasta bir yönde yalnızca bir kümededir; her koşu kümeler arası
kesişimi denetler (`kesisim.md`).

## 2. Seçimlerin yapıldığı küme (kod düzeyinde)

| Seçim | Kullanılan veri | Kod |
|---|---|---|
| Ön işleme parametreleri (ortalama/std) | yalnızca eğitim hastaları | `02_preprocess.py` (`fit_params`) |
| En iyi epoch / ağaç turu | doğrulama AUPRC, eğitim − doğrulama AUPRC farkı ≤ 0,05 şartıyla | `06_train_model.py`, `gbm.py` (`train_gbm`) |
| Düzenlileştirme (dropout, weight decay, gap_limit; LightGBM yaprak/örnek/L2; MLP alpha) | yalnızca doğrulama; test yüklenmez | `08_regularization_sweep.py` ("test yüklenmez"), `sk_baselines.py` |
| Alarm eşiği | doğrulama saatlerinin %5'i alarm | `06_train_model.py` satır "eşik yalnızca doğrulamadan" |
| Uyarlanmış eşik | hedefin **etiketsiz** adaptasyon skorları, aynı %5 oran | `06_train_model.py` (`thr_a`) |
| Platt kalibrasyonu, EM öncül kestirimi | kaynak doğrulama etiketleri + hedefin etiketsiz skorları | `calibration.py` |
| Birim uyumu kuralları | hiçbir yönde test kümesinde olmayan 8.000 hastanın etiketsiz dağılımları | `10_birim_denetimi.py`, `uyum.py` |
| Web modeli için tohum | doğrulama AUPRC | `13_web_modeli.py` |

Hedef test ve kaynak içi test hiçbir seçimde girdi olarak kullanılmaz; yalnızca raporlanır.

## 3. Test kümesine daha önce bakıldı (açık beyan)

Kod düzeyinde hiçbir seçim testten yapılmasa da, **araştırmacı olarak test sonuçlarını geliştirme sırasında gördük**:

1. `06_train_model.py` her koşuda eğitim, doğrulama, kaynak içi test ve hedef test sonuçlarını birlikte yazar. Projenin başından beri
   (GRU, GRU-D, ardından 13 model/kol) her yeni kolun hedef test sonucu, sonraki kolların tasarımından önce görüldü.
2. Hangi deney kollarının denendiği (maskdrop, hastane bazlı normalizasyon, CORAL, önem ağırlıklandırma, ek baseline'lar) kısmen
   önceki kolların hedef test sonuçlarına bakılarak belirlendi.
3. `gbm_davranissiz` kolu `gbm` ile aynı anda, sonuçlar görülmeden tasarlandı (depo geçmişi: ikisi aynı commit'te, 19ebc1f). Ancak bu
   kolun ve "ölçüm davranışı" bulgusunun **makalenin ana katkısı olarak öne çıkarılması sonuçlar görüldükten sonra** oldu.
4. Kendi model v2'nin bileşenleri (ölçüm davranışı sütunlarının çıkarılması, etiketsiz eşik uyarlaması, birim uyumu) daha önce ayrı
   ayrı denenmiş ve hedef test sonuçları görülmüş bileşenlerden oluşturuldu. Bu yüzden v2 – temel yöntem karşılaştırması tamamen
   önceden belirlenmiş (pre-registered) bir değerlendirme değildir.
5. Birim uyumu kuralları test dışı hastalardan belirlendi, ama karar anında önceki test sonuçları biliniyordu.

**Sonuç ve önlem.** Hedef test sonuçları iyimser olabilir; özellikle ölçüm davranışı bulgusu ve v2'nin A→B üstünlüğü sonradan
öne çıkarılmıştır. Bu nedenle (a) bütün kollar ve hipotezler, desteklenmeyenler dahil, raporlanır; (b) yapılandırma bu belgenin
tarihinde dondurulmuştur ve bundan sonra test sonucuna göre değişiklik yapılmayacaktır; (c) bulgunun bağımsız bir veri kaynağında
(eICU-CRD / MIMIC-IV; PhysioNet erişim başvurusu 30 Kasım 2026'da yapıldı) önceden belirlenmiş ayarlarla doğrulanması planlanmıştır.

## 3a. Kilit tarihleri ve depo sürümleri

| Ne donduruldu | Tarih | Commit |
|---|---|---|
| Hasta düzeyinde bölme (`splits/bolme.csv`) | 2 Kasım 2026 | 120bf16 |
| Birim uyumu kuralları, v2 tanımı, ablasyon kolları, değerlendirme kodu; bu belge | 2 Aralık 2026 | 58532a4 |
| Web uygulaması model ağırlıkları (`artifacts_web/`) | 3 Aralık 2026 | 9ad83b5 |

Kilitten sonra model, öznitelik, eşik kuralı ya da hiperparametre değiştirilmemiştir.

**Kilitten sonra eklenen analiz (post hoc).** Eşit alarm bütçesi analizi (`scripts/14_alarm_butcesi.py`, %2 / %5 / %10) danışman
isteğiyle 18 Aralık 2026'da eklendi (commit fcf5c25). Yeniden eğitim yoktur; Bölüm 25'in kayıtlı skorları yeniden değerlendirilir ve
eşikler yalnızca doğrulama ya da hedefin etiketsiz adaptasyon skorlarından seçilir. Test sonuçları bilindikten sonra eklendiği için
sonradan yapılmış bir analiz olarak raporlanır.

**Kilitten sonra eklenenler (22 Aralık 2026).** Düzeltme öncesi veriyle raporlanan 8 model (gbm_davranissiz_iw, rf, et, mlp,
gru_ozelliksiz, gru_maskdrop, gru_coral, grud_decaysiz) değişmeyen eğitim kodu ve ayarlarla düzeltilmiş veride 5 tohumla eğitildi; web
paketi 13 modele genişletildi (v2 ve gbm ağırlıkları değişmedi). eICU dönüşüm ve değerlendirme kodu eICU-CRD Demo üzerinde geliştirildi
(commit ef30159); Demo bu nedenle bağımsız test sayılmaz. Tam eICU-CRD, Demo hastalarının bütün yatışları çıkarılarak, kod değiştirilmeden
bir kez çalıştırılır. En güçlü temel yöntemin tanımı hedef test AUROC'undan kaynak doğrulama AUROC'una çevrildi; seçilen model (gbm)
değişmedi.

**Tam eICU-CRD testi (24–25 Aralık 2026).** Colab Bölüm 32, commit ef30159'daki kodla ve kod, model ya da eşik kuralı değiştirilmeden bir
kez çalıştırıldı (sonuçlar: `ozet_sonuclar/eicu_tam/`). Eşit bütçe karşılaştırması (%2, %5, %10) bu kodda önceden tanımlıydı. Çakışma
kontrolünün bulgusu (boş hayati bulgu dizilerinin eşleşmesi ve B'deki 2 kaydın 2 eICU yatışıyla birer pencere paylaşması) ve bu çiftlerin incelenmesi ve çakışan yatışlar
çıkarılarak nokta metriklerinin yeniden hesaplanması (`scripts/17_eicu_cakisma_incele.py`) sonuç görüldükten sonra eklendi; model,
eşik kuralı ya da kod seçimi için kullanılmadı.

**Kilitten sonra yapılan teknik düzeltme.** `src/sepsis/api/modeller.py` LightGBM modelini satır sonlarını LF'ye çevirerek yükler ve
`.gitattributes` `artifacts_web/` dosyalarının satır sonu çevrimini kapatır (Windows'ta CRLF çevrimi model dosyasını okunamaz hâle
getiriyordu). Model ağırlıkları ve tahminler değişmez.

## 4. Makaleye girecek metin

**TR (Materyal ve Metot, son paragraf):** Model, alarm eşiği ve hiperparametre seçimleri yalnızca kaynak hastanenin doğrulama kümesi
(eşik uyarlaması ve kalibrasyon için ek olarak hedef hastanenin etiketsiz adaptasyon kümesi) kullanılarak yapılmıştır; kaynak içi
test ve hedef test kümeleri hiçbir seçimde kullanılmamıştır. Bununla birlikte, test sonuçları geliştirme sürecinde araştırmacılar
tarafından görülmüş ve hangi deney kollarının deneneceğine ve hangi bulgunun öne çıkarılacağına dair kararlar bu bilgiyle verilmiştir.
Özellikle ölçüm davranışı bulgusu sonuçlar görüldükten sonra öne çıkmıştır; bu nedenle test sonuçları iyimser olabilir ve bulgunun
bağımsız bir veri kaynağında doğrulanması gerekmektedir.

**EN (Materials and Methods, final paragraph):** Model, alarm-threshold and hyperparameter selection used only the source-hospital
validation set (plus the target hospital's unlabeled adaptation set for threshold adaptation and calibration); the in-source test and
target test sets were never used for any selection. However, test results were seen by the authors during development, and decisions
about which experimental arms to try and which finding to emphasize were made with this knowledge. In particular, the
measurement-behavior finding was emphasized after the results were seen; test estimates may therefore be optimistic, and the finding
requires validation on an independent data source.
