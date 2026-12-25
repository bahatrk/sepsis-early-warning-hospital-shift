"""Tam eICU çakışma bulgusunun incelenmesi ve duyarlılık analizi (scripts/16_eicu_degerlendir.py'den SONRA, sonuç görüldükten sonra).

16'nın çakışma kontrolü 2 PhysioNet 2019 kaydının hayati bulgu dizisinin 2 eICU yatışıyla birebir aynı olduğunu buldu. Bu betik:
  1) eşleşen çiftleri bulur (16 ile aynı imzalar: eICU uyum=True, PhysioNet ham; HR, O2Sat, SBP, MAP, DBP, Resp; 0 ondalık),
     her çift için PhysioNet kaydının hastanesini ve donmuş bölmedeki kümesini (splits/bolme.csv), eICU yatışının uyarlama/test
     kümesini, hastane no'sunu, saat sayısını ve sepsis etiketini yazar;
  2) eşleşen eICU yatışlarını uyarlama ve test kümelerinden çıkarıp eşikleri ve nokta metriklerini yeniden hesaplar (skorlar.npz;
     model, kod ve eşik kuralı DEĞİŞMEZ; yalnızca çakışan kayıtlar çıkarılır).
Model, eşik ya da kod seçimi için kullanılmaz. eICU yatış numaraları çıktıya yazılmaz (sıra numarası verilir).

Kullanım: python scripts/17_eicu_cakisma_incele.py --eicu-psv <15 çıktısı> --physionet <ham PhysioNet> --skorlar <16 çıktısı>/skorlar.npz
              --haric <Demo patient.csv.gz> --cikti <klasör> [--web artifacts_web] [--bolme splits/bolme.csv]
Çıktı:    <cikti>/cakisma_inceleme.md, cakisma_inceleme.json
"""
import argparse, hashlib, json, os
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score
from sepsis.data.loader import read_patient, find_patient_files
from sepsis.evaluation import hasta as H

ap = argparse.ArgumentParser()
ap.add_argument("--eicu-psv", required=True); ap.add_argument("--physionet", required=True); ap.add_argument("--skorlar", required=True)
ap.add_argument("--cikti", required=True); ap.add_argument("--haric", default=None); ap.add_argument("--web", default="artifacts_web")
ap.add_argument("--bolme", default="splits/bolme.csv"); ap.add_argument("--adaptasyon-orani", type=float, default=0.3)
ap.add_argument("--tohum", type=int, default=0); ap.add_argument("--butceler", type=float, nargs="+", default=[0.02, 0.05, 0.10])
ap.add_argument("--pencere", type=float, default=12.0)
args = ap.parse_args(); os.makedirs(args.cikti, exist_ok=True)

# ---- 16 ile birebir aynı kohort ve uyarlama/test ayrımı ----
K = pd.read_csv(os.path.join(args.eicu_psv, "kohort.csv")).sort_values("patientunitstayid").reset_index(drop=True)
if args.haric:
    hr = pd.read_csv(args.haric, compression="infer"); hp = set(hr.uniquepid) if "uniquepid" in hr else set()
    K = K[~K.patientunitstayid.isin(set(hr.patientunitstayid)) & ~K.uniquepid.isin(hp)].reset_index(drop=True)
rng = np.random.default_rng(args.tohum)
hastalar = np.array(sorted(K.uniquepid.unique())); rng.shuffle(hastalar)
adapt_h = set(hastalar[: int(round(args.adaptasyon_orani * len(hastalar)))])
K["kume"] = np.where(K.uniquepid.isin(adapt_h), "adaptasyon", "test")
sirano = {k: {i: j for j, i in enumerate(K.loc[K.kume == k, "patientunitstayid"].tolist())} for k in ("adaptasyon", "test")}
print(f"eICU: {len(K)} yatış; uyarlama {len(sirano['adaptasyon'])}, test {len(sirano['test'])}", flush=True)

