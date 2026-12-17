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

`tz_daily.csv` sits beside the donor pool (written by `nightscout_export`) and gives each UTC
day's modal IANA zone per donor, which also covers a donor who changed zone inside the window.
"""
from __future__ import annotations

import os
from pathlib import Path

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


def local_hour(t: pd.Series, alias: str, root: str | Path, *, strict: bool = True) -> np.ndarray:
    """Local clock hour (float) for each timestamp.

    strict=True (the default, and what any clock-hour analysis wants) raises
    NoDonorTimezone rather than quietly reading the hours in UTC.
    """
    z = tz_daily(alias, root)
    if z is None:
        if strict:
            raise NoDonorTimezone(f"{alias}: no tz_daily row under {_pool(root)}; clock hours would be UTC")
        return local_clock(t, None)[0]
    return local_clock(t, z)[0]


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
