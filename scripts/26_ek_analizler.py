"""Kilitli testin ek analizleri (docs/protokol_eicu.md Bölüm 6 a-e; docs/protokol_eicu_ek8.md). Kayıtlı skorlar kullanılır; model eğitilmez, skor değişmez.

1 alt kümeler ve etiket duyarlılığı | 2 kalibrasyon (Platt yalnızca doğrulama hastanelerinde) | 3 alarm susturma (süre doğrulamada seçilir)
4 bir doğru uyarı için yanlış alarm | 5 etkili değişkenler (SHAP; doğrulama hastaneleri)
Kullanım: python scripts/26_ek_analizler.py --moor <kohort.csv ve etiketler.csv klasörü> --haric <Demo patient.csv.gz> --eicu <patient.csv.gz ve hospital.csv.gz klasörü> --onbellek <npz>
"""
import argparse, importlib.util, json, os, pathlib, re, time
import numpy as np, pandas as pd
from sepsis.data.preprocess import feature_names, MEASURED
from sepsis.evaluation import calibration as C, hasta as H

KOK = pathlib.Path(__file__).parents[1]
sp = importlib.util.spec_from_file_location("b23", KOK / "scripts/23_eicu_kilitli_test.py"); b23 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b23); b20 = b23.b20
KOL, GOSTER = ("K0", "K1", "K2"), ("K0", "K1", "K2", "dikkat_K0", "dikkat_K2", "v2_B", "gbm_B")
CERRAHI = ("SICU", "CSICU", "CTICU", "CCU-CTICU"); SUSTUR = (0, 3, 6, 12)


def oku(f):
    Z = np.load(f); return {k[2:]: Z[k] for k in Z.files if k.startswith("s_")}, {k[2:]: Z[k] for k in Z.files if k.startswith("r_")}, json.loads(str(Z["esik"]))


def sustur(alarm, pid, saat):
    """alarmdan sonra `saat` saat yeni alarm verilmez"""
    if not saat: return alarm.copy()
    o = np.zeros_like(alarm); son, h = -1, -10 ** 9
    for i in np.flatnonzero(alarm):
        if pid[i] != son: son, h = pid[i], -10 ** 9
        if i - h > saat: o[i] = True; h = i
    return o


def degerlendirme(R): return ~R["uy"] & b20.gecerli(R)


