"""Rakip yöntem 2: öz-dikkat modeli (Moor vd., 2023'e göre kendi uygulamamız; src/sepsis/models/dikkat.py). docs/protokol_eicu.md, Bölüm 3.

Girdi: 108 ön işlenmiş sütun (değer, ölçüldü mü, son ölçümden geçen süre, statik) + son 6 saatteki 34 ölçüm sayısı. Kayıp: saatlik ikili çapraz entropi,
pozitif ağırlık = sınıf oranı. Ayarlar: 2 katman, 8 baş, AdamW 5e-4, ağırlık azalması 1e-2 (ReZero katsayıları hariç; docs/protokol_eicu_ek2.md), 64 yatışlık yığın, en çok 40 dönem.
Tohum 0 ile genişlik {64, 128} x dropout {0,3; 0,5} doğrulama AUPRC'siyle seçilir; dönem de öyle (8 dönem iyileşme yoksa durur).
Kilitli test hastaneleri okunmaz. GPU gerekir.
--girdi K1 | K2 (docs/protokol_eicu_ek3.md): aynı model, ölçüm sütunları çıkarılmış ya da hastaneye göre düzeltilmiş; ayar taraması yapılmaz, K0 girdisinde seçilen ayar kullanılır (--secim).

Kullanım: python scripts/22_eicu_rakip_dikkat.py --onbellek <21'in önbelleği> --cikti <klasör>
          (önbellek yoksa ayrıca --moor-psv ve --haric)
"""
import argparse, importlib.util, json, os, pathlib, time
import numpy as np, pandas as pd, torch
from sklearn.metrics import roc_auc_score, average_precision_score
from sepsis.data.preprocess import feature_names, MEASURED
from sepsis.models.gbm import _lagged, WIN
from sepsis.models.dikkat import Dikkat
from sepsis.models import olcum_duzeltme as OD

KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b21", KOK / "scripts/21_eicu_rakip_anchor.py"); b21 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b21)


def parcalar(D, names):
    """maske, log süre, son 6 saatteki sayı"""
    M = D["X"][:, [names.index(c + "_gozlendi") for c in MEASURED]]; C = np.zeros_like(M)
    for j in range(WIN): C += np.where((D["saat"] >= j)[:, None], _lagged(M, j), 0.0)
    return M, D["X"][:, [names.index(c + "_son_olcum_suresi") for c in MEASURED]], C


def beklenen(E, D, names):
    """20 ile aynı: eğitim hastaneleri kendi satırlarından, diğerleri yalnızca etiketsiz uyarlama hastalarından"""
    M, S, _ = parcalar(E, names); G = OD.genel(M, S, E["saat"]); B = OD.hastane(M, S, E["saat"], E["hid"], G); u = D["uy"]; M, S, _ = parcalar(D, names)
    B.update(OD.hastane(M[u], S[u], D["saat"][u], D["hid"][u], G)); return B


def girdi(D, names, kol="K0", B=None):
    M, S, C = parcalar(D, names)
    if kol == "K0": X = np.hstack([D["X"], C / WIN])
    else:
        X = D["X"][:, [i for i, n in enumerate(names) if not n.endswith(("_gozlendi", "_son_olcum_suresi"))]]
        if kol == "K2": X = np.hstack([X, OD.duzelt(M, S, C, D["saat"], D["hid"], B)])
    X = X.astype(np.float32); bos = np.isnan(X).sum(0)
    if bos.any():                                                            # eICU'da cinsiyet kaydı boş olabilir (LightGBM boşu kendisi ele alır)
        ad = {(names[i] if i < len(names) else f"sutun{i}"): int(bos[i]) for i in np.flatnonzero(bos)}; print("boş değer (saat):", ad, flush=True)
        if set(ad) != {"Gender"}: raise ValueError(f"beklenmeyen boş sütun: {ad}")
        np.nan_to_num(X, copy=False, nan=0.5)                                # iki cinsiyet kodunun ortası
    return X


