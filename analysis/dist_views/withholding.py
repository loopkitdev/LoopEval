#!/usr/bin/env python3
"""What Loop did before the post-suspend rises: withholding episodes and what followed.

Starts from the WITHHOLDING, not from the rise, so the outcome does not select the episodes.
An episode is a run of >= 15 min (3 bins) in which delivery is <= 25% of the scheduled basal
(suspension or zero/low temp), nothing is disrupted from -60 min to +4 h, and no carb entry
falls from -45 min to +2 h after its start (the unannounced side).

Per episode, known at its start: glucose, 15-min trend, absolute IOB (hours of scheduled
basal), hour. Over the episode: length, insulin withheld (schedule - delivered, in hours of
basal and in U). What followed:
  rise      an unannounced excursion (unannounced_field.py, meal-like or post-suspend class)
            with its trough from episode start to episode end + 60 min
  low       a reading < 70 from episode start to +3 h
  outcome   'rise' (rise, no low) / 'low' (low, no rise) / 'both' / 'neither'
Also: the trough of that rise and the nadir before it, and whether glucose had already
turned up when the episode ended.

Writes OUT/unann/withholding.csv and withholding_summary.json (weighted with rep_weights.csv
and per dosing stratum).  Run: nice -n 10 python3 withholding.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as S                                            # noqa: E402
import unannounced_field as UF                               # noqa: E402

UOUT = S.OUT / "unann"


def episodes(a: str, f: dict, X: pd.DataFrame) -> list[dict]:
    p = S.load(a); p = p[~p.index.duplicated()]
    p = p.reindex(pd.date_range(p.index[0], p.index[-1], freq="5min"))
    sch = p.basal_sched.to_numpy(float); unit = float(np.nanmedian(sch[sch > 0]))
    iob = p.iob_abs.to_numpy(float) / unit
    bg, u, n = f["bg"], f["u"], f["n"]
    low = (u <= 0.25) & np.isfinite(u)
    m = np.r_[False, low, False].astype(int)
    st = np.flatnonzero(np.diff(m) == 1); en = np.flatnonzero(np.diff(m) == -1)
    tr = X.loc[X.alias.eq(a) & X["sub"].isin(["unann_meal", "unann_withheld"]), "i"].to_numpy()
    cc = np.r_[0, np.cumsum(f["carb"])]
    out = []
    for s, e in zip(st, en):
        if e - s < 3 or s < 24 or s + 48 >= n:
            continue
        if f["dis"][s - 12:s + 48].any() or (cc[min(s + 24, n)] - cc[s - 9]) > 0:
            continue
        if not np.isfinite(bg[s - 3:s + 1]).all():
            continue
        r = tr[(tr >= s) & (tr <= e + 12)]
        rise = len(r) > 0
        lo = bool(np.nanmin(bg[s:s + 37]) < 70)
        withheld = float(np.nansum(1 - np.clip(u[s:e], 0, None)) / 12)          # basal-hours
        out.append(dict(
            alias=a, i=int(s), hour=int(f["hour"][s]), bg0=bg[s], trend0=(bg[s] - bg[s - 3]) / 15,
            iob0=iob[s], minutes=int((e - s) * 5), withheld_bh=withheld, withheld_u=withheld * unit,
            bg_end=bg[e - 1], trend_end=(bg[e - 1] - bg[e - 4]) / 15 if e - 4 >= 0 else np.nan,
            nadir=float(np.nanmin(bg[s:e + 12])), rise=rise, low=lo,
            rise_size=float(X.loc[X.alias.eq(a) & X.i.eq(int(r[0])), "rise"].iloc[0]) if rise else np.nan,
            outcome="both" if rise and lo else "rise" if rise else "low" if lo else "neither"))
    return out


def wmed(x, w):
    x, w = np.asarray(x, float), np.asarray(w, float); k = np.isfinite(x)
    x, w = x[k], w[k]
    if not len(x):
        return np.nan
    o = np.argsort(x); x, w = x[o], w[o]
    return float(x[np.searchsorted(np.cumsum(w) / w.sum(), 0.5)])


def main() -> int:
    X = pd.read_csv(UOUT / "excursions.csv")
    W = pd.read_csv(S.OUT / "rep_weights.csv").set_index("alias")
    D = pd.read_csv(UOUT / "days.csv").set_index("alias").days
    rows = []
    for a in W.index:
        try:
            f = UF.frame(a); f["alias"] = a
            rows += episodes(a, f, X)
        except Exception as ex:                       # noqa: BLE001
            print(f"  {a}: {type(ex).__name__} {ex}")
    E = pd.DataFrame(rows); E.to_csv(UOUT / "withholding.csv", index=False)
    E["band"] = pd.cut(E.bg0, [0, 90, 120, 150, 400], labels=["<90", "90-120", "120-150", ">=150"])
    E["fall"] = pd.cut(E.trend0, [-99, -1.0, -0.3, 99], labels=["falling >1", "falling 0.3-1", "flat/rising"])
    groups = {"weighted cohort": W.index}
    groups.update({f"dosing {k}": W.index[W.dosing.eq(k)] for k in ["<3", "3-4", "4-6", ">6"]})
    res = {}
    for g, idx in groups.items():
        Eg = E[E.alias.isin(idx)]
        pw = W.weight.reindex(idx) if g == "weighted cohort" else pd.Series(1.0, index=idx)
        ew = pw.reindex(Eg.alias).to_numpy() / Eg.groupby("alias").alias.transform("size").to_numpy()
        r = {"n_people": int(len(idx)), "episodes": int(len(Eg)),
             "per_day": round(wmed((Eg.groupby("alias").size() / D).reindex(idx).fillna(0), pw.to_numpy()), 2)}
        for k in ["rise", "low", "both", "neither"]:
            r[f"share_{k}"] = round(float(ew[Eg.outcome.eq(k).to_numpy()].sum() / ew.sum()), 3)
        for c in ["minutes", "withheld_bh", "withheld_u", "bg0", "trend0", "iob0", "nadir"]:
            r[f"{c}_median"] = round(wmed(Eg[c], ew), 2)
        r["rise_size_median"] = round(wmed(Eg.rise_size, ew), 1)
        # what the start state says about the outcome
        tab = {}
        for (b, fl), q in Eg.groupby(["band", "fall"], observed=True):
            qw = pw.reindex(q.alias).to_numpy() / Eg.groupby("alias").alias.transform("size").reindex(q.index).to_numpy()
            if len(q) < 50:
                continue
            tab[f"{b} | {fl}"] = {"n": int(len(q)), "share": round(float(qw.sum() / ew.sum()), 3),
                                  "rise_no_low": round(float(qw[q.outcome.eq("rise").to_numpy()].sum() / qw.sum()), 3),
                                  "low": round(float(qw[q.outcome.isin(["low", "both"]).to_numpy()].sum() / qw.sum()), 3),
                                  "withheld_u": round(wmed(q.withheld_u, qw), 2)}
        r["by_start_state"] = tab
        res[g] = r
    (UOUT / "withholding_summary.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
