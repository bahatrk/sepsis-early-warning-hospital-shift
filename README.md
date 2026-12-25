# Sepsis Early Warning under Hospital Distribution Shift

Hastaneler arası dağılım kayması altında yoğun bakımda sepsis erken uyarısı (PhysioNet/CinC 2019, eğitim setleri A ve B).
Atatürk Üniversitesi, İngilizce Bilgisayar Mühendisliği — bitirme projesi. **Araştırma prototipidir; klinik karar aracı değildir.**

## Özet

PhysioNet/CinC 2019'un iki hastanesinde (A ve B) model bir hastanede eğitilip öteki hastanede sınanır (A→B, B→A). Hasta düzeyinde
dondurulmuş, sızıntısız bölme; 13 model/kol × 5 tohum; eğitim − doğrulama AUPRC ≤ 0,05 seçim kuralı; seçimler yalnızca doğrulamada.

- **Birim/ölçek denetimi:** iki hastaneyi ayıran farklar değişken düzeyinde denetlendi (Calcium'da birim karışıklığı; yaş, sıcaklık,
  HCO3 vb. kayıt çözünürlüğü; kesme sınırları) ve kurallarla düzeltildi. Kalan ayrım ölçüm alışkanlığından geliyor.
- **Kendi model v2:** LightGBM + ölçüm davranışı sütunları çıkarılmış + birim uyumu + etiketsiz eşik uyarlaması. En güçlü temel
  yönteme göre A→B'de hedef AUPRC +0,019 [+0,009, +0,032], fayda skoru +0,121 [+0,102, +0,139]; B→A'da AUPRC farkı anlamlı değil,
  fayda −0,070 (temel yöntem hedefte bütçenin iki katı alarm verdiği için). Ayrıntı: [ablasyon/YORUM.md](ozet_sonuclar/ablasyon/YORUM.md).
- **Test kilidi:** test kümesi hiçbir seçimde kullanılmadı, ancak geliştirme sırasında görüldü; bkz. [docs/test_kilidi.md](docs/test_kilidi.md).
- **Makale (TR/EN):** `docs/makale/` (kaynak metin, şekiller); Word sürümleri teslim klasöründe.

## Yapı

```
├── configs/                 # default.yaml (tek yapılandırma kaynağı), colab*.yaml
├── src/sepsis/
│   ├── data/                #   loader, bölme, ön işleme, uyum.py (birim uyumu)
│   ├── models/              #   lr, gru, grud, gbm (LightGBM), sk_baselines
│   ├── evaluation/          #   metrikler, raporlar, kalibrasyon, hasta.py (fayda skoru, erken uyarı, bootstrap)
│   └── api/                 #   FastAPI web uygulaması (çoklu model karşılaştırma)
├── scripts/                 # 00–14: bölme, ön işleme, eğitim, tohumlar, taramalar, denetim, hasta düzeyi, ablasyon, web paketi, alarm bütçesi
├── notebooks/               # Sepsis_Colab_v2.ipynb (bölümler 1–29)
├── tests/                   # pytest (63 test; gerçek veri gerekmez)
├── splits/bolme.csv         # dondurulmuş hasta bölmesi
├── ozet_sonuclar/           # özet tablolar: ana sonuçlar, birim denetimi, ablasyon, hasta düzeyi, alarm bütçesi
├── artifacts_web/           # web uygulaması için paketlenmiş modeller (A_B, B_A)
└── docs/                    # test kilidi, makale kaynakları
```

## Çalıştırma

```bash
python3 -m venv venv && source venv/bin/activate
make install                  # paketi kur
# ham veri: PhysioNet/CinC 2019 training_setA/B  ->  configs/default.yaml içinde paths.raw_dir
make split                    # 1) bölme (dondurulmuşsa yalnızca kesişim kontrolü)
make preprocess               # 2) ön işleme (parametreler yalnızca eğitim hastalarından)
make train                    # 3) LR baseline: eğitim/doğrulama/test + öğrenme eğrisi
make train-gru                # 4) GRU baseline (nedensel, tek yönlü): eğitim/doğrulama/test + epoch öğrenme eğrisi
make train-model              # 6) tek model/yön/tohum + tüm raporlar:  make train-model MODEL=grud YON="A->B" SEED=0
make train-model-seeds        # 7) çoklu tohum + ortalama ± std özeti (results/modeller/ozet.md)
make api                      # web uygulaması (artifacts_web): http://127.0.0.1:8000
make test                     # birim testleri (gerçek veri gerekmez)
```