class Yatislar:
    def __init__(self, X, y, pid):
        b = np.r_[0, np.flatnonzero(np.diff(pid)) + 1]; self.uz = np.diff(np.r_[b, len(pid)]); self.b = b
        self.X, self.y = torch.from_numpy(X), torch.from_numpy(y.astype(np.float32))

    def yigin(self, ids, dev):
        L = int(self.uz[ids].max()); x = torch.zeros(len(ids), L, self.X.shape[1]); y = torch.zeros(len(ids), L); m = torch.zeros(len(ids), L, dtype=torch.bool)
        for i, k in enumerate(ids):
            n = self.uz[k]; s = slice(self.b[k], self.b[k] + n); x[i, :n] = self.X[s]; y[i, :n] = self.y[s]; m[i, :n] = True
        return x.to(dev, non_blocking=True), y.to(dev), m.to(dev), torch.as_tensor(self.uz[ids]).to(dev)

    def yiginlar(self, n, rng=None):
        """eğitimde rastgele (Ek 6; Moor vd. kodunda da shuffle=True); tahminde benzer uzunluktakiler bir arada (yalnızca hız)"""
        s = rng.permutation(len(self.uz)) if rng is not None else np.argsort(self.uz, kind="stable")
        return [s[i:i + n] for i in range(0, len(s), n)]


@torch.no_grad()
def tahmin(m, V, dev):
    m.eval(); o = np.zeros(len(V.y), np.float32)
    for ids in V.yiginlar(128):
        x, _, _, u = V.yigin(ids, dev); p = m(x, u).float().cpu().numpy()
        for i, k in enumerate(ids): o[V.b[k]:V.b[k] + V.uz[k]] = p[i, :V.uz[k]]
    return o


