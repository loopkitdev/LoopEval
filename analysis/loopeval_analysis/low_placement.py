"""WHERE AN ARM'S LOWS SIT: the rule-9 premise, checkable per comparison.

`AGENTS.md` rule 9 says a body error shared by both arms cancels in their contrast. The premise is
that the arms are comparable in *where* their lows are -- and that premise is a property of the two
arms being compared, so it is checkable directly from the replay output, for that pair, with no
screen. One table of each arm's lows by depth band and hour block settles it, and it can fail.

It failed the first time it was run (adaptive, 2026-12-20: a dial sweep's arms differed in approach
count, in typical depth and in worst depth, while matching on hours to within 0.014). Before that it
had not been produced for any comparison in the ledger, and a cross-arm conversion null with no power
had been read as standing in for it -- a weaker instrument for something already in hand. Project then
made the table part of STATING a load-bearing conclusion rather than part of auditing one afterwards,
which is why this is a function and not a recipe.

The depth axis is a PRE-DECISION covariate: the projection's minimum from the window start up to and
INCLUDING the crossing. The later windows run through the response period, so they partly measure how
well a response worked rather than how deep the approach was heading; cutting on one moved a published
factor from 4.9x to 3.1x. The construction is stated here in full, because a projection inherited
without its window agrees with a differently-built one to the wrong digit.

**What this module reports and what it does not.** It reports how far apart two arms' lows sit, per
axis, against a null in which the arms are the same within each donor. A result inside the null is
not evidence that the arms match -- it is an absence of a detectable difference. That distinction is
the whole reason this module exists: the thing it replaced was a null with unmeasured resolution read
as "no difference".

So a verdict of `holds` is only returned when this table **could have said otherwise**, on two
counts -- `min_attainable_p` (the smallest p the table can produce) and `detects_probe` (whether an
injected shift of `probe_share` comes back as `fails`). Both are per call, because power is a
property of the sample in hand and a floor measured on another bed does not transfer. An earlier
version reported a `detection_floor` that was really the null's upper tail in observed-statistic
units; a floor is in true-shift units, and the two differed by about a third while reading near each
other on the one bed where both were computed.
"""
from __future__ import annotations

from pathlib import Path
from typing import Mapping, Optional

import numpy as np
import pandas as pd

#: Day-quintile edges of the pre-decision projected minimum, mg/dL, deepest first (465 field donors,
#: 8,965 approaches). Fixed so two roles' tables land on one set of bins; pass your own to compare.
DEPTH_EDGES = (-np.inf, 30.0, 43.0, 53.0, 62.0, np.inf)

#: Frontier's blocks, the ones the clock finding was measured on. 06-07 and 22-23 are in NEITHER,
#: deliberately: they are not the hazard form's 00-06 and not Curve's 22-07, and the three are not
#: interchangeable without refitting whatever reads them.
HOUR_BLOCKS = {"night 00-05": range(0, 6), "day 08-21": range(8, 22)}

APPROACH_CROSS = 90.0      # an approach is a downward crossing of this
APPROACH_TREND = -1.0      # mg/dL/min, at or below which the crossing counts
HORIZON_MIN = 15.0         # the projection's lookahead
WINDOW_PRE_MIN = 30.0      # window start, before the crossing
REFRACTORY_MIN = 120.0     # at least this long since the last approach

HOLDS, FAILS, UNKNOWN = "holds", "fails", "cannot tell"


def approaches(bg: np.ndarray, t_min: np.ndarray, bad: Optional[np.ndarray] = None,
               hours: Optional[np.ndarray] = None) -> pd.DataFrame:
    """Approaches in one glucose series, with their PRE-DECISION depth.

    `bg` mg/dL, `t_min` minutes (any origin, ascending), `bad` True where the sample is excluded,
    `hours` the LOCAL hour per sample. Returns one row per approach: `i`, `depth`, `hour`, `block`.

    A sample's 15-minute trend is taken from the sample closest to 15 min earlier, accepting a 10-20
    min gap -- not a fixed index offset, which silently reads the wrong lag whenever the series is not
    on a 5-minute grid.
    """
    bg = np.asarray(bg, dtype=float)
    t_min = np.asarray(t_min, dtype=float)
    bad = np.zeros(len(bg), bool) if bad is None else np.asarray(bad, bool)
    bad = bad | ~np.isfinite(bg)

    trend = np.full(len(bg), np.nan)
    j = 0
    for i in range(len(bg)):
        while j < i and t_min[i] - t_min[j] > 20.0:
            j += 1
        if j < i and 10.0 <= t_min[i] - t_min[j] <= 20.0:
            trend[i] = (bg[i] - bg[j]) / (t_min[i] - t_min[j])
    proj = bg + HORIZON_MIN * trend

    rows, last = [], -np.inf
    for i in range(1, len(bg)):
        if bad[i] or t_min[i] - last < REFRACTORY_MIN:
            continue
        if not (bg[i - 1] >= APPROACH_CROSS > bg[i] and trend[i] <= APPROACH_TREND):
            continue
        last = t_min[i]
        lo = int(np.searchsorted(t_min, t_min[i] - WINDOW_PRE_MIN, "left"))
        if bad[lo:i + 1].mean() > 0.2:
            continue
        d = np.nanmin(proj[lo:i + 1])          # PRE-DECISION: up to and INCLUDING the crossing
        if not np.isfinite(d):
            continue
        h = int(hours[i]) if hours is not None else -1
        rows.append(dict(i=i, depth=d, hour=h,
                         block=next((n for n, r in HOUR_BLOCKS.items() if h in r), "neither")))
    return pd.DataFrame(rows, columns=["i", "depth", "hour", "block"])


