"""One setting per candidate: the shared scorer for stress and burden rows (GOALS.md, "One setting per candidate").

Every stress-case row and every burden comparison (central against no entries) goes through this module.

The rule
- **One setting.** A candidate's dial (insulin needs ×, Loop Adaptive's scale g, the needs rule's d) is placed once and used in
  every case and regime, because a person who stops announcing keeps the same algorithm.
- **The binding group sets it.** The setting is the largest dial value at which every guard group holds the guard. The group
  that fails first above it is reported as binding. If the guard fails at the dial's low end (a candidate whose lows don't
  fall with the dial), the largest passing setting is still found, with a warning.
- **The guard, per group.** In each group, the candidate's weighted mean t<70 is no higher than current Loop's on the same
  people in the same regime, and at most 5 % of them (by weight) are newly over 4 % t<70.
- **Guard groups,** `bind="goals"` (the default):
  - *central:* everyone with their own entries (regime `nat`);
  - *no entries:* everyone with no entries (regime `fa`);
  - *stress stop / partial / full:* the stress mix's three regime groups, each in its own regime.
  `bind="stress"` uses only the three stress groups. It is the rule frontier's C61–C73 rows were placed under, kept so they
  reproduce.
- **Stress mix.** People are sorted by announced share, the least-announcing first. The first 29 % of weight stop (`fa`, no
  entries), the next 19 % are partial (`t50`, entries thinned to half), and the rest are full (`nat`, own entries).
- **Current Loop** is the reference arm (`pure` by default) at ×1.00, in the same regime.

Rows at the setting
- Central, stress and no entries: weighted median and mean TIR, the change against current Loop, t<70, t<54 and newly over 4 %.
  The stress row adds each regime's guard columns and the stop group's t<54.
- **Burden condition:** the no-entry gain over current Loop minus the central gain, at the one setting. It is met when that
  difference is above 0 (GOALS: "non-announcers gain most").
- **Binding frequency:** on each resample, the group with the lowest own placement binds. The share of resamples each group
  binds is reported with its size (donors, weight share), as GOALS asks whenever a small group binds.
- **Placement checks** printed with every row: whether the setting fell outside a regime's replayed grid (GOALS 0a8c77a7),
  and each guard group's headroom to its dial top with the weight sitting near the 4 % bar (GOALS 0b9dc255).
- **Intervals:** 300 donor resamples, `numpy.random.default_rng(0)`, `integers(0, N, N)`. Weights travel with each drawn donor;
  regimes stay as assigned on the full cohort; the placement is redone on every resample.

Mechanics
- An arm's value at a dial setting is linear interpolation between its replayed dial points, extrapolated from the end
  segments. Placement bisects 40 times on a 601-point grid over the dial's range; the grid includes every replayed point, so
  interpolation on it is exact.
- Stats come in long form, one row per (alias, arm) with `tir`, `t70`, `t54`. Arm names are `{regime}_{tag}_{label}_calc`, e.g.
  `fa_adp_g080_calc` or `nat_pure_n100_calc`.

Columns beside TIR (`extra=`, `--extra`)
- Any further column in the stats -- the overnight block and wake-up share from `loopeval_analysis.overnight`,
  `mean`, `lbgi`, `hbgi` -- is reported at the placement, per case and per stress regime, as the weighted mean
  and median with current Loop's beside it. **Extras never place.** The dial is set by t<70 and the
  newly-over-4 % cap in every guard group, and a column that moved the setting would be a guard nobody
  authored; `--compare-metric` differences an extra at the placement the low-side guard chose.
- Report LBGI and HBGI as two axes, never summed into one BGRI scalar: a sum lets lows be traded for highs
  (`scoring.bg_risk`).

Usage
    python -m loopeval_analysis.one_setting --stats RUN/stats --weights rep_weights.csv --weight-col weight_cal_dev \\
        --announce announce.csv --arm Bv:n --arm Bzs20:n --compare Bzs20:Bv \\
        --extra night_tir --extra wake_in_range --extra lbgi
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd

REGS = ("fa", "t50", "nat")
_REG_OF = {"stop": "fa", "partial": "t50", "full": "nat"}
REG_NAME = {"fa": "stop", "t50": "partial", "nat": "full"}
METRICS = ("tir", "t70", "t54")
STRESS_CUTS = (0.29, 0.48)
N_RESAMPLES = 300
# Replay's median |dt<70| between the cycle-counted grid the harness scores on today and the uniform
# 5-min CGM-cadence grid GOALS has ruled for (2026-12-15). Bed.checks uses it to bound how much the
# newly-over-4 gate -- the one column that is a threshold on an absolute level, not a delta -- could
# move when the convention changes.
GATE_EPS = 0.0274


@dataclass(frozen=True)
class Dial:
    """One arm's dial: replayed points per regime, and the range placement searches."""
    tag: str
    points: dict          # regime -> (values, labels)
    lo: float
    hi: float

    def values(self, reg):
        return np.asarray(self.points[reg][0], float)

    def placement(self, reg, x):
        """The THREE states a placement can be in, named: ``"unplaced"``, ``"outside"``, ``"inside"``.

        A placement has three states and only two were ever spelled. ``place()`` returns NaN when the
        guard admits no setting at all, and ``inside()`` is False for that as well as for a genuine
        off-grid placement -- so every caller that tested the boolean collapsed "rejected at every
        setting" into "placed outside the replayed grid", which are opposite findings. Four call sites
        did, in four separate spellings of ``np.isfinite``.

        Returning the state by name means a caller cannot collapse them without writing the word
        "unplaced", instead of having to remember at each new site (review, 2026-12-16).
        """
        if not np.isfinite(x):
            return "unplaced"
        v = self.values(reg)
        return "inside" if v[0] - 1e-9 <= x <= v[-1] + 1e-9 else "outside"

    def inside(self, reg, x):
        """True only for a placement ON the replayed grid. **An unplaced arm is False here too** --
        if that distinction matters to the caller, and it usually does, use :meth:`placement`."""
        return self.placement(reg, x) == "inside"


def _same(values, labels):
    return {r: (list(values), list(labels)) for r in REGS}


def needs_dial(tag, three=False):
    """Insulin-needs ×0.90–1.10 (or ×0.95–1.05 with three=True), placed in ×0.70–1.30."""
    v, l = ([.95, 1.00, 1.05], ["n095", "n100", "n105"]) if three else \
        ([.90, .95, 1.00, 1.05, 1.10], ["n090", "n095", "n100", "n105", "n110"])
    return Dial(tag, _same(v, l), .70, 1.30)


def adaptive_dial(tag="adp"):
    """Loop Adaptive's scale g, with E77's per-regime grids, placed in g 0.40–1.60."""
    return Dial(tag, {"nat": ([.8, .9, 1., 1.1, 1.2], ["g080", "g090", "g100", "g110", "g120"]),
                      "t50": ([.7, .8, .9, 1., 1.1, 1.2], ["g070", "g080", "g090", "g100", "g110", "g120"]),
                      "fa": ([.6, .7, .8, .9], ["g060", "g070", "g080", "g090"])}, .40, 1.60)


def needs_rule_dial(tag="nrB"):
    """The E68c needs rule's offset d −0.12 … +0.02, placed in −0.30 … +0.10."""
    return Dial(tag, _same([-.12, -.09, -.06, -.03, 0., .02], ["dm12", "dm09", "dm06", "dm03", "dp00", "dp02"]), -.30, .10)


KINDS = {"n": needs_dial, "n3": lambda t: needs_dial(t, three=True), "g": adaptive_dial, "d": needs_rule_dial}


def read_stats(paths):
    """Long-form stats from stats dirs of per-replay JSON (alias, arm, tir, t70, t54) and/or pickled DataFrames.
    The first occurrence of an (alias, arm) pair wins."""
    frames = []
    for p in paths:
        if os.path.isdir(p):
            frames.append(pd.DataFrame([json.load(open(f)) for f in sorted(glob.glob(f"{p}/*.json"))]))
        else:
            frames.append(pd.read_pickle(p))
    return pd.concat(frames, ignore_index=True).drop_duplicates(["alias", "arm"])


def wmed(v, w):
    """Weighted median: the lowest value whose cumulative weight reaches half."""
    k = np.isfinite(v)
    v, w = v[k], w[k]
    if not len(v):
        return np.nan
    o = np.argsort(v)
    c = np.cumsum(w[o])
    return v[o][np.searchsorted(c, c[-1] / 2)]


