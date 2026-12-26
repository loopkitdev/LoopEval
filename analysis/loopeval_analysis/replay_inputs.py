"""Per-donor inputs for a replay cohort run: window, deployed-config pieces, body ISF, band k, Loop Adaptive inputs.

Every function takes the export root (a directory of per-donor exports, e.g. ``~/.loop-eval/rep_v33/full``) explicitly.

- ``COMMON``: the flags every frontier replay carries: candidate counterfactual with inferred sensitivity, counter-regulation
  at 54 (gain 0.4, max 8), 5-min stale-CGM guard, stock-Loop class 1 (no mid-absorption ISF, no gradual-transitions gate,
  legacy RC decay), and the person's manual boluses replayed verbatim.
- The patient's insulin curve is clamp-like: custom 360 min, peak ``PEAK[insulin(root, a)]`` (100 rapid-acting, 90
  fiasp / lyumjev). The controller keeps its own curve.
- ``window``: the last 28 full days of glucose, ending no later than the last day Loop was dosing.
- ``sigma5``: the causal EWMA std of the 5-min glucose increment, median over a span, thinned to >= 240 s as the
  engine thins it. ``band_k`` turns it into the band depth and RAISES where sigma5 is NaN -- never write the
  ``min(1, 6.7 / sigma5)`` clamp by hand, which returns the loosest band from a NaN.
- ``tdd``: mean daily insulin over complete UTC days in the 14 before a time, the scheduled basal filling basal-record gaps.
  Body ISF = 1266.76 / TDD^0.902.
- ``rc_mode``: the ``config.csv`` ``rc_confirmed`` column where it is set (a deployed RC mode confirmed closed-loop
  for that person's own window, which outranks any inference); else RC mode by era (``rc_mode.csv``), the majority
  over the window; else the screen's ``config.csv`` ``rc``.
- ``loop_adaptive_inputs``: Loop Adaptive's background rate (median hourly automatic delivery) and set point (mean CGM)
  over the 14 days before a time.
"""
from __future__ import annotations

import json
import os
from collections import Counter

import numpy as np
import pandas as pd

COMMON = ("--candidate-counterfactual --candidate-infer-sensitivity --counter-reg-onset 54 --counter-reg-gain 0.4 "
          "--counter-reg-max 8.0 --cgm-stale-guard-min 5 --no-mid-absorption-isf --no-gradual-transitions-gate "
          "--legacy-rc-decay --no-candidate-manual-bolus-from-recommendation --no-candidate-iob-adjust-manual-boluses").split()
PEAK = {"rapidActingAdult": 100, "fiasp": 90, "lyumjev": 90}


def iso(t) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def load(root, a, k):
    d = json.load(open(f"{root}/{a}/{k}.json"))
    return d if isinstance(d, list) else d.get(k, d)


def insulin(root, a) -> str:
    """the donor's most-recorded insulin type"""
    return Counter(x.get("insulinType") for x in load(root, a, "doses")).most_common(1)[0][0]


def patient_curve_flags(root, a) -> list:
    return ["--patient-insulin-model", "custom", "--custom-insulin-duration-min", "360", "--custom-insulin-peak-min",
            str(PEAK[insulin(root, a)])]


def glucose(root, a) -> pd.Series:
    g = pd.DataFrame(load(root, a, "glucose"))
    g["t"] = pd.to_datetime(g.get("startDate", g.get("date")), utc=True, format="mixed")
    return g.set_index("t").quantity.sort_index()


def window(root, a, days=28, endcap=True):
    """(w0, w1): the last `days` full days of glucose. With endcap, ending no later than the day after the last decision that is
    not a no-dose guard: some donors keep CGM after they stop looping, and a window over those days has no dosing."""
    w1 = glucose(root, a).index.max().floor("D")
    if endcap:
        d = pd.read_csv(f"{root}/{a}/decision_times.csv", usecols=["t", "no_dose_guard"])
        d = d[d.no_dose_guard.fillna(0) == 0]
        if len(d):
            w1 = min(w1, (pd.to_datetime(d.t, utc=True, format="mixed").max() + pd.Timedelta(days=1)).floor("D"))
    return w1 - pd.Timedelta(days=days), w1


