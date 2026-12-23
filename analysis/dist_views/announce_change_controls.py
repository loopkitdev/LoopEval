#!/usr/bin/env python3
"""Matched pseudo-changes for announce_change.py's donors, and the handoff table.

For each donor whose announcing dropped, stopped or rose, draw the K nearest splits from
STABLE announcers (one per control donor): split date within 7 days, then nearest on the
before-window time in range. The same before/after machinery runs on both, so a change in
the matched controls is what the windows alone produce. A second pass on stable donors
only (each stable donor's middle split, matched the same way against the others) is the
must-be-zero check on the matching itself.

Reads/writes ~/.loop-eval/broad_bed/announce_change/. Run after announce_change.py.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(os.path.expanduser("~/.loop-eval/broad_bed/announce_change"))
K = 10
OUTC = ["tir", "t70", "t54", "t180", "mean_bg", "tdd", "man_n", "ent", "unann_rises", "meal_rises"]


def match(row, C: pd.DataFrame) -> pd.DataFrame:
    c = C[(C.alias != row.alias) & ((C.split - row.split).abs() <= pd.Timedelta(days=7))].copy()
    c["dist"] = (c.b_tir - row.b_tir).abs()
    c = c.sort_values("dist").drop_duplicates("alias").head(K)
    return c


def deltas(P: pd.DataFrame, C: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in P.itertuples():
        c = match(r, C)
        o = dict(alias=r.alias, n_ctrl=len(c), ctrl_b_tir=c.b_tir.mean(), ctrl_dist_max=c.dist.max())
        for k in OUTC:
            o[f"d_{k}"] = getattr(r, f"a_{k}") - getattr(r, f"b_{k}")
            o[f"ctrl_d_{k}"] = (c[f"a_{k}"] - c[f"b_{k}"]).mean()
        o["ctrl_sd_d_tir"] = (c.a_tir - c.b_tir).std()
        rows.append(o)
    return pd.DataFrame(rows)


def main() -> int:
    P = pd.read_csv(OUT / "people.csv", parse_dates=["split"])
    C = pd.read_csv(OUT / "controls.csv", parse_dates=["split"])
    P["kind"] = P.kind.fillna("")
    ev = P[P.kind.isin(["stopped", "dropped", "rose"])].copy()
    D = deltas(ev, C)
    ev = ev.merge(D, on="alias")
    # flags a reader needs before using a donor as a no-entry case
    ev["keeps_bolusing"] = ev.a_man_n > 0.5 * ev.b_man_n
    ev["strategy_changed"] = (ev.a_mode_bolus - ev.b_mode_bolus).abs() > 0.3
    ev["settings_moved"] = ((ev.isf_ratio - 1).abs() > 0.1) | ((ev.cr_ratio - 1).abs() > 0.1) | \
                           ((ev.basal_ratio - 1).abs() > 0.1)
    ev["tdd_moved"] = (ev.a_tdd / ev.b_tdd - 1).abs() > 0.2
    ev["rises_not_up"] = ev.a_meal_rises < 0.8 * ev.b_meal_rises      # eating may have changed
    ev.to_csv(OUT / "events.csv", index=False)

    # must-be-zero: stable donors' own middle split, matched against other stable donors
    mid = C.sort_values("split").groupby("alias").apply(lambda g: g.iloc[len(g) // 2]).reset_index(drop=True)
    rng = np.random.default_rng(0)
    mid = mid.iloc[rng.permutation(len(mid))[:200]]
    Z = deltas(mid, C)
    z = Z.d_tir - Z.ctrl_d_tir
    print(f"must-be-zero, {len(Z)} stable donors: matched difference in dTIR mean {z.mean():+.3f} "
          f"sd {z.std():.3f} se {z.std() / np.sqrt(len(z)):.3f}")
    for k in ("stopped", "dropped", "rose"):
        e = ev[ev.kind == k]
        x = e.d_tir - e.ctrl_d_tir
        print(f"{k:8s} n={len(e):2d}  dTIR mean {e.d_tir.mean():+.2f}  matched controls {e.ctrl_d_tir.mean():+.2f}  "
              f"difference {x.mean():+.2f} (sd {x.std():.2f}, range {x.min():+.1f} to {x.max():+.1f})")
    cols = ["alias", "kind", "split", "b_ent", "a_ent", "d_tir", "ctrl_d_tir", "d_t70", "ctrl_d_t70",
            "d_tdd", "keeps_bolusing", "strategy_changed", "settings_moved", "tdd_moved", "rises_not_up"]
    print(ev.sort_values(["kind", "alias"])[cols].round(2).to_string(index=False))
    clean = ev[ev.kind.isin(["stopped", "dropped"]) & ~ev.keeps_bolusing & ~ev.strategy_changed
               & ~ev.settings_moved & ~ev.rises_not_up]
    print(f"\nno flag among keeps_bolusing / strategy_changed / settings_moved / rises_not_up: "
          f"{len(clean)} of {int(ev.kind.isin(['stopped', 'dropped']).sum())}: {sorted(clean.alias)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