class Bed:
    """A scored cohort: the people with every needed replay, their weights and their stress regimes."""

    def __init__(self, stats, weights, announce, dials, current="pure", current_label="n100", cuts=STRESS_CUTS,
                 extra=()):
        # Kept so announce_sensitivity() can rebuild this bed on a subset of donors. Stored rather than
        # re-read: the sub-bed must differ from this one in the donor list and in NOTHING else.
        self._ctor = dict(stats=stats, weights=weights, announce=announce, dials=list(dials),
                          current=current, current_label=current_label, cuts=cuts, extra=tuple(extra))
        self.dials = {d.tag: d for d in dials}
        self.current = current
        # `extra` metrics are REPORTED at the placement, never used to place: the guard is t<70 and the
        # newly-over-4 % cap (GOALS), and an overnight or risk column that moved a setting would be a
        # second guard nobody authored. A name that is not in the stats raises rather than being dropped,
        # because a silently missing column prints a complete-looking block with one row absent.
        missing_extra = [m for m in extra if m not in stats.columns]
        if missing_extra:
            raise KeyError(f"extra metrics not in the stats: {missing_extra}; present: "
                           f"{sorted(set(stats.columns) - {'alias', 'arm'})}")
        self.extra = tuple(extra)
        cols = METRICS + self.extra
        T = {m: stats.pivot_table(index="alias", columns="arm", values=m, aggfunc="first").astype(float) for m in cols}
        T = {m: T[m].reindex(index=T["tir"].index, columns=T["tir"].columns) for m in cols}
        need = [f"{r}_{d.tag}_{l}_calc" for d in dials for r in REGS for l in d.points[r][1]] + \
               [f"{r}_{current}_{current_label}_calc" for r in REGS]
        missing = [c for c in need if c not in T["tir"]]
        if missing:
            raise KeyError(f"no replays for {missing[:5]}{' …' if len(missing) > 5 else ''}")
        ok = T["tir"][need].notna().all(axis=1)
        # Count what LEAVES, and for which of the three distinct reasons, instead of only what
        # survives. This filter used to bundle "no stats for some arm", "absent from the weights
        # index" and "weighted zero" into one comprehension, dropping each silently -- so a bed
        # printed an exact-looking N while 27 of broad's 1,055 scored donors (2.6 %, 1,296 replays
        # computed and discarded) and 10 of rep's 155 went unmentioned. `N` makes the total visible,
        # which is exactly what made it read as precise rather than lossy. The absence of a donor
        # from the weights file should be a decision, not a side effect of a join, so it is now
        # reported and the caller can tell the three cases apart (review, 2026-12-16).
        scored = list(ok[ok].index)
        self.dropped_no_stats = sorted(set(ok.index) - set(scored))
        self.dropped_no_weight = sorted(a for a in scored if a not in weights.index)
        self.dropped_zero_weight = sorted(a for a in scored
                                          if a in weights.index and not weights[a] > 0)
        self.aliases = sorted(a for a in scored if a in weights.index and weights[a] > 0)
        self.N = N = len(self.aliases)
        self.w = weights.reindex(self.aliases).to_numpy(float)
        self.T = {m: T[m].loc[self.aliases] for m in cols}
        an = announce.reindex(self.aliases)
        # An announce table that does not cover this bed partitions it by ALIAS SORT ORDER, silently.
        # `fillna(an.median())` leaves NaN when every value is NaN, and np.argsort of an all-NaN array
        # returns the input order, so every stress group is built from whatever order the aliases came
        # in -- and `rows()` then prints plausible group sizes and binding shares for groups that mean
        # nothing. Found 2026-12-19 by handing the broad bed (1,055 donors) rep_v33's announce file
        # (155 donors): coverage 0.0 %, and the output was a clean table naming `stress partial` as the
        # binding group on 72 % of resamples. Nothing in it was a result.
        # Measured by WEIGHT, not by donor count: the partition is cut on cumulative weight, so a few
        # heavy donors missing matters more than many light ones. (Review, via project: a count-based
        # threshold also lets PARTIAL miscoverage through -- 9 % missing concentrated at one end of the
        # announcing distribution passes a 10 % gate and still misgroups those donors, because
        # `fillna(median)` places every one of them at the median and the cut then falls among them.)
        na = an.isna().to_numpy()
        miss_w = float(self.w[na].sum() / self.w.sum()) if na.any() else 0.0
        # 0.25, not 0.10: a threshold cannot be the primary instrument here, because the harmful cases
        # sit either side of every value it could take -- 4.80 % of a binding group's weight did damage,
        # 2.75 % did not, 10.8 % flipped a binding group. A line between them is fitted to two
        # observations. Worse, **passing a tuned threshold reads as "covered"**. So the threshold's job is
        # only the catastrophic case -- all-NaN or the wrong bed entirely, which produce fiction rather
        # than distortion -- and `sensitivity()` below is the check that can actually fail. (Project's
        # design, docs/handoffs/2026-12-19-project-announce-coverage-decision.md.)
        if miss_w > 0.25:
            raise KeyError(
                f"announce shares cover only {100*(1-miss_w):.1f} % of this bed's weight "
                f"({int(na.sum())} of {N} donors missing). The stress partition would be built on alias "
                f"sort order, not on announcing, and every group size and binding share would be "
                f"fiction. Pass the announce table for THIS bed."
            )
        an = an.fillna(an.median()).to_numpy()
        # Below the threshold the filled donors are still placed at the median, so they land wherever the
        # cut falls among equal values. **Not "arbitrary" -- that was the reassuring word, and it is
        # wrong.** The sort is ascending and the bands run fa -> t50 -> nat by cumulative weight, so a
        # tied block at the median DISPLACES the donors around it in a fixed direction, and the direction
        # is set by where the missing donors' TRUE shares sat relative to the median -- which is exactly
        # the thing that is missing. Measured both ways on a 60-donor synthetic bed (2026-12-19):
        # dropping the lowest-announce block moved 17 other donors toward `fa` and 0 toward `nat`;
        # dropping the highest-announce block moved 3 toward `nat` and 0 toward `fa`. So it is systematic
        # with an unobservable sign and a magnitude equal to the block's weight -- which is why adaptive's
        # bed FLIPPED a binding group rather than jittering around one. Review read the direction as
        # always toward `nat`; it is not fixed. Recorded per group so a row can say how much of each
        # stress group it is, instead of the reader having to assume none of it.
        self.announce_missing_w = miss_w
        self.announce_filled = na
        o = np.argsort(an, kind="stable")
        cw = np.cumsum(self.w[o]) / self.w.sum()
        reg = np.full(N, "nat", dtype=object)
        reg[o[cw <= cuts[0]]] = "fa"
        reg[o[(cw > cuts[0]) & (cw <= cuts[1])]] = "t50"
        self.regime = reg
        self.announce_filled_by_group = {
            REG_NAME[r]: (float(self.w[(reg == r) & na].sum() / max(self.w[reg == r].sum(), 1e-12))
                          if (reg == r).any() else 0.0)
            for r in REGS
        }
        self.cur = {r: {m: self.col(f"{r}_{current}_{current_label}", m) for m in cols} for r in REGS}
        self._grid = {}
        self.extra_resolution = self._resolution()
        self.extra_flat = self._flat_share()
        self.extra_flat_by_regime = self._flat_share(by_regime=True)

    # Denominator column per extra metric: a percentage over days cannot resolve what a percentage over
    # 5-minute samples can. `wake_*` are per-DAY shares, so their step is 100/wake_days (2.4 to 5.0
    # points on 20 to 42 days); everything else is a share of kept samples, step 100/n.
    # `night_*` are shares of NIGHT samples, not of the whole window, so their step is 100/night_n --
    # found by printing the table and noticing night_tir's resolution read 0.014, the whole-window
    # figure, when the night block is about a third of the window. Exactly the error this map exists to
    # prevent, in the map itself: a denominator of the right type and roughly the right size, for a
    # different population (AGENTS check 1).
    _DENOM = {"wake_in_range": "wake_days", "wake_below70": "wake_days",
              "wake_above180": "wake_days", "wake_days": "wake_days",
              "night_tir": "night_n", "night_t70": "night_n", "night_t54": "night_n",
              "night_above180": "night_n"}

    def _resolution(self):
        """Per extra column, the weighted-median size of ONE step of that column's own denominator.

        Loopeval-adaptive's lesson 42, implemented here so there is one version rather than two: guard
        each column against *its own* resolution, and treat `flat` as a category rather than a zero. The
        failure both of us hit is the same -- a placed delta of `+0.00` read as "no effect" when the
        measure had no resolution to show one. On rep_v33 `wake_below70` printed
        `median 0.000 vs 0.000 (+0.000)` for every arm, which is not a null result, it is an absent one.

        Returns NaN for a column whose denominator is not present, rather than guessing a denominator:
        a wrong resolution floor is worse than none, because it licenses exactly the reading it should
        block. Mean glucose and the risk indices are not percentages and get NaN by design -- a step
        guard does not apply to them, which is why this is reported and not enforced.
        """
        out = {}
        for m in self.extra:
            if m in ("mean", "lbgi", "hbgi"):
                out[m] = float("nan")
                continue
            dcol = self._DENOM.get(m, "n")
            # Read the denominator from the stats frame, not from `self.T`: `self.T` only pivots
            # METRICS + extra, so requiring the denominator there would silently return NaN for every
            # column whose denominator the caller did not also list as an extra -- which is the normal
            # case (`wake_days` is a denominator, not a metric; listing it as one was E97's own error).
            st = self._ctor["stats"]
            if dcol not in st.columns:
                out[m] = float("nan")
                continue
            d = st.groupby("alias")[dcol].median().reindex(self.aliases).to_numpy(float)
            d = np.where(d > 0, d, np.nan)
            step = 100.0 / d
            ok = np.isfinite(step)
            out[m] = float(wmed(step[ok], self.w[ok])) if ok.any() else float("nan")
        return out

    def dial_inert(self, tag, metric="tir"):
        """Per dial point, the weighted share of donors the dial does not move AT ALL at that point.

        **The defect this exists to catch**: Loop Adaptive scales each donor by `clip(g·m_i, 0.5, 1.6)`,
        so at a low `g` the floor binds and the dial stops existing for the donors it binds for. At the
        placed g 0.697, **18.07 % of rep_v33's weight was frozen**; at g 0.60, 39.79 %; and at the top of
        the search range, 33.43 % by the ceiling. The guard searched a region where a growing share of the
        bed cannot respond, so a setting can be found there partly **because the donors who would have
        objected stopped moving** (loopeval-adaptive's framing, which is the right one: it is a defect in
        the placement, not a fact about who gets clipped). The existing "inside the replayed grid" check
        is silent about this -- a point can be inside the grid and inert for a third of the bed.

        This reports it **without knowing anything about any clip**, which is what makes it general: a
        donor the dial does not move has a metric *identical* between adjacent dial points, and identical
        in floating point is a strong signal -- two genuinely different insulin profiles do not produce
        bit-equal TIR. So no mechanism needs to declare itself, and an arm that goes inert for a reason
        nobody anticipated is caught by the same test.

        **It is a LOWER BOUND on the inert share, and the known-answer test is what showed that** --
        I had expected it to equal the clipped share and it does not. A donor reads frozen only if the
        *neighbouring* dial point is clipped too, so one clipped at g080 but not at g090 has a different
        `tdd` at the two points and is invisible here. Against the clip identified independently from the
        generator inputs, on rep_v33 `nat`: expected 6.98 % at g080, **reported 4.58 %**; expected 4.88 %
        at g120, reported 2.68 % -- about two thirds of it, and the edge of the clip is the part it
        misses. (At g100 the two agree exactly at 2.62 %, because there the clipped donors are clipped at
        their neighbours as well.) So a large number here is strong evidence of inertness and a small one
        is not evidence against it. The strength is that it needs no mechanism to declare itself; the
        price is the boundary. Where a mechanism's own parameters are known, compute the share from those
        instead and use this as the cross-check.

        Returns {label: weighted share frozen}, per regime, over donors with both points present.
        Reported rather than enforced: the right refusal threshold is a question for Pete (it sets how
        much of the bed must be able to object), and a threshold invented here would read as settled.
        """
        out = {}
        d = self.dials[tag]
        for r in REGS:
            labs = list(d.points[r][1])
            cs = [f"{r}_{tag}_{l}_calc" for l in labs]
            if len(cs) < 2 or metric not in self.T:
                continue
            V = self.T[metric][cs].to_numpy(float)
            for i, lab in enumerate(labs):
                nb = [j for j in (i - 1, i + 1) if 0 <= j < len(labs)]
                ok = ~np.isnan(V[:, i])
                froz = np.zeros(self.N, bool)
                for j in nb:
                    both = ok & ~np.isnan(V[:, j])
                    froz |= both & (np.abs(V[:, i] - V[:, j]) <= 1e-9)
                if ok.any():
                    out[f"{r}_{lab}"] = float(np.average(froz[ok], weights=self.w[ok]))
        return out

    def _flat_share(self, by_regime=False):
        """Per extra column, the weighted share of donors whose value does not move across the dial.

        A column flat in the dial cannot be read at a placement as that column's response: there is
        nothing between the grid points to interpolate, so the value reported is the pinned one and a
        difference between two arms is a difference of pins. On the broad bed `wake_below70` is flat for
        86 % of donor weight and `wake_in_range` for 39 %, against 0.0 % for TIR and 0.1 % for night TIR
        -- a share of 27 wake days cannot resolve what a share of 8,000 samples can, and the two were
        being reported side by side as equals (E90, after loopeval-adaptive found the same column pinned
        across their own bed's dial).

        This reports rather than refuses: the weighted ARM-TO-ARM difference can still be sound, because
        each arm is placed at its own one setting rather than interpolated to the other's t<70, so
        flatness makes an extra robust to placement rather than wrong. What it rules out is a per-person
        claim, and a `flat` column being quoted as a number.

        **"Does not move" is ONE STEP of the column's own denominator, not exact equality** -- adaptive's
        divergence 1 against lesson 42, reproduced here before it was changed. An exact test
        (`max - min <= 1e-9`) is defeated by a single grid point moving a single step: two beds differing
        only in `wake_in_range` at x = 1.05 printed the **identical** line `+0.500`, one marked
        `NOT A NUMBER` on 6 of 6 lines and the other marked on 0 of 6, while the delta in both was
        entirely a difference of pins. A column taking two values one step apart has no more interpolable
        content than a pinned one. This also makes both halves of the guard use one notion of "one step"
        rather than two.

        With `by_regime`, returns {(dial, regime, column): share} instead of the bed-level maximum, so a
        row can be stamped with the share earned on **its own** population -- adaptive's divergence 2. The
        max is right for a bed-level summary and wrong once attached to a specific group's row: a column
        pinned in `fa` only, and sweeping 40 points in `nat`, was labelled "not a number" on the all-`nat`
        central row. A marker that fires on well-resolved responsive columns is one readers learn to skip,
        which is how the old `announce share missing (median used)` line stopped working.
        """
        out, per = {}, {}
        for m in self.extra:
            res = self.extra_resolution.get(m, float("nan"))
            tol = float(res) if np.isfinite(res) else 1e-9
            share = []
            for d in self.dials.values():
                for r in REGS:
                    cs = [f"{r}_{d.tag}_{l}_calc" for l in d.points[r][1]]
                    if len(cs) < 3:
                        continue
                    V = self.T[m][cs].to_numpy(float)
                    ok = ~np.isnan(V).any(axis=1)
                    if not ok.any():
                        continue
                    flat = np.zeros(self.N, bool)
                    flat[ok] = (V[ok].max(axis=1) - V[ok].min(axis=1)) <= tol
                    v = float(np.average(flat[ok], weights=self.w[ok]))
                    share.append(v)
                    per[(d.tag, r, m)] = v
            if share:
                out[m] = max(share)        # the worst dial/regime, not the average (rule 8)
        return per if by_regime else out

    def col(self, arm, m):
        return self.T[m][arm + "_calc"].to_numpy()

    # case = per-donor regime: everyone in one regime (central, no entries) or the stress mix
    def case(self, name):
        if name == "central":
            return np.full(self.N, "nat", dtype=object)
        if name in ("none", "no entries"):
            return np.full(self.N, "fa", dtype=object)
        if name == "stress":
            return self.regime
        raise ValueError(name)

    def groups(self, bind="goals"):
        """Guard groups as (name, regime, mask over donors)."""
        one = np.ones(self.N, bool)
        stress = [(f"stress {REG_NAME[r]}", r, self.regime == r) for r in REGS]
        if bind == "stress":
            return stress
        if bind == "goals":
            return [("central", "nat", one), ("no entries", "fa", one)] + stress
        raise ValueError(bind)

    def _at(self, dial, reg, x, m):
        V, L = dial.points[reg]
        V = np.asarray(V, float)
        i = int(np.clip(np.searchsorted(V, x) - 1, 0, len(V) - 2))
        f = (x - V[i]) / (V[i + 1] - V[i])
        return (1 - f) * self.col(f"{reg}_{dial.tag}_{L[i]}", m) + f * self.col(f"{reg}_{dial.tag}_{L[i + 1]}", m)

    def value(self, tag, reg, m, x):
        """Every donor's metric m for arm tag in regime reg at dial setting x (exact on the 601-point grid)."""
        key = (tag, reg, m)
        if key not in self._grid:
            d = self.dials[tag]
            X = np.linspace(d.lo, d.hi, 601)
            self._grid[key] = (X, np.array([self._at(d, reg, x_, m) for x_ in X]))
        X, A = self._grid[key]
        j = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2)
        f = (x - X[j]) / (X[j + 1] - X[j])
        return (1 - f) * A[j] + f * A[j + 1]

    def drop_summary(self):
        """One line naming every donor the bed dropped and why -- print it beside N.

        A bed that reports only its survivors invites the reader to take N for the population. Each
        reason is separate because they mean different things: no stats is a run problem, absent from
        the weights file is a bed-definition problem (and may be unintended), and a zero weight is a
        deliberate exclusion.
        """
        parts = []
        for lab, al in (("no stats for some arm", self.dropped_no_stats),
                        ("ABSENT from the weights file", self.dropped_no_weight),
                        ("weighted zero", self.dropped_zero_weight)):
            if al:
                shown = ", ".join(al[:8]) + (" …" if len(al) > 8 else "")
                parts.append(f"{len(al)} {lab} ({shown})")
        if not parts:
            return f"{self.N} donors scored, none dropped"
        return (f"{self.N} donors scored; dropped " + "; ".join(parts)
                + ". An absence from the weights file should be a decision, not a side effect of a join.")

    def in_case(self, tag, case, m, x):
        """Per-donor metric with each donor in its case regime; tag None = current Loop."""
        regs = self.case(case)
        out = np.zeros(self.N)
        for r in REGS:
            k = regs == r
            if k.any():
                out[k] = (self.cur[r][m] if tag is None else self.value(tag, r, m, x))[k]
        return out

    # placement
    def _passes(self, tag, x, groups, idx, newly4=True):
        ww = self.w[idx]
        for _, r, mask in groups:
            k = mask[idx]
            if not k.any():
                continue
            v = self.value(tag, r, "t70", x)[idx][k]
            c = self.cur[r]["t70"][idx][k]
            if np.average(v, weights=ww[k]) > np.average(c, weights=ww[k]) + 1e-12:
                return False
            if newly4 and 100 * np.average(((v > 4) & (c <= 4)).astype(float), weights=ww[k]) > 5:
                return False
        return True

    def place(self, tag, bind="goals", idx=None, newly4=True, groups=None):
        """Largest setting at which every guard group passes; NaN if none in range does."""
        if tag is None:
            return 1.0
        d = self.dials[tag]
        idx = np.arange(self.N) if idx is None else idx
        groups = self.groups(bind) if groups is None else groups
        ok = lambda x: self._passes(tag, x, groups, idx, newly4)
        a, c = d.lo, d.hi
        if not ok(a):
            # The guard fails at the low end. For a candidate whose lows don't fall with the dial (e.g. a part that doesn't
            # scale with it), it can still pass higher up: take the largest passing grid point and bisect above it.
            X = np.linspace(d.lo, d.hi, 601)
            top = next((x for x in X[::-1] if ok(x)), None)
            if top is None:
                return np.nan
            if idx is None or len(idx) == self.N:
                warnings.warn(f"{tag}: guard fails at the dial's low end ({d.lo}) but passes at {top:.3f}; the guard is not "
                              "monotone in the dial, so the placement is the largest passing setting on the grid")
            a = top
            c = X[min(np.searchsorted(X, top) + 1, len(X) - 1)]
            if c <= a or ok(c):
                return a
        if ok(c):
            return c
        for _ in range(40):
            mid = (a + c) / 2
            a, c = (mid, c) if ok(mid) else (a, mid)
        return a

    def announce_sensitivity(self, tag, bind="goals"):
        """Does the announce fill change the answer? Re-place with the uncovered donors dropped.

        A threshold proxies for the question; this asks it. Donors with no announce share are placed at
        the median, so the stress cut falls among equal values and their group is arbitrary -- but
        whether that *matters* depends on whether moving them changes the setting or the binding group,
        which only a second placement can say. Adaptive did this by hand on their generator bed and it
        is what found a binding group flipping from `stress partial` to `no entries` (0.872 -> 0.944);
        mechanising it costs one extra placement.

        Returns ``None`` when coverage is complete. Otherwise the two settings, the two binding groups
        and ``changed``, which is True when the binding group moved -- the case `rows()` raises on.

        **What it isolates, stated because it is not the fill alone (adaptive's caveat):** dropping the
        uncovered donors changes the *sample* as well as the fill, so this compares "the whole bed with
        some announce shares guessed" against "only donors with a measured announce share". That is
        sufficient for a guard whose job is to say *this result depends on the fill*, and it is not a
        decomposition of the fill's own effect.
        """
        if not self.announce_filled.any():
            return None
        keep = [a for a, f in zip(self.aliases, self.announce_filled) if not f]
        c = dict(self._ctor)
        c["stats"] = c["stats"][c["stats"].alias.isin(keep)]
        c["weights"] = c["weights"][c["weights"].index.isin(keep)]
        sub = Bed(c.pop("stats"), c.pop("weights"), c.pop("announce"), c.pop("dials"), **c)
        b0, x0 = self.binding(tag, bind)[0], self.place(tag, bind)
        b1, x1 = sub.binding(tag, bind)[0], sub.place(tag, bind)
        return {"x_all": x0, "x_measured_only": x1, "dx": x1 - x0,
                "binding_all": b0, "binding_measured_only": b1, "changed": b0 != b1,
                "missing_w": self.announce_missing_w, "n_dropped": int(self.announce_filled.sum())}

    def binding(self, tag, bind="goals"):
        """Each guard group's own placement; the lowest binds."""
        xs = {g[0]: self.place(tag, groups=[g]) for g in self.groups(bind)}
        return min(xs, key=lambda k: xs[k] if np.isfinite(xs[k]) else -np.inf), xs

    def checks(self, tag, bind="goals", x=None, xs=None, bnd=None):
        """The two placement checks every published row carries.

        **Extrapolation** (GOALS 0a8c77a7): the one setting may land outside a regime's replayed
        grid, because placement searches [lo, hi] and the guard is read by interpolation. More than
        about half a grid step outside a regime carrying over a third of the bed's weight means the
        point has to be measured before the row is published, not inferred.

        **The newly-over-4 gate** (GOALS 0b9dc255): `_passes` applies `(v > 4) & (c <= 4)`, a
        threshold on an absolute per-person t<70 on both arms, so unlike every other column it is
        not common-mode in the scoring convention — a donor near 4 % can sit on either side of the
        bar under cycle-counted and uniform-grid scoring, and the gate sets the published setting.
        The exposure concentrates near the top of a dial, where near-bar donors do. The binding
        group is by definition the one with the LOWEST own placement, hence structurally the
        furthest from its dial top, so the convention can only reach a published setting when every
        group sits near its top at once: clear by construction rather than by luck.
        """
        d, groups = self.dials[tag], self.groups(bind)
        if x is None:
            x = self.place(tag, bind)
        if xs is None or bnd is None:
            bnd, xs = self.binding(tag, bind)
        reg_w = {r: self.w[self.regime == r].sum() / self.w.sum() for r in REGS}
        # `placed` is carried in the DATA, not only in the rendered strings. `inside()` is False
        # both for a genuine off-grid placement and for NaN, so every consumer that tests it was
        # unable to tell "rejected at every setting" from "placed outside the replayed grid" --
        # two opposite findings. The renderings were fixed first (format_rows, format_checks,
        # Bed.compare); this is the same defect one level down, where a programmatic reader lives.
        placed = all(d.placement(r, x) != "unplaced" for r in REGS)
        extrap = []
        for r in REGS:
            # A NaN placement is not extrapolated: there is no placement to be outside the grid.
            # Reporting it here as an extrapolation with NaN steps is what made an arm rejected by
            # 60-76 % read as a coverage caveat.
            if d.placement(r, x) == "outside":
                v = d.values(r)
                off = (v[0] - x) if x < v[0] else (x - v[-1])
                extrap.append(dict(regime=REG_NAME[r], weight=reg_w[r], steps=off / float(v[1] - v[0])))
        gate = []
        for name, r, mask in groups:
            v, xg = d.values(r), xs[name]
            w = self.w[mask]
            if not np.isfinite(xg) or not mask.any() or w.sum() <= 0:
                continue
            # The gate's t<70 is read at xg CLAMPED into the dial. value() extrapolates
            # linearly outside it (the segment index is clipped, the interpolation
            # fraction is not), and an extrapolated t<70 compared against the 4 % bar
            # would manufacture the very level the gate tests. Clamping is the honest
            # choice, but it means an out-of-dial group's near-bar and newly-over-4
            # numbers are read AT THE DIAL EDGE, not at its placement -- so the row
            # says `at edge` and the reader does not take them for the placement's own.
            xc = min(max(xg, float(v[0])), float(v[-1]))
            vt = self.value(tag, r, "t70", xc)[mask]
            ct = self.cur[r]["t70"][mask]
            near = (np.abs(vt - 4) <= GATE_EPS) | (np.abs(ct - 4) <= GATE_EPS)
            gate.append(dict(group=name, x=float(xg), steps_below_top=float((v[-1] - xg) / (v[1] - v[0])),
                             near_bar=float(100 * w[near].sum() / w.sum()), binding=name == bnd,
                             at_edge=bool(xc != xg),
                             newly4=float(100 * w[(vt > 4) & (ct <= 4)].sum() / w.sum())))
        hot = [g for g in gate if g["steps_below_top"] <= 0.5 and g["near_bar"] > 1.0]
        # For an UNPLACED arm every guard group is skipped, so `groups` is empty and the fields
        # derived from it would each render an absence as a clean value: `gate_at_risk` any([]) ->
        # False, `measure_point` sum([]) > 1/3 -> False, `near_top` []. A consumer reading
        # `gate_at_risk` alone would get "no risk" for an arm rejected at every setting. `placed`
        # makes that possible to detect; None makes it hard to get wrong, which is the difference
        # review asked for (2026-12-16). Not "no risk" -- no answer.
        return dict(placed=placed, extrapolated=extrap, groups=gate, near_top=[g["group"] for g in hot] if placed else None,
                    measure_point=(sum(e["weight"] for e in extrap if e["steps"] > 0.5) > 1 / 3) if placed else None,
                    gate_at_risk=any(g["binding"] for g in hot) if placed else None)

    # rows
    def rows(self, tag, bind="goals", n=N_RESAMPLES):
        """Central, stress and no-entry rows and the burden condition for one arm at its one setting."""
        x = self.place(tag, bind)
        # Does the announce fill change the answer? A threshold proxies for the question; this asks it.
        # Raising when the BINDING GROUP moves, because that is the case where the fill decided which
        # group sets the setting -- the failure adaptive found by hand on their generator bed.
        sens = self.announce_sensitivity(tag, bind)
        if sens and sens["changed"]:
            raise KeyError(
                f"the announce fill decides the binding group for `{tag}`: with all {self.N} donors it "
                f"is `{sens['binding_all']}` at {sens['x_all']:.4f}; dropping the "
                f"{sens['n_dropped']} donors with no announce share ({100*sens['missing_w']:.1f} % of "
                f"weight) it is `{sens['binding_measured_only']}` at {sens['x_measured_only']:.4f}. "
                f"The stress partition, not just the group sizes, depends on guessed values. Pass the "
                f"announce table for THIS bed."
            )
        bnd, xs = self.binding(tag, bind)
        rng = np.random.default_rng(0)
        draws = [rng.integers(0, self.N, self.N) for _ in range(n)]
        xb = [self.place(tag, bind, idx=i) for i in draws]
        w = self.w
        groups = self.groups(bind)
        hits = {g[0]: 0 for g in groups}
        for i in draws:                      # which group binds on each resample: the lowest own placement
            gx = {g[0]: self.place(tag, idx=i, groups=[g]) for g in groups}
            hits[min(gx, key=lambda k: gx[k] if np.isfinite(gx[k]) else -np.inf)] += 1
        sizes = {g[0]: (int(g[2].sum()), float(w[g[2]].sum() / w.sum())) for g in groups}
        out = {"tag": tag, "x": x, "bind": bind, "binding": bnd, "group_x": xs,
               # WHICH ARM THE GUARD IS BOUND TO. Every placement here is made where weighted t<70 holds
               # at or below *this arm's*, so it is the hinge of every number below -- and constructing a
               # Bed with the wrong `current` re-binds it silently, with no error and no warning. That
               # failure returned a confident sign flip (qB240 - B: -0.63 [-0.84, -0.42] against a
               # published +0.05 [-0.24, +0.38]) and its only tell was the placement multiplier. So the
               # printed block says it, rather than leaving it to whoever built the Bed to remember.
               "guard_arm": self.current,
               # Announce miscoverage below the raise threshold: these donors sit at the median, so the
               # stress cut falls among equal values and their group is arbitrary. Reported so a row can
               # say so rather than leaving the reader to assume full coverage.
               "announce_missing_w": self.announce_missing_w,
               "announce_filled_by_group": self.announce_filled_by_group,
               "announce_sensitivity": sens,
               "extra_resolution": self.extra_resolution,
               "binding_freq": {k: v / len(draws) for k, v in hits.items()}, "group_size": sizes,
               # `inside` is False for a NaN placement as well as an off-grid one; `placed`
               # separates them for any consumer reading the dict rather than the printed block.
               "placed": all(self.dials[tag].placement(r, x) != "unplaced" for r in REGS),
               "inside": all(self.dials[tag].inside(r, x) for r in REGS), "cases": {},
               "checks": self.checks(tag, bind, x=x, xs=xs, bnd=bnd)}
        gain = {}
        for case in ("central", "stress", "no entries"):
            v = {m: self.in_case(tag, case, m, x) for m in METRICS + self.extra}
            c = {m: self.in_case(None, case, m, 1.0) for m in METRICS + self.extra}
            dmed = wmed(v["tir"], w) - wmed(c["tir"], w)
            dmean = np.average(v["tir"] - c["tir"], weights=w)
            bm, bd = [], []
            for i, xi in zip(draws, xb):
                vt = self.in_case(tag, case, "tir", xi)[i]
                ct = c["tir"][i]
                bm.append(wmed(vt, w[i]) - wmed(ct, w[i]))
                bd.append(np.average(vt - ct, weights=w[i]))
            gain[case] = (np.array(bm), np.array(bd), dmed, dmean)
            row = dict(median=wmed(v["tir"], w), cur_median=wmed(c["tir"], w), d_median=dmed, d_median_ci=_ci(bm),
                       mean=np.average(v["tir"], weights=w), d_mean=dmean, d_mean_ci=_ci(bd),
                       t70=np.average(v["t70"], weights=w), cur_t70=np.average(c["t70"], weights=w),
                       t54=np.average(v["t54"], weights=w), cur_t54=np.average(c["t54"], weights=w),
                       newly4=100 * np.average(((v["t70"] > 4) & (c["t70"] <= 4)).astype(float), weights=w))
            # Extras at the same placement, each as the weighted mean AND the weighted median, with
            # current Loop's beside it. No interval: these are read for direction and size next to the
            # TIR row that carries the comparison, and an interval here would invite ranking on them.
            if self.extra:
                row["extra"] = {m: dict(mean=np.average(v[m], weights=w), cur_mean=np.average(c[m], weights=w),
                                        median=wmed(v[m], w), cur_median=wmed(c[m], w))
                                for m in self.extra}
            if case == "stress":
                row["regimes"] = {}
                for r in REGS:
                    k = self.regime == r
                    row["regimes"][REG_NAME[r]] = dict(
                        weight=w[k].sum() / w.sum(), median=wmed(v["tir"][k], w[k]), cur_median=wmed(c["tir"][k], w[k]),
                        t70=np.average(v["t70"][k], weights=w[k]), cur_t70=np.average(c["t70"][k], weights=w[k]),
                        t54=np.average(v["t54"][k], weights=w[k]), cur_t54=np.average(c["t54"][k], weights=w[k]),
                        newly4=100 * np.average(((v["t70"][k] > 4) & (c["t70"][k] <= 4)).astype(float), weights=w[k]),
                        extra={m: dict(mean=np.average(v[m][k], weights=w[k]),
                                       cur_mean=np.average(c[m][k], weights=w[k])) for m in self.extra})
            out["cases"][case] = row
        (nm, nd, nm0, nd0), (cm, cd, cm0, cd0) = gain["no entries"], gain["central"]
        out["burden"] = dict(d_median=nm0 - cm0, d_median_ci=_ci(nm - cm), d_mean=nd0 - cd0, d_mean_ci=_ci(nd - cd),
                             met=bool(nm0 - cm0 > 0))
        out["extra_flat"] = self.extra_flat
        out["extra_flat_by_regime"] = {f"{t}|{r}|{m}": v
                                      for (t, r, m), v in self.extra_flat_by_regime.items()}
        out["tag"] = tag
        return out

    def compare(self, a, b, case="stress", bind="stress", n=N_RESAMPLES, metric="tir"):
        """Arm a against arm b (None = current Loop), each at its own one setting: weighted median and mean difference in
        `metric` in the given case, 2.5/97.5 % over n resamples with both placements redone. bind="stress" with
        case="stress" is frontier's replace.py (C61–C73).

        `metric` is "tir" unless said otherwise. Both arms are still PLACED on the t<70 guard whatever metric is
        compared, so comparing on an overnight or risk column asks what that column does at the setting the low-side
        guard chose -- not what setting that column would prefer, which is a different and unasked question."""
        if metric != "tir" and metric not in METRICS + self.extra:
            raise KeyError(f"{metric} is not a scored column; extras on this bed: {self.extra}")
        full = np.arange(self.N)
        xa, xb = self.place(a, bind), self.place(b, bind)
        ta, tb = self.in_case(a, case, metric, xa), self.in_case(b, case, metric, xb)
        d0 = np.average(ta - tb, weights=self.w)
        m0 = wmed(ta, self.w) - wmed(tb, self.w)
        rng = np.random.default_rng(0)
        ds, ms, outs = [], [], 0
        for _ in range(n):
            i = rng.integers(0, self.N, self.N)
            xai, xbi = self.place(a, bind, idx=i), self.place(b, bind, idx=i)
            outs += not ((a is None or self.dials[a].inside("nat", xai)) and (b is None or self.dials[b].inside("nat", xbi)))
            va, vb = self.in_case(a, case, metric, xai)[i], self.in_case(b, case, metric, xbi)[i]
            ds.append(np.average(va - vb, weights=self.w[i]))
            ms.append(wmed(va, self.w[i]) - wmed(vb, self.w[i]))
        ds = np.array(ds)
        # Branch on the NAMED state rather than re-deriving it: "unplaced" and "outside" are opposite
        # findings that both used to print "placed xnan outside the replayed dial".
        flags = [(f"{t} has NO PLACEMENT: the guard fails at every setting, so this comparison is "
                  "against nothing -- the arm is rejected, not merely off-grid"
                  if st == "unplaced" else f"{t} placed x{x:.3f} outside the replayed dial")
                 for t, x, st in ((a, xa, a and self.dials[a].placement("nat", xa)),
                                  (b, xb, b and self.dials[b].placement("nat", xb)))
                 if t is not None and st != "inside"]
        flags += self.monotone(a) + self.monotone(b)
        return dict(A=a, B=b, metric=metric, xA=round(xa, 3), xB=round(xb, 3), med=round(m0, 2), med_lo=round(np.nanpercentile(ms, 2.5), 2),
                    med_hi=round(np.nanpercentile(ms, 97.5), 2), d=round(d0, 2), lo=round(np.nanpercentile(ds, 2.5), 2),
                    hi=round(np.nanpercentile(ds, 97.5), 2), p=round(float(np.mean(ds > 0)), 2), out_of_dial=outs, flags=flags)

    def match_x(self, tag, reg, target, idx=None, iters=50, on="t70"):
        """The dial point where `tag`'s weighted t<70 in `reg` equals `target`, and whether it exists.

        Returns (x, status). status is "inside" when the target lies within the replayed dial,
        "below" when even the bottom of the dial is already above the target, "above" when even the
        top is still under it. In both edge cases x is the dial end and the caller must NOT read a gap
        there -- the arm cannot be put at that low side at all, which is a finding, not a number.
        Bisection, not a grid, because t<70 is monotone in x where `monotone()` is silent; where it is
        not, the status is still honest about the ends but the interior root is one of several.

        **t<70 is matched on the WEIGHTED MEAN, the statistic the guard is written in** (`_passes` uses
        `np.average`). Not on the same POPULATION: `_passes` averages over each guard group's own
        members, this averages over the whole bed on one regime's values -- the population the outcome
        is then read on, which is the one that makes the comparison coherent. For `reg="nat"` under
        `bind="goals"` the central group IS the whole bed and the two coincide exactly; for `fa` and
        `t50` the binding group is a subset and they do not. Review raised the over-claim (2026-12-19).
        Matching the weighted median instead measures a low side the placement never used: on rep_v33 the two arms of E91 differ by +0.11 in weighted-mean t<70 and
        by only +0.001 in the median, so a median-matched control moves the dial almost not at all and
        reports the unmatched gap as if it were matched. That is how the first version of this method
        was wrong, and its own known-answer test is what refused to pass.
        """
        v = self.dials[tag].values(reg)
        lo, hi = float(v[0]), float(v[-1])
        w = self.w if idx is None else self.w[idx]

        def g(x):
            a = self.value(tag, reg, on, x)
            return float(np.average(a[idx] if idx is not None else a, weights=w))

        # The direction is TAKEN FROM THE CURVE, not assumed from the column's name. My first version
        # hardcoded "TIR falls as the dial rises"; on these beds it rises (more insulin, more range,
        # up to a point), so the bisection ran backwards and reported every arm as exhausted. A sign
        # convention per column is a guess about the data wearing the clothes of a definition.
        glo, ghi = g(lo), g(hi)
        if glo == ghi:
            return lo, "flat"            # the column does not move with the dial: nothing to match
        sign = 1.0 if ghi > glo else -1.0

        def f(x):
            return sign * (g(x) - target)

        if f(lo) > 0:
            return lo, "below"
        if f(hi) < 0:
            return hi, "above"
        tol = 1e-9 * (hi - lo)          # far below any setting that means anything; the remaining
        for _ in range(iters):         # halvings only chase floating-point noise
            if hi - lo <= tol:
                break
            mid = 0.5 * (lo + hi)
            if f(mid) < 0:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi), "inside"

    def _rising(self, tag, reg, on="t70"):
        """Why the curve `match_x` bisects is not strictly rising in `reg`, or "" if it is.

        `monotone()` is NOT this check and cannot stand in for it, which review found (2026-12-19):
        it averages each regime's OWN donors (`A[:, k]`, `w[k]`), while `match_x` bisects the
        FULL-BED weighted mean of that regime's per-donor values. The two differ in level by up to
        0.35 points on rep_v33, so the advisory can be silent on a non-monotonicity in the function
        actually being solved. And a bisection does not need a falling segment to return the wrong
        root -- a FLAT one is enough, which `monotone`'s `d < -1e-9` cannot see at all.
        """
        self.value(tag, reg, on, self.dials[tag].lo)             # fills the grid
        A = self._grid[(tag, reg, on)][1]
        # Monotone in the direction the column ACTUALLY moves on this bed, not in a direction assumed
        # from its name -- the same correction as in `match_x`. A flag that fires on every arm because
        # the sign was guessed wrong is a flag that says nothing.
        m = np.average(A, axis=1, weights=self.w)
        d = np.diff(m) * (1.0 if m[-1] >= m[0] else -1.0)
        if (d < 0).any():
            return f"falls over {int((d < 0).sum())} of {len(d)} steps"
        if (d == 0).any():
            return f"is flat over {int((d == 0).sum())} of {len(d)} steps"
        return ""

    def _low_side_flags(self, a, b, reg, xa, xb, gap, on="t70"):
        """The matched statistic is ONE statistic; the low side is not matched by matching it.

        `matched` equalizes the weighted-MEAN t<70 and nothing else -- not t<54, not the median t<70.
        E100 read Loop Adaptive's 4.2-6.0 TIR lead "at equal lows" where its median t<54 was two to
        three times the Loop arms' (0.299 against 0.122) and above current Loop's own 0.129. Review
        found that; `AGENTS.md` asks for t<54 beside every result and calls an unusually large rise
        disqualifying, and the entry had not reported it at all.

        No threshold is invented here -- what counts as too large is Pete's call, as with `dial_inert`.
        The flag fires on the structural fact instead: **the arm that LEADS on the compared metric also
        carries the higher median t<54**, which is a TIR gain accompanied by more severe lows however
        large it is. The levels are in the returned dict either way, so a row cannot omit them.
        """
        above = self._above_current(a, b, reg, xa, xb, on)
        if gap == 0:                                     # no leader to name, but "above current
            return self._above_current_flag(above, reg)  # Loop" does not depend on one
        lead, trail = (a, b) if gap > 0 else (b, a)
        xl, xt = (xa, xb) if gap > 0 else (xb, xa)
        sl = float(wmed(self.value(lead, reg, "t54", xl), self.w))
        st = float(wmed(self.value(trail, reg, "t54", xt), self.w))
        out = []
        if sl > st:
            out.append(f"`{lead}` leads on the matched metric but carries the HIGHER median t<54 in "
                       f"{reg} ({sl:.4f} against `{trail}`'s {st:.4f}): one statistic is matched, the "
                       f"low side is not -- read t54_A/t54_B and t70_med_A/t70_med_B before the gap")
        return out + self._above_current_flag(above, reg)

    def _above_current(self, a, b, reg, xa, xb, on):
        """Any low-side column the match did not equalize that sits above CURRENT LOOP in this regime.

        Review's extension (2026-12-19) to the relative flag above, and it closes that flag's blind
        spot: keying on "the leader carries more t<54 than the trailer" makes the OTHER ARM the
        reference, so it is silent when both arms rise together. The project's reference everywhere
        else is current Loop -- it is what `_passes` compares against -- and "above the arm the guard
        is bound to" is a structural fact needing no threshold, which fires by construction in exactly
        the case the relative flag misses.

        Both statistics of t<54 are checked, because mean and median can move apart and did: on
        rep_v33's no-entry regime Loop Adaptive is above current Loop on the median and below it on
        the mean, and the two readings license opposite verdicts. The median t<70 is checked too when
        it is not the matched column, since that is the one that carried the signal in E100's rows
        when t<54 happened to move together.

        Current Loop is read where the guard reads it, at `current_label`, not at a matched point --
        that is the comparison the guard itself makes. A matched-reference reading is a different and
        also legitimate question; the levels are in the returned dict so it can be asked.
        """
        cols = [("median t<54", "t54", wmed), ("mean t<54", "t54", None)]
        if on != "t70":
            cols += [("median t<70", "t70", wmed), ("mean t<70", "t70", None)]
        rows = []
        for name, col, fn in cols:
            ref = self.cur[reg][col]
            c = float(fn(ref, self.w)) if fn else float(np.average(ref, weights=self.w))
            for t, x in ((a, xa), (b, xb)):
                v = self.value(t, reg, col, x)
                val = float(fn(v, self.w)) if fn else float(np.average(v, weights=self.w))
                # A tolerance, because a column the match itself pinned reads equal to the reference
                # to the last bit and came back as an exceedance of 0.0000 against 0.0000.
                if val > c * (1 + 1e-9) + 1e-12:
                    rows.append(dict(arm=t, column=name, value=round(val, 4), current=round(c, 4),
                                     ratio=round(val / c, 3) if c > 0 else None))
        return rows

    @staticmethod
    def _above_current_flag(rows, reg):
        """One line for the whole `above_current` table, naming its worst entry.

        The first version of this emitted one flag per exceedance and produced EIGHT per row, which is
        a flag that fires everywhere and therefore says nothing -- the same failure as guessing a sign
        per column. Most of them are structural: the guard constrains the weighted-MEAN t<70 per guard
        group, so an arm at its own guard-approved placement routinely sits a little above current Loop
        on the median of either column. The table is returned in full as `above_current` so a reader can
        see all of it; the flag exists so a reader cannot fail to look.
        """
        if not rows:
            return []
        worst = max(rows, key=lambda r: r["ratio"] if r["ratio"] is not None else 0.0)
        return [f"{len(rows)} low-side column(s) this match did not equalize sit above current Loop in "
                f"{reg}; worst: `{worst['arm']}` {worst['column']} {worst['value']:.4f} against "
                f"{worst['current']:.4f} ({worst['ratio']}x) -- see `above_current` for all of them"]

    def matched(self, a, b, reg="nat", metric="tir", bind="goals", n=N_RESAMPLES, on="t70"):
        """Arm a at its own one setting against arm b moved to a's LOW SIDE, in regime reg.

        `compare` places both arms on the guard and differences them there. Two arms can both satisfy
        the guard -- every group at or below current Loop's t<70 -- and still sit a tenth of a point
        apart on the low side, because the binding group and the slack differ per arm. The TIR
        difference is then the mechanism plus a dial move, and only the mechanism is the claim.

        E91 is the instance that earned this method. `qZ240 - B` read +0.29 [-0.02, +0.62] mean TIR
        placement-to-placement while `qZ240`'s placement carried +0.11 [+0.05, +0.18] more t<70 -- an
        interval that DOES exclude zero. Matched here, the gap was -0.067 on own entries: the whole of
        it was the higher placement. See LESSONS 25.

        **Read this gap against ZERO.** The dial's contribution is removed by construction -- both arms
        are at the same weighted-mean t<70 -- so there is nothing left for the dial to explain. The
        dial's exchange rate (8-11 TIR per point of t<70, E99's step-size control) is the yardstick for
        the OTHER comparison: a placement-to-placement delta whose TIR-per-t<70 lands near 8-11 is what
        turning the dial would have bought anyway, and one far above it is doing something else. C61
        read 2.6 there (+0.29 TIR for +0.11 t<70) -- below the dial -- and came back -0.31 matched;
        C56 moved both axes the right way at once, which no dial setting can do, and came back +0.87.

        One row per REGIME, not per case: `nat` is both the central case and the stress mix's `full`
        group -- the same replays, differently weighted -- so a per-case call would print one number
        twice and read as two agreeing measurements.
        """
        if metric != "tir" and metric not in METRICS + self.extra:
            raise KeyError(f"{metric} is not a scored column; extras on this bed: {self.extra}")
        xa = self.place(a, bind)
        # The low side is matched on the weighted MEAN t<70 -- the guard's own statistic. The outcome
        # metric is then read as the weighted median (GOALS' measure) AND the mean, because which of
        # the two moves is itself part of the answer.
        tgt = float(np.average(self.value(a, reg, on, xa), weights=self.w))
        xb, st = self.match_x(b, reg, tgt, on=on)
        if on == metric:
            raise KeyError(f"matching on `{on}` and comparing `{metric}` asks what the difference is "
                           f"in the quantity just equalized; the answer is zero by construction")
        va, vb = self.value(a, reg, metric, xa), self.value(b, reg, metric, xb)
        med = wmed(va, self.w) - wmed(vb, self.w)
        avg = float(np.average(va, weights=self.w) - np.average(vb, weights=self.w))
        rng = np.random.default_rng(0)
        gaps, mgaps, edge, offgrid, unplaced = [], [], 0, 0, 0
        for _ in range(n):
            i = rng.integers(0, self.N, self.N)
            xai = self.place(a, bind, idx=i)
            if not np.isfinite(xai):
                # The guard admits NO setting for `a` on this resample: the arm is rejected, not
                # merely off-grid. Silently skipping it narrowed the interval to the resamples where
                # the arm survived and reported nothing about the rest (review, 2026-12-19).
                unplaced += 1
                continue
            # A's placement is `place`'s and is tested for grid membership at the POINT estimate only
            # (`inA`). The resampled placements were never tested, the way `resamples_at_edge` tests
            # `match_x`'s -- and for C56 a MAJORITY of them fell below `sBN`'s replayed floor while the
            # point placement sat 0.0043 above it, so the entry could say nothing was extrapolated and
            # be wrong about 166 of 300 resamples. Same two lines as `edge`.
            offgrid += self.dials[a].placement(reg, xai) != "inside"
            ti = float(np.average(self.value(a, reg, on, xai)[i], weights=self.w[i]))
            xbi, sti = self.match_x(b, reg, ti, idx=i, on=on)
            edge += sti != "inside"
            pa, pb = self.value(a, reg, metric, xai)[i], self.value(b, reg, metric, xbi)[i]
            mgaps.append(wmed(pa, self.w[i]) - wmed(pb, self.w[i]))
            gaps.append(float(np.average(pa, weights=self.w[i]) - np.average(pb, weights=self.w[i])))
        g, gm = np.array(gaps, float), np.array(mgaps, float)
        return dict(A=a, B=b, reg=reg, metric=metric, xA=round(xa, 4), xB=round(xb, 4),
                    on=on, on_mean=round(tgt, 4), t70_mean=round(tgt, 4) if on == "t70" else None, vA=round(float(wmed(va, self.w)), 3),
                    vB=round(float(wmed(vb, self.w)), 3),
                    gap=round(float(med), 3), gap_mean=round(avg, 3),
                    gap_lo=round(float(np.nanpercentile(gm, 2.5)), 3) if len(gm) else float("nan"),
                    gap_hi=round(float(np.nanpercentile(gm, 97.5)), 3) if len(gm) else float("nan"),
                    gap_mean_lo=round(float(np.nanpercentile(g, 2.5)), 3) if len(g) else float("nan"),
                    gap_mean_hi=round(float(np.nanpercentile(g, 97.5)), 3) if len(g) else float("nan"),
                    status=st, resamples_at_edge=int(edge), resamples_off_grid=int(offgrid),
                    resamples_unplaced=int(unplaced), resamples_used=int(len(gaps)),
                    # WHETHER EACH SIDE IS READ INSIDE ITS OWN REPLAYED GRID. `match_x` bisects between
                    # the regime's end points, so xB is inside by construction; xA is `place`'s and can
                    # land outside, which is how E99 published an extrapolated Loop Adaptive figure. A
                    # matched gap with an extrapolated side is not a measurement, so it is named here
                    # rather than left for the caller to remember to ask.
                    inA=self.dials[a].placement(reg, xa), inB=self.dials[b].placement(reg, xb),
                    # An edge status is a FINDING, not a caveat: `b` cannot be put at `a`'s low side at
                    # all, so `gap` is the distance to the end of b's dial and says nothing about the
                    # mechanism. Named here so a consumer cannot read the number without it.
                    # A non-monotone t<70 in THIS regime makes the bisection's root one of several, and
                    # the status still reads "inside" because the end points bracket the target. That is
                    # the one way this method can be confidently wrong, so it is a flag, not a docstring.
                    t54_A=round(float(wmed(self.value(a, reg, "t54", xa), self.w)), 4),
                    t54_B=round(float(wmed(self.value(b, reg, "t54", xb), self.w)), 4),
                    t70_med_A=round(float(wmed(self.value(a, reg, "t70", xa), self.w)), 4),
                    t70_med_B=round(float(wmed(self.value(b, reg, "t70", xb), self.w)), 4),
                    above_current=self._above_current(a, b, reg, xa, xb, on),
                    flags=([f"`{a}`'s placement fell OFF its replayed {reg} grid in {offgrid} of "
                            f"{len(gaps)} resamples ({100*offgrid/max(len(gaps),1):.0f} %), while the "
                            f"point placement is {self.dials[a].placement(reg, xa)} -- the interval is "
                            f"read partly off the dial even though the headline is not"]
                           if offgrid else [])
                          + ([f"the guard admitted NO setting for `{a}` in {unplaced} of {n} resamples; "
                              f"the interval is conditioned on the {len(gaps)} where it did, which "
                              f"narrows it and says nothing about the rest"] if unplaced else [])
                          + (self._low_side_flags(a, b, reg, xa, xb, avg, on)
                           + [f"`{t}`: the full-bed weighted-mean {on} that `match_x` bisects is not "
                              f"strictly rising in {reg} ({why}) -- the matched setting is ONE root of "
                              f"several and this gap is not well defined"
                              for t, why in ((a, self._rising(a, reg, on)), (b, self._rising(b, reg, on))) if why]
                           + [f"`{t}` is read at x{x:.4f} {stt} its replayed grid in {reg}: a matched gap "
                            f"with an extrapolated side is not a measurement"
                            for t, x, stt in ((a, xa, self.dials[a].placement(reg, xa)),
                                              (b, xb, self.dials[b].placement(reg, xb)))
                            if stt != "inside"]
                           + ([] if st == "inside" else
                           [f"`{b}` cannot reach weighted-mean {on} {tgt:.4f} in {reg}: its dial is exhausted "
                            f"({st}); `gap` is to the dial end and is NOT a matched comparison"])))

    def monotone(self, tag):
        """Regimes where the arm's weighted t<70 falls as the dial rises (placement assumes it rises)."""
        if tag is None:
            return []
        bad = []
        for r in REGS:
            self.value(tag, r, "t70", self.dials[tag].lo)
            A = self._grid[(tag, r, "t70")][1]
            k = self.regime == r
            d = np.diff(np.average(A[:, k], axis=1, weights=self.w[k]))
            if (d < -1e-9).any():
                bad.append(f"{r}: t<70 falls with x over {int((d < -1e-9).sum())} of {len(d)} steps")
        return bad