def approach_table(series: Mapping[tuple, pd.DataFrame], depth_edges=DEPTH_EDGES) -> pd.DataFrame:
    """Every arm's approaches, one row each, keyed by donor.

    `series` maps `(donor, arm)` to a frame with `bg`, `t_min`, and optionally `bad` and `hour`.
    Returns: donor, arm, depth, band, hour, block.

    **Keyed by donor because the comparison is paired.** A pooled share difference and a paired one
    answer different questions, and the pooled one looks tidier while inheriting whichever donors
    happen to sit in each arm's window (review, 2026-12-20).
    """
    out = []
    for key, df in series.items():
        donor, arm = key
        a = approaches(df["bg"].to_numpy(), df["t_min"].to_numpy(),
                       df["bad"].to_numpy() if "bad" in df else None,
                       df["hour"].to_numpy() if "hour" in df else None)
        a["donor"], a["arm"] = donor, arm
        out.append(a)
    t = pd.concat(out, ignore_index=True) if out else pd.DataFrame(
        columns=["i", "depth", "hour", "block", "donor", "arm"])
    if len(t):
        t["band"] = [_band_label(b, depth_edges)
                     for b in pd.cut(t.depth, list(depth_edges), labels=False, right=False)]
    return t


def placement_shares(table: pd.DataFrame, axis: str = "band") -> pd.DataFrame:
    """Each arm's share of its own approaches in each cell of one axis. Rows: arm x cell."""
    g = table.groupby(["arm", axis]).size().rename("n").reset_index()
    tot = g.groupby("arm")["n"].transform("sum")
    g["share"] = g.n / tot
    return g


