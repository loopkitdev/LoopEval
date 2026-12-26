#!/usr/bin/env python3
"""Is the yardstick's strategy split made by its basal rule? (TIDEPOOL-377)

The yardstick shrinks each person's own fasting slope toward a basal rule fed by the MEASURED
fasting insulin rate: the median insulin absorbed per hour in quiet hours, all insulin
included (scheduled basal, temp basals and automatic boluses alike). Yardstick / scheduled
ISF has a median of 0.88 for automatic-bolus users and 1.20 for temp-basal users. If that
came from how the measured rate reads a dosing strategy, feeding the rule the SCHEDULED basal
rate over the same quiet hours would close it.

Four estimates per person, same parameters, same quiet hours:
  published   prior from the measured fasting rate, shrunk with the person's own slope
  sched       prior from scheduled basal instead, same shrinkage
  prior_meas / prior_sched   the two priors alone (weight on own slope 0)
  own         the person's own slope alone (weight 1), which uses no basal rate at all

Prints the strategy split of log(estimate / scheduled ISF) for each, overall and within
TIR quartiles. Writes ice/isf_sched_basal_check.csv.
Run:  nice -n 10 python3 isf_sched_basal_check.py
"""
from __future__ import annotations
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as S  # noqa
import isf_yardstick as Y  # noqa

P = Y.PARAMS


def one(alias: str) -> dict:
    from ice_first import _quiet_mask
    from ice_raw import excluded_on_grid
    from isf_shrink import fit
    p = S.load(alias)
    p = p[p["bg"].notna() | p["v"].notna()]
    q = _quiet_mask(p) & ~excluded_on_grid(alias, p.index)
    u = p["ia_abs"].to_numpy() / p["isf"].to_numpy() * Y.H
    m = q & np.isfinite(u)
    r = {"alias": alias, "blocks": 0}
    if m.sum() < 12:
        return r
    fb = float(np.median(u[m]))
    sb = float(np.nanmedian(p["basal_sched"].to_numpy()[m]))
    c, se, n = fit(p, q, np.ones(len(p), bool))
    use = n >= P["min_blocks"] and np.isfinite(c) and c > 0 and np.isfinite(se)
    w = 0.0
    if use:
        se *= P["se_calibration"]
        w = P["tau_log"] ** 2 / (P["tau_log"] ** 2 + se ** 2)
    L = P["level_factor"]

    def est(rate, weight):
        prior = np.log(Y.basal_rule(rate) / L)
        return float(np.exp(prior + weight * (np.log(c) - prior) if use else prior) * L)
    r.update(blocks=int(n), weight_own=w, fb_uhr=fb, sched_uhr=sb,
             isf_sched=float(np.nanmedian(p["isf"].to_numpy()[m])),
             published=est(fb, w), sched=est(sb, w), prior_meas=est(fb, 0.0), prior_sched=est(sb, 0.0),
             own=float(c * L) if use else np.nan)
    return r


def split(d: pd.DataFrame, col: str) -> str:
    x = np.log(d[col] / d.isf_sched)
    b, t = x[d.strategy == "bolus"].dropna(), x[d.strategy == "temp"].dropna()
    return f"{np.exp(b.median()):.3f} (n {len(b):3d}) / {np.exp(t.median()):.3f} (n {len(t):3d})  gap {np.exp(t.median() - b.median()):.3f}x"


def main() -> int:
    co = S.cohort()
    S.datasets()
    with Pool(8) as pl:
        d = pd.DataFrame(pl.map(one, list(co.alias)))
    d = d.merge(co[["alias", "strategy", "tir", "pump"]], on="alias")
    d.to_csv(S.OUT / "ice" / "isf_sched_basal_check.csv", index=False)
    d = d[d.blocks > 0].copy()
    ref = pd.read_csv(S.OUT / "ice" / "isf_estimate.csv").set_index("alias").isf_est
    k = np.log(d.set_index("alias").published / ref).dropna().abs()
    print(f"{len(d)} people | control: 'published' against isf_estimate.csv, median |log diff| {k.median():.4f}, max {k.max():.4f}")
    print(f"strategy values: {d.strategy.value_counts().to_dict()}")
    rr = np.log(d.fb_uhr / d.sched_uhr)
    for s_ in ("bolus", "temp"):
        x = rr[d.strategy == s_]
        print(f"measured fasting rate / scheduled basal, {s_}: median {np.exp(x.median()):.3f}, p10-p90 {np.exp(x.quantile(.1)):.2f}-{np.exp(x.quantile(.9)):.2f}")
    print(f"weight on own slope: median {d.weight_own.median():.2f}; bolus {d.weight_own[d.strategy == 'bolus'].median():.2f}, temp {d.weight_own[d.strategy == 'temp'].median():.2f}")
    d["q"] = pd.qcut(d.tir, 4, labels=["Q1", "Q2", "Q3", "Q4"])
    print("\nmedian estimate / scheduled ISF, bolus / temp")
    for col in ("published", "sched", "prior_meas", "prior_sched", "own"):
        print(f"{col:12s} all  {split(d, col)}")
        for qq, x in d.groupby("q", observed=True):
            print(f"{'':12s} {qq}   {split(x, col)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
