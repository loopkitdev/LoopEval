#!/usr/bin/env python3
"""Split the field's out-of-range time around dosing outages (TIDEPOOL-382, question 1).

context_loss.py books every out-of-range step that the panel flags `disrupted` to the
disruption context: 3.4 points of time in range, weighted. That is the time INSIDE the flag.
This script asks what is inside it, and what happens in the hours either side of it.

  outage      a run of disrupted five-minute steps, runs closer than 10 minutes merged
  class       by length: < 30 min, 30 min - 2 h, 2 - 6 h, >= 6 h
  inside      out-of-range steps in the run, split by whether the last reading before the
              run was already out of range (carried in) or in range (developed inside)
  after       non-disrupted steps 0-1, 1-2, 2-4, 4-6 h after the run ends, up to the next run
  before      the mirror, 0-6 h before the run starts: the placebo. An excess before an
              outage cannot be caused by resuming from it.
  expected    the same person's out-of-range rate at the same local hour, over steps that
              are not disrupted and are more than 6 h from any outage of >= 30 min
  excess      observed minus expected out-of-range steps, as points of that person's
              time in range (x 100 / all steps with a reading)

Weighted with weights.csv weight_cal as carried in context_loss/per_person.csv (`w`).
Control: the weighted mean of inside-points must reproduce context_loss's 3.40.
Writes ~/.loop-eval/broad_bed/disruption_split/per_person.csv.
Run:  nice -n 10 python3 disruption_split.py
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unannounced_field as UF                               # noqa: E402

BED = Path(os.path.expanduser("~/.loop-eval/broad_bed"))
OUT = BED / "disruption_split"
CLS = [("lt30", 0, 6), ("30to120", 6, 24), ("2to6h", 24, 72), ("ge6h", 72, 10**9)]
LAG = [("0to1", 0, 12), ("1to2", 12, 24), ("2to4", 24, 48), ("4to6", 48, 72)]
FAR = 72


def _load(a):
    return pd.read_pickle(BED / "panels" / f"{a}.pkl")


def person(a: str) -> dict | None:
    UF.S.load = _load
    f = UF.frame(a)
    bg, dis, n, hour = f["bg"], f["dis"].copy(), f["n"], f["hour"].astype(int)
    ok = np.isfinite(bg)
    if ok.sum() < 288 * 14:
        return None
    oor = ok & ((bg > 180) | (bg < 70))
    hi, lo = ok & (bg > 180), ok & (bg < 70)
    tot = ok.sum()
    r = {"alias": a, "n": int(tot), "pts_inside_raw": 100 * (dis & oor).sum() / tot}
    oor_in, hi_in, lo_in = oor & dis, hi & dis, lo & dis    # a merged run can span an unflagged step
    # merge runs separated by < 10 min (2 steps)
    edge = np.flatnonzero(np.diff(np.r_[0, dis.astype(int), 0]))
    S, E = list(edge[::2]), list(edge[1::2])
    ms, me = [], []
    for s, e in zip(S, E):
        if ms and s - me[-1] < 2:
            me[-1] = e
        else:
            ms.append(s); me.append(e)
    ms, me = np.array(ms, int), np.array(me, int)
    ln = me - ms
    r["outages_per_day"] = len(ms) / (n / 288)
    r["outage_h_per_day"] = ln.sum() / 12 / (n / 288)
    # baseline: not disrupted, > 6 h from any outage of >= 30 min
    near = np.zeros(n, bool)
    for s, e in zip(ms[ln >= 6], me[ln >= 6]):
        near[max(s - FAR, 0):min(e + FAR, n)] = True
    base = ok & ~dis & ~near
    exp = np.full(24, np.nan); exp_hi = exp.copy(); exp_lo = exp.copy()
    for h in range(24):
        m = base & (hour == h)
        if m.sum() >= 60:
            exp[h], exp_hi[h], exp_lo[h] = oor[m].mean(), hi[m].mean(), lo[m].mean()
    r["base_share"] = base.sum() / tot
    r["base_oor"] = 100 * oor[base].mean() if base.any() else np.nan
    for c, _, _ in CLS:
        for k in ("in_carried", "in_developed", "in_nolast", "in_hi", "in_lo", "n_out", "h_out"):
            r[f"{k}_{c}"] = 0.0
        for side in ("after", "before"):
            for g, _, _ in LAG:
                for k in ("n", "obs", "exc", "exc_hi", "exc_lo"):
                    r[f"{side}_{k}_{c}_{g}"] = 0.0
    for j, (s, e) in enumerate(zip(ms, me)):
        c = next(nm for nm, a0, a1 in CLS if a0 <= e - s < a1)
        r[f"n_out_{c}"] += 1; r[f"h_out_{c}"] += (e - s) / 12
        seg = slice(s, e)
        k_in = oor_in[seg].sum()
        pre = bg[max(s - 3, 0):s]
        pre = pre[np.isfinite(pre)]
        if not len(pre):
            r[f"in_nolast_{c}"] += k_in
        elif pre[-1] > 180 or pre[-1] < 70:
            r[f"in_carried_{c}"] += k_in
        else:
            r[f"in_developed_{c}"] += k_in
        r[f"in_hi_{c}"] += hi_in[seg].sum(); r[f"in_lo_{c}"] += lo_in[seg].sum()
        nxt = ms[j + 1] if j + 1 < len(ms) else n
        prv = me[j - 1] if j else 0
        for g, a0, a1 in LAG:
            for side, lo_i, hi_i in (("after", e + a0, min(e + a1, nxt)), ("before", max(s - a1, prv), s - a0)):
                if hi_i <= lo_i:
                    continue
                m = np.zeros(n, bool); m[max(lo_i, 0):max(hi_i, 0)] = True
                m &= ok & ~dis & np.isfinite(exp[hour])
                if not m.any():
                    continue
                key = f"{c}_{g}"
                r[f"{side}_n_{key}"] += m.sum(); r[f"{side}_obs_{key}"] += oor[m].sum()
                r[f"{side}_exc_{key}"] += oor[m].sum() - exp[hour[m]].sum()
                r[f"{side}_exc_hi_{key}"] += hi[m].sum() - exp_hi[hour[m]].sum()
                r[f"{side}_exc_lo_{key}"] += lo[m].sum() - exp_lo[hour[m]].sum()
    return r


def main() -> int:
    OUT.mkdir(exist_ok=True)
    aliases = sorted(p.stem for p in (BED / "panels").glob("*.pkl"))
    with ProcessPoolExecutor(12) as ex:
        rows = [x for x in ex.map(person, aliases, chunksize=8) if x]
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "per_person.csv", index=False)
    print(f"{len(aliases)} panels, {len(d)} people -> {OUT / 'per_person.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