## Web uygulaması (yerel çalıştırma)

Kendi model v2 ve 12 karşılaştırma modeliyle (gbm, önem ağırlıklı gbm, rf, et, mlp, lojistik regresyon, GRU-D, çürümesiz GRU-D, GRU, GRU + CORAL, eksiklik sütunsuz GRU, maske bırakmalı GRU; toplam 13 model, hepsi birim uyumlu veriyle) çalışan FastAPI uygulaması. Kullanıcı yönü
(A→B / B→A) ve bir veya birkaç modeli seçer, bir hasta kaydı (.psv) yükler ya da örnek hastalardan birine tıklar; uygulama seçili
modellerin saatlik risk eğrilerini aynı grafikte (ham risk veya risk / eşik), her modelin ilk alarm saatini ve alarm sayısını, dosyada
etiket varsa sepsisten kaç saat önce uyardığını ve seçili modellerin hedef test başarımını (AUROC, AUPRC, fayda, zamanında yakalama,
özgüllük; 5 tohum) yan yana gösterir. **Araştırma prototipidir; klinik karar aracı değildir.**

**1. Model paketi.** `artifacts_web/` klasörü (depoda) iki yön için modelleri, ön işleme parametrelerini ve hedef hastanenin etiketsiz
adaptasyon kümesinden alınmış örnek hastaları içerir. Yeniden üretmek için Colab'de Bölüm 30 (`scripts/13_web_modeli.py`). Her model
için tohum yalnızca doğrulama AUPRC'sine göre seçilir; v2'nin eşiği hedefin etiketsiz verisinden uyarlanır, diğerlerinin eşiği kaynak
doğrulamasından seçilir.

**2. Kurulum ve çalıştırma (Windows, Git Bash):**

```bash
cd /d/bitirme_projesi/sepsis-early-warning-hospital-shift
python -m venv venv
source venv/Scripts/activate          # macOS / Linux: source venv/bin/activate
pip install -e .                      # scikit-learn 1.6.1 kurulur: LR modeli bu sürümle kaydedildi
WEB_DIR=artifacts_web uvicorn sepsis.api.main:app      # veya: make api
```

Tarayıcıda **http://127.0.0.1:8000** adresini açın. İnternet bağlantısı gerekmez (grafik kütüphanesi Chart.js 4.4.1, MIT lisansı,
`src/sepsis/api/static/` içinde yerel kopyadır). Uygulamayı durdurmak için terminalde Ctrl+C.

**3. Uçlar:** `GET /modeller` (yönlere göre modeller ve metrikleri), `POST /tahmin` (form: `dosya`, `yon`, `modeller`),
`GET /ornek/{yon}/{dosya}`, `GET /saglik`. Örnek: `curl -F dosya=@ornek.psv -F yon=A_B -F modeller=v2,gbm http://127.0.0.1:8000/tahmin`

Örnek hasta dosyaları PhysioNet/CinC 2019 verisindendir (CC BY 4.0; Reyna vd., 2020).

## Modeller ve ablasyon (`scripts/06_train_model.py`)

| Model | Açıklama |
|---|---|
| `gru` | nedensel GRU, 108 özniteliğin hepsi (baz) |
| `gru_ozelliksiz` | aynı GRU, "gözlendi" ve "son ölçüm süresi" sütunları çıkarılmış (40 öznitelik) |
| `gru_maskdrop` | baz GRU + eğitimde eksiklik göstergelerini hasta bazında %50 olasılıkla sıfırlama (deneysel; yalnızca eğitimde) |
| `grud` | kendi model v1: GRU-D tarzı eksiklik farkındalıklı kodlayıcı (girdi + gizli durum çürümesi); hedefte GRU'dan ayırt edilemedi |
| `grud_decaysiz` | `grud`'un çürüme mekanizmaları kapalı hali |
| `gru_coral` | baz GRU + Deep CORAL: hedefin etiketsiz adaptasyon verisiyle gizli temsil hizalama (λ = `gru.coral`) |
| `gbm` | LightGBM + 6 saatlik nedensel pencere öznitelikleri (278; eksiklik ve ölçüm sıklığı dahil) |
| `gbm_davranissiz` | LightGBM, ölçüm davranışı sütunları çıkarılmış (176 öznitelik); hedef hastanede en iyi sonuç |
| `gbm_davranissiz_iw` | `gbm_davranissiz` + önem ağırlıklandırma (alan sınıflayıcısı, hedefin etiketsiz verisi) |
| `lr`, `rf`, `et`, `mlp` | sklearn baseline'ları, `gbm` ile aynı öznitelikler; küçük düzenlileştirme ızgarası, 0,05 ölçütü |
| **v2** | **kendi model v2**: `gbm_davranissiz` + birim uyumu + etiketsiz eşik uyarlaması (`scripts/12_ablasyon.py`) |

