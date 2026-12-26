"""Outcome scoring with disruption-window exclusion.

POLICY (2026-05-26, user): we DO NOT ignore the recovery window after a
disruption. The sim handles disruptions operationally — delivery is clamped to
0 only DURING a pump outage, and no dose is issued during a CGM gap (stale
guard) — and it resumes its OWN closed-loop dosing the moment the pump/CGM
returns. So the post-disruption trajectory genuinely measures the candidate
(in hands-off mode there's no real catch-up bolus to contaminate it). Only the
disruption INTERVAL itself is dropped: for a pump outage that's a forced
no-dose period (delivers 0 in both real and counter); for a CGM gap the
interior is absent/empty. `post_hours` therefore defaults to 0.

`exclusion_mask` marks the disruption intervals (and, if post_hours>0, the
recovery window after). `outcome_stats` reports the usual metrics on the
surviving samples.
"""
from __future__ import annotations
from typing import Optional, Sequence
import numpy as np
import pandas as pd


# --- Kovatchev blood-glucose risk: LBGI / HBGI ----------------------------------------------
# Kovatchev et al., "Symmetrization of the blood glucose measurement scale and its applications"
# (Diabetes Care 1997):  f(g) = 1.509 * [ (ln g)^1.084 - 5.381 ],  r(g) = 10 * f(g)^2,  g in mg/dL.
# f is zero at 112.5 mg/dL and r(70) = r(180) = 7.8, so the scale's two halves meet the edges of
# the 70-180 range at equal risk. LBGI is the mean of r over samples with f < 0 (0 elsewhere),
# HBGI the same over f > 0; both are means over ALL samples, so they pool and bootstrap like a %.
# Report them as two axes beside TIR and t<70. Never sum them into one ranking scalar (BGRI):
# a sum lets lows be traded for highs (AGENTS.md: a win on one that costs the other is no win).
#
# Input is clipped to the CGM reporting range 40-400 so a simulated low at 30 scores like the
# field's floored 40 (the counterfactual is not floored; AGENTS.md traps).
# Reference values: r(40) 36.4, r(54) 18.5, r(70) 7.8, r(100) 0.5, r(180) 7.7, r(250) 22.4, r(400) 57.0.
RISK_ZERO_BG = 112.5

def bg_risk(bg):
    """Per-sample (low_risk, high_risk), each >= 0 and at most one non-zero. Accepts scalar or array."""
    g = np.clip(np.asarray(bg, dtype=float), 40.0, 400.0)
    f = 1.509 * (np.log(g) ** 1.084 - 5.381)
    r = 10.0 * f * f
    return np.where(f < 0, r, 0.0), np.where(f > 0, r, 0.0)


MASK_POLICY = "outages_only"
"""The scoring mask in force (project, 2026-12-15, TIDEPOOL-304): exclude disruption windows from the
donor's `disruptions.csv` and nothing else. In particular the reading before a CGM gap is KEPT - it is real
measured data, and the only sample of the two around a gap we actually have; the gap itself already says
what the next interval is worth. The mask must stay arm-independent and reproducible from files in the pool,
which "outages plus a gap rule computed on the scored grid" is not: one run scored that way in 2026-12 took
two agents a day and a fingerprint to identify, because the code that made it was gone (LESSONS 8).
Stamp `mask_policy()` into every stats record you write, so a stored stat says what it masked.
"""


def _impl_tree() -> str:
    """Which analysis tree this code was imported from, e.g. analysis-f7cf746e or a checkout path tail.
    Jobs import a FROZEN copy (`LOOPEVAL_ANALYSIS`), so a policy change on main is inert in every replay
    until someone re-freezes: two correct implementations can derive different policies honestly, and only
    the tree says which one ran (review, 2026-12-15)."""
    import os
    here = os.path.abspath(__file__)
    for part in here.split(os.sep):
        if part.startswith("analysis-"):
            return part
    return os.sep.join(here.split(os.sep)[-4:-1])


