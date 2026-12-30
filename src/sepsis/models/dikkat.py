"""Rakip yöntem 2: öz-dikkat modeli (Moor vd., 2023). Mimari yazarların açık kodundan uyarlandı (BorgwardtLab/multicenter-sepsis,
src/torch/models/attention_model.py): konum kodlaması, doğrusal gömme, ReZero bağlantılı 2 dikkat katmanı, ileri besleme = 4 x d_model, nedensel maske."""
import math
import torch, torch.nn as nn


class Katman(nn.Module):
    def __init__(self, d, bas, dropout):
        super().__init__()
        self.dikkat = nn.MultiheadAttention(d, bas, dropout=dropout, batch_first=True)
        self.ff = nn.Sequential(nn.Linear(d, 4 * d), nn.ReLU(), nn.Dropout(dropout), nn.Linear(4 * d, d))
        self.a1, self.a2, self.drop = nn.Parameter(torch.zeros(1)), nn.Parameter(torch.zeros(1)), nn.Dropout(dropout)

    def forward(self, x, gelecek, dolgu):
        x = x + self.a1 * self.drop(self.dikkat(x, x, x, attn_mask=gelecek, key_padding_mask=dolgu, need_weights=False)[0])
        return x + self.a2 * self.drop(self.ff(x))


class Dikkat(nn.Module):
    def __init__(self, n_in, d=128, katman=2, bas=8, dropout=0.3, konum=16):
        super().__init__()
        self.konum = konum; self.giris = nn.Linear(n_in + konum, d)
        self.katmanlar = nn.ModuleList([Katman(d, bas, dropout) for _ in range(katman)]); self.cikis = nn.Linear(d, 1)

    def forward(self, x, uz):
        """x: (B, T, n_in), uz: (B,) gerçek uzunluk -> (B, T) logit; saat t yalnızca <= t saatlerini görür"""
        T = x.shape[1]; t = torch.arange(T, device=x.device, dtype=x.dtype)[:, None]
        f = torch.exp(torch.arange(0, self.konum, 2, device=x.device, dtype=x.dtype) * (-math.log(500.0) / self.konum))
        p = torch.cat([torch.sin(t * f), torch.cos(t * f)], 1).expand(len(x), -1, -1)
        h = self.giris(torch.cat([x, p], -1))
        gelecek = torch.triu(torch.ones(T, T, dtype=torch.bool, device=x.device), 1); dolgu = torch.arange(T, device=x.device)[None] >= uz[:, None]
        for k in self.katmanlar: h = k(h, gelecek, dolgu)
        return self.cikis(h).squeeze(-1)
