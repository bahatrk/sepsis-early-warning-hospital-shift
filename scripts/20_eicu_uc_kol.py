"""Üç kollu eICU deneyi (docs/protokol_eicu.md): K0 sütunlar olduğu gibi, K1 çıkarılmış, K2 hastaneye göre düzeltilmiş. 5 tohum.

Bu betik YALNIZCA eğitim ve doğrulama hastanelerini okur; kilitli test hastanelerinin dosyalarını açmaz (test için ayrı betik yazılacak).
Model ayarları configs/default.yaml 'gbm' (PhysioNet'te dondurulmuş); eICU'da ayar taraması yapılmaz. Doğrulama yalnızca tur sayısını seçer
(durdurma kuralı: docs/protokol_eicu_ek1.md; ilk sürümdeki 0,05 AUPRC farkı kuralı commit 4d5bc69'dadır).

Ek 4 (docs/protokol_eicu_ek4.md): eğitim ve değerlendirmede sepsisli kayıt başlangıç + 3 saatte kesilir. Hastane beklenen değerleri kesilmemiş, etiketsiz satırlardan.

Kullanım: python scripts/20_eicu_uc_kol.py --onbellek <dosya.npz> [--parametre <json>] --cikti <klasör>   (önbellek yoksa --moor-psv ve --haric)
Çıktı:    <cikti>/parametreler.json, ozellikler.json, beklenen.npz, <kol>_s<tohum>/{model.txt, meta.json, skor_dogrulama.npz}, ozet.md
"""
import argparse, importlib.util, json, os, pathlib, time
import numpy as np, pandas as pd, yaml
from sklearn.metrics import roc_auc_score, average_precision_score
from sepsis.data.loader import read_patient
from sepsis.data.preprocess import fit_params, transform, feature_names, save_params, load_params, MEASURED
from sepsis.models.gbm import build_features, train_gbm_erken
from sepsis.models import olcum_duzeltme as OD

KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b19", KOK / "scripts/19_eicu_bolme.py"); b19 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b19)
KOLLAR, NV = ("K0", "K1", "K2"), len(MEASURED)


def kohort(psv, haric, bolme):
    """19 ile aynı kurallar: Demo hastaları ve birden çok gruba düşen hastalar çıkarılır."""
    K = pd.read_csv(f"{psv}/kohort.csv"); d = pd.read_csv(haric); g = pd.read_csv(bolme).set_index("hospitalid").grup
    K = K[~K.uniquepid.isin(set(d.uniquepid)) & ~K.patientunitstayid.isin(set(d.patientunitstayid)) & K.hospitalid.isin(g.index)].copy()
    K["grup"] = K.hospitalid.map(g); n = K.groupby("uniquepid").grup.nunique(); K = K[~K.uniquepid.isin(set(n.index[n > 1]))]
    K["uy"] = K.uniquepid.map(b19.uyarlama_mi) & (K.grup != "egitim")
    return K.sort_values("patientunitstayid").reset_index(drop=True)


def temizle(df, ar):
    """Ek 5: PhysioNet eğitim hastalarında görülen en küçük-en büyük aralığın dışındaki eICU değeri eksik sayılır"""
    if not ar: return df
    df = df.copy()
    for c, (a, b) in ar.items(): df[c] = df[c].where(df[c].between(a, b))
    return df


def yukle(K, psv, params, ar=None):
    """X (N, 108), y, pid, saat, hid; params None ise K'nin kendisinden öğrenilir (yalnızca eğitim)"""
    F = [temizle(read_patient(f"{psv}/psv/p{i}.psv", uyum=True), ar) for i in K.patientunitstayid]
    if params is None: params = fit_params(F)
    uz = np.array([len(f) for f in F])
    return dict(X=np.vstack([transform(f, params) for f in F]), y=np.concatenate([f.SepsisLabel.to_numpy(np.int8) for f in F]),
                pid=np.repeat(np.arange(len(F)), uz), saat=np.concatenate([np.arange(n) for n in uz]), hid=np.repeat(K.hospitalid.to_numpy(), uz),
                uy=np.repeat(K.uy.to_numpy(), uz)), params


def basa_gore(D):
    """satır başına (saat − t_sepsis); sepsissiz yatışta −10**6"""
    y, pid = D["y"], D["pid"]; s = np.r_[np.flatnonzero(np.r_[True, pid[1:] != pid[:-1]]), len(pid)]
    t = np.array([np.argmax(y[i:j]) + 6 if y[i:j].any() else 10 ** 6 for i, j in zip(s[:-1], s[1:])]); return D["saat"] - np.repeat(t, np.diff(s))


