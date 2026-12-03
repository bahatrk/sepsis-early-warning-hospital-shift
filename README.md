# Sepsis Early Warning under Hospital Distribution Shift

Hastaneler arası dağılım kayması altında yoğun bakımda sepsis erken uyarısı (PhysioNet/CinC 2019, eğitim setleri A ve B).
Atatürk Üniversitesi, İngilizce Bilgisayar Mühendisliği — bitirme projesi. **Araştırma prototipidir; klinik karar aracı değildir.**

## Yapı

```
├── configs/default.yaml     # tüm yollar ve parametreler (tek yapılandırma kaynağı)
├── src/sepsis/              # kurulabilir paket
│   ├── data/                #   loader, hasta düzeyinde bölme, ön işleme (tek kaynak)
│   ├── models/              #   lr.py, gru.py (baseline'lar); özgün model eklenecek
│   ├── evaluation/          #   metrikler
│   └── api/                 #   FastAPI uygulaması + basit arayüz
├── scripts/                 # ince komutlar: 01_make_split, 02_preprocess, 03_train_lr, 04_train_gru
├── tests/                   # pytest: kesişim yok, nedensellik, API
├── splits/bolme.csv         # dondurulmuş hasta bölmesi (depoda)
├── results/                 # küçük çıktılar: JSON, grafikler (depoda)
├── data/, artifacts/        # ön işlenmiş veri, eğitilmiş modeller (depoda DEĞİL)
└── docs/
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

Kendi model v2 ve karşılaştırma modelleriyle (gbm, GRU-D, GRU, lojistik regresyon) çalışan FastAPI uygulaması. Kullanıcı yönü
(A→B / B→A) ve bir veya birkaç modeli seçer, bir hasta kaydı (.psv) yükler ya da örnek hastalardan birine tıklar; uygulama seçili
modellerin saatlik risk eğrilerini aynı grafikte (ham risk veya risk / eşik), her modelin ilk alarm saatini ve alarm sayısını, dosyada
etiket varsa sepsisten kaç saat önce uyardığını ve seçili modellerin hedef test başarımını (AUROC, AUPRC, fayda, zamanında yakalama,
özgüllük; 5 tohum) yan yana gösterir. **Araştırma prototipidir; klinik karar aracı değildir.**

**1. Model paketi.** `artifacts_web/` klasörü (depoda) iki yön için modelleri, ön işleme parametrelerini ve hedef hastanenin etiketsiz
adaptasyon kümesinden alınmış örnek hastaları içerir. Yeniden üretmek için Colab'de Bölüm 28 (`scripts/13_web_modeli.py`). Her model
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

Örnek hasta dosyaları PhysioNet/CinC 2019 verisindendir (Open Data Commons Attribution License v1.0; Reyna vd., 2020).

## Modeller ve ablasyon (`scripts/06_train_model.py`)

| Model | Açıklama |
|---|---|
| `gru` | nedensel GRU, 108 özniteliğin hepsi (baz) |
| `gru_ozelliksiz` | aynı GRU, "gözlendi" ve "son ölçüm süresi" sütunları çıkarılmış (40 öznitelik) |
| `gru_maskdrop` | baz GRU + eğitimde eksiklik göstergelerini hasta bazında %50 olasılıkla sıfırlama (deneysel; yalnızca eğitimde) |
| `grud` | **önerilen model**: GRU-D tarzı eksiklik farkındalıklı kodlayıcı (girdi + gizli durum çürümesi) |
| `grud_decaysiz` | `grud`'un çürüme mekanizmaları kapalı hali |
| `gru_coral` | baz GRU + Deep CORAL: hedefin etiketsiz adaptasyon verisiyle gizli temsil hizalama (λ = `gru.coral`) |
| `gbm` | LightGBM + 6 saatlik nedensel pencere öznitelikleri (278; eksiklik ve ölçüm sıklığı dahil) |
| `gbm_davranissiz` | LightGBM, ölçüm davranışı sütunları çıkarılmış (176 öznitelik); hedef hastanede en iyi sonuç |
| `gbm_davranissiz_iw` | `gbm_davranissiz` + önem ağırlıklandırma (alan sınıflayıcısı, hedefin etiketsiz verisi) |
| `lr`, `rf`, `et`, `mlp` | sklearn baseline'ları, `gbm` ile aynı öznitelikler; küçük düzenlileştirme ızgarası, 0,05 ölçütü |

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
- Colab: `Sepsis_Colab_v2.ipynb` (bölümler 1–23; GPU yalnızca GRU ailesi için gerekir).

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

## Sonuçlar (LR baseline, saat düzeyi)

`results/lr_A_B.json` ve `results/lr_B_A.json`. AUPRC'yi pozitif oranıyla birlikte okuyun (rastgele modelin AUPRC'si pozitif orana eşittir).

## Veri

PhysioNet/CinC Challenge 2019, v1.0.0, DOI 10.13026/v64v-d857, lisans CC BY 4.0. Ham veri bu depoda **yoktur**.
