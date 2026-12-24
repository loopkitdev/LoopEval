#!/usr/bin/env python3
"""Donors who changed dosing strategy inside their own record, with matched controls.

TIDEPOOL-383, first pass on local exports (broad bed panels, 2026-06-01 -> 2026-10-07).
Uses announce_change.py's per-day table, so a day qualifies only with CGM, Loop decisions
and dose records present.

  switch day    least-squares two-level split of the daily share of decisions in
                automatic-bolus mode; >= 28 qualifying days each side, 3 days either side excluded
  to_bolus      before <= 0.10, after >= 0.90        to_temp: the mirror
  stable        share <= 0.02 or >= 0.98 on every qualifying day: the control pools
  controls      10 stable people on the switcher's STARTING strategy, one split each, split
                date within 7 days, nearest before-window time in range

Writes ~/.loop-eval/broad_bed/strategy_switch/{switchers.csv, summary.txt} (aliases only).
Run:  nice -n 10 python3 strategy_switch.py
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import announce_change as AC                                 # noqa: E402

OUT = AC.BED / "strategy_switch"
MIN_DAYS, MARGIN, K = 28, 3, 10
OUTC = ["tir", "t70", "t54", "t180", "mean_bg", "tdd", "man_n", "man_u", "ent", "grams"]


def table(o: pd.DataFrame) -> pd.DataFrame:
    days = o.day.to_numpy()
    rows = []
    for j in range(len(o)):
        s = days[j]
        b = o[(o.day < s - np.timedelta64(MARGIN, "D")) & o.qual]
        a = o[(o.day >= s + np.timedelta64(MARGIN, "D")) & o.qual]
        if len(b) < MIN_DAYS or len(a) < MIN_DAYS:
            continue
        sse = ((b.mode_bolus - b.mode_bolus.mean()) ** 2).sum() + ((a.mode_bolus - a.mode_bolus.mean()) ** 2).sum()
        late, early = b.tail(14), b.iloc[:-14]
        dev = 100 * late.n_tir.sum() / late.n.sum() - 100 * early.n_tir.sum() / early.n.sum()
        rows.append(dict(alias=o.alias.iat[0], split=pd.Timestamp(s), sse=sse,
                         **{f"b_{k}": v for k, v in AC.window(b).items()},
                         **{f"a_{k}": v for k, v in AC.window(a).items()},
                         b_late_minus_early_tir=dev,
                         isf_ratio=a.isf.mean() / b.isf.mean(), cr_ratio=a.cr.mean() / b.cr.mean(),
                         basal_ratio=a.basal_sched.mean() / b.basal_sched.mean(),
                         target_delta=a.target_lo.mean() - b.target_lo.mean()))
    return pd.DataFrame(rows)


def person(alias: str):
    o = AC.daily(alias)
    if o is None or o.qual.sum() < 2 * MIN_DAYS:
        return None
    q = o[o.qual]
    sp = table(o)
    if not len(sp):
        return None
    lo, hi = q.mode_bolus.min(), q.mode_bolus.max()
    if hi <= 0.02:
        return "stable_temp", sp
    if lo >= 0.98:
        return "stable_bolus", sp
    best = sp.loc[[sp.sse.idxmin()]].copy()
    b, a = best.b_mode_bolus.iat[0], best.a_mode_bolus.iat[0]
    kind = "to_bolus" if (b <= 0.1 and a >= 0.9) else "to_temp" if (b >= 0.9 and a <= 0.1) else "mixed"
    # days on the minority strategy, to tell one switch from several
    best["days_bolus"] = int((q.mode_bolus > 0.5).sum()); best["days_temp"] = int((q.mode_bolus <= 0.5).sum())
    best["flips"] = int((np.diff((q.mode_bolus > 0.5).astype(int)) != 0).sum())
    return kind, best


def matched(ev: pd.DataFrame, C: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in ev.itertuples():
        c = C[(C.alias != r.alias) & ((C.split - r.split).abs() <= pd.Timedelta(days=7))].copy()
        c["dist"] = (c.b_tir - r.b_tir).abs()
        c = c.sort_values("dist").drop_duplicates("alias").head(K)
        o = dict(alias=r.alias, n_ctrl=len(c), ctrl_dist_max=c.dist.max())
        for k in OUTC:
            o[f"d_{k}"] = getattr(r, f"a_{k}") - getattr(r, f"b_{k}")
            o[f"ctrl_d_{k}"] = (c[f"a_{k}"] - c[f"b_{k}"]).mean()
        rows.append(o)
    return pd.DataFrame(rows)


def line(name, x):
    x = x.dropna()
    se = x.std() / np.sqrt(len(x)) if len(x) > 1 else np.nan
    return f"  {name:10s} mean {x.mean():+7.2f} ± {se:5.2f}  median {x.median():+7.2f}  range {x.min():+.1f} to {x.max():+.1f}"


def main() -> int:
    OUT.mkdir(exist_ok=True)
    aliases = sorted(p.stem for p in (AC.BED / "panels").glob("*.pkl"))
    with ProcessPoolExecutor(12) as ex:
        res = list(ex.map(person, aliases, chunksize=8))
    got = [r for r in res if r is not None]
    kinds = pd.Series([k for k, _ in got]).value_counts()
    L = [f"{len(aliases)} panels | {len(got)} with an admissible split | " + ", ".join(f"{k} {v}" for k, v in kinds.items())]
    pool = {k: pd.concat([t for kk, t in got if kk == k], ignore_index=True) for k in ("stable_temp", "stable_bolus")}
    ev = pd.concat([t.assign(kind=k) for k, t in got if k in ("to_bolus", "to_temp", "mixed")], ignore_index=True)
    out = []
    for k, start in (("to_bolus", "stable_temp"), ("to_temp", "stable_bolus")):
        e = ev[ev.kind == k]
        if len(e):
            out.append(e.merge(matched(e, pool[start]), on="alias"))
    S_ = pd.concat(out, ignore_index=True)
    S_["settings_moved"] = ((S_.isf_ratio - 1).abs() > 0.1) | ((S_.cr_ratio - 1).abs() > 0.1) | ((S_.basal_ratio - 1).abs() > 0.1)
    S_["target_moved"] = S_.target_delta.abs() > 2
    S_["behavior_moved"] = ((S_.a_ent / S_.b_ent.where(S_.b_ent > 0) - 1).abs() > 0.3) | \
                           ((S_.a_man_n / S_.b_man_n.where(S_.b_man_n > 0) - 1).abs() > 0.3)
    S_.to_csv(OUT / "switchers.csv", index=False)
    ev[ev.kind == "mixed"].to_csv(OUT / "mixed.csv", index=False)
    # must-be-zero: stable people against other stable people on the same strategy
    rng = np.random.default_rng(0)
    for nm, C in pool.items():
        mid = pd.DataFrame([g.sort_values("split").iloc[len(g) // 2] for _, g in C.groupby("alias")])
        mid = mid.iloc[rng.permutation(len(mid))[:150]]
        Z = matched(mid, C)
        for k in ("tir", "t70"):
            z = Z[f"d_{k}"] - Z[f"ctrl_d_{k}"]
            L.append(f"must-be-zero {nm} ({len(Z)} people, {C.alias.nunique()} in pool) {k}: {z.mean():+.3f} ± {z.std() / np.sqrt(len(z)):.3f}, sd {z.std():.2f}")
    for k in ("to_bolus", "to_temp"):
        e = S_[S_.kind == k]
        for lab, x in (("all", e), ("no flag", e[~e.settings_moved & ~e.target_moved & ~e.behavior_moved])):
            L.append(f"\n{k}, {lab}: n = {len(x)}   (switcher change minus matched-control change)")
            for o_ in ("tir", "t70", "t54", "mean_bg", "tdd"):
                L.append(line(o_, x[f"d_{o_}"] - x[f"ctrl_d_{o_}"]))
            L.append(line("raw dTIR", x.d_tir)); L.append(line("ctrl dTIR", x.ctrl_d_tir))
            L.append(line("pre-trend", x.b_late_minus_early_tir))
        L.append(f"  flags: settings {int(e.settings_moved.sum())}, target {int(e.target_moved.sum())}, behavior {int(e.behavior_moved.sum())} of {len(e)}")
    txt = "\n".join(L)
    (OUT / "summary.txt").write_text(txt + "\n")
    print(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
