"""Classifier two-sample test on day windows, and the gap ratio against natural variation.

c2st(a, b): a, b = day-window tables (battery.day_windows) with a `person` column. A gradient-boosted
classifier tries to tell a from b; cross-validation is grouped by person, so it must find a difference
that generalizes across people. Returns the out-of-fold AUC and, per statistic, the drop in AUC when
that statistic is permuted (the statistic's share of what gives the model away).

gap_ratio(model, held, early): per statistic, median over people of |model - held| divided by the
median of |early - held|, where early and held are two of the person's own real periods. 1.0 means the
model is as close to the person's held-out period as the person's own other period is.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _xy(a, b, feats):
    X = pd.concat([a[feats], b[feats]], ignore_index=True).to_numpy(float)
    y = np.r_[np.zeros(len(a)), np.ones(len(b))]
    g = np.r_[a["person"].to_numpy(), b["person"].to_numpy()]
    return X, y, g


def c2st(a: pd.DataFrame, b: pd.DataFrame, feats=None, folds=5, seed=0, permute=True):
    from sklearn.ensemble import HistGradientBoostingClassifier   # only the scorer needs sklearn
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import GroupKFold
    feats = feats or [c for c in a.columns if c not in ("person", "local_day") and c in b.columns]
    X, y, g = _xy(a, b, feats)
    oof = np.zeros(len(y))
    rng = np.random.default_rng(seed)
    drops = {f: [] for f in feats}
    for tr, te in GroupKFold(folds).split(X, y, g):
        m = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                           random_state=seed).fit(X[tr], y[tr])
        oof[te] = m.predict_proba(X[te])[:, 1]
        if permute:
            base = roc_auc_score(y[te], oof[te])
            for j, f in enumerate(feats):
                Xp = X[te].copy()
                Xp[:, j] = rng.permutation(Xp[:, j])
                drops[f].append(base - roc_auc_score(y[te], m.predict_proba(Xp)[:, 1]))
    auc = roc_auc_score(y, oof)
    imp = pd.Series({f: np.mean(v) for f, v in drops.items()}).sort_values(ascending=False) if permute else None
    return auc, imp


def gap_ratio(model: pd.DataFrame, held: pd.DataFrame, early: pd.DataFrame) -> pd.DataFrame:
    """Each frame: index = person, columns = statistics (battery.period_stats)."""
    p = model.index.intersection(held.index).intersection(early.index)
    cols = [c for c in model.columns if c in held.columns and c in early.columns and c != "days"]
    dm = (model.loc[p, cols] - held.loc[p, cols]).abs()
    dn = (early.loc[p, cols] - held.loc[p, cols]).abs()
    return pd.DataFrame({"gap_model": dm.median(), "gap_natural": dn.median(),
                         "ratio": dm.median() / dn.median(),
                         "share_within": (dm <= dn).mean()})        # 0.5 for a model as good as another real period


def stat_auc(a: pd.DataFrame, b: pd.DataFrame, feats=None, min_days=5) -> pd.DataFrame:
    """Per statistic: how well that statistic alone separates a from b WITHIN each person
    (Mann-Whitney AUC on the person's day windows), averaged over people as |AUC - 0.5|.
    Redundant statistics each keep their own score, unlike permutation importance."""
    from scipy.stats import mannwhitneyu
    feats = feats or [c for c in a.columns if c not in ("person", "local_day") and c in b.columns]
    rows = {}
    for f in feats:
        d = []
        for p, x in a.groupby("person"):
            y = b.loc[b["person"] == p, f].dropna()
            x = x[f].dropna()
            if len(x) >= min_days and len(y) >= min_days:
                u = mannwhitneyu(x, y).statistic
                d.append(u / (len(x) * len(y)))
        d = np.array(d)
        rows[f] = {"auc_dev": np.mean(np.abs(d - 0.5)) if len(d) else np.nan,
                   "auc_mean": np.mean(d) if len(d) else np.nan, "people": len(d)}
    return pd.DataFrame(rows).T.sort_values("auc_dev", ascending=False)
