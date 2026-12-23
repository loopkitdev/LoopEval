"""Known-answer tests for the overnight / wake-up columns (loopeval_analysis.overnight).

Every assertion here is paired with a trace that gives a DIFFERENT answer, because the failure
these columns invite is reading the whole window's number through a night-shaped name, or reading
the hours in UTC -- both return a plausible profile and no error (AGENTS.md check 3; donor_tz.py).

Run: python3 analysis/tests/test_overnight.py
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from loopeval_analysis import overnight as ov


def near(a, b, tol=1e-9):
    assert abs(float(a) - float(b)) <= tol, f"{a} != {b} (tol {tol})"


def donor(tmp, alias="a1", tz=None, offset_min=None):
    """A data dir holding one donor's therapy.json with exactly one clock (or none)."""
    d = Path(tmp) / alias
    d.mkdir(parents=True, exist_ok=True)
    th = {}
    if tz is not None:
        th["scheduleTimeZoneIdentifier"] = tz
    if offset_min is not None:
        th["utcOffsetTimeline"] = [{"start": "2026-01-01T00:00:00Z", "offsetMinutes": offset_min}]
    (d / "therapy.json").write_text(json.dumps(th))
    ov._CLOCK.clear()
    return str(tmp)


def tmpdir():
    return Path(tempfile.mkdtemp(prefix="ovtest_"))


def trace(days=4, night_bg=120.0, day_bg=250.0, start="2026-06-01T00:00:00Z", tz_offset_h=0):
    """5-minute samples over whole LOCAL days: `night_bg` in 00:00-08:00 local, `day_bg` after."""
    t0 = pd.Timestamp(start).timestamp() - tz_offset_h * 3600
    t = np.arange(t0, t0 + days * 86400, 300.0)
    loc_h = ((t + tz_offset_h * 3600) % 86400) / 3600.0
    bg = np.where(loc_h < 8.0, night_bg, day_bg)
    return bg.astype(float), t.astype(np.int64), np.ones(len(t), bool)


# --- the night block is the night block, not the window ------------------------------------

def test_night_block_separates_from_the_day():
    root = donor(tmpdir(), tz="UTC")
    bg, t, keep = trace(night_bg=120.0, day_bg=250.0)
    c = ov.replay_columns(bg, t, keep, "a1", root)
    near(c["night_tir"], 100.0)                                   # night all in range
    near(c["night_mean"], 120.0)
    near(c["tir"], 100 * 8 / 24, 0.2)                             # the window is NOT the night
    near(c["mean"], 120 * 8 / 24 + 250 * 16 / 24, 0.5)
    near(c["night_n"], c["n"] / 3, 0.02 * c["n"] / 3)


def test_night_block_could_have_been_bad():
    """The paired trace: the same shape with the night out of range reads out of range."""
    root = donor(tmpdir(), tz="UTC")
    bg, t, keep = trace(night_bg=60.0, day_bg=120.0)
    c = ov.replay_columns(bg, t, keep, "a1", root)
    near(c["night_tir"], 0.0)
    near(c["night_t70"], 100.0)
    assert c["night_lbgi"] > 5.0 and c["lbgi"] < c["night_lbgi"]


# --- the clock is the donor's, not UTC ------------------------------------------------------

def test_offset_clock_moves_the_night():
    """Same UTC samples, a donor 7 h behind UTC: the night block follows the donor."""
    root = donor(tmpdir(), offset_min=-420)
    bg, t, keep = trace(night_bg=120.0, day_bg=250.0, tz_offset_h=-7)
    c = ov.replay_columns(bg, t, keep, "a1", root)
    near(c["night_tir"], 100.0)
    assert ov.clock_source("a1", root) == "offset_timeline"


def test_utc_reading_would_have_failed():
    """The positive control for the clock: the SAME samples scored against a UTC-clock donor give
    a mixed night. If this came out 100 too, the clock would not be being read at all."""
    root = donor(tmpdir(), tz="UTC")
    bg, t, keep = trace(night_bg=120.0, day_bg=250.0, tz_offset_h=-7)
    c = ov.replay_columns(bg, t, keep, "a1", root)
    assert 0.0 < c["night_tir"] < 100.0, c["night_tir"]


