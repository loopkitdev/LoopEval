"""CGM increments in QUIET windows — the same measure for donors and simulated people.

A quiet window is a stretch with no eating event (labeled pulse / simulated meal, snack, rescue) and no
manual bolus in the 4 h before it. There, the 5-min CGM step is mostly sensor noise plus slow physiology,
so its SD and autocorrelation are the evidence that sizes the sensor's noise model (COMPONENTS D3) —
instead of tuning the sensor to whatever the full cohort comparison misses.
"""
from __future__ import annotations

import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd

from .world import EPOCH

LAGS = range(1, 13)


def _quiet_stats(cgm: pd.Series, events: np.ndarray) -> dict | None:
    """cgm: datetime-indexed readings; events: datetime64 array of disturbance times."""
    cgm = cgm.dropna().sort_index()
    t = cgm.index.values
    ev = np.sort(events)
    k = np.searchsorted(ev, t, side="right") - 1
    last = np.where(k >= 0, ev[np.clip(k, 0, None)], np.datetime64("1970-01-01"))
    quiet = (t - last) > np.timedelta64(4, "h")
    dt = np.diff(t) / np.timedelta64(1, "m")
    v = cgm.to_numpy()
    runs, cur = [], [v[0]] if quiet[0] else []
    for i in range(1, len(v)):
        if quiet[i] and quiet[i - 1] and 4 <= dt[i - 1] <= 6:
            if not cur: cur = [v[i - 1]]
            cur.append(v[i])
        else:
            if len(cur) >= 13: runs.append(np.array(cur))
            cur = []
    if len(cur) >= 13: runs.append(np.array(cur))
    if not runs: return None
    d = [np.diff(r) for r in runs]
    alld = np.concatenate(d)
    if len(alld) < 300: return None
    mu = alld.mean(); var = alld.var()
    acf = []
    for lag in LAGS:
        num = sum(float(((x[lag:] - mu) * (x[:-lag] - mu)).sum()) for x in d if len(x) > lag)
        cnt = sum(len(x) - lag for x in d if len(x) > lag)
        acf.append(num / cnt / var if cnt else np.nan)
    return dict(n=len(alld), step_sd=float(alld.std()), kurt=float(pd.Series(alld).kurtosis()), skew=float(pd.Series(alld).skew()),
                **{f"acf{5 * l}": a for l, a in zip(LAGS, acf)})


def donor(alias: str, ice_root: Path = Path.home() / ".loop-eval/ice_v32") -> dict | None:
    g = json.load(open(ice_root / "full" / alias / "glucose.json"))
    cgm = pd.Series([x["quantity"] for x in g], index=pd.to_datetime([x["startDate"] for x in g]).tz_localize(None)).sort_index()
    cgm = cgm[~cgm.index.duplicated()]
    m = pd.read_parquet(ice_root / "meals" / f"{alias}.parquet")
    doses = json.load(open(ice_root / "full" / alias / "doses.json"))
    man = [pd.Timestamp(x["startDate"]).tz_localize(None) for x in doses if x["deliveryType"] == "bolus" and not x.get("automatic")]
    ev = np.array(list(pd.to_datetime(m.onset).dt.tz_localize(None).values) + [np.datetime64(x) for x in man], dtype="datetime64[ns]")
    r = _quiet_stats(cgm, ev)
    return dict(alias=alias, **r) if r else None


def simulated(run: Path) -> dict | None:
    tr = pickle.load(open(run / "truth.pkl", "rb"))
    meta = json.load(open(run / "meta.json"))
    cgm = tr["cgm"].sort_index()
    cgm = cgm[cgm.index >= meta.get("burn_end", 1800)]
    cgm.index = (EPOCH + pd.to_timedelta(cgm.index, unit="m")).tz_localize(None)
    beh = pd.DataFrame(tr["behavior"], columns=["m", "k", "g", "x"])
    # what ice's labeler would see as a pulse or a bolus; walking and sub-gate grazing stay inside quiet
    # windows, as their real counterparts do in donors
    ev_m = list(beh[beh.k.isin(["meal", "snack", "rescue", "retreat", "proactive", "ex_carbs", "free_bolus", "correction", "entry"])].m)
    ev = np.array([np.datetime64((EPOCH + pd.Timedelta(minutes=float(x))).tz_localize(None)) for x in ev_m], dtype="datetime64[ns]")
    r = _quiet_stats(cgm, ev)
    if not r: return None
    P = pickle.load(open(run / "person.pkl", "rb"))
    return dict(alias=run.name, sensor=P.sensor, **r)


