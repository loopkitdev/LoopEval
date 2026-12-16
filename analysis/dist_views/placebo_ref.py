"""Matched-placebo field reference for the prediction scoreboard (docs/credibility/prediction-scoreboard.md).

For every settings-edit event, the field change over [day-13, day) -> [day+1, day+14) (UTC days, as the scoreboard's
scorer), and the same change on placebo days: person-days from the same pool with no material settings change anywhere
in [day-13, day+14], whose pre-window TIR and t<70 match the edit's. The difference (edit - placebo) is the field
reference: what the edit did, net of drift and of the selection of editing after a bad stretch.

Metrics exactly as the scoreboard's scorer: TIR, t<70 (%), lows (runs of >= 3 readings < 70) per person-week with days =
readings / 288, mean BG in eight local 3-hour bands; a window needs >= 5 days of readings. Windows are built from per-UTC-day
sums, so a low run that straddles a window edge is counted once, on the day its third reading falls.

Placebo days: pool donors with a settings history (pumpSettings eras, the edit screen's rule: basal, ISF or CR moving >= 10%
or target >= 10 mg/dL day to day is material), the day >= 13 days from the window start and >= 14 from its end. Matching, per
edit: candidates within +-28 calendar days, other people only, one day per person (the nearest), then the K nearest on
(pre TIR, pre t<70, TIR over the last 4 days before the day) scaled by the pool's SD (--recent 0 drops the last). Also reported: the unmatched drift (all candidates in +-28 days).

Inputs (env, defaults under ~/.loop-eval): EVENTS_DIR (events_e.csv, events_pilot.csv), EDIT_POOL (pumpSettings rows),
HOLDOUT (natural-experiment-holdout.csv). usage: placebo_ref.py [--k K]  -> OUT/placebo_events.csv, placebo_days.csv (each event's placebo days), summary.txt
Deviation matching (--dev, added 2026-12-16 for additive's low-TIR residual, handoff
2026-12-16-all-roles-target-only-edits-worst-cell.md). `ref_` keeps a pre-TIR slope of about -0.09, concentrated
below 50% pre-edit TIR, although the placebos already match pre-window TIR to about a point there. The hypothesis
is that reversion follows the deviation from the person's OWN usual level, not the absolute level: an editor 15
points below their own baseline has something to revert to, a settings-free person who simply sits that low has
not. `own_tir` is the person's TIR over every known day of their record OUTSIDE [day-13, day+14], needing >= 14
days, computed identically for the event and for every placebo candidate; `pre_dev` is pre_tir - own_tir.
`--dev w` adds w * (candidate pre_dev - event pre_dev) / sd to the matching distance.
  PREDICTION, registered before the rerun: if reversion is deviation-driven, the low-TIR tail's mean ref_tir falls
  and the pre-TIR slope of ref_ moves toward zero. It can come out otherwise, and a null is only informative if
  pre_dev varies: a near-constant or near-zero term cannot move the arm, so the run reports its distribution and
  how far the placebos' pre_dev sits from the events' before and after.
  Known asymmetry: an editor's own_tir covers days that include their OTHER edits, a settings-free donor's does not.
"""
import os, sys, json, argparse
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from loopeval_analysis.patient_sim.quiet import local_offset, to_local

L = Path.home() / ".loop-eval"
EV = Path(os.environ.get("EVENTS_DIR", L / "runs/2026-12-14-additive-predboard"))
EP = Path(os.environ.get("EDIT_POOL", L / "runs/2026-10-23-ice-edit-pool"))
HO = Path(os.environ.get("HOLDOUT", Path(__file__).resolve().parents[2] / "docs/credibility/natural-experiment-holdout.csv"))
OUT = Path(os.environ.get("PLACEBO_OUT", L / "runs/2026-12-14-placebo-ref"))
W0, W1 = pd.Timestamp("2026-06-01"), pd.Timestamp("2026-10-07")
POOLS = {"e32": dict(ice=L / "ice_e32", amap=L / "ice/alias_map_e.json", ps=EP / "_ps_rows.parquet", ev=EV / "events_e.csv"),
         "pilot": dict(ice=L / "ice_v32", amap=L / "ice/alias_map.json", ps=EP / "_ps_rows_pilot.parquet", ev=EV / "events_pilot.csv")}
KEYS = ["tir", "t70", "lows"] + [f"b{b}" for b in range(8)]
DAY = 86400000


