import importlib.util, pathlib
import numpy as np
sp = importlib.util.spec_from_file_location("b26", pathlib.Path(__file__).parents[1] / "scripts/26_ek_analizler.py"); b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b)


def test_susturma():
    al = np.array([1, 1, 1, 1, 1, 0, 1, 1, 1], bool); pid = np.array([0] * 7 + [1] * 2)
    assert b.sustur(al, pid, 0).tolist() == al.tolist()
    assert b.sustur(al, pid, 3).astype(int).tolist() == [1, 0, 0, 0, 1, 0, 0, 1, 0]