def tail_anatomy(cgm: pd.Series, events: np.ndarray) -> dict:
    """Big quiet-window steps: how many, and are they isolated spikes (up-then-down within one reading)
    or sustained (the next steps continue the same way)?"""
    cgm = cgm.dropna().sort_index(); t = cgm.index.values; v = cgm.to_numpy()
    ev = np.sort(events); k = np.searchsorted(ev, t, side="right") - 1
    last = np.where(k >= 0, ev[np.clip(k, 0, None)], np.datetime64("1970-01-01"))
    quiet = (t - last) > np.timedelta64(4, "h")
    dt = np.diff(t) / np.timedelta64(1, "m"); d = np.diff(v)
    ok = quiet[1:] & quiet[:-1] & (dt >= 4) & (dt <= 6)
    n = int(ok.sum())
    big = np.where(ok & (np.abs(d) >= 12))[0]
    spike = sum(1 for i in big if i + 1 < len(d) and d[i] * d[i + 1] < 0 and abs(d[i + 1]) >= 0.6 * abs(d[i]))
    sust = sum(1 for i in big if i + 2 < len(d) and np.sign(d[i + 1]) == np.sign(d[i]) and np.sign(d[i + 2]) == np.sign(d[i]))
    up = int((d[big] > 0).sum())
    return dict(n_steps=n, big_per_1000=1000 * len(big) / max(n, 1), spike_share=spike / max(len(big), 1),
                sustained_share=sust / max(len(big), 1), up_share=up / max(len(big), 1))


def donor_tail(alias: str, ice_root: Path = Path.home() / ".loop-eval/ice_v32") -> dict:
    g = json.load(open(ice_root / "full" / alias / "glucose.json"))
    cgm = pd.Series([x["quantity"] for x in g], index=pd.to_datetime([x["startDate"] for x in g]).tz_localize(None)).sort_index()
    cgm = cgm[~cgm.index.duplicated()]
    m = pd.read_parquet(ice_root / "meals" / f"{alias}.parquet")
    doses = json.load(open(ice_root / "full" / alias / "doses.json"))
    man = [pd.Timestamp(x["startDate"]).tz_localize(None) for x in doses if x["deliveryType"] == "bolus" and not x.get("automatic")]
    ev = np.array(list(pd.to_datetime(m.onset).dt.tz_localize(None).values) + [np.datetime64(x) for x in man], dtype="datetime64[ns]")
    return dict(alias=alias, **tail_anatomy(cgm, ev))


def sim_tail(run: Path) -> dict:
    tr = pickle.load(open(run / "truth.pkl", "rb")); meta = json.load(open(run / "meta.json"))
    cgm = tr["cgm"].sort_index(); cgm = cgm[cgm.index >= meta.get("burn_end", 1800)]
    cgm.index = (EPOCH + pd.to_timedelta(cgm.index, unit="m")).tz_localize(None)
    beh = pd.DataFrame(tr["behavior"], columns=["m", "k", "g", "x"])
    ev_m = list(beh[beh.k.isin(["meal", "snack", "rescue", "retreat", "proactive", "ex_carbs", "free_bolus", "correction", "entry"])].m)
    ev = np.array([np.datetime64((EPOCH + pd.Timedelta(minutes=float(x))).tz_localize(None)) for x in ev_m], dtype="datetime64[ns]")
    P = pickle.load(open(run / "person.pkl", "rb"))
    return dict(alias=run.name, sensor=P.sensor, **tail_anatomy(cgm, ev))


def excursions(t: np.ndarray, v: np.ndarray, hour: np.ndarray, quiet: np.ndarray) -> pd.DataFrame:
    """Monotone runs inside quiet windows that contain a step >= 12 mg/dL/5 min: total excursion,
    duration, local hour, starting glucose, direction."""
    dt = np.diff(t) / np.timedelta64(1, "m"); d = np.diff(v)
    ok = quiet[1:] & quiet[:-1] & (dt >= 4) & (dt <= 6)
    rows, i, n = [], 0, len(d)
    while i < n:
        if not ok[i] or d[i] == 0: i += 1; continue
        sgn = np.sign(d[i]); j = i
        while j + 1 < n and ok[j + 1] and np.sign(d[j + 1]) == sgn: j += 1
        seg = d[i:j + 1]
        if np.abs(seg).max() >= 12:
            rows.append(dict(size=float(seg.sum()), minutes=5 * len(seg), hour=float(hour[i]), g0=float(v[i]), up=bool(sgn > 0)))
        i = j + 1
    return pd.DataFrame(rows)