V = ["HR", "O2Sat", "SBP", "MAP", "DBP", "Resp"]
def imzalar(df):                                                                  # 16 ile aynı
    x = df[V].round(0).to_numpy(); ok = np.isfinite(x).sum(1) >= 4; out = set()
    for t in range(len(x) - 5):
        if ok[t:t + 6].all(): out.add(hashlib.md5(np.nan_to_num(x[t:t + 6], nan=-1).astype(np.int32).tobytes()).digest()[:12])
    return out
tam_imza = lambda df: hashlib.md5(df[V].round(0).to_csv(index=False).encode()).hexdigest()

# ---- 1) PhysioNet imzaları, sonra eICU taraması ----
P_pen, P_tam, P_bilgi = {}, {}, {}
for pid_, f in find_patient_files(args.physionet).items():
    df = pd.read_csv(f, sep="|", usecols=V)
    for h in imzalar(df): P_pen.setdefault(h, set()).add(pid_)
    P_tam.setdefault(tam_imza(df), set()).add(pid_)
    P_bilgi[pid_] = (len(df), int(np.isfinite(df[V].to_numpy()).any(1).sum()))
print(f"PhysioNet: {len(P_bilgi)} kayıt", flush=True)

eslesme = {}                                                                      # (eICU yatışı, PhysioNet kaydı) -> bilgiler
for n, (i, kume) in enumerate(zip(K.patientunitstayid, K.kume)):
    df = read_patient(os.path.join(args.eicu_psv, "psv", f"p{i}.psv"), uyum=True)
    for h in imzalar(df):
        for p in P_pen.get(h, ()):
            eslesme.setdefault((i, p), {"ortak_pencere": 0, "birebir": False})["ortak_pencere"] += 1
    for p in P_tam.get(tam_imza(df), ()):
        eslesme.setdefault((i, p), {"ortak_pencere": 0, "birebir": False})["birebir"] = True
    if (n + 1) % 20000 == 0: print(f"  eICU {n + 1}/{len(K)}", flush=True)

B = pd.read_csv(args.bolme); KI = K.set_index("patientunitstayid"); satir = []
for k, ((i, p), d) in enumerate(sorted(eslesme.items(), key=lambda t: (t[0][1], t[0][0]))):
    b = B[B.hasta_id == p]; e = KI.loc[i]
    satir.append({"cift": k + 1, "physionet_kaydi": p, "physionet_hastane": p[0], "physionet_saat": P_bilgi[p][0],
                  "physionet_hayati_olculen_saat": P_bilgi[p][1],
                  "physionet_bolme": "; ".join(f"{r.yon}: {r.kume}" for r in b.itertuples()) or "bölmede yok",
                  "physionet_sepsis": int(b.sepsis.iloc[0]) if len(b) else None,
                  "eicu_kume": e.kume, "eicu_hastane": int(e.hospitalid), "eicu_saat": int(e.saat), "eicu_sepsis": int(e.sepsis),
                  "ortak_6sa_pencere": d["ortak_pencere"], "birebir_ayni": d["birebir"], "_i": int(i)})
cik = {r["_i"] for r in satir}
print(f"eşleşen çift: {len(satir)}; çıkarılacak eICU yatışı: {len(cik)}", flush=True)

# ---- 2) duyarlılık: çakışan eICU yatışları çıkarılarak nokta metrikleri ----
Z = np.load(args.skorlar)
def sec(yon, kume, at):
    y, pid = Z[f"{yon}_{kume}_y"], Z[f"{yon}_{kume}_pid"]
    j = {sirano[kume][i] for i in cik if i in sirano[kume]}
    m = ~np.isin(pid, list(j)) if at else np.ones(len(y), bool)
    return y[m], pid[m], {a: Z[f"{yon}_{kume}_{a}"][m] for a in ("v2", "gbm")}

