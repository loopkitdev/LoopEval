#!/usr/bin/env python3
"""5-min panels for the broad bed (the same construction as build.py's, from local exports).

One panel per eligible donor in ~/.loop-eval/broad_bed/weights.csv, from its export set,
clipped to the common window 2026-06-01 -> 2026-10-07. Panels go to
~/.loop-eval/broad_bed/panels/<alias>.pkl (aliases are unique across sets: i/x/e/cy prefixes).

Local time (tod_min, dow) uses the per-donor UTC offset in broad_bed/utc_offsets.csv
(alias, utc_offset_h). That file comes from the M1 models' utcOffsetMin, which matches the
export's scheduleTimeZoneIdentifier on all 197 donors that carry one. Quiet-hours inference
(dists.infer_utc_offset, as build.py does) is right to the hour for only 17% of donors here and
is used only for a donor the file does not cover; panel.attrs["tz_source"] says which.
Run:  nice -n 10 python3 broad_panels.py
      python3 broad_panels.py --offsets-from <dir of M1 model json>   (writes utc_offsets.csv)
      python3 broad_panels.py --retime     (rewrites tod_min/dow in existing panels)
"""
from __future__ import annotations

import glob
import json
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


OFFSETS = BED / "utc_offsets.csv"


def offsets() -> dict:
    if not OFFSETS.exists():
        return {}
    o = pd.read_csv(OFFSETS)
    return dict(zip(o.alias, o.utc_offset_h))


def offsets_from(models_dir: str) -> int:
    rows = []
    for f in sorted(glob.glob(os.path.join(models_dir, "*.json"))):
        m = json.load(open(f)).get("curve", {}).get("utcOffsetMin")
        if m is not None:
            rows.append((Path(f).stem, float(m) / 60))
    pd.DataFrame(rows, columns=["alias", "utc_offset_h"]).to_csv(OFFSETS, index=False)
    print(f"{len(rows)} offsets -> {OFFSETS}")
    return 0


def retime() -> int:
    off = offsets()
    n = miss = 0
    for f in sorted((BED / "panels").glob("*.pkl")):
        p = pd.read_pickle(f)
        if f.stem not in off:
            p.attrs["tz_source"] = "inferred"
            miss += 1
        else:
            local = p.index + pd.Timedelta(hours=off[f.stem])
            p["tod_min"] = local.hour * 60 + local.minute
            p["dow"] = local.dayofweek
            p.attrs["utc_offset_h"] = off[f.stem]
            p.attrs["tz_source"] = "m1"
            n += 1
        p.to_pickle(f)
    print(f"retimed {n} panels; {miss} keep the inferred offset")
    return 0


def one(job: tuple) -> tuple:
    st, alias = job
    out = BED / "panels" / f"{alias}.pkl"
    if out.exists():
        return alias, "cached", None
    try:
        ds = D.bddp_datasets(str(HOME / ROOT[st]), aliases=[alias])[0]
        known = offsets()
        off = known[alias] if alias in known else D.infer_utc_offset(ds.doses_path, ds.carbs_path)[0]
        ds.utc_offset_h = off
        p = D.build_panel(ds, start=W0, end=W1)
        p.attrs["tz_source"] = "m1" if alias in known else "inferred"
        p.to_pickle(out)
        return alias, "ok", off
    except Exception as ex:                           # noqa: BLE001
        return alias, f"{type(ex).__name__} {ex}", None


def main() -> int:
    if "--offsets-from" in sys.argv:
        return offsets_from(sys.argv[sys.argv.index("--offsets-from") + 1])
    if "--retime" in sys.argv:
        return retime()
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
