"""Counterfactual distance: how far a candidate arm moved from the field it was replayed on.

The ICE replay models the candidate's insulin as a DIFFERENCE from the field's, so its error
grows with that difference. The sim-of-the-sim (TIDEPOOL-2, runs/2026-10-09-simofsim-cr) measured
the shape of that growth against a known plant: accurate near the field's own insulin, t<70
increasingly over-predicted as insulin is added, t<54 unbiased up to the dial's +25%, and the
within-person ranking along the dial preserved throughout. A verdict is therefore only as readable
as its distance from the field, and that distance has not been reported beside the outcome.

This module reports it from a `simulate` trace. Everything comes from the canonical `delivery[]`
stream (both arms, basal + bolus, gap-filled -- what was DELIVERED, never a recommendation) and
from `predictions[].patientIOBField` / `patientIOBCandidate` (field and candidate dosing through
the same patient insulin model, so the two IOBs are comparable).

Scored over the same span as `scoring.score_counterfactual`: from `intervalStart + burnin_hours`,
with disruption intervals excluded, so the distance describes the steps the outcome was scored on.

    from loopeval_analysis.distance import counterfactual_distance
    d = counterfactual_distance("traces/x243_nat_adp_g120_calc.json",
                                outages_csv="…/disruptions.csv")
    d["rel_d_u"], d["frac_cycles_gt_0.1"], d["iob_d_p90"]

Read `rel_d_u` (candidate insulin relative to the field's, over the scored span) against the
sim-of-the-sim envelope; `frac_cycles_gt_*` says whether the difference is a level shift or a
few large departures, which the envelope does not cover.
"""
from typing import Optional, Sequence
import numpy as np
import pandas as pd

__all__ = ["counterfactual_distance", "delivered_per_cycle"]


def _spans(rows: list, edges_ns: np.ndarray) -> np.ndarray:
    """Units delivered in each cycle [edges[i], edges[i+1]) from delivery records.

    A basal record is a rate over [t, tEnd): its volume is split across the cycles it covers in
    proportion to the overlap, so a temp that straddles a cycle boundary is not double-counted.
    A bolus lands whole in the cycle containing its timestamp.
    """
    out = np.zeros(len(edges_ns) - 1)
    if not rows:
        return out
    for r in rows:
        amt = r.get("amountU")
        if amt is None or not np.isfinite(amt) or amt == 0:
            continue
        t0 = pd.Timestamp(r["t"]).value
        t1 = pd.Timestamp(r.get("tEnd") or r["t"]).value
        if t1 <= t0:                                     # bolus, or a zero-length segment
            i = int(np.searchsorted(edges_ns, t0, side="right")) - 1
            if 0 <= i < len(out):
                out[i] += amt
            continue
        lo = np.maximum(edges_ns[:-1], t0)
        hi = np.minimum(edges_ns[1:], t1)
        ov = np.clip(hi - lo, 0, None)
        tot = ov.sum()
        if tot > 0:
            out += amt * ov / tot
    return out


def delivered_per_cycle(trace: dict, edges: pd.DatetimeIndex) -> pd.DataFrame:
    """Per-cycle delivered units for both arms, split into basal and bolus.

    `edges` are the cycle boundaries (len n+1 for n cycles). Rows are the cycles' left edges.
    """
    d = trace.get("delivery") or []
    e = edges.tz_convert("UTC").asi8 if edges.tz is not None else edges.asi8
    cols = {}
    for src in ("field", "candidate"):
        for kind in ("basal", "bolus"):
            cols[f"{src}_{kind}"] = _spans([r for r in d if r.get("source") == src and r.get("kind") == kind], e)
        # Automatic vs manual: the candidate arm passes the person's own manual boluses through
        # (resized against its own IOB), so its bolus total is auto + the person's. Without this
        # split a strategy change reads as the person bolusing more.
        cols[f"{src}_manual"] = _spans([r for r in d if r.get("source") == src
                                        and r.get("automatic") is False], e)
    out = pd.DataFrame(cols, index=edges[:-1])
    out["field"] = out.field_basal + out.field_bolus
    out["candidate"] = out.candidate_basal + out.candidate_bolus
    out["delta"] = out.candidate - out.field
    return out


