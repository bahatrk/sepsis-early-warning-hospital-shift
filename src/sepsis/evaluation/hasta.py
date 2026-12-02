"""Hasta düzeyinde değerlendirme: PhysioNet/CinC 2019 fayda skoru, erken uyarı süresi, hasta gruplu bootstrap.

Girdi her zaman satır düzeyindeki (y, p) dizileri + her satırın hasta numarası (pid). Satırlar hasta içinde saat sırasındadır
(02_preprocess.py ve 06_train_model.py sırayı korur).

Fayda skoru, yarışmanın resmî değerlendirme koduyla (evaluate_sepsis_score.py, compute_prediction_utility) aynı tanımı kullanır:
SepsisLabel, sepsis başlangıcından (t_sepsis) 6 saat önce 1 olur; t_sepsis = ilk pozitif saat + 6. Doğru alarmın faydası
t_sepsis − 12'den t_sepsis − 6'ya kadar 0'dan 1'e çıkar, t_sepsis + 3'te 0'a iner; t_sepsis − 6'dan sonra kaçırılan her saat
−2'ye kadar ceza; sepsis olmayan hastada her yanlış alarm −0,05. Toplam, "hiç alarm verme" (0) ile "en iyi" (1) arasına normalize edilir.
"""
from __future__ import annotations
import numpy as np

DT_EARLY, DT_OPTIMAL, DT_LATE = -12, -6, 3
MAX_U_TP, MIN_U_FN, U_FP, U_TN = 1.0, -2.0, -0.05, 0.0


def sinirlar(pid: np.ndarray) -> np.ndarray:
    """pid (satır başına hasta no; ardışık bloklar) -> hasta başlangıç indeksleri + son (len(pid))."""
    pid = np.asarray(pid)
    bas = np.flatnonzero(np.r_[True, pid[1:] != pid[:-1]])
    return np.r_[bas, len(pid)]


def _fayda(labels: np.ndarray, pred: np.ndarray) -> float:
    """Resmî compute_prediction_utility ile aynı (tek hasta)."""
    n = len(labels)
    septik = bool(labels.any())
    t_s = int(np.argmax(labels)) - DT_OPTIMAL if septik else np.inf
    m1 = MAX_U_TP / (DT_OPTIMAL - DT_EARLY); b1 = -m1 * DT_EARLY
    m2 = -MAX_U_TP / (DT_LATE - DT_OPTIMAL); b2 = -m2 * DT_LATE
    m3 = MIN_U_FN / (DT_LATE - DT_OPTIMAL); b3 = -m3 * DT_OPTIMAL
    u = 0.0
    for t in range(n):
        if t > t_s + DT_LATE:
            continue
        if septik and pred[t]:
            if t <= t_s + DT_OPTIMAL: u += max(m1 * (t - t_s) + b1, U_FP)
            else: u += m2 * (t - t_s) + b2
        elif (not septik) and pred[t]:
            u += U_FP
        elif septik and not pred[t]:
            if t > t_s + DT_OPTIMAL: u += m3 * (t - t_s) + b3
        else:
            u += U_TN
    return u


def hasta_faydalari(y: np.ndarray, alarm: np.ndarray, pid: np.ndarray):
    """Hasta başına (gözlenen, en iyi, hareketsiz) fayda. Normalize skor = Σgözlenen−Σhareketsiz / Σen_iyi−Σhareketsiz."""
    s = sinirlar(pid); k = len(s) - 1
    obs, best, ina = np.zeros(k), np.zeros(k), np.zeros(k)
    for i in range(k):
        lab = y[s[i]:s[i + 1]].astype(bool); a = alarm[s[i]:s[i + 1]].astype(bool); n = len(lab)
        b = np.zeros(n, bool)
        if lab.any():
            t_s = int(np.argmax(lab)) - DT_OPTIMAL
            b[max(0, t_s + DT_EARLY): min(t_s + DT_LATE + 1, n)] = True
        obs[i], best[i], ina[i] = _fayda(lab, a), _fayda(lab, b), _fayda(lab, np.zeros(n, bool))
    return obs, best, ina


def normalize_fayda(obs, best, ina, w=None) -> float:
    w = np.ones(len(obs)) if w is None else w
    pay = (w * (best - ina)).sum()
    return float((w * (obs - ina)).sum() / pay) if pay > 0 else float("nan")