def _ci(v):
    return tuple(np.nanpercentile(np.asarray(v, float), [2.5, 97.5]))


def _res_note(delta, res, flat):
    """A delta smaller than one step of its own denominator, on a column that does not move, is `flat`.

    Adaptive's lesson 42 and mine are the same failure: a placed delta of `+0.00` read as "no effect"
    when the measure had no resolution to show one. On rep_v33 `wake_below70` printed
    `median 0.000 vs 0.000 (+0.000)` for every arm -- an absent result wearing a null's clothes.

    **Resolution alone does not separate the two cases, which is adaptive's own caveat on their lesson:**
    a column where both arms genuinely sit at zero has a delta below its step as well, and on a
    high-resolution column (one step of a sample share is 0.0125 points) *every* true zero would trip a
    bare `abs(delta) < res` test. So both conditions are required -- the delta is below one step **and**
    the column does not move across the dial for a third or more of the bed's weight. A genuine shared
    zero on a column that does respond is a real zero and is printed as one.

    `res` is NaN for columns a step guard does not apply to (mean glucose, the risk indices), and those
    are silent by design: a wrong resolution floor licenses exactly the reading it should block.
    """
    if res is None or not np.isfinite(res) or abs(delta) >= res:
        return ""
    if flat is None or flat < 1 / 3:
        return ""
    return f"   <-- BELOW RESOLUTION (one step of this column is {res:.2f}): flat, not zero"


