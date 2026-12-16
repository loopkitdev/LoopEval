#!/usr/bin/env python3
"""Screen measures for the broad bed, computed from local exports (no warehouse).

The same quantities as screen_cohort.py, from each donor's export over the common window
2026-06-01 -> 2026-10-07, so the broad bed and the representative cohort are comparable:

  wear                      share of 5-min slots holding a reading
  days_220                  share of days with >= 220 slots (Forlenza 2024's inclusion rule: >= 75%)
  tir / t70 / t54           on 5-min slot means (a 1-min sensor would otherwise weigh 5x)
  user_boluses_per_day      boluses with automatic = false (the ETL has already dropped
                            HealthKit mirrors and second-app duplicates)
  auto_boluses_per_day, tdd, carb_entries_per_day
  loop_frac                 share of days holding at least one Loop dosing decision
  settings_sessions_per_30d a session is a cluster of schedule changes (raw basal, ISF, CR,
                            target, suspend threshold) whose onsets fall within 24 h of the first;
                            an onset is where the schedule first differs from 24 h earlier. This
                            reconstructs editing sessions from the dated schedules, since the
                            export keeps no edit log; its agreement with screen_cohort.py is
                            checked on the donors both hold.
  overrides_per_30d         override activations
  tir_h1 / tir_h2, t70_h1 / t70_h2   first and second half of the window (estimator 3's check)

Sources, in priority order when a person is in more than one (deduplicated through the alias
maps, in memory): pilot (ice_v33), x (ice_x32), e (ice_e32), cycle (cycle_v32).
Writes ~/.loop-eval/broad_bed/measures.csv (aliases only; ids never leave memory).
Run:  nice -n 10 python3 screen_local.py
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HOME = Path(os.path.expanduser("~/.loop-eval"))
OUTD = HOME / "broad_bed"
SETS = [("pilot", "ice_v33/full"), ("x", "ice_x32/full"), ("e", "ice_e32/full"), ("cycle", "cycle_v32/full")]
W0, W1 = pd.Timestamp("2026-06-01", tz="UTC"), pd.Timestamp("2026-10-07", tz="UTC")
DAYS = (W1 - W0).days
MID = W0 + (W1 - W0) / 2


def _onsets(tl: list, key: str = "value") -> list:
    if not tl:
        return []
    df = pd.DataFrame(tl)
    s = pd.Series(df[key].astype(str).to_numpy(), index=pd.to_datetime(df.startDate, format="ISO8601", utc=True))
    s = s[~s.index.duplicated(keep="last")].sort_index()
    grid = pd.date_range(max(s.index.min(), W0) + pd.Timedelta("1D"), min(s.index.max(), W1), freq="15min")
    if len(grid) < 2:
        return []
    cur = s.reindex(s.index.union(grid)).ffill().reindex(grid).to_numpy()
    prev = s.reindex(s.index.union(grid - pd.Timedelta("1D"))).ffill().reindex(grid - pd.Timedelta("1D")).to_numpy()
    d = cur != prev
    return list(grid[1:][d[1:] & ~d[:-1]])


def sessions(th: dict) -> int:
    on = []
    for k in ("rawBasal", "rawSensitivity", "rawCarbRatio"):
        on += _onsets(th.get(k) or th.get(k.replace("raw", "").lower()) or [])
    tg = th.get("rawTarget") or th.get("target") or []
    if tg:
        on += _onsets([{"startDate": x["startDate"], "value": json.dumps({k: v for k, v in x.items() if k not in ("startDate", "endDate")}, sort_keys=True)} for x in tg])
    on += _onsets(th.get("suspendThresholdTimeline") or [])
    n, last = 0, None
    for t in sorted(on):
        if last is None or t - last > pd.Timedelta("24h"):
            n += 1; last = t
    return n


def tir_block(v: np.ndarray) -> tuple:
    if not len(v):
        return (np.nan,) * 3
    return 100 * np.mean((v >= 70) & (v <= 180)), 100 * np.mean(v < 70), 100 * np.mean(v < 54)


def measure(job: tuple) -> dict | None:
    src, d = job
    try:
        man = json.loads((d / "_export_manifest.json").read_text())
        g = pd.DataFrame(json.loads((d / "glucose.json").read_text()))
        g["t"] = pd.to_datetime(g.startDate, format="ISO8601", utc=True)
        g = g[(g.t >= W0) & (g.t < W1)]
        slot = g.groupby(g.t.dt.floor("5min")).quantity.mean()
        dz = pd.DataFrame(json.loads((d / "doses.json").read_text()))
        dz["t"] = pd.to_datetime(dz.startDate, format="ISO8601", utc=True)
        dz = dz[(dz.t >= W0) & (dz.t < W1)]
        bol = dz[dz.deliveryType.eq("bolus")]
        cb = pd.DataFrame(json.loads((d / "carbs.json").read_text()) or [{"startDate": None}])
        ct = pd.to_datetime(cb.startDate, format="ISO8601", utc=True, errors="coerce")
        ncarb = int(((ct >= W0) & (ct < W1)).sum())
        dt = pd.read_csv(d / "decision_times.csv", usecols=["t"])
        dts = pd.to_datetime(dt.t, format="ISO8601", utc=True)
        loop_days = dts[(dts >= W0) & (dts < W1)].dt.floor("1D").nunique()
        th = json.loads((d / "therapy.json").read_text())
        ow = [pd.Timestamp(x.get("startDate") or x.get("start")) for x in th.get("overrideWindows", [])
              if (x.get("startDate") or x.get("start"))]
        ow = [x.tz_convert("UTC") if x.tzinfo else x.tz_localize("UTC") for x in ow]
        n_ov = sum(1 for x in ow if W0 <= x < W1)
        v = slot.to_numpy(float); vt = slot.index
        a, b, c = tir_block(v)
        a1, b1, _ = tir_block(v[vt < MID]); a2, b2, _ = tir_block(v[vt >= MID])
        h1 = bol[bol.t < MID]
        return dict(alias=d.name, set=src, fp=man.get("uid_fingerprint"), data_version=man.get("data_version"),
                    wear=len(slot) / (DAYS * 288),
                    days_220=float((slot.groupby(slot.index.floor("1D")).size() >= 220).sum()) / DAYS, tir=a, t70=b, t54=c, mean_bg=float(np.mean(v)) if len(v) else np.nan,
                    user_boluses_per_day=int((~bol.automatic.astype(bool)).sum()) / DAYS,
                    auto_boluses_per_day=int(bol.automatic.astype(bool).sum()) / DAYS,
                    tdd=float(dz.volume.sum()) / DAYS, carb_entries_per_day=ncarb / DAYS,
                    loop_frac=loop_days / DAYS, settings_sessions_per_30d=sessions(th) / DAYS * 30,
                    overrides_per_30d=n_ov / DAYS * 30,
                    tir_h1=a1, tir_h2=a2, t70_h1=b1, t70_h2=b2,
                    user_boluses_per_day_h1=int((~h1.automatic.astype(bool)).sum()) / (DAYS / 2))
    except Exception as ex:                           # noqa: BLE001
        print(f"  {src}/{d.name}: {type(ex).__name__} {ex}", flush=True)
        return None


def main() -> int:
    OUTD.mkdir(exist_ok=True)
    jobs = [(s, p) for s, root in SETS for p in sorted((HOME / root).iterdir()) if (p / "glucose.json").exists()]
    print(f"{len(jobs)} exports", flush=True)
    with ProcessPoolExecutor(6) as ex:
        rows = [r for r in ex.map(measure, jobs, chunksize=4) if r]
    m = pd.DataFrame(rows)
    # identity lives only in the alias maps; join in memory, write aliases only
    maps = {"pilot": ["ice/alias_map.json"], "x": ["ice/alias_map_x.json"],
            "e": ["ice/alias_map_e.json", "ice/alias_map_e_new.json"], "cycle": ["cycle_v32/alias_map.json"]}
    uid = {}
    for st, fs in maps.items():
        for f in fs:
            for a, u in json.loads((HOME / f).read_text()).items():
                uid[(st, a)] = u
    m["uid"] = [uid.get((st, a)) for st, a in zip(m.set, m.alias)]
    missing = m.uid.isna().sum()
    assert missing == 0, f"{missing} exports with no alias-map entry"
    order = {st: i for i, (st, _) in enumerate(SETS)}
    m["prio"] = m.set.map(order)
    m = m.sort_values(["uid", "prio"]).drop_duplicates("uid").drop(columns="prio")
    coh = {}
    for f in (HOME / "trait-cohort").glob("*alias_map.json"):
        for a, u in json.loads(f.read_text()).items():
            coh[u] = a
    m["cohort_alias"] = m.uid.map(coh)
    m = m.drop(columns=["uid", "fp"])
    m.to_csv(OUTD / "measures.csv", index=False)
    print(f"measures.csv: {len(m)} distinct donors; {m.cohort_alias.notna().sum()} also in a trait-cohort map", flush=True)
    print(m.groupby("set").size())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
