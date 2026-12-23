#!/usr/bin/env python3
"""Did the boluses before S3/S4 lows follow Loop's recommendation? (situations track, loopeval 2026-12-14)

--pull: ONE warehouse block. Every bolus-screen dosingDecision (reason not 'loop' / 'updateRemoteRecommendation')
for the broad bed's donors, 2026-06-01 -> 10-07: time, reason, recommendedBolus, requestedBolus, the carb entry saved
with it (food) and the entry it replaced (originalFood), IOB and COB. Written by alias; no id leaves this process.
Analysis (no flag): matches each manual bolus (panel manual_bolus_u) to the bolus-screen decision just before it,
then compares boluses in the 3 h before S3 / S4 lows with the same person's other boluses.
Output: runs/2026-12-13-situations/bolus_rec/
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
HOME = Path(os.path.expanduser(os.environ.get("LOOPEVAL_HOME", "~/.loop-eval")))
BED = HOME / "broad_bed"
RUNS = Path(os.path.expanduser(os.environ.get("LOOPEVAL_RUNS", "~/.loop-eval/runs")))
OUT = RUNS / "2026-12-13-situations" / "bolus_rec"
TBL = os.environ.get("TIDEPOOL_TABLE") or "prod.default.device_data"
MAPS = {"pilot": ["ice/alias_map.json"], "x": ["ice/alias_map_x.json"], "e": ["ice/alias_map_e.json", "ice/alias_map_e_new.json"],
        "cycle": ["cycle_v32/alias_map.json"]}
W0_MS, W1_MS = 1780272000000, 1791331200000   # 2026-06-01, 2026-10-07 UTC
# Tidepool stores `time` two ways and reading only the $numberLong form gives the
# other a NULL time, which then fails every window filter silently. Use the ETL's
# one definition rather than a local copy (eda lesson 78).
from loopeval_analysis.tidepool.etl import T_MS as T  # noqa: E402


def _num(col: str, path: str) -> str:
    return (f"COALESCE(CAST(get_json_object(CAST({col} AS STRING),'{path}.$numberDouble') AS DOUBLE), "
            f"CAST(get_json_object(CAST({col} AS STRING),'{path}.$numberInt') AS DOUBLE))")


def amap() -> dict[str, str]:
    w = pd.read_csv(BED / "weights.csv")
    out = {}
    for s, al in w.groupby("set").alias:
        m = {}
        for f in MAPS[s]:
            m.update(json.loads((HOME / f).read_text()))
        for a in al:
            if a in m:
                out[a] = m[a]
    return out


def pull() -> None:
    from loopeval_analysis.tidepool.conn import query
    m = amap()
    inv = {u: a for a, u in m.items()}
    ids = ",".join(f"'{u}'" for u in sorted(inv))
    q = f"""SELECT _userId AS u, {T} AS t_ms, CAST(reason AS STRING) AS reason,
        {_num('recommendedBolus', '$.amount')} AS rec, {_num('requestedBolus', '$.amount')} AS req,
        {_num('food', '$.nutrition.carbohydrate.net')} AS carbs,
        CAST(get_json_object(CAST(food AS STRING), '$.time.$date.$numberLong') AS BIGINT) AS carb_t,
        {_num('originalFood', '$.nutrition.carbohydrate.net')} AS carbs_orig,
        {_num('insulinOnBoard', '$.amount')} AS iob, {_num('carbsOnBoard', '$.amount')} AS cob
      FROM {TBL} WHERE _userId IN ({ids}) AND type='dosingDecision'
        AND CAST(reason AS STRING) NOT IN ('loop', 'updateRemoteRecommendation')
        AND {T} BETWEEN {W0_MS} AND {W1_MS}"""
    t0 = time.time()
    d = query(q)
    d.insert(0, "alias", d.u.map(inv))
    d = d.drop(columns="u")
    d.to_pickle(OUT / "decisions.pkl")
    print(f"{len(d)} decisions, {d.alias.nunique()} donors of {len(m)} mapped, {time.time() - t0:.0f} s")
    print(d.reason.value_counts().to_string())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if "--pull" in sys.argv:
        pull()


BOLUS_REASONS = ("normalBolus", "watchBolus", "simpleBolus")
LOWS = RUNS / "2026-12-13-situations" / "lows.pkl"
GROUPS = {"S3": "post_high_fall", "S4": "carbs_no_rise_hiIOB"}


def donor(alias: str, D: pd.DataFrame, L: pd.DataFrame) -> pd.DataFrame:
    """One row per manual bolus (5-min panel bin) with its bolus-screen decision and context."""
    p = pd.read_pickle(BED / "panels" / f"{alias}.pkl")
    bg = p.bg
    man = p.manual_bolus_u.fillna(0)
    b = man[man > 0]
    if b.empty:
        return pd.DataFrame()
    dd = D[D.alias == alias].copy()
    dd["t"] = pd.to_datetime(dd.t_ms, unit="ms", utc=True)
    dd = dd[dd.reason.isin(BOLUS_REASONS) & dd.req.notna() & (dd.req > 0)].sort_values("t")
    rows = []
    dt = dd.t.values
    for t, u in b.items():
        lo, hi = np.searchsorted(dt, (t - pd.Timedelta(minutes=5)).to_datetime64()), \
            np.searchsorted(dt, (t + pd.Timedelta(minutes=10)).to_datetime64())
        cand = dd.iloc[lo:hi]
        r = {"alias": alias, "t": t, "u": float(u), "bg": float(bg.get(t, np.nan))}
        if len(cand):
            c = cand.iloc[(cand.req - u).abs().argmin()]
            r.update(rec=c.rec, req=c.req, carbs=c.carbs, carbs_orig=c.carbs_orig, carb_t=c.carb_t, iob_dec=c.iob,
                     reason=c.reason)
        rows.append(r)
    B = pd.DataFrame(rows)
    if "rec" not in B:
        return pd.DataFrame()
    B["matched"] = B.req.notna()
    # carbs: rise over the next 150 min from the carb time (or the bolus time)
    rise = []
    for _, r in B.iterrows():
        if not (r.matched and r.carbs and r.carbs > 0):
            rise.append(np.nan); continue
        t0 = pd.Timestamp(r.carb_t, unit="ms", tz="UTC") if pd.notna(r.carb_t) else r.t
        w = bg[(bg.index >= t0 - pd.Timedelta(minutes=5)) & (bg.index <= t0 + pd.Timedelta(minutes=150))]
        rise.append(float(w.max() - w.iloc[0]) if len(w) > 6 and np.isfinite(w.iloc[0]) else np.nan)
    B["rise150"] = rise
    # previous manual bolus
    bt = b.index.values
    k = np.searchsorted(bt, B.t.values, "left") - 1
    prev = np.where(k >= 0, (B.t.values - bt[np.maximum(k, 0)]) / np.timedelta64(1, "m"), np.inf)
    B["min_since_prev"] = prev
    # group membership: within 3 h before the onset of a low attributed to S3 / S4
    tb = B.t.values.astype("datetime64[ns]").astype(np.int64)

    def before_low(on) -> np.ndarray:
        on = np.sort(pd.to_datetime(pd.Series(on), utc=True).values.astype("datetime64[ns]").astype(np.int64))
        if not len(on):
            return np.zeros(len(B), bool)
        j = np.searchsorted(on, tb, "right")
        ok = j < len(on)
        gap = np.where(ok, on[np.minimum(j, len(on) - 1)] - tb, np.iinfo(np.int64).max)
        return ok & (gap <= 3 * 3600 * 10**9)
    Lp = L[L.alias == alias]
    for g, col in GROUPS.items():
        for thr in (70, 54):
            B[f"{g}_{thr}"] = before_low(Lp[(Lp.thr == thr) & Lp[col]].onset)
    B["any_low_3h"] = before_low(Lp[Lp.thr == 70].onset)
    return B


def build() -> pd.DataFrame:
    D = pd.read_pickle(OUT / "decisions.pkl")
    L = pd.read_pickle(LOWS)
    from concurrent.futures import ProcessPoolExecutor
    al = sorted(set(D.alias.dropna()))
    with ProcessPoolExecutor(8) as ex:
        parts = list(ex.map(donor, al, [D[D.alias == a] for a in al], [L[L.alias == a] for a in al], chunksize=4))
    B = pd.concat([p for p in parts if len(p)], ignore_index=True)
    B.to_pickle(OUT / "boluses.pkl")
    return B


def measures(x: pd.DataFrame) -> dict:
    m = x[x.matched]
    rp = m[m.rec > 0.05]
    ratio = rp.req / rp.rec
    meal = m[m.carbs.fillna(0) > 0]
    corr = m[(m.carbs.fillna(0) <= 0)]
    hc = corr[corr.bg >= 180]
    return {
        "n": len(x), "matched": len(m) / max(len(x), 1), "units": x.u.mean(),
        "as_rec": float((ratio.between(0.95, 1.05)).mean()) if len(rp) else np.nan,
        "over20": float((ratio > 1.2).mean()) if len(rp) else np.nan,
        "under20": float((ratio < 0.8).mean()) if len(rp) else np.nan,
        "ratio_mean": float(ratio.clip(upper=5).mean()) if len(rp) else np.nan,
        "rec_zero": float((m.rec <= 0.05).mean()) if len(m) else np.nan,
        "excess_u": float((m.req - m.rec).clip(lower=0).mean()) if len(m) else np.nan,
        "meal_share": len(meal) / max(len(m), 1),
        "meal_carbs": float(meal.carbs.mean()) if len(meal) else np.nan,
        "meal_carbs_rel": float(meal.carbs_rel.mean()) if len(meal) else np.nan,
        "meal_no_rise": float((meal.rise150 < 15).mean()) if meal.rise150.notna().any() else np.nan,
        "meal_over20": float(((meal.req / meal.rec) > 1.2)[meal.rec > 0.05].mean()) if len(meal) else np.nan,
        "corr_share": len(corr) / max(len(m), 1),
        "hicorr_share": len(hc) / max(len(m), 1),
        "hicorr_prev90": float((hc.min_since_prev <= 90).mean()) if len(hc) else np.nan,
        "hicorr_rec_zero": float((hc.rec <= 0.05).mean()) if len(hc) else np.nan,
        "hicorr_over20": float(((hc.req / hc.rec) > 1.2)[hc.rec > 0.05].mean()) if (hc.rec > 0.05).any() else np.nan,
    }


def summarize() -> int:
    from scipy.stats import wilcoxon
    B = pd.read_pickle(OUT / "boluses.pkl")
    med = B[B.carbs.fillna(0) > 0].groupby("alias").carbs.median()
    B["carbs_rel"] = B.carbs / B.alias.map(med)
    ref = B[~B.any_low_3h]
    cov = B.groupby("alias").matched.mean()
    print(f"{len(B)} manual boluses, {B.alias.nunique()} donors; matched to a bolus-screen decision {B.matched.mean():.1%}; "
          f"donors with >= 80% matched: {(cov >= 0.8).sum()}, with none: {(cov == 0).sum()}")
    rows = []
    for g in ("S3_70", "S3_54", "S4_70", "S4_54", "any_low_3h"):
        G = B[B[g]]
        pooled = {"group": g, "scope": "pooled", **measures(G)}
        rows.append(pooled)
        # within person: people with >= 3 group boluses and >= 20 reference boluses
        pp = []
        for a, x in G.groupby("alias"):
            r = ref[ref.alias == a]
            if len(x) >= 3 and len(r) >= 20:
                pp.append((a, measures(x), measures(r)))
        diff = {"group": g, "scope": f"paired diff ({len(pp)} people)", "n": len(pp)}
        for k in ("as_rec", "over20", "under20", "rec_zero", "excess_u", "units", "meal_carbs_rel", "meal_no_rise",
                  "meal_over20", "hicorr_share", "hicorr_prev90", "hicorr_rec_zero", "hicorr_over20"):
            d = np.array([gm[k] - rm[k] for _, gm, rm in pp if np.isfinite(gm[k]) and np.isfinite(rm[k])])
            if len(d) >= 10:
                diff[k] = f"{np.median(d):+.3f} (+{(d > 0).sum()}/-{(d < 0).sum()}, p={wilcoxon(d).pvalue:.2g})"
        rows.append(diff)
    rows.append({"group": "reference (no low within 3 h)", "scope": "pooled", **measures(ref)})
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "summary.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 40)
    print(R.T.to_string())
    return 0


if __name__ == "__main__" and "--pull" not in sys.argv:
    if "--build" in sys.argv:
        build()
    summarize()