def gecerli(D, sonra=3):
    """Ek 4: sepsisli kayıt başlangıç + 3 saatte biter (PhysioNet 2019 gibi). Etiketsiz uyarlama hastaları kesilmez (etiketleri kullanılamaz)."""
    return (basa_gore(D) <= sonra) | D["uy"]


def veri(psv, haric, bolme, onbellek=None, aralik=None):
    """eğitim ve doğrulama satırları (KESİLMEMİŞ: X, y, pid, saat, hid, uy); önbellek varsa oradan. Kilitli test yüklenmez."""
    if onbellek and os.path.exists(onbellek):
        Z = np.load(onbellek); return tuple({k[2:]: Z[k] for k in Z.files if k.startswith(o)} for o in ("e_", "d_"))
    K = kohort(psv, haric, bolme); Ke, Kd = K[K.grup == "egitim"], K[K.grup == "dogrulama"]
    ar = json.load(open(aralik)) if aralik else None; E, params = yukle(Ke, psv, None, ar); D, _ = yukle(Kd, psv, params, ar)
    if onbellek: np.savez(onbellek, **{f"e_{k}": v for k, v in E.items()}, **{f"d_{k}": v for k, v in D.items()}); save_params(params, onbellek + ".json")
    return E, D


def olcek_denetimi(params):
    """ana yaşamsal bulguların std'si PhysioNet'inkinin yarısı ile iki katı arasında mı?"""
    R = [load_params(KOK / f"artifacts_web/{y}/parametreler.json")["std"] for y in ("A_B", "B_A")]; o = {c: params["std"][c] / np.mean([r[c] for r in R]) for c in ("HR", "O2Sat", "Temp", "SBP", "MAP", "DBP", "Resp")}
    print("std oranı eICU / PhysioNet:", {c: round(float(v), 2) for c, v in o.items()}, flush=True)
    if any(v > 2 or v < .5 for v in o.values()): raise SystemExit("ÖLÇEK UYARISI: yukarıdaki satırı gönderin; eğitim başlatılmadı.")


def ozellik(D, names):
    """K0 matrisi; son 3*NV sütun: maske, süre, sayi6 (build_features sırası)"""
    F, ad = build_features(D["X"], D["saat"], names, davranis=True)
    assert ad[-3 * NV].endswith("_gozlendi") and ad[-2 * NV].endswith("_son_olcum_suresi") and ad[-1].endswith("__sayi6")
    return F, ad


