#!/usr/bin/env python3
"""Donors whose carb announcing stopped, dropped or rose sharply inside their own record.

Step 1 of checking the no-entry replay against the field: the people, the two windows, and
the flags a reader needs before comparing a replayed before-window with the lived
after-window. Local 5-min panels only (broad bed, 2026-06-01 -> 2026-10-07); no warehouse.

Selection (fixed before any donor was drawn):
  qualifying day   local day with >= 220 five-minute bins holding a glucose reading and no
                   disruption flag, AND >= 144 Loop decisions of which < 20 % are no-dose
                   cycles, AND at least one dose record in the export. The last three are
                   read from the export, not the panel: where a donor's dose and carb
                   records simply end while CGM continues, the panel shows scheduled basal,
                   zero boluses, zero carbs and no disruption flag, which is exactly what
                   "stopped announcing" looks like (e460 and x377 both drew as "stopped"
                   that way before this guard existed).
  change day       the split that best separates daily carb entries into two levels (least
                   squares), with >= 28 qualifying days each side after a 7-day margin
  dropped          before >= 2 entries/day and >= 60 g/day, after <= 50 % of before
  stopped          dropped, and after <= 0.3 entries/day
  rose             the mirror: after >= 2 entries/day and >= 60 g/day, before <= 50 % of after
  stable           before/after ratio inside 0.8-1.25 at EVERY admissible split, and
                   >= 2 entries/day overall: the pool pseudo-changes are drawn from

Outcomes are reported, never interpreted here: a field change in time in range for people
who chose to stop announcing is not the cost of announcing nothing.

Writes ~/.loop-eval/broad_bed/announce_change/{splits.csv, people.csv, controls.csv}
(aliases only). Run:  nice -n 10 python3 announce_change.py
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unannounced_field as UF                               # noqa: E402

BED = Path(os.path.expanduser("~/.loop-eval/broad_bed"))
OUT = BED / "announce_change"
MIN_DAYS, MARGIN, QUAL = 28, 7, 220
HOME = Path(os.path.expanduser("~/.loop-eval"))
ROOT = {"pilot": "ice_v33/full", "x": "ice_x32/full", "e": "ice_e32/full", "cycle": "cycle_v32/full"}
SET = pd.read_csv(BED / "measures.csv").set_index("alias")["set"].to_dict()
SUMS = ["ent", "grams", "man_n", "man_u", "ins_u", "n", "n_tir", "n_70", "n_54", "n_180",
        "sum_bg", "dis", "ev_announced", "ev_meal_like", "ev_bolus_only", "ev_nonmeal",
        "ev_rebound", "auto_bins"]


def _load(alias: str) -> pd.DataFrame:
    return pd.read_pickle(BED / "panels" / f"{alias}.pkl")


def daily(alias: str) -> pd.DataFrame | None:
    """One row per local day."""
    UF.S.load = _load
    p = _load(alias)
    f = UF.frame(alias)
    p = p[~p.index.duplicated()]
    p = p.reindex(f["idx"])
    n = f["n"]
    off = p.attrs.get("utc_offset_h")
    if off is None or not np.isfinite(off):
        off = 0.0
    day = (f["idx"] + pd.Timedelta(hours=float(off))).floor("1D").tz_localize(None)
    bg, dis = f["bg"], f["dis"]
    ok = np.isfinite(bg) & ~dis
    cob = p.cob.fillna(0).to_numpy()
    mb = p.manual_bolus_u.fillna(0).to_numpy()
    ev = {k: np.zeros(n) for k in ("announced", "meal_like", "bolus_only", "nonmeal", "rebound")}
    cmb = np.r_[0, np.cumsum(mb > 0)]
    for e in UF.excursions(f):
        s, i = e["cls"], int(e["i"])
        if s == "unannounced":
            s = "nonmeal" if (e["c_compress"] or e["c_slow"] or e["c_low90"]) else "meal_like"
            if s == "meal_like" and cmb[min(i + 13, n)] - cmb[max(i - 12, 0)] > 0:
                s = "bolus_only"
        ev[s][i] += 1
    d = pd.DataFrame({
        "day": day, "ent": f["carb"].astype(float),
        "grams": np.clip(np.r_[0, np.diff(cob)], 0, None),
        "man_n": (mb > 0).astype(float), "man_u": mb,
        "ins_u": (p.basal_eff.fillna(0) / 12 + p.bolus_u.fillna(0)).to_numpy(),
        "n": ok.astype(float),
        "n_tir": (ok & (bg >= 70) & (bg <= 180)).astype(float),
        "n_70": (ok & (bg < 70)).astype(float), "n_54": (ok & (bg < 54)).astype(float),
        "n_180": (ok & (bg > 180)).astype(float),
        "sum_bg": np.where(ok, bg, 0.0), "dis": dis.astype(float),
        "auto_bins": (p.auto_bolus_u.fillna(0).to_numpy() > 0).astype(float),
        **{f"ev_{k}": v for k, v in ev.items()},
        "isf": p.isf.to_numpy(float), "cr": p.cr.to_numpy(float),
        "basal_sched": p.basal_sched.to_numpy(float), "target_lo": p.target_lo.to_numpy(float)})
    g = d.groupby("day")
    o = g[SUMS].sum()
    for c in ("isf", "cr", "basal_sched", "target_lo"):      # a day's schedule, as one number
        o[c] = g[c].mean().round(3)
    # export-side evidence that Loop was dosing that day
    ex = HOME / ROOT[SET[alias]] / alias
    dt = pd.read_csv(ex / "decision_times.csv", usecols=["t", "no_dose_guard", "mode"])
    lt = lambda x: (pd.to_datetime(x, format="ISO8601", utc=True)          # noqa: E731
                    + pd.Timedelta(hours=float(off))).dt.floor("1D").dt.tz_localize(None)
    dd = dt.groupby(lt(dt.t)).agg(dec=("t", "size"), ndg=("no_dose_guard", "mean"),
                                  mode_bolus=("mode", lambda m: (m == "bolus").mean()))
    dz = pd.DataFrame(json.loads((ex / "doses.json").read_text()))
    dose = dz.groupby(lt(dz.startDate)).size().rename("dose_recs") if len(dz) else pd.Series(dtype=float, name="dose_recs")
    o = o.join(dd).join(dose)
    o[["dec", "dose_recs"]] = o[["dec", "dose_recs"]].fillna(0)
    o["cgm_ok"] = o.n >= QUAL
    o["qual"] = o.cgm_ok & (o.dec >= 144) & (o.ndg < 0.2) & (o.dose_recs > 0)
    # a settings change: any of the four schedules differs from the previous day by > 1 %
    s4 = o[["isf", "cr", "basal_sched", "target_lo"]]
    o["set_change"] = ((s4 / s4.shift(1) - 1).abs() > 0.01).any(axis=1)
    o.insert(0, "alias", alias)
    return o.reset_index()


def window(o: pd.DataFrame) -> dict:
    """Rates over a set of qualifying days."""
    k = len(o)
    if not k:
        return {}
    n = o.n.sum()
    ev = o.ev_announced.sum() + o.ev_meal_like.sum() + o.ev_bolus_only.sum()
    return dict(days=k, ent=o.ent.sum() / k, grams=o.grams.sum() / k, man_n=o.man_n.sum() / k,
                man_u=o.man_u.sum() / k, tdd=o.ins_u.sum() / k,
                tir=100 * o.n_tir.sum() / n, t70=100 * o.n_70.sum() / n,
                t54=100 * o.n_54.sum() / n, t180=100 * o.n_180.sum() / n,
                mean_bg=o.sum_bg.sum() / n,
                meal_rises=ev / k, unann_rises=o.ev_meal_like.sum() / k,
                bolus_only_rises=o.ev_bolus_only.sum() / k,
                auto_share=o.auto_bins.sum() / max(o.n.sum(), 1),
                dis_h=o.dis.sum() / 12 / k, mode_bolus=o.mode_bolus.mean())


def splits(o: pd.DataFrame) -> pd.DataFrame:
    """Every admissible split day, with both windows' rates."""
    days = o.day.to_numpy()
    rows = []
    for j in range(len(o)):
        s = days[j]
        b = o[(o.day < s - np.timedelta64(MARGIN, "D")) & o.qual]
        a = o[(o.day >= s + np.timedelta64(MARGIN, "D")) & o.qual]
        if len(b) < MIN_DAYS or len(a) < MIN_DAYS:
            continue
        sse = ((b.ent - b.ent.mean()) ** 2).sum() + ((a.ent - a.ent.mean()) ** 2).sum()
        wb, wa = window(b), window(a)
        # did the outcome already move before the change? last 28 qualifying days against
        # the earlier ones, in the before-window only
        late, early = b.tail(28), b.iloc[:-28]
        dev = (100 * late.n_tir.sum() / late.n.sum() - 100 * early.n_tir.sum() / early.n.sum()
               if len(early) >= 14 else np.nan)
        near = o[(o.day >= s - np.timedelta64(14, "D")) & (o.day <= s + np.timedelta64(14, "D"))]
        rows.append(dict(alias=o.alias.iat[0], split=pd.Timestamp(s).date(), sse=sse,
                         **{f"b_{k}": v for k, v in wb.items()},
                         **{f"a_{k}": v for k, v in wa.items()},
                         b_late_minus_early_tir=dev,
                         set_changes_pm14=int(near.set_change.sum()),
                         isf_ratio=a.isf.mean() / b.isf.mean(), cr_ratio=a.cr.mean() / b.cr.mean(),
                         basal_ratio=a.basal_sched.mean() / b.basal_sched.mean(),
                         target_delta=a.target_lo.mean() - b.target_lo.mean(),
                         b_days_span=int((o.day < s - np.timedelta64(MARGIN, "D")).sum()),
                         a_days_span=int((o.day >= s + np.timedelta64(MARGIN, "D")).sum())))
    return pd.DataFrame(rows)