def premise_check(table: pd.DataFrame, reference: str, n_perm: int = 2000,
                  seed: int = 0, alpha: float = 0.05, probe_share: float = 0.10) -> pd.DataFrame:
    """Does rule 9's premise hold for each arm against `reference`? One row PER ARM PER AXIS.

    Reported per axis, not collapsed to one number: adaptive's table is the argument -- hours matching
    to 0.014 is exactly what made the depth axis's failure legible, and a max over every cell would
    have reported one number and lost which axis moved and which way.

    The null is on **the statistic actually used**: arm labels are permuted WITHIN DONOR, preserving
    each arm's count per donor, and `max_abs_share_diff` is recomputed. That is the fix for comparing
    a max over many cells to a per-cell resolution -- the max of K noisy cells sits well above 1/n
    even at large n, so a per-cell floor passes tables it should not (review, 2026-12-20).

    **`holds` requires that this table could have said otherwise, on two counts** (review found both
    against the first published version, 2026-12-20):

    1. `min_attainable_p` -- the smallest p this table can produce, read off its own null's maximum.
       With one approach per donor the within-donor permutation is a coin flip that just swaps the
       arms, so the null contains the observed value by construction and **`fails` is unreachable at
       any alpha**: two arms in opposite bands AND opposite blocks came back `holds` at observed
       1.000, p 1.000. That is rule 3 applied to the verdict rather than to the data.
    2. `detects_probe` -- whether a shift of `probe_share` injected into this very table comes back as
       `fails`. Necessary because the guard above is not sufficient: at 4 donors x 4 approaches the
       smallest attainable p is 0.003, so `fails` was reachable and a true +0.40 gap simply was not
       caught. **Power is per call, and quoting a floor measured on another bed does not transfer.**

       **`probe_share` is a share of the ARM'S APPROACHES, not a fixed shift in the statistic.** The
       probe moves that share into the cell the arm occupies least, so how far it moves
       `max_abs_share_diff` depends on where the REFERENCE sits in that cell: measured on identical
       arms at 40 donors x 10 approaches, a reference heavy or light in the deep band certifies while
       a flat one does not, at the same n and the same share (review, 2026-12-20). It certifies a
       SUFFICIENT sensitivity, never a calibrated resolution.

       **And `holds` and `fails` are calibrated on different scales.** `holds` demands detecting
       `probe_share`; `fails` fires on whatever clears alpha, which at n = 800 includes true gaps near
       0.02. Both are correct and the actual resolution is FINER than the certified one -- so a
       `fails` from a difference smaller than the probe is not a contradiction.

    **Power comes from approaches PER DONOR, not from donor count or total n**, because the
    permutation is within donor: 2 donors x 8 approaches detects maximal separation at p = 0.0000
    while 4 x 4 misses a true +0.40. Both review's prior and mine were the other way round.

    **Expect `cannot tell` below roughly 800 approaches per arm on a five-band table.** On identical
    arms with a 10 % probe, n = 800 certifies on every layout tried (10 of 10), while **n = 400 is
    near a coin flip across layouts** (5 of 10). An earlier version of this docstring said 400, from
    one two-band table: the optimistic case, and not the one a real donor produces. A role reading 400
    as the threshold would take a `cannot tell` there as evidence of a difference rather than of its
    own window.

    **Vary the layout, not the permutation seed.** Three readings of the n = 400 behaviour preceded
    this one -- 4 of 6, 6 of 6, 0 of 6 -- and all three were one table at six permutation seeds, which
    measures the permutation and not the thing. The one that landed near the answer was a lucky draw,
    not a confirmation of it (review's own correction, 2026-12-20).

    Returns, per arm and axis: `observed` (max |share difference|), `worst_cell` and `signed_diff`
    there, `null_p95` and `p_value` from the permutation, `n_arm`/`n_reference`, `min_attainable_p`,
    `probe_share`, `detects_probe`, and `state` -- one of `holds`, `fails`, `cannot tell`, **as a
    name, never a tri-state boolean** (a None here is read as False by `if not state`, collapsing
    three findings into two).

    **`null_p95` is NOT a detection floor.** It is the null's upper tail in observed-statistic units;
    a floor is in true-shift units, and at 40 donors x 29 approaches a true gap of +0.04 shows up as
    observed 0.026, so the two differ by about a third while reading near each other on that bed --
    the most dangerous way for two quantities to be wrong about each other. An earlier version of
    this function called p95 the detection floor outright.
    """
    rows = []
    rng = np.random.default_rng(seed)
    arms = [a for a in table.arm.unique() if a != reference]
    for axis in ("band", "block"):
        cells = sorted(table[axis].dropna().unique())
        for arm in arms:
            pair = table[table.arm.isin([arm, reference])]
            obs = _max_share_diff(pair, arm, reference, axis, cells, signed=True)
            null = np.array([_max_share_diff(_permute_within_donor(pair, rng), arm, reference,
                                             axis, cells) for _ in range(n_perm)])
            n_a = int((table.arm == arm).sum())
            n_r = int((table.arm == reference).sum())
            p = float((null >= obs["max_abs"]).mean())
            p95 = float(np.quantile(null, 1 - alpha)) if len(null) else np.nan
            # The smallest p this table CAN produce: even an observed value above every permuted one
            # scores 1/n_perm, and if the null's maximum is at or above the largest separation the
            # table can express, no observation clears alpha. Guard, not a floor.
            min_p = float((null >= float(np.max(null))).mean()) if len(null) else np.nan
            detects = _detects_probe(pair, arm, reference, axis, cells, probe_share,
                                     rng, n_perm, alpha) if probe_share else None
            state = (UNKNOWN if min(n_a, n_r) == 0 or not np.isfinite(p95)
                     else FAILS if p < alpha
                     else UNKNOWN if (np.isfinite(min_p) and min_p > alpha) or detects is False
                     else HOLDS)
            rows.append(dict(arm=arm, axis=axis, observed=obs["max_abs"], worst_cell=obs["cell"],
                             signed_diff=obs["signed"], null_p95=p95, p_value=p,
                             n_arm=n_a, n_reference=n_r, min_attainable_p=min_p,
                             probe_share=probe_share, detects_probe=detects, state=state))
    return pd.DataFrame(rows)


