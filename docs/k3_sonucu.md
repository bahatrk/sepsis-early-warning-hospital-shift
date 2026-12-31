# K3 ve parmak izi denetimi (Ek 11 sonucu)

38 eğitim ve doğrulama hastanesi, 26.375 yatış; hastane gruplu 5 katlı çapraz doğrulama, 2 bölme. 15 test hastanesi okunmadı.

| Kol | Tek saatten hastaneyi bilme | Eğitim AUROC | Dış hastane AUROC | Birleşik AUROC | Yakalama (24 saatte 1 yanlış alarm) |
|---|---|---|---|---|---|
| K0 | %30,3 | 0,7820 | 0,7322 | 0,7362 | 0,4283 |
| K1 | – | 0,7763 | 0,7272 | 0,7326 | 0,4021 |
| K2 | %97,4 | 0,7956 | 0,7356 | 0,7353 | 0,4774 |
| K3 | %6,0 | 0,7859 | 0,7341 | 0,7384 | 0,4487 |

| Karşılaştırma | AUROC farkı | Yakalama farkı |
|---|---|---|
| **K3 − K0 (birincil)** | +0,0022 [−0,0023; +0,0056] | +0,0204 [+0,0045; +0,0359] |
| K3 − K2 | +0,0031 [−0,0085; +0,0090] | −0,0287 [−0,0477; −0,0068] |
| K3 − K1 | +0,0058 [+0,0010; +0,0118] | +0,0466 [+0,0336; +0,0567] |
| K2 − K0 | −0,0009 [−0,0060; +0,0107] | +0,0491 [+0,0236; +0,0745] |
| K0 − K1 | +0,0037 [−0,0003; +0,0106] | +0,0261 [+0,0065; +0,0420] |

**Karar (Ek 11 kuralı):** Birincil aralık sıfırı içeriyor; K3 bırakıldı, MIMIC-IV'te sınanmayacak ve başka düzeltme denenmeyecek.

**Parmak izi.** Ek 11'in "Düzeltme" notundaki %19,6 değeri geçersizdir: o koşuda çok sınıflı LightGBM sayısal olarak bozulmuştu (öğrenme hızı 0,15; yapay veride log kayıp 22, 0,05'te 0,04). Kesin hesapla K2 sütunları hastaneyi yapay veride %100 belirler; gerçek veride kararlı koşu %97,4 verdi. K2 hastane kimliğini taşır. Ancak kimliği silen K3 de K0'ı AUROC'ta geçemediğinden, K2'nin üstün çıkmaması yalnızca bu kusurla açıklanamaz. Betikte öğrenme hızı 0,05'e indirildi.