Baz GRU eksiklik göstergelerini düz öznitelik olarak zaten görür; `grud`'un farkı eksikliğin modelin içinde kullanılma biçimidir.
Her çalıştırma `results/modeller/<model>_<yon>_seed<s>/` içine eğitim/doğrulama eğrilerini (kayıp, accuracy, AUROC, AUPRC; aynı grafikte),
ROC ve PR eğrilerini, karışıklık matrislerini, sınıf bazında precision/recall/F1 raporunu, eğitim/doğrulama/test tablosunu ve kümeler
arası kesişim kontrolünü yazar. Sınıflandırma eşiği yalnızca doğrulama saatlerinin %5'i alarm verecek şekilde seçilir; test kümelerine bir kez bakılır.
Varsayılan cihaz CPU'dur (`train.device`); GPU için config'de `cuda` yapın.

`scripts/08_regularization_sweep.py` aşırı öğrenmeyi azaltmak için dropout, weight decay, `gap_limit` ve gürültü ayarlarını **yalnızca doğrulama kümesinde** tarar
(test kümeleri yüklenmez); sonuçlar `results/tarama/` içine yazılır. `scripts/09_gbm_sweep.py` aynısını LightGBM için yapar.

Diğer araçlar:
- `scripts/02_preprocess.py <yön> --hedef-norm adaptasyon`: hedef hastaneyi kendi etiketsiz adaptasyon istatistikleriyle standartlaştıran deney kolu (ayrı `processed_dir` ile) ve `kayma_tanisi.md`.
- Her koşu `rapor_kalibrasyon.md` (Platt + EM öncül düzeltmesi; ECE, Brier), `rapor_hedef_test_uyarlanmis_esik.md` (etiketsiz eşik uyarlaması) ve `skorlar.npz` (bootstrap/eşleştirilmiş testler için ham skorlar) yazar.
- `scripts/07_model_seeds.py --models ... --seeds 0 1 2 3 4`: çok tohumlu koşu ve `ozet.md` (ortalama ± std, aşırı öğrenme ihlal sayısı).
- `scripts/10_birim_denetimi.py [--uyum]`: birim/ölçek denetimi ve alan sınıflayıcısı (yalnızca test dışı hastalar, etiket okunmaz).
- `preprocess.birim_uyumu: true` (config): `src/sepsis/data/uyum.py` kurallarıyla ön işleme.
- `scripts/11_hasta_duzeyi.py`: fayda skoru, zamanında yakalama, erken uyarı süresi, hasta gruplu bootstrap %95 GA, McNemar (kayıtlı skorlardan).
- `scripts/12_ablasyon.py`: v2 ve bileşenlerinin tek tek kapatıldığı kollar, en güçlü temel yöntemle eşleştirilmiş karşılaştırma.
- `scripts/13_web_modeli.py`: web uygulaması için model paketi (tohum yalnızca doğrulama AUPRC'sine göre).
- `scripts/14_alarm_butcesi.py`: v2 ile gbm'in eşit alarm bütçesinde (%2, %5, %10) karşılaştırılması; hedef eşiği (etiketsiz adaptasyon) ve doğrulama eşiği (kayıtlı skorlardan, yeniden eğitim yok).
- Colab: `Sepsis_Colab_v2.ipynb` (bölümler 1–28; GPU yalnızca GRU ailesi için gerekir).

## Sızıntı ve aşırı öğrenme kontrolleri

| Kontrol | Nerede |
|---|---|
| Hasta düzeyinde bölme; kümeler arasında kesişim yok | `data/split.py::assert_disjoint`, `tests/test_split.py` |
| Bölme dondurulur, yeniden üretilebilir | `scripts/01_make_split.py`, `splits/bolme.csv` |
| Ölçekleme/doldurma parametreleri yalnızca eğitimden | `data/preprocess.py::fit_params`, `tests/test_preprocess.py` |
| Yalnızca geçmiş saatler (nedensel) | `tests/test_preprocess.py::test_transform_is_causal` |
| Hiperparametre yalnızca doğrulamada; test bir kez | `models/lr.py`, `scripts/03_train_lr.py` |
| Eğitim, doğrulama ve test birlikte raporlanır | `results/lr_*.json`, `results/modeller/*/tablo.md` |
| Kesişim kontrolü her eğitimden önce çalışır | `scripts/06_train_model.py`, `evaluation/report.py::intersection_report` |

## Sonuçlar (birim uyumlu veri, hedef test, 5 tohum ortalaması ± std)

| Model | Yön | AUROC | AUPRC | Fayda | Zamanında yakalama | Hasta özgüllüğü |
|---|---|---|---|---|---|---|
| **v2** | A→B | 0,809 ± 0,001 | **0,091 ± 0,002** | **0,248 ± 0,002** | 0,383 ± 0,003 | 0,969 ± 0,001 |
| gbm (en güçlü temel) | A→B | 0,815 ± 0,001 | 0,072 ± 0,003 | 0,127 ± 0,014 | 0,247 ± 0,020 | 0,990 ± 0,001 |
| grud (v1) | A→B | 0,771 ± 0,011 | 0,072 ± 0,004 | 0,142 ± 0,008 | 0,241 ± 0,011 | 0,993 ± 0,001 |
| gru | A→B | 0,773 ± 0,012 | 0,075 ± 0,007 | 0,133 ± 0,017 | 0,231 ± 0,023 | 0,992 ± 0,003 |
| lr | A→B | 0,764 ± 0,000 | 0,077 ± 0,000 | 0,091 ± 0,000 | 0,228 ± 0,000 | 0,983 ± 0,000 |
| **v2** | B→A | 0,761 ± 0,003 | 0,085 ± 0,003 | 0,205 ± 0,008 | 0,471 ± 0,006 | 0,852 ± 0,008 |
| gbm (en güçlü temel) | B→A | 0,763 ± 0,004 | 0,083 ± 0,003 | 0,275 ± 0,014 | 0,617 ± 0,050 | 0,746 ± 0,037 |
| grud (v1) | B→A | 0,747 ± 0,004 | 0,076 ± 0,004 | 0,253 ± 0,009 | 0,560 ± 0,024 | 0,749 ± 0,025 |
| gru | B→A | 0,742 ± 0,007 | 0,078 ± 0,002 | 0,195 ± 0,011 | 0,466 ± 0,022 | 0,839 ± 0,014 |
| lr | B→A | 0,731 ± 0,000 | 0,067 ± 0,000 | 0,263 ± 0,000 | 0,761 ± 0,000 | 0,509 ± 0,000 |

v2 uyarlanmış eşikte, diğerleri doğrulama eşiğinde (%5 alarm bütçesi). Saatlik sepsis oranı hedef B'de %1,41, hedef A'da %2,17
(rastgele modelin AUPRC'si). Eğitim/doğrulama/kaynak içi test değerleri, eşleştirilmiş farklar ve güven aralıkları:
[ozet_uyum_tam.md](ozet_sonuclar/ozet_uyum_tam.md), [ablasyon/ozet.md](ozet_sonuclar/ablasyon/ozet.md),
[hasta_duzeyi/ozet.md](ozet_sonuclar/hasta_duzeyi/ozet.md), [birim_denetimi/BULGULAR.md](ozet_sonuclar/birim_denetimi/BULGULAR.md).

**13 model.** Birim uyumlu veriyle 13 modelin hepsi 5 tohumla eğitildi (130 koşu, aşırı öğrenme ölçütü hepsinde sağlandı). Kaynak
doğrulamasında en güçlü temel yöntem iki yönde de gbm'dir (AUROC 0,800 ve 0,857). B→A yönünde hedef testte rastgele orman gbm'den biraz
iyidir (AUROC 0,765 / AUPRC 0,090; uyarlanmış eşikte fayda 0,261, v2 0,205). Tam tablolar: [model13/ozet.md](ozet_sonuclar/model13/ozet.md),
[model13/hasta_duzeyi.md](ozet_sonuclar/model13/hasta_duzeyi.md).

**Dış doğrulama (eICU-CRD Demo, ön test).** Modeller yeniden eğitilmeden çalıştırıldı (`scripts/15_eicu_hazirla.py`,
`scripts/16_eicu_degerlendir.py`; Colab Bölüm 31). 1.900 yatış, 12 sepsisli; test kümesinde 1.345 yatış, 7 sepsisli. AUROC: A'da
eğitilmiş v2 0,670, gbm 0,634; B'de eğitilmiş v2 0,710, gbm 0,694. PhysioNet 2019 ile ortak kayıt yok (MD5). Ayrıntı:
[eicu_demo/ozet.md](ozet_sonuclar/eicu_demo/ozet.md), [eşleştirme tablosu](ozet_sonuclar/eicu_demo/esleme.md). Tam eICU-CRD testi
(Bölüm 32) Demo hastaları dışlanarak bir kez çalıştırıldı; tam veri kimlik doğrulamalıdır ve depoya konmaz.

**Son dış test (tam eICU-CRD 2.0, 24–25 Aralık 2026, kod değiştirilmeden bir kez).** 144.089 yatış (208 hastane, 1.089 sepsisli); Demo
hastaları çıkarıldıktan sonra test kümesi 99.456 yatış, 764 sepsisli (sepsisli saat oranı %1,44). AUROC: A'da eğitilmiş v2 0,730
[0,719, 0,743], gbm 0,713 (fark +0,018 [+0,013, +0,022]); B'de eğitilmiş v2 0,728 [0,715, 0,740], gbm 0,719 (fark +0,008
[+0,005, +0,012]). Kaynak doğrulama eşikleri eICU'da saatlerin %15–22'sinde alarm veriyor. Önceden tanımlı eşit bütçe karşılaştırmasında
v2 faydada 6 koşulun 5'inde önde, 1'inde eşit; fark çoğunlukla daha az yanlış alarmdan geliyor (yakalama farkı yalnızca 1 koşulda anlamlı). Sepsisli yatış oranı düşük olduğundan (%0,8) bütün eşiklerde fayda negatif. Çakışma
incelemesi (`scripts/17_eicu_cakisma_incele.py`, sonradan): "birebir aynı" eşleşmeler hayati bulgusu hiç ölçülmemiş boş dizilerdir;
B'deki 2 sepsissiz kayıt 2 eICU test yatışıyla birer 6 saatlik pencere paylaşıyor (olası ortak hasta). Eşleşen 25 yatış çıkarılınca
sonuçlar değişmiyor ([cakisma_inceleme.md](ozet_sonuclar/eicu_tam/cakisma_inceleme.md)). Ayrıntı: [eicu_tam/ozet.md](ozet_sonuclar/eicu_tam/ozet.md),
[kohort](ozet_sonuclar/eicu_tam/kohort.md), [çakışma](ozet_sonuclar/eicu_tam/cakisma.md).

### Eşit alarm bütçesinde v2 − gbm (hedef test; hasta gruplu bootstrap %95 GA)

| Yön | Bütçe | Hedefte alarm (v2 / gbm) | Fayda farkı | Zamanında yakalama farkı | Hasta özgüllüğü farkı |
|---|---|---|---|---|---|
| A→B | %2 | %2,3 / %2,0 | **+0,061** [+0,045, +0,077] | +0,063 [+0,047, +0,081] | −0,001 [−0,002, +0,000] |
| A→B | %5 | %4,9 / %4,8 | **+0,024** [+0,013, +0,035] | +0,019 [+0,008, +0,031] | +0,001 [−0,001, +0,002] |
| A→B | %10 | %9,7 / %9,7 | −0,007 [−0,017, +0,003] | −0,019 [−0,037, −0,002] | +0,020 [+0,017, +0,023] |
| B→A | %2 | %2,1 / %2,0 | +0,000 [−0,007, +0,008] | +0,014 [−0,000, +0,027] | −0,014 [−0,016, −0,012] |
| B→A | %5 | %5,1 / %4,9 | **+0,009** [+0,001, +0,017] | +0,039 [+0,026, +0,052] | −0,034 [−0,037, −0,031] |
| B→A | %10 | %10,1 / %9,9 | **+0,028** [+0,018, +0,038] | +0,034 [+0,020, +0,049] | −0,055 [−0,059, −0,051] |

Yukarıdaki tabloda B→A'da gbm'in faydası yüksek görünür, çünkü doğrulama eşiği hedefte saatlerin %10,7'sinde alarm verir (v2: %5,1).
İki model hedefte aynı oranda alarm verdiğinde v2 hiçbir bütçede anlamlı biçimde geride değildir. Kilitten sonra eklenmiş (post hoc)
bir analizdir; ayrıntı: [alarm_butcesi/ozet.md](ozet_sonuclar/alarm_butcesi/ozet.md), `docs/test_kilidi.md`.

## Veri

PhysioNet/CinC Challenge 2019, v1.0.0, DOI 10.13026/v64v-d857, lisans CC BY 4.0. Ham veri bu depoda **yoktur**.
