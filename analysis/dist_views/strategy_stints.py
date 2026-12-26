#!/usr/bin/env python3
"""People who alternate dosing strategy: automatic-bolus stints against temp-basal stints.

TIDEPOOL-383, second pass. Within-person, local exports (broad bed panels).

  stint      a run of qualifying days on one strategy (> 90 % or < 10 % of Loop decisions in
             bolus mode; other days break a run), >= 7 days, first and last day dropped
  person     kept with >= 14 stint-days on each strategy
  contrast   day-weighted outcome on bolus stints minus on temp stints, per person
  placebo    each alternator's stint calendar laid onto the 5 stable people (either
             strategy) nearest in whole-record time in range: must be zero

Writes ~/.loop-eval/broad_bed/strategy_switch/{stints.csv, stint_people.csv, stints_summary.txt}.
Run:  nice -n 10 python3 strategy_stints.py
"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import announce_change as AC                                 # noqa: E402

OUT = AC.BED / "strategy_switch"
MIN_STINT, MIN_EACH = 7, 14
KEEP = ["day", "qual", "mode_bolus", "n", "n_tir", "n_70", "n_54", "n_180", "sum_bg", "ins_u", "ent", "man_n", "grams"]
OUTC = ["tir", "t70", "t54", "mean_bg", "tdd", "ent", "man_n", "grams"]


def load(alias: str):
    o = AC.daily(alias)
    if o is None:
        return None
    o = o[KEEP].copy(); o.insert(0, "alias", alias)
    return o


def stints(o: pd.DataFrame) -> pd.DataFrame:
    """Label each day with a stint id and strategy, or -1."""
    lab = np.where(~o.qual.to_numpy(), -1, np.where(o.mode_bolus > 0.9, 1, np.where(o.mode_bolus < 0.1, 0, -1)))
    day = o.day.to_numpy()
    sid = np.full(len(o), -1); strat = np.full(len(o), -1)
    k, i = 0, 0
    while i < len(o):
        if lab[i] < 0:
            i += 1; continue
        j = i
        # consecutive calendar days, same label
        while j + 1 < len(o) and lab[j + 1] == lab[i] and (day[j + 1] - day[j]) == np.timedelta64(1, "D"):
            j += 1
        if j - i + 1 >= MIN_STINT:
            sid[i + 1:j] = k; strat[i + 1:j] = lab[i]; k += 1
        i = j + 1
    return o.assign(stint=sid, strat=strat)


def rates(x: pd.DataFrame) -> dict:
    n = x.n.sum(); k = len(x)
    return dict(days=k, tir=100 * x.n_tir.sum() / n, t70=100 * x.n_70.sum() / n, t54=100 * x.n_54.sum() / n,
                mean_bg=x.sum_bg.sum() / n, tdd=x.ins_u.sum() / k, ent=x.ent.sum() / k,
                man_n=x.man_n.sum() / k, grams=x.grams.sum() / k)


def contrast(x: pd.DataFrame) -> dict | None:
    b, t = x[x.strat == 1], x[x.strat == 0]
    if len(b) < MIN_EACH or len(t) < MIN_EACH or not b.n.sum() or not t.n.sum():
        return None
    rb, rt = rates(b), rates(t)
    return {**{f"d_{k}": rb[k] - rt[k] for k in OUTC}, **{f"temp_{k}": rt[k] for k in OUTC},
            "days_bolus": len(b), "days_temp": len(t)}


def line(name, x):
    x = x.dropna()
    return (f"  {name:8s} mean {x.mean():+7.2f} ± {x.std() / np.sqrt(len(x)):5.2f}  median {x.median():+7.2f}  "
            f"positive in {int((x > 0).sum())} of {len(x)}  range {x.min():+.1f} to {x.max():+.1f}")


def main() -> int:
    aliases = sorted(p.stem for p in (AC.BED / "panels").glob("*.pkl"))
    with ProcessPoolExecutor(12) as ex:
        D = [d for d in ex.map(load, aliases, chunksize=8) if d is not None]
    alt, stable, rows, srows = [], [], [], []
    for o in D:
        q = o[o.qual]
        if len(q) < 2 * MIN_EACH:
            continue
        if q.mode_bolus.max() <= 0.02 or q.mode_bolus.min() >= 0.98:
            stable.append(o); continue
        s = stints(o)
        c = contrast(s[s.stint >= 0])
        if c is None:
            continue
        n_st = s[s.stint >= 0].groupby("stint").strat.first()
        c.update(alias=o.alias.iat[0], stints_bolus=int((n_st == 1).sum()), stints_temp=int((n_st == 0).sum()),
                 first_is_bolus=int(n_st.iloc[0] == 1))
        rows.append(c); alt.append(s)
        for sid, g in s[s.stint >= 0].groupby("stint"):
            srows.append(dict(alias=o.alias.iat[0], stint=int(sid), strategy="bolus" if g.strat.iat[0] == 1 else "temp",
                              start=g.day.min().date(), **rates(g)))
    P = pd.DataFrame(rows); ST = pd.DataFrame(srows)
    P.to_csv(OUT / "stint_people.csv", index=False); ST.to_csv(OUT / "stints.csv", index=False)
    # placebo: alternators' calendars on stable people of similar whole-record time in range
    stir = pd.Series({o.alias.iat[0]: 100 * o[o.qual].n_tir.sum() / o[o.qual].n.sum() for o in stable})
    smap = {o.alias.iat[0]: o for o in stable}
    prow = []
    for s in alt:
        q = s[s.qual]; tir = 100 * q.n_tir.sum() / q.n.sum()
        cal = s.set_index("day")[["stint", "strat"]]
        for a in (stir - tir).abs().sort_values().index[:5]:
            o = smap[a].set_index("day")
            x = o.join(cal, how="inner").reset_index()
            x = x[(x.stint >= 0) & x.qual]
            c = contrast(x)
            if c:
                prow.append({**c, "alias": s.alias.iat[0], "ctrl": a})
    Z = pd.DataFrame(prow)
    zp = Z.groupby("alias")[[f"d_{k}" for k in OUTC]].mean()
    L = [f"{len(D)} people loaded | stable {len(stable)} | alternators with >= {MIN_EACH} stint-days on each strategy: {len(P)}",
         f"stints per person: bolus median {P.stints_bolus.median():.0f}, temp median {P.stints_temp.median():.0f}; "
         f"stint-days median bolus {P.days_bolus.median():.0f}, temp {P.days_temp.median():.0f}; "
         f"people with >= 2 stints of each: {int(((P.stints_bolus >= 2) & (P.stints_temp >= 2)).sum())}; "
         f"first stint is bolus for {int(P.first_is_bolus.sum())} of {len(P)}",
         f"level on temp stints, median: TIR {P.temp_tir.median():.1f}, t70 {P.temp_t70.median():.2f}, t54 {P.temp_t54.median():.2f}",
         "\nautomatic-bolus stints minus temp-basal stints, per person"]
    L += [line(k, P[f"d_{k}"]) for k in OUTC]
    L.append(f"\nplacebo: the same calendars on stable people ({len(Z)} person-control pairs, averaged per alternator, {len(zp)} alternators)")
    L += [line(k, zp[f"d_{k}"]) for k in ("tir", "t70", "t54", "mean_bg")]
    L.append(f"  pair-level sd: tir {Z.d_tir.std():.2f}, t70 {Z.d_t70.std():.2f}, t54 {Z.d_t54.std():.2f}")
    m = P.set_index("alias").join(zp, rsuffix="_plc")
    L.append("\nalternator minus own placebo")
    L += [line(k, m[f"d_{k}"] - m[f"d_{k}_plc"]) for k in ("tir", "t70", "t54", "mean_bg")]
    two = P[(P.stints_bolus >= 2) & (P.stints_temp >= 2)]
    L.append(f"\npeople with >= 2 stints of each strategy (n {len(two)})")
    L += [line(k, two[f"d_{k}"]) for k in ("tir", "t70", "t54", "mean_bg", "tdd")]
    txt = "\n".join(L)
    (OUT / "stints_summary.txt").write_text(txt + "\n")
    print(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
