import torch
from sepsis.models.dikkat import Dikkat


def _m():
    torch.manual_seed(0); m = Dikkat(5, d=16, bas=4).eval()
    for k in m.katmanlar: k.a1.data.fill_(1.0); k.a2.data.fill_(1.0)
    return m


def test_gelecege_bakmaz():
    m = _m(); x = torch.randn(2, 20, 5); y = x.clone(); y[:, 12:] += 5; u = torch.tensor([20, 20])
    assert torch.allclose(m(x, u)[:, :12], m(y, u)[:, :12], atol=1e-5) and not torch.allclose(m(x, u)[:, 12:], m(y, u)[:, 12:])


def test_dolgu_etkilemez():
    m = _m(); x = torch.randn(1, 8, 5); d = torch.cat([x, torch.randn(1, 6, 5)], 1)
    assert torch.allclose(m(x, torch.tensor([8])), m(d, torch.tensor([8]))[:, :8], atol=1e-5)