def mean24(j, key):
    """24-h time-weighted mean of a schedule (the edit screen's rule)."""
    from loopeval_analysis.tidepool.etl import _sched, _num, MMOL
    it = _sched(j)
    if not it: return np.nan
    st = [s for s, _ in it] + [DAY]; v = []
    for s, x in it:
        if key == "target":
            l, h = _num(x.get("low", x.get("target"))), _num(x.get("high", x.get("target")))
            v.append((l + h) / 2 * MMOL if l is not None and h is not None else np.nan)
        else:
            y = _num(x["rate" if key == "basal" else "amount"]); v.append(y * (MMOL if key == "isf" else 1) if y is not None else np.nan)
    w = np.diff(np.clip(st, 0, DAY)); v = np.array(v, float)
    return float(np.nansum(v * w) / w[np.isfinite(v)].sum()) if np.isfinite(v).any() else np.nan


def settings_days(ps, amap):
    """alias -> (days with settings known, days with a material change), UTC dates."""
    inv = {u: a for a, u in json.load(open(amap)).items()}
    days = pd.date_range(W0, W1, freq="D", inclusive="left", tz="UTC"); out = {}
    for uid, g in pd.read_parquet(ps).sort_values("t_ms").groupby("_userId"):
        if uid not in inv: continue
        g = g[g[["basalSchedules", "insulinSensitivities", "carbRatios", "bgTargets"]].notna().all(axis=1)]
        if g.empty: continue
        sig = g.basalSchedules + g.insulinSensitivities + g.carbRatios + g.bgTargets; g = g[sig != sig.shift()]
        era = pd.DataFrame(dict(t=pd.to_datetime(g.t_ms, unit="ms", utc=True),
                                basal=[mean24(x, "basal") for x in g.basalSchedules], isf=[mean24(x, "isf") for x in g.insulinSensitivities],
                                cr=[mean24(x, "cr") for x in g.carbRatios], target=[mean24(x, "target") for x in g.bgTargets]))
        D = pd.merge_asof(pd.DataFrame(dict(t=days + pd.Timedelta(hours=12))), era, on="t").set_index(days).drop(columns="t").dropna()
        if D.empty: continue
        rel = pd.DataFrame({k: (D[k] / D[k].shift(1) - 1).abs() >= 0.10 for k in ("basal", "isf", "cr")})
        mat = rel.any(axis=1) | ((D.target - D.target.shift(1)).abs() >= 10)
        mat.iloc[0] = False
        out[inv[uid]] = (D.index.tz_localize(None), D.index[mat.to_numpy()].tz_localize(None))
    return out


def daily(alias, ice):
    """Per-UTC-day sums: readings, in range, < 70, low-run onsets, and per local 3-h band count and BG sum."""
    g = json.load(open(ice / "full" / alias / "glucose.json"))
    t = pd.to_datetime([x["startDate"] for x in g], utc=True, format="mixed").tz_convert("UTC").tz_localize(None)
    s = pd.Series([x["quantity"] for x in g], index=t).sort_index(); s = s[~s.index.duplicated()]
    s = s[np.isfinite(s.values)]
    v = s.values.astype(float); lo = v < 70
    run = np.zeros(len(v), int); c = 0
    for i, x in enumerate(lo):
        c = c + 1 if x else 0; run[i] = c
    hrs = to_local(s.index, local_offset(alias, ice)).hour.to_numpy() // 3
    d = pd.DataFrame(dict(day=s.index.floor("D"), n=1, inr=(v >= 70) & (v <= 180), lo=lo, ep=run == 3))
    for b in range(8):
        m = hrs == b; d[f"c{b}"] = m; d[f"s{b}"] = np.where(m, v, 0.0)
    return d.groupby("day").sum()


def window(dd, a, b):
    x = dd[(dd.index >= a) & (dd.index < b)].sum()
    if x.n < 288 * 5: return None
    r = dict(tir=100 * x.inr / x.n, t70=100 * x.lo / x.n, lows=x.ep / (x.n / 288 / 7))
    r.update({f"b{k}": x[f"s{k}"] / x[f"c{k}"] if x[f"c{k}"] > 0 else np.nan for k in range(8)})
    return r


def change(dd, day):
    p = window(dd, day - pd.Timedelta(days=13), day); q = window(dd, day + pd.Timedelta(days=1), day + pd.Timedelta(days=14))
    if p is None or q is None: return None
    x = dd[(dd.index >= day - pd.Timedelta(days=4)) & (dd.index < day)].sum()      # the last 4 days before the day
    l4 = 100 * x.inr / x.n if x.n >= 288 * 2 else p["tir"]
    # the person's own level outside the event span, so the pre window can be read as a deviation from it
    o = dd[(dd.index < day - pd.Timedelta(days=13)) | (dd.index >= day + pd.Timedelta(days=14))].sum()
    own = 100 * o.inr / o.n if o.n >= 288 * 14 else np.nan
    return {**{f"pre_{k}": p[k] for k in ("tir", "t70")}, "pre_l4": l4, "own_tir": own, "pre_dev": p["tir"] - own,
            **{k: q[k] - p[k] for k in KEYS}}


