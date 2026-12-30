"""eICU hastane dışarıda bırakma bölmesi (protokol; eğitimden ÖNCE bir kez üretilir ve dondurulur). Model skoru okunmaz.

Hastane seçimi: yeni etikete (Moor vd., 2023) göre sepsis oranı >= %15 (kabulde sepsisli gelenler dahil, uygun bütün yatışlar).
Bölme: hastaneler yoğun bakımda başlayan sepsisli yatış sayısına göre sıralanır, ardışık 7'li tabakalarda sabit tohumla karıştırılır;
       her tabakadan 4 eğitim, 1 doğrulama, 2 kilitli test (yaklaşık %57 / %14 / %29).
Hasta kuralları: Demo hastaları (uniquepid) bütün kümelerden çıkarılır; birden çok gruba düşen hastanın bütün yatışları çıkarılır.
Her doğrulama ve test hastanesinde hastaların yaklaşık %30'u etiketsiz uyarlama içindir (md5(uniquepid) ile; test ölçütlerine girmez).

Kullanım: python scripts/19_eicu_bolme.py --moor-psv <15 --etiket moor çıktısı> --haric <Demo patient.csv.gz> --cikti splits
Çıktı:    <cikti>/eicu_hastane_bolme.csv (yalnızca hospitalid, grup), eicu_hastane_bolme.md
"""
import argparse, hashlib, os
import numpy as np, pandas as pd

TOHUM, ESIK, DUZEN = 20261230, 0.15, ["egitim"] * 4 + ["dogrulama"] + ["test"] * 2


def uyarlama_mi(uniquepid):
    return int(hashlib.md5(f"sepsis-{TOHUM}-{uniquepid}".encode()).hexdigest()[:8], 16) / 16 ** 8 < 0.30


def bol(sayi):
    """sayi: hospitalid -> yoğun bakımda başlayan sepsisli yatış sayısı (Series). Dönen: hospitalid -> grup"""
    rng = np.random.default_rng(TOHUM)
    s = sayi.reset_index(); s.columns = ["h", "n"]; s = s.sort_values(["n", "h"], ascending=[False, True]).h.to_numpy(); g = {}
    for i in range(0, len(s), 7):
        for h, k in zip(rng.permutation(s[i:i + 7]), rng.permutation(DUZEN) if len(s) - i < 7 else DUZEN): g[int(h)] = str(k)
    return g


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--moor-psv", required=True); ap.add_argument("--haric", required=True); ap.add_argument("--cikti", default="splits")
    a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True); yol = f"{a.cikti}/eicu_hastane_bolme.csv"
    if os.path.exists(yol): raise SystemExit(f"{yol} zaten var: bölme dondurulmuştur, yeniden üretilmez.")
    E = pd.read_csv(f"{a.moor_psv}/etiketler.csv"); d = pd.read_csv(a.haric)
    E = E[~E.uniquepid.isin(set(d.uniquepid)) & ~E.patientunitstayid.isin(set(d.patientunitstayid))]
    oran = E.t_sepsis_yeni.notna().groupby(E.hospitalid).mean(); sec = oran.index[oran >= ESIK]
    X = E[E.hospitalid.isin(sec) & ~(E.t_sepsis_yeni < 4)].copy(); X["sep"] = X.t_sepsis_yeni.notna()
    g = bol(X.groupby("hospitalid").sep.sum()); X["grup"] = X.hospitalid.map(g)
    cok = X.groupby("uniquepid").grup.nunique(); atilan = X.uniquepid.isin(set(cok.index[cok > 1])); n_at = int(atilan.sum()); X = X[~atilan]
    X["uy"] = X.uniquepid.map(uyarlama_mi) & (X.grup != "egitim")
    pd.DataFrame(sorted(g.items()), columns=["hospitalid", "grup"]).to_csv(yol, index=False)
    md = ["# eICU hastane bölmesi", "", f"Sepsis oranı >= %{100 * ESIK:.0f} olan hastane: {len(sec)} / {E.hospitalid.nunique()}. Tohum {TOHUM}. "
          f"Birden çok gruba düşen hastalar nedeniyle çıkarılan yatış: {n_at}.", "",
          "| Grup | Hastane | Yatış | Sepsisli | Saat | Etiketsiz uyarlama yatışı | Değerlendirme yatışı | Değerlendirme sepsisli |", "|---|---|---|---|---|---|---|---|"]
    for k in ("egitim", "dogrulama", "test"):
        x = X[X.grup == k]; v = x[~x.uy]
        md.append(f"| {k} | {x.hospitalid.nunique()} | {len(x)} | {x.sep.sum()} | {x.saat.sum()} | {x.uy.sum()} | {len(v)} | {v.sep.sum()} |")
    md += ["", "SHA-256 (eicu_hastane_bolme.csv, LF): " + hashlib.sha256(open(yol, "rb").read().replace(b"\r\n", b"\n")).hexdigest()]
    open(f"{a.cikti}/eicu_hastane_bolme.md", "w", encoding="utf-8").write("\n".join(md) + "\n"); print("\n".join(md))
