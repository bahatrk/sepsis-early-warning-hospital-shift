import numpy as np, lightgbm as lgb
from sepsis.models.gbm import train_gbm_erken


def test_adim_adim_ve_secim():
    r = np.random.default_rng(0); X = r.normal(size=(6000, 5)).astype(np.float32); y = (X[:, 0] + r.normal(size=6000) > 1).astype(int)
    cfg = dict(lr=.05, num_leaves=4, max_depth=3, min_child_samples=50, feature_fraction=.5, bagging_fraction=.5, lambda_l2=10.0, threads=1)
    b, h = train_gbm_erken(X[:4000], y[:4000], X[4000:], y[4000:], cfg, 0, max_tur=100, sabir=3)
    assert b.best_it == max(h, key=lambda t: t["dog_auprc"])["tur"]
    p = dict(objective="binary", learning_rate=.05, num_leaves=4, max_depth=3, min_child_samples=50, feature_fraction=.5, bagging_fraction=.5, bagging_freq=1,
             lambda_l2=10.0, max_bin=63, seed=0, n_jobs=1, verbose=-1, deterministic=True, force_row_wise=True)
    t = lgb.train(p, lgb.Dataset(X[:4000], label=y[:4000]), num_boost_round=h[-1]["tur"])
    assert np.allclose(t.predict(X), b.predict(X, num_iteration=h[-1]["tur"]))
    from sklearn.metrics import average_precision_score
    assert abs(average_precision_score(y[4000:], b.predict(X[4000:], num_iteration=b.best_it)) - max(x["dog_auprc"] for x in h)) < 1e-9