def events(pool, base):
    """The pool's edit events: the scoreboard list (`src` additive) plus any EXTRA_EVENTS lists, e.g.
    EXTRA_EVENTS="e32:ice:/path/edits_e.csv" (alias, t_edit; several separated by ';'). One row per (alias, UTC day)."""
    E = pd.read_csv(base, parse_dates=["t_edit"]); E = E[E.kind == "edit"].assign(src="additive")
    for spec in filter(None, os.environ.get("EXTRA_EVENTS", "").split(";")):
        p, src, path = spec.split(":", 2)
        if p == pool: E = pd.concat([E, pd.read_csv(path, parse_dates=["t_edit"]).assign(src=src)], ignore_index=True)
    E["day"] = E.t_edit.dt.tz_convert("UTC").dt.tz_localize(None).dt.floor("D")
    E["eid"] = E.alias + "_" + E.day.dt.strftime("%m%d")
    G = E.groupby(["alias", "day", "eid"], as_index=False).src.agg(lambda x: "+".join(sorted(set(x))))
    G["other_eid"] = ""                    # an extra list's edit one day off a scoreboard edit is the same edit: one row,
    base = G[G.src.str.contains("additive")]   # on the scoreboard's day, with the other list's eid kept
    drop = []
    for i, r in G[~G.src.str.contains("additive")].iterrows():
        m = base[(base.alias == r.alias) & ((base.day - r.day).abs() == pd.Timedelta(days=1))]
        if len(m):
            j = m.index[0]; G.loc[j, "src"] = "+".join(sorted(set(G.loc[j, "src"].split("+")) | {r.src}))
            G.loc[j, "other_eid"] = r.eid; drop.append(i)
    return G.drop(index=drop)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--k", type=int, default=10); ap.add_argument("--win", type=int, default=28)
    ap.add_argument("--recent", type=float, default=1.0, help="weight on matching the last 4 days' TIR (0 = off)")
    ap.add_argument("--selftest", type=int, default=0, help="placebo-on-placebo: score this many settings-free days as pseudo-events (0 = off)")
    ap.add_argument("--dev", type=float, default=0.0, help="weight on matching the pre window's deviation from the person's own level outside the span (0 = off)")
    A = ap.parse_args(); OUT.mkdir(parents=True, exist_ok=True)
    held = set(pd.read_csv(HO).query("held_out").alias)
    rows, log, skipped, pdays, asked = [], [], [], [], 0
    for pool, P in POOLS.items():
        sd = settings_days(P["ps"], P["amap"])
        E = events(pool, P["ev"])
        aliases = sorted(set(sd) | set(E.alias))
        DD = {a: daily(a, P["ice"]) for a in aliases if (P["ice"] / "full" / a / "glucose.json").exists()}
        cand = []
        for a, (known, mat) in sd.items():
            if a not in DD: continue
            ks, ms = set(known), np.array(mat, "datetime64[ns]")
            for day in known:
                if day < W0 + pd.Timedelta(days=13) or day > W1 - pd.Timedelta(days=14): continue
                lo, hi = np.datetime64(day - pd.Timedelta(days=13)), np.datetime64(day + pd.Timedelta(days=14))
                if ((ms >= lo) & (ms <= hi)).any(): continue                       # any material change in the span
                if not all((day + pd.Timedelta(days=o)) in ks for o in (-13, 0, 14)): continue
                c = change(DD[a], day)
                if c: cand.append(dict(alias=a, day=day, **c))
        C = pd.DataFrame(cand)
        s_tir, s_t70, s_l4, s_dev = C.pre_tir.std(), C.pre_t70.std(), C.pre_l4.std(), C.pre_dev.std()
        if A.dev: C = C[C.pre_dev.notna()]
        log.append(f"{pool}: {len(C)} placebo person-days on {C.alias.nunique()} donors "
                   f"({len(set(C.alias) - set(E.alias))} never edit); {len(E)} edit events")
        if A.selftest:      # pseudo-events: settings-free days, matched by the same rule, so ref_ should be 0
            q = C.sample(min(A.selftest, len(C)), random_state=0).assign(src="selftest", other_eid="")
            E = q.assign(eid=q.alias + "_" + pd.to_datetime(q.day).dt.strftime("%m%d"))[["alias", "day", "eid", "src", "other_eid"]]
        asked += len(E)                 # recorded at ask time, so the balance below cannot reconcile with itself
        for e in E.itertuples():
            f = change(DD[e.alias], e.day) if e.alias in DD else None
            if f is None: skipped.append(dict(pool=pool, eid=e.eid, src=e.src, other_eid=e.other_eid, why="no export" if e.alias not in DD else "< 5 days of CGM in a window")); continue
            c = C[(C.alias != e.alias) & ((C.day - e.day).abs() <= pd.Timedelta(days=A.win))].copy()
            if A.selftest: c = c[~((c.alias == e.alias) & (c.day == e.day))]
            if c.empty: skipped.append(dict(pool=pool, eid=e.eid, src=e.src, other_eid=e.other_eid, why=f"no placebo candidate within +-{A.win} days")); continue
            unm = c[KEYS].mean()
            c["dist"] = np.sqrt(((c.pre_tir - f["pre_tir"]) / s_tir) ** 2 + ((c.pre_t70 - f["pre_t70"]) / s_t70) ** 2
                                + (A.recent * (c.pre_l4 - f["pre_l4"]) / s_l4) ** 2
                                + ((A.dev * (c.pre_dev - f["pre_dev"]) / s_dev) ** 2 if A.dev and np.isfinite(f["pre_dev"]) else 0.0))
            m = c.sort_values("dist").drop_duplicates("alias").head(A.k)
            pl = m[KEYS].mean(); pdays.extend(dict(pool=pool, eid=e.eid, alias=x.alias, day=x.day.date()) for x in m.itertuples())
            r = dict(pool=pool, alias=e.alias, eid=e.eid, src=e.src, other_eid=e.other_eid, held_out=e.alias in held, day=e.day.date(),
                     pre_tir=f["pre_tir"], pre_t70=f["pre_t70"], pre_l4=f["pre_l4"], own_tir=f["own_tir"],
                     pre_dev=f["pre_dev"], plc_pre_tir=m.pre_tir.mean(), plc_pre_t70=m.pre_t70.mean(),
                     plc_pre_l4=m.pre_l4.mean(), plc_own_tir=m.own_tir.mean(), plc_pre_dev=m.pre_dev.mean(),
                     n_placebo=len(m), match_dist=m.dist.mean())
            r.update({f"field_{k}": f[k] for k in KEYS}); r.update({f"placebo_{k}": pl[k] for k in KEYS})
            r.update({f"ref_{k}": f[k] - pl[k] for k in KEYS}); r.update({f"unmatched_{k}": unm[k] for k in KEYS})
            rows.append(r)
    R = pd.DataFrame(rows); R.to_csv(OUT / "placebo_events.csv", index=False)
    pd.DataFrame(skipped).to_csv(OUT / "skipped.csv", index=False)
    pd.DataFrame(pdays).to_csv(OUT / "placebo_days.csv", index=False)     # each event's matched placebo person-days
    assert len(R) + len(skipped) == asked, f"{len(R)} scored + {len(skipped)} skipped != {asked} asked"
    log.append(f"{len(R)} events scored, {len(skipped)} skipped, {asked} asked; summary below is the scoreboard (additive) list")
    R = R[R.src.str.contains("additive")]
    for lab, d in [("all", R)] + [(f"{p}{' held-out' if h else ''}", R[(R.pool == p) & (R.held_out == h)])
                                   for p in POOLS for h in (False, True)]:
        if d.empty: continue
        P = d.groupby("alias").mean(numeric_only=True)       # per event, then per person (the scoreboard's order)
        log.append(f"{lab:16s} {len(P):3d} people / {len(d):3d} events | pre TIR {P.pre_tir.mean():.1f} vs placebo "
                   f"{P.plc_pre_tir.mean():.1f}, t70 {P.pre_t70.mean():.2f} vs {P.plc_pre_t70.mean():.2f}, last-4-day TIR "
                   f"{P.pre_l4.mean():.1f} vs {P.plc_pre_l4.mean():.1f}")
        for k in ("tir", "t70", "lows"):
            log.append(f"   d{k:5s} field {P[f'field_{k}'].mean():+6.2f}  matched placebo {P[f'placebo_{k}'].mean():+6.2f}  "
                       f"ref {P[f'ref_{k}'].mean():+6.2f}  (unmatched drift {P[f'unmatched_{k}'].mean():+6.2f})")
        bf = np.nanmean(P[[f"field_b{b}" for b in range(8)]].values, 0); bp = np.nanmean(P[[f"placebo_b{b}" for b in range(8)]].values, 0)
        log.append("   mean BG by band, field / placebo: " + " ".join(f"{a:+.1f}/{b:+.1f}" for a, b in zip(bf, bp)))
    txt = "\n".join(log); print(txt); (OUT / "summary.txt").write_text(txt + "\n")


if __name__ == "__main__":
    main()