def alt_kume(ad, S, T, R, hasta, gecici):
    """hasta: değerlendirmede kalacak yatışlar (pid dizisi için maske); uyarlama satırları eşik için aynen kalır"""
    m = R["uy"] | hasta[R["pid"]]; r = {k: v[m] for k, v in R.items()}; d = ~r["uy"]; ns = len(np.unique(r["pid"][d & (r["y"] == 1)])); nh = len(np.unique(r["hid"][d]))
    bas = f"| {ad} | {nh} | {len(np.unique(r['pid'][d]))} | {ns} |"
    if ns < 20 or nh < 3: return bas + " yetersiz | | | | | |"
    j = b23.degerlendir({k: S[k][:, m] for k in KOL}, T, r, gecici); q = {(c["a"], c["b"]): c for c in j["karsilastirma"]}
    f = lambda c, x, n, o=1: f"{o * c[x]['fark']:+.{n}f} [{o * c[x]['GA'][0]:+.{n}f}, {o * c[x]['GA'][1]:+.{n}f}]"
    return bas + " " + " / ".join(f"{j['kollar'][k]['AUROC'][0]:.3f}" for k in KOL) + " | " + " / ".join(f"{100 * j['kollar'][k]['yakalama_1YA'][0]:.1f}" for k in KOL) + \
        f" | {f(q['K0', 'K1'], 'AUROC', 3)} | {f(q['K2', 'K1'], 'AUROC', 3)} | {f(q['K2', 'K0'], 'AUROC', 3)} | {f(q['K2', 'K0'], 'yakalama_1YA', 3)} |"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); [ap.add_argument(x, required=True) for x in ("--moor", "--haric", "--eicu", "--onbellek")]
    ap.add_argument("--kok", default="/content/drive/MyDrive/sepsis"); ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv")); a = ap.parse_args(); t0 = time.time()
    c = f"{a.kok}/eicu_ek_analiz"; os.makedirs(c, exist_ok=True); md = []
    def yaz(*L): md.extend(L); print("\n".join(L), flush=True); open(f"{c}/sonuc.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    S, R, T = oku(f"{a.kok}/eicu_kilitli_test/skorlar.npz"); SV, RV, _ = oku(f"{a.kok}/eicu_prova_ek4/skorlar.npz")
    K = b20.kohort(a.moor, a.haric, a.bolme); K = K[K.grup == "test"].reset_index(drop=True); s = H.sinirlar(R["pid"]); assert len(K) == len(s) - 1 and (K.hospitalid.to_numpy() == R["hid"][s[:-1]]).all() and (K.saat.to_numpy() == np.diff(s)).all()
    K["yer"] = np.arange(len(K)); P = pd.read_csv(f"{a.eicu}/patient.csv.gz", usecols=["patientunitstayid", "unittype"]); HP = pd.read_csv(f"{a.eicu}/hospital.csv.gz"); E = pd.read_csv(f"{a.moor}/etiketler.csv")
    K = K.merge(P, on="patientunitstayid", how="left").merge(HP, on="hospitalid", how="left").merge(E[["patientunitstayid", "ureme_var", "t_sepsis_eski"]], on="patientunitstayid", how="left").sort_values("yer").reset_index(drop=True); assert len(K) == len(s) - 1
    kul = E.groupby("hospitalid").kultur_var.mean(); b23.IKINCIL = [("", "K0", "K1")]; tmp = f"{c}/_gecici.csv"

    yaz("# Kilitli test: ek analizler", "", "15 test hastanesi; kayıtlı skorlar, 5 tohum. Köşeli parantez: %95 GA (hastane gruplu bootstrap, B = 2000). Çoklu karşılaştırma düzeltmesi yapılmadı.", "",
        "## 1. Alt kümeler ve etiket duyarlılığı", "", "Yakalama: 24 saatte 1 yanlış alarmda, %.", "", "| Küme | Hastane | Yatış | Sepsisli | AUROC K0 / K1 / K2 | Yakalama K0 / K1 / K2 | K0−K1 AUROC | K2−K1 AUROC | K2−K0 AUROC | K2−K0 yakalama |", "|---|---|---|---|---|---|---|---|---|---|")
    hep = np.ones(len(K), bool); L = [("Bütün test yatışları", hep), ("Cerrahi yoğun bakımlar hariç", ~K.unittype.isin(CERRAHI).to_numpy()), ("Üreyen kültürü olan yatışlar hariç (etiket yalnızca antibiyotikten)", (K.ureme_var != 1).to_numpy())]
    TR = {"numbedscategory": "Yatak", "teachingstatus": "Eğitim hastanesi", "region": "Bölge"}; DG = {"t": "evet", "f": "hayır", "True": "evet", "False": "hayır"}
    for sut, ad in TR.items():
        for v in sorted(K[sut].fillna("bilinmiyor").astype(str).unique()): L.append((f"{ad}: {DG.get(v, v)}", (K[sut].fillna("bilinmiyor").astype(str) == v).to_numpy()))
    sessiz = lambda *x, **k: None
    for ad, m in L: b23.print = sessiz; o = alt_kume(ad, S, T, R, m, tmp); yaz(o)
    t = K.t_sepsis_eski.to_numpy(float); ye = np.zeros(len(R["y"]), np.int8); v = np.isfinite(t); bas = np.where(v, np.maximum(0, np.floor(np.where(v, t, 0)) - 6), 10 ** 6); ye = (R["saat"] >= np.repeat(bas, np.diff(s))).astype(np.int8)
    m = ~(v & (t < 4)) & (K.hospitalid.map(kul).to_numpy() >= .20); yaz(alt_kume("Eski etiket, kültür oranı ≥ %20 olan hastaneler", S, T, {**R, "y": ye}, m, tmp))
    if os.path.exists(tmp): os.remove(tmp)

    d, dv = degerlendirme(R), degerlendirme(RV); y, yv = R["y"][d].astype(int), RV["y"][dv].astype(int); ps = {}
    yaz("", "## 2. Kalibrasyon", "", f"Platt ölçeklemesi doğrulama hastanelerinde (sepsisli saat oranı %{100 * yv.mean():.2f}) kuruldu, test hastanelerine (%{100 * y.mean():.2f}) değiştirilmeden uygulandı. İdeal: eğim 1, kesişim 0.", "", "| Yöntem | Ortalama tahmin | Gözlenen | Eğim | Kesişim | ECE |", "|---|---|---|---|---|---|")
    for k in GOSTER:
        q = np.stack([C.platt_apply(p[d], *C.platt_fit(yv, pv[dv])) for p, pv in zip(S[k], SV[k])]); r = [(*C.platt_fit(y, x), C.ece(y, x)) for x in q]; e = np.mean(r, 0); ps[k] = q.mean(0); yaz(f"| {b23.ADLAR[k]} | %{100 * q.mean():.2f} | %{100 * y.mean():.2f} | {e[0]:.2f} | {e[1]:+.2f} | {e[2]:.4f} |")
    yaz("", "Onluk dilimler (ortalama tahmin % → gözlenen %):", "", "| Yöntem | " + " | ".join(str(i) for i in range(1, 11)) + " |", "|---" * 11 + "|")
    for k in GOSTER: yaz(f"| {b23.ADLAR[k]} | " + " | ".join(f"{100 * ps[k][i].mean():.2f} → {100 * y[i].mean():.2f}" for i in np.array_split(np.argsort(ps[k], kind='stable'), 10)) + " |")

    def olc(S_, R_, kol, sa):
        g = degerlendirme(R_); o = []
        for p in S_[kol]:
            al = sustur(p[g] >= np.quantile(p[R_["uy"]], .95), R_["pid"][g], sa); z = H.hasta_ozeti(R_["y"][g], al, R_["pid"][g], pencere=12.0); q = H.hasta_metrikleri(z); yk = max(z["yakalandi"].sum(), 1)
            o.append((q["hasta_duyarlilik"], q["yanlis_alarm_24s"], z["alarm_sayisi"][~z["septik"]].sum() / yk, ((z["alarm_sayisi"] > 0) & ~z["septik"]).sum() / yk))
        return np.mean(o, 0)
    yaz("", "## 3. Alarm susturma", "", "Eşik: etiketsiz uyarlama skorlarının %95 yüzdeliği. Süre, doğrulama hastanelerinde K0 ile seçilir: susturmasız duruma göre yakalama kaybı en çok 1 puan olan en uzun süre.", "", "| Küme | Yöntem | Susturma (saat) | Yakalama | Yanlış alarm / 24 sa | Yakalanan hasta başına yanlış alarm | Yakalanan hasta başına alarm alan sepsissiz hasta |", "|---|---|---|---|---|---|---|")
    st = lambda kume, k, sa, r: f"| {kume} | {b23.ADLAR[k]} | {sa} | {r[0]:.3f} | {r[1]:.2f} | {r[2]:.1f} | {r[3]:.1f} |"; dog = {sa: olc(SV, RV, "K0", sa) for sa in SUSTUR}; [yaz(st("doğrulama", "K0", sa, r)) for sa, r in dog.items()]
    sec = max(sa for sa in SUSTUR if dog[0][0] - dog[sa][0] <= .01 + 1e-12)
    for k in ("K0", "K1", "K2"): [yaz(st("test", k, sa, olc(S, R, k, sa))) for sa in sorted({0, sec})]
    yaz("", f"Seçilen süre: **{sec} saat**.")

    yaz("", "## 4. Yakalama düzeyine göre yük", "", "Hücre: yakalanan hasta başına yanlış alarm saati / yakalanan hasta başına alarm alan sepsissiz hasta.", "", "| Yöntem | Yakalama %30 | %40 | %50 | %60 | %70 |", "|---|---|---|---|---|---|")
    pid = R["pid"][d]; z = H.sinirlar(pid); se = np.maximum.reduceat(y, z[:-1]) > 0; ns = ~np.repeat(se, np.diff(z)); yuk = {}
    for k in GOSTER:
        r = []
        for h in (.3, .4, .5, .6, .7):
            o = []
            for p in S[k]:
                p = p[d]; en = b23.pencere_en_cok(y, pid, p); e = np.sort(en)[::-1][int(np.ceil(h * len(en))) - 1]; yk = (en >= e).sum(); o.append(((p[ns] >= e).sum() / yk, (np.maximum.reduceat(p, z[:-1])[~se] >= e).sum() / yk))
            r.append(np.mean(o, 0))
        yaz(f"| {b23.ADLAR[k]} | " + " | ".join(f"{u:.0f} / {w:.1f}" for u, w in r) + " |")

    Z = np.load(a.onbellek); D = {k[2:]: Z[k] for k in Z.files if k.startswith("d_")}; names = feature_names(True); F, ad = b20.ozellik(D, names); g = np.flatnonzero(~D["uy"] & b20.gecerli(D)); g = np.sort(np.random.default_rng(0).choice(g, min(30000, len(g)), replace=False))
    B0 = np.load(f"{a.kok}/eicu_ek4/uc_kol/beklenen.npz"); B = {int(h): dict(r=r, g=q) for h, r, q in zip(B0["hid"], B0["r"], B0["g"])}; NV = b20.NV; davr = np.zeros(len(ad), bool); davr[-3 * NV:] = True
    kok = np.array([next((m for m in sorted(MEASURED, key=len, reverse=True) if x == m or x.startswith(m + "_")), re.split("__", x)[0]) for x in ad])
    yaz("", "## 5. Etkili değişkenler", "", f"SHAP mutlak değerlerinin ortalaması, toplamın yüzdesi; doğrulama hastanelerinden {len(g)} rastgele saat, 5 tohum.", "")
    for kol in ("K0", "K2"):
        X = b20.kol_matrisi(kol, F, D, B)[g]; w = np.mean([np.abs(b23.booster(f"{q}/model.txt").predict(X, pred_contrib=True)[:, :-1]).mean(0) for q in sorted(str(x) for x in pathlib.Path(f"{a.kok}/eicu_ek4/uc_kol").glob(f"{kol}_s*"))], 0); w = 100 * w / w.sum()
        o = pd.DataFrame(dict(ad=np.where(davr, kok + " (ölçülme)", kok), w=w)).groupby("ad").w.sum().sort_values(ascending=False); yaz(f"**{b23.ADLAR[kol]}** — ölçüm davranışının toplam payı %{w[davr].sum():.1f}", "", "| Değişken | Pay |", "|---|---|", *[f"| {i} | %{x:.1f} |" for i, x in o.head(15).items()], "")
    yaz(f"toplam {(time.time() - t0) / 60:.0f} dk")