def metrik(y, p, pid, thr):
    alarm = p >= thr; obs, best, ina = H.hasta_faydalari(y, alarm, pid); oz = H.hasta_ozeti(y, alarm, pid, pencere=args.pencere)
    r = H.hasta_metrikleri(oz)
    return {"fayda": H.normalize_fayda(obs, best, ina), "alarm_orani": float(alarm.mean()), "zamaninda_yakalama": float(oz["yakalandi"][oz["septik"]].mean()),
            "ozgulluk": float((oz["alarm_sayisi"] == 0)[~oz["septik"]].mean()), "esik": float(thr), "sepsisli": int(oz["septik"].sum()),
            "yatis": int(len(oz["septik"])), **{k: v for k, v in r.items() if k.startswith("yanlis")}}

sonuc = {"ciftler": [{k: v for k, v in r.items() if k != "_i"} for r in satir], "duyarlilik": {}}
for yon in ("A_B", "B_A"):
    meta = {m: json.load(open(os.path.join(args.web, yon, m, "meta.json"), encoding="utf-8")) for m in ("v2", "gbm")}
    for at in (False, True):
        _, _, sa = sec(yon, "adaptasyon", at); y, pid, st = sec(yon, "test", at)
        e = {("v2", "dogrulama"): meta["v2"]["esik_dogrulama"], ("gbm", "dogrulama"): meta["gbm"]["esik_dogrulama"],
             ("v2", "uyarlanmis"): float(np.quantile(sa["v2"], 0.95))}
        for b in args.butceler:
            for m in ("v2", "gbm"): e[(m, f"butce_{b:g}")] = float(np.quantile(sa[m], 1 - b))
        r = {f"{m}|{t}": metrik(y, st[m], pid, thr) for (m, t), thr in e.items()}
        for m in ("v2", "gbm"):
            r[f"{m}|AUC"] = {"AUROC": float(roc_auc_score(y, st[m])), "AUPRC": float(average_precision_score(y, st[m]))}
        sonuc["duyarlilik"][f"{yon}|{'cikarildi' if at else 'tum'}"] = r
    print(f"[{yon}] duyarlılık hazır", flush=True)

json.dump(sonuc, open(os.path.join(args.cikti, "cakisma_inceleme.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
md = ["# Tam eICU çakışma incelemesi ve duyarlılık analizi (sonradan)", "",
      "eICU yatış numaraları yazılmamıştır. PhysioNet bölmesi: splits/bolme.csv (donmuş, 120bf16).", "",
      "| Çift | PhysioNet kaydı | PhysioNet saat (hayati ölçülen) | PhysioNet bölmesi | PhysioNet sepsis | eICU kümesi | eICU hastane | eICU saat | eICU sepsis | Ortak 6 sa pencere | Birebir aynı |",
      "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in satir:
    md.append(f"| {r['cift']} | {r['physionet_kaydi']} | {r['physionet_saat']} ({r['physionet_hayati_olculen_saat']}) | {r['physionet_bolme']} | {r['physionet_sepsis']} | "
              f"{r['eicu_kume']} | {r['eicu_hastane']} | {r['eicu_saat']} | {r['eicu_sepsis']} | {r['ortak_6sa_pencere']} | {r['birebir_ayni']} |")
md += ["", "## Duyarlılık: çakışan eICU yatışları çıkarıldığında (nokta tahminleri)", "",
       "| Yön | Kol | Tümü: AUROC / AUPRC veya fayda / zamanında yakalama / özgüllük / alarm oranı | Çıkarıldı |", "|---|---|---|---|"]
for yon in ("A_B", "B_A"):
    a, c = sonuc["duyarlilik"][f"{yon}|tum"], sonuc["duyarlilik"][f"{yon}|cikarildi"]
    for k in a:
        if k.endswith("|AUC"):
            f = lambda d: f"{d['AUROC']:.4f} / {d['AUPRC']:.4f}"
        else:
            f = lambda d: f"{d['fayda']:.3f} / {d['zamaninda_yakalama']:.3f} / {d['ozgulluk']:.3f} / %{100 * d['alarm_orani']:.1f} (n={d['yatis']}, sepsisli {d['sepsisli']})"
        md.append(f"| {yon} | {k} | {f(a[k])} | {f(c[k])} |")
open(os.path.join(args.cikti, "cakisma_inceleme.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
