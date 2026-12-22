"""Web uygulaması için modelleri paketler (yeniden eğitim yok): kendi model v2 ve karşılaştırma modelleri, iki yön.

Modeller (hepsi birim uyumlu veriyle eğitilmiş koşulardan; results_uyum / artifacts_uyum):
  v2    gbm_davranissiz + etiketsiz uyarlanmış eşik            (kendi model v2)
  gbm   tüm öznitelikli LightGBM, doğrulama eşiği               (en güçlü temel yöntem)
  grud  GRU-D, doğrulama eşiği                                  (kendi model v1)
  gru   nedensel GRU, doğrulama eşiği                           (derin öğrenme temel modeli)
  lr    lojistik regresyon, doğrulama eşiği                     (klasik temel model)
  gbm_iw, rf, et, mlp, gru_coral, gru_ozelliksiz, gru_maskdrop, grud_decaysiz   (diğer karşılaştırma modelleri, doğrulama eşiği)
Her model için tohum YALNIZCA doğrulama AUPRC'sine göre seçilir. Karşılaştırma tablosundaki hedef test metrikleri 5 tohumun
ortalamasıdır (sonuc.json) ve varsa hasta düzeyi özetinden (results/hasta_duzeyi/ozet.json) alınır; seçimde kullanılmaz.
Ön işleme parametreleri 02_preprocess.py ile aynı fonksiyonla yalnızca eğitim hastalarından yeniden hesaplanır.
Gösterim örnekleri hedef hastanenin ETİKETSİZ adaptasyon kümesinden kopyalanır (test kümesinden değil).

Kullanım (Colab; Bölüm 3 ve Bölüm 25 yapılandırması çalışmış olmalı):
  python scripts/13_web_modeli.py [--yonler "A->B" "B->A"] [--cikti /content/drive/MyDrive/sepsis/artifacts_web]
Çıktı: <cikti>/<A_B|B_A>/{parametreler.json, ozellikler.json, ornek_*.psv, <model>/{meta.json, model.*}}
"""
import argparse, json, os, shutil
import numpy as np, pandas as pd
from sepsis.config import load_config, direction_slug
from sepsis.data.loader import find_patient_files, read_patient
from sepsis.data.preprocess import fit_params, save_params, feature_names

MODELLER = {   # ad: (kayıtlı model adı, tür, eşik, davranış öznitelikleri, başlık, açıklama)
    "v2":   ("gbm_davranissiz", "lgbm", "uyarlanmis", False, "v2 (kendi model)",
             "LightGBM, ölçüm davranışı sütunları çıkarılmış, birim uyumlu; alarm eşiği hedef hastanenin etiketsiz verisinden uyarlanır."),
    "gbm":  ("gbm", "lgbm", "dogrulama", True, "gbm (en güçlü temel yöntem)",
             "LightGBM, 278 öznitelik (ölçüm davranışı dahil); eşik kaynak doğrulamasından."),
    "grud": ("grud", "grud", "dogrulama", None, "GRU-D (kendi model v1)",
             "Eksiklik farkındalıklı nedensel GRU-D; eşik kaynak doğrulamasından."),
    "gru":  ("gru", "gru", "dogrulama", None, "GRU (temel)", "Nedensel GRU, 108 öznitelik; eşik kaynak doğrulamasından."),
    "lr":   ("lr", "sk", "dogrulama", True, "Lojistik regresyon (temel)", "Lojistik regresyon, 278 öznitelik; eşik kaynak doğrulamasından."),
    "gbm_iw": ("gbm_davranissiz_iw", "lgbm", "dogrulama", False, "gbm, önem ağırlıklı",
               "Ölçüm davranışı sütunları çıkarılmış LightGBM + önem ağırlıklandırma (hedefin etiketsiz verisiyle alan sınıflayıcısı); eşik kaynak doğrulamasından."),
    "rf":   ("rf", "sk", "dogrulama", True, "Rastgele orman (temel)", "Random forest, 278 öznitelik; eşik kaynak doğrulamasından."),
    "et":   ("et", "sk", "dogrulama", True, "Extra Trees (temel)", "Extremely randomized trees, 278 öznitelik; eşik kaynak doğrulamasından."),
    "mlp":  ("mlp", "sk", "dogrulama", True, "MLP (temel)", "Çok katmanlı algılayıcı, 278 öznitelik; eşik kaynak doğrulamasından."),
    "gru_coral": ("gru_coral", "gru", "dogrulama", None, "GRU + Deep CORAL",
                  "Nedensel GRU + hedefin etiketsiz verisiyle gizli temsil hizalama (Deep CORAL); eşik kaynak doğrulamasından."),
    "gru_ozelliksiz": ("gru_ozelliksiz", "gru", "dogrulama", None, "GRU, eksiklik sütunsuz",
                       "Nedensel GRU, yalnızca 40 değer sütunu (gözlendi ve son ölçüm süresi sütunları çıkarılmış); eşik kaynak doğrulamasından."),
    "gru_maskdrop": ("gru_maskdrop", "gru", "dogrulama", None, "GRU, maske bırakma",
                     "Nedensel GRU, eğitimde eksiklik göstergeleri hasta bazında %50 olasılıkla sıfırlanır; eşik kaynak doğrulamasından."),
    "grud_decaysiz": ("grud_decaysiz", "grud", "dogrulama", None, "GRU-D, çürümesiz",
                      "GRU-D, girdi ve gizli durum çürümesi kapalı; eşik kaynak doğrulamasından."),
}
UZANTI = {"lgbm": ".txt", "sk": ".joblib", "gru": ".pt", "grud": ".pt"}

