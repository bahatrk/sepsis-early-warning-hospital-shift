import importlib.util, pathlib
import pandas as pd
sp = importlib.util.spec_from_file_location("b19", pathlib.Path(__file__).parents[1] / "scripts/19_eicu_bolme.py")
b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b)


def test_bolme_tekrarlanabilir_ve_tam():
    s = pd.Series(range(53), index=range(100, 153)); g = b.bol(s)
    assert g == b.bol(s.sample(frac=1, random_state=1)) and len(g) == 53
    n = pd.Series(g).value_counts(); assert 26 <= n["egitim"] <= 32 and n["dogrulama"] >= 7 and n["test"] >= 14


def test_uyarlama_orani():
    assert 0.27 < sum(b.uyarlama_mi(f"002-{i}") for i in range(5000)) / 5000 < 0.33
