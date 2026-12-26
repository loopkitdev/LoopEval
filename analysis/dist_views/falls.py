#!/usr/bin/env python3
"""Velocity reversals and falls: how fast glucose turns from rising to falling,
how fast and how far it falls, how often, and what goes with it.

Works on the five-minute panel (it needs insulin and carbs on the same clock).
Every rate is taken over a 15-minute window or longer, never a single step, so
panel interpolation and sensor step-noise (eda lessons 1, 33) do not set it.
Readings at the sensor limits (<=40, >=400) are censored and excluded.

Outputs under runs/.../falls/:  legs.pkl (one row per fall leg), turns.pkl
(one row per peak reversal), person.csv (one row per person), base.csv.
Run:  python3 falls.py
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S   # noqa: E402

ZZ = 20.0            # mg/dL: a move must reverse by this much to end a leg
OUT = S.OUT / "falls"


def _since(flag: np.ndarray) -> np.ndarray:
    """Minutes since the last True, inf before the first."""
    idx = np.where(flag, np.arange(len(flag)), -1)
    last = np.maximum.accumulate(idx)
    out = (np.arange(len(flag)) - last) * 5.0
    out[last < 0] = np.inf
    return out


def _zigzag(bg: np.ndarray, lo: int, hi: int):
    """Alternating extrema of bg[lo:hi] with reversal threshold ZZ.
    Returns list of (index, +1 peak / -1 trough)."""
    piv = []
    hi_i = lo_i = lo
    direction = 0
    for i in range(lo + 1, hi):
        v = bg[i]
        if v > bg[hi_i]:
            hi_i = i
        if v < bg[lo_i]:
            lo_i = i
        if direction >= 0 and bg[hi_i] - v >= ZZ:
            piv.append((hi_i, 1)); direction = -1; lo_i = i
        elif direction <= 0 and v - bg[lo_i] >= ZZ:
            piv.append((lo_i, -1)); direction = 1; hi_i = i
        if direction == -1 and v > bg[hi_i]:
            hi_i = i
        if direction == 1 and v < bg[lo_i]:
            lo_i = i
        if direction == -1:
            hi_i = hi_i if bg[hi_i] >= v else i
        if direction == 1:
            lo_i = lo_i if bg[lo_i] <= v else i
    # keep strictly alternating
    out = []
    for p in piv:
        if out and out[-1][1] == p[1]:
            better = (bg[p[0]] > bg[out[-1][0]]) if p[1] == 1 else (bg[p[0]] < bg[out[-1][0]])
            if better:
                out[-1] = p
        else:
            out.append(p)
    return out


def person(alias: str):
    p = S.load(alias)
    bg = p["bg"].to_numpy(float).copy()
    bg[(bg <= 40.5) | (bg >= 399.5)] = np.nan          # censored at the limits
    n = len(bg)
    ok = np.isfinite(bg)
    d15 = np.full(n, np.nan); d15[3:] = bg[3:] - bg[:-3]
    d30 = np.full(n, np.nan); d30[6:] = bg[6:] - bg[:-6]
    d60 = np.full(n, np.nan); d60[12:] = bg[12:] - bg[:-12]
    r15 = d15 / 15.0
    cob = p["cob"].to_numpy(float)
    carb = np.zeros(n, bool); carb[1:] = np.diff(cob) > 1.0
    man = p["manual_bolus_u"].to_numpy(float) > 0
    auto = p["auto_bolus_u"].to_numpy(float) > 0
    s_carb, s_man, s_auto = _since(carb), _since(man), _since(auto)
    iob = p["iob_net"].to_numpy(float); ia = p["ia_net"].to_numpy(float)
    bas = p["basal_sched"].to_numpy(float)
    tod = p["tod_min"].to_numpy(float)
    days = ok.sum() / 288.0

    # adjacent-window swing: rate over [t, t+15] minus rate over [t-15, t]
    swing = np.full(n, np.nan); swing[:-3] = r15[3:] - r15[:-3]
    nxt = np.full(n, np.nan); nxt[:-3] = r15[3:]

    legs, turns = [], []
    # contiguous segments of valid glucose
    edges = np.flatnonzero(np.diff(np.concatenate([[0], ok.astype(int), [0]])))
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a < 24:
            continue
        piv = _zigzag(bg, a, b)
        for j, (i0, kind) in enumerate(piv):
            if kind != 1 or j + 1 >= len(piv):
                continue
            i1 = piv[j + 1][0]
            drop = bg[i0] - bg[i1]
            w = d15[i0 + 1:i1 + 1][3 - 1:] if i1 - i0 >= 3 else np.array([])
            seg15 = -(bg[i0 + 3:i1 + 1] - bg[i0:i1 - 2]) if i1 - i0 >= 3 else np.array([drop])
            seg30 = -(bg[i0 + 6:i1 + 1] - bg[i0:i1 - 5]) if i1 - i0 >= 6 else np.array([drop])
            seg60 = -(bg[i0 + 12:i1 + 1] - bg[i0:i1 - 11]) if i1 - i0 >= 12 else np.array([drop])
            max15 = float(np.max(seg15))
            # first moment the fall is running at >= 2 mg/dL/min over 15 min
            f2 = np.flatnonzero(seg15 >= 30.0)
            if len(f2):
                t2 = i0 + 3 + int(f2[0]) if i1 - i0 >= 3 else i1
                bg2, rem2, tt2 = bg[t2], bg[t2] - bg[i1], (i1 - t2) * 5.0
            else:
                bg2 = rem2 = tt2 = np.nan
            f1 = np.flatnonzero(seg15 >= 15.0)
            if len(f1) and i1 - i0 >= 3:
                t1 = i0 + 3 + int(f1[0]); bg1, rem1 = bg[t1], bg[t1] - bg[i1]
            else:
                bg1 = rem1 = np.nan
            # rebound after the trough
            e = min(i1 + 6, b - 1)
            reb30 = float(np.nanmax(bg[i1:e + 1]) - bg[i1]) if e > i1 else np.nan
            prev_rise = bg[i0] - bg[piv[j - 1][0]] if j >= 1 else np.nan
            prev_dur = (i0 - piv[j - 1][0]) * 5.0 if j >= 1 else np.nan
            legs.append(dict(
                alias=alias, t=p.index[i0], start=bg[i0], end=bg[i1], drop=drop,
                dur=(i1 - i0) * 5.0, max15=max15, max30=float(np.max(seg30)),
                max60=float(np.max(seg60)), bg_at2=bg2, rem_after2=rem2, min_after2=tt2,
                bg_at1=bg1, rem_after1=rem1, reb30=reb30,
                s_carb=s_carb[i0], s_man=s_man[i0], s_auto=s_auto[i0],
                iob=iob[i0], ia=ia[i0], basal=bas[i0], tod=tod[i0],
                prev_rise=prev_rise, prev_dur=prev_dur))
            # turnaround at this peak: last window still rising >= thr before the
            # peak to first window falling >= thr after it
            row = dict(alias=alias, start=bg[i0], prev_rise=prev_rise, drop=drop,
                       s_carb=s_carb[i0], s_man=s_man[i0], tod=tod[i0])
            for thr in (1.0, 2.0):
                back = np.flatnonzero(r15[max(a, i0 - 24):i0 + 1] >= thr)
                fwd = np.flatnonzero(r15[i0:min(b, i0 + 25)] <= -thr)
                if len(back) and len(fwd):
                    tb = max(a, i0 - 24) + back[-1]; tf = i0 + fwd[0]
                    row[f"turn{int(thr)}"] = (tf - tb) * 5.0
                else:
                    row[f"turn{int(thr)}"] = np.nan
            turns.append(row)
        # trough turnarounds, for the comparison only
        for j, (i0, kind) in enumerate(piv):
            if kind != -1:
                continue
            back = np.flatnonzero(r15[max(a, i0 - 24):i0 + 1] <= -1.0)
            fwd = np.flatnonzero(r15[i0:min(b, i0 + 25)] >= 1.0)
            if len(back) and len(fwd):
                turns.append(dict(alias=alias, start=bg[i0], trough=True,
                                  turn1=(i0 + fwd[0] - (max(a, i0 - 24) + back[-1])) * 5.0))

    v = np.isfinite(r15)
    sw = np.isfinite(swing)
    L = pd.DataFrame(legs)
    summ = dict(
        alias=alias, days=days, n_legs=len(L),
        share_fall1=float((r15[v] <= -1).mean()), share_fall2=float((r15[v] <= -2).mean()),
        share_fall3=float((r15[v] <= -3).mean()), share_rise1=float((r15[v] >= 1).mean()),
        share_rise2=float((r15[v] >= 2).mean()), share_rise3=float((r15[v] >= 3).mean()),
        drop15_p99=float(np.nanpercentile(-d15, 99)), drop15_p999=float(np.nanpercentile(-d15, 99.9)),
        drop15_max=float(np.nanmax(-d15)),
        drop30_p999=float(np.nanpercentile(-d30, 99.9)), drop30_max=float(np.nanmax(-d30)),
        drop60_p999=float(np.nanpercentile(-d60, 99.9)), drop60_max=float(np.nanmax(-d60)),
        rise15_p999=float(np.nanpercentile(d15, 99.9)), rise60_p999=float(np.nanpercentile(d60, 99.9)),
        swing_p1=float(np.nanpercentile(swing, 1)), swing_p01=float(np.nanpercentile(swing, 0.1)),
        flips1_day=float(((r15 >= 1) & (nxt <= -1)).sum() / 3.0 / days),
        flips2_day=float(((r15 >= 2) & (nxt <= -2)).sum() / 3.0 / days),
        base_carb240=float(np.mean(s_carb[ok] <= 240)), base_man180=float(np.mean(s_man[ok] <= 180)),
        base_night=float(np.mean(tod[ok] < 360)),
        iob_med=float(np.nanmedian(iob[ok])), ia_med=float(np.nanmedian(ia[ok])),
    )
    return L, pd.DataFrame(turns), summ


def main() -> int:
    OUT.mkdir(exist_ok=True)
    co = S.cohort()
    Ls, Ts, Ss = [], [], []
    for a in co.alias:
        try:
            L, T, s = person(a)
        except Exception as e:           # say who, never skip quietly
            print(f"  {a}: FAILED {type(e).__name__}: {e}")
            continue
        Ls.append(L); Ts.append(T); Ss.append(s)
    L = pd.concat(Ls, ignore_index=True); T = pd.concat(Ts, ignore_index=True)
    P = pd.DataFrame(Ss)
    L.to_pickle(OUT / "legs.pkl"); T.to_pickle(OUT / "turns.pkl"); P.to_csv(OUT / "person.csv", index=False)
    print(f"{len(P)} of {len(co)} people, {len(L):,} fall legs, {P.days.sum():,.0f} person-days")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
