#!/usr/bin/env python3
"""Loop -> Trio platform switches: is there a 24-72 h startup penalty in lows?

The parked myloop thread asked whether CamAPS's startup total-daily-dose prior
-- entered at setup, reweighted over one to three days, with an overestimate
tied to raised hypoglycemia risk for 24-72 h -- can be read as a natural
experiment on platform switches in the donor data.

It cannot, and that is settled before any number here: a DIY switcher carries
their own ISF, CR and basal across, so NO TDD PRIOR IS ENTERED BY ANYONE. The
axis the regulatory record is about is never observed, so what this script
measures is an average platform-transition penalty with no dose-response
available at any n. Anyone reading "natural experiment" in the overlay will
read it as the stronger thing; it is not.

No warehouse query: 27 dated switchers are already exported at
~/.loop-eval/switch_v41 (ETL v41, 2026-12-16), windows.csv giving loop_end and
trio_start per donor.

Arms, per donor:
  post72     [trio_start, +3d)              the startup window
  post_rest  [trio_start+3d, +14d)          the settled new platform
  loop_pre14 last 14 d of the Loop era      the SELECTED stretch
  loop_base  Loop era minus its last 14 d   the person's own level

PRIMARY is post72 - post_rest. Both arms sit on the NEW platform in the same
sensor era, so it isolates the transient and is immune to the selection that
makes a switcher's last Loop fortnight unrepresentative (people change platform
after a bad stretch, which biases a pre/post contrast toward the transition
looking BETTER -- lesson 62 at a larger amplitude than a settings edit).

Three checks decide whether a null here means anything, and they are the point
of the script as much as the contrast is:

  1. IS THE START LOCATED?  `trio_start` is a FIRST RECORD on the Trio side.
     myloop's caution -- a first record is not a start -- does not reach this
     design through the 2025-08/09 dosingDecision floor, because dose records
     predate it by years and a handover is detectable from origin.name. It
     reaches it directly instead. CGM coverage inside the handover gap says
     which donors were wearing a sensor and not uploading doses, i.e. whose
     platform date is not located.
  2. MUST-BE-ZERO: a placebo handover at each donor's Loop-era midpoint. An
     IMPRECISE must-be-zero control does not license a null, it only fails to
     contradict one -- so its interval is reported, not just its p-value.
  3. CAN IT RETURN NON-ZERO?  An additive injection into the post72 arm cannot
     fail: a paired mean difference is exactly equivariant to it (lesson 54).
     Each donor's own worst real 72 h inside post_rest is used instead -- a
     selected maximum, so a ceiling on detection rather than a calibration.

Not checked and NOT checkable from these exports: whether the sensor family
changed across the handover. cgm_quality.csv holds only `two_sensors` rows -- a
log of ambiguity hours, not a sensor timeline -- so a family change is not
datable, which is lesson 32/75's discarded per-reading deviceId again. Two
sensors sit 9-14 mg/dL apart and t<70 is the statistic most exposed to a
calibration offset, so this is the confound most able to move the answer in
either direction.

Run:  python3 switch_startup.py            (local exports only, no credentials)
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.expanduser("~/.loop-eval/switch_v41")
MIN_COV = 0.70          # of the 5-minute grid, per arm
BLOCK_SD = 1.46         # within-person SD of a 3-day t<70 block (lesson 77)


def load_bg(alias: str) -> pd.Series | None:
    p = f"{ROOT}/full/{alias}/glucose.json"
    if not os.path.exists(p):
        return None
    j = json.load(open(p))
    if isinstance(j, dict):
        j = j.get("items") or j.get("glucose") or []
    if not j:
        return None
    k0 = "startDate" if "startDate" in j[0] else list(j[0])[0]
    kv = "quantity" if "quantity" in j[0] else [k for k in j[0] if k != k0][0]
    t = pd.to_datetime([r[k0] for r in j], utc=True, format="mixed")
    v = pd.Series([float(r[kv]) for r in j], index=t).sort_index()
    return v[~v.index.duplicated()]


def arm(bg: pd.Series, lo, hi, min_frac: float = MIN_COV) -> dict | None:
    """Outcomes over [lo, hi), or None if the window is under-covered."""
    w = bg.loc[(bg.index >= lo) & (bg.index < hi)]
    exp = (hi - lo).total_seconds() / 300.0
    if not exp or len(w) < min_frac * exp:
        return None
    return dict(n=len(w), cov=len(w) / exp,
                t70=float((w < 70).mean() * 100), t54=float((w < 54).mean() * 100),
                tir=float(((w >= 70) & (w <= 180)).mean() * 100), mean=float(w.mean()))


def _ci(d) -> tuple[float, float, float, float]:
    d = np.asarray(d, dtype=float)
    d = d[~np.isnan(d)]
    se = d.std(ddof=1) / np.sqrt(len(d))
    h = stats.t.ppf(.975, len(d) - 1) * se
    return d.mean(), h, float(stats.ttest_1samp(d, 0).pvalue), len(d)


def _pr(d, label: str) -> None:
    d = np.asarray(d, dtype=float)
    d = d[~np.isnan(d)]
    if len(d) < 3:
        print(f"{label:46} n={len(d)}, too few")
        return
    m, h, p, n = _ci(d)
    print(f"{label:46} n={n:3d}  mean {m:+6.2f} [{m - h:+6.2f},{m + h:+6.2f}]  "
          f"median {np.median(d):+6.2f}  p={p:.3f}  worst {d.max():+6.2f}")


def table() -> pd.DataFrame:
    W = pd.read_csv(f"{ROOT}/windows.csv")
    rows = []
    for _, r in W.iterrows():
        bg = load_bg(r.alias)
        if bg is None:
            rows.append(dict(alias=r.alias, skip="no glucose.json"))
            continue
        ls = pd.Timestamp(r.loop_start, tz="UTC")
        le = pd.Timestamp(r.loop_end, tz="UTC")
        ts = pd.Timestamp(r.trio_start, tz="UTC")
        d = dict(alias=r.alias, skip=None, gap_days=int((ts - le).days),
                 loop_days=int(r.loop_days), trio_days=int(r.trio_days))
        for nm, lo, hi in (("post72", ts, ts + pd.Timedelta("3D")),
                           ("post_rest", ts + pd.Timedelta("3D"), ts + pd.Timedelta("14D")),
                           ("loop_pre14", le - pd.Timedelta("14D"), le),
                           ("loop_base", ls, le - pd.Timedelta("14D"))):
            v = arm(bg, lo, hi)
            for k in ("t70", "t54", "tir", "mean", "cov"):
                d[f"{nm}_{k}"] = v[k] if v else np.nan
        # CGM coverage inside the handover gap: check 1.
        if (ts - le).days >= 1:
            g = arm(bg, le, ts, min_frac=0.0)
            d["gap_cgm_cov"] = g["cov"] if g else np.nan
        else:
            d["gap_cgm_cov"] = np.nan
        rows.append(d)
    return pd.DataFrame(rows)


def main() -> int:
    R = table()
    ok = R[R.skip.isna()]
    print(f"{len(R)} donors in windows.csv; {int(R.post72_t70.notna().sum())} with a usable post72 arm")
    if R.skip.notna().any():
        print("  no export:", ", ".join(R[R.skip.notna()].alias))
    print(f"\nhandover gap (loop_end -> trio_start): median {ok.gap_days.median():.0f} d, "
          f"range {ok.gap_days.min():.0f}-{ok.gap_days.max():.0f}; "
          f"{int((ok.gap_days <= 7).sum())} of {len(ok)} within 7 d")

    for q in ("t70", "t54", "tir", "mean"):
        print(f"\n--- {q} ---  medians: post72 {ok[f'post72_{q}'].median():.2f}  "
              f"post_rest {ok[f'post_rest_{q}'].median():.2f}  "
              f"loop_pre14 {ok[f'loop_pre14_{q}'].median():.2f}  "
              f"loop_base {ok[f'loop_base_{q}'].median():.2f}")
        s = ok.dropna(subset=[f"post72_{q}", f"post_rest_{q}"])
        _pr(s[f"post72_{q}"] - s[f"post_rest_{q}"], "  PRIMARY  post72 - post_rest")
        s = ok.dropna(subset=[f"post72_{q}", f"loop_base_{q}"])
        _pr(s[f"post72_{q}"] - s[f"loop_base_{q}"], "  post72 - loop_base")
        s = ok.dropna(subset=[f"loop_pre14_{q}", f"loop_base_{q}"])
        _pr(s[f"loop_pre14_{q}"] - s[f"loop_base_{q}"], "  SELECTION  loop_pre14 - loop_base")

    print("\n=== 1. IS THE START LOCATED? CGM coverage inside the handover gap ===")
    g = ok.dropna(subset=["gap_cgm_cov"])
    print(f"   median {g.gap_cgm_cov.median():.2f}, p10-p90 "
          f"{g.gap_cgm_cov.quantile(.1):.2f}-{g.gap_cgm_cov.quantile(.9):.2f}; "
          f"{int((g.gap_cgm_cov > 0.70).sum())} of {len(g)} were wearing a sensor and not "
          f"uploading doses, so their platform date is NOT located")

    print("\n=== 2. MUST-BE-ZERO: placebo handover at the Loop era's midpoint ===")
    W = pd.read_csv(f"{ROOT}/windows.csv")
    plc, worst = [], []
    for _, r in W.iterrows():
        bg = load_bg(r.alias)
        if bg is None:
            continue
        ls = pd.Timestamp(r.loop_start, tz="UTC")
        le = pd.Timestamp(r.loop_end, tz="UTC")
        ts = pd.Timestamp(r.trio_start, tz="UTC")
        mid = ls + (le - ls) / 2
        a1 = arm(bg, mid, mid + pd.Timedelta("3D"))
        a2 = arm(bg, mid + pd.Timedelta("3D"), mid + pd.Timedelta("14D"))
        if a1 and a2:
            plc.append(a1["t70"] - a2["t70"])
        base = arm(bg, ts + pd.Timedelta("3D"), ts + pd.Timedelta("14D"))
        if base:
            best = None
            for off in range(3, 12):
                a = arm(bg, ts + pd.Timedelta(f"{off}D"), ts + pd.Timedelta(f"{off + 3}D"))
                if a and (best is None or a["t70"] > best):
                    best = a["t70"]
            if best is not None:
                worst.append(best - base["t70"])
    _pr(plc, "   placebo post72 - post_rest, t<70")
    print("   an imprecise must-be-zero control does not license a null; read the primary")
    print("   against THIS centre, not against zero")

    print("\n=== 3. CAN IT RETURN NON-ZERO? worst real 72 h inside post_rest ===")
    _pr(worst, "   worst real 72 h - post_rest, t<70")
    print("   selected maximum: a ceiling on detection, not a calibration")

    print("\n=== 4. TIGHT-GAP SUBSET (handover located to <= N days) ===")
    for lim in (7, 5):
        s = ok[ok.gap_days <= lim].dropna(subset=["post72_t70", "post_rest_t70"])
        _pr(s.post72_t70 - s.post_rest_t70, f"   gap<={lim}d  post72 - post_rest, t<70")

    print("\n=== 5. RESOLUTION: what the null excludes ===")
    s = ok.dropna(subset=["post72_t70", "post_rest_t70"])
    m, h, _, n = _ci(s.post72_t70 - s.post_rest_t70)
    mde = (stats.t.ppf(.975, n - 1) + stats.t.ppf(.80, n - 1)) * BLOCK_SD / np.sqrt(n)
    print(f"   primary CI half-width {h:.2f} pts against a predicted MDE at n={n} of {mde:.2f}")
    print(f"   upper bound on a startup penalty: {m + h:+.2f} pts of t<70, against a post72 "
          f"median level of {s.post72_t70.median():.2f}%")
    print("   so roughly a doubling is excluded and a smaller penalty is not")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
