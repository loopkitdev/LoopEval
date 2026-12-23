#!/usr/bin/env python3
"""Per-donor engagement, wear and settings measures for the cohort, from source.

Everything the cohort justification reports is measured HERE, over one common
90-day window, and written to screen.csv so the rest of the pipeline joins to a
file rather than to whatever was last computed in a notebook. Three measurement
rules the source data forces (each changes who lands where):

  * A HealthKit-mirrored bolus loses its `automated` subtype, so mirrored rows
    are excluded — otherwise automation reads as user-initiated dosing.
  * CGM wear counts distinct five-minute SLOTS, not rows: duplicate uploads
    otherwise push coverage above 100%.
  * A settings change is an HOUR containing a content change, not a row —
    one editing session writes a row per schedule segment touched.

Run:  python3 screen_cohort.py            (needs Databricks credentials)
      python3 screen_cohort.py --map ~/.loop-eval/rep_v33/alias_map.json \
          --start 2026-04-01 --end 2026-10-07 --out screen_v33.csv
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S                                            # noqa: E402
from loopeval_analysis.tidepool.conn import query            # noqa: E402

CACHE = Path(os.path.expanduser("~/.loop-eval/trait-cohort"))
MAPS = ("alias_map.json", "handsoff_alias_map.json", "grid_alias_map.json",
        "grid2_alias_map.json", "device_alias_map.json", "bddp_alias_map.json",
        "tir_alias_map.json")
TBL = os.environ.get("TIDEPOOL_TABLE") or "prod.default.device_data"
# Tidepool stores `time` two ways and reading only the $numberLong form gives the
# other a NULL time, which then fails every window filter silently. Use the ETL's
# one definition rather than a local copy (eda lesson 78).
from loopeval_analysis.tidepool.etl import T_MS as T  # noqa: E402
V = ("COALESCE(CAST(get_json_object(value,'$.$numberDouble') AS DOUBLE),"
     "CAST(get_json_object(value,'$.$numberInt') AS DOUBLE)) * 18.0182")
NORM = ("COALESCE(CAST(get_json_object(normal,'$.$numberDouble') AS DOUBLE),"
        "CAST(get_json_object(normal,'$.$numberInt') AS DOUBLE))")
RATE = ("COALESCE(CAST(get_json_object(rate,'$.$numberDouble') AS DOUBLE),"
        "CAST(get_json_object(rate,'$.$numberInt') AS DOUBLE))")
DUR = ("COALESCE(CAST(get_json_object(duration,'$.$numberLong') AS DOUBLE),"
       "CAST(get_json_object(duration,'$.$numberInt') AS DOUBLE))")
START, END = 1775088000000, 1782864000000          # default 2026-04-02 .. 2026-07-01
SET_FIELDS = ["basalSchedules", "carbRatios", "insulinSensitivities", "bgTargets",
              "bgSafetyLimit"]
H = "md5(concat_ws('|', " + ", ".join(
    f"COALESCE(CAST({f} AS STRING),'')" for f in SET_FIELDS) + "))"


def _ids() -> dict[str, str]:
    out: dict[str, str] = {}
    for f in MAPS:
        p = CACHE / f
        if p.exists():
            out.update(json.loads(p.read_text()))
    return out


def _ms(day: str) -> int:
    return int(pd.Timestamp(day, tz="UTC").value // 1_000_000)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", help="one alias map (default: the trait-cohort maps)")
    ap.add_argument("--start", help="UTC day, inclusive")
    ap.add_argument("--end", help="UTC day, exclusive")
    ap.add_argument("--out", default="screen.csv", help="file name under the study's runs dir")
    a = ap.parse_args()
    amap = json.loads(Path(a.map).expanduser().read_text()) if a.map else _ids()
    start = _ms(a.start) if a.start else START
    end = _ms(a.end) if a.end else END
    DAYS = (end - start) / 86400000
    SLOTS = (end - start) / 300000.0
    ids = ",".join(f"'{u}'" for u in sorted(set(amap.values())))
    W = f"{T} >= {start} AND {T} < {end} AND _userId IN ({ids})"
    print(f"{len(set(amap.values()))} donor ids, window {DAYS:.0f} days")

    def go(label, q):
        t0 = time.time()
        print(f"  {label}…", end="", flush=True)
        d = query(q)
        print(f" {time.time() - t0:.0f} s", flush=True)
        for c in d.columns:
            if c not in ("_userId", "pump", "sensor"):
                d[c] = pd.to_numeric(d[c], errors="coerce")
        return d

    parts = [
        # Grouped by day first so the same single scan yields `cgm_days` (calendar
        # days, UTC, holding ANY reading -- Forlenza 2024's unit) and `cgm_days_220`
        # (days with >= 220 distinct five-minute slots). Slots nest inside days, so
        # the per-day distinct counts sum to the window's distinct count.
        go("glucose", f"""
        SELECT _userId, sum(n) AS n_cgm, sum(s) AS slots,
               count(*) AS cgm_days,
               sum(CASE WHEN s >= 220 THEN 1 ELSE 0 END) AS cgm_days_220,
               100*sum(n_tir)/sum(n) AS tir, 100*sum(n_70)/sum(n) AS t70,
               100*sum(n_54)/sum(n) AS t54, sum(sv)/sum(n) AS mean_bg,
               100*sqrt((sum(sv2) - sum(sv)*sum(sv)/sum(n)) / (sum(n) - 1))
                   / (sum(sv)/sum(n)) AS cv
        FROM (SELECT _userId, floor({T}/86400000) AS dy, count(*) AS n,
                     count(DISTINCT floor({T}/300000)) AS s,
                     sum(CASE WHEN {V} BETWEEN 70 AND 180 THEN 1 ELSE 0 END) AS n_tir,
                     sum(CASE WHEN {V} < 70 THEN 1 ELSE 0 END) AS n_70,
                     sum(CASE WHEN {V} < 54 THEN 1 ELSE 0 END) AS n_54,
                     sum({V}) AS sv, sum({V}*{V}) AS sv2
              FROM {TBL} WHERE type='cbg' AND {W} GROUP BY 1, 2)
        GROUP BY 1"""),
        go("boluses", f"""
        SELECT _userId,
               sum(CASE WHEN subType='normal' THEN 1 ELSE 0 END) AS n_manual,
               sum(CASE WHEN subType='automated' THEN 1 ELSE 0 END) AS n_auto,
               sum({NORM}) AS u_bolus
        FROM {TBL} WHERE type='bolus' AND {W}
          AND COALESCE(get_json_object(CAST(origin AS STRING),'$.name'),'')
              <> 'com.apple.HealthKit'
        GROUP BY 1"""),
        go("carb entries", f"""
        SELECT _userId, count(*) AS n_carb FROM {TBL}
        WHERE type='food' AND {W} GROUP BY 1"""),
        go("basal insulin", f"""
        SELECT _userId, sum({RATE} * {DUR} / 3600000.0) AS u_basal
        FROM {TBL} WHERE type='basal' AND {W} GROUP BY 1"""),
        go("closed-loop days", f"""
        SELECT _userId,
               count(DISTINCT date_trunc('DAY', from_unixtime({T}/1000))) AS loop_days
        FROM {TBL} WHERE type='dosingDecision' AND {W} GROUP BY 1"""),
        go("settings sessions", f"""
        SELECT _userId, count(DISTINCT hr) AS n_sessions FROM (
          SELECT _userId, date_trunc('HOUR', from_unixtime({T}/1000)) AS hr,
                 {H} AS h, LAG({H}) OVER (PARTITION BY _userId ORDER BY {T}) AS prev
          FROM {TBL} WHERE type='pumpSettings' AND {W}
            AND CAST(_active AS STRING) <> 'false')
        WHERE prev IS NOT NULL AND h <> prev GROUP BY 1"""),
        go("pump", f"""
        SELECT _userId, max(CASE
                 WHEN m RLIKE '(?i)sequel'    THEN 'twiist'
                 WHEN m RLIKE '(?i)insulet'   THEN 'Omnipod'
                 WHEN m RLIKE '(?i)medtronic' THEN 'Medtronic'
                 WHEN m RLIKE '(?i)medtrum'   THEN 'Medtrum' END) AS pump
        FROM (SELECT _userId, CAST(manufacturers AS STRING) AS m
              FROM {TBL} WHERE type='pumpSettings' AND {W})
        GROUP BY 1"""),
        go("sensor", f"""
        SELECT _userId, sensor FROM (
          SELECT _userId, sensor, row_number() OVER
                 (PARTITION BY _userId ORDER BY n DESC) AS rk FROM (
            SELECT _userId, count(*) AS n, CASE
                     WHEN d RLIKE '(?i)twiist'       THEN 'Libre 3'
                     WHEN d RLIKE '(?i)g7'           THEN 'Dexcom G7'
                     WHEN d RLIKE '(?i)g6'           THEN 'Dexcom G6'
                     WHEN d RLIKE '(?i)libre|abbott' THEN 'Libre (Abbott)' END AS sensor
            FROM (SELECT _userId, CAST(deviceId AS STRING) AS d FROM {TBL}
                  WHERE type='cbg' AND {W} AND deviceId IS NOT NULL)
            GROUP BY _userId, sensor))
        WHERE rk = 1 AND sensor IS NOT NULL"""),
    ]
    d = parts[0]
    # Indexing parts[] by position is an ordinal standing in for a key: inserting
    # a query silently relabels every stream after it. The assert is the guard --
    # it fails loudly where a shifted label would pass every count (eda L60).
    PART_TYPES = ("cbg", "bolus", "food", "basal", "dosingDecision",
                  "pumpSettings", "pumpSettings", "cbg")
    assert len(PART_TYPES) == len(parts), (
        f"parts[] has {len(parts)} queries, PART_TYPES names {len(PART_TYPES)}: "
        "a query was added or removed, so the stream labels below are wrong")
    STREAM = {i: ty for i, ty in enumerate(PART_TYPES)
              if i and ty in ("bolus", "food", "basal", "dosingDecision",
                              "pumpSettings")}
    absent = {}
    for i, part in enumerate(parts[1:], start=1):
        d = d.merge(part, on="_userId", how="left")
        if i in STREAM:                      # who returned NO row for this stream
            absent.setdefault(STREAM[i], set()).update(
                d.loc[~d["_userId"].isin(part["_userId"]), "_userId"])
    # A per-type left join gives an absent stream the same NULL a genuinely-zero
    # count gets, and filling both with 0 destroys the difference -- p10 recorded
    # 0.0 user boluses per day beside 306 carb entries and 1409 U of basal, which
    # is a missing bolus stream, not a person who never bolused. The fill stays,
    # because for most donors a zero IS genuine (a temp-basal donor really does
    # take no automatic boluses), but `missing` keeps the distinction a consumer
    # needs, and `eligible` below is only meaningful where it is empty (eda L80).
    d["missing"] = [",".join(sorted(s for s, ids in absent.items() if u in ids))
                    for u in d["_userId"]]
    d = d.fillna({"n_manual": 0, "n_auto": 0, "n_carb": 0, "u_bolus": 0, "u_basal": 0,
                  "loop_days": 0, "n_sessions": 0})
    d["alias"] = d["_userId"].map({v: k for k, v in amap.items()})
    d["wear"] = d["slots"] / SLOTS
    d["user_boluses_per_day"] = d["n_manual"] / DAYS
    d["auto_boluses_per_day"] = d["n_auto"] / DAYS
    d["carb_entries_per_day"] = d["n_carb"] / DAYS
    d["tdd"] = (d["u_bolus"] + d["u_basal"]) / DAYS
    d["loop_frac"] = d["loop_days"] / DAYS
    # Reported beside the fixed-window rate, never instead of it: which
    # denominator the engagement cells use is not this script's decision.
    d["user_boluses_per_loop_day"] = d["n_manual"] / d["loop_days"].where(d["loop_days"] > 0)
    d["user_boluses_per_cgm_day"] = d["n_manual"] / d["cgm_days"].where(d["cgm_days"] > 0)
    d["days_220_of_cgm_days"] = d["cgm_days_220"] / d["cgm_days"].where(d["cgm_days"] > 0)
    d["settings_sessions_per_30d"] = d["n_sessions"] / DAYS * 30
    # Only the streams the GATE reads can disqualify: tdd comes from bolus+basal
    # and loop_frac from dosingDecision. A donor with no `food` or `pumpSettings`
    # rows genuinely has zero carb entries or zero settings edits -- requiring
    # `missing` to be empty outright would have dropped the 45 eligible donors
    # who never edit their settings, which is a real zero and not an absence.
    d["missing_gate"] = [",".join(s for s in x.split(",")
                                  if s in ("bolus", "basal", "dosingDecision"))
                         for x in d["missing"]]
    d["eligible"] = ((d["wear"] >= 0.7) & (d["loop_frac"] >= 0.5)
                     & d["tdd"].between(5, 250) & d["missing_gate"].eq(""))
    # The id is an access key: it never reaches a file under runs/.
    out = d.drop(columns=["_userId"])
    out.to_csv(S.OUT / a.out, index=False)
    print(f"\nwrote {S.OUT / a.out}: {len(out)} donors, "
          f"{int(out['eligible'].sum())} passing the gates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
