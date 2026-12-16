#!/usr/bin/env python3
"""Window dataset for the low-dimensional / regime / excursion-bound study.

One row every 30 min per person, wherever the past 3 h of CGM and the next 4 h
are usable and nothing is disrupted from -3 h to +4 h. Each row holds:

  g000..g036   glucose over the past 3 h, 5-min steps, oldest first (g036 = now)
  u00..u23     delivery over the past 6 h in 15-min bins, as a multiple of the
               person's median scheduled basal rate (1.0 = running at schedule)
  h00..h23     hourly mean glucose over the past 24 h, oldest first (NaN if thin)
  d30 d60 d120 glucose change ahead;  mx120 mn120 mx240 mn240 future max/min
               minus now (excursion bounds)
  cob_now      announced carbs on board now;  carb_next2h  carbs entered in the next 2 h
  hour alias   local hour, person

Delivery is basal_eff/12 + bolus_u (lesson 45). Interpolates CGM gaps of at most
15 min only. Writes OUT/lowdim/windows.pkl (float32).
Run:  nice -n 10 python3 lowdim.py [cohort|broad]   (broad: ~/.loop-eval/broad_bed/lowdim/)
"""
from __future__ import annotations

import sys
from pathlib import Path

import os

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style as S                                            # noqa: E402

LOUT = S.OUT / "lowdim"
STEP = 6            # anchor every 30 min
PAST = 36           # 3 h of 5-min steps before now
FUT = 48            # 4 h ahead
UPAST = 72          # 6 h of delivery


MECH = ["m_hyper", "m_haaf", "m_t_meal", "m_t_rise", "m_lo3h", "m_need12", "m_need24"]


def mechanisms(bg: np.ndarray, u: np.ndarray, dcob: np.ndarray) -> np.ndarray:
    """Causal state variables named after the additive simulator's components.

    m_hyper  B11 hyperglycaemia-induced resistance: target 0.26*clip((G-140)/220, 0, 1),
             approached with tau 6 h while above it, decaying with tau 24 h
    m_haaf   A9 HAAF: counter-regulation capacity, x0.6 per 2 h below 54, recovering over ~60 h
    m_t_meal minutes since the last announced carb entry (>= 5 g), capped at 720
    m_t_rise minutes since the last glucose rise onset (15-min velocity >= +1 after 30 min < +0.5)
    m_lo3h   lowest glucose in the past 3 h
    m_need12 / m_need24  delivery over the past 12 / 24 h as a multiple of schedule
    """
    n = len(bg)
    g = pd.Series(bg).ffill().fillna(120).to_numpy()
    tgt = 0.26 * np.clip((g - 140) / 220, 0, 1)
    hyp = np.zeros(n); haaf = np.ones(n)
    a_up, a_dn = 1 - np.exp(-5 / 360), 1 - np.exp(-5 / 1440)
    k_lo, a_rec = 0.6 ** (5 / 120), 1 - np.exp(-5 / (60 * 60 / 3))
    for j in range(1, n):
        a = a_up if tgt[j] > hyp[j - 1] else a_dn
        hyp[j] = hyp[j - 1] + a * (tgt[j] - hyp[j - 1])
        haaf[j] = haaf[j - 1] * k_lo if g[j] < 54 else haaf[j - 1] + a_rec * (1 - haaf[j - 1])
    def since(ev):
        last = np.where(ev, np.arange(n), np.nan)
        last = pd.Series(last).ffill().to_numpy()
        return np.minimum((np.arange(n) - last) * 5, 720.0)
    vel = np.r_[[np.nan] * 3, bg[3:] - bg[:-3]] / 15
    prevmax = pd.Series(vel).shift(1).rolling(6, min_periods=5).max().to_numpy()
    lo3h = pd.Series(bg).rolling(37, min_periods=20).min().to_numpy()
    uf = pd.Series(u).fillna(1.0)
    need12 = uf.rolling(144, min_periods=120).mean().to_numpy()
    need24 = uf.rolling(288, min_periods=240).mean().to_numpy()
    return np.column_stack([hyp, haaf, since(dcob >= 5), since((vel >= 1) & (prevmax < 0.5)),
                            lo3h, need12, need24])


