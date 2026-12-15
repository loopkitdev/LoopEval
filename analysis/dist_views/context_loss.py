#!/usr/bin/env python3
"""Goal item 4: where the field's time outside 70-180 goes, by context (broad bed, weighted).

Every 5-min CGM step outside range is given exactly one context, first match wins:
  disruption      the panel marks the step disrupted (pump/Loop not delivering)
  sensor          a compression-like night low (22-07 h): a low episode of <= 45 min reached by a fall
                  of >= 40 mg/dL over the 30 min before, back within 15 mg/dL of the pre-fall level
                  within 60 min; or a high inside an excursion flagged c_compress
  low             any other step < 70
  rebound         a high inside an excursion that starts below 70 or within 90 min of a reading < 70,
                  or after >= 60 min of withheld delivery (c_low90 / cls rebound / c_withheld)
  unannounced     a high inside an unannounced meal-like excursion (no carb entry from 45 min
                  before the trough to the peak; not compression, slow drift or rebound)
  meal_from_range / meal_from_high
                  a high inside an announced excursion, or any other high within 4 h of a carb entry,
                  split by glucose at that carb entry (<= 180 / > 180)
  drift_night     a high inside a slow night ramp (c_slow), or any remaining high at 00-06 local
  after_correction  a remaining high within 4 h of a manual non-meal bolus (>= 0.3 U, no carb +-30 min)
  drift_day       any remaining high (no carb entry in the last 4 h)
An excursion (unannounced_field.excursions: trough -> peak >= +40 within 150 min) owns the steps from
its trough until glucose is back under 180 after the peak (at most 6 h past the peak).

Recoverable TIR per context, two numbers:
  ceiling    all of the context's out-of-range time (if every such step were brought into range)
  excess     each episode down to the person's own typical one: sum over episodes that went out of
             range of max(0, minutes out of range - the person's median for that context); persons with
             < 4 such episodes use the stratum's median. What fixing the worse half would return. Episodes are excursions
             (meal contexts, rebound), low episodes (low), local nights (drift_night), days
             (drift_day, after_correction, announced_tail). Disruption and sensor get no excess number.
Weighted per person with weight_cal over 2026-06-01 -> 10-07; strata by bolus frequency (weights.csv
dosing) and announcing group (announce.csv announced_share: rare < 0.25, partial, full >= 0.75).
Writes ~/.loop-eval/broad_bed/context_loss/{per_person.csv,summary.json}.
Run:  nice -n 10 python3 context_loss.py
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import predictability as PR                                  # noqa: E402
import unannounced_field as UF                               # noqa: E402

OUT = PR.BED / "context_loss"
CTX = ["disruption", "sensor", "low", "rebound", "unannounced", "meal_from_range", "meal_from_high", "drift_night",
       "after_correction", "drift_day"]


def _load(a):
    return pd.read_pickle(PR.BED / "panels" / f"{a}.pkl")


def person(a: str) -> dict | None:
    UF.S.load = _load
    try:
        f = UF.frame(a)
    except Exception:                                         # noqa: BLE001
        return None
    f["alias"] = a
    p = _load(a); p = p[~p.index.duplicated()].reindex(f["idx"])
    bg, n = f["bg"], f["n"]
    ok = np.isfinite(bg)
    if ok.sum() < 288 * 14:
        return None
    hi, lo = ok & (bg > 180), ok & (bg < 70)
    hour = f["hour"]
    ctx = np.full(n, "", object)
    ep = np.full(n, -1)                                      # episode id per step (for 'realistic')
    # excursions own their highs
    E = UF.excursions(f)
    for k, e in enumerate(E):
        i, pk = e["i"], e["pk"]
        j = pk
        while j < min(pk + 72, n - 1) and not (np.isfinite(bg[j]) and bg[j] < 180):
            j += 1
        if e.get("c_compress"):
            c = "sensor"
        elif e["cls"] == "rebound" or e.get("c_low90") or e.get("c_withheld"):
            c = "rebound"
        elif e.get("c_slow"):
            c = "drift_night"
        else:
            c = e["cls"]                                     # announced / unannounced
        seg = slice(i, j + 1)
        ctx[seg] = np.where(hi[seg], c, ctx[seg]); ep[seg] = np.where(hi[seg], 1_000_000 + k, ep[seg])
    # lows: compression-like night lows are sensor
    lo_run = np.flatnonzero(np.diff(np.r_[0, lo.astype(int), 0]))
    for s, e_ in zip(lo_run[::2], lo_run[1::2]):
        h = hour[s]; c = "low"
        pre = bg[max(s - 6, 0):s]; post = bg[e_:min(e_ + 12, n)]
        if (h >= 22 or h < 7) and e_ - s <= 9 and np.isfinite(pre).any() and np.isfinite(post).any():
            lvl = np.nanmax(pre)
            if lvl - np.nanmin(bg[s:e_]) >= 40 and np.nanmax(post) >= lvl - 15:
                c = "sensor"
        ctx[s:e_] = c; ep[s:e_] = 2_000_000 + s
    # remaining highs
    cc = np.r_[0, np.cumsum(f["carb"])]
    idx = np.arange(n)
    carb4h = (cc[idx + 1] - cc[np.maximum(idx - 47, 0)]) > 0
    man = p.manual_bolus_u.fillna(0).to_numpy() if "manual_bolus_u" in p else np.zeros(n)
    carb_near = (cc[np.minimum(idx + 7, n)] - cc[np.maximum(idx - 6, 0)]) > 0
    corr = (man >= 0.3) & ~carb_near
    kc = np.r_[0, np.cumsum(corr)]
    corr4h = (kc[idx + 1] - kc[np.maximum(idx - 47, 0)]) > 0
    day = (idx // 288)
    rest = hi & (ctx == "")
    ctx[rest & carb4h] = "announced_tail"
    ep[rest & carb4h] = 4_000_000 + day[rest & carb4h]
    r2 = rest & ~carb4h
    ctx[r2 & (hour < 6)] = "drift_night"
    ctx[r2 & (hour >= 6) & corr4h] = "after_correction"
    ctx[r2 & (hour >= 6) & ~corr4h] = "drift_day"
    ep[r2] = 3_000_000 + day[r2] * 2 + (hour[r2] < 6)
    # announced meals, split by glucose at the carb entry (a meal entered above 180 starts out of range)
    cpos = np.flatnonzero(f["carb"])
    meal = (ctx == "announced") | (ctx == "announced_tail")
    if meal.any():
        mi = np.flatnonzero(meal)
        k = np.searchsorted(cpos, mi, side="right") - 1
        b0 = np.where(k >= 0, bg[cpos[np.maximum(k, 0)]], np.nan)
        ctx[mi] = np.where(b0 > 180, "meal_from_high", "meal_from_range")
    ctx[f["dis"] & (hi | lo)] = "disruption"                # disruption overrides everything
    oor = hi | lo
    tot = ok.sum()
    r = {"alias": a, "n": int(tot), "tir": float(1 - oor.sum() / tot), "t70": float(lo.sum() / tot),
         "t180": float(hi.sum() / tot)}
    epi = {}
    for c in CTX:
        m = oor & (ctx == c)
        r[f"pts_{c}"] = 100 * m.sum() / tot
        if c not in ("disruption", "sensor"):
            e = pd.Series(1, index=ep[m]).groupby(level=0).sum() * 5     # minutes out of range per episode
            epi[c] = e.to_numpy()
    return r, epi


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    W = pd.read_csv(PR.BED / "weights.csv").set_index("alias")
    A = pd.read_csv(PR.BED / "announce.csv").set_index("alias")
    ppl = sorted(a for a in W.index if (PR.BED / "panels" / f"{a}.pkl").exists())
    with ProcessPoolExecutor(8) as ex:
        res = [x for x in ex.map(person, ppl, chunksize=4) if x is not None]
    P = pd.DataFrame([x[0] for x in res]).set_index("alias")
    EP = {x[0]["alias"]: x[1] for x in res}
    P["w"] = W.weight_cal.reindex(P.index)
    P["dosing"] = W.dosing.reindex(P.index)
    P["announce"] = pd.cut(A.announced_share.reindex(P.index), [-0.01, 0.25, 0.75, 1.01],
                           labels=["rare", "partial", "full"]).astype(str)
    # realistic: each episode down to the person's (or stratum's) 25th percentile
    q25_str = {}
    for c in CTX[2:]:
        for s, g in P.groupby("dosing"):
            v = np.concatenate([EP[a].get(c, np.zeros(0)) for a in g.index]) if len(g) else np.zeros(0)
            q25_str[(c, s)] = float(np.quantile(v, 0.5)) if len(v) else 0.0
    for c in CTX[2:]:
        rec = []
        for a in P.index:
            e = EP[a].get(c, np.zeros(0))
            q = np.quantile(e, 0.5) if len(e) >= 4 else q25_str[(c, P.dosing[a])]
            rec.append(100 * np.clip(e - q, 0, None).sum() / 5 / P.n[a])
        P[f"rec_{c}"] = rec
    P.to_csv(OUT / "per_person.csv")

    def summ(d: pd.DataFrame) -> dict:
        w = d.w / d.w.sum()
        out = {"people": int(len(d)), "tir": round(float((d.tir * w).sum() * 100), 2),
               "t70": round(float((d.t70 * w).sum() * 100), 2), "t180": round(float((d.t180 * w).sum() * 100), 2),
               "ceiling_pts": {c: round(float((d[f"pts_{c}"] * w).sum()), 2) for c in CTX},
               "excess_pts": {c: round(float((d[f"rec_{c}"] * w).sum()), 2) for c in CTX[2:]}}
        return out
    S = {"all": summ(P)}
    S["by_dosing"] = {s: summ(g) for s, g in P.groupby("dosing")}
    S["by_announce"] = {s: summ(g) for s, g in P.groupby("announce")}
    (OUT / "summary.json").write_text(json.dumps(S, indent=1))
    print(json.dumps(S, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