def _flat_for(r, m, case=None, regime=None):
    """The flat share earned on the row's OWN population, not the bed-level maximum.

    Adaptive's divergence 2: `_flat_note` was stamping `max over all dials and regimes` on every row,
    so a column pinned in `fa` only, and sweeping 40 grid points in `nat`, was labelled "NOT A NUMBER"
    on the all-`nat` central row. The max is the right bed-level summary and the wrong thing to attach
    to a group's row -- the marker is earned on one population and printed on another.

    `central` is whole-bed in `nat` and `no entries` is whole-bed in `fa`, so each has exactly one right
    value. `stress` genuinely spans all three regimes, so it keeps the max over them. Falls back to the
    bed-level figure when the per-regime map is absent (an older `rows()` payload).
    """
    by = r.get("extra_flat_by_regime")
    tag = r.get("tag")
    if not by or not tag:
        return r.get("extra_flat", {}).get(m)
    regs = [regime] if regime else {"central": ["nat"], "no entries": ["fa"]}.get(case, list(REGS))
    vals = [by[f"{tag}|{g}|{m}"] for g in regs if f"{tag}|{g}|{m}" in by]
    return max(vals) if vals else r.get("extra_flat", {}).get(m)


def _flat_note(share):
    """How a flat extra is marked where it is printed, rather than in a note someone has to find.

    `share` is the weighted fraction of donors whose value does not move across the dial, on the worst
    dial and regime. A column flat for much of the bed still gives a sound weighted arm-to-arm
    difference -- each arm is placed at its own one setting, not interpolated to the other's t<70 -- but
    it supports no per-person claim, and above two thirds it should not be quoted as a number at all.
    Thresholds are named here so the printed line says which case it is instead of implying none.
    """
    if share is None or share < 1 / 3:
        return ""
    if share >= 2 / 3:
        return f"   <-- FLAT for {share:.0%} of weight: NOT A NUMBER on this bed"
    return f"   <-- flat for {share:.0%} of weight: cohort difference only, no per-person claim"


