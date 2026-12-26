"""Late lows after entered meals (half-announcers): CR too strong, or stacking?

Entered meals (>= 20 g-eq, rescue dropped) with no further meal for 8 h. A case has its first reading < 70 at 4-8 h
after onset; a control has none in 0-8 h. Compared within person. Reads half_announcers.py's people.csv for the
cohort; meals, corrections and steps from ice's tables; CR and override factor from the export's therapy.json.
Output: $LATE_OUT (default ~/.loop-eval/runs/2026-12-14-half-announcers/late_lows).
"""
import json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd

HOME = Path.home() / ".loop-eval"
BASE = Path(os.environ.get("HALF_OUT", HOME / "runs/2026-12-14-half-announcers"))
OUT = Path(os.environ.get("LATE_OUT", BASE / "late_lows")); OUT.mkdir(parents=True, exist_ok=True)
POOLS = {"e32": HOME / "ice_e32", "pilot": HOME / "ice_v32"}
MIN_G, LO, HI = 20, 0.35, 0.65
H = pd.Timedelta


W0_MS, W1_MS = 1780272000000, 1791331200000   # 2026-06-01, 2026-10-07 UTC
# Tidepool stores `time` two ways and reading only the $numberLong form gives the
# other a NULL time, which then fails every window filter silently. Use the ETL's
# one definition rather than a local copy (eda lesson 78).
from loopeval_analysis.tidepool.etl import T_MS as TS  # noqa: E402
MAPS = {"e32": HOME / "ice/alias_map_e.json", "pilot": HOME / "ice/alias_map.json"}