def person(alias: str):
    o = daily(alias)
    if o is None:
        return None
    lost = int((o.cgm_ok & ~o.qual).sum())             # CGM days with no evidence Loop was dosing
    if o.qual.sum() < 2 * MIN_DAYS:
        return None
    sp = splits(o)
    if not len(sp):
        return None
    sp["ratio"] = sp.a_ent / sp.b_ent.where(sp.b_ent > 0)
    best = sp.loc[sp.sse.idxmin()].copy()
    b, a = best.b_ent, best.a_ent
    kind = ""
    if b >= 2 and best.b_grams >= 60 and a <= 0.5 * b:
        kind = "stopped" if a <= 0.3 else "dropped"
    elif a >= 2 and best.a_grams >= 60 and b <= 0.5 * a:
        kind = "rose"
    elif sp.ratio.between(0.8, 1.25).all() and o[o.qual].ent.mean() >= 2:
        kind = "stable"
    best["kind"] = kind
    best["n_splits"] = len(sp)
    best["cgm_days_not_dosing"] = lost
    best["ratio_min"], best["ratio_max"] = sp.ratio.min(), sp.ratio.max()
    return best, (sp if kind == "stable" else None)


def main() -> int:
    OUT.mkdir(exist_ok=True)
    aliases = sorted(p.stem for p in (BED / "panels").glob("*.pkl"))
    nomap = [a for a in aliases if a not in SET]
    assert not nomap, f"{len(nomap)} panels have no export set in measures.csv: {nomap[:5]}"
    print(f"{len(aliases)} panels", flush=True)
    with ProcessPoolExecutor(12) as ex:
        res = list(ex.map(person, aliases, chunksize=8))
    got = [r for r in res if r is not None]
    P = pd.DataFrame([r[0] for r in got]).reset_index(drop=True)
    C = pd.concat([r[1] for r in got if r[1] is not None], ignore_index=True)
    P.to_csv(OUT / "people.csv", index=False)
    C.to_csv(OUT / "controls.csv", index=False)
    print(f"{len(aliases)} panels | {len(got)} with an admissible split | "
          f"{len(aliases) - len(got)} without (too few qualifying days)")
    print(P.kind.replace("", "none of these").value_counts().to_string())
    print(f"wrote {OUT}/people.csv, controls.csv ({len(C)} stable-donor splits)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