def build_exclusion(index: pd.DatetimeIndex,
                    outages_csv: "str | None" = None,
                    cgm_gaps: Sequence = (),
                    post_hours: float = 0.0,
                    note: str = "") -> "tuple[pd.Series, dict]":
    """Build the exclusion mask AND the record that describes it, in one place.

    Prefer this to calling `exclusion_mask` and `mask_policy` separately: those are two statements of the
    same fact, and across a frozen analysis copy they drift - a caller that passes a gap list while
    declaring `outages_only` emits a record that is worse than no record, because the next reader trusts
    it. Here the record is an OBSERVATION of the mask built beside it: the policy name follows from the
    arguments actually used, not from what the caller says it did.

    Returns (mask, record). Read the outage file here rather than passing outages in, so the record can
    name the file and its digest, and so a MISSING file is recorded as such instead of silently masking
    nothing (LESSONS 7).
    """
    from loopeval_analysis.outage import read_outages_csv
    outs = read_outages_csv(outages_csv) if outages_csv else []
    gaps = list(cgm_gaps)
    mask = exclusion_mask(idx := pd.DatetimeIndex(index), outs, gaps, post_hours=post_hours)
    rec = mask_policy(outages_csv, post_hours=post_hours, cgm_gaps=bool(gaps), note=note)
    rec["mask_impl"] = _impl_tree()
    rec["mask_outages_n"] = len(outs)
    rec["mask_cgm_gaps_n"] = len(gaps)
    rec["mask_excluded"] = int(mask.sum())
    rec["mask_steps"] = len(idx)
    return mask, rec


def mask_policy(outages_csv: "str | None" = None, post_hours: float = 0.0,
                cgm_gaps: bool = False, note: str = "") -> dict:
    """The record alone, for a caller that already holds the mask. Prefer `build_exclusion`, which builds
    both together: called on its own, this DECLARES a policy rather than observing one, and a declaration
    can outlive the call it describes (review, 2026-12-15). Cheap enough to call per replay."""
    import hashlib, os
    rec = {"mask_policy": MASK_POLICY, "mask_post_hours": float(post_hours), "mask_cgm_gaps": bool(cgm_gaps)}
    if cgm_gaps or post_hours:
        rec["mask_policy"] = "custom"
        rec["mask_note"] = note or "departs from MASK_POLICY; say how, here"
    elif note:
        rec["mask_note"] = note
    def _where(path):
        """Pool-relative, e.g. ice_e35/full/e054/disruptions_v37.csv: names the pool AND the file, since two
        beds under one label can mask from different files (rep has no _v37 copy; the broad pool does)."""
        root = os.path.expanduser(os.environ.get("LOOPEVAL_HOME", "~/.loop-eval")) + os.sep
        a = os.path.abspath(path)
        return a[len(root):] if a.startswith(root) else a
    if outages_csv and os.path.exists(outages_csv):
        with open(outages_csv, "rb") as fh:
            rec["mask_outages"] = _where(outages_csv)
            rec["mask_outages_sha256"] = hashlib.sha256(fh.read()).hexdigest()[:16]
    else:
        rec["mask_outages"] = _where(outages_csv) if outages_csv else None
        rec["mask_outages_sha256"] = None   # no file read: NOTHING was excluded (LESSONS 7)
    return rec


def exclusion_mask(index: pd.DatetimeIndex,
                   outages: Sequence = (),
                   cgm_gaps: Sequence = (),
                   post_hours: float = 0.0,
                   include_interior: bool = True) -> pd.Series:
    """Boolean Series over `index`: True where the sample should be EXCLUDED.

    For each disruption window [start, end], excludes [end, end + post_hours].
    With `include_interior` (default) also excludes [start, end]. Default
    post_hours=0 ⇒ only the disruption interval is dropped, NOT the recovery
    window (see module docstring). Both outages and CGM gaps treated identically.
    """
    idx = pd.DatetimeIndex(index)
    mask = pd.Series(False, index=idx)
    post = pd.Timedelta(hours=post_hours)
    for w in list(outages) + list(cgm_gaps):
        lo = w.start if include_interior else w.end
        hi = w.end + post
        mask |= (idx >= lo) & (idx <= hi)
    return mask


def clean_mask(st, cut):
    """Clean time on a donor's steps table (columns t1, dt, clean): drop every 30-min window with >= 50% excluded ICE
    and the 4.5 h after it (ice LESSONS 16). Returns keep(times) -> bool array. Used by the generator and additive scorers."""
    te = st[st.t1 > cut - pd.Timedelta(hours=5)].assign(slot=lambda x: x.t1.dt.floor("30min"))
    un = (te.dt * ~te.clean).groupby(te.slot).sum() / te.dt.groupby(te.slot).sum()
    bad = un[un >= 0.5].index.to_numpy()
    def keep(times):
        t = times.to_numpy(); c = np.zeros(len(t), bool)
        for b in bad:
            c |= (t >= b) & (t <= b + np.timedelta64(270, "m"))
        return ~c
    return keep