def counterfactual_distance(trace_path: str,
                            outages_csv: Optional[str] = None,
                            cgm_gaps_csv: Optional[str] = None,
                            burnin_hours: float = 6.0,
                            post_hours: float = 0.0,
                            tz=None,
                            dose_thresholds: Sequence[float] = (0.05, 0.1, 0.25),
                            trace: Optional[dict] = None) -> dict:
    """How far the candidate arm of `trace_path` sits from its field, over the scored span.

    Pass the dataset's outage/CGM-gap CSVs to exclude disruption intervals, exactly as
    `score_counterfactual` does; with neither, nothing is excluded. `trace` skips re-reading a
    trace already in memory (`trace_path` is then only used in messages).

    Keys
      days, n_cycles              the scored span
      u_day_field / u_day_cand    delivered insulin, U/day, each arm
      d_u_day, rel_d_u            candidate − field, absolute and as a fraction of the field's
      d_u_day_basal / _bolus      where the difference sits
      frac_cycles_gt_<x>          share of cycles with |Δ delivered U| > x
      d_dose_p50 / _p90 / _max    |Δ delivered U| per cycle
      iob_d_med / _p90 / _absmax  candidate − field patient IOB (U); nan without predictions
      iob_frac_gt_1u              share of steps more than 1 U apart
      iob_qdist                   mean |decile difference| of the two IOB distributions
      d_bg_mean                   counter − field mean glucose (mg/dL), for context
    """
    import json
    from pathlib import Path
    import pytz
    from loopeval_analysis.scoring import exclusion_mask

    tz = tz or pytz.timezone("America/Chicago")
    t = trace if trace is not None else json.loads(Path(trace_path).read_text())

    # The cycle grid is the counterfactual's own steps. A run that stripped `counter` and
    # `predictions` after compacting (most of the archive) still carries `actual` and
    # `delivery`, which is enough for every insulin distance -- but not for the glucose or
    # IOB ones, which then come back nan.
    counter = pd.DataFrame(t.get("counter") or [])
    grid_from = "counter"
    if counter.empty:
        counter = pd.DataFrame(t.get("actual") or [])
        grid_from = "actual"
        if counter.empty:
            raise ValueError(f"{trace_path}: no counterfactual steps and no field samples in the trace")
        counter = counter.assign(bg=np.nan)
    counter["t"] = pd.to_datetime(counter["t"], format="mixed", utc=True).dt.tz_convert(tz)
    counter = counter.drop_duplicates("t").sort_values("t")
    start = pd.to_datetime(t["intervalStart"]).tz_convert(tz) + pd.Timedelta(hours=burnin_hours)
    counter = counter[counter.t >= start]
    if len(counter) < 2:
        raise ValueError(f"{trace_path}: fewer than two steps after the {burnin_hours} h burn-in")

    times = pd.DatetimeIndex(counter.t)
    step = pd.Series(times).diff().median()
    edges = times.append(pd.DatetimeIndex([times[-1] + step]))

    outs, gaps = [], []
    if outages_csv:
        from loopeval_analysis.outage import read_outages_csv
        outs = read_outages_csv(outages_csv)
    if cgm_gaps_csv:
        from loopeval_analysis.cgm_gaps import read_cgm_gaps_csv
        gaps = read_cgm_gaps_csv(cgm_gaps_csv)
    keep = (~exclusion_mask(times, outs, gaps, post_hours=post_hours).values) if (outs or gaps) \
        else np.ones(len(times), bool)

    dose = delivered_per_cycle(t, edges)
    dose = dose.iloc[: len(times)]
    k = keep[: len(dose)]
    days = float(step.total_seconds() * k.sum() / 86400.0)
    out = {"days": days, "n_cycles": int(k.sum()), "grid": grid_from}
    if days <= 0:
        raise ValueError(f"{trace_path}: nothing left after exclusions")

    f_day = dose.field[k].sum() / days
    c_day = dose.candidate[k].sum() / days
    out["u_day_field"] = float(f_day)
    out["u_day_cand"] = float(c_day)
    out["d_u_day"] = float(c_day - f_day)
    out["rel_d_u"] = float((c_day - f_day) / f_day) if f_day > 0 else float("nan")
    out["d_u_day_basal"] = float((dose.candidate_basal[k].sum() - dose.field_basal[k].sum()) / days)
    out["d_u_day_bolus"] = float((dose.candidate_bolus[k].sum() - dose.field_bolus[k].sum()) / days)
    out["d_u_day_manual"] = float((dose.candidate_manual[k].sum() - dose.field_manual[k].sum()) / days)
    out["d_u_day_auto"] = out["d_u_day"] - out["d_u_day_manual"]

    ad = dose.delta[k].abs().values
    for x in dose_thresholds:
        out[f"frac_cycles_gt_{x:g}"] = float((ad > x).mean())
    out["d_dose_p50"] = float(np.median(ad))
    out["d_dose_p90"] = float(np.quantile(ad, 0.9))
    out["d_dose_max"] = float(ad.max())

    # Patient IOB: both arms' dosing through the same patient insulin model.
    iob_keys = ("iob_d_med", "iob_d_p90", "iob_d_absmax", "iob_frac_gt_1u", "iob_qdist")
    out.update({key: float("nan") for key in iob_keys})
    preds = t.get("predictions") or []
    if preds:
        p = pd.DataFrame(preds)
        if {"patientIOBField", "patientIOBCandidate", "t"} <= set(p.columns):
            p["t"] = pd.to_datetime(p["t"], format="mixed", utc=True).dt.tz_convert(tz)
            p = p[p.t >= start].drop_duplicates("t").sort_values("t")
            ok = np.isfinite(p.patientIOBField) & np.isfinite(p.patientIOBCandidate)
            # Exclusions are defined on the counter grid; map each prediction to its cycle.
            idx = np.searchsorted(edges.asi8, pd.DatetimeIndex(p.t).asi8, side="right") - 1
            inb = (idx >= 0) & (idx < len(k))
            m = ok.values & inb
            m[inb] &= k[idx[inb]]
            if m.sum():
                fi = p.patientIOBField.values[m]
                ci = p.patientIOBCandidate.values[m]
                d = ci - fi
                out["iob_d_med"] = float(np.median(d))
                out["iob_d_p90"] = float(np.quantile(d, 0.9))
                out["iob_d_absmax"] = float(np.abs(d).max())
                out["iob_frac_gt_1u"] = float((np.abs(d) > 1.0).mean())
                q = np.arange(0.1, 1.0, 0.1)
                out["iob_qdist"] = float(np.abs(np.quantile(ci, q) - np.quantile(fi, q)).mean())

    bgc = counter.bg.values[: len(k)][k]
    actual = pd.DataFrame(t.get("actual") or [])
    out["d_bg_mean"] = float("nan")
    if not actual.empty and grid_from == "counter":
        actual["t"] = pd.to_datetime(actual["t"], format="mixed", utc=True).dt.tz_convert(tz)
        a = actual[actual.t >= start].drop_duplicates("t").sort_values("t")
        ai = np.searchsorted(edges.asi8, pd.DatetimeIndex(a.t).asi8, side="right") - 1
        inb = (ai >= 0) & (ai < len(k))
        am = inb.copy()
        am[inb] &= k[ai[inb]]
        if am.sum():
            out["d_bg_mean"] = float(np.nanmean(bgc) - np.nanmean(a.bg.values[am]))
    return out
