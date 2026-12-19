"""Overnight and wake-up metrics, and the risk indices, on a replay's kept glucose samples.

Why these columns. TIR and t<70 are the primary pair (AGENTS.md), but a cohort TIR gain can be
bought anywhere in the day, and people judge an algorithm by what the number says when they open
their eyes. These columns say where a gain sits: the 00:00-08:00 local block, the glucose at the
hour people wake, and Kovatchev's low/high blood-glucose risk indices beside the mean.

**The clock is `utcOffsetTimeline` first, then `scheduleTimeZoneIdentifier`.** These are not two
estimates of one thing. `utcOffsetTimeline` is *where the person actually was*, per UTC day, from the
offset the uploader recorded on the CGM rows; `scheduleTimeZoneIdentifier` is the zone the pump's
basal **schedule** is anchored to, which a traveller leaves behind. For "what hour of the day was it
for this person" -- which is the whole of what a night block and a wake-up reading are -- the recorded
offset is the right field and a stale schedule zone is simply wrong.

This file read them the other way round until 2026-12-19, citing "the engine's rule"; that citation
was wrong (`AGENTS.md` states no such rule) and so was the order. On 1,275 broad-bed donors carrying
both fields the two disagree on **514**, by up to **960 minutes**. In sample terms the damage is
concentrated rather than broad: 0.98 % of kept samples change night-block membership (weighted),
12.8 % of donors have any change at all -- but **3.3 % of donors have more than 10 % of their samples
reclassified**, and for those people the block was reading someone else's night. The published E90
headline does not move (night TIR +0.084 current Loop / +0.117 Loop Adaptive, and the Loop Adaptive
*difference* +0.032), which is why E90 stands as published; the per-person columns for that 3.3 % did
not.

A donor with neither clock raises: an overnight metric read in UTC looks exactly like one read
locally -- hours 0-23, a plausible profile -- and is wrong invisibly for every donor whose offset
is not 0 (donor_tz.py's lesson, and the 12-of-21 UTC bug in the C56 tester rows).

Wake-up. `wake_in_range` is the share of the donor's local days on which the median of the samples
within +-`wake_tol_min` of `wake_hour` local sits in 70-180. It is a per-DAY share, not a share of
samples: one night cannot dominate it, and it is the quantity "I woke up in range" names. Days with
no kept sample in the window (a disruption, a sensor gap) do not count as either outcome; `wake_days`
reports how many days did count, which is the denominator any wake number has to be read against.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from .scoring import bg_risk  # Kovatchev LBGI/HBGI, clipped to the CGM range 40-400

NIGHT = (0.0, 8.0)        # local hours [start, end)
WAKE_HOUR = 7.0
WAKE_TOL_MIN = 30.0


class NoDonorClock(RuntimeError):
    """Neither a schedule time zone nor a UTC-offset timeline: clock hours would silently be UTC."""


_CLOCK: dict[str, tuple] = {}


def _therapy(alias: str, data_dir: str | Path) -> Path:
    p = Path(data_dir)
    for cand in (p / "therapy.json", p / alias / "therapy.json"):
        if cand.exists():
            return cand
    raise NoDonorClock(f"{alias}: no therapy.json under {p}")


def _clock(alias: str, data_dir: str | Path) -> tuple:
    key = f"{alias}:{data_dir}"
    if key not in _CLOCK:
        th = json.load(open(_therapy(alias, data_dir)))
        tz = th.get("scheduleTimeZoneIdentifier") or None
        if tz is not None:
            try:
                ZoneInfo(tz)
            except Exception:
                tz = None
        tl = th.get("utcOffsetTimeline") or []
        # The recorded offset wins. A donor with both fields and a schedule zone left in another
        # country gets their real hours, not their pump's. The zone is kept only as the fallback,
        # where there is no recorded offset to prefer.
        st = np.array([pd.Timestamp(r["start"]).timestamp() for r in tl], float)
        off = np.array([float(r["offsetMinutes"]) for r in tl], float)
        if tz is None and not len(st):
            raise NoDonorClock(f"{alias}: no scheduleTimeZoneIdentifier and no utcOffsetTimeline")
        _CLOCK[key] = (tz, st, off)
    return _CLOCK[key]


def clock_source(alias: str, data_dir: str | Path) -> str:
    """'schedule' or 'offset_timeline' -- which rule gave this donor their hours."""
    tz, st, _ = _clock(alias, data_dir)
    return "offset_timeline" if len(st) else "schedule"


def local_hour_engine(t_utc_s: np.ndarray, alias: str, data_dir: str | Path) -> np.ndarray:
    """Local clock hour (float, 0-24) for unix-second timestamps: recorded offset, else schedule zone."""
    tz, st, off = _clock(alias, data_dir)
    if tz and not len(st):
        loc = pd.DatetimeIndex(pd.to_datetime(np.asarray(t_utc_s), unit="s", utc=True)).tz_convert(tz)
        return (loc.hour + loc.minute / 60 + loc.second / 3600).to_numpy(float)
    u = np.asarray(t_utc_s, float)
    i = np.clip(np.searchsorted(st, u, side="right") - 1, 0, len(st) - 1)
    return ((u + off[i] * 60) % 86400) / 3600.0


def local_day(t_utc_s: np.ndarray, alias: str, data_dir: str | Path) -> np.ndarray:
    """Integer local-day index (days since epoch in the donor's clock)."""
    tz, st, off = _clock(alias, data_dir)
    u = np.asarray(t_utc_s, float)
    if tz and not len(st):          # same order as local_hour_engine: recorded offset wins
        loc = pd.DatetimeIndex(pd.to_datetime(u, unit="s", utc=True)).tz_convert(tz)
        # wall time, so a DST change shifts the day boundary with the clock rather than merging days
        return (loc.tz_localize(None).floor("D").astype("int64") // 86_400_000_000_000).to_numpy()
    i = np.clip(np.searchsorted(st, u, side="right") - 1, 0, len(st) - 1)
    return np.floor((u + off[i] * 60) / 86400.0).astype(np.int64)


def clock_divergence(t_utc_s: np.ndarray, alias: str, data_dir: str | Path,
                     pool_root: str | Path | None = None) -> float | None:
    """Share of samples the engine's clock and `donor_tz`'s put in a different hour, or None.

    None when the pool records no `tz_daily` row for this donor, i.e. the two rules are the same
    rule and there is nothing to compare.
    """
    from . import donor_tz
    root = pool_root if pool_root is not None else data_dir
    if donor_tz.tz_daily(alias, root) is None:
        return None
    t = pd.Series(pd.to_datetime(np.asarray(t_utc_s), unit="s", utc=True))
    a = np.floor(local_hour_engine(t_utc_s, alias, data_dir))
    b = np.floor(donor_tz.local_hour(t, alias, root))
    return float(np.mean(a != b))


def outcome_columns(bg: np.ndarray, prefix: str = "") -> dict:
    """TIR / t70 / t54 / t180 / mean / lbgi / hbgi on already-masked samples."""
    n = len(bg)
    if n == 0:
        return {f"{prefix}n": 0}
    lo, hi = bg_risk(bg)
    pc = lambda m: 100.0 * float(np.mean(m))
    return {
        f"{prefix}n": n,
        f"{prefix}tir": pc((bg >= 70) & (bg <= 180)),
        f"{prefix}t70": pc(bg < 70),
        f"{prefix}t54": pc(bg < 54),
        f"{prefix}t180": pc(bg > 180),
        f"{prefix}mean": float(np.mean(bg)),
        f"{prefix}lbgi": float(np.mean(lo)),
        f"{prefix}hbgi": float(np.mean(hi)),
    }


def replay_columns(bg: np.ndarray, t_utc_s: np.ndarray, keep: np.ndarray,
                   alias: str, data_dir: str | Path, *,
                   night: tuple[float, float] = NIGHT,
                   wake_hour: float = WAKE_HOUR,
                   wake_tol_min: float = WAKE_TOL_MIN) -> dict:
    """Every column for one replay: whole-window, the overnight block, and the wake-up share.

    `keep` is the sample mask the run's own scoring uses (disruption exclusion and non-NaN).
    """
    bg = np.asarray(bg, float)
    keep = np.asarray(keep, bool) & ~np.isnan(bg)
    v, t = bg[keep], np.asarray(t_utc_s)[keep]
    out = outcome_columns(v)
    if not len(v):
        return out
    h = local_hour_engine(t, alias, data_dir)
    lo, hi = night
    nm = (h >= lo) & (h < hi) if lo < hi else ((h >= lo) | (h < hi))
    out.update(outcome_columns(v[nm], prefix="night_"))
    wm = np.abs(h - wake_hour) <= wake_tol_min / 60.0
    if wm.any():
        d = local_day(t[wm], alias, data_dir)
        med = pd.Series(v[wm]).groupby(d).median().to_numpy()
        out.update({
            "wake_days": int(len(med)),
            "wake_in_range": 100.0 * float(np.mean((med >= 70) & (med <= 180))),
            "wake_below70": 100.0 * float(np.mean(med < 70)),
            "wake_above180": 100.0 * float(np.mean(med > 180)),
            "wake_mean": float(np.mean(med)),
        })
    else:
        out["wake_days"] = 0
    return out