def test_no_clock_raises():
    root = donor(tmpdir())                       # therapy.json with neither key
    bg, t, keep = trace()
    try:
        ov.replay_columns(bg, t, keep, "a1", root)
    except ov.NoDonorClock:
        return
    raise AssertionError("a donor with no clock was scored in UTC instead of raising")


# --- wake-up is a share of DAYS -------------------------------------------------------------

def test_wake_in_range_counts_days():
    root = donor(tmpdir(), tz="UTC")
    bg, t, keep = trace(days=4, night_bg=120.0, day_bg=250.0)
    c = ov.replay_columns(bg, t, keep, "a1", root)
    assert c["wake_days"] == 4
    near(c["wake_in_range"], 100.0)
    near(c["wake_mean"], 120.0)


def test_wake_in_range_is_not_a_sample_share():
    """One bad morning out of four is 25 %, whatever the rest of those days look like."""
    root = donor(tmpdir(), tz="UTC")
    bg, t, keep = trace(days=4, night_bg=120.0, day_bg=120.0)
    h = (t % 86400) / 3600.0
    day = (t // 86400).astype(int)
    bg = bg.copy()
    bg[(day == day.min() + 1) & (np.abs(h - 7.0) <= 0.5)] = 300.0
    c = ov.replay_columns(bg, t, keep, "a1", root)
    assert c["wake_days"] == 4
    near(c["wake_in_range"], 75.0)
    near(c["wake_above180"], 25.0)
    assert c["tir"] > 90.0, "the window stays in range: the wake share is not the window's"


def test_masked_wake_day_does_not_count_either_way():
    """A morning the mask removes leaves the denominator; it is not counted as in or out."""
    root = donor(tmpdir(), tz="UTC")
    bg, t, keep = trace(days=4, night_bg=120.0, day_bg=120.0)
    h = (t % 86400) / 3600.0
    day = (t // 86400).astype(int)
    keep = keep & ~((day == day.min() + 1) & (np.abs(h - 7.0) <= 0.5))
    c = ov.replay_columns(bg, t, keep, "a1", root)
    assert c["wake_days"] == 3
    near(c["wake_in_range"], 100.0)




def test_recorded_offset_beats_a_stale_schedule_zone():
    """A traveller: pump schedule still anchored to Europe/London, uploader recording UTC-8.

    This is the bug fixed on 2026-12-19. The file read the schedule zone first, so a donor who had
    moved was scored on the hours of the country their pump was set up in -- up to 960 minutes out on
    real donors. The recorded offset is where the person was; the schedule zone is where the pump
    thinks it is.
    """
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(f"{d}/trav")
        json.dump({"scheduleTimeZoneIdentifier": "Europe/London",
                   "utcOffsetTimeline": [{"start": "2026-01-01T00:00:00.000Z", "offsetMinutes": -480}]},
                  open(f"{d}/trav/therapy.json", "w"))
        # 2026-06-01 09:00 UTC: 10:00 in London (BST), 01:00 at UTC-8
        t = np.array([pd.Timestamp("2026-06-01T09:00:00Z").timestamp()])
        h = ov.local_hour_engine(t, "trav", d)
        assert abs(h[0] - 1.0) < 1e-6, f"expected the recorded offset's 01:00, got {h[0]}"
        assert ov.clock_source("trav", d) == "offset_timeline"
        # and the control: the same instant under schedule-first would have been 10:00, which is
        # OUTSIDE the night block while 02:00 is inside it -- so the two orders are distinguishable
        # here, which is what makes the assertion above mean something.
        assert not (ov.NIGHT[0] <= 10.0 < ov.NIGHT[1])
        assert ov.NIGHT[0] <= h[0] < ov.NIGHT[1]


def test_schedule_zone_is_still_the_fallback():
    """With no recorded offset the schedule zone is all there is, and must still be used."""
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(f"{d}/sched")
        json.dump({"scheduleTimeZoneIdentifier": "Europe/London", "utcOffsetTimeline": []},
                  open(f"{d}/sched/therapy.json", "w"))
        t = np.array([pd.Timestamp("2026-06-01T09:00:00Z").timestamp()])
        assert abs(ov.local_hour_engine(t, "sched", d)[0] - 10.0) < 1e-6
        assert ov.clock_source("sched", d) == "schedule"


if __name__ == "__main__":
    fs = [f for k, f in sorted(globals().items()) if k.startswith("test_")]
    for f in fs:
        f()
        print("ok", f.__name__)
    print(f"{len(fs)} tests passed")
