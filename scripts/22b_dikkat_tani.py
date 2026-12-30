"""Öz-dikkat modeli gerçekten dikkat katmanlarını kullanıyor mu? (docs/protokol_eicu_ek2.md) Yalnızca doğrulama verisi; model eğitilmez.
Kayıtlı modellerde bütün katmanlar kapatılır (ReZero katsayıları 0) ve doğrulama AUROC'undaki düşüş ölçülür. Kapatılınca model doğrusaldır.
Kullanım: python scripts/22b_dikkat_tani.py --onbellek <..> --klasor <22 çıktısı>"""
import argparse, glob, importlib.util, json, pathlib
import numpy as np, torch
from sklearn.metrics import roc_auc_score
from sepsis.data.preprocess import feature_names
KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b22", KOK / "scripts/22_eicu_rakip_dikkat.py"); b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b)
ap = argparse.ArgumentParser(); ap.add_argument("--onbellek", required=True); ap.add_argument("--klasor", required=True); a = ap.parse_args()
dev = "cuda" if torch.cuda.is_available() else "cpu"; _, D = b.b21.veri(None, None, None, a.onbellek); dg = ~D["uy"] & b.b21.b20.gecerli(D)
X = b.girdi(D, feature_names(True))[dg]; y = D["y"][dg]; V = b.Yatislar(X, y, D["pid"][dg]); fark = []
sec = json.load(open(f"{a.klasor}/secim.json"))
print("| Model | ReZero katsayıları | AUROC | Katmanlar kapalı | Düşüş |\n|---|---|---|---|---|")
for o in sorted(glob.glob(f"{a.klasor}/dikkat_d{sec['d']}_p{sec['dropout']:g}_s*")):
    r = json.load(open(f"{o}/meta.json", encoding="utf-8")); m = b.Dikkat(X.shape[1], d=r["d"], dropout=r["dropout"]).to(dev); m.load_state_dict(torch.load(f"{o}/model.pt", map_location=dev))
    al = [round(float(q.detach()), 4) for k in m.katmanlar for q in (k.a1, k.a2)]; t = roc_auc_score(y, b.tahmin(m, V, dev))
    for k in m.katmanlar: k.a1.data.zero_(); k.a2.data.zero_()
    c = roc_auc_score(y, b.tahmin(m, V, dev)); fark.append(t - c); print(f"| s{r['tohum']} | {al} | {t:.4f} | {c:.4f} | {t - c:+.4f} |")
print(f"\nOrtalama düşüş: {np.mean(fark):+.4f} -> " + ("dikkat katmanları KULLANILMIYOR (düşüş < 0,002)" if np.mean(fark) < .002 else "dikkat katmanları kullanılıyor"))
