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
from scipy.special import erfinv

from loopeval_analysis.ice_gen.extract import MODELS, RAPID_ACTING_ADULT
from loopeval_analysis.iob import percent_effect_remaining

ROOT = Path(os.path.expanduser(os.environ.get("ICE_ROOT", "~/.loop-eval/ice_v32")))


def act_kernel(model, step_min=5):
    n = int(np.ceil(model.effect_duration_min / step_min)) + 2
    rem = percent_effect_remaining(np.arange(n) * step_min, model)
    return -np.diff(rem)                       # fraction absorbed in each 5-min step after the dose


def ice_c(st, c):
    """ICE with the body's sensitivity c x ISF_tdd: glucose velocity + c x the insulin term (c = 1 is ice's ICE)."""
    return st.v + c * st.ia


def net_series(alias, c=1.0):
    P = pd.read_csv(ROOT / "persons.csv").set_index("alias")
    isf = float(P.isf_tdd[alias])
    st = pd.read_parquet(ROOT / "steps" / f"{alias}.parquet",
                         columns=["t1", "dt", "v", "ia", "clean", "bolus_manual_u"])
    st["ice"] = ice_c(st, c)
    model = MODELS.get(P.insulin_type[alias], RAPID_ACTING_ADULT)
    t0 = st.t1.min().floor("5min")
    slot = np.rint((st.t1 - t0) / pd.Timedelta(minutes=5)).astype(int).to_numpy()
    n = slot.max() + 1
    man = np.zeros(n); np.add.at(man, slot, st.bolus_manual_u.fillna(0).to_numpy())
    absb = np.convolve(man, act_kernel(model))[:n]          # U absorbed per 5-min slot from manual boluses
    st["n"] = st.ice - c * isf * absb[slot] / (st.dt / 60)
    st.loc[~st.clean, ["n", "ice"]] = np.nan
    return st[["t1", "n", "ice"]]


GE_GRID = (0.1, 0.2, 0.3, 0.4, 0.6, 0.8)                  # glucose-feedback strengths fitted (per h)
KER_STEPS = 48                                   # 4 h of 5-min steps after an event