ap = argparse.ArgumentParser()
ap.add_argument("--yonler", nargs="+", default=["A->B", "B->A"]); ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2, 3, 4])
ap.add_argument("--modeller", nargs="+", default=list(MODELLER)); ap.add_argument("--cikti", default=None)
args = ap.parse_args()
cfg = load_config(); pp = cfg["preprocess"]
assert pp.get("birim_uyumu"), "Modeller birim uyumu açık yapılandırmayla paketlenir (Bölüm 25 yapılandırması: colab_uyum.yaml)"
rd, ad_dir = cfg["paths"]["results_dir"], cfg["paths"]["artifacts_dir"]
kok = args.cikti or os.path.join(os.path.dirname(ad_dir.rstrip("/")), "artifacts_web")
hd = json.load(open(f"{rd}/hasta_duzeyi/ozet.json", encoding="utf-8")) if os.path.exists(f"{rd}/hasta_duzeyi/ozet.json") else None
files = find_patient_files(cfg["paths"]["raw_dir"]); split_all = pd.read_csv(cfg["paths"]["split_csv"])
names = feature_names(pp["use_iculos"])
ort = lambda v: [round(float(np.mean(v)), 4), round(float(np.std(v)), 4)]

for yon in args.yonler:
    slug = direction_slug(yon); cikti = f"{kok}/{slug}"; os.makedirs(cikti, exist_ok=True)
    split = split_all[split_all.yon == yon]
    params = fit_params((read_patient(files[i], uyum=True) for i in split[split.kume == "egitim"].hasta_id), pp["use_iculos"])
    params["birim_uyumu"] = True
    save_params(params, f"{cikti}/parametreler.json")
    json.dump(names, open(f"{cikti}/ozellikler.json", "w", encoding="utf-8"))
    kaynak, hedef = yon.split("->")
    for ad in args.modeller:
        kayit, tur, esik_turu, davranis, baslik, aciklama = MODELLER[ad]
        sonuclar = {}
        for s in args.seeds:
            f = f"{rd}/modeller/{kayit}_{slug}_seed{s}/sonuc.json"; art = f"{ad_dir}/{kayit}/{slug}/seed{s}{UZANTI[tur]}"
            if os.path.exists(f) and os.path.exists(art):
                sonuclar[s] = json.load(open(f, encoding="utf-8"))
        if not sonuclar:
            print(f"[atlandı] {yon} {ad}: sonuc.json / model dosyası yok"); continue
        tohum = max(sonuclar, key=lambda s: sonuclar[s]["dogrulama"]["AUPRC"])           # yalnızca doğrulama
        j = sonuclar[tohum]
        esik = j["hedef_uyarlama"]["uyarlanmis_esik"]["esik"] if esik_turu == "uyarlanmis" else j["esik"]
        md = f"{cikti}/{ad}"; os.makedirs(md, exist_ok=True)
        shutil.copy(f"{ad_dir}/{kayit}/{slug}/seed{tohum}{UZANTI[tur]}", f"{md}/model{UZANTI[tur]}")
        met = {"hedef_AUROC": ort([r["hedef_test"]["AUROC"] for r in sonuclar.values()]),
               "hedef_AUPRC": ort([r["hedef_test"]["AUPRC"] for r in sonuclar.values()]),
               "kaynak_ici_AUROC": ort([r["kaynak_ici_test"]["AUROC"] for r in sonuclar.values()]),
               "tohum_sayisi": len(sonuclar)}
        if hd and yon in hd.get("yonler", {}):
            rs = hd["yonler"][yon]["tohum_metrikleri"].get(f"{kayit}|{esik_turu}")
            if rs:
                for k, ad2 in (("fayda", "fayda"), ("hasta_duyarlilik", "zamaninda_yakalama"), ("hasta_ozgulluk", "hasta_ozgullugu"),
                               ("yanlis_alarm_24s", "yanlis_alarm_24s")):
                    met[ad2] = ort([r[k] for r in rs])
        meta = {"ad": ad, "kayitli_model": kayit, "tur": tur, "davranis": davranis, "baslik": baslik, "curume": kayit != "grud_decaysiz",
                "aciklama": f"{aciklama} Hastane {kaynak} verisiyle eğitildi, hastane {hedef}'de sınandı. Tohum {tohum} (doğrulama AUPRC'sine göre).",
                "yon": yon, "tohum": tohum, "esik": float(esik), "esik_turu": esik_turu, "esik_dogrulama": float(j["esik"]),
                "en_iyi_tur": int(j["en_iyi_epoch"]) if tur == "lgbm" else None, "dogrulama_AUPRC": j["dogrulama"]["AUPRC"],
                "metrikler": met}
        json.dump(meta, open(f"{md}/meta.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"[{yon}] {ad}: tohum {tohum}, eşik {esik:.4f} ({esik_turu}), hedef AUROC {met['hedef_AUROC'][0]}")

    # gösterim örnekleri: hedefin adaptasyon kümesinden (test DEĞİL)
    ad_ids = split[split.kume == "adaptasyon"].hasta_id.tolist(); r = np.random.default_rng(0); r.shuffle(ad_ids)
    bulunan = {}
    for hid in ad_ids:
        df = read_patient(files[hid]); sep = int(df.SepsisLabel.max()) == 1; n = len(df)
        if sep and "sepsisli" not in bulunan and 30 <= n <= 120 and df.SepsisLabel.to_numpy().argmax() >= 12: bulunan["sepsisli"] = hid
        elif not sep and "sepsissiz" not in bulunan and 30 <= n <= 120: bulunan["sepsissiz"] = hid
        if len(bulunan) == 2: break
    for tur_, hid in bulunan.items():
        shutil.copy(files[hid], f"{cikti}/ornek_{tur_}_{hid}.psv")
    print(f"[{yon}] örnekler: {bulunan} -> {cikti}")
print("Bitti:", kok)