def donor_excursions(alias: str, ice_root: Path = Path.home() / ".loop-eval/ice_v32") -> pd.DataFrame:
    s = pd.read_parquet(ice_root / "steps" / f"{alias}.parquet", columns=["t1", "bg1", "hour"]).sort_values("t1")
    t = s.t1.dt.tz_localize(None).values; v = s.bg1.to_numpy(); h = s.hour.to_numpy()
    m = pd.read_parquet(ice_root / "meals" / f"{alias}.parquet")
    doses = json.load(open(ice_root / "full" / alias / "doses.json"))
    man = [pd.Timestamp(x["startDate"]).tz_localize(None) for x in doses if x["deliveryType"] == "bolus" and not x.get("automatic")]
    ev = np.sort(np.array(list(pd.to_datetime(m.onset).dt.tz_localize(None).values) + [np.datetime64(x) for x in man], dtype="datetime64[ns]"))
    k = np.searchsorted(ev, t, side="right") - 1
    last = np.where(k >= 0, ev[np.clip(k, 0, None)], np.datetime64("1970-01-01"))
    q = (t - last) > np.timedelta64(4, "h")
    E = excursions(t, v, h, q)
    E["alias"] = alias
    for a, b in ((0, 6), (6, 12), (12, 18), (18, 24)):
        E[f"qh_{a}"] = float((q & (h >= a) & (h < b)).sum() * 5 / 60)
    return E


def sim_excursions(run: Path) -> pd.DataFrame:
    tr = pickle.load(open(run / "truth.pkl", "rb")); meta = json.load(open(run / "meta.json"))
    c = tr["cgm"].dropna().sort_index(); c = c[c.index >= meta.get("burn_end", 1800)]
    tm = c.index.to_numpy().astype(float)
    t = (EPOCH + pd.to_timedelta(tm, unit="m")).tz_localize(None).values
    beh = pd.DataFrame(tr["behavior"], columns=["m", "k", "g", "x"])
    evm = np.sort(beh[beh.k.isin(["meal", "snack", "rescue", "retreat", "proactive", "ex_carbs", "free_bolus", "correction", "entry"])].m.to_numpy().astype(float))
    k = np.searchsorted(evm, tm, side="right") - 1
    quiet = (k < 0) | ((tm - np.where(k >= 0, evm[np.clip(k, 0, None)], -1e18)) > 240)
    h = (tm % 1440) / 60
    E = excursions(t, c.to_numpy(), h, quiet)
    E["alias"] = run.name
    for a, b in ((0, 6), (6, 12), (12, 18), (18, 24)):
        E[f"qh_{a}"] = float((quiet & (h >= a) & (h < b)).sum() * 5 / 60)
    return E


def jump_signature(cgm: pd.Series, events: np.ndarray) -> dict:
    """What surrounds each big quiet-window step (>= 12 mg/dL in 5 min), aligned to the step's sign:
    pre = mean of the 3 steps before, post = mean of the 3 after (mg/dL per 5 min).
      reversal  the next 3 steps undo >= half the jump          (a bias that came on and recovers)
      catch-up  flat before (|pre| < 2), trend after (post >= 2) (the device held back a real move, then caught up)
      step      flat before and after                            (a level shift: bias onset or recovery)
      lead-in   already moving the same way before (pre >= 2)    (a fast physiological move)
    The two hypotheses for donors' excess jumps (Pete, 2026-10-15) predict different classes."""
    cgm = cgm.dropna().sort_index(); t = cgm.index.values; v = cgm.to_numpy()
    ev = np.sort(events); k = np.searchsorted(ev, t, side="right") - 1
    last = np.where(k >= 0, ev[np.clip(k, 0, None)], np.datetime64("1970-01-01"))
    quiet = (t - last) > np.timedelta64(4, "h")
    dt = np.diff(t) / np.timedelta64(1, "m"); d = np.diff(v)
    ok = quiet[1:] & quiet[:-1] & (dt >= 4) & (dt <= 6)
    n = int(ok.sum()); cls = dict(reversal=0, catchup=0, step=0, leadin=0, other=0)
    for i in np.where(ok & (np.abs(d) >= 12))[0]:
        if i < 3 or i + 3 >= len(d) or not ok[i - 3:i + 4].all(): continue
        s = np.sign(d[i]); pre = s * d[i - 3:i].mean(); post_sum = s * d[i + 1:i + 4].sum(); post = post_sum / 3
        if post_sum <= -0.5 * abs(d[i]): cls["reversal"] += 1
        elif abs(pre) < 2 and post >= 2: cls["catchup"] += 1
        elif abs(pre) < 2 and abs(post) < 2: cls["step"] += 1
        elif pre >= 2: cls["leadin"] += 1
        else: cls["other"] += 1
    tot = sum(cls.values())
    return dict(n_steps=n, jumps_per_1000=1000 * tot / max(n, 1), **{f"{c}_per_1000": 1000 * x / max(n, 1) for c, x in cls.items()})