def egit(E, D, ya, d, dropout, tohum, dev, donem=40, sabir=8):
    torch.manual_seed(tohum); np.random.seed(tohum); rng = np.random.default_rng(tohum)
    m = Dikkat(E.X.shape[1], d=d, dropout=dropout).to(dev); A = [p for p in m.parameters() if p.ndim > 1]; B = [p for p in m.parameters() if p.ndim <= 1]                       # ReZero katsayıları ve sapmalar küçültülmez
    opt = torch.optim.AdamW([{"params": A, "weight_decay": 1e-2}, {"params": B, "weight_decay": 0.0}], lr=5e-4)
    kayip = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(float((1 - E.y).sum() / E.y.sum()), device=dev)); amp = dev == "cuda"; sc = torch.amp.GradScaler("cuda", enabled=amp)
    en, bekle, eg = (-1.0, None, None), 0, []
    for ep in range(1, donem + 1):
        m.train(); t = 0.0; P = E.yiginlar(64, rng)
        for ids in P:
            x, y, k, u = E.yigin(ids, dev); opt.zero_grad()
            with torch.autocast(dev, enabled=amp): l = m(x, u)
            L = kayip(l.float()[k], y[k]); sc.scale(L).backward(); sc.unscale_(opt); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); sc.step(opt); sc.update(); t += L.item()
        a = float(average_precision_score(ya, tahmin(m, D, dev))); eg.append(dict(donem=ep, kayip=t / len(P), dog_auprc=a))
        if not np.isfinite(t): raise FloatingPointError(f"dönem {ep}: kayıp sonlu değil")
        if a > en[0]: en, bekle = (a, ep, {k: v.detach().cpu().clone() for k, v in m.state_dict().items()}), 0
        else:
            bekle += 1
            if bekle >= sabir: break
    m.load_state_dict(en[2]); return m, en[1], eg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--moor-psv"); ap.add_argument("--haric"); ap.add_argument("--onbellek", required=True); ap.add_argument("--cikti", required=True)
    ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv")); ap.add_argument("--tohumlar", type=int, nargs="+", default=[0, 1, 2, 3, 4]); ap.add_argument("--deneme", action="store_true")
    ap.add_argument("--secim", help="K0 koşusunun secim.json dosyası (K1, K2 için)"); ap.add_argument("--girdi", choices=["K0", "K1", "K2"], default="K0")
    a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True); t0 = time.time(); dev = "cuda" if torch.cuda.is_available() else "cpu"
    if dev == "cpu" and not a.deneme: raise SystemExit("GPU yok: Çalışma zamanı türünü T4 GPU yapın.")
    if not os.path.exists(a.onbellek) and not a.moor_psv: raise SystemExit(f"önbellek bulunamadı: {a.onbellek}")
    E, D = b21.veri(a.moor_psv, a.haric, a.bolme, a.onbellek); names = feature_names(True); dg, eg = ~D["uy"] & b21.b20.gecerli(D), b21.b20.gecerli(E)                    # Ek 4
    B = beklenen(E, D, names) if a.girdi == "K2" else None; Xe, Xd = girdi(E, names, a.girdi, B)[eg], girdi(D, names, a.girdi, B)[dg]; ye, yd, pd_, hd = E["y"][eg], D["y"][dg], D["pid"][dg], D["hid"][dg]
    print(f"veri hazır ({(time.time() - t0) / 60:.1f} dk, {dev}): eğitim {Xe.shape}, {len(np.unique(E['hid']))} hastane; doğrulama {len(yd)} saat, {len(np.unique(hd))} hastane", flush=True)
    VE, VD = Yatislar(Xe, ye, E["pid"][eg]), Yatislar(Xd, yd, pd_); ek = dict(donem=3) if a.deneme else {}

    def kos(d, dr, s):
        o = f"{a.cikti}/dikkat_d{d}_p{dr:g}_s{s}"
        if os.path.exists(f"{o}/meta.json"): return json.load(open(f"{o}/meta.json", encoding="utf-8"))
        t1 = time.time(); m, ep, eg = egit(VE, VD, yd, d, dr, s, dev, **ek); os.makedirs(o, exist_ok=True); pe, pv = tahmin(m, VE, dev), tahmin(m, VD, dev)
        r = dict(kol=f"dikkat_{a.girdi}", d=d, dropout=dr, tohum=s, donem=ep, egitim_auroc=roc_auc_score(ye, pe), dog_auroc=roc_auc_score(yd, pv), egitim_auprc=average_precision_score(ye, pe),
                 dog_auprc=average_precision_score(yd, pv), esik_dogrulama=float(np.quantile(pv, .95)), n_in=int(Xe.shape[1]), kayip_ilk=eg[0]["kayip"], kayip_son=eg[-1]["kayip"], alfa=[round(float(q.detach()), 3) for k in m.katmanlar for q in (k.a1, k.a2)], dakika=(time.time() - t1) / 60)
        torch.save(m.state_dict(), f"{o}/model.pt"); np.savez_compressed(f"{o}/skor_dogrulama.npz", y=yd, p=pv, pid=pd_, hid=hd); json.dump(eg, open(f"{o}/egri.json", "w"))
        json.dump(r, open(f"{o}/meta.json", "w", encoding="utf-8"), indent=1)
        print(f"d={d} dropout={dr:g} s{s}: dönem {ep}, AUROC {r['egitim_auroc']:.3f}/{r['dog_auroc']:.3f}, AUPRC {r['egitim_auprc']:.3f}/{r['dog_auprc']:.3f} kayıp {r['kayip_ilk']:.2f}->{r['kayip_son']:.2f}{" KAYIP YÜKSELDİ" if r['kayip_son'] > r['kayip_ilk'] else ""} ({r['dakika']:.1f} dk)", flush=True)
        return r

    if a.girdi != "K0": q = json.load(open(a.secim)); SEC = (q["d"], q["dropout"])                    # K0 girdisinde seçilen ayar
    G = [kos(d, p, 0) for d in (64, 128) for p in (.3, .5)] if a.girdi == "K0" else [kos(*SEC, 0)]; b = max(G, key=lambda r: r["dog_auprc"])
    T = pd.DataFrame([kos(b["d"], b["dropout"], s) for s in a.tohumlar]); f = lambda c: f"{T[c].mean():.4f} ± {T[c].std():.4f}"
    md = [f"# Öz-dikkat modeli, girdi {a.girdi}: eğitim ve doğrulama (kilitli test açılmadı)", "", "| Genişlik | Dropout | Dönem | Doğrulama AUROC | Doğrulama AUPRC |", "|---|---|---|---|---|"]
    md += [f"| {r['d']} | {r['dropout']:g} | {r['donem']} | {r['dog_auroc']:.4f} | {r['dog_auprc']:.4f} |" for r in G]
    md += ["", f"Seçilen: genişlik {b['d']}, dropout {b['dropout']:g}.", "", "| Kol | Dönem | Eğitim AUROC | Doğrulama AUROC | Eğitim AUPRC | Doğrulama AUPRC | AUROC farkı > 0,05 |", "|---|---|---|---|---|---|---|",
           f"| öz-dikkat ({len(T)} tohum) | {T.donem.min()}–{T.donem.max()} | {f('egitim_auroc')} | {f('dog_auroc')} | {f('egitim_auprc')} | {f('dog_auprc')} | {((T.egitim_auroc - T.dog_auroc) > .05).sum()}/{len(T)} |"]
    json.dump({"d": b["d"], "dropout": b["dropout"]}, open(f"{a.cikti}/secim.json", "w")); open(f"{a.cikti}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md)); print(f"toplam {(time.time() - t0) / 60:.0f} dk")
