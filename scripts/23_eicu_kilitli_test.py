"""Kilitli test (docs/protokol_eicu.md ve Ek 1–7): 15 hastane, bütün kollar aynı anda, BİR KEZ. Hiçbir model eğitilmez, hiçbir ayar seçilmez.

--prova          : aynı kod 8 doğrulama hastanesinde çalışır; eICU modellerinin AUROC'u eğitimde kaydedilenle aynı değilse durur. Test okunmaz.
--kilidi-ac      : 15 test hastanesini okur, KILIT.json'a tarih ve commit yazar. Skorlar kaydedildikten sonra ikinci kez çalışmaz.
--yalniz-metrik  : kayıtlı skorlardan metrikleri yeniden hesaplar (hasta verisi okunmaz, skorlar değişmez).

Kollar (5 tohum): K0, K1, K2 (LightGBM); anchor (seçilen gamma), anchor_c (cezalı en iyi); dikkat_K0/K1/K2; PhysioNet'te eğitilmiş v2, gbm, rf (A ve B).
Eşikler: etiketsiz uyarlama skorlarının %95 yüzdeliği (birincil), doğrulama eşiği; ayrıca 24 saatte 1 yanlış alarm noktası (yalnızca karşılaştırma).
GA: hastane gruplu bootstrap (B = 2000); P1, P2 için Holm düzeltmesi; hastane bazında eşleştirilmiş Wilcoxon.
"""
import argparse, datetime, glob, importlib.util, json, os, pathlib, subprocess, time
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.metrics import roc_auc_score, average_precision_score
from scipy.stats import wilcoxon
from sepsis.data.loader import read_patient
from sepsis.data.preprocess import feature_names, load_params, transform
from sepsis.evaluation import hasta as H
from sepsis.models import olcum_duzeltme as OD

