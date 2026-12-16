#!/usr/bin/env python3
"""Situations where people reliably go low: low-precursor setups in field data (GOALS.md second track, step 1).

Bed: the broad bed (~/.loop-eval/broad_bed: weights.csv members, 5-min panels, decision-time Loop forecasts,
recorded UTC offsets), window 2026-06-01 -> 10-07. Exports supply carb entries, presets and disruptions.

Lows: CGM below 70 (and separately below 54) for >= 15 min; runs closer than 30 min merge into one episode,
so a rescue-induced bounce over the line and back is one low. Onset = first reading below.

Decision samples: every 15 min where glucose is >= the threshold and no episode is under way or ended in the last
30 min. Label: an onset in the next 150 min. Setup flags use only what Loop had at the sample time (entries by
their dosing-visible time, presets that had started or ended, history). Personal IOB cut points (p75/p90 of
net IOB) are a trait over the window.

Relative risk: Mantel-Haenszel over strata of person x 3-hour local band (time-of-day setups: person only).
Variants: 'g' adds a glucose-now band to the strata (risk beyond the level Loop sees); 'f' keeps only samples
where Loop's forecast minimum over 4 h was >= 80 (risk Loop's forecast does not carry).

Run:  nice -n 10 python3 situations.py scan [--n N]     (per-donor tables -> runs/2026-12-13-situations/donors)
      python3 situations.py summarize               (setups.csv, lows.pkl, printed ranking)
      rep_v33 check: BROAD_BED=~/.loop-eval/rep_v33/sit_bed SITUATIONS_W0=2026-04-01
        SITUATIONS_OUT=<runs>/2026-12-13-situations/rep_v33 python3 situations.py rep-bed | scan | summarize
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HOME = Path(os.path.expanduser(os.environ.get("LOOPEVAL_HOME", "~/.loop-eval")))
BED = Path(os.environ.get("BROAD_BED", HOME / "broad_bed"))
RUNS = Path(os.path.expanduser(os.environ.get("LOOPEVAL_RUNS", "~/.loop-eval/runs")))
OUT = Path(os.environ.get("SITUATIONS_OUT", RUNS / "2026-12-13-situations"))
ROOT = {"pilot": "ice_v33/full", "x": "ice_x32/full", "e": "ice_e32/full", "cycle": "cycle_v32/full"}
W0 = pd.Timestamp(os.environ.get("SITUATIONS_W0", "2026-06-01"), tz="UTC")
W1 = pd.Timestamp(os.environ.get("SITUATIONS_W1", "2026-10-07"), tz="UTC")
STEP = 3            # sample every 3 grid points (15 min)
HORIZON = 30        # 150 min in grid steps
MIN = pd.Timedelta(minutes=1)

SETUPS = {
    # presets (needs factor < 1 = more sensitive)
    "S1_sens_start_hiIOB": "More-sensitive preset started in the last 60 min with IOB >= own p75 (>= 1 U)",
    "S1b_sens_start_loIOB": "More-sensitive preset started in the last 60 min, IOB below that",
    "S1_iob3": "... preset started in the last 60 min with IOB >= 3 U",
    "S1_p90": "... preset started in the last 60 min with IOB >= own p90",
    "sens_active": "More-sensitive preset running, started > 60 min ago",
    "S2_sens_end": "More-sensitive preset ended in the last 90 min (any end)",
    "S2r_sens_end_round": "... ended at a round set length (proxy for a timed end)",
    "S2_hiIOB": "... ended with IOB >= own p75 (>= 1 U)",
    "tgt_start": "Raised-target preset (no factor, low target >= 120) started in the last 60 min",
    "tgt_end": "Raised-target preset ended in the last 90 min",
    "strong_active": "Less-sensitive preset (factor > 1) running",
    # meals and boluses
    "carbs_1_3h": "Carb entry >= 10 g 60-180 min ago",
    "carbs_no_rise": "Carb entry >= 15 g 45-150 min ago and glucose has not risen 15 mg/dL since",
    "overbolus_meal": "Meal bolused >= 1.3x carbs/CR, 30-180 min ago",
    "big_meal": "Carb entry >= 75 g 60-240 min ago",
    "correction_3h": "Manual bolus with no carb entry within 30 min (correction or unentered meal), last 3 h",
    "stacked_corr": "Two or more such correction boluses in the last 3 h",
    "high_corr": "Manual no-carb bolus given at glucose >= 200, last 3 h",
    "high_corr_on_iob": "... given with IOB already >= own p75",
    "carbs_no_rise_hiIOB": "Carbs entered with no rise (above) and IOB >= own p75",
    "overbolus_evening": "Meal bolused >= 1.3x carbs/CR, 30-180 min ago, local 18:00-24:00",
    "high_iob_nocob": "Net IOB >= own p90 with COB < 5 g",
    "loop_push": "Loop added >= 1 h of scheduled basal (and >= 0.5 U) above schedule in the last hour",
    # glucose history
    "post_low_6h": "A low (< 70) ended 30 min-6 h ago",
    "post_low_rebound": "... and glucose has been >= 180 since it",
    "rebound_corrected": "Manual no-carb bolus after a low that ended in the last 6 h (correcting the rebound)",
    "same_time_yday": "A low (< 70) started in this clock window yesterday",
    "post_high_fall": "Glucose >= 250 in the last 3 h, now <= 200 and falling >= 1 mg/dL/min",
    "auto_descent": "Descent from >= 250 (above) with Loop's push in the last hour and no manual bolus in 3 h",
    "manual_descent": "Descent from >= 250 (above) with a manual no-carb bolus in the last 3 h",
    "fast_fall": "Falling >= 2 mg/dL/min over 15 min, glucose <= 150",
    # schedule, time of day
    "isf_step": "Scheduled ISF stepped >= 10% stronger in the last 2 h",
    "basal_step": "Scheduled basal stepped up >= 20% in the last 2 h",
    "overnight": "Local 00:00-06:00 (time of day; person strata only)",
    "evening": "Local 18:00-24:00 (time of day; person strata only)",
    # pump and sensor
    "cgm_resume_2h": "CGM resumed after a gap >= 30 min in the last 2 h",
    "cgm_resume": "CGM resumed after a gap >= 30 min in the last 6 h (warmup, new sensor)",
    "pump_interrupt": "Pump error >= 10 min (pod or site change, occlusion) ended in the last 6 h",
    "suspend_3h": "Delivery suspend ended in the last 3 h",
    "loop_back": "Loop offline >= 30 min, back in the last 3 h",
}
TOD = {"overnight", "evening"}


def _ts(s) -> pd.Series:
    return pd.to_datetime(pd.Series(s), utc=True, format="ISO8601")


def _recent(ev_idx: np.ndarray, t_idx: np.ndarray, lo: int, hi: int) -> np.ndarray:
    """Count of events with index in [t - hi, t - lo] (grid steps), for each t."""
    ev = np.sort(ev_idx)
    return np.searchsorted(ev, t_idx - lo, "right") - np.searchsorted(ev, t_idx - hi, "left")


def episodes(bg: np.ndarray, thr: float) -> list[tuple[int, int, int]]:
    """(onset, last_below, end_exclusive) for runs below thr >= 3 samples, merged across < 6-sample gaps."""
    below = np.nan_to_num(bg, nan=1e9) < thr
    d = np.diff(np.r_[0, below.astype(int), 0])
    st, en = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    runs = [(a, b) for a, b in zip(st, en)]
    merged: list[list[int]] = []
    for a, b in runs:
        if merged and a - merged[-1][1] < 6:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    out = []
    for a, b in merged:
        if below[a:b].sum() >= 3:
            out.append((a, b - 1, b))
    return out


def one(job: tuple) -> str | None:
    alias, root = job
    dst = OUT / "donors" / f"{alias}.pkl"
    if dst.exists():
        return None
    try:
        res = _one(alias, root)
    except Exception as e:  # noqa: BLE001
        return f"{alias}: {type(e).__name__}: {e}"
    pd.to_pickle(res, dst)
    return None


def _one(alias: str, root: Path) -> dict:
    p = pd.read_pickle(BED / "panels" / f"{alias}.pkl")
    p = p[(p.index >= W0) & (p.index < W1)]
    idx = p.index
    n = len(idx)
    t0 = idx[0]

    def gi(ts: pd.Series) -> np.ndarray:  # grid index of the first grid point at or after ts
        return np.searchsorted(idx.values, ts.values.astype("datetime64[ns]"), "left")

    bg = p.bg.values.astype(float)
    iob = p.iob_net.values.astype(float)
    cob = p.cob.values.astype(float)
    isf = p.isf.values.astype(float)
    bs = p.basal_sched.values.astype(float)
    hour = (p.tod_min.values // 60).astype(int)
    band = hour // 3
    iob_p75, iob_p90 = np.nanpercentile(iob, 75), np.nanpercentile(iob, 90)
    flags: dict[str, np.ndarray] = {}
    T = np.arange(n)

    # --- carb entries (Loop knows them from the dosing-visible time)
    carbs = json.load(open(root / "carbs.json"))
    C = pd.DataFrame(carbs)
    if len(C):
        C["start"] = _ts(C.startDate)
        C["vis"] = _ts(C.get("dosingVisibleDate", C.startDate).fillna(C.startDate))
        C = C[(C.start >= W0 - pd.Timedelta(hours=6)) & (C.start < W1)].copy()
        C["si"], C["vi"] = gi(C.start), gi(C.vis)
        C["known"] = np.maximum(C.si, C.vi)
    else:
        C = pd.DataFrame(columns=["grams", "si", "vi", "known"])
    g = C.grams.values.astype(float) if len(C) else np.array([])
    k = C.known.values.astype(int) if len(C) else np.array([], int)
    s_ = C.si.values.astype(int) if len(C) else np.array([], int)
    flags["carbs_1_3h"] = _recent(s_[g >= 10], T, 12, 36) > 0
    flags["big_meal"] = _recent(s_[g >= 75], T, 12, 48) > 0 if len(C) else np.zeros(n, bool)
    nr = np.zeros(n, bool)
    for gg, si, ki in zip(g, s_, k):
        if gg < 15 or si >= n or si < 0 or np.isnan(bg[si]):
            continue
        a, b = max(si + 9, ki), min(si + 30, n - 1)
        if a > b:
            continue
        cm = np.fmax.accumulate(np.nan_to_num(bg[si:b + 1], nan=-1e9))
        rise = cm[a - si:] - bg[si]
        nr[a:b + 1] |= rise < 15
    flags["carbs_no_rise"] = nr

    # --- boluses: manual, meal vs correction
    man = p.manual_bolus_u.fillna(0).values
    bi = np.flatnonzero(man > 0)
    near_carb = _recent(s_, bi, -6, 6) > 0 if len(C) else np.zeros(len(bi), bool)
    corr = bi[~near_carb]
    flags["correction_3h"] = _recent(corr, T, 0, 36) > 0
    flags["stacked_corr"] = _recent(corr, T, 0, 36) >= 2
    cr = p.cr.values.astype(float)
    ob = []
    cs = np.r_[0, np.cumsum(man)]
    for gg, si in zip(g, s_):
        if gg < 10 or not (0 <= si < n) or not np.isfinite(cr[si]) or cr[si] <= 0:
            continue
        u = cs[min(n, si + 7)] - cs[max(0, si - 3)]
        if u >= 1.3 * gg / cr[si] and u >= 1.0:
            ob.append(si)
    flags["overbolus_meal"] = _recent(np.array(ob, int), T, 6, 36) > 0
    hc = corr[np.nan_to_num(bg[corr]) >= 200]
    flags["high_corr"] = _recent(hc, T, 0, 36) > 0
    iob_pre = np.r_[np.nan, iob[:-1]]
    hco = hc[np.nan_to_num(iob_pre[hc]) >= max(1.0, iob_p75)]
    flags["high_corr_on_iob"] = _recent(hco, T, 0, 36) > 0
    flags["high_iob_nocob"] = (iob >= iob_p90) & (np.nan_to_num(cob) < 5)
    extra = np.nan_to_num(p.auto_bolus_u.values) + np.nan_to_num(p.basal_eff.values - bs) / 12
    ex = np.r_[0, np.cumsum(extra)]
    hr_extra = ex[T + 1] - ex[np.maximum(0, T + 1 - 12)]
    flags["loop_push"] = (hr_extra >= np.nan_to_num(bs, nan=1.0)) & (hr_extra >= 0.5)

    # --- presets
    th = json.load(open(root / "therapy.json"))
    O = pd.DataFrame(th.get("overrideWindows", []))
    z = np.zeros(n, bool)
    for kname in ("S1_iob3", "S1_p90", "S2_hiIOB", "S1_sens_start_hiIOB", "S1b_sens_start_loIOB", "sens_active", "S2_sens_end", "S2r_sens_end_round",
                  "tgt_start", "tgt_end", "strong_active"):
        flags[kname] = z.copy()
    pres = []
    if len(O):
        O["s"], O["e"] = _ts(O.start), _ts(O.end)
        O["dur"] = (O.e - O.s) / MIN
        O = O[(O.dur >= 10) & (O.e > W0) & (O.s < W1)]
        fac = O["factor"].fillna(1.0) if "factor" in O else pd.Series(1.0, index=O.index)
        tlo = O["targetLo"].fillna(0) if "targetLo" in O else pd.Series(0.0, index=O.index)
        for (_, r), f, tl in zip(O.iterrows(), fac, tlo):
            si, ei = int(gi(pd.Series([r.s]))[0]), int(gi(pd.Series([r.e]))[0])
            if f < 1:
                iob_s = iob[min(si, n - 1)] if si < n else np.nan
                hi = np.isfinite(iob_s) and iob_s >= max(1.0, iob_p75)
                flags["S1_sens_start_hiIOB" if hi else "S1b_sens_start_loIOB"][si:min(si + 12, ei, n)] = True
                if np.isfinite(iob_s) and iob_s >= 3:
                    flags["S1_iob3"][si:min(si + 12, ei, n)] = True
                if np.isfinite(iob_s) and iob_s >= max(1.0, iob_p90):
                    flags["S1_p90"][si:min(si + 12, ei, n)] = True
                iob_e = iob[min(ei, n - 1)] if ei < n else np.nan
                if r.dur >= 20 and np.isfinite(iob_e) and iob_e >= max(1.0, iob_p75):
                    flags["S2_hiIOB"][ei:min(ei + 18, n)] = True
                flags["sens_active"][si + 12:min(ei, n)] = True
                if r.dur >= 20:
                    flags["S2_sens_end"][ei:min(ei + 18, n)] = True
                    if r.dur >= 30 and abs(r.dur - 15 * round(r.dur / 15)) <= 1.0:
                        flags["S2r_sens_end_round"][ei:min(ei + 18, n)] = True
                pres.append((si, ei, f, iob_s, r.dur))
            elif f > 1:
                flags["strong_active"][si:min(ei, n)] = True
            elif tl >= 120:
                flags["tgt_start"][si:min(si + 12, ei, n)] = True
                flags["tgt_end"][ei:min(ei + 18, n)] = True

    # --- schedule steps
    def lag(a, L):
        out = np.full(n, np.nan)
        out[L:] = a[:-L]
        return out
    isf_min = pd.Series(isf).rolling(25, min_periods=1).max().values
    bs_min = pd.Series(bs).rolling(25, min_periods=1).min().values
    flags["isf_step"] = np.nan_to_num(isf, nan=1e9) <= 0.9 * np.nan_to_num(isf_min, nan=0)
    flags["basal_step"] = np.nan_to_num(bs) >= 1.2 * np.nan_to_num(bs_min, nan=1e9)

    # --- glucose history
    eps70 = episodes(bg, 70)
    eps54 = episodes(bg, 54)
    on70 = np.array([e[0] for e in eps70], int)
    end70 = np.array([e[2] for e in eps70], int)
    flags["post_low_6h"] = _recent(end70, T, 6, 72) > 0
    pr = np.zeros(n, bool)
    for e in end70:
        a, b = e + 6, min(e + 72, n - 1)
        if a > b:
            continue
        cm180 = np.fmax.accumulate(np.nan_to_num(bg[e:b + 1], nan=-1e9))
        pr[a:b + 1] |= cm180[a - e:] >= 180
    flags["post_low_rebound"] = pr & flags["post_low_6h"]
    flags["same_time_yday"] = _recent(on70, T + HORIZON, 288, 288 + HORIZON) > 0
    mx3 = pd.Series(bg).rolling(37, min_periods=6).max().values
    d30 = bg - lag(bg, 6)
    d15 = bg - lag(bg, 3)
    flags["post_high_fall"] = (mx3 >= 250) & (bg <= 200) & (d30 <= -30)
    flags["fast_fall"] = (d15 <= -30) & (bg <= 150)
    flags["auto_descent"] = flags["post_high_fall"] & flags["loop_push"] & (_recent(bi, T, 0, 36) == 0)
    flags["manual_descent"] = flags["post_high_fall"] & flags["correction_3h"]
    flags["carbs_no_rise_hiIOB"] = flags["carbs_no_rise"] & (iob >= max(1.0, iob_p75))
    flags["overbolus_evening"] = (_recent(np.array([o for o in ob if 18 <= hour[min(o, n - 1)]], int), T, 6, 36) > 0)
    # correction given after the most recent low's end, that low within 6 h
    if len(end70) and len(corr):
        le = np.searchsorted(np.sort(end70), T, "right") - 1
        lc = np.searchsorted(corr, T, "right") - 1
        lev = np.where(le >= 0, np.sort(end70)[np.maximum(le, 0)], -10**9)
        lcv = np.where(lc >= 0, corr[np.maximum(lc, 0)], -10**9)
        flags["rebound_corrected"] = (lcv > lev) & (T - lev <= 72) & (T - lcv <= 36)
    else:
        flags["rebound_corrected"] = np.zeros(n, bool)
    flags["overnight"] = hour < 6
    flags["evening"] = hour >= 18

    # --- pump and sensor
    G = pd.DataFrame(json.load(open(root / "glucose.json")))
    gt = _ts(G.startDate).sort_values().reset_index(drop=True)
    gap = gt.diff() / MIN
    res = gt[(gap >= 30)]
    flags["cgm_resume"] = _recent(gi(res), T, 0, 72) > 0
    flags["cgm_resume_2h"] = _recent(gi(res), T, 0, 24) > 0
    Dp = root / "disruptions.csv"
    D = pd.read_csv(Dp) if Dp.exists() else pd.DataFrame(columns=["start", "end", "reason"])
    for kname in ("pump_interrupt", "suspend_3h", "loop_back"):
        flags[kname] = z.copy()
    if len(D):
        D["s"], D["e"] = _ts(D.start), _ts(D.end)
        D["dur"] = (D.e - D.s) / MIN
        ei = gi(D.e)
        flags["pump_interrupt"] = _recent(ei[(D.reason == "pump_error").values & (D.dur >= 10).values], T, 0, 72) > 0
        flags["suspend_3h"] = _recent(ei[(D.reason == "suspend").values], T, 0, 36) > 0
        flags["loop_back"] = _recent(ei[(D.reason == "loop_offline").values & (D.dur >= 30).values], T, 0, 36) > 0

    # --- Loop's forecast at each grid point (decision within the previous 6 min)
    fp = BED / "forecasts" / f"{alias}.parquet"
    fcmin = np.full(n, np.nan)
    if fp.exists():
        F = pd.read_parquet(fp, columns=["t", "fc_min240"]).dropna().sort_values("t")
        j = np.searchsorted(F.t.values.astype("datetime64[ns]"), idx.values.astype("datetime64[ns]"), "right") - 1
        ok = j >= 0
        dt = np.full(n, np.inf)
        dt[ok] = (idx.values[ok] - F.t.values[j[ok]]) / np.timedelta64(1, "m")
        use = ok & (dt <= 6)
        fcmin[use] = F.fc_min240.values[j[use]]

    # --- samples, labels, per-threshold tables
    flag_mat = np.column_stack([flags[s] for s in SETUPS]).astype(bool)
    gband = np.digitize(np.nan_to_num(bg, nan=0), [100, 140, 180])
    out = {"alias": alias, "days": float(np.isfinite(bg).sum()) / 288.0, "tables": [], "lows": []}
    for thr, eps in ((70, eps70), (54, eps54)):
        onset = np.array([e[0] for e in eps], int)
        blocked = np.zeros(n, bool)
        for a, _, b in eps:
            blocked[a:min(n, b + 6)] = True
        samp = T[::STEP]
        samp = samp[np.isfinite(bg[samp]) & (bg[samp] >= thr) & ~blocked[samp]]
        lab = _recent(onset, samp + HORIZON, 0, HORIZON - 1) > 0   # onset in (t, t+150]
        fm = flag_mat[samp]
        b_ = band[samp]
        fc_ok = np.nan_to_num(fcmin[samp], nan=-1) >= 80
        gb = gband[samp]
        rows = []
        for si, s in enumerate(SETUPS):
            x = fm[:, si]
            for var, strat, keep in (("p", b_ if s not in TOD else np.zeros_like(b_), np.ones_like(x)),
                                     ("g", (b_ if s not in TOD else 0) * 4 + gb, np.ones_like(x)),
                                     ("f", b_ if s not in TOD else np.zeros_like(b_), fc_ok)):
                kk = keep.astype(bool)
                for st in np.unique(strat[kk]):
                    m = kk & (strat == st)
                    n1 = int((m & x).sum())
                    if n1 == 0:
                        continue
                    rows.append((thr, s, var, int(st), int((m & x & lab).sum()), n1,
                                 int((m & ~x & lab).sum()), int((m & ~x).sum())))
        occ = []
        base = float(lab.mean()) if len(lab) else np.nan
        for si, s in enumerate(SETUPS):
            x = fm[:, si]
            st0 = x & ~np.r_[False, x[:-1]]
            occ.append((thr, s, int(st0.sum()), int((st0 & lab).sum()), base))
        out.setdefault("occ", []).append(pd.DataFrame(occ, columns=["thr", "setup", "n_occ", "n_occ_low", "base"]))
        out["tables"].append(pd.DataFrame(rows, columns=["thr", "setup", "var", "stratum", "a", "n1", "c", "n0"]))
        # per-low attribution and severity
        st_idx = samp
        for a, last, b in eps:
            w = (st_idx < a) & (st_idx >= a - HORIZON)
            pres_ = fm[w].any(axis=0) if w.any() else np.zeros(len(SETUPS), bool)
            c54 = a
            if thr == 70:
                below54 = np.flatnonzero(np.nan_to_num(bg[a:b], nan=1e9) < 54)
                c54 = a + below54[0] if len(below54) else -1
            fwin = fcmin[max(0, a - 18):max(0, a - 12) + 1]
            fwin = fwin[np.isfinite(fwin)]
            seg = bg[a:b]
            pre = bg[max(0, a - 3):a]
            out["lows"].append({
                "alias": alias, "thr": thr, "onset": idx[a], "nadir": float(np.nanmin(seg)),
                "dur_min": 5.0 * float((np.nan_to_num(seg, nan=1e9) < thr).sum()),
                "iob_onset": float(iob[a]) if np.isfinite(iob[a]) else np.nan,
                "iob_54": float(iob[c54]) if c54 >= 0 and np.isfinite(iob[c54]) else np.nan,
                "fc_min_75": float(np.median(fwin)) if len(fwin) else np.nan,
                "hour": int(hour[a]), "in_sample": bool(w.any()),
                "drop15": float(pre[0] - bg[a]) if len(pre) == 3 and np.isfinite(pre[0]) else np.nan,
                **{s: bool(v) for s, v in zip(SETUPS, pres_)},
            })
    out["tables"] = pd.concat(out["tables"], ignore_index=True)
    out["occ"] = pd.concat(out["occ"], ignore_index=True)
    out["lows"] = pd.DataFrame(out["lows"])
    out["exposure"] = {s: float(flag_mat[:, i][np.isfinite(bg)].mean()) for i, s in enumerate(SETUPS)}
    out["n_presets_sens"] = len(pres)
    return out


def members() -> list[tuple[str, Path]]:
    w = pd.read_csv(BED / "weights.csv")
    if "root" in w:
        return [(a, Path(r) / a) for a, r in zip(w.alias, w.root)]
    m = pd.read_csv(BED / "members.csv").set_index("alias")
    out = []
    for a, s in zip(w.alias, w.set):
        root = HOME / (ROOT["pilot"] if s == "pilot" else m.loc[a, "root"]) / a
        out.append((a, root))
    return out


def rep_bed() -> int:
    """Bed for the rep_v33 check: panels over 2026-04-01 -> 10-07 (inferred UTC offsets), weight_cal_dev as weight_cal.
    Run with BROAD_BED=<dir> SITUATIONS_W0=2026-04-01 and SITUATIONS_OUT=<dir>; it has no Loop forecasts."""
    root = HOME / "rep_v33" / "full"
    w = pd.read_csv(Path(__file__).resolve().parents[2] / "runs/2026-08-25-distributions/rep_weights.csv")
    (BED / "panels").mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"alias": w.alias, "set": "rep", "root": str(root), "weight_cal": w.weight_cal_dev}).to_csv(
        BED / "weights.csv", index=False)
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", "8"))) as ex:
        res = list(ex.map(_rep_panel, [(str(root), a) for a in w.alias]))
    print(sum(r is None for r in res), "panels;", [r for r in res if r][:5])
    return 0


def _rep_panel(job: tuple) -> str | None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from loopeval_analysis import dists as D
    root, a = job
    out = BED / "panels" / f"{a}.pkl"
    if out.exists():
        return None
    try:
        ds = D.bddp_datasets(root, aliases=[a])[0]
        ds.utc_offset_h = D.infer_utc_offset(ds.doses_path, ds.carbs_path)[0]
        D.build_panel(ds, start=W0.strftime("%Y-%m-%d"), end=W1.strftime("%Y-%m-%d")).to_pickle(out)
    except Exception as ex:  # noqa: BLE001
        return f"{a}: {type(ex).__name__} {ex}"
    return None


def scan(nmax: int | None, workers: int) -> int:
    (OUT / "donors").mkdir(parents=True, exist_ok=True)
    jobs = members()[:nmax] if nmax else members()
    with ProcessPoolExecutor(workers) as ex:
        errs = [e for e in ex.map(one, jobs, chunksize=4) if e]
    for e in errs:
        print(e)
    print(f"{len(jobs) - len(errs)} ok, {len(errs)} failed")
    return 0


def _mh(t: pd.DataFrame, w: pd.Series | None = None) -> tuple[pd.Series, pd.Series]:
    N = t.n1 + t.n0
    num, den = t.a * t.n0 / N, t.c * t.n1 / N
    if w is not None:
        ww = t.alias.map(w).fillna(0)
        num, den = num * ww, den * ww
    return num.groupby(t.alias).sum(), den.groupby(t.alias).sum()


def summarize(nboot: int = 400) -> int:
    rng = np.random.default_rng(7)
    W = pd.read_csv(BED / "weights.csv").set_index("alias").weight_cal
    tabs, lows, days, expo, occs = [], [], {}, {}, []
    for f in sorted((OUT / "donors").glob("*.pkl")):
        r = pd.read_pickle(f)
        t = r["tables"]; t["alias"] = r["alias"]; tabs.append(t)
        o = r["occ"]; o["alias"] = r["alias"]; occs.append(o)
        if len(r["lows"]):
            lows.append(r["lows"])
        days[r["alias"]] = r["days"]; expo[r["alias"]] = r["exposure"]
    OC = pd.concat(occs, ignore_index=True)
    T = pd.concat(tabs, ignore_index=True); L = pd.concat(lows, ignore_index=True)
    py = pd.Series(days) / 365.25
    W = W.reindex(py.index).fillna(0); W = W / W.sum()
    E = pd.DataFrame(expo).T
    people = py.index.values
    rows = []
    for thr in (70, 54):
        Lt = L[L.thr == thr]
        base_rate = len(Lt) / py.sum()
        for s, desc in SETUPS.items():
            rec = {"thr": thr, "setup": s, "desc": desc,
                   "time_share": float((E[s] * W).sum())}
            for var in ("p", "g", "f"):
                t = T[(T.thr == thr) & (T.setup == s) & (T["var"] == var)]
                if not len(t):
                    rec[f"rr_{var}"] = np.nan; continue
                num, den = _mh(t)
                num, den = num.reindex(people, fill_value=0), den.reindex(people, fill_value=0)
                rec[f"rr_{var}"] = num.sum() / den.sum() if den.sum() > 0 else np.nan
                if var == "p":
                    nw, dw = _mh(t, W)
                    rec["rr_p_w"] = nw.sum() / dw.sum() if dw.sum() > 0 else np.nan
                    bs = []
                    nv, dv = num.values, den.values
                    for _ in range(nboot):
                        i = rng.integers(0, len(nv), len(nv))
                        bs.append(nv[i].sum() / max(dv[i].sum(), 1e-12))
                    rec["rr_lo"], rec["rr_hi"] = np.percentile(bs, [2.5, 97.5])
                    rec["p_low_setup"] = t.a.sum() / t.n1.sum()
                    rec["n_exposed_people"] = int(t.alias.nunique())
            oc = OC[(OC.thr == thr) & (OC.setup == s)]
            rec["p_low_after_start"] = oc.n_occ_low.sum() / max(oc.n_occ.sum(), 1)
            rec["p_low_any_time"] = float((oc.base * oc.n_occ).sum() / max(oc.n_occ.sum(), 1))
            el = oc[oc.n_occ >= 4]
            pr = el.n_occ_low / el.n_occ
            rel = el[(pr >= 0.5) & (pr >= 2 * el.base)]
            rec["people_4plus"] = int(len(el)); rec["people_reliable"] = int(len(rel))
            from scipy.stats import binom
            need = np.ceil(np.maximum(0.5, 2 * el.base) * el.n_occ)
            rec["people_reliable_chance"] = float(binom.sf(need - 1, el.n_occ, el.base).sum())
            rec["occ_per_py"] = float(oc.n_occ.sum() / py.sum())
            att = Lt[Lt[s]]
            per = att.groupby("alias").size().reindex(people, fill_value=0)
            rec["lows"] = int(len(att))
            rec["people"] = int((per > 0).sum()); rec["people_share"] = float((per > 0).mean())
            rec["people_share_w"] = float(W[per > 0].sum())
            rec["per_py"] = float(per.sum() / py.sum())
            rec["per_py_w"] = float((W * per / py.replace(0, np.nan)).sum())
            rr = rec.get("rr_p", np.nan)
            rec["excess_per_py_w"] = rec["per_py_w"] * (1 - 1 / rr) if rr and rr > 1 else 0.0
            rec["nadir_med"] = float(att.nadir.median()) if len(att) else np.nan
            rec["dur_med"] = float(att.dur_min.median()) if len(att) else np.nan
            rec["iob54_med"] = float(att.iob_54.median()) if att.iob_54.notna().any() else np.nan
            fc = att.fc_min_75.dropna()
            rec["fc_fine_share"] = float((fc >= 80).mean()) if len(fc) else np.nan
            rec["share_of_lows"] = len(att) / max(len(Lt), 1)
            rows.append(rec)
        fc = Lt.fc_min_75.dropna()
        print(f"thr {thr}: {len(Lt)} lows, {Lt.alias.nunique()} people of {len(people)}, "
              f"{base_rate:.0f}/py; forecast at -75 min said >= 80 for {(fc >= 80).mean():.0%} (n {len(fc)}); "
              f"median nadir {Lt.nadir.median():.0f}, dur {Lt.dur_min.median():.0f} min, IOB@54 {Lt.iob_54.median():.2f}")
    R = pd.DataFrame(rows)
    R["score"] = R.rr_p.clip(lower=1).sub(1) * R.people_share_w
    R.to_csv(OUT / "setups.csv", index=False)
    L.to_pickle(OUT / "lows.pkl")
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    cols = ["setup", "rr_p", "rr_lo", "rr_hi", "rr_p_w", "rr_g", "rr_f", "time_share", "people", "people_share_w",
            "per_py_w", "excess_per_py_w", "p_low_after_start", "p_low_any_time", "people_4plus", "people_reliable", "people_reliable_chance", "nadir_med", "dur_med", "iob54_med", "fc_fine_share"]
    for thr in (70, 54):
        print(R[R.thr == thr].sort_values("score", ascending=False)[cols].round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "scan"
    if cmd == "scan":
        nmax = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else None
        sys.exit(scan(nmax, int(os.environ.get("WORKERS", "8"))))
    if cmd == "rep-bed":
        sys.exit(rep_bed())
    if cmd == "summarize":
        sys.exit(summarize())
