"""The donor's local clock, with the guard that says when it isn't available.

A donor export carries no timezone before ETL data_version 34 (`timeZoneTimeline`) / 35
(`utcOffsetTimeline`), and `therapy.json` has no such key at all in an older one — so
`therapy.get("utcOffsetTimeline")` returns an empty list on every v32/v33 export and an
offset built from it is silently 0. Replays don't read the field, so no replay number moves
and nothing in the output invites a check; only an analysis that buckets by clock hour is
wrong, and it is wrong invisibly.

The one-line check that catches it: `tz_daily(alias, root) is not None`, or let `local_hour`
raise. The failing value looks exactly like the passing one (hours 0-23, a plausible
profile); what differs is that every donor's hours are UTC, and across a cohort spanning
20 hours of offset a clock-hour average is then taken over arbitrary phases.

Two clocks exist, in this order of preference. `tz_daily.csv` sits beside the donor pool (written by
`nightscout_export`) and gives each UTC day's modal IANA zone per donor, so it survives a donor who moved
inside the window. `therapy.json`'s `scheduleTimeZoneIdentifier` (ETL data_version 31+) is one identifier
for the whole window -- the zone in force longest, wrong for a traveller's other stints, and the only
clock a v33 pool has. Across the 1012-donor bed the two are disjoint and together cover 987: tz_daily for
`ice_e32` and `ice_x32` (805), the schedule identifier for `ice_v33` (182), and neither for `cycle_v32`
(25). Reading only the first one costs 182 donors, which is how this function was first written.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from .ice_gen.extract import local_clock


class NoDonorTimezone(RuntimeError):
    """No tz_daily row for this donor: its clock hours would silently be UTC."""


def _pool(root: str | Path) -> Path:
    """The pool directory holding tz_daily.csv, from a donor data_dir or the pool's `full/`."""
    p = Path(root)
    for cand in (p, p.parent, p.parent.parent):
        if (cand / "tz_daily.csv").exists():
            return cand
    return p


def tz_daily(alias: str, root: str | Path) -> pd.DataFrame | None:
    """This donor's day->zone rows, or None when the pool records none for them."""
    f = _pool(root) / "tz_daily.csv"
    if not f.exists():
        return None
    t = pd.read_csv(f)
    t = t[t.alias == alias][["day", "tz"]].sort_values("day") if "alias" in t else t
    return t if len(t) else None


def schedule_zone(alias: str, root: str | Path) -> str | None:
    """The export's own `scheduleTimeZoneIdentifier` (the phone's zone, ETL data_version 31+), or None.

    The zone in force longest, so it is wrong for a traveller's other stints -- prefer tz_daily, which is
    per day. It is the only clock the v33 pool has, and the only one the engine can use without a flag.
    """
    p = Path(root)
    f = p / "therapy.json" if (p / "therapy.json").exists() else p / alias / "therapy.json"
    if not f.exists():
        return None
    try:
        z = json.load(open(f)).get("scheduleTimeZoneIdentifier")
    except Exception:
        return None
    if not z:
        return None
    try:
        ZoneInfo(z)
    except Exception:
        return None
    return z


def zone_source(alias: str, root: str | Path) -> str | None:
    """Which clock this donor has: 'tz_daily' (per day), 'schedule' (one identifier), or None."""
    if tz_daily(alias, root) is not None:
        return "tz_daily"
    return "schedule" if schedule_zone(alias, root) else None


def local_hour(t: pd.Series, alias: str, root: str | Path, *, strict: bool = True) -> np.ndarray:
    """Local clock hour (float) for each timestamp.

    strict=True (the default, and what any clock-hour analysis wants) raises
    NoDonorTimezone rather than quietly reading the hours in UTC.
    """
    z = tz_daily(alias, root)
    if z is not None:
        return local_clock(t, z)[0]
    one = schedule_zone(alias, root)
    if one is not None:
        loc = t.dt.tz_convert(one)
        return (loc.dt.hour + loc.dt.minute / 60).to_numpy()
    if strict:
        raise NoDonorTimezone(
            f"{alias}: no tz_daily row under {_pool(root)} and no scheduleTimeZoneIdentifier in its "
            f"therapy.json (data_version < 31); clock hours would be UTC")
    return local_clock(t, None)[0]


def offset_minutes(t: pd.Series, alias: str, root: str | Path, *, strict: bool = True) -> np.ndarray:
    """UTC offset in minutes at each timestamp, from the same day->zone table."""
    h = local_hour(t, alias, root, strict=strict)
    u = (t.dt.hour + t.dt.minute / 60).to_numpy()
    return np.round((h - u) % 24 * 60 / 15) * 15 - np.where((h - u) % 24 > 12, 24 * 60, 0)


def coverage(alias: str, root: str | Path, start, end) -> float:
    """Share of UTC days in [start, end) that the donor's tz_daily rows cover."""
    z = tz_daily(alias, root)
    if z is None:
        return 0.0
    d0 = (pd.Timestamp(start).normalize() - pd.Timestamp("1970-01-01", tz="UTC")).days
    d1 = (pd.Timestamp(end).normalize() - pd.Timestamp("1970-01-01", tz="UTC")).days
    return float(((z.day >= d0) & (z.day <= d1)).sum() / max(1, d1 - d0))