def hasta_ozeti(y: np.ndarray, alarm: np.ndarray, pid: np.ndarray, pencere: float | None = None):
    """Hasta düzeyinde tablo: septik mi, t_sepsis, ilk alarm saati, alarm sayısı, saat sayısı.
    Yakalandı: ilk alarm ≤ t_sepsis + 3 (yarışmanın 'geç' sınırı). Erken uyarı süresi = t_sepsis − ilk alarm (saat, pozitif = önce).
    pencere=None: yatışın herhangi bir saatindeki alarm sayılır (çok erken, sepsisle ilgisiz alarmlar da 'erken uyarı' olur).
    pencere=W: septik hastada yalnızca [t_sepsis − W, t_sepsis + 3] aralığındaki alarmlar sayılır (W=12: yarışmanın fayda penceresi)."""
    s = sinirlar(pid); k = len(s) - 1
    septik = np.zeros(k, bool); t_s = np.full(k, np.nan); ilk = np.full(k, np.nan); n_al = np.zeros(k, int); n_h = np.diff(s)
    for i in range(k):
        lab = y[s[i]:s[i + 1]].astype(bool); a = np.flatnonzero(alarm[s[i]:s[i + 1]])
        n_al[i] = len(a)
        if lab.any():
            septik[i] = True; t_s[i] = int(np.argmax(lab)) - DT_OPTIMAL
            if pencere is not None:
                a = a[(a >= t_s[i] - pencere) & (a <= t_s[i] + DT_LATE)]
        if len(a): ilk[i] = a[0]
    yakalandi = septik & np.isfinite(ilk) & (ilk <= t_s + DT_LATE)
    erken = np.where(yakalandi, t_s - ilk, np.nan)
    return dict(septik=septik, t_sepsis=t_s, ilk_alarm=ilk, alarm_sayisi=n_al, saat=n_h, yakalandi=yakalandi, erken_uyari=erken)


def hasta_metrikleri(oz: dict, w=None) -> dict:
    """Hasta düzeyinde duyarlılık, özgüllük (hiç alarm almayan sepsissiz hasta oranı), erken uyarı süresi (medyan, ÇAA),
    sepsissiz hastalarda 24 saat başına yanlış alarm. w: bootstrap hasta ağırlıkları."""
    k = len(oz["septik"]); w = np.ones(k) if w is None else w
    sp, ns = oz["septik"], ~oz["septik"]
    duy = (w * oz["yakalandi"])[sp].sum() / max(w[sp].sum(), 1e-12)
    ozg = (w * (oz["alarm_sayisi"] == 0))[ns].sum() / max(w[ns].sum(), 1e-12)
    yag = (w * oz["alarm_sayisi"])[ns].sum() / max((w * oz["saat"])[ns].sum(), 1e-12) * 24
    e = oz["erken_uyari"]; m = np.isfinite(e)
    if m.any():
        tekrar = np.repeat(e[m], np.round(w[m]).astype(int))
        med, q1, q3 = (np.percentile(tekrar, [50, 25, 75]) if len(tekrar) else (np.nan,) * 3)
    else:
        med = q1 = q3 = np.nan
    return dict(hasta_duyarlilik=float(duy), hasta_ozgulluk=float(ozg), yanlis_alarm_24s=float(yag),
                erken_uyari_medyan=float(med), erken_uyari_q1=float(q1), erken_uyari_q3=float(q3))


# --- ağırlıklı (bootstrap) AUROC / AUPRC: sıralama bir kez yapılır, her tekrar O(n) ---
def sirala(p: np.ndarray) -> np.ndarray:
    return np.argsort(-p, kind="mergesort")


def grup_sinirlari(p_s: np.ndarray) -> np.ndarray:
    """Azalan sıradaki skorlarda eşit-skor gruplarının son indeksleri (eşitlikler sklearn gibi tek eşik sayılır)."""
    return np.r_[np.flatnonzero(np.diff(p_s) != 0), len(p_s) - 1]


def agirlikli_auc(y_s: np.ndarray, w_s: np.ndarray, son: np.ndarray | None = None):
    """y_s, w_s: skor azalan sırada etiket ve satır ağırlığı; son: grup_sinirlari(p_s) (None = eşitlik yok).
    (AUROC, AUPRC); ağırlıklar 1 iken sklearn roc_auc_score / average_precision_score ile aynı sonucu verir."""
    if son is None:
        son = np.arange(len(y_s))
    tp = np.cumsum(w_s * y_s)[son]; fp = np.cumsum(w_s * (1 - y_s))[son]
    P, N = tp[-1], fp[-1]
    if P <= 0 or N <= 0:
        return float("nan"), float("nan")
    dtp = np.diff(np.r_[0.0, tp]); dfp = np.diff(np.r_[0.0, fp])
    prec = tp / np.maximum(tp + fp, 1e-12)
    auprc = float((prec * dtp).sum() / P)
    auroc = float((dtp * ((N - fp) + 0.5 * dfp)).sum() / (P * N))     # daha düşük skorlu negatifler + eşitlerin yarısı
    return auroc, auprc


def bootstrap_agirliklari(n_hasta: int, B: int, tohum: int = 0) -> np.ndarray:
    """(B, n_hasta) hasta tekrar sayıları (yerine koyarak örnekleme)."""
    r = np.random.default_rng(tohum)
    return np.stack([np.bincount(r.integers(0, n_hasta, n_hasta), minlength=n_hasta) for _ in range(B)]).astype(np.float64)
