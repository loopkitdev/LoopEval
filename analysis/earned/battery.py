"""The earned-complexity statistic battery: glucose statistics by ladder rung, measured
identically on field step tables and on model output.

Input: one person's series as a DataFrame with columns
    t      UTC timestamp of the reading (pandas datetime)
    bg     glucose, mg/dL
    clean  bool, the reading may be scored (ice's `clean` flag on field data; all True on model output)
    hour   local clock hour (float), local_day (int): optional, needed for the clock and day statistics

Everything is computed on a regular 5-minute grid (readings snapped to the nearest slot, unclean
readings set to NaN), so lags and run lengths mean the same thing on every source.

Rungs (docs/agents/earned.md):
    B1  one-point:   location, scale, quantiles, time in bands, skew of log glucose
    B2  two-point:   ACF of glucose, increment scale/tails/ACF, structure function
    B3  path:        excursions above 180, low episodes (rate, depth, length, rebound), runs in range
    B4  variance:    between-day spread and persistence of the daily level (period-level only)
    B5c clock:       hourly profile amplitude, night minus day (period-level only)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

STEP = pd.Timedelta(minutes=5)
QS = [2, 5, 10, 25, 50, 75, 90, 95, 98]
ACF_LAGS = [1, 3, 6, 12, 24, 48]                # 5 min .. 4 h
SF_LAGS = [3, 6, 12, 24]                        # 15, 30, 60, 120 min
MIN_EP = 3                                      # an episode lasts >= 15 min
DAY_MIN_CLEAN = 240                             # of 288 slots, for a day to count

RUNG = {}                                       # statistic name -> rung, filled as statistics are computed


def _r(rung, **kv):
    for k in kv:
        RUNG[k] = rung
    return kv


def from_steps(steps: pd.DataFrame) -> pd.DataFrame:
    """ice_gen.extract step table -> battery input (reading at t1)."""
    return pd.DataFrame({"t": steps["t1"].values, "bg": steps["bg1"].values,
                         "clean": steps["clean"].values, "hour": steps["hour"].values,
                         "local_day": steps["local_day"].values})


def grid(df: pd.DataFrame) -> pd.DataFrame:
    """Snap to a regular 5-min grid. Unclean or missing slots are NaN."""
    t = pd.to_datetime(df["t"])
    t0 = t.min().floor("5min")
    slot = np.rint((t - t0) / STEP).astype(int)
    n = int(slot.max()) + 1
    bg = np.full(n, np.nan)
    ok = df["clean"].to_numpy(bool) & np.isfinite(df["bg"].to_numpy(float))
    bg[slot[ok]] = df["bg"].to_numpy(float)[ok]
    out = pd.DataFrame({"t": t0 + STEP * np.arange(n), "bg": bg})
    for c in ("hour", "local_day"):
        if c in df:
            v = np.full(n, np.nan)
            v[slot] = df[c].to_numpy(float)
            out[c] = pd.Series(v).ffill().bfill().to_numpy()
    return out


def _acf(x, lags):
    m = np.nanmean(x)
    z = x - m
    var = np.nanmean(z * z)
    out = []
    for k in lags:
        a, b = z[:-k], z[k:]
        ok = np.isfinite(a) & np.isfinite(b)
        out.append(np.mean(a[ok] * b[ok]) / var if ok.sum() > 50 and var > 0 else np.nan)
    return out


def _runs(mask):
    """(start, length) of True runs in a boolean array."""
    m = np.r_[False, mask, False].astype(int)
    d = np.diff(m)
    s, e = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return s, e - s


def one_point(bg):
    x = bg[np.isfinite(bg)]
    if len(x) < 100:
        return {}
    q = np.percentile(x, QS)
    lx = np.log(x)
    out = _r("B1", mean=x.mean(), sd=x.std(), cv=x.std() / x.mean(), iqr=q[5] - q[3],
             t54=100 * np.mean(x < 54), t70=100 * np.mean(x < 70), tir=100 * np.mean((x >= 70) & (x <= 180)),
             t180=100 * np.mean(x > 180), t250=100 * np.mean(x > 250),
             skew_log=float(pd.Series(lx).skew()))
    out.update(_r("B1", **{f"p{k}": v for k, v in zip(QS, q)}))
    return out


def two_point(bg):
    d = np.diff(bg)                                         # 5-min increments, NaN across gaps
    dd = d[np.isfinite(d)]
    if len(dd) < 100:
        return {}
    out = _r("B2", d_sd=dd.std(), d_mad=np.median(np.abs(dd - np.median(dd))),
             d_kurt=float(pd.Series(dd).kurt()), d_q01=np.percentile(dd, 1), d_q99=np.percentile(dd, 99))
    out.update(_r("B2", **{f"acf_{k * 5}": v for k, v in zip(ACF_LAGS, _acf(bg, ACF_LAGS))}))
    out.update(_r("B2", **{f"dacf_{k * 5}": v for k, v in zip([1, 2, 3, 6], _acf(d, [1, 2, 3, 6]))}))
    for k in SF_LAGS:
        a = bg[k:] - bg[:-k]
        a = a[np.isfinite(a)]
        out.update(_r("B2", **{f"sf_{k * 5}": np.sqrt(np.mean(a * a)) if len(a) > 50 else np.nan}))
    return out


def path(bg, days):
    """Episode statistics; `days` = clean days covered, for rates."""
    out = {}
    fin = np.isfinite(bg)
    hi = np.where(fin, bg > 180, False)
    s, L = _runs(hi)
    keep = L >= MIN_EP
    s, L = s[keep], L[keep]
    peaks = [np.nanmax(bg[a:a + n]) for a, n in zip(s, L)]
    out.update(_r("B3", hi_rate=len(s) / days, hi_dur_med=np.median(L) * 5 if len(L) else np.nan,
                  hi_peak_med=np.median(peaks) if peaks else np.nan))
    lo = np.where(fin, bg < 70, False)
    s, L = _runs(lo)
    keep = L >= MIN_EP
    s, L = s[keep], L[keep]
    nad = [np.nanmin(bg[a:a + n]) for a, n in zip(s, L)]
    reb, rec = [], []
    for a, n in zip(s, L):
        after = bg[a + n:a + n + 24]                          # 2 h after the low ends
        if np.isfinite(after).sum() >= 18:
            reb.append(np.nanmax(after))
            up = np.flatnonzero(after >= 100)
            rec.append((up[0] + 1) * 5 if len(up) else 125)
    out.update(_r("B3", lo_rate=len(s) / days, lo_dur_med=np.median(L) * 5 if len(L) else np.nan,
                  lo_nadir_med=np.median(nad) if nad else np.nan,
                  lo_rebound_med=np.median(reb) if reb else np.nan,
                  lo_rec100_med=np.median(rec) if rec else np.nan))
    inr = np.where(fin, (bg >= 70) & (bg <= 180), False)
    s, L = _runs(inr)
    out.update(_r("B3", inrange_run_med=np.median(L) * 5 if len(L) else np.nan,
                  inrange_run_p90=np.percentile(L, 90) * 5 if len(L) else np.nan))
    return out


def _days(g):
    if "local_day" not in g:
        return None
    by = g.groupby("local_day")["bg"]
    n = by.count()
    good = n[n >= DAY_MIN_CLEAN].index
    return g[g["local_day"].isin(good)]


def variance(g):
    gd = _days(g)
    if gd is None or gd["local_day"].nunique() < 7:
        return {}
    dm = gd.groupby("local_day")["bg"].mean()
    tir_d = gd.groupby("local_day")["bg"].apply(lambda x: 100 * np.mean((x >= 70) & (x <= 180)))
    total = gd["bg"].var()
    within = gd.groupby("local_day")["bg"].var().mean()
    full = dm.reindex(range(int(dm.index.min()), int(dm.index.max()) + 1))
    a, b = full.values[:-1], full.values[1:]
    ok = np.isfinite(a) & np.isfinite(b)
    return _r("B4", day_mean_sd=dm.std(), day_share=max(0.0, 1 - within / total),
              day_ac1=np.corrcoef(a[ok], b[ok])[0, 1] if ok.sum() > 5 else np.nan,
              day_tir_sd=tir_d.std())


def clock(g):
    if "hour" not in g:
        return {}
    x = g[np.isfinite(g["bg"])]
    hm = x.groupby(np.floor(x["hour"]).astype(int) % 24)["bg"].mean()
    if len(hm) < 24:
        return {}
    night = x[(x["hour"] >= 0) & (x["hour"] < 6)]["bg"].mean()
    day = x[(x["hour"] >= 8) & (x["hour"] < 22)]["bg"].mean()
    return _r("B5c", hour_amp=hm.max() - hm.min(), night_minus_day=night - day)


def period_stats(df: pd.DataFrame, gridded=False) -> dict:
    """All rungs for one person over one period."""
    g = df if gridded else grid(df)
    bg = g["bg"].to_numpy(float)
    days = np.isfinite(bg).sum() / 288
    if days < 3:
        return {}
    out = {"days": days}
    out.update(one_point(bg))
    out.update(two_point(bg))
    out.update(path(bg, days))
    out.update(variance(g))
    out.update(clock(g))
    return out


def day_windows(df: pd.DataFrame, gridded=False) -> pd.DataFrame:
    """One row per clean local day: the B1-B3 statistics of that day alone (the classifier's input)."""
    g = df if gridded else grid(df)
    gd = _days(g)
    rows = []
    if gd is None:
        return pd.DataFrame()
    for day, x in gd.groupby("local_day"):
        bg = x["bg"].to_numpy(float)
        r = {"local_day": int(day)}
        r.update(one_point(bg))
        r.update(two_point(bg))
        r.update(path(bg, np.isfinite(bg).sum() / 288))
        rows.append(r)
    return pd.DataFrame(rows)


def rung_of(name: str) -> str:
    """Rung of a statistic by name (works in any process, unlike RUNG)."""
    if name in RUNG:
        return RUNG[name]
    if name.startswith(("acf_", "dacf_", "sf_", "d_")):
        return "B2"
    if name.startswith(("hi_", "lo_", "inrange_")):
        return "B3"
    if name.startswith("day_"):
        return "B4"
    if name in ("hour_amp", "night_minus_day"):
        return "B5c"
    return "B1"
