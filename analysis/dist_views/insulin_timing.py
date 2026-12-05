#!/usr/bin/env python3
"""Insulin timing relative to glucose rises: one row per rise.

A rise starts where the 15-min glucose velocity first reaches +1 mg/dL/min after
30 min below +0.5 (rises at least 2 h apart; no disruption from -60 to +300 min).
For each rise we record WHEN insulin arrived relative to its start, in units that
need no ISF: delivery above the scheduled basal, divided by the person's median
scheduled basal rate, so 1.0 = one hour of their scheduled basal.

  pre   excess delivered -60..0 min (pre30: -30..0)   e15  0..15   early  0..30   late  30..120
  iob0  absolute IOB at the start (basal-hours)
  lead  minutes from the nearest manual bolus (-60..+60) to the start; + = before

and what glucose did: rise (peak in 0..180 minus start), time to peak, share of
0..240 above 180, nadir 0..300 and whether it went under 70.

Announcement class: 'meal' (COB jumps -45..+30), 'bolus' (manual bolus, no carbs),
'none'. Descriptive: automated insulin inside the rise is the controller's answer
to the rise itself, so timing differences among 'none' rises are partly how steep
the rise was. Writes OUT/joint/rise_events.csv.
Run:  nice -n 10 python3 insulin_timing.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as S                                            # noqa: E402

JOUT = S.OUT / "joint"


def events(alias: str) -> pd.DataFrame:
    p = S.load(alias)
    p = p[~p.index.duplicated()]
    p = p.reindex(pd.date_range(p.index[0], p.index[-1], freq="5min"))
    bg = p["bg"].to_numpy()
    n = len(bg)
    dis = p["disrupted"].fillna(True).astype(bool).to_numpy()
    sched = p["basal_sched"].to_numpy()
    unit = float(np.nanmedian(sched[sched > 0])) if (sched > 0).any() else np.nan
    if not np.isfinite(unit):
        return pd.DataFrame()
    ex = ((p["basal_eff"] - p["basal_sched"]) / 12 + p["bolus_u"].fillna(0)).to_numpy() / unit
    man = p["manual_bolus_u"].fillna(0).to_numpy()
    cob = p["cob"].fillna(0).to_numpy()
    dcob = np.r_[0, np.diff(cob)]
    iob = p["iob_abs"].to_numpy() / unit
    vel = np.r_[[np.nan] * 3, bg[3:] - bg[:-3]] / 15
    prevmax = pd.Series(vel).shift(1).rolling(6, min_periods=5).max().to_numpy()
    disw = pd.Series(dis.astype(float)[::-1]).rolling(61, min_periods=1).max().to_numpy()[::-1]
    disp = pd.Series(dis.astype(float)).rolling(13, min_periods=1).max().to_numpy()
    cand = np.flatnonzero((vel >= 1.0) & (prevmax < 0.5) & (disw == 0) & (disp == 0))
    rows, last = [], -10**9
    for i in cand:
        if i - last < 24 or i < 12 or i + 61 > n:
            continue
        w = bg[i:i + 61]
        if np.isfinite(w).mean() < 0.8 or not np.isfinite(bg[i]):
            continue
        last = i
        pk = np.nanargmax(bg[i:i + 37])
        mb = np.flatnonzero(man[i - 12:i + 13] > 0)
        lead = (12 - mb[np.argmin(np.abs(mb - 12))]) * 5 if len(mb) else np.nan
        meal = (dcob[i - 9:i + 7] > 0).any()
        rows.append(dict(
            alias=alias, t=p.index[i], hour=p["tod_min"].iloc[i] // 60,
            bg0=bg[i], vel0=vel[i], iob0=iob[i],
            pre=np.nansum(ex[i - 12:i]), pre30=np.nansum(ex[i - 6:i]), e15=np.nansum(ex[i:i + 3]),
            early=np.nansum(ex[i:i + 6]), min_prev2h=np.nanmin(bg[i - 24:i]) if i >= 24 else np.nan,
            vel_prev=(bg[i - 3] - bg[i - 6]) / 15,
            late=np.nansum(ex[i + 6:i + 24]), tot=np.nansum(ex[i - 12:i + 36]),
            lead=lead, man_u=man[i - 12:i + 13].sum() / unit,
            grams=dcob[i - 9:i + 7].clip(0).sum(),
            cls="meal" if meal else ("bolus" if len(mb) else "none"),
            rise=bg[i + pk] - bg[i], t_peak=pk * 5,
            hi180=np.nanmean(bg[i:i + 49] > 180), bg240=bg[i + 48],
            nadir=np.nanmin(bg[i:i + 61]), low70=np.nanmin(bg[i:i + 61]) < 70))
    return pd.DataFrame(rows)


def main() -> int:
    JOUT.mkdir(exist_ok=True)
    out = []
    for a in S.cohort().alias:
        try:
            out.append(events(a))
        except Exception as ex:                       # noqa: BLE001
            print(f"  {a}: {type(ex).__name__} {ex}")
    t = pd.concat(out, ignore_index=True)
    t.to_csv(JOUT / "rise_events.csv", index=False)
    print(f"rise_events.csv — {len(t):,} rises, {t.alias.nunique()} people")
    print(t.groupby("cls").size())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