def format_rows(r):
    """Plain-text block for one arm's rows."""
    f = lambda c: f"[{c[0]:+.2f}, {c[1]:+.2f}]"
    # A NaN placement is a REJECTION, not a coverage gap. place() returns NaN only when no setting on the
    # whole dial -- including the non-monotone rescue scan -- lets every guard group hold t<70 <= current
    # Loop's. Everything downstream of it is NaN too, and the extrapolation check then reads "nan grid steps
    # out ... (within half a step, or a light regime)", which is actively reassuring about an arm that
    # failed the low-side bar everywhere. So say it first and in its own words.
    if not np.isfinite(r["x"]):
        return "\n".join([
            f"{r['tag']}: NO PLACEMENT -- the t<70 guard fails at EVERY setting on the dial, so this arm is "
            "rejected on the low side rather than unmeasured.",
            "  Every number below is NaN for that reason and none of it is a result. This is not the "
            "'unplaceable off the end of the dial' case, which hides a comparison; here the comparison was "
            "made at every setting and the arm lost it at all of them.",
            "  To size the rejection, print the arm's own weighted-mean t<70 per guard group beside current "
            "Loop's across the dial -- the margin, not the NaN, is the finding."])
    s = [f"{r['tag']}: one setting {r['x']:.3f}{'' if r['inside'] else '*'} "
         f"[guard bound to `{r.get('guard_arm', '?')}`] (binds: {r['binding']}; "
         + ", ".join(f"{k} {v:.3f}" for k, v in r["group_x"].items()) + ")",
         *([f"  announce fill does not change the binding group (`{r['announce_sensitivity']['binding_all']}`), "
            f"and moves the setting by {r['announce_sensitivity']['dx']:+.4f}"]
           if r.get("announce_sensitivity") else []),
         *([f"  ANNOUNCE MISCOVERAGE: {100*r['announce_missing_w']:.1f} % of weight has no announce share "
            f"and sits at the median, so its stress group is arbitrary -- per group, as a share of that "
            f"group's weight: " + ", ".join(f"{g} {100*v:.1f} %" for g, v in r['announce_filled_by_group'].items() if v > 0)]
           if r.get("announce_missing_w", 0) > 0 else []),
         "  binding across resamples (group: share of resamples; donors, weight share): " + "; ".join(
             f"{k} {r['binding_freq'][k]:.0%} ({r['group_size'][k][0]}, {r['group_size'][k][1]:.2f})" for k in r["group_x"])]
    for case, c in r["cases"].items():
        s.append(f"  {case:10s} median TIR {c['median']:.2f} vs current Loop {c['cur_median']:.2f}: {c['d_median']:+.2f} "
                 f"{f(c['d_median_ci'])}, mean {c['d_mean']:+.2f} {f(c['d_mean_ci'])}; t<70 {c['t70']:.2f}/{c['cur_t70']:.2f}, "
                 f"t<54 {c['t54']:.3f}/{c['cur_t54']:.3f}, newly >4 % {c['newly4']:.1f} %")
        for m, e in c.get("extra", {}).items():
            s.append(f"      {m:16s} mean {e['mean']:8.3f} vs {e['cur_mean']:8.3f} ({e['mean'] - e['cur_mean']:+.3f}), "
                     f"median {e['median']:8.3f} vs {e['cur_median']:8.3f} ({e['median'] - e['cur_median']:+.3f})"
                     + _flat_note(_flat_for(r, m, case=case))
                     + _res_note(e["median"] - e["cur_median"], r.get("extra_resolution", {}).get(m),
                                 _flat_for(r, m, case=case)))
        for name, g in c.get("regimes", {}).items():
            s.append(f"      {name:8s} w {g['weight']:.2f}: TIR {g['median']:.2f}/{g['cur_median']:.2f}, t<70 {g['t70']:.2f}/"
                     f"{g['cur_t70']:.2f}, t<54 {g['t54']:.3f}/{g['cur_t54']:.3f}, newly >4 % {g['newly4']:.1f} %")
            for m, e in g.get("extra", {}).items():
                s.append(f"          {m:14s} {e['mean']:8.3f} vs {e['cur_mean']:8.3f} ({e['mean'] - e['cur_mean']:+.3f})"
                         + _flat_note(_flat_for(r, m, regime=_REG_OF.get(name, name)))
                         + _res_note(e["mean"] - e["cur_mean"], r.get("extra_resolution", {}).get(m),
                                     _flat_for(r, m, regime=_REG_OF.get(name, name))))
    b = r["burden"]
    s.append(f"  burden (no-entry gain - central gain): median {b['d_median']:+.2f} {f(b['d_median_ci'])}, "
             f"mean {b['d_mean']:+.2f} {f(b['d_mean_ci'])}: {'met' if b['met'] else 'not met'}")
    s.append(format_checks(r["checks"]))
    return "\n".join(s)