def _detects_probe(pair: pd.DataFrame, arm: str, reference: str, axis: str, cells,
                   probe: float, rng, n_perm: int, alpha: float) -> bool:
    """Would this table catch a shift of `probe` share, injected into it?

    Moves that share of the arm's approaches into the cell it is least present in -- INJECTED, not a
    scaling of what is there, because scaling shrinks the spread with it and cannot fail. The answer
    is a property of this call's sample, which is why it is computed here rather than quoted from a
    bed where it was once measured.
    """
    a = pair[pair.arm == arm]
    if len(a) == 0 or len(cells) < 2:
        return False
    k = int(round(probe * len(a)))
    if k < 1:
        return False
    counts = a[axis].value_counts().reindex(cells, fill_value=0)
    target = counts.idxmin()
    moved = pair.copy()
    # SPREAD the shift across donors, round robin. Taking the first k rows concentrates it in the
    # first donors, and a shift sitting in two donors of twenty is one the WITHIN-DONOR null can
    # reproduce -- so the probe called a difference undetectable that the test catches easily once
    # it is spread, understating power at good n. Found by the identical-arms control at 20x10
    # returning `cannot tell`; after the fix the probe flips to detectable at 40x10 (n=400) and stays
    # so, which is the control that says it is demanding rather than broken.
    elig = a[a[axis] != target]
    if len(elig) < k:
        return False
    pools = [list(ix) for _, ix in elig.groupby("donor", sort=False).groups.items()]
    take = []
    while len(take) < k and any(pools):
        for pool in pools:
            if pool and len(take) < k:
                take.append(pool.pop())
    if len(take) < k:
        return False
    moved.loc[take, axis] = target
    obs = _max_share_diff(moved, arm, reference, axis, cells)
    null = np.array([_max_share_diff(_permute_within_donor(moved, rng), arm, reference, axis, cells)
                     for _ in range(n_perm)])
    return bool(len(null) and float((null >= obs).mean()) < alpha)


def _max_share_diff(pair: pd.DataFrame, arm: str, reference: str, axis: str,
                    cells, signed: bool = False):
    s = placement_shares(pair, axis).pivot_table(index=axis, columns="arm", values="share",
                                                 fill_value=0.0).reindex(cells, fill_value=0.0)
    if arm not in s or reference not in s:
        return {"max_abs": np.nan, "cell": "", "signed": np.nan} if signed else np.nan
    d = s[arm] - s[reference]
    if not signed:
        return float(d.abs().max())
    c = d.abs().idxmax()
    return {"max_abs": float(d.abs().max()), "cell": str(c), "signed": float(d.loc[c])}


def _permute_within_donor(pair: pd.DataFrame, rng) -> pd.DataFrame:
    """Reassign arm labels within each donor, keeping each arm's count there. The null is 'the two
    arms put their lows in the same places for this person', which is the premise being tested."""
    out = pair.copy()
    lab = out.arm.to_numpy().copy()
    for _, idx in out.groupby("donor").indices.items():
        lab[idx] = rng.permutation(lab[idx])
    out["arm"] = lab
    return out


def from_traces(traces: Mapping[tuple, str | Path], tz=None,
                depth_edges=DEPTH_EDGES) -> pd.DataFrame:
    """`approach_table` straight from SimulateCommand traces. Keys are `(donor, arm)`.

    The local hour comes from the trace's `localClock` when it carries a single offset, so a donor is
    read on the offset that applied rather than on the host zone; with several offsets (a donor who
    moved) it falls back to `tz`, because picking one of them would be the error that flag exists to
    avoid.
    """
    import json
    series = {}
    for key, p in traces.items():
        t = json.loads(Path(p).read_text())
        c = pd.DataFrame(t["counter"])
        c["ts"] = pd.to_datetime(c["t"], format="ISO8601", utc=True)
        offs = (t.get("localClock") or {}).get("offsetsMinutes") or []
        local = (c.ts + pd.Timedelta(minutes=offs[0]) if len(offs) == 1
                 else c.ts.dt.tz_convert(tz or "UTC"))
        series[key] = pd.DataFrame({
            "bg": c["bg"].to_numpy(float),
            "t_min": (c.ts - c.ts.iloc[0]).dt.total_seconds().to_numpy() / 60.0,
            "hour": local.dt.hour.to_numpy(),
        })
    return approach_table(series, depth_edges)


def _band_label(b, edges) -> str:
    if not np.isfinite(b):
        return "(outside)"
    lo, hi = edges[int(b)], edges[int(b) + 1]
    left = "<" if lo == -np.inf else f"{int(lo)}-"
    right = "+" if hi == np.inf else f"{int(hi)}"
    return f"{left}{right}" if lo == -np.inf else f"{left}{right}"