#: Bodies with a MEASURED, documented bias in what they produce, keyed by the part of
#: `bodyResponse.lowResponse` before the colon. The value rides along in `score_counterfactual`'s
#: output as `low_response_caveat` so it reaches a reader of the table.
#:
#: **Delete an entry when its defect is fixed** -- the key then simply stops appearing, which is why
#: this is a registry and not a flag: a stale caveat is worse than none, and a missing key is
#: invisible rather than falsely reassuring.
#: Keys `score_counterfactual` returns as TEXT. Everything else it returns is a number, and a
#: consumer transposing a dict of these rows into a frame has to restore the numeric dtypes --
#: see `frontier.score_traces`, where not doing so made `numeric_only=True` return nothing at all.
STRING_KEYS = ("low_response", "low_response_caveat")

KNOWN_BODY_CAVEATS = {
    "trigger": ("its response to an approaching low is too STEEP in depth in both blocks (fitted sigma "
                "16.33 against the field's 40.8 by day and 35.7 at night) and carries no clock where "
                "the field's night-minus-day defense rate differs by 0.20-0.41. Measured 2026-12-20. "
                "WHICH NUMBERS TO DOUBT: the defect acts on time below 70; time below 54 is "
                "comparatively protected by day, since severe lows come disproportionately from DEEP "
                "approaches. Absolute low-side numbers from this body are NOT the field's. A contrast "
                "between arms is less affected ONLY where the arms put their lows in the same depth "
                "bands and hours -- which a lows-prevention candidate changes by construction, and "
                "which is MEASURED TO FAIL on at least one real bed. It is checkable per comparison "
                "from one table of each arm's lows by depth band and hour block; treat it as reasoning "
                "with a checkable condition, never as a measurement. See "
                "docs/handoffs/2026-12-20-simulator-trigger-body-depth-and-clock.md and "
                "docs/simulator/LESSONS.md 39. Fix: TIDEPOOL-364."),
}


def inputs_fingerprint(trace: dict) -> dict:
    """Three columns naming what produced a trace: `inputs_sha` (12 hex chars over every input file's
    content hash, by file name), `binary_sha` (12 chars) and `host`. Empty strings when the trace has
    no `inputs` field (builds before 205bd32a), so a frame mixing old and new traces shows it.

    Two arms of one comparison should share all three unless the comparison is about an input file;
    `inputs_diff` then says which files differ."""
    import hashlib
    i = trace.get("inputs") or {}
    if not i:
        return {"inputs_sha": "", "binary_sha": "", "host": ""}
    files = {**{f"dir:{k}": v for k, v in (i.get("dataDirFiles") or {}).items()},
             **{f"arg:{k.rsplit('/', 1)[-1]}": v for k, v in (i.get("argFiles") or {}).items()}}
    blob = "\n".join(f"{k} {v}" for k, v in sorted(files.items()))
    return {"inputs_sha": hashlib.sha256(blob.encode()).hexdigest()[:12],
            "binary_sha": (i.get("binarySha256") or "")[:12], "host": i.get("host") or ""}


def inputs_diff(a: dict, b: dict) -> "list[str]":
    """What differs between the `inputs` of two traces (pass the trace dicts): one line per input
    file whose content differs or that only one run read, plus `binary` and `host` when they differ.
    Empty list = same inputs, binary and machine. Raises if either trace has no `inputs` field: "no
    difference found" must not be what an unstamped trace returns.

    Files are matched by NAME (data-dir files by file name, command-line files by base name), so
    two arms reading same-named files from different directories are compared by content, which is
    the case that matters: a pool re-exported in place, or a per-arm shadow directory."""
    ia, ib = a.get("inputs"), b.get("inputs")
    if not ia or not ib:
        raise ValueError("trace has no `inputs` field (built before 205bd32a): cannot compare inputs")
    def flat(i):
        return {**{f"dir:{k}": v for k, v in (i.get("dataDirFiles") or {}).items()},
                **{f"arg:{k.rsplit('/', 1)[-1]}": v for k, v in (i.get("argFiles") or {}).items()}}
    fa, fb = flat(ia), flat(ib)
    out = [f"{k}: {'differs' if k in fa and k in fb else ('only in first' if k in fa else 'only in second')}"
           for k in sorted(set(fa) | set(fb)) if fa.get(k) != fb.get(k)]
    if ia.get("binarySha256") != ib.get("binarySha256"): out.append("binary: differs")
    if ia.get("host") != ib.get("host"): out.append(f"host: {ia.get('host')} vs {ib.get('host')}")
    return out


