"""Web uygulaması için model kataloğu: paketlenmiş modelleri (scripts/13_web_modeli.py) yükler ve tek hasta için risk üretir.

Klasör düzeni (WEB_DIR, varsayılan artifacts_web):
  <WEB_DIR>/<yon>/parametreler.json, ozellikler.json, ornek_*.psv
  <WEB_DIR>/<yon>/<model>/meta.json  +  model dosyası (model.txt | model.joblib | model.pt)

meta.json alanları: ad, baslik, aciklama, tur (lgbm | sk | gru | grud), davranis (pencere öznitelikleri ölçüm davranışını
içeriyor mu), en_iyi_tur (lgbm), esik, esik_turu, tohum, metrikler (hedef test özetleri; karşılaştırma tablosu için).
"""
from __future__ import annotations
import glob, json, os
import numpy as np
import pandas as pd
from sepsis.data.preprocess import load_params, transform, BINARY
from sepsis.data.uyum import uyumla

SIRA = ["v2", "gbm", "gbm_iw", "rf", "et", "mlp", "lr", "grud", "grud_decaysiz", "gru", "gru_coral", "gru_ozelliksiz", "gru_maskdrop"]   # arayüzde gösterim sırası


def lgbm_yukle(yol: str):
    """LightGBM metin modelini satır sonlarını LF'ye çevirerek yükler.

    Model dosyası her ağacın bayt uzunluğunu (tree_sizes) içerir. Windows'ta Git satır sonlarını CRLF'ye çevirirse bu uzunluklar
    kayar ve LightGBM 'Model format error, expect a tree here' hatası verir. Metin LF'ye çevrilince uzunluklar yeniden tutar."""
    import lightgbm as lgb
    metin = open(yol, "rb").read().decode("utf-8").replace("\r\n", "\n")
    return lgb.Booster(model_str=metin)


class WebModel:
    def __init__(self, klasor: str, names: list[str]):
        self.meta = json.load(open(f"{klasor}/meta.json", encoding="utf-8"))
        self.ad, self.tur, self.names = self.meta["ad"], self.meta["tur"], names
        if self.tur == "lgbm":
            self.m = lgbm_yukle(f"{klasor}/model.txt")
        elif self.tur == "sk":
            import joblib
            self.m = joblib.load(f"{klasor}/model.joblib")
        elif self.tur in ("gru", "grud"):
            import torch
            from sepsis.models.gru import CausalGRU
            from sepsis.models.grud import GRUD, grud_indices
            ck = torch.load(f"{klasor}/model.pt", map_location="cpu", weights_only=False)
            H = ck["cfg"]
            if self.tur == "gru":
                self.m = CausalGRU(ck["n_features"], H["hidden"], H["layers"], H["dropout"])
            else:
                dec = bool(self.meta.get("curume", True))           # grud_decaysiz: çürüme kapalı
                self.m = GRUD(ck.get("idx") or grud_indices(names), H["hidden"], H["dropout"], decay_x=dec, decay_h=dec)
            self.m.load_state_dict(ck["state_dict"]); self.m.eval()
            self.keep = ck.get("keep") or list(range(len(names)))
        else:
            raise ValueError(f"bilinmeyen model türü: {self.tur}")

    def risk(self, X: np.ndarray) -> np.ndarray:
        """X: transform() çıktısı (saat x 108). Dönen: saat başına risk (0–1)."""
        if self.tur in ("lgbm", "sk"):
            from sepsis.models.gbm import build_features
            F, _ = build_features(X, np.arange(len(X)), self.names, davranis=bool(self.meta.get("davranis", False)))
            if self.tur == "lgbm":
                return self.m.predict(F, num_iteration=self.meta.get("en_iyi_tur"))
            return self.m.predict_proba(F)[:, 1]
        import torch
        with torch.no_grad():
            x = torch.tensor(X[:, self.keep], dtype=torch.float32)[None]
            return torch.sigmoid(self.m(x))[0].numpy()

    def ozet(self) -> dict:
        m = self.meta
        return {"ad": self.ad, "baslik": m.get("baslik", self.ad), "aciklama": m.get("aciklama", ""), "esik": m["esik"],
                "esik_turu": m.get("esik_turu", ""), "tohum": m.get("tohum"), "metrikler": m.get("metrikler", {})}


class Katalog:
    def __init__(self, web_dir: str):
        self.web_dir = web_dir; self.yonler = {}
        for d in sorted(glob.glob(f"{web_dir}/*/parametreler.json")):
            yk = os.path.dirname(d); yon = os.path.basename(yk)
            names = json.load(open(f"{yk}/ozellikler.json", encoding="utf-8"))
            modeller = {}
            for mk in sorted(glob.glob(f"{yk}/*/meta.json")):
                wm = WebModel(os.path.dirname(mk), names); modeller[wm.ad] = wm
            if modeller:
                self.yonler[yon] = {"params": load_params(d), "modeller": modeller, "klasor": yk,
                                    "ornekler": sorted(os.path.basename(f) for f in glob.glob(f"{yk}/ornek_*.psv"))}

    def liste(self) -> dict:
        return {y: {"modeller": [v["modeller"][a].ozet() for a in sorted(v["modeller"], key=lambda a: (SIRA.index(a) if a in SIRA else 99, a))],
                    "ornekler": v["ornekler"]} for y, v in self.yonler.items()}

    def tahmin(self, df: pd.DataFrame, yon: str, adlar: list[str]) -> dict:
        Y = self.yonler[yon]; params = Y["params"]
        missing = (set(params["ortalama"]) | set(BINARY)) - set(df.columns)
        if missing:
            raise ValueError(f"Eksik sütunlar: {sorted(missing)[:5]}")
        etiket = [int(v) for v in df["SepsisLabel"].fillna(0)] if "SepsisLabel" in df.columns else None
        d = uyumla(df) if params.get("birim_uyumu") else df
        X = transform(d, params)
        t_sepsis = (etiket.index(1) + 6) if etiket and 1 in etiket else None     # SepsisLabel, başlangıçtan 6 sa önce 1 olur
        sonuc = []
        for a in adlar:
            m = Y["modeller"][a]; r = m.risk(X); esik = float(m.meta["esik"]); alarm = r >= esik
            ilk = int(np.argmax(alarm)) if alarm.any() else None
            s = {"model": a, "baslik": m.meta.get("baslik", a), "esik": esik, "risk": [round(float(v), 5) for v in r],
                 "alarm": [bool(v) for v in alarm], "ilk_alarm_saati": (ilk + 1) if ilk is not None else None,
                 "alarm_saat_sayisi": int(alarm.sum())}
            if t_sepsis is not None:
                pen = [i for i in np.flatnonzero(alarm) if t_sepsis - 12 <= i <= t_sepsis + 3]   # yarışmanın fayda penceresi
                s["zamaninda_yakaladi"] = bool(pen)
                s["erken_uyari_saat"] = (t_sepsis - int(pen[0])) if pen else None          # pencere içi, en çok 12
                s["ilk_alarm_sepsisten_once"] = (t_sepsis - ilk) if ilk is not None else None  # pencere sınırı yok
            sonuc.append(s)
        return {"saat": list(range(1, len(df) + 1)), "etiket": etiket,
                "sepsis_baslangic_saati": (t_sepsis + 1) if t_sepsis is not None else None, "sonuclar": sonuc}