def sigma5(root, a, w0, w1) -> float:
    """median over [w0, w1) of the causal EWMA std of the 5-min glucose increment (26-min half-life, variance floored at
    2 x 1.4^2), on the 5-min grid (snapped), as the engine computes it.

    THINNED to >= 240 s between kept readings first, because that is what the engine does
    (ClosedLoopSimulator sigma5, following the shipped GlucoseVolatility.sigma5) and because the snap alone
    does not stand in for it: a duplicated reading only merges when both copies round into the SAME 5-min
    bucket, and on g014 -- 31.6% of readings duplicated over 2026-11-16..12-14 -- only 30.7% of its 3,590
    close pairs do, leaving 21% of all readings injecting a near-zero increment. Without the thinning this
    function understated sigma5 by 5.4% there (5.845 against 6.173) while the engine's own live sigma5 was
    clean, so TWO IMPLEMENTATIONS OF ONE QUANTITY DISAGREED on exactly the donors it matters for, and the
    docstring's "as the engine computes it" was false on them. Over the 12 testers measured, band_k
    `min(1, 6.7/sigma5)` moves on g007 only (0.905 -> 0.901); g014's stays 1.000 at both values, so the
    deflation was harmless THERE BY THE CLIP rather than by the snap (adaptive, 2026-12-16).
    Margins are thin enough that this is worth getting right rather than screening for per window: g041
    sits at 6.723 against the 6.7 clip, 0.3% away.

    Returns NaN on a window with too few increments. Do not clamp that yourself -- call `band_k`, which
    raises instead: see its docstring."""
    g = glucose(root, a)
    g = g[(g.index >= w0 - pd.Timedelta(hours=6)) & (g.index < w1)]
    keep, last = [], None
    for t in g.index:
        if last is None or (t - last).total_seconds() >= 240:
            keep.append(t); last = t
    g = g.loc[keep]
    s = g.groupby(g.index.round("5min")).mean().asfreq("5min")
    d = s.diff(); lam = 0.5 ** (5 / 26)
    v = (d ** 2).ewm(alpha=1 - lam, ignore_na=True).mean().clip(lower=2 * 1.4 ** 2)
    v = v[(v.index >= w0) & d.notna()]
    return float(np.sqrt(v.median())) if len(v) > 288 else np.nan


SIGMA_BAND_CLIP = 6.7


def band_k(root, a, w0, w1) -> float:
    """The guard band depth `min(1, SIGMA_BAND_CLIP / sigma5)` for `--candidate-sigma-band-k`.

    Here rather than at each call site because the obvious one-liner is unsafe: `sigma5` returns NaN on a
    window with too few increments, every comparison with NaN is False, so `min(1, 6.7 / nan)` returns
    **1.0** -- the LOOSEST band in the range, formatted as a confident "1.000" and indistinguishable in a
    command line from a person who genuinely needs no band. `min` and `max` are silent NaN filters that
    erase toward whichever operand is written first, so a clamp written to BOUND a quantity also erases the
    evidence that the quantity was never computed, and the direction it erases toward is an accident of
    argument order. ice hit exactly this in `patient_sim.sigma5_p50`, where a 5-minute reindex against
    jittered donor CGM matched 1 of 40,847 readings and every band came out 1.000 (their LESSONS 310,
    fixed in `de54eab5`); the engine's own sigma5 is safe because it falls back to the noise floor rather
    than to NaN (`ClosedLoopSimulator`, `v.isNaN ? sqrt(floorVar) : sqrt(v)`).

    Raises instead of returning the permissive default, because a missing band parameter must stop a run
    rather than quietly widen a safety margin."""
    s = sigma5(root, a, w0, w1)
    if not np.isfinite(s) or s <= 0:
        raise ValueError(f"{a}: sigma5 is {s} over {iso(w0)}..{iso(w1)} -- too few 5-min increments for a "
                         f"band k; widen the window or drop the donor. NOT defaulting to 1.0, which is the "
                         f"loosest band rather than a neutral one.")
    return min(1.0, SIGMA_BAND_CLIP / s)


def segs(L) -> pd.DataFrame:
    s = pd.DataFrame(L)
    s["s"] = pd.to_datetime(s.startDate, utc=True, format="mixed"); s["e"] = pd.to_datetime(s.endDate, utc=True, format="mixed")
    return s.sort_values("s").reset_index(drop=True)


def _basal_gap_fill(sch, b, lo, hi):
    """(start, end, units) of scheduled basal over the gaps between consecutive basal records in [lo, hi)"""
    out = []
    edges = [lo] + [x for p in zip(b.s, b.e) for x in p] + [hi]
    for x0, x1 in zip(edges[0::2], edges[1::2]):
        x0, x1 = max(x0, lo), min(x1, hi)
        if x1 <= x0:
            continue
        for _, r in sch[(sch.e > x0) & (sch.s < x1)].iterrows():
            s0, s1 = max(r.s, x0), min(r.e, x1)
            out.append((s0, s1, (s1 - s0).total_seconds() / 3600 * r.value))
    return out


def tdd(root, a, w0) -> float:
    """mean daily total insulin over complete UTC days in the 14 before w0: bolus + basal volumes, the scheduled basal rate
    filling gaps between basal records (a gap = scheduled basal running)"""
    L = load(root, a, "doses")
    if not L:
        return np.nan
    D = segs(L); D = D[(D.e > w0 - pd.Timedelta(days=14)) & (D.s < w0)]
    if not len(D):
        return np.nan
    sch = segs(load(root, a, "therapy")["basal"])
    lo, hi = w0 - pd.Timedelta(days=14), w0
    fill = [(s0, u) for s0, _, u in _basal_gap_fill(sch, D[D.deliveryType != "bolus"].sort_values("s"), lo, hi)]
    X = pd.DataFrame([(r.s, r.volume) for r in D.itertuples()] + fill, columns=["t", "u"]); X["day"] = X.t.dt.floor("D")
    days = pd.date_range(lo.ceil("D"), hi.floor("D"), freq="D", inclusive="left")
    g = X.groupby("day").u.sum().reindex(days).dropna()
    return float(g.mean()) if len(g) >= 5 else np.nan