def score_counterfactual(trace_path: str,
                         outages_csv: Optional[str] = None,
                         cgm_gaps_csv: Optional[str] = None,
                         post_hours: float = 0.0,
                         burnin_hours: float = 6.0,
                         tz=None) -> dict:
    """Canonical outcome scorer for a SimulateCommand trace.

    THE STANDARD for every experiment: scores counter_BG with the burn-in
    skipped and the disruption INTERVALS excluded. Per the module policy
    (2026-05-26) the recovery window after a disruption is NOT excluded --
    `post_hours` defaults to 0, so only the interval itself is dropped. Pass
    post_hours>0 to also drop the recovery window.

    Pass the dataset's outage/cgm-gap CSVs (generate once per dataset via
    `loopeval_analysis.outage from-nightscout` and
    `loopeval_analysis.cgm_gaps from-cache`); with neither, nothing is excluded
    and `kept_frac` is 1.0.

    `burnin_hours` is measured from the trace's `intervalStart`, which is the
    sim's evalStart -- NOT the `--start` the run was given. The sim's own
    counterfactual burn-in is also 6 h past evalStart, so the default lines the
    scored span up with the diverged span. (evalStart is itself evalWarmupHours,
    default 16, past --start; see the simulator guide section 7.)

    `tz` defaults to America/Chicago. It affects only how timestamps are
    localized -- metric values are tz-invariant -- but pass the donor's own
    timezone for anything that groups by local day.

    Returns `outcome_stats` plus `kept_frac`, `low_response` (WHICH simulated body produced these
    numbers; `none` when no ICE-replay body ran) and, for a body with a measured documented bias,
    `low_response_caveat`. `low_response` is a STRING column: a caller doing arithmetic over the
    whole frame wants `.mean(numeric_only=True)` or an explicit column list.

    Plus -- when the trace carries per-step `candidateIOB` -- the `crossing_iob_stats` keys at threshold 54.
    NOTE those keys are conditional: a trace with no 54-crossing returns
    `n_cross54: 0` and NOTHING ELSE, so read the summaries with `.get()` rather
    than indexing (`iob_cross54_med/mean/p90/possum` appear only when
    n_cross54 > 0).
    """
    import json, pytz
    from pathlib import Path
    tz = tz or pytz.timezone("America/Chicago")
    t = json.loads(Path(trace_path).read_text())
    # Provenance: simulate records a stale --data-dir export or missing donor flags
    # (replay_config.json) in the trace. Surface it here so it can't be scored silently.
    #
    # NOTE a warning is the WEAK half of this. Adaptive's tester bed printed PROVENANCE WARNING on
    # 105 of 105 arms and in no summary, so it warned nobody (2026-12-20). The strong half is
    # `low_response` below: a column lands in whatever table the caller builds, a warning does not.
    for w in t.get("provenanceWarnings") or []:
        import warnings
        warnings.warn(f"{Path(trace_path).name}: {w}", stacklevel=2)
    c = pd.DataFrame(t["counter"])
    c["t"] = pd.to_datetime(c["t"]).dt.tz_convert(tz)
    bg = c.set_index("t")["bg"].dropna()
    # A decision time recorded twice gives two steps with one timestamp (1 of 7,892 on one person's
    # month, 2026-12-25). Scored once; before this the 54-crossing reindex below raised on it.
    bg = bg[~bg.index.duplicated()]
    cf = pd.to_datetime(t["intervalStart"]).tz_convert(tz) + pd.Timedelta(hours=burnin_hours)
    bg = bg.loc[bg.index >= cf]

    outs, gaps = [], []
    if outages_csv:
        from loopeval_analysis.outage import read_outages_csv
        outs = read_outages_csv(outages_csv)
    if cgm_gaps_csv:
        from loopeval_analysis.cgm_gaps import read_cgm_gaps_csv
        gaps = read_cgm_gaps_csv(cgm_gaps_csv)
    excl = exclusion_mask(bg.index, outs, gaps, post_hours=post_hours) if (outs or gaps) else None
    st = outcome_stats(bg, exclude=excl)
    st["kept_frac"] = st["n"] / len(bg) if len(bg) else float("nan")

    # WHICH BODY PRODUCED THESE NUMBERS, carried in the row rather than in a doc (project, 2026-12-20).
    # Absolute low-side outcomes depend on the simulated person's response to an approaching low, and
    # a caveat that lives only in a scoring doc reaches whoever reads the doc, not whoever reads the
    # table. `bodyResponse` is absent when no ICE-replay body ran -- an external plant or a
    # decision-time replay -- where the honest answer is that no body acted, not that it defaulted.
    body = t.get("bodyResponse") or {}
    st["low_response"] = body.get("lowResponse") or "none"
    caveat = KNOWN_BODY_CAVEATS.get(st["low_response"].split(":")[0])
    if caveat:
        st["low_response_caveat"] = caveat

    # WHAT WENT IN, as columns for the same reason `low_response` is one: two arms that differ in an
    # input nobody meant to change score as a result. Absent on traces from builds before 205bd32a.
    st.update(inputs_fingerprint(t))

    # IOB-at-crossing-54 danger metric (reads the sim's per-step candidateIOB).
    preds = t.get("predictions")
    if preds:
        p = pd.DataFrame(preds)
        if "candidateIOB" in p.columns and "t" in p.columns:
            p["t"] = pd.to_datetime(p["t"]).dt.tz_convert(tz)
            iob = p.dropna(subset=["t"]).set_index("t")["candidateIOB"]
            iob = iob[~iob.index.duplicated()]
            st.update(crossing_iob_stats(bg, iob, threshold=54.0, exclude=excl))
    return st


