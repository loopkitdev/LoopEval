#!/usr/bin/env python3
"""Weighted tables from disruption_split.py's per-person file. Prints; writes nothing."""
import os
import numpy as np
import pandas as pd

B = os.path.expanduser("~/.loop-eval/broad_bed/")
d = pd.read_csv(B + "disruption_split/per_person.csv")
c = pd.read_csv(B + "context_loss/per_person.csv")[["alias", "w", "dosing", "pts_disruption"]]
d = d.merge(c, on="alias", how="inner")
w = d.w / d.w.sum()
wm = lambda x: float((x.fillna(0) * w).sum())                # noqa: E731
CLS = ["lt30", "30to120", "2to6h", "ge6h"]; LAG = ["0to1", "1to2", "2to4", "4to6"]
print(f"people {len(d)} | control: context_loss weighted mean {wm(d.pts_disruption):.3f}, "
      f"recomputed inside {wm(d.pts_inside_raw):.3f}, max per-person |diff| "
      f"{(d.pts_disruption - d.pts_inside_raw).abs().max():.4f}")
pts = lambda col: 100 * d[col] / d.n                         # noqa: E731
print("\nINSIDE the flag, weighted points of time in range, by outage length")
print(f"{'class':9s} {'outages/d':>9s} {'hours/d':>8s} {'carried':>8s} {'developed':>9s} {'no prior':>8s} {'total':>7s} {'high':>6s} {'low':>6s}")
T = np.zeros(6)
for k in CLS:
    v = [wm(pts(f"in_carried_{k}")), wm(pts(f"in_developed_{k}")), wm(pts(f"in_nolast_{k}"))]
    hl = [wm(pts(f"in_hi_{k}")), wm(pts(f"in_lo_{k}"))]
    print(f"{k:9s} {wm(d[f'n_out_{k}'] / (d.n / 288)):9.2f} {wm(d[f'h_out_{k}'] / (d.n / 288)):8.2f} "
          f"{v[0]:8.2f} {v[1]:9.2f} {v[2]:8.2f} {sum(v):7.2f} {hl[0]:6.2f} {hl[1]:6.2f}")
    T += np.array(v + [sum(v)] + hl)
print(f"{'all':9s} {'':9s} {'':8s} {T[0]:8.2f} {T[1]:9.2f} {T[2]:8.2f} {T[3]:7.2f} {T[4]:6.2f} {T[5]:6.2f}")
for side in ("after", "before"):
    print(f"\nEXCESS out-of-range {side.upper()} an outage, weighted points, by outage length and hours {side}")
    print(f"{'class':9s} " + " ".join(f"{g:>7s}" for g in LAG) + f" {'0-6 h':>7s} {'high':>7s} {'low':>7s} {'hours/d':>8s}")
    tot = 0
    for k in CLS:
        v = [wm(pts(f"{side}_exc_{k}_{g}")) for g in LAG]
        h = sum(wm(pts(f"{side}_exc_hi_{k}_{g}")) for g in LAG); l = sum(wm(pts(f"{side}_exc_lo_{k}_{g}")) for g in LAG)
        hrs = wm(sum(d[f"{side}_n_{k}_{g}"] for g in LAG) / 12 / (d.n / 288))
        print(f"{k:9s} " + " ".join(f"{x:7.2f}" for x in v) + f" {sum(v):7.2f} {h:7.2f} {l:7.2f} {hrs:8.2f}")
        if k != "lt30":
            tot += sum(v)
    print(f"outages >= 30 min, 0-6 h: {tot:.2f}")
ge = [k for k in CLS if k != "lt30"]
a = sum(pts(f"after_exc_{k}_{g}") for k in ge for g in LAG); b = sum(pts(f"before_exc_{k}_{g}") for k in ge for g in LAG)
ins = d.pts_inside_raw
print(f"\nper person, outages >= 30 min: after-excess weighted mean {wm(a):.2f}, before-excess {wm(b):.2f}, after minus before {wm(a - b):+.2f}")
o = np.argsort(a.to_numpy()); cw = np.cumsum(w.to_numpy()[o])
q = lambda p: float(a.to_numpy()[o][np.searchsorted(cw, p)])  # noqa: E731
print(f"after-excess weighted quantiles: median {q(.5):.2f}, p75 {q(.75):.2f}, p90 {q(.9):.2f}, p95 {q(.95):.2f}")
print("by bolus-frequency group (weighted within group): inside / after-excess / before-excess")
for g, x in d.groupby("dosing"):
    ww = x.w / x.w.sum()
    print(f"  {g:5s} n={len(x):4d}  {float((ins[x.index] * ww).sum()):.2f} / {float((a[x.index] * ww).sum()):.2f} / {float((b[x.index] * ww).sum()):.2f}")
print(f"baseline: share of readings > 6 h from any outage >= 30 min, weighted mean {wm(d.base_share):.2f}; "
      f"baseline out-of-range {wm(d.base_oor):.1f}%")