BED = Path(os.path.expanduser("~/.loop-eval/broad_bed"))


def _load(alias: str, bed: str) -> pd.DataFrame:
    return S.load(alias) if bed == "cohort" else pd.read_pickle(BED / "panels" / f"{alias}.pkl")


def windows(alias: str, bed: str = "cohort") -> pd.DataFrame:
    p = _load(alias, bed)
    p = p[~p.index.duplicated()]
    p = p.reindex(pd.date_range(p.index[0], p.index[-1], freq="5min"))
    bg = p["bg"].interpolate(limit=3, limit_area="inside").to_numpy()
    raw_ok = np.isfinite(bg)
    dis = p["disrupted"].fillna(True).astype(bool).to_numpy()
    sched = p["basal_sched"].to_numpy()
    unit = float(np.nanmedian(sched[sched > 0])) if (sched > 0).any() else np.nan
    if not np.isfinite(unit):
        return pd.DataFrame()
    u = ((p["basal_eff"] / 12 + p["bolus_u"].fillna(0)) / (unit / 12)).to_numpy()
    cob = p["cob"].fillna(0).to_numpy()
    dcob = np.r_[0, np.diff(cob)].clip(0)
    hr = p["tod_min"].to_numpy() // 60
    n = len(bg)
    hourly = pd.Series(bg).rolling(12, min_periods=8).mean().to_numpy()
    mech = mechanisms(bg, u, dcob)
    rows, idx = [], []
    for i in range(max(UPAST, 288), n - FUT, STEP):
        if dis[i - PAST:i + FUT + 1].any():
            continue
        g = bg[i - PAST:i + 1]
        f = bg[i + 1:i + FUT + 1]
        if not np.isfinite(g).all() or np.isfinite(f).mean() < 0.8:
            continue
        if not (np.isfinite(bg[i + 6]) and np.isfinite(bg[i + 12]) and np.isfinite(bg[i + 24])):
            continue
        uu = u[i - UPAST + 1:i + 1]
        if np.isnan(uu).mean() > 0.1:
            continue
        ub = np.nanmean(uu.reshape(24, 3), axis=1)
        hh = hourly[i - 287:i + 1:12][-24:]
        rec = np.concatenate([g, ub, hh, [
            bg[i + 6] - bg[i], bg[i + 12] - bg[i], bg[i + 24] - bg[i],
            np.nanmax(f[:24]) - bg[i], np.nanmin(f[:24]) - bg[i],
            np.nanmax(f) - bg[i], np.nanmin(f) - bg[i],
            cob[i], dcob[i + 1:i + 25].sum(), hr[i], raw_ok[i - PAST:i + 1].mean()],
            mech[i]])
        rows.append(rec); idx.append(i)
    if not rows:
        return pd.DataFrame()
    cols = ([f"g{k:03d}" for k in range(PAST + 1)] + [f"u{k:02d}" for k in range(24)]
            + [f"h{k:02d}" for k in range(24)]
            + ["d30", "d60", "d120", "mx120", "mn120", "mx240", "mn240",
               "cob_now", "carb_next2h", "hour", "raw_frac"] + MECH)
    t = pd.DataFrame(np.asarray(rows, dtype=np.float32), columns=cols)
    t["alias"] = alias
    t["t"] = p.index[[int(x) for x in idx]]
    return t


def main() -> int:
    bed = sys.argv[1] if len(sys.argv) > 1 else "cohort"
    od = LOUT if bed == "cohort" else BED / "lowdim"
    od.mkdir(exist_ok=True)
    aliases = S.cohort().alias if bed == "cohort" else pd.read_csv(BED / "weights.csv").alias
    out = []
    for a in aliases:
        if bed != "cohort" and not (BED / "panels" / f"{a}.pkl").exists():
            continue
        try:
            w = windows(a, bed)
        except Exception as ex:                       # noqa: BLE001
            print(f"  {a}: {type(ex).__name__} {ex}")
            continue
        if len(w):
            w["k"] = np.arange(len(w), dtype=np.int32)   # time order within person
            out.append(w)
    t = pd.concat(out, ignore_index=True)
    t.to_pickle(od / "windows.pkl")
    print(f"windows.pkl — {len(t):,} windows, {t.alias.nunique()} people")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
