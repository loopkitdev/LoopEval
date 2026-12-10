"""Fit the earned rungs' parameters per person from the field, on days before the scored window.

Net disturbance per step: N = ice - ISF_tdd * (manual-bolus insulin absorbed in the step) / dt, i.e. ice's
ICE with the person's own manual boluses folded in as part of the disturbance. Clean steps only.
Writes params.json {alias: {mu, sd, phi, q[101], series, and the same with _g for gross ICE}} and net/<alias>.parquet (t1, n) for rung R.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from loopeval_analysis.ice_gen.extract import MODELS, RAPID_ACTING_ADULT
from loopeval_analysis.iob import percent_effect_remaining

ROOT = Path(os.path.expanduser(os.environ.get("ICE_ROOT", "~/.loop-eval/ice_v32")))


def act_kernel(model, step_min=5):
    n = int(np.ceil(model.effect_duration_min / step_min)) + 2
    rem = percent_effect_remaining(np.arange(n) * step_min, model)
    return -np.diff(rem)                       # fraction absorbed in each 5-min step after the dose


def net_series(alias):
    P = pd.read_csv(ROOT / "persons.csv").set_index("alias")
    isf = float(P.isf_tdd[alias])
    st = pd.read_parquet(ROOT / "steps" / f"{alias}.parquet",
                         columns=["t1", "dt", "ice", "clean", "bolus_manual_u"])
    model = MODELS.get(P.insulin_type[alias], RAPID_ACTING_ADULT)
    t0 = st.t1.min().floor("5min")
    slot = np.rint((st.t1 - t0) / pd.Timedelta(minutes=5)).astype(int).to_numpy()
    n = slot.max() + 1
    man = np.zeros(n); np.add.at(man, slot, st.bolus_manual_u.fillna(0).to_numpy())
    absb = np.convolve(man, act_kernel(model))[:n]          # U absorbed per 5-min slot from manual boluses
    st["n"] = st.ice - isf * absb[slot] / (st.dt / 60)
    st.loc[~st.clean, ["n", "ice"]] = np.nan
    return st[["t1", "n", "ice"]]


KER_STEPS = 48                                   # 4 h of 5-min steps after an event


def event_kernels(alias, cut, mu):
    """Mean gross ICE (minus the person's mean) in the 4 h after each observed action, before the window.
    entry: a carb entry (at the step it became visible); corr: a manual bolus with no entry within 30 min.
    Returns kernels (mg/dL/h, per 5-min step) and grams/units-normalized versions are left for later rungs."""
    st = pd.read_parquet(ROOT / "steps" / f"{alias}.parquet", columns=["t1", "ice", "clean", "carbs_g", "bolus_manual_u"])
    st = st[st.t1 < cut - pd.Timedelta(days=1)]
    g = st.set_index("t1").resample("5min").agg({"ice": "mean", "carbs_g": "sum", "bolus_manual_u": "sum"})
    clean = st.set_index("t1").clean.resample("5min").min().fillna(False).astype(bool)
    ice = np.where(clean.reindex(g.index).to_numpy(), g.ice.to_numpy(), np.nan) - mu
    ent = g.carbs_g.to_numpy() > 0
    near = np.convolve(ent.astype(float), np.ones(13), "same") > 0          # +-30 min
    cor = (g.bolus_manual_u.to_numpy() > 0) & ~near
    out = {}
    for name, ev in (("entry", ent), ("corr", cor)):
        idx = np.flatnonzero(ev)
        idx = idx[idx + KER_STEPS < len(ice)]
        if len(idx) < 5:
            out[name] = [0.0] * KER_STEPS; out[f"n_{name}"] = int(len(idx)); continue
        W = np.stack([ice[i:i + KER_STEPS] for i in idx])
        out[name] = np.nan_to_num(np.nanmean(W, 0)).tolist(); out[f"n_{name}"] = int(len(idx))
    # the low response: mean ICE in the 2 h after each downward crossing of 70 (field CGM, clean)
    bg = pd.read_parquet(ROOT / "steps" / f"{alias}.parquet", columns=["t1", "bg1"]).set_index("t1").bg1
    bg = bg[bg.index < cut - pd.Timedelta(days=1)].resample("5min").mean().reindex(g.index).to_numpy()
    down = np.flatnonzero((bg[1:] < 70) & (bg[:-1] >= 70)) + 1
    keep, last = [], -10**9
    for i in down:                                   # one response per episode: 30 min refractory
        if i - last >= 6 and i + 24 < len(ice):
            keep.append(i); last = i
    if len(keep) >= 3:
        # from the step AFTER the crossing: the crossing step holds the fall itself, not the response
        out["low"] = np.nan_to_num(np.nanmean(np.stack([ice[i + 1:i + 25] for i in keep]), 0)).tolist()
    else:
        out["low"] = [0.0] * 24
    out["n_low"] = len(keep)
    # the kernels' average contribution per step, to take out of the baseline so the mean isn't counted twice
    out["low_mean"] = float(out["n_low"] * np.sum(out["low"]) / max(np.isfinite(ice).sum(), 1))
    # residual after the kernels, at their real events: AR(1) fitted on 15-min means (sensor-scale noise averaged out)
    pl = np.zeros(len(ice) + 48)
    for ev, k in ((ent, out["entry"]), (cor, out["corr"])):
        for i in np.flatnonzero(ev):
            pl[i:i + len(k)] += k
    for i in keep:
        pl[i + 1:i + 1 + len(out["low"])] += out["low"]
    r = ice - pl[:len(ice)]
    r = r - np.nanmean(r)
    r15 = pd.Series(r).groupby(np.arange(len(r)) // 3).mean().to_numpy()
    a, b = r15[:-1], r15[1:]
    ok = np.isfinite(a) & np.isfinite(b)
    phi15 = float(np.clip(np.corrcoef(a[ok], b[ok])[0, 1], 0, 0.99))
    out["res_phi5"] = phi15 ** (1 / 3); out["res_sd"] = float(np.nanstd(r15)); out["res_sd5"] = float(np.nanstd(r))
    out["pulse_mean"] = float((out["n_entry"] * np.sum(out["entry"]) + out["n_corr"] * np.sum(out["corr"]))
                              / max(np.isfinite(ice).sum(), 1))
    return out


def fit(alias, cut, out_dir):
    s = net_series(alias)
    out_dir = Path(out_dir); (out_dir / "net").mkdir(parents=True, exist_ok=True)
    path = out_dir / "net" / f"{alias}.parquet"
    s.to_parquet(path, index=False)
    tr = s[s.t1 < cut - pd.Timedelta(days=1)]
    out = dict(series=str(path))
    for col, suf in (("n", ""), ("ice", "_g")):      # net disturbance, and gross ICE (behavior as observed input)
        x = tr[col].dropna().to_numpy()
        g = tr.set_index("t1")[col].resample("5min").mean().to_numpy()
        a, b = g[:-1], g[1:]
        ok = np.isfinite(a) & np.isfinite(b)
        out.update({f"mu{suf}": float(x.mean()), f"sd{suf}": float(x.std()),
                    f"phi{suf}": float(np.corrcoef(a[ok], b[ok])[0, 1]),
                    f"q{suf}": np.percentile(x, np.linspace(0, 100, 101)).tolist(), f"n_fit{suf}": int(len(x))})
    out["kern"] = event_kernels(alias, cut, out["mu_g"])
    return out