def body_isf(t) -> float:
    """calculated body ISF from TDD (1266.76 / TDD^0.902); NaN under 5 U/day"""
    return 1266.76 / t ** 0.902 if t == t and t >= 5 else np.nan


def rc_mode(rcm: pd.DataFrame, cfg: pd.DataFrame, a, w0, w1) -> str:
    """cfg's rc_confirmed column where set; else RC mode by era (rc_mode.csv indexed by alias, column eras
    'mode MM-DD..MM-DD; ...'): the std / ircc era covering most of [w0, w1); else cfg's rc column; else std

    rc_confirmed first because an era is an inference and a confirmation is not: the era vote counts only days the screen
    could call, so on g04 two called days out of a 28-day window (62 % of its days uncallable) returned integral RC for a
    person replay then confirmed closed-loop on standard RC. Set it only from a closed-loop confirmation on that person's
    own window; leave it blank to infer as before."""
    if a in cfg.index and "rc_confirmed" in cfg.columns:
        v = cfg.rc_confirmed[a]
        if isinstance(v, str) and v.strip():
            return v.strip()
    cover = {}
    if a in rcm.index and isinstance(rcm.eras[a], str):
        for era in rcm.eras[a].split(";"):
            mode, span = era.strip().split(" ")
            if mode not in ("std", "ircc"):
                continue
            d0, d1 = (pd.Timestamp(f"{w0.year}-{x}", tz="UTC") for x in span.split(".."))
            ov = (min(w1, d1 + pd.Timedelta(days=1)) - max(w0, d0)).total_seconds()
            if ov > 0:
                cover[mode] = cover.get(mode, 0) + ov
    if cover:
        return max(cover, key=cover.get)
    return cfg.rc[a] if a in cfg.index else "std"


def screen_json(screen_dir, name) -> dict:
    """a screen's per-donor json (donor_extra_flags.json, controller_curves.json), '_' keys dropped; {} if absent"""
    p = os.path.join(screen_dir, name)
    return {k: v for k, v in json.load(open(p)).items() if not k.startswith("_")} if os.path.exists(p) else {}


def loop_adaptive_inputs(root, a, w0) -> dict:
    """Loop Adaptive's per-person inputs over the 14 days before w0 (adaptive's definition): basal_hat = median over clock
    hours of automatic delivery (basal incl. scheduled gap fill + automatic boluses; manual left out) across complete UTC
    days; bg_hat = mean CGM (needs > 5 days of readings)."""
    lo = w0 - pd.Timedelta(days=14); out = {"basal_hat": np.nan, "bg_hat": np.nan}
    try:
        D = segs(load(root, a, "doses")); D = D[(D.e > lo) & (D.s < w0)]
        sch = segs(load(root, a, "therapy")["basal"])
        bs = D[D.deliveryType != "bolus"].sort_values("s")
        rows = _basal_gap_fill(sch, bs, lo, w0)
        for q in bs.itertuples():
            rows.append((max(q.s, lo), min(q.e, w0), q.volume * (min(q.e, w0) - max(q.s, lo)) / max(q.e - q.s, pd.Timedelta(seconds=1))))
        for q in D[(D.deliveryType == "bolus") & (D.automatic == True)].itertuples():   # noqa: E712
            rows.append((q.s, q.s, q.volume))
        hrs = pd.date_range(lo.ceil("D"), w0.floor("D"), freq="h", inclusive="left"); u = pd.Series(0.0, index=hrs)
        for s0, s1, v in rows:   # spread each record's volume over the clock hours it spans
            if s1 <= s0:
                h = s0.floor("h")
                if h in u.index:
                    u[h] += v
                continue
            for h in pd.date_range(s0.floor("h"), s1, freq="h"):
                a0, a1 = max(s0, h), min(s1, h + pd.Timedelta(hours=1))
                if a1 > a0 and h in u.index:
                    u[h] += v * (a1 - a0) / (s1 - s0)
        if len(u) >= 5 * 24:
            out["basal_hat"] = float(u.median())
    except Exception as e:   # noqa: BLE001
        out["err"] = str(e)[:200]
    try:
        g = pd.DataFrame(json.load(open(f"{root}/{a}/glucose.json")))
        g["t"] = pd.to_datetime(g.startDate, utc=True, format="ISO8601"); g = g[(g.t >= lo) & (g.t < w0)]
        if len(g) > 288 * 5:
            out["bg_hat"] = float(g.quantity.astype(float).mean())
    except Exception as e:   # noqa: BLE001
        out["err_g"] = str(e)[:200]
    return out