def pull():
    """ONE warehouse block: Loop's recorded COB on every loop-cycle dosingDecision of the half-announcers. By alias only."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from loopeval_analysis.tidepool.conn import query
    P = pd.read_csv(BASE / "people.csv"); half = P[(P.share >= LO) & (P.share <= HI)]
    inv = {}
    for pool, al in half.groupby("pool").alias:
        m = json.loads(MAPS[pool].read_text()); inv.update({m[a]: a for a in al if a in m})
    ids = ",".join(f"'{u}'" for u in sorted(inv))
    num = lambda c, p: (f"COALESCE(CAST(get_json_object(CAST({c} AS STRING),'{p}.$numberDouble') AS DOUBLE), "
                        f"CAST(get_json_object(CAST({c} AS STRING),'{p}.$numberInt') AS DOUBLE))")
    q = f"""SELECT _userId AS u, {TS} AS t_ms, {num('carbsOnBoard', '$.amount')} AS cob
      FROM prod.default.device_data WHERE _userId IN ({ids}) AND type='dosingDecision'
        AND CAST(reason AS STRING) = 'loop' AND {TS} BETWEEN {W0_MS} AND {W1_MS}"""
    t0 = time.time(); d = query(q)
    d.insert(0, "alias", d.u.map(inv)); d = d.drop(columns="u")
    d.to_parquet(OUT / "loop_cob.parquet")
    print(f"{len(d)} decisions, {d.alias.nunique()} of {len(inv)} people, {time.time() - t0:.0f} s")


def sched(rows, key="value"):
    s = pd.DataFrame(rows); s["a"] = pd.to_datetime(s.startDate, utc=True); s["b"] = pd.to_datetime(s.endDate, utc=True)
    return s.sort_values("a")[["a", "b", key]]


def at(s, t, key="value", default=np.nan):
    i = np.searchsorted(s.a.values, t.values, side="right") - 1
    ok = (i >= 0) & (t.values < s.b.values[np.clip(i, 0, None)])
    return np.where(ok, s[key].values[np.clip(i, 0, None)], default)


def person(alias, ice):
    m = pd.read_parquet(ice / "meals" / f"{alias}.parquet")
    m = m[~m.rescue & (m.size_g >= MIN_G)].sort_values("onset").reset_index(drop=True)
    m["next"] = m.onset.shift(-1)
    c = pd.read_parquet(ice / "meals" / f"{alias}_corrections.parquet")
    s = pd.read_parquet(ice / "steps" / f"{alias}.parquet", columns=["t1", "bg1", "basal_u", "bolus_auto_u", "bolus_manual_u"])
    s = s.dropna(subset=["bg1"]).sort_values("t1"); s = s[~s.t1.duplicated()]
    th = json.load(open(ice / "full" / alias / "therapy.json"))
    cr = sched(th["carbRatio"])
    ov = pd.DataFrame(th.get("overrideWindows") or [])
    end = s.t1.max()
    e = m[m.announced & m.next.fillna(end + H(hours=9)).ge(m.onset + H(hours=8)) & (m.onset + H(hours=8) <= end)].copy()
    if not len(e): return None
    t = s.t1.values; v = s.bg1.values
    cs = {k: np.r_[0, np.cumsum(s[k].fillna(0).values)] for k in ("basal_u", "bolus_auto_u", "bolus_manual_u")}
    idx = lambda tt: np.searchsorted(t, tt.values)
    rows = []
    for r in e.itertuples():
        a, b4, b8 = idx(pd.Series([r.onset, r.onset + H(hours=4), r.onset + H(hours=8)]))
        if b8 - a < 70: continue
        low = np.flatnonzero(v[a:b8] < 70)
        first = pd.Timestamp(t[a + low[0]]) if len(low) else None
        if first is not None and first.tz is None: first = first.tz_localize("UTC")
        if first is not None and first < r.onset + H(hours=4):
            continue                                     # low inside the first 4 h: neither group
        case = first is not None
        d = dict(alias=alias, onset=r.onset, case=case, hour=r.hour, size_g=r.size_g, entry_g=r.entry_g, bolus_u=r.bolus_u,
                 rec_ratio=r.bolus_ratio, estimate_ratio=r.estimate_ratio, bolus_lead_min=r.bolus_lead_min, bg_onset=r.bg_onset,
                 bg4=v[b4] if b4 < len(v) else np.nan, low_h=(first - r.onset).total_seconds() / 3600 if case else np.nan)
        for k in cs:
            d[f"{k}_0_4"] = cs[k][b4] - cs[k][a]; d[f"{k}_4_8"] = cs[k][b8] - cs[k][b4]
        w = c[(c.t >= r.onset + H(minutes=30)) & (c.t < r.onset + H(hours=4))]
        d["corr_n_0_4"] = len(w); d["corr_u_0_4"] = w.units.sum()
        w = c[(c.t >= r.onset + H(hours=4)) & (c.t < r.onset + H(hours=8))]
        d["corr_n_4_8"] = len(w)
        rows.append(d)
    if not rows: return None
    x = pd.DataFrame(rows)
    x["cr"] = at(cr, x.onset)
    if len(ov):
        o = pd.DataFrame(dict(a=pd.to_datetime(ov.start, utc=True), b=pd.to_datetime(ov.end, utc=True), value=(ov["factor"] if "factor" in ov else pd.Series(1.0, index=ov.index)).fillna(1.0).values,
                              on=1.0)).sort_values("a")
        o.loc[ov.get("indefinite", False).astype(bool).values, "b"] = pd.Timestamp.max.tz_localize("UTC")
        x["ov_factor"] = at(o, x.onset, default=1.0)
        x["ov_factor_4h"] = at(o, x.onset + H(hours=4), default=1.0)
        x["ov_on"] = at(o, x.onset, "on", 0.0); x["ov_on_4h"] = at(o, x.onset + H(hours=4), "on", 0.0)
    else:
        x["ov_factor"] = 1.0; x["ov_factor_4h"] = 1.0; x["ov_on"] = 0.0; x["ov_on_4h"] = 0.0
    x["cr_ratio"] = x.bolus_u / (x.entry_g / x.cr)                       # meal bolus vs carbs / scheduled CR
    x["cr_ratio_ov"] = x.bolus_u / (x.entry_g * x.ov_factor.fillna(1) / x.cr)   # vs the override-scaled CR Loop would use
    x["total_0_4"] = x.basal_u_0_4 + x.bolus_auto_u_0_4 + x.bolus_manual_u_0_4
    x["extra_manual_0_4"] = x.bolus_manual_u_0_4 - x.bolus_u                # manual units beyond the meal bolus, 0-4 h
    return x


def boot(f, people, n=1000, seed=0):
    r = np.random.default_rng(seed); u = np.asarray(pd.unique(people))
    return np.nanpercentile([f(r.choice(u, len(u))) for _ in range(n)], [2.5, 97.5], axis=0)


def main():
    P = pd.read_csv(BASE / "people.csv"); half = P[(P.share >= LO) & (P.share <= HI)]
    X = pd.concat([y for a, p in zip(half.alias, half.pool) if (y := person(a, POOLS[p])) is not None], ignore_index=True)
    X.to_csv(OUT / "late_low_meals.csv", index=False)
    both = X.groupby("alias").case.agg(["sum", "size"]); keep = both[(both["sum"] >= 2) & (both["size"] - both["sum"] >= 2)].index
    Y = X[X.alias.isin(keep)]
    out = [f"half-announcers: {X.alias.nunique()} people with entered meals followed by 8 meal-free hours: {len(X)} meals, "
           f"{X.case.sum()} with a first low at 4-8 h ({100 * X.case.mean():.1f}%). Within-person comparison on {len(keep)} people "
           f"with >= 2 of each ({len(Y)} meals). Case hour: median {X[X.case].hour.median():.1f} (control {X[~X.case].hour.median():.1f}); "
           f"low at a median {X.low_h.median():.1f} h after onset", "",
           f"{'metric':28s} {'case':>8s} {'control':>8s}  {'within-person diff (median of person means) [95% CI]':>40s}"]
    cols = ["cr_ratio", "cr_ratio_ov", "rec_ratio", "estimate_ratio", "bolus_u", "entry_g", "size_g", "bolus_lead_min", "bg_onset",
            "bg4", "corr_n_0_4", "corr_u_0_4", "corr_n_4_8", "extra_manual_0_4", "bolus_auto_u_0_4", "basal_u_0_4", "total_0_4",
            "bolus_auto_u_4_8", "basal_u_4_8", "ov_factor", "ov_factor_4h", "ov_on", "ov_on_4h", "hour"]
    for c in cols:
        g = Y.groupby(["alias", "case"])[c].mean().unstack()
        dd = (g[True] - g[False]).dropna()
        lo, hi = boot(lambda a: np.nanmedian(dd.reindex(a).values), pd.Series(dd.index))
        out.append(f"{c:28s} {Y[Y.case][c].median():8.2f} {Y[~Y.case][c].median():8.2f}  {dd.median():+8.2f} [{lo:+.2f}, {hi:+.2f}]   (pooled means {Y[Y.case][c].mean():.2f} / {Y[~Y.case][c].mean():.2f})")
    share = lambda q: f"{100 * q[Y.case].mean():.1f}% vs {100 * q[~Y.case].mean():.1f}%"
    out += ["", f"any correction 0.5-4 h: {share(Y.corr_n_0_4 > 0)}; any correction 4-8 h: {share(Y.corr_n_4_8 > 0)}",
            f"bolus > 1.1 x carbs/CR: {share(Y.cr_ratio > 1.1)}; bolus > 1.1 x Loop rec: {share(Y.rec_ratio > 1.1)}",
            f"override active at onset (factor != 1): {share(Y.ov_factor.fillna(1) != 1)}; at 4 h: {share(Y.ov_factor_4h.fillna(1) != 1)}"]
    # case rate by cr_ratio band, pooled
    Y = Y.assign(crb=pd.cut(Y.cr_ratio, [0, 0.8, 0.95, 1.05, 1.2, 1e9]), cb=Y.corr_n_0_4.clip(upper=2))
    out += ["", "late-low rate by meal bolus / (carbs / CR):"] + [f"  {k}: {100 * v:.1f}% of {n}" for (k, v), n in
            zip(Y.groupby("crb", observed=True).case.mean().items(), Y.groupby("crb", observed=True).size())]
    out += ["late-low rate by corrections in 0.5-4 h (2 = 2+):"] + [f"  {k}: {100 * v:.1f}% of {n}" for (k, v), n in
            zip(Y.groupby("cb").case.mean().items(), Y.groupby("cb").size())]
    # the corrections themselves: taken against Loop's recommendation?
    P2 = P.set_index("alias"); rows = []
    for a, x in Y.groupby("alias"):
        c = pd.read_parquet(POOLS[P2.loc[a, "pool"]] / "meals" / f"{a}_corrections.parquet")
        for r in x.itertuples():
            w = c[(c.t >= r.onset + H(minutes=30)) & (c.t < r.onset + H(hours=4))]
            rows += [dict(case=r.case, units=q.units, rec=q.rec) for q in w.itertuples()]
    R = pd.DataFrame(rows); R["none_rec"] = R.rec.fillna(0) <= 0.05; R["over"] = R.none_rec | (R.units > 1.1 * R.rec)
    out.append("corrections 0.5-4 h (late low / no low): " + "; ".join(
        f"{k} n {len(g)}, Loop recommended >0.05 U {100 * (1 - g.none_rec.mean()):.0f}%, median units {g.units.median():.2f} "
        f"vs rec {g.rec.median():.2f}, above 1.1x rec or none recommended {100 * g.over.mean():.0f}%"
        for k, g in R.groupby("case")))
    txt = "\n".join(out); print(txt); open(OUT / "summary.txt", "w").write(txt + "\n")


def cob_check():
    """Research's mechanism-2 gate: in the 2 h before a late low, recorded COB >= 5 g while Loop's decision is above
    scheduled basal (temp rate above schedule or an automatic bolus). Controls: the same person's no-low meals, the
    window placed at an offset drawn from that person's case offsets."""
    X = pd.read_csv(OUT / "late_low_meals.csv", parse_dates=["onset"]); C = pd.read_parquet(OUT / "loop_cob.parquet")
    C["t"] = pd.to_datetime(C.t_ms, unit="ms", utc=True)
    P = pd.read_csv(BASE / "people.csv").set_index("alias")
    rng = np.random.default_rng(0); rows = []
    for alias, x in X.groupby("alias"):
        cs = x[x.case]
        if not len(cs) or alias not in set(C.alias): continue
        ice = POOLS[P.loc[alias, "pool"]]
        d = pd.read_csv(ice / "full" / alias / "decision_times.csv"); d["t"] = pd.to_datetime(d.t, utc=True, format="mixed")
        bas = sched(json.load(open(ice / "full" / alias / "therapy.json"))["basal"])
        d["sched"] = at(bas, d.t)
        d["above"] = (d.rec_bolus.fillna(0) > 0) | (d.rec_rate > d.sched + 0.025)
        c = C[C.alias == alias].sort_values("t")
        d = pd.merge_asof(d.sort_values("t"), c[["t", "cob"]], on="t", direction="nearest", tolerance=H(minutes=2))
        for r in x.itertuples():
            off = r.low_h if r.case else rng.choice(cs.low_h.values)
            b = r.onset + H(hours=off); w = d[(d.t >= b - H(hours=2)) & (d.t < b)]
            if len(w) < 12 or w.cob.notna().sum() < 12: continue
            cob5 = w.cob >= 5
            rows.append(dict(alias=alias, case=r.case, cob5_any=cob5.any(), cob5_share=cob5.mean(), above_share=w.above.mean(),
                             both_any=(cob5 & w.above).any(), both_share=(cob5 & w.above).mean(), cob_mean=w.cob.mean(),
                             mode=w["mode"].mode().iloc[0] if w["mode"].notna().any() else ""))
    R = pd.DataFrame(rows); R.to_csv(OUT / "cob_gate.csv", index=False)
    out = [f"mechanism-2 gate: {R.alias.nunique()} people, {R.case.sum()} late lows, {(~R.case).sum()} no-low windows "
           "(2 h before the low; controls at a case offset from the same person)"]
    for c in ("both_any", "cob5_any", "both_share", "cob5_share", "above_share", "cob_mean"):
        g = R.groupby(["alias", "case"])[c].mean().unstack().dropna(); dd = g[True] - g[False]
        lo, hi = boot(lambda a: dd.reindex(a).mean(), pd.Series(dd.index))
        out.append(f"  {c:12s} late lows {R[R.case][c].mean():6.3f}  no-low {R[~R.case][c].mean():6.3f}  "
                   f"mean person diff {dd.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]  ({len(dd)} people)")
    for m, g in R.groupby("mode"):
        out.append(f"  mode {m or '?'}: both_any {g[g.case].both_any.mean():.3f} vs {g[~g.case].both_any.mean():.3f} "
                   f"({g.case.sum()} / {(~g.case).sum()})")
    txt = "\n".join(out); print(txt); open(OUT / "cob_gate.txt", "w").write(txt + "\n")


if __name__ == "__main__":
    pull() if "--pull" in sys.argv else cob_check() if "--cob" in sys.argv else main()