def outcome_stats(bg: pd.Series,
                  exclude: Optional[pd.Series] = None,
                  dt_min: float = 5.0) -> dict:
    """TIR / time-in-band / AUC / mean / LBGI / HBGI on `bg`, dropping `exclude`==True samples."""
    bg = bg.dropna()
    if exclude is not None:
        keep = ~exclude.reindex(bg.index).fillna(False)
        bg = bg[keep]
    n = len(bg)
    if n == 0:
        return {}
    tp = lambda m: m.mean() * 100
    lo, hi = bg_risk(bg.to_numpy())
    auc_below = lambda thr: ((thr - bg).clip(lower=0).sum() * dt_min) / 60.0
    auc_above = lambda thr: ((bg - thr).clip(lower=0).sum() * dt_min) / 60.0
    return {
        "n": n, "days": n * dt_min / 1440,
        "TIR": tp((bg >= 70) & (bg <= 180)),
        "t70": tp(bg < 70), "t54": tp(bg < 54),
        "t180": tp(bg > 180), "t250": tp(bg > 250),
        "auc70": auc_below(70), "auc54": auc_below(54), "auc180": auc_above(180),
        "mean": bg.mean(), "min": bg.min(), "std": bg.std(),
        "lbgi": float(lo.mean()), "hbgi": float(hi.mean()),
    }


def crossing_iob_stats(bg: pd.Series,
                       iob: pd.Series,
                       threshold: float = 54.0,
                       exclude: Optional[pd.Series] = None,
                       max_gap_min: float = 6.0) -> dict:
    """Net IOB at each DOWNWARD crossing of `threshold` (a low-DANGER metric).

    Danger framing: the more committed insulin a candidate carries into a severe
    low, the more dangerous it is — it drives the low deeper and forces more
    rescue, EVEN WHEN the treated time-below-threshold looks identical. This is a
    danger axis that t<54 duration cannot see (duration is flattened by rescue
    behavior in real data and by the counter-reg floor in sim). See
    memory/project_iob_at_crossing_danger_2026_06_07.

    A crossing is the first sample that drops below `threshold` from at-or-above.
    Crossings whose preceding sample is >`max_gap_min` away (a data gap) or that
    fall in an `exclude`d interval are skipped. Returns counts and IOB summaries;
    `possum` (sum of positive IOB across crossings) is the aggregate exposure —
    it scales with BOTH how often the candidate goes low AND how much committed
    insulin it carries in. Negative IOB at a crossing is safe (no committed
    lowering left, e.g. already suspended), so it is floored to 0 in `possum`.
    """
    key = f"{threshold:.0f}"
    bg = bg.dropna()
    if len(bg) < 2:
        return {f"n_cross{key}": 0}
    iob = iob.reindex(bg.index)
    idx = bg.index
    dt = idx.to_series().diff().dt.total_seconds().to_numpy() / 60.0
    excl = (exclude.reindex(idx).fillna(False).to_numpy()
            if exclude is not None else np.zeros(len(idx), dtype=bool))
    v = bg.to_numpy(); iv = iob.to_numpy()
    cross = []
    for i in range(1, len(v)):
        if (v[i-1] >= threshold and v[i] < threshold
                and not excl[i] and dt[i] <= max_gap_min and not np.isnan(iv[i])):
            cross.append(iv[i])
    cross = np.asarray(cross, dtype=float)
    n = len(cross)
    if n == 0:
        return {f"n_cross{key}": 0}
    pos = np.clip(cross, 0.0, None)
    return {
        f"n_cross{key}": n,
        f"iob_cross{key}_med": float(np.median(cross)),
        f"iob_cross{key}_mean": float(cross.mean()),
        f"iob_cross{key}_p90": float(np.percentile(cross, 90)),
        f"iob_cross{key}_possum": float(pos.sum()),
    }