def kol_matrisi(kol, F, D, B):
    if kol == "K0": return F
    if kol == "K1": return F[:, :-3 * NV]
    M, s, c = F[:, -3 * NV:-2 * NV], F[:, -2 * NV:-NV], F[:, -NV:]
    return np.hstack([F[:, :-3 * NV], OD.duzelt(M, s, c, D["saat"], D["hid"], B)])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--moor-psv"); ap.add_argument("--haric"); ap.add_argument("--cikti", required=True); ap.add_argument("--onbellek", required=True)
    ap.add_argument("--aralik", help="25_deger_araligi.py çıktısı"); ap.add_argument("--parametre", help="önbelleğin ölçekleme parametreleri (varsayılan: <önbellek>.json)")
    ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv")); ap.add_argument("--tohumlar", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    ap.add_argument("--deneme", action="store_true", help="Demo ile kod denemesi: küçük veri için min_child 50, 50 tur")
    a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True); t0 = time.time()
    cfg = yaml.safe_load(open(KOK / "configs/default.yaml", encoding="utf-8"))["gbm"]; cfg["threads"] = os.cpu_count()
    if a.deneme: cfg.update(min_child_samples=50)
    if not a.aralik and not a.deneme: raise SystemExit("--aralik gerekli (docs/protokol_eicu_ek5.md)")
    E, D = veri(a.moor_psv, a.haric, a.bolme, a.onbellek, a.aralik); params = load_params(a.parametre or a.onbellek + ".json"); names = feature_names(True)
    if not a.deneme: olcek_denetimi(params)
    save_params(params, f"{a.cikti}/parametreler.json"); json.dump(names, open(f"{a.cikti}/ozellikler.json", "w", encoding="utf-8"), ensure_ascii=False)
    Fe, ad = ozellik(E, names); Fd, _ = ozellik(D, names); del E["X"], D["X"]
    sut = lambda F: (F[:, -3 * NV:-2 * NV], F[:, -2 * NV:-NV])
    G = OD.genel(*sut(Fe), E["saat"]); B = OD.hastane(*sut(Fe), E["saat"], E["hid"], G)
    u = D["uy"]; B.update(OD.hastane(*[x[u] for x in sut(Fd)], D["saat"][u], D["hid"][u], G))                # doğrulama: yalnızca uyarlama hastaları, etiketsiz
    np.savez_compressed(f"{a.cikti}/beklenen.npz", genel_r=G["r"], genel_g=G["g"], hid=np.array(list(B)), r=np.stack([v["r"] for v in B.values()]), g=np.stack([v["g"] for v in B.values()]))
    dg, eg = ~u & gecerli(D), gecerli(E); Dd = {k: v[dg] for k, v in D.items()}; ye, yd = E["y"][eg], Dd["y"]                    # Ek 4: başlangıç + 3 saat
    sep = lambda Q, m: len(np.unique(Q["pid"][m & (Q["y"] == 1)])); print(f"eğitim: {len(np.unique(E['hid']))} hastane, {E['pid'].max() + 1} yatış, {sep(E, eg)} sepsisli | doğrulama: {len(np.unique(D['hid']))} hastane, "
          f"değerlendirme {len(np.unique(Dd['pid']))} yatış, {sep(D, dg)} sepsisli", flush=True)
    print(f"veri hazır ({(time.time() - t0) / 60:.1f} dk): eğitim {eg.sum()} saat, {Fe.shape[1]} sütun; doğrulama {dg.sum()} saat | sepsisli saat oranı: eğitim %{100 * ye.mean():.2f}, doğrulama %{100 * yd.mean():.2f}", flush=True)
    satir = []
    for kol in KOLLAR:
        Xe, Xd = kol_matrisi(kol, Fe, E, B)[eg], kol_matrisi(kol, Fd, D, B)[dg]
        for s in a.tohumlar:
            o = f"{a.cikti}/{kol}_s{s}"
            if os.path.exists(f"{o}/meta.json"):
                satir.append(json.load(open(f"{o}/meta.json", encoding="utf-8"))); print(f"{kol} s{s}: var, atlandı", flush=True); continue
            os.makedirs(o, exist_ok=True); t1 = time.time()
            m, hist = train_gbm_erken(Xe, ye, Xd, yd, cfg, s); it = m.best_it
            pe, pd_ = m.predict(Xe, num_iteration=it), m.predict(Xd, num_iteration=it)
            r = dict(kol=kol, tohum=s, tur=int(it), oznitelik=int(Xe.shape[1]), egitim_auroc=roc_auc_score(ye, pe), egitim_auprc=average_precision_score(ye, pe),
                     dog_auroc=roc_auc_score(yd, pd_), dog_auprc=average_precision_score(yd, pd_), esik_dogrulama=float(np.quantile(pd_, .95)), dakika=(time.time() - t1) / 60)
            r["fark_auroc"], r["fark_auprc"] = r["egitim_auroc"] - r["dog_auroc"], r["egitim_auprc"] - r["dog_auprc"]; r["son_tur"] = hist[-1]["tur"]
            json.dump(hist, open(f"{o}/egri.json", "w"))
            m.save_model(f"{o}/model.txt", num_iteration=it); np.savez_compressed(f"{o}/skor_dogrulama.npz", y=yd, p=pd_.astype(np.float32), pid=Dd["pid"], hid=Dd["hid"])
            json.dump(r, open(f"{o}/meta.json", "w", encoding="utf-8"), indent=1); satir.append(r)
            print(f"{kol} s{s}: tur {it}, AUROC {r['egitim_auroc']:.3f}/{r['dog_auroc']:.3f}, AUPRC {r['egitim_auprc']:.3f}/{r['dog_auprc']:.3f} ({r['dakika']:.1f} dk)", flush=True)
        del Xe, Xd
    T = pd.DataFrame(satir); f = lambda x, c: f"{x[c].mean():.4f} ± {x[c].std():.4f}"
    md = ["# Üç kollu eICU deneyi: eğitim ve doğrulama (kilitli test açılmadı)", "", "| Kol | Öznitelik | Tur | Eğitim AUROC | Doğrulama AUROC | Eğitim AUPRC | Doğrulama AUPRC | AUROC farkı > 0,05 olan koşu |", "|---|---|---|---|---|---|---|---|"]
    for k, x in T.groupby("kol"):
        md.append(f"| {k} | {x.oznitelik.iloc[0]} | {x.tur.min()}–{x.tur.max()} | {f(x, 'egitim_auroc')} | {f(x, 'dog_auroc')} | {f(x, 'egitim_auprc')} | {f(x, 'dog_auprc')} | {(x.fark_auroc > .05).sum()}/{len(x)} |")
    md += ["", "Doğrulama tur seçiminde kullanıldığından bu sayılar sonuç değildir; kollar arası karar yalnızca kilitli testte verilir."]
    open(f"{a.cikti}/ozet.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md)); print(f"toplam {(time.time() - t0) / 60:.0f} dk")
