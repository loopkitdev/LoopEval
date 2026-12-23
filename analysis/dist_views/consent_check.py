#!/usr/bin/env python3
"""Do the 152 donor ids that return no `device_data` rows still hold a consent
record? (lesson 78's open question, authorized by Pete via TIDEPOOL-374.)

SCOPE IS DELIBERATELY NARROW and the limits are the point, not an inconvenience:
  * `prod.default.consent_records` ONLY. No join to seagull_profiles or
    patients, and no identity column from anything -- the table carries
    `ownerName` and `ageGroup` and neither is selected, because neither is
    needed to answer the question.
  * Presence, `status`, `type` and the grant/modify timestamps. Nothing else
    per person.
  * Output carries aliases. The id is a join key in memory and reaches no file.

THE CONTROL IS NOT OPTIONAL: the donors that DO resolve in device_data are known
positives and must come back present here. If they do not, the query is broken
and the absent ones say nothing -- which is the same failure that started this
thread, so the asked-versus-returned set difference is printed before any count.

Run:  python3 consent_check.py          (needs Databricks credentials)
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
import style as S                                  # noqa: E402
from loopeval_analysis.tidepool.conn import query   # noqa: E402

LOOP_EVAL = Path(os.path.expanduser("~/.loop-eval"))
CACHE = LOOP_EVAL / "trait-cohort"
MAPS = ("alias_map.json", "handsoff_alias_map.json", "grid_alias_map.json",
        "grid2_alias_map.json", "device_alias_map.json", "bddp_alias_map.json",
        "tir_alias_map.json")
EXTRA_MAPS = ("switch_v41", "ice", "rep_v33", "cycle_v32", "fieldexp", "d1sw",
              "twiist_v39")
# Columns selected, exhaustively. ownerName and ageGroup are NOT here on purpose.
COLS = ("status", "type", "grantorType", "version", "grantTime", "modifiedTime")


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
    ap.add_argument("--diagnosis", default="silence_diagnosis.csv",
                    help="the three-count scan, to split resolvers from the silent")
    ap.add_argument("--out", default="consent_check.csv")
    a = ap.parse_args()

    amap = _ids()
    if not amap:
        print("no alias maps on disk", file=sys.stderr)
        return 1
    ids = ",".join(f"'{u}'" for u in sorted(set(amap.values())))
    print(f"asking for {len(set(amap.values()))} distinct ids ({len(amap)} aliases)")

    df = query(f"""
        SELECT userId, {', '.join(COLS)}
        FROM prod.default.consent_records
        WHERE userId IN ({ids})""")
    print(f"consent_records returned {len(df)} rows")

    rev = {v: k for k, v in amap.items()}
    df["alias"] = df["userId"].map(rev)
    df = df.drop(columns=["userId"])            # the id stops here
    present = set(df["alias"].dropna())
    asked = set(amap)
    print(f"\n  asked {len(asked)} aliases, consent row present for {len(present)}, "
          f"absent for {len(asked - present)}")

    # --- the control: donors that DO resolve in device_data must be present here
    diag = S.OUT / a.diagnosis
    if diag.exists():
        dg = pd.read_csv(diag)
        resolvers = set(dg.loc[dg.n_all > 0, "alias"].dropna())
        silent = set(dg.loc[dg.n_all.eq(0), "alias"].dropna())
        rp = len(resolvers & present)
        sp = len(silent & present)
        print(f"\n  CONTROL -- donors that resolve in device_data: {len(resolvers)}, "
              f"of which consent row present {rp} ({100*rp/max(len(resolvers),1):.1f}%)")
        print(f"  the silent {len(silent)}: consent row present {sp} "
              f"({100*sp/max(len(silent),1):.1f}%)")
        if rp < 0.9 * len(resolvers):
            print("  *** CONTROL FAILED: the known positives are not coming back. "
                  "The query is broken and the absences mean NOTHING. ***")
        for name, grp in (("resolves", resolvers), ("silent", silent)):
            sub = df[df.alias.isin(grp)]
            if len(sub):
                print(f"\n  status vocabulary among '{name}':")
                print("   ", dict(sub.status.value_counts(dropna=False)))
    else:
        print(f"\n  {diag} absent -- run diagnose_silence.py first for the control")

    path = S.OUT / a.out
    df.sort_values("alias").to_csv(path, index=False)
    print(f"\nwrote {path} ({len(df)} rows, aliases only)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
