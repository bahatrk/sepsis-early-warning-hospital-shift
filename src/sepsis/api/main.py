"""Web uygulaması: .psv yükle -> seçilen modellerle saatlik sepsis riski, alarm noktaları ve modeller arası karşılaştırma.
Araştırma prototipidir; klinik karar aracı DEĞİLDİR.

Çalıştırma:  WEB_DIR=artifacts_web uvicorn sepsis.api.main:app      (model paketi: scripts/13_web_modeli.py)
Uçlar:
  GET  /saglik                  durum ve yüklü yön/model sayısı
  GET  /modeller                yönlere göre modeller (eşik, açıklama, hedef test metrikleri) ve örnek hastalar
  POST /tahmin                  form: dosya (.psv), yon (A_B | B_A), modeller (virgülle; boşsa hepsi)
  GET  /ornek/{yon}/{dosya}     paketle gelen örnek hasta dosyası (hedefin adaptasyon kümesinden; test değil)
"""
import io, os
from pathlib import Path
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sepsis.api.modeller import Katalog

STATIC = Path(__file__).parent / "static"
WEB_DIR = os.environ.get("WEB_DIR", "artifacts_web")
katalog = Katalog(WEB_DIR)

app = FastAPI(title="Sepsis Erken Uyarı Prototipi")
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")


@app.get("/saglik")
def health():
    return {"durum": "ok" if katalog.yonler else "model yok", "web_dir": WEB_DIR,
            "yonler": {y: sorted(v["modeller"]) for y, v in katalog.yonler.items()}}


@app.get("/modeller")
def modeller():
    if not katalog.yonler:
        raise HTTPException(503, f"'{WEB_DIR}' içinde paketlenmiş model yok (scripts/13_web_modeli.py).")
    return katalog.liste()


@app.get("/ornek/{yon}/{dosya}")
def ornek(yon: str, dosya: str):
    if yon not in katalog.yonler or dosya not in katalog.yonler[yon]["ornekler"]:
        raise HTTPException(404, "Örnek bulunamadı.")
    return FileResponse(Path(katalog.yonler[yon]["klasor"]) / dosya, media_type="text/plain", filename=dosya)


@app.post("/tahmin")
async def tahmin(dosya: UploadFile = File(...), yon: str = Form(None), modeller: str = Form("")):
    if not katalog.yonler:
        raise HTTPException(503, "Paketlenmiş model yok.")
    yon = yon or next(iter(katalog.yonler))
    if yon not in katalog.yonler:
        raise HTTPException(400, f"Bilinmeyen yön: {yon}. Seçenekler: {sorted(katalog.yonler)}")
    mevcut = katalog.yonler[yon]["modeller"]
    adlar = [a for a in modeller.split(",") if a] or list(mevcut)
    bilinmeyen = [a for a in adlar if a not in mevcut]
    if bilinmeyen:
        raise HTTPException(400, f"Bilinmeyen model: {bilinmeyen}. Seçenekler: {sorted(mevcut)}")
    try:
        df = pd.read_csv(io.BytesIO(await dosya.read()), sep="|")
    except Exception:
        raise HTTPException(400, "Dosya okunamadı: '|' ile ayrılmış .psv bekleniyor.")
    if len(df) < 1:
        raise HTTPException(400, "Boş kayıt.")
    try:
        r = katalog.tahmin(df, yon, adlar)
    except ValueError as e:
        raise HTTPException(400, str(e))
    r["yon"] = yon; r["uyari"] = "Araştırma prototipi; klinik karar için kullanılamaz."
    return r