def local_offset(alias: str, ice_root: Path = Path.home() / ".loop-eval/ice_v32") -> pd.Series:
    """The donor's UTC→local offset (minutes) over time, from the ICE steps table's local `hour` (the export
    itself is UTC and carries no zone). Indexed by naive UTC time; changes at DST and travel.

    **Screened across all 206 pilot donors, 2026-12-21** (ice, plus the segment check here): 0 errors,
    0 empty, every value a multiple of 15. Mode offsets land on real zones (-420..-240, +60..+180,
    +480, +660, and one -150 = Newfoundland, a legitimate half-hour zone). 128 donors on one offset,
    56 on two (DST), 22 on three or more; 46 look like travelers. **This is a plausibility screen, not
    a validation** — no donor here has an independently known zone, so it says the offsets are
    well-formed and land on real zones, not that they are right.

    **Do NOT add a minimum-dwell filter to collapse short segments.** 33 of 477 segments last under
    two days and were read as artifacts of this function's own 25-row centered median. They are not:
    at the pool's ~12 steps rows per hour that window spans **2.08 hours**, while the shortest such
    segment is **19.25 h and the median 47.8 h** — nine to twenty-three times the smoother's footprint,
    which therefore cannot manufacture them. They also sit in marginally *denser* input than the long
    segments (12.02 against 11.77 rows/h), the opposite of a recovery artifact. A one- or two-day
    offset excursion is ordinary travel (a day trip across one boundary is exactly a 60-minute
    excursion, and 16 of 31 are 60 minutes). What cannot be told apart from here is travel versus a
    device whose own clock was wrong for a day — but a dwell filter does not separate those either, it
    deletes both.

    **The TIMING of a change is quantized to the UTC day. 265 of 271 changes across all 206 donors
    land within 10 minutes of 00:00 UTC (98 %)**, so durations are whole-day multiples: 47.92 h is two
    UTC days minus one 5-minute step, 23.92 h is one. That accounts for 29 of the 33 short segments
    sitting within 10 minutes of exactly 24 or 48 h, and for 299 of 444 long segments — 67 % — doing
    the same.

    **Once changes are pinned to 00:00 UTC the LOCAL hour of a change is an identity, not an
    observation: it equals the offset.** The clusters at 17-21h are the American donors (-420..-240)
    and those at 01-03h the European ones (+60..+180) — the same event on two clocks. An earlier
    version of this docstring read the 01-03h group as "consistent with DST at 02:00, so those are
    real"; **that is wrong and carries no information about DST either way** (ice, 2026-12-21).

    **And the zero at local midnight was the signature of the mechanism, read here as evidence against
    it.** Per-calendar-day stamping was ruled out on the grounds that no change falls near local
    midnight — but the stamped day is the UTC day, so local midnight is exactly where a change can
    never be, away from offset 0. **Name whose calendar a periodicity is periodic in before ruling it
    out**: the same changes on two clocks give opposite verdicts, and the clock tested was not the one
    the pipeline uses.

    **What follows for a caller.** The recovered ZONE is sound and nothing here dents it. A
    transition's TIME is quantized to the UTC day and carries no sub-day information, so do not build
    anything keyed to the moment of a change; a one- or two-day excursion's boundaries are not resolved
    to the hour, and **the smallest resolvable excursion is one UTC day.** For hour-of-day aggregates
    over months this is immaterial; for anything keyed to a transition it is disqualifying.
    """
    s = pd.read_parquet(ice_root / "steps" / f"{alias}.parquet", columns=["t1", "hour"]).sort_values("t1")
    t = s.t1.dt.tz_convert("UTC").dt.tz_localize(None)
    utc_min = t.dt.hour * 60 + t.dt.minute + t.dt.second / 60.0
    off = ((s.hour.to_numpy() * 60 - utc_min.to_numpy() + 720) % 1440) - 720
    return pd.Series(np.round(off / 15) * 15, index=t.to_numpy()).rolling(25, center=True, min_periods=1).median()


def to_local(times, offset: pd.Series) -> pd.DatetimeIndex:
    """Naive UTC times → naive local times with the donor's offset (nearest steps-table row)."""
    t = pd.DatetimeIndex(times)
    if t.tz is not None: t = t.tz_convert("UTC").tz_localize(None)
    k = np.clip(np.searchsorted(offset.index.values, t.values), 0, len(offset) - 1)
    return t + pd.to_timedelta(offset.to_numpy()[k], unit="m")


