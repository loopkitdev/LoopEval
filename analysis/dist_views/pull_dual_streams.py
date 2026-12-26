#!/usr/bin/env python3
"""Which donors upload TWO CONCURRENT CGM streams, and which of those are real.

Lesson 21 found one donor (p03) wearing two sensors at once by accident, and
lesson 32 recorded that 15 donors change device family mid-window with "most of
those" overlapping streams rather than switches -- a phrase that was never
checked. An undetected overlap is silent and large: it drives the increment's
lag-1 to -0.95, inflates its SD, and makes `raw_runs` return nothing, so the
donor vanishes from every process statistic WITHOUT an error.

TWO STEPS, and they answer different questions -- do not quote the first as the
second (this is the whole point of the script):

  1. This query finds donors with two concurrent `deviceId` streams. An exact
     HealthKit re-upload presents IDENTICALLY to a second sensor here.
  2. `dual_verdict()` then applies lesson 21's test to the already-exported
     stream: the median |delta BG| across sub-2-minute pairs. An exact
     re-upload reads 0, a genuine 1-minute sensor ~1, two real sensors ~9-14.

Of seven donors a reading-count screen flagged, FOUR read exactly 0.0 -- so the
second step is not a formality, it is what separates the two populations.

And a third thing the |dBG| value decides, which neither step was designed for:
whether the pair is PHYSICALLY POSSIBLE. Two sensors on one body sit 9-14 mg/dL
apart (p03 14, t19 9, p25 11). A donor reading 62 or 98 is not wearing two
sensors -- t37's stream reaches 483 mg/dL, above the 401 clamp, so some of its
rows are not clamped CGM at all. Read the median WITH its quartiles.

TWO FILES OUT, and the second is the one later threads kept asking for:
`dual_streams.csv` is the per-donor verdict, `dual_streams_timeline.csv` is the
per (alias, device, day) frame the verdict is computed from. The timeline dates
a device-family CHANGE; it does not date a same-family sensor swap except for
the minority of donors whose trailing identifier behaves like a session id
(lesson 32). Three threads recorded "needs a deviceId pull" for a pull this
query was already running and discarding.

Run:  python3 pull_dual_streams.py            (needs Databricks credentials)
      python3 pull_dual_streams.py --start 2026-04-01 --end 2026-10-07
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S                                            # noqa: E402
from loopeval_analysis import dists as D                     # noqa: E402
from loopeval_analysis.tidepool.conn import query            # noqa: E402

LOOP_EVAL = Path(os.path.expanduser("~/.loop-eval"))
CACHE = LOOP_EVAL / "trait-cohort"
MAPS = ("alias_map.json", "handsoff_alias_map.json", "grid_alias_map.json",
        "grid2_alias_map.json", "device_alias_map.json", "bddp_alias_map.json",
        "tir_alias_map.json")
# Other cohorts keep their own map beside their exports. The scan costs the same
# for one donor as for a thousand (~104 GB, unclustered), so a narrow `IN` list
# buys nothing and leaves the next thread to pay for the identical query --
# which is how the switcher cohort came to be screened twice.
EXTRA_MAPS = ("switch_v41", "ice", "rep_v33", "cycle_v32", "fieldexp", "d1sw",
              "twiist_v39")
TBL = os.environ.get("TIDEPOOL_TABLE") or "prod.default.device_data"
# Tidepool stores `time` two ways and reading only the $numberLong form gives the
# other a NULL time, which then fails every window filter silently. Use the ETL's
# one definition rather than a local copy (eda lesson 78).
from loopeval_analysis.tidepool.etl import T_MS as T  # noqa: E402

# A stream has to carry real traffic on a day before two of them count as an
# overlap: a handful of stray rows from an old sensor is not concurrent wear.
MIN_ROWS_PER_DAY = 100
MIN_OVERLAP_DAYS = 5

# A known member of the population this screen looks for. The first version of
# the query excluded unlabelled streams and reported p03 -- the donor the
# dual-sensor problem was discovered on -- as a single stream, with a clean and
# plausible count of three. A screen for a rare population is checked by a case
# whose answer was known before the screen existed, not by its output looking
# reasonable.
KNOWN_DUAL = "p03"


def _ids() -> dict[str, str]:
    """alias -> userId, from every map on disk. The id never reaches a file."""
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


def dual_verdict(alias: str, lo: str, hi: str) -> tuple[float, int, str]:
    """Lesson 21's test on the exported stream: (median |dBG| over sub-2-min
    pairs, n pairs, why-it-failed).

    0 = exact re-upload, ~1 = a 1-minute sensor, 9+ = two sensors.

    The third value exists because a bare `except` here merges three different
    outcomes into one NaN: no export on disk, an export too short to test, and
    an export with no near-simultaneous pairs. Only the first is a coverage
    gap; reporting all three as "unclear" says the test was ambiguous when
    mostly it did not run. The caller tallies them by reason and prints the
    tally -- a per-donor try/except is the right structure for a cohort sweep,
    but a loop written to survive a few bad donors survives EVERY donor being
    bad, so the swallow has to be visible (ice, 2026-12-19, after we both hit
    this in one afternoon).
    """
    try:
        g = D._load_glucose(S.datasets()[alias].glucose_path).sort_index()
    except KeyError:
        return float("nan"), 0, "no export"
    except Exception as exc:                       # malformed, unreadable, ...
        return float("nan"), 0, f"load failed: {type(exc).__name__}"
    w = g.loc[lo:hi]
    if len(w) < 100:
        return float("nan"), 0, "under 100 readings in window"
    dt = w.index.to_series().diff().dt.total_seconds().to_numpy()[1:]
    dv = np.abs(np.diff(w.to_numpy(dtype=float)))
    m = (dt > 0) & (dt < 120)
    if m.sum() < 50:
        return float("nan"), 0, "under 50 sub-2-min pairs"
    return float(np.median(dv[m])), int(m.sum()), ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2026-04-01")
    ap.add_argument("--end", default="2026-10-07")
    ap.add_argument("--out", default="dual_streams.csv")
    ap.add_argument("--from-timeline", action="store_true",
                    help="recompute the verdicts from a kept timeline, no warehouse scan. "
                         "This flag is the argument for keeping the frame: the verdict is "
                         "the cheap half and the scan is the expensive one.")
    a = ap.parse_args()
    lo = int(pd.Timestamp(a.start, tz="UTC").timestamp() * 1000)
    hi = int(pd.Timestamp(a.end, tz="UTC").timestamp() * 1000)

    amap = _ids()
    ids = ",".join(f"'{u}'" for u in amap.values())
    if not ids:
        print("no alias maps on disk", file=sys.stderr)
        return 1
    print(f"{len(amap)} donors, {a.start} -> {a.end}")

    tl_path = S.OUT / a.out.replace(".csv", "_timeline.csv")
    if a.from_timeline:
        if not tl_path.exists():
            print(f"no timeline at {tl_path}; run once without --from-timeline",
                  file=sys.stderr)
            return 1
        df = pd.read_csv(tl_path)
        print(f"  read {len(df):,} (alias, device, day) rows from {tl_path} "
              f"-- NO warehouse scan")

    # ONE aggregate block: the same scan screen_cohort.py:149 already runs,
    # grouped by day and device instead of collapsed to the dominant family.
    #
    # `deviceId IS NOT NULL` -- which screen_cohort.py uses, correctly, to
    # identify a sensor FAMILY -- is fatal here. A HealthKit-mirrored upload
    # carries NO deviceId (lesson 32), and that is the commonest way a second
    # concurrent stream arrives. Filtering it out made p03, the donor the
    # dual-sensor problem was FOUND on, read as `devices = 1` across 189 days,
    # and t19 read as two streams that never overlap. The screen excluded
    # exactly the population it exists to find, and returned a clean-looking
    # count of three. An unlabelled stream is a stream: give it a label.
    if not a.from_timeline:
      df = query(f"""
        SELECT _userId, d AS device, day, count(*) AS n FROM (
          SELECT _userId,
                 COALESCE(CAST(deviceId AS STRING), '<no deviceId>') AS d,
                 CAST(from_unixtime({T}/1000) AS DATE) AS day
          FROM {TBL}
          WHERE type='cbg'
            AND _userId IN ({ids})
            AND {T} >= {lo} AND {T} < {hi})
        GROUP BY 1, 2, 3""")
      print(f"  {len(df):,} (donor, device, day) rows")
      df["alias"] = df["_userId"].map({v: k for k, v in amap.items()})
      df = df.drop(columns=["_userId"])               # the id stops here

    # KEEP THE TIMELINE. Every version of this script until 2026-12-22 computed
    # this frame, collapsed it to one verdict row per donor and threw the rest
    # away -- so three later threads each recorded "a per-reading deviceId pull
    # is needed" for a pull this query had already run. Writing it is one line.
    #
    # What it answers: which device families a donor uploaded, on which days,
    # and therefore whether a family CHANGED and when -- dated to the day. That
    # covers the sensor-family half of lesson 73/74 (which family each stream of
    # a concurrent pair is) and lesson 77's handover check.
    #
    # What it does NOT answer, and the distinction matters because the frame
    # looks like it should: a same-family sensor SWAP is not datable from this
    # for most donors, because the trailing identifier is stable for months and
    # is not a session id (lesson 32). It behaves like a sensor id for a
    # minority -- the days-per-label-against-session-length check says which --
    # so lesson 75's within-family question is answered for those donors only,
    # not by the frame as a whole.
      df.sort_values(["alias", "day", "device"]).to_csv(tl_path, index=False)
      print(f"  wrote {tl_path}: per (alias, device, day) rows, the id already dropped")

    busy = df[df["n"] >= MIN_ROWS_PER_DAY]
    per_day = busy.groupby(["alias", "day"])["device"].nunique()
    overlap = per_day[per_day >= 2].groupby("alias").size().rename("overlap_days")

    # COVERAGE. A donor the query returned NO rows for is classified below as
    # `devices = 1` -> "single stream", which is the same output as a donor
    # genuinely wearing one sensor. That is this screen's own recurring failure
    # a second time: the first version excluded the population it was built to
    # find, and this one silently drops the donors it never saw.
    #
    # The p03 known-positive assert CANNOT catch it -- p03 is one of the donors
    # that does return. A known positive proves the CLASSIFIER works; it says
    # nothing about how many donors the screen never looked at. Coverage needs
    # its own check, and it is a set difference.
    silent = sorted(set(amap) - set(df["alias"].dropna()))
    if silent:
        print(f"\n  SILENT: {len(silent)} of {len(amap)} donors asked for returned NO rows. "
              f"They are NOT single-stream donors, they are donors this screen did not see.")
        pref: dict[str, int] = {}
        for s in silent:
            k = "".join(ch for ch in s if ch.isalpha())
            pref[k] = pref.get(k, 0) + 1
        print("    by alias prefix: " + ", ".join(f"{k}={v}" for k, v in
                                                  sorted(pref.items(), key=lambda kv: -kv[1])))
        print("    an id that does not resolve and a donor with one sensor are the same "
              "output here, so any count below is over the RETURNED donors only.")

    rows: list[dict] = []
    untested: dict[str, int] = {}
    for alias in silent:
        rows.append({"alias": alias, "devices": 0, "days": 0, "overlap_days": 0,
                     "median_abs_dbg": float("nan"), "n_pairs": 0,
                     "verdict": "no warehouse rows", "untested_because": "id returned nothing"})
    for alias, g in df.groupby("alias"):
        od = int(overlap.get(alias, 0))
        mdv, npairs, why = (dual_verdict(alias, a.start, a.end)
                            if od >= MIN_OVERLAP_DAYS
                            else (float("nan"), 0, ""))
        if od < MIN_OVERLAP_DAYS:
            verdict = "single stream"
        elif why:
            verdict = "untested"                   # NOT ambiguous: it did not run
            untested[why] = untested.get(why, 0) + 1
        else:
            verdict = ("re-upload" if mdv < 0.25 else
                       "near-mirror" if mdv < 2.0 else
                       "two sensors" if mdv >= 5.0 else "unclear")
        rows.append({"alias": alias, "devices": g["device"].nunique(),
                     "days": g["day"].nunique(), "overlap_days": od,
                     "median_abs_dbg": mdv, "n_pairs": npairs,
                     "verdict": verdict, "untested_because": why})
    out = pd.DataFrame(rows).sort_values(["overlap_days", "alias"],
                                         ascending=[False, True])
    real = out[out.verdict.eq("two sensors")]

    # The only check that could have caught the deviceId filter: a donor whose
    # membership was established before this script existed has to come back.
    # p03 has been the known dual-wearer since 2026-08-27; the first version of
    # this screen reported it as `devices = 1` over 189 days and looked fine.
    # Assert BEFORE writing, so a failing run leaves no table to be picked up.
    if KNOWN_DUAL in set(out.alias):
        got = out.loc[out.alias.eq(KNOWN_DUAL), "verdict"].iloc[0]
        if got != "two sensors":
            print(f"\nFAILED: {KNOWN_DUAL} is a known dual-wearer and this screen "
                  f"calls it '{got}'. The screen is not finding what it is for; "
                  f"nothing written.", file=sys.stderr)
            print(out[out.alias.eq(KNOWN_DUAL)].to_string(index=False),
                  file=sys.stderr)
            return 1
    else:
        print(f"\nWARNING: {KNOWN_DUAL} is not in the alias maps on disk, so the "
              f"known-positive check did NOT run. This result is unverified.",
              file=sys.stderr)

    path = S.OUT / a.out
    out.to_csv(path, index=False)
    nsil = int(out.verdict.eq("no warehouse rows").sum())
    print(f"\nwrote {path}: {len(out)} donors, of which {nsil} returned no rows at all")
    print(f"  screened (returned rows): {len(out) - nsil}")
    print(f"  with >= {MIN_OVERLAP_DAYS} concurrent-stream days: "
          f"{int((out.overlap_days >= MIN_OVERLAP_DAYS).sum())}")
    print(f"  of those, REAL dual-wearers by the |dBG| test: {len(real)}")
    if untested:
        n = sum(untested.values())
        print(f"  NOT TESTED ({n}) -- the test did not run, it was not ambiguous:")
        for why, k in sorted(untested.items(), key=lambda kv: -kv[1]):
            print(f"      {k:>3}  {why}")
        print(f"  so the dual-wearer count is a LOWER BOUND, over {n} candidates "
              f"the |dBG| test could not reach.")
    print("\n  the first count is candidates; only the second is dual-wearers.")
    if len(out[out.overlap_days >= MIN_OVERLAP_DAYS]):
        print(out[out.overlap_days >= MIN_OVERLAP_DAYS]
              [["alias", "devices", "overlap_days", "median_abs_dbg", "verdict"]]
              .to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
