#!/usr/bin/env python3
"""5-min panels for the broad bed (the same construction as build.py's, from local exports).

One panel per eligible donor in ~/.loop-eval/broad_bed/weights.csv, from its export set,
clipped to the common window 2026-06-01 -> 2026-10-07. The local offset is inferred from
quiet hours exactly as build.py does. Panels go to ~/.loop-eval/broad_bed/panels/<alias>.pkl
(aliases are unique across sets: i/x/e/cy prefixes).
Run:  nice -n 10 python3 broad_panels.py
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from loopeval_analysis import dists as D                     # noqa: E402

HOME = Path(os.path.expanduser("~/.loop-eval"))
BED = HOME / "broad_bed"
ROOT = {"pilot": "ice_v33/full", "x": "ice_x32/full", "e": "ice_e32/full", "cycle": "cycle_v32/full"}
W0, W1 = "2026-06-01", "2026-10-07"


def one(job: tuple) -> tuple:
    st, alias = job
    out = BED / "panels" / f"{alias}.pkl"
    if out.exists():
        return alias, "cached", None
    try:
        ds = D.bddp_datasets(str(HOME / ROOT[st]), aliases=[alias])[0]
        off, conf = D.infer_utc_offset(ds.doses_path, ds.carbs_path)
        ds.utc_offset_h = off
        p = D.build_panel(ds, start=W0, end=W1)
        p.to_pickle(out)
        return alias, "ok", off
    except Exception as ex:                           # noqa: BLE001
        return alias, f"{type(ex).__name__} {ex}", None


def main() -> int:
    (BED / "panels").mkdir(exist_ok=True)
    w = pd.read_csv(BED / "weights.csv")
    jobs = list(zip(w.set, w.alias))
    with ProcessPoolExecutor(6) as ex:
        res = list(ex.map(one, jobs, chunksize=2))
    bad = [r for r in res if r[1] not in ("ok", "cached")]
    pd.DataFrame([r for r in res if r[1] == "ok"], columns=["alias", "status", "utc_offset_h"]).to_csv(
        BED / "panel_offsets.csv", index=False)
    print(f"{len(res) - len(bad)} panels, {len(bad)} failed")
    for r in bad[:10]:
        print("  ", r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
