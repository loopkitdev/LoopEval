#!/usr/bin/env python3
"""Does a day label built from decision records alone find the same strategy switchers? (TIDEPOOL-383)

The warehouse scan (pull_strategy_days.py) returns, per donor and UTC day, the number of Loop
decisions, how many recommended an automatic bolus, and the highest recommended temp rate. This
builds the same three numbers from the local exports' decision_times.csv, applies the switcher
rule of strategy_switch.py to them (least-squares split, 28 labelled days each side, 3 days
either side excluded, before <= 0.10 and after >= 0.90), and compares with the people
strategy_switch.py found using the full rule.

  labelled day   144+ decisions and at least one recommendation
  bolus day      any decision recommending an automatic bolus; otherwise a temp-basal day

Result on the broad bed, 2026-12-30: all 37 one-way switchers recovered with the same direction,
split day -6 to +1 days from the full rule's; 8 more proposed among people with panels, all of
which the full rule rejects (6 it calls mixed, 2 have no admissible split).

Run:  nice -n 10 python3 strategy_proxy_check.py
"""
from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HOME = Path(os.environ.get("LOOPEVAL_HOME", os.path.expanduser("~/.loop-eval")))
BED = HOME / "broad_bed"
ROOT = {"pilot": "ice_v33/full", "x": "ice_x32/full", "e": "ice_e32/full", "cycle": "cycle_v32/full"}
MIN_DAYS, MARGIN = 28, 3


def local_days(arg) -> pd.DataFrame | None:
    alias, root = arg
    f = HOME / root / alias / "decision_times.csv"
    if not f.exists():
        return None
    dt = pd.read_csv(f, usecols=["t", "rec_bolus", "rec_rate"])
    day = pd.to_datetime(dt.t, format="ISO8601", utc=True).dt.floor("1D").dt.tz_localize(None)
    o = (dt.assign(day=day, b=dt.rec_bolus.fillna(0) > 0).groupby("day")
         .agg(dec=("t", "size"), n_bolus=("b", "sum"), max_rate=("rec_rate", "max")).reset_index())
    o.insert(0, "who", alias)
    return o


def classify(days: pd.DataFrame) -> pd.DataFrame:
    """days: who, day, dec, n_bolus, max_rate -> one row per person: kind, split."""
    d = days[(days.dec >= 144) & ((days.n_bolus > 0) | (days.max_rate.fillna(0) > 0))]
    rows = []
    for who, o in d.sort_values("day").groupby("who"):
        t, m = o.day.to_numpy(), (o.n_bolus > 0).to_numpy(float)
        best = None
        for s in t:
            b, a = m[t < s - np.timedelta64(MARGIN, "D")], m[t >= s + np.timedelta64(MARGIN, "D")]
            if len(b) < MIN_DAYS or len(a) < MIN_DAYS:
                continue
            sse = ((b - b.mean()) ** 2).sum() + ((a - a.mean()) ** 2).sum()
            if best is None or sse < best[0]:
                best = (sse, s, b.mean(), a.mean())
        if best is None:
            continue
        _, s, b, a = best
        kind = ("stable_temp" if m.max() == 0 else "stable_bolus" if m.min() == 1 else
                "to_bolus" if (b <= 0.1 and a >= 0.9) else "to_temp" if (b >= 0.9 and a <= 0.1) else "mixed")
        rows.append(dict(who=who, kind=kind, split=pd.Timestamp(s), days=len(o)))
    return pd.DataFrame(rows)


def main() -> int:
    sets = pd.read_csv(BED / "measures.csv").set_index("alias")["set"]
    with ProcessPoolExecutor(8) as ex:
        got = [x for x in ex.map(local_days, [(a, ROOT[s]) for a, s in sets.items()], chunksize=8) if x is not None]
    p = classify(pd.concat(got))
    print(f"{len(got)} people with decision records; label-only classes: {p.kind.value_counts().to_dict()}")
    full = pd.read_csv(BED / "strategy_switch" / "switchers.csv", usecols=["alias", "split", "kind"])
    j = full.merge(p, left_on="alias", right_on="who", how="left", suffixes=("", "_label"))
    same = int((j.kind == j.kind_label).sum())
    off = (j.split_label - pd.to_datetime(j.split)).dt.days
    print(f"full rule's one-way switchers: {len(full)}; label-only finds the same direction for {same}; "
          f"split day differs by {off.min():.0f} to {off.max():.0f} days")
    panels = {f.stem for f in (BED / "panels").glob("*.pkl")}
    extra = p[p.kind.isin(["to_bolus", "to_temp"]) & ~p.who.isin(full.alias) & p.who.isin(panels)]
    mixed = set(pd.read_csv(BED / "strategy_switch" / "mixed.csv", usecols=["alias"]).alias)
    print(f"label-only switchers the full rule did not accept: {len(extra)} "
          f"({int(extra.who.isin(mixed).sum())} it calls mixed)")
    return 0 if same == len(full) else 1


if __name__ == "__main__":
    raise SystemExit(main())