def format_checks(ch):
    """The placement checks, printed with every row (Bed.checks)."""
    # An extrapolation record cannot carry a NaN distance: checks() only appends one for a placement
    # whose state is "outside". Asserted rather than handled -- an earlier version of this function
    # rendered a message for that case, which became unreachable once the source was guarded, and a
    # tripwire that prints instead of failing is the check-that-cannot-fail shape (review, 2026-12-16).
    assert all(np.isfinite(e["steps"]) for e in ch["extrapolated"]), \
        "extrapolation record with a non-finite distance: checks() should not produce one"
    s = []
    if not ch["extrapolated"]:
        s.append("  placement inside every regime's replayed grid")

    else:
        s.append("  EXTRAPOLATED: " + "; ".join(
            f"{e['regime']} (w {e['weight']:.2f}, {e['steps']:.2f} grid steps out)" for e in ch["extrapolated"])
            + ("  <-- MEASURE THE POINT BEFORE PUBLISHING (GOALS 0a8c77a7)" if ch["measure_point"]
               else "  (within half a step, or a light regime)"))
    s.append("  newly-over-4 gate, per group (* binds; the binding group is the lowest placement, so"
             " structurally furthest from its dial top):")
    for g in ch["groups"]:
        s.append(f"      {g['group']:15s}{'*' if g['binding'] else ' '} x {g['x']:+.3f}, "
                 f"{g['steps_below_top']:5.2f} steps below the dial top, newly >4 % {g['newly4']:4.2f}, "
                 f"near-bar {g['near_bar']:4.2f} % of group weight"
                 + ("   [gate read AT THE DIAL EDGE, not at this placement]" if g.get("at_edge") else ""))
    if ch["gate_at_risk"]:
        s.append("    <-- BINDING GROUP NEAR ITS DIAL TOP: the scoring convention can move this setting")
    elif ch["near_top"]:
        s.append(f"    (near the dial top but not binding, so it cannot move the setting: "
                 f"{', '.join(ch['near_top'])})")
    return "\n".join(s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--stats", action="append", required=True, help="stats dir of JSON or a pickled DataFrame; repeatable")
    ap.add_argument("--weights", required=True, help="CSV with alias and a weight column")
    ap.add_argument("--weight-col", default="weight_cal_dev")
    ap.add_argument("--announce", required=True, help="CSV with alias, announced_share")
    ap.add_argument("--arm", action="append", required=True, help="tag:kind, kind n | n3 | g | d")
    ap.add_argument("--current", default="pure", help="current-Loop arm tag (at n100)")
    ap.add_argument("--bind", default="goals", choices=("goals", "stress"))
    ap.add_argument("--compare", action="append", default=[], help="A:B (B may be 'current'), stress case")
    ap.add_argument("--extra", action="append", default=[],
                    help="extra stats column to REPORT at the placement (night_tir, wake_in_range, mean, lbgi, hbgi, ...); "
                         "repeatable. Never used to place.")
    ap.add_argument("--compare-metric", default="tir", help="column the --compare lines are differenced on")
    a = ap.parse_args(argv)
    dials = [KINDS[k](t) for t, k in (s.split(":") for s in a.arm)]
    bed = Bed(read_stats(a.stats), pd.read_csv(a.weights).set_index("alias")[a.weight_col],
              pd.read_csv(a.announce).set_index("alias").announced_share, dials, current=a.current,
              extra=tuple(a.extra))
    print(f"{bed.N} weighted donors; stress mix " + ", ".join(
        f"{REG_NAME[r]} {bed.w[bed.regime == r].sum() / bed.w.sum():.3f}" for r in REGS) + f"; guard groups: {a.bind}")
    for d in dials:
        print(format_rows(bed.rows(d.tag, a.bind)))
    for c in a.compare:
        A, B = c.split(":")
        print(bed.compare(A, None if B == "current" else B, bind=a.bind, metric=a.compare_metric))


if __name__ == "__main__":
    main()