def event_kernels(alias, cut, mu, c=1.0):
    """Mean gross ICE (minus the person's mean) in the 4 h after each observed action, before the window.
    entry: a carb entry (at the step it became visible); corr: a manual bolus with no entry within 30 min.
    Returns kernels (mg/dL/h, per 5-min step) and grams/units-normalized versions are left for later rungs."""
    st = pd.read_parquet(ROOT / "steps" / f"{alias}.parquet", columns=["t1", "v", "ia", "clean", "carbs_g", "bolus_manual_u"])
    st["ice"] = ice_c(st, c)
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
    out.update(unannounced(ice - pl[:len(ice)], g.index))
    # glucose-level feedback (glucose effectiveness): N gets -ge x (BG - the person's mean BG); the exogenous
    # residual is then r + ge x (BG - ref), its AR(1) refitted per ge (chosen in closed loop, not by regression)
    ref = float(np.nanmean(bg)); out["bg_ref"] = ref
    for ge in GE_GRID:
        x = r + ge * (bg - ref)
        x15 = pd.Series(x - np.nanmean(x)).groupby(np.arange(len(x)) // 3).mean().to_numpy()
        u, v = x15[:-1], x15[1:]
        ok2 = np.isfinite(u) & np.isfinite(v)
        out[f"res_k{round(ge * 100)}"] = [float(np.clip(np.corrcoef(u[ok2], v[ok2])[0, 1], 0, 0.99)) ** (1 / 3),
                                         float(np.nanstd(x15))]
    out["pulse_mean"] = float((out["n_entry"] * np.sum(out["entry"]) + out["n_corr"] * np.sum(out["corr"]))
                              / max(np.isfinite(ice).sum(), 1))
    return out


def fit(alias, cut, out_dir, c=1.0):
    s = net_series(alias, c)
    out_dir = Path(out_dir); (out_dir / "net").mkdir(parents=True, exist_ok=True)
    path = out_dir / "net" / (f"{alias}.parquet" if c == 1.0 else f"{alias}_c{round(c * 100)}.parquet")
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
    out["kern"] = event_kernels(alias, cut, out["mu_g"], c)
    out["c"] = c
    return out


UP_STEPS = 36                                    # 3 h template for an unannounced rise
GATE_MGDL = 15.0                                 # smallest pulse kept (area, mg/dL)


def day_level(r, idx, seed=0):
    """A random level per day: the spread of the residual's daily means beyond what within-day variation alone gives
    (2-hour blocks shuffled across days keep the within-day structure and lose the day), and its day-to-day AR(1)."""
    s = pd.Series(r - np.nanmean(r), index=idx)
    day = s.index.floor("D")
    g = s.groupby(day); dm = g.mean()[g.count() >= 144]            # days with at least half their readings
    if len(dm) < 7:
        return {"day_sd": 0.0, "day_phi": 0.0}
    blk = (np.arange(len(s)) // 24)                                  # 2 h blocks
    rng = np.random.default_rng(seed); sims = []
    for _ in range(20):
        u = np.unique(blk); perm = dict(zip(u, rng.permutation(u)))
        sh = s.groupby(blk).transform(lambda x: x).to_numpy()
        order = np.argsort([perm[b] for b in blk], kind="stable")
        x = pd.Series(sh[order], index=s.index).groupby(day).mean()
        sims.append(float(x[dm.index].var()))
    excess = max(float(dm.var()) - float(np.mean(sims)), 0.0)
    a, b = dm.to_numpy()[:-1], dm.to_numpy()[1:]
    consec = np.diff(dm.index.to_numpy()).astype("timedelta64[h]").astype(int) == 24
    phi = float(np.clip(np.corrcoef(a[consec], b[consec])[0, 1], 0, 0.95)) if consec.sum() >= 5 else 0.0
    return {"day_sd": float(np.sqrt(excess)), "day_phi": phi}


def unannounced(r, idx):
    """One-signed rises left in the ICE after the event and low kernels (ice's episode rule, on the residual).
    r: residual (ICE - mu - kernels) on the 5-min grid; idx: its DatetimeIndex (UTC).
    Pulses: 30-min centred excess over the residual's median, runs merged across <30-min dips, area >= gate.
    Returns the pulse rate per clean hour, the empirical areas (mg/dL), a unit-area 3 h shape from onset,
    the pulses' mean contribution per step, and the AR(1) of the remainder (pulses taken out), on 15-min means."""
    s = pd.Series(r, index=idx)
    base = float(np.nanmedian(r))
    ex = (s - base).rolling(7, center=True, min_periods=4).mean()
    pos = (ex > 0).to_numpy() & ex.notna().to_numpy()
    edges = np.flatnonzero(np.diff(np.r_[0, pos.astype(int), 0]))
    runs = []
    for a, b in zip(edges[::2], edges[1::2]):
        if runs and a - runs[-1][1] < 6:
            runs[-1][1] = b
        else:
            runs.append([a, b])
    exv = ex.to_numpy()
    areas, shapes, keep = [], [], []
    for a, b in runs:
        area = float(np.nansum(np.clip(exv[a:b], 0, None)) * 5 / 60)
        if area < GATE_MGDL or a + UP_STEPS > len(r):
            continue
        w = np.nan_to_num(r[a:a + UP_STEPS] - base)
        areas.append(area); keep.append((a, b)); shapes.append(w / max(w.sum() * 5 / 60, 1e-6))
    hours = np.isfinite(r).sum() * 5 / 60
    out = {"up_n": len(areas), "up_rate_h": len(areas) / max(hours, 1), "up_area": areas}
    if len(areas) >= 5:
        shp = np.clip(np.mean(shapes, 0), 0, None)
        out["up_shape"] = (shp / (shp.sum() * 5 / 60)).tolist()   # unit area (mg/dL per mg/dL/h x h)
    else:
        out["up_shape"] = [0.0] * UP_STEPS; out["up_rate_h"] = 0.0
    out["up_mean"] = out["up_rate_h"] * (float(np.mean(areas)) if areas else 0.0)   # mg/dL/h on average
    # the remainder: the residual with the pulses' excess taken out over each pulse
    rem = r.copy()
    for a, b in keep:
        rem[a:b] = np.minimum(rem[a:b], base)
    rem = rem - np.nanmean(rem)
    r15 = pd.Series(rem).groupby(np.arange(len(rem)) // 3).mean().to_numpy()
    x, y = r15[:-1], r15[1:]
    ok = np.isfinite(x) & np.isfinite(y)
    out["rem_phi5"] = float(np.clip(np.corrcoef(x[ok], y[ok])[0, 1], 0, 0.99)) ** (1 / 3)
    out["rem_sd"] = float(np.nanstd(r15))
    x, y = rem[:-1], rem[1:]                      # the same remainder at the 5-min scale (keeps the fast moves)
    ok = np.isfinite(x) & np.isfinite(y)
    out["rem5_sd"] = float(np.nanstd(rem))
    out.update(day_level(r, idx))
    if ok.sum() < 100:                                  # too few clean 5-min pairs: AR(1) from the 15-min fit, Gaussian tails
        out["rem5_phi"] = out["rem_phi5"]
        out["rem5_eq"] = (np.sqrt(2) * erfinv(2 * np.linspace(0.0025, 0.9975, 201) - 1)).tolist()
        return out
    out["rem5_phi"] = float(np.clip(np.corrcoef(x[ok], y[ok])[0, 1], 0, 0.99))
    e = y[ok] - out["rem5_phi"] * x[ok]                 # its innovations, standardized: the empirical (heavy) tails
    out["rem5_eq"] = np.percentile((e - e.mean()) / e.std(), np.linspace(0, 100, 201)).tolist()
    return out