KOK = pathlib.Path(__file__).parents[1]
def _yukle(ad, f):
    sp = importlib.util.spec_from_file_location(ad, KOK / "scripts" / f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
b20 = _yukle("b20", "20_eicu_uc_kol.py")
TOHUM, NB, B_SAY = range(5), 4000, 2000
FIZ = {"v2": ("gbm_davranissiz", ".txt", False), "gbm": ("gbm", ".txt", True), "rf": ("rf", ".joblib", True)}
ADLAR = {"K0": "K0: sütunlar olduğu gibi", "K1": "K1: sütunlar çıkarılmış", "K2": "K2: hastaneye göre düzeltilmiş", "anchor": "Anchor boosting", "anchor_c": "Anchor boosting (cezalı)",
         "dikkat_K0": "Öz-dikkat, K0 girdisi", "dikkat_K1": "Öz-dikkat, K1 girdisi", "dikkat_K2": "Öz-dikkat, K2 girdisi",
         "v2_A": "v2, hastane A'da eğitilmiş", "gbm_A": "gbm, hastane A'da eğitilmiş", "rf_A": "rf, hastane A'da eğitilmiş", "v2_B": "v2, hastane B'de eğitilmiş", "gbm_B": "gbm, hastane B'de eğitilmiş", "rf_B": "rf, hastane B'de eğitilmiş"}
BIRINCIL = [("P1", "K2", "K1"), ("P2", "K2", "K0")]
IKINCIL = [("P3a", "dikkat_K2", "dikkat_K1"), ("P3b", "dikkat_K2", "dikkat_K0"), ("", "K2", "anchor"), ("", "K2", "anchor_c"), ("", "K2", "dikkat_K0"), ("", "K0", "K1"), ("", "dikkat_K0", "dikkat_K1"),
           ("", "v2_A", "gbm_A"), ("", "v2_B", "gbm_B"), ("", "K2", "v2_A"), ("", "K2", "v2_B")]


def booster(yol):
    return lgb.Booster(model_str=open(yol, "rb").read().replace(b"\r\n", b"\n").decode("utf-8"))


def skorla(a, grup):
    """(skor sözlüğü kol -> (5, N) float32, doğrulama eşikleri, satır bilgileri)"""
    K = b20.kohort(a.moor_psv, a.haric, a.bolme); K = K[K.grup == grup].reset_index(drop=True); names = feature_names(True)
    print(f"{grup}: {K.hospitalid.nunique()} hastane, {len(K)} yatış; uyarlama {K.uy.sum()}, değerlendirme {(~K.uy).sum()}, sepsisli {K.sepsis[~K.uy].sum()}", flush=True)
    ar = json.load(open(a.aralik)) if a.aralik else None; F = [b20.temizle(read_patient(f"{a.moor_psv}/psv/p{i}.psv", uyum=True), ar) for i in K.patientunitstayid]; uz = np.array([len(f) for f in F])
    R = dict(y=np.concatenate([f.SepsisLabel.to_numpy(np.int8) for f in F]), pid=np.repeat(np.arange(len(F)), uz), saat=np.concatenate([np.arange(n) for n in uz]),
             hid=np.repeat(K.hospitalid.to_numpy(), uz), uy=np.repeat(K.uy.to_numpy(), uz)); S, T = {}, {}
    mat = lambda yol: dict(X=np.vstack([transform(f, p) for p in [load_params(yol)] for f in F]), **R)

    # --- eICU'da eğitilen LightGBM kolları ve anchor boosting ---
    uk = f"{a.kok}/{a.uc_kol}"; D = mat(f"{uk}/parametreler.json"); Fk, _ = b20.ozellik(D, names); NV = b20.NV
    Z = np.load(f"{uk}/beklenen.npz"); G = {"r": Z["genel_r"], "g": Z["genel_g"]}; u = R["uy"]
    B = OD.hastane(Fk[u, -3 * NV:-2 * NV], Fk[u, -2 * NV:-NV], R["saat"][u], R["hid"][u], G)                            # yalnızca etiketsiz uyarlama hastaları
    def topla(kol, ps, metalar): S[kol] = np.stack(ps).astype(np.float32); T[kol] = [m["esik_dogrulama"] for m in metalar]; dogrula(kol, metalar); print("  skor:", kol, flush=True)
    def dogrula(kol, metalar):
        if not a.prova: return
        d = ~u & b20.gecerli(R); f = [abs(roc_auc_score(R["y"][d], p[d]) - m["dog_auroc"]) for p, m in zip(S[kol], metalar)]
        if max(f) > 2e-4: raise SystemExit(f"PROVA BAŞARISIZ: {kol} AUROC'u eğitimdekinden {max(f):.5f} farklı")
    oku = lambda o: json.load(open(f"{o}/meta.json", encoding="utf-8"))
    for kol in ("K0", "K1", "K2"):
        X = b20.kol_matrisi(kol, Fk, D, B); ys = [f"{uk}/{kol}_s{s}" for s in a.tohumlar]; topla(kol, [booster(f"{o}/model.txt").predict(X) for o in ys], [oku(o) for o in ys]); del X
    q = json.load(open(f"{a.kok}/{a.anchor}/secim.json")); ADLAR["anchor"], ADLAR["anchor_c"] = f"Anchor boosting (gamma {q['gamma']:g})", f"Anchor boosting (cezalı, gamma {q['gamma_cezali']:g})"
    for kol, g in (("anchor", q["gamma"]), ("anchor_c", q["gamma_cezali"])):
        ys = [f"{a.kok}/{a.anchor}/anchor_g{g:g}_s{s}" for s in a.tohumlar]; ms = [oku(o) for o in ys]
        topla(kol, [booster(f"{o}/model.txt").predict(Fk, raw_score=True) + m["init"] for o, m in zip(ys, ms)], ms)
    del Fk
    # --- öz-dikkat ---
    import torch; b22 = _yukle("b22", "22_eicu_rakip_dikkat.py"); dev = "cuda" if torch.cuda.is_available() else "cpu"
    for kol, kl in (("K0", a.dikkat), ("K1", a.dikkat_K1), ("K2", a.dikkat_K2)):
        X = b22.girdi(D, names, kol, B); V = b22.Yatislar(X, R["y"], R["pid"]); se = json.load(open(f"{a.kok}/{kl}/secim.json")); ps, ms = [], []
        for s in a.tohumlar:
            o = f"{a.kok}/{kl}/dikkat_d{se['d']}_p{se['dropout']:g}_s{s}"; r = oku(o); m = b22.Dikkat(X.shape[1], d=r["d"], dropout=r["dropout"]).to(dev)
            m.load_state_dict(torch.load(f"{o}/model.pt", map_location=dev)); ps.append(b22.tahmin(m, V, dev)); ms.append(r)
        topla(f"dikkat_{kol}", ps, ms); del X, V
    del D
    # --- PhysioNet'te eğitilmiş modeller (yeniden eğitim yok) ---
    from sepsis.models.gbm import build_features
    for yon, harf in (("A_B", "A"), ("B_A", "B")):
        X = mat(f"{a.web}/{yon}/parametreler.json")["X"]; Ft, _ = build_features(X, R["saat"], names, davranis=True); del X
        for ad, (kayit, uzn, dav) in FIZ.items():
            Xm, ps, es = (Ft if dav else Ft[:, :-3 * NV]), [], []
            for s in a.tohumlar:
                j = json.load(open(f"{a.fiz_sonuc}/modeller/{kayit}_{yon}_seed{s}/sonuc.json", encoding="utf-8")); f = f"{a.fiz_model}/{kayit}/{yon}/seed{s}{uzn}"
                if uzn == ".txt": p = booster(f).predict(Xm, num_iteration=int(j["en_iyi_epoch"]))
                else:
                    import joblib; m = joblib.load(f); p = np.concatenate([m.predict_proba(Xm[i:i + 200000])[:, 1] for i in range(0, len(Xm), 200000)])
                ps.append(p); es.append(float(j["esik"]))
            S[f"{ad}_{harf}"] = np.stack(ps).astype(np.float32); T[f"{ad}_{harf}"] = es; print("  skor:", f"{ad}_{harf}", flush=True)
        del Ft
    for k, v in S.items():
        if not np.isfinite(v).all(): raise SystemExit(f"{k}: sonlu olmayan skor")
    return S, T, R


def pencere_en_cok(y, pid, p):
    """sepsisli hastalarda [t_sepsis − 12, t_sepsis + 3] aralığındaki en yüksek skor (H.hasta_ozeti pencere=12 ile aynı kural); hasta sırasıyla"""
    s = H.sinirlar(pid); o = []
    for i in np.flatnonzero(np.maximum.reduceat(y, s[:-1]) > 0):
        t = int(np.argmax(y[s[i]:s[i + 1]])) + 6; q = p[s[i] + max(0, t - 12):min(s[i] + t + 4, s[i + 1])]; o.append(q.max() if len(q) else -np.inf)
    return np.array(o)


def yakalama_ozyukleme(en, he, ref, hr, oran, W):
    """Ek 7: her yeniden örneklemede eşik, o örneklemin referans skorlarında (ref) aşım oranı `oran` olacak biçimde yeniden bulunur;
    dönen: gözlenen yakalama, B yakalama. en/he: sepsisli hastaların pencere skoru ve hastanesi; ref/hr: sepsissiz saatler ya da hasta en yüksekleri"""
    nh = W.shape[1]; e0 = float(np.quantile(ref, 1 - oran)); kes = np.unique(np.quantile(ref, np.linspace(max(0, 1 - 6 * oran), 1, 4001))); n = len(kes) + 1
    k = lambda x, h: np.bincount(h * n + np.searchsorted(kes, x, side="left"), minlength=nh * n).reshape(nh, n)[:, ::-1].cumsum(1).astype(float)                # skor > kesim olanların sayısı
    R_, E_ = k(ref, hr), k(en, he); o = np.empty(len(W))
    for i, w in enumerate(W):
        r = w @ R_; j = int(np.searchsorted(r, oran * r[-1], side="right")) - 1; o[i] = (w @ E_)[j] / max((w @ E_)[-1], 1) if j >= 0 else 0.0
    return float((en > e0).mean()), o


def saatli_auc(y, p, saat):
    """yalnızca aynı yatış saatindeki sepsisli-sepsissiz çiftleri (yatış süresinin verdiği ipucu olmadan)"""
    o = np.lexsort((p, saat)); y, p, h = y[o], p[o], saat[o]; s = np.r_[np.flatnonzero(np.r_[True, h[1:] != h[:-1]]), len(h)]; a = w = 0.0
    for i, j in zip(s[:-1], s[1:]):
        k = int(y[i:j].sum())
        if 0 < k < j - i: a += roc_auc_score(y[i:j], p[i:j]) * k * (j - i - k); w += k * (j - i - k)
    return a / w


def degerlendir(S, T, R, hs_ad):
    """bütün metrikler; yalnızca değerlendirme hastaları (uyarlama hastaları eşik dışında kullanılmaz)"""
    uy = R["uy"]; d = ~uy & b20.gecerli(R); y, pid, hid, saat = R["y"][d].astype(int), R["pid"][d], R["hid"][d], R["saat"][d]                    # Ek 4: başlangıç + 3 saat
    hu, hi = np.unique(hid, return_inverse=True); nh = len(hu)
    s = H.sinirlar(pid); hsep = np.maximum.reduceat(y, s[:-1]) > 0; hh = hi[s[:-1]]; ns = ~np.repeat(hsep, np.diff(s))
    r = np.random.default_rng(0); W = np.stack([np.bincount(r.integers(0, nh, nh), minlength=nh) for _ in range(B_SAY)]).astype(float); M, BT, HA = {}, {}, {}
    for kol, P5 in S.items():
        sat, bt, ha = [], [], []
        for k, p0 in enumerate(P5):
            p = p0[d]; m = dict(AUROC=roc_auc_score(y, p), AUPRC=average_precision_score(y, p), AUROC_saat=saatli_auc(y, p, saat))
            kes = np.unique(np.quantile(p, np.linspace(0, 1, NB + 1)[1:-1])); i = hi * NB + np.searchsorted(kes, p, side="right")
            Pz, N = (np.bincount(i[y == c], minlength=nh * NB).reshape(nh, NB).astype(float) for c in (1, 0)); ba, bp = [], []
            for w in np.array_split(W, 20):
                A, Q = w @ Pz, w @ N; tp, fp = np.cumsum(A[:, ::-1], 1), np.cumsum(Q[:, ::-1], 1); np_ = np.maximum(A.sum(1), 1)
                ba.append((A * (np.cumsum(Q, 1) - Q / 2)).sum(1) / (np_ * Q.sum(1))); bp.append((A[:, ::-1] * tp / np.maximum(tp + fp, 1)).sum(1) / np_)
            en = pencere_en_cok(y, pid, p); m["yakalama_1YA"], y1 = yakalama_ozyukleme(en, hh[hsep], p[ns], hi[ns], 1 / 24, W); hm = np.maximum.reduceat(p, s[:-1])[~hsep]; m["yakalama_OZ70"], y2 = yakalama_ozyukleme(en, hh[hsep], hm, hh[~hsep], .30, W)
            bt.append(np.stack([np.concatenate(ba), np.concatenate(bp), y1, y2]))
            for ad, t in (("etiketsiz", float(np.quantile(p0[uy], .95))), ("dogrulama", T[kol][k])):
                al = p >= t; q = H.hasta_metrikleri(H.hasta_ozeti(y, al, pid, pencere=12.0)); o, b, z = H.hasta_faydalari(y, al, pid)
                m.update({f"{ad}_alarm": float(al.mean()), f"{ad}_yakalama": q["hasta_duyarlilik"], f"{ad}_ozgulluk": q["hasta_ozgulluk"], f"{ad}_YA24": q["yanlis_alarm_24s"], f"{ad}_fayda": H.normalize_fayda(o, b, z)})
            ha.append([roc_auc_score(y[hi == j], p[hi == j]) if 0 < y[hi == j].sum() < (hi == j).sum() else np.nan for j in range(nh)]); sat.append(m)
        M[kol] = pd.DataFrame(sat); BT[kol] = np.mean(bt, 0); HA[kol] = np.mean(ha, 0); print("  metrik:", kol, flush=True)
    ga = lambda x: [float(v) for v in np.percentile(x, [2.5, 97.5])]; js = {"kollar": {}, "karsilastirma": []}
    for k in M: js["kollar"][k] = {**{c: [float(M[k][c].mean()), float(M[k][c].std(ddof=0))] for c in M[k]}, "GA": {a: ga(BT[k][i]) for i, a in enumerate(("AUROC", "AUPRC", "yakalama_1YA", "yakalama_OZ70"))}}
    for tur, L in (("birincil", BIRINCIL), ("ikincil", IKINCIL)):
        for et, x, z in L:
            c = dict(tur=tur, ad=et, a=x, b=z)
            for i, me in enumerate(("AUROC", "AUPRC", "yakalama_1YA", "yakalama_OZ70")):
                f = BT[x][i] - BT[z][i]; c[me] = dict(fark=float(M[x][me].mean() - M[z][me].mean()), GA=ga(f), p=float(max(min(1.0, 2 * min((f <= 0).mean(), (f >= 0).mean())), 1 / B_SAY)))
            f = HA[x] - HA[z]; f = f[np.isfinite(f)]; c["hastane_onde"] = f"{int((f > 0).sum())}/{len(f)}"; c["wilcoxon_p"] = float(wilcoxon(f).pvalue) if np.any(f) else 1.0; js["karsilastirma"].append(c)
    pr = [c for c in js["karsilastirma"] if c["tur"] == "birincil"]; onceki = 0.0
    for i, c in enumerate(sorted(pr, key=lambda c: c["AUROC"]["p"])): onceki = max(onceki, min(1.0, (len(pr) - i) * c["AUROC"]["p"])); c["holm_p"] = onceki
    onceki = 0.0                                                                                                             # P4 (Ek 7): aynı iki karşılaştırma, yakalama
    for i, c in enumerate(sorted(pr, key=lambda c: c["yakalama_1YA"]["p"])): onceki = max(onceki, min(1.0, (len(pr) - i) * c["yakalama_1YA"]["p"])); c["P4_holm_p"] = onceki
    js["veri"] = dict(hastane=nh, yatis=len(s) - 1, sepsisli=int(hsep.sum()), saat=len(y), sepsisli_saat=float(y.mean()))
    pd.DataFrame(HA, index=pd.Index(hu, name="hospitalid")).to_csv(hs_ad)                                                    # yalnızca Drive'da kalır
    return js


def yaz(js, baslik):
    v = js["veri"]; g = lambda x: f"[{x[0]:+.3f}, {x[1]:+.3f}]"; n = lambda k, m: f"{js['kollar'][k][m][0]:.3f} [{js['kollar'][k]['GA'][m][0]:.3f}, {js['kollar'][k]['GA'][m][1]:.3f}]"
    md = [f"# {baslik}", "", f"{v['hastane']} hastane, {v['yatis']} yatış, {v['sepsisli']} sepsisli, {v['saat']} saat; sepsisli saat oranı %{100 * v['sepsisli_saat']:.2f}. Sepsisli kayıtlar başlangıç + 3 saatte kesildi. 5 tohum ortalaması; köşeli parantez: %95 GA (hastane gruplu bootstrap, B = {B_SAY}).", "",
          "| Yöntem | AUROC | AUPRC | Aynı yatış saatinde AUROC | Yakalama (24 saatte 1 yanlış alarm) |", "|---|---|---|---|---|"] + [f"| {ADLAR[k]} | {n(k, 'AUROC')} | {n(k, 'AUPRC')} | {js['kollar'][k]['AUROC_saat'][0]:.3f} | {n(k, 'yakalama_1YA')} |" for k in js["kollar"]]
    md += ["", "## Karşılaştırmalar", "", "| | Karşılaştırma | AUROC farkı | p | Holm p | AUPRC farkı | Yakalama farkı | Önde olduğu hastane | Wilcoxon p |", "|---|---|---|---|---|---|---|---|---|"]
    for c in js["karsilastirma"]:
        md.append(f"| {c['ad'] or 'ek'} | {c['a']} − {c['b']} | {c['AUROC']['fark']:+.4f} {g(c['AUROC']['GA'])} | {c['AUROC']['p']:.4f} | {format(c['holm_p'], '.4f') if 'holm_p' in c else '–'} | {c['AUPRC']['fark']:+.4f} {g(c['AUPRC']['GA'])} | "
                  f"{c['yakalama_1YA']['fark']:+.3f} {g(c['yakalama_1YA']['GA'])} | {c['hastane_onde']} | {c['wilcoxon_p']:.4f} |")
    md += ["", "## P4: hasta yakalama (Ek 7)", "", "| Karşılaştırma | 24 saatte 1 yanlış alarmda fark | p | Holm p | Hasta özgüllüğü %70 iken fark | p |", "|---|---|---|---|---|---|"]
    for c in js["karsilastirma"]:
        u, z = c["yakalama_1YA"], c["yakalama_OZ70"]; md.append(f"| {c['a']} − {c['b']} | {u['fark']:+.3f} {g(u['GA'])} | {u['p']:.4f} | {format(c['P4_holm_p'], '.4f') if 'P4_holm_p' in c else '–'} | {z['fark']:+.3f} {g(z['GA'])} | {z['p']:.4f} |")
    md += ["", "| Yöntem | Yakalama, hasta özgüllüğü %70 |", "|---|---|"] + [f"| {ADLAR[k]} | {n(k, 'yakalama_OZ70')} |" for k in js["kollar"]]
    for ad, b in (("etiketsiz", "Birincil eşik: etiketsiz uyarlama skorlarının %95 yüzdeliği"), ("dogrulama", "Doğrulama eşiği")):
        md += ["", f"## {b}", "", "| Yöntem | Alarm oranı | Zamanında yakalama | Hasta özgüllüğü | Yanlış alarm / 24 sa | Fayda |", "|---|---|---|---|---|---|"]
        for k, x in js["kollar"].items(): md.append(f"| {ADLAR[k]} | %{100 * x[ad + '_alarm'][0]:.1f} | {x[ad + '_yakalama'][0]:.3f} | {x[ad + '_ozgulluk'][0]:.3f} | {x[ad + '_YA24'][0]:.2f} | {x[ad + '_fayda'][0]:.3f} |")
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
    for f in ("--prova", "--kilidi-ac", "--yalniz-metrik"): g.add_argument(f, action="store_true")
    ap.add_argument("--moor-psv", default="/content/eicu_moor_psv"); ap.add_argument("--haric", required=True); ap.add_argument("--kok", default="/content/drive/MyDrive/sepsis"); ap.add_argument("--bolme", default=str(KOK / "splits/eicu_hastane_bolme.csv"))
    for ad, v in (("uc-kol", "eicu_ek4/uc_kol"), ("anchor", "eicu_ek4/anchor"), ("dikkat", "eicu_ek4/dikkat6_K0"), ("dikkat-K1", "eicu_ek4/dikkat6_K1"), ("dikkat-K2", "eicu_ek4/dikkat6_K2")): ap.add_argument(f"--{ad}", default=v)
    ap.add_argument("--aralik", required=True); ap.add_argument("--web", default=str(KOK / "artifacts_web")); ap.add_argument("--fiz-sonuc"); ap.add_argument("--fiz-model"); ap.add_argument("--tohumlar", type=int, nargs="+", default=list(TOHUM))
    a = ap.parse_args(); a.fiz_sonuc = a.fiz_sonuc or f"{a.kok}/results_uyum"; a.fiz_model = a.fiz_model or f"{a.kok}/artifacts_uyum"; t0 = time.time()
    c = f"{a.kok}/{'eicu_prova_ek4' if a.prova else 'eicu_kilitli_test'}"; sk = f"{c}/skorlar.npz"; prova_ok = f"{a.kok}/eicu_prova_ek4/TAMAM.json"
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=KOK, capture_output=True, text=True).stdout.strip()
    if a.kilidi_ac:
        if os.path.exists(sk): raise SystemExit("Kilitli test zaten açıldı; ikinci kez çalıştırılmaz. Metrikler için --yalniz-metrik.")
        if not os.path.exists(prova_ok) or json.load(open(prova_ok))["commit"] != commit: raise SystemExit("Önce aynı commit ile --prova başarıyla bitmeli.")
    os.makedirs(c, exist_ok=True)
    if not a.yalniz_metrik:
        if a.kilidi_ac:
            L = json.load(open(f"{c}/KILIT.json")) if os.path.exists(f"{c}/KILIT.json") else []; L.append(dict(zaman=datetime.datetime.now(datetime.timezone.utc).isoformat(), commit=commit)); json.dump(L, open(f"{c}/KILIT.json", "w"), indent=1); print("KİLİT AÇILDI:", L[-1], flush=True)
        S, T, R = skorla(a, "dogrulama" if a.prova else "test"); np.savez_compressed(sk + ".tmp.npz", **{f"s_{k}": v for k, v in S.items()}, **{f"r_{k}": v for k, v in R.items()}, esik=json.dumps(T)); os.replace(sk + ".tmp.npz", sk)
    Z = np.load(sk); S = {k[2:]: Z[k] for k in Z.files if k.startswith("s_")}; R = {k[2:]: Z[k] for k in Z.files if k.startswith("r_")}
    js = degerlendir(S, json.loads(str(Z["esik"])), R, f"{c}/hastane_auroc.csv"); js["commit"] = commit
    md = yaz(js, "PROVA: doğrulama hastaneleri (sonuç değildir)" if a.prova else "Kilitli test: eICU, eğitimde kullanılmamış 15 hastane")
    json.dump(js, open(f"{c}/sonuc.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(f"{c}/sonuc.md", "w", encoding="utf-8").write(md); print(md); print(f"toplam {(time.time() - t0) / 60:.0f} dk")
    if a.prova: json.dump(dict(commit=commit), open(prova_ok, "w")); print("PROVA TAMAM: eICU modelleri eğitimdeki doğrulama AUROC'unu birebir üretti.")
