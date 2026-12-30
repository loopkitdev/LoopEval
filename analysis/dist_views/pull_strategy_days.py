#!/usr/bin/env python3
"""One bounded warehouse scan: each Loop donor's dosing strategy per UTC day (TIDEPOOL-383).

Reads reason='loop' dosingDecision rows only, one query per calendar month, and returns one row
per donor-day: decision minutes, how many carried an automatic-bolus recommendation, and the
highest recommended temp rate. No glucose, dose or settings rows are read.

The day label needs nothing else. A day with any automatic-bolus recommendation is a bolus-strategy
day; a day with recommendations but none of them a bolus is a temp-basal day; a day with no
recommendation at all is not labelled. Checked on the local broad bed (strategy_proxy_check.py):
the label recovers all 37 one-way switchers that strategy_switch.py found, with the same direction
and a split day within 6 days, and proposes 8 more that the full rule (CGM days, dose records)
then rejects.

Output is keyed by donor id, so it stays outside the repo:
  $LOOPEVAL_HOME/broad_bed/strategy_switch/warehouse/days_<YYYY-MM>.parquet
Run:  python3 pull_strategy_days.py [first-month] [last-month]      (default 2025-09 2026-10)
A month already on disk is skipped. The first month's row count is printed before the next
starts, so a scan much larger than expected can be stopped.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from loopeval_analysis.tidepool.conn import query            # noqa: E402
from loopeval_analysis.tidepool.etl import T_MS, TBL         # noqa: E402

HOME = Path(os.environ.get("LOOPEVAL_HOME", os.path.expanduser("~/.loop-eval")))
OUT = HOME / "broad_bed" / "strategy_switch" / "warehouse"
NUM = ("COALESCE(CAST(get_json_object({c},'$.{k}.$numberDouble') AS DOUBLE),"
       "CAST(get_json_object({c},'$.{k}.$numberInt') AS DOUBLE))")
REC_BOLUS = NUM.format(c="recommendedBolus", k="amount")
REC_RATE = NUM.format(c="recommendedBasal", k="rate")


def month(m: pd.Period) -> pd.DataFrame:
    s = int(m.start_time.timestamp() * 1000)
    e = int((m + 1).start_time.timestamp() * 1000)
    return query(f"""
    SELECT uid, CAST(floor(t / 86400000) AS BIGINT) AS day,
           count(DISTINCT floor(t / 60000)) AS dec,
           count(DISTINCT CASE WHEN rb > 0 THEN floor(t / 60000) END) AS n_bolus,
           max(rr) AS max_rate
    FROM (SELECT _userId AS uid, {T_MS} AS t, {REC_BOLUS} AS rb, {REC_RATE} AS rr
          FROM {TBL} WHERE type = 'dosingDecision' AND CAST(reason AS STRING) = 'loop')
    WHERE t >= {s} AND t < {e}
    GROUP BY 1, 2""")


def main() -> int:
    a = sys.argv[1] if len(sys.argv) > 1 else "2025-09"
    b = sys.argv[2] if len(sys.argv) > 2 else "2026-10"
    OUT.mkdir(parents=True, exist_ok=True)
    for m in pd.period_range(a, b, freq="M"):
        f = OUT / f"days_{m}.parquet"
        if f.exists():
            print(f"{m}: on disk, skipped", flush=True)
            continue
        d = month(m)
        d["day"] = pd.to_datetime(d.day, unit="D")
        d.to_parquet(f, index=False)
        print(f"{m}: {len(d)} donor-days, {d.uid.nunique()} donors, "
              f"{int((d.dec >= 144).sum())} days with 144+ decisions", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
