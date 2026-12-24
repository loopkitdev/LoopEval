#!/usr/bin/env python3
"""Why do 158 donors return no rows from a cbg query while holding 30-44k
readings in their own exports? (lesson 74 coverage hole, lesson 78.)

TWO CANDIDATE CAUSES, and the point of this script is that they are
INDISTINGUISHABLE from a re-run with the fixed expression:

  (a) the id does not resolve in the extract at all;
  (b) Tidepool's two `time` formats -- reading only `$.$date.$numberLong`
      gives an ISO-string row a NULL time, so it fails every window filter.

Both predict that a canonical-expression re-run recovers the donors, so a
successful re-run would be filed as confirmation of (b) whether or not (b) is
true. Three counts in one block separate them and can come back either way:

  n_all    = count(*)                     0 => the id does not resolve: cause (a)
  n_narrow = count(<narrow>)              0 while n_all > 0 => cause (b)
  n_canon  = count(<canonical>)           the fixed expression's reach

PRE-REGISTERED (eda lesson 78, written before the run): cause (b) predicts
recovery of the 17 Omnipod donors and NOT of the 29 silent twiist ones. If
everything returns, the "all-or-nothing per donor" reading is wrong.

One aggregate block, no time filter in the WHERE -- a time filter is the thing
under test -- with the window counted by conditional aggregation instead.

Run:  python3 diagnose_silence.py          (needs Databricks credentials)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S                                            # noqa: E402
from loopeval_analysis.tidepool.conn import query            # noqa: E402
from loopeval_analysis.tidepool.etl import T_MS as T_CANON   # noqa: E402

LOOP_EVAL = Path(os.path.expanduser("~/.loop-eval"))
CACHE = LOOP_EVAL / "trait-cohort"
MAPS = ("alias_map.json", "handsoff_alias_map.json", "grid_alias_map.json",
        "grid2_alias_map.json", "device_alias_map.json", "bddp_alias_map.json",
        "tir_alias_map.json")
EXTRA_MAPS = ("switch_v41", "ice", "rep_v33", "cycle_v32", "fieldexp", "d1sw",
              "twiist_v39")
TBL = os.environ.get("TIDEPOOL_TABLE") or "prod.default.device_data"
T_NARROW = "CAST(get_json_object(time,'$.$date.$numberLong') AS BIGINT)"


def _ids() -> dict[str, str]:
    out: dict[str, str] = {}
    for f in MAPS:
        p = CACHE / f
        if p.exists():
            out.update(json.loads(p.read_text()))
    for d in EXTRA_MAPS:
        p = LOOP_EVAL / d / "alias_map.json"
        if p.exists():
            out.update(json.loads(p.read_text()))
    # One PERSON can sit in several maps under different aliases: 888 aliases held
    # 737 distinct ids on 2026-12-23. A result joined back through {id: alias} then
    # gives the data to one alias and reports the others as returning nothing, which
    # is how 151 people were published as missing from the warehouse (eda L78, L81).
    # Keep the first alias per id and say how many were folded.
    one: dict[str, str] = {}
    held = set()
    for a, u in out.items():
        if u not in held:
            held.add(u)
            one[a] = u
    if len(one) != len(out):
        print(f"{len(out)} aliases hold {len(one)} distinct ids: "
              f"{len(out) - len(one)} duplicate aliases folded into the first alias per id")
    assert len(one) == len(set(one.values()))
    return one


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2026-04-01")
    ap.add_argument("--end", default="2026-10-07")
    ap.add_argument("--out", default="silence_diagnosis.csv")
    a = ap.parse_args()
    lo = int(pd.Timestamp(a.start, tz="UTC").timestamp() * 1000)
    hi = int(pd.Timestamp(a.end, tz="UTC").timestamp() * 1000)

    amap = _ids()
    ids = ",".join(f"'{u}'" for u in amap.values())
    if not ids:
        print("no alias maps on disk", file=sys.stderr)
        return 1
    print(f"{len(amap)} donors; window {a.start} -> {a.end} counted, not filtered")

    df = query(f"""
        SELECT _userId,
               count(*)                                        AS n_all,
               count({T_NARROW})                               AS n_narrow,
               count({T_CANON})                                AS n_canon,
               sum(CASE WHEN {T_NARROW} >= {lo} AND {T_NARROW} < {hi}
                        THEN 1 ELSE 0 END)                     AS n_win_narrow,
               sum(CASE WHEN {T_CANON}  >= {lo} AND {T_CANON}  < {hi}
                        THEN 1 ELSE 0 END)                     AS n_win_canon
        FROM {TBL}
        WHERE type='cbg' AND _userId IN ({ids})
        GROUP BY 1""")

    df["alias"] = df["_userId"].map({v: k for k, v in amap.items()})
    df = df.drop(columns=["_userId"])                 # the id stops here
    missing = sorted(set(amap) - set(df["alias"].dropna()))
    for m in missing:                                  # cause (a), explicitly
        df = pd.concat([df, pd.DataFrame([{"alias": m, "n_all": 0, "n_narrow": 0,
                                           "n_canon": 0, "n_win_narrow": 0,
                                           "n_win_canon": 0}])], ignore_index=True)
    path = S.OUT / a.out
    df.sort_values("alias").to_csv(path, index=False)
    print(f"wrote {path}: {len(df)} donors\n")

    z = df[df.n_all.eq(0)]
    f = df[(df.n_all > 0) & df.n_narrow.eq(0)]
    w = df[(df.n_all > 0) & (df.n_narrow > 0) & df.n_win_narrow.eq(0) & (df.n_win_canon > 0)]
    print(f"  (a) id does not resolve, n_all = 0            : {len(z):4d}")
    print(f"  (b) rows exist, narrow reads none of them      : {len(f):4d}")
    print(f"  (b') rows exist, narrow reads some but none in : {len(w):4d}")
    print(f"       the window while canonical does")
    print(f"  neither, returns rows in window under narrow   : "
          f"{len(df) - len(z) - len(f) - len(w):4d}")
    tot_n, tot_c = int(df.n_win_narrow.sum()), int(df.n_win_canon.sum())
    print(f"\n  in-window rows: narrow {tot_n:,}  canonical {tot_c:,}  "
          f"(+{tot_c - tot_n:,}, {100 * (tot_c / tot_n - 1) if tot_n else float('nan'):.2f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