def _donor_series(alias, ice_root):
    """CGM and disturbance times in the donor's LOCAL time (the export is UTC)."""
    g = json.load(open(ice_root / "full" / alias / "glucose.json"))
    off = local_offset(alias, ice_root)
    cgm = pd.Series([x["quantity"] for x in g], index=to_local(pd.to_datetime([x["startDate"] for x in g]), off)).sort_index()
    cgm = cgm[~cgm.index.duplicated()]
    m = pd.read_parquet(ice_root / "meals" / f"{alias}.parquet")
    doses = json.load(open(ice_root / "full" / alias / "doses.json"))
    man = pd.to_datetime([x["startDate"] for x in doses if x["deliveryType"] == "bolus" and not x.get("automatic")], utc=True)
    ev = np.concatenate([to_local(pd.to_datetime(m.onset, utc=True), off).values, to_local(man, off).values]).astype("datetime64[ns]")
    return cgm, ev


def donor_jumps(alias: str, ice_root: Path = Path.home() / ".loop-eval/ice_v32") -> dict:
    cgm, ev = _donor_series(alias, ice_root)
    return dict(alias=alias, **jump_signature(cgm, ev))


def sim_jumps(run: Path, resensor: str | None = None, overrides: dict | None = None) -> dict:
    """`resensor`: re-run this sensor family over the person's TRUE glucose (offline, same events) instead of
    reading the CGM the cohort ran with — to see a sensor change without a new closed-loop cohort."""
    tr = pickle.load(open(run / "truth.pkl", "rb")); meta = json.load(open(run / "meta.json"))
    P = pickle.load(open(run / "person.pkl", "rb"))
    if resensor:
        from .sensor import Sensor
        T = tr["truth"]; s = Sensor(resensor if resensor != "same" else P.sensor, np.random.default_rng(P.seed + 7),
                                    compression_rate=0.0, overrides=overrides)
        vals = {}
        for m, g in zip(T.m.to_numpy(), T.bg.to_numpy()):
            r = s.step(float(m), float(g))
            if r: vals[m] = r
        cgm = pd.Series(vals)
    else:
        cgm = tr["cgm"].sort_index()
    cgm = cgm[cgm.index >= meta.get("burn_end", 1800)]
    cgm.index = (EPOCH + pd.to_timedelta(cgm.index, unit="m")).tz_localize(None)
    beh = pd.DataFrame(tr["behavior"], columns=["m", "k", "g", "x"])
    ev_m = list(beh[beh.k.isin(["meal", "snack", "rescue", "retreat", "proactive", "ex_carbs", "free_bolus", "correction", "entry"])].m)
    ev = np.array([np.datetime64((EPOCH + pd.Timedelta(minutes=float(x))).tz_localize(None)) for x in ev_m], dtype="datetime64[ns]")
    return dict(alias=run.name, sensor=P.sensor, **jump_signature(cgm, ev))


def reversal_events(cgm: pd.Series, events: np.ndarray) -> pd.DataFrame:
    """Each quiet-window reversal (a >= 12 mg/dL step whose next 3 steps undo >= half of it): its sign, size,
    local hour, glucose before it, and how many readings until the level is back within 1/3 of the jump."""
    cgm = cgm.dropna().sort_index(); t = cgm.index.values; v = cgm.to_numpy()
    ev = np.sort(events); k = np.searchsorted(ev, t, side="right") - 1
    last = np.where(k >= 0, ev[np.clip(k, 0, None)], np.datetime64("1970-01-01"))
    quiet = (t - last) > np.timedelta64(4, "h")
    dt = np.diff(t) / np.timedelta64(1, "m"); d = np.diff(v)
    ok = quiet[1:] & quiet[:-1] & (dt >= 4) & (dt <= 6)
    hours = pd.DatetimeIndex(t).hour.to_numpy()
    rows = []
    for i in np.where(ok & (np.abs(d) >= 12))[0]:
        if i < 3 or i + 7 >= len(d) or not ok[i - 3:i + 8].all(): continue
        s = np.sign(d[i])
        if s * d[i + 1:i + 4].sum() > -0.5 * abs(d[i]): continue
        base = v[i]; back = next((j for j in range(1, 8) if abs(v[i + 1 + j] - base) <= abs(d[i]) / 3), 8)
        rows.append(dict(sign=int(s), size=float(abs(d[i])), hour=int(hours[i]), g0=float(base), back_readings=back,
                         peak_excursion=float(s * (v[i + 1:i + 4] - base).max() if s > 0 else -(v[i + 1:i + 4] - base).min())))
    return pd.DataFrame(rows)
