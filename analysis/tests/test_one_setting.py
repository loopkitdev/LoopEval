"""one_setting: placement takes the binding guard group, and the rows read at that one setting.
Run: python3 -m pytest analysis/tests/test_one_setting.py   (or execute directly)
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import pandas as pd

from loopeval_analysis import one_setting as O


def _bed(n=60):
    rng = np.random.default_rng(1)
    rows = []
    base = {"fa": 1.5, "t50": 1.8, "nat": 2.5}
    slope = {"fa": 6.0, "t50": 4.0, "nat": 2.0}          # lows rise fastest with no entries
    for i in range(n):
        a = f"p{i:02d}"
        jit = rng.normal(0, .2)
        for r in O.REGS:
            rows.append(dict(alias=a, arm=f"{r}_pure_n100_calc", tir=60 + 5 * (r == "nat"), t70=base[r] + jit, t54=.3))
            for v, l in zip(*O.needs_dial("c").points[r]):
                rows.append(dict(alias=a, arm=f"{r}_c_{l}_calc", tir=60 + 5 * (r == "nat") + 20 * (v - 1) + 1,
                                 t70=base[r] + jit + slope[r] * (v - 1) - .1, t54=.3))
    al = [f"p{i:02d}" for i in range(n)]
    return O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=al), pd.Series(np.linspace(0, 1, n), index=al), [O.needs_dial("c")])


def test_goals_rule_binds_no_entries():
    bed = _bed()
    name, xs = bed.binding("c", "goals")
    assert name == "no entries"
    x = bed.place("c", "goals")
    assert abs(x - xs["no entries"]) < 1e-9 and x < xs["central"]
    assert abs(x - (1 + .1 / 6)) < 1e-6                   # t<70 back to current Loop's in the steepest regime


def test_stress_rule_ignores_whole_bed_cases():
    bed = _bed()
    assert bed.binding("c", "stress")[0] == "stress stop"
    assert bed.place("c", "stress") >= bed.place("c", "goals") - 1e-12


def test_rows_at_one_setting_and_burden():
    bed = _bed()
    r = bed.rows("c", "goals", n=20)
    x = r["x"]
    assert abs(r["cases"]["central"]["d_median"] - (20 * (x - 1) + 1)) < 1e-9
    assert abs(r["cases"]["no entries"]["t70"] - r["cases"]["no entries"]["cur_t70"]) < 1e-6
    assert abs(sum(r["binding_freq"].values()) - 1) < 1e-9 and r["group_size"]["central"][0] == bed.N
    assert r["burden"]["d_median"] == r["cases"]["no entries"]["d_median"] - r["cases"]["central"]["d_median"]


def test_non_monotone_guard_still_places():
    bed = _bed()
    d = bed.dials["c"]
    orig = bed._passes
    bed._passes = lambda tag, x, groups, idx, newly4=True: (x > .8) and orig(tag, x, groups, idx, newly4)   # fails low too
    import warnings as W
    with W.catch_warnings(record=True) as caught:
        W.simplefilter("always")
        x = bed.place("c", "goals")
    bed._passes = orig
    assert abs(x - bed.place("c", "goals")) < 2e-3 and caught


def test_checks_extrapolation_and_dial_top():
    bed = _bed()
    ch = bed.rows("c", "goals", n=5)["checks"]
    assert ch["extrapolated"] == [] and not ch["measure_point"]      # x = 1 + .1/6 is inside ×0.90-1.10
    names = [g["group"] for g in ch["groups"]]
    assert names == [g[0] for g in bed.groups("goals")]
    bind = [g for g in ch["groups"] if g["binding"]]
    assert len(bind) == 1 and bind[0]["group"] == "no entries"
    # the binding group is the lowest own placement, hence the furthest from its dial top
    assert bind[0]["steps_below_top"] == max(g["steps_below_top"] for g in ch["groups"])
    assert not ch["gate_at_risk"]                                    # this bed's t<70 sits near 2 %, not 4 %

    # a dial placed outside a heavy regime's grid is flagged for measurement
    d = bed.dials["c"]
    bed.dials["c"] = O.Dial("c", {r: ([1.05, 1.10], ["n105", "n110"]) for r in O.REGS}, .70, 1.30)
    ch = bed.checks("c", "goals", x=0.90, xs={g[0]: 0.90 for g in bed.groups("goals")}, bnd="no entries")
    bed.dials["c"] = d
    assert [e["regime"] for e in ch["extrapolated"]] == ["stop", "partial", "full"]
    assert abs(ch["extrapolated"][0]["steps"] - 3.0) < 1e-9 and ch["measure_point"]
    assert "MEASURE THE POINT" in O.format_checks(ch)


def test_unplaceable_arm_says_rejected_not_extrapolated():
    """An arm that fails the guard everywhere must not print as a grid-coverage caveat.

    C75's Bu arm produced this for real: place() returned NaN, every downstream number was NaN, and the
    extrapolation check rendered it as "nan grid steps out ... (within half a step, or a light regime)" --
    reassuring text about an arm that missed the low-side bar by 60-76 % in every guard group. The failure
    is only visible in the rendering, so the guard belongs here.
    """
    rng = np.random.default_rng(3)
    rows = []
    for i in range(40):
        a = f"p{i:02d}"
        jit = rng.normal(0, .1)
        for r in O.REGS:
            rows.append(dict(alias=a, arm=f"{r}_pure_n100_calc", tir=60, t70=1.5 + jit, t54=.3))
            for v, l in zip(*O.needs_dial("c").points[r]):
                # t<70 is far over current Loop's at EVERY dial point, and still rising with x, so no
                # setting passes and the non-monotone rescue scan finds nothing either.
                rows.append(dict(alias=a, arm=f"{r}_c_{l}_calc", tir=70, t70=4.0 + jit + 2.0 * (v - 1), t54=.3))
    al = [f"p{i:02d}" for i in range(40)]
    bed = O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=al),
                pd.Series(np.linspace(0, 1, 40), index=al), [O.needs_dial("c")])

    assert np.isnan(bed.place("c", "goals")), "arm should be unplaceable"
    txt = O.format_rows(bed.rows("c", "goals"))
    assert "NO PLACEMENT" in txt
    assert "rejected on the low side" in txt
    # The specific regression: the reassurance must not appear for an unplaceable arm.
    assert "within half a step" not in txt
    assert "one setting nan" not in txt.lower()


def test_placement_names_three_states_and_unplaced_siblings_are_none():
    """`inside()` collapsed "unplaced" into "outside"; `placement()` names all three.

    And for an unplaced arm the fields derived from the (empty) guard-group list must not render an
    absence as a clean value: `gate_at_risk` any([]) -> False would tell a consumer "no risk" about an
    arm rejected at every setting (review, 2026-12-16).
    """
    bed = _bed()
    d = bed.dials["c"]
    lo, hi = d.values("nat")[0], d.values("nat")[-1]
    assert d.placement("nat", float("nan")) == "unplaced"
    assert d.placement("nat", lo) == "inside" and d.placement("nat", (lo + hi) / 2) == "inside"
    assert d.placement("nat", hi + 1.0) == "outside" and d.placement("nat", lo - 1.0) == "outside"
    # inside() stays a boolean and is False for BOTH non-inside states -- which is why it is not enough.
    assert not d.inside("nat", float("nan")) and not d.inside("nat", hi + 1.0)

    ch = bed.checks("c", "goals", x=float("nan"))
    assert ch["placed"] is False
    assert ch["extrapolated"] == [], "an unplaced arm has no distance out of grid to report"
    for k in ("gate_at_risk", "measure_point", "near_top"):
        assert ch[k] is None, f"{k} must be None for an unplaced arm, not a clean-looking value"
    # A placed arm still answers those questions.
    ch2 = bed.checks("c", "goals")
    assert ch2["placed"] is True and ch2["gate_at_risk"] in (True, False)


def test_bed_reports_the_donors_it_drops_and_why():
    """A bed that prints only survivors invites N to be read as the population.

    On C75's broad bed 27 of 1,055 scored donors (2.6 %, 1,296 replays) were dropped silently for
    being absent from the weights file, which is how 1,055 became the 1,028 the entry quoted -- both
    numbers were published side by side and the gap went unexamined (review, 2026-12-16).
    """
    bed = _bed(n=10)
    al = list(bed.aliases)
    assert bed.dropped_no_weight == [] and bed.dropped_zero_weight == []
    assert "none dropped" in bed.drop_summary()

    # Rebuild with one donor missing from the weights index and one weighted zero.
    rows = [dict(alias=a, arm=arm, tir=float(bed.T["tir"].loc[a, arm]),
                 t70=float(bed.T["t70"].loc[a, arm]), t54=float(bed.T["t54"].loc[a, arm]))
            for a in al for arm in bed.T["tir"].columns]
    w = pd.Series(1.0, index=al[:-1]); w[al[-2]] = 0.0          # al[-1] absent, al[-2] zero
    b2 = O.Bed(pd.DataFrame(rows), w, pd.Series(np.linspace(0, 1, len(al)), index=al),
               [O.needs_dial("c")])
    assert b2.dropped_no_weight == [al[-1]], "a donor absent from weights must be named"
    assert b2.dropped_zero_weight == [al[-2]], "a zero-weighted donor must be named separately"
    assert b2.N == len(al) - 2
    txt = b2.drop_summary()
    # The two reasons mean different things and must not be bundled.
    assert "ABSENT from the weights file" in txt and "weighted zero" in txt
    assert al[-1] in txt and al[-2] in txt


def _bed_extra(n=60, night_shift=0.0):
    """_bed's rows with overnight/risk columns added: night_tir tracks TIR, wake_in_range is a day share."""
    rng = np.random.default_rng(1)
    rows = []
    base = {"fa": 1.5, "t50": 1.8, "nat": 2.5}
    slope = {"fa": 6.0, "t50": 4.0, "nat": 2.0}
    def xtra(tir, shift):
        return dict(night_tir=tir + shift, wake_in_range=min(100.0, tir + 10 + shift), lbgi=1.0, mean=150.0 - tir / 5)
    for i in range(n):
        a = f"p{i:02d}"
        jit = rng.normal(0, .2)
        for r in O.REGS:
            tir = 60 + 5 * (r == "nat")
            rows.append(dict(alias=a, arm=f"{r}_pure_n100_calc", tir=tir, t70=base[r] + jit, t54=.3, **xtra(tir, 0.0)))
            for v, l in zip(*O.needs_dial("c").points[r]):
                tir = 60 + 5 * (r == "nat") + 20 * (v - 1) + 1
                rows.append(dict(alias=a, arm=f"{r}_c_{l}_calc", tir=tir,
                                 t70=base[r] + jit + slope[r] * (v - 1) - .1, t54=.3, **xtra(tir, night_shift)))
    al = [f"p{i:02d}" for i in range(n)]
    return pd.DataFrame(rows), pd.Series(1.0, index=al), pd.Series(np.linspace(0, 1, n), index=al)


def test_extra_metrics_do_not_move_the_placement():
    """The guard is t<70 and the newly-over-4 cap. An overnight or risk column is reported at that
    setting and must not change it -- otherwise it is a second guard nobody authored."""
    stats, w, an = _bed_extra(night_shift=-30.0)      # a candidate much WORSE overnight
    plain = O.Bed(stats, w, an, [O.needs_dial("c")])
    withx = O.Bed(stats, w, an, [O.needs_dial("c")], extra=("night_tir", "wake_in_range", "lbgi", "mean"))
    assert abs(plain.place("c", "goals") - withx.place("c", "goals")) < 1e-12
    assert plain.binding("c", "goals")[0] == withx.binding("c", "goals")[0]
    r = withx.rows("c", "goals", n=5)
    assert abs(r["x"] - plain.rows("c", "goals", n=5)["x"]) < 1e-12


def test_extra_metrics_are_reported_and_signed():
    stats, w, an = _bed_extra(night_shift=-30.0)
    bed = O.Bed(stats, w, an, [O.needs_dial("c")], extra=("night_tir", "wake_in_range"))
    r = bed.rows("c", "goals", n=5)
    e = r["cases"]["central"]["extra"]["night_tir"]
    assert e["mean"] < e["cur_mean"], "a candidate 30 points worse overnight must read worse overnight"
    assert "night_tir" in O.format_rows(r)
    # and the paired case: shifted the other way it reads better, so the sign is not baked in
    stats2, w2, an2 = _bed_extra(night_shift=+10.0)
    bed2 = O.Bed(stats2, w2, an2, [O.needs_dial("c")], extra=("night_tir",))
    e2 = bed2.rows("c", "goals", n=5)["cases"]["central"]["extra"]["night_tir"]
    assert e2["mean"] > e2["cur_mean"]


def test_missing_extra_metric_raises_instead_of_dropping():
    stats, w, an = _bed_extra()
    try:
        O.Bed(stats, w, an, [O.needs_dial("c")], extra=("night_tir", "not_a_column"))
    except KeyError as e:
        assert "not_a_column" in str(e)
        return
    raise AssertionError("a missing extra column was dropped silently")


def test_compare_on_an_extra_metric():
    stats, w, an = _bed_extra(night_shift=-30.0)
    bed = O.Bed(stats, w, an, [O.needs_dial("c")], extra=("night_tir",))
    tir = bed.compare("c", None, case="central", bind="goals", n=5)
    night = bed.compare("c", None, case="central", bind="goals", n=5, metric="night_tir")
    assert tir["xA"] == night["xA"], "the placement is the same; only the column differenced changes"
    assert night["d"] < tir["d"] and night["metric"] == "night_tir"
    try:
        bed.compare("c", None, case="central", bind="goals", n=5, metric="hbgi")
    except KeyError:
        return
    raise AssertionError("comparing on an unscored column was allowed")


if __name__ == "__main__":
    for f in (test_goals_rule_binds_no_entries, test_stress_rule_ignores_whole_bed_cases, test_rows_at_one_setting_and_burden, test_non_monotone_guard_still_places, test_checks_extrapolation_and_dial_top, test_unplaceable_arm_says_rejected_not_extrapolated,
              test_placement_names_three_states_and_unplaced_siblings_are_none,
              test_bed_reports_the_donors_it_drops_and_why,
              test_extra_metrics_do_not_move_the_placement, test_extra_metrics_are_reported_and_signed,
              test_missing_extra_metric_raises_instead_of_dropping, test_compare_on_an_extra_metric):
        f(); print("ok", f.__name__)


def test_flat_extra_is_marked_and_a_moving_one_is_not():
    """The flat marker fires on a pinned column and stays silent on one that moves.

    The control is the point: a check that marks everything, or nothing, looks the same as this one in
    its output. `wake_below70` is flat for 86 % of broad-bed weight and `night_tir` for 0.1 %, so the
    two cases have to come out differently on the SAME bed or the marker is decoration (E90).
    """
    import numpy as np
    import pandas as pd
    from loopeval_analysis import one_setting as O

    rng = np.random.default_rng(3)
    aliases = [f"a{i:03d}" for i in range(40)]
    rows = []
    for a in aliases:
        for reg in O.REGS:
            for lab, x in (("n090", 0.90), ("n095", 0.95), ("n100", 1.00),
                           ("n105", 1.05), ("n110", 1.10)):
                for arm in ("pure", "cand"):
                    base = 60 + 20 * rng.random()
                    rows.append(dict(
                        alias=a, arm=f"{reg}_{arm}_{lab}_calc",
                        tir=base + 8 * (x - 1.0) + (1.5 if arm == "cand" else 0),
                        t70=2.0 + 4 * (x - 1.0), t54=0.4 + (x - 1.0),
                        # moves with the dial
                        night_tir=base + 6 * (x - 1.0),
                        # pinned: identical at every dial point for this donor and arm
                        wake_below70=float(a[-1]),
                        n=8000, night_n=2600, wake_days=27))
    S = pd.DataFrame(rows)
    W = pd.Series(1.0, index=aliases)
    A = pd.Series(0.5, index=aliases)
    bed = O.Bed(S, W, A, [O.KINDS["n"]("cand")], extra=("night_tir", "wake_below70"))

    assert bed.extra_flat["wake_below70"] == 1.0, bed.extra_flat
    assert bed.extra_flat["night_tir"] == 0.0, bed.extra_flat
    assert "NOT A NUMBER" in O._flat_note(bed.extra_flat["wake_below70"])
    assert O._flat_note(bed.extra_flat["night_tir"]) == ""

    out = O.format_rows(bed.rows("cand", "goals", n=5))
    wake_lines = [ln for ln in out.splitlines() if "wake_below70" in ln]
    night_lines = [ln for ln in out.splitlines() if "night_tir" in ln]
    assert wake_lines and all("NOT A NUMBER" in ln for ln in wake_lines), wake_lines
    assert night_lines and not any("flat" in ln.lower() for ln in night_lines), night_lines


def test_printed_block_names_the_arm_the_guard_is_bound_to():
    """A Bed built with the wrong `current` re-binds the guard silently and flips signs.

    The failure this guards against produced `qB240 - B` = -0.63 [-0.84, -0.42] where the published
    value was +0.05 [-0.24, +0.38]: a confident sign flip with no error, no warning and a tight
    interval, whose only tell was the placement multiplier. Every placement is made where weighted t<70
    holds at or below the guard arm's, so that arm is the hinge of every number in the block.

    The control is what makes this a test: a formatter printing a FIXED string would pass an assertion
    that the name appears, so the same stats under a different `current` must print the other name and
    produce a different first line. A marker that cannot vary is not evidence.
    """
    import numpy as np
    import pandas as pd
    from loopeval_analysis import one_setting as O

    rng = np.random.default_rng(11)
    aliases = [f"a{i:03d}" for i in range(30)]
    rows = []
    for a in aliases:
        for reg in O.REGS:
            for lab, x in (("n090", 0.90), ("n095", 0.95), ("n100", 1.00),
                           ("n105", 1.05), ("n110", 1.10)):
                for arm in ("pure", "alt", "cand"):
                    base = 60 + 20 * rng.random()
                    rows.append(dict(
                        alias=a, arm=f"{reg}_{arm}_{lab}_calc",
                        tir=base + 8 * (x - 1.0) + (1.5 if arm == "cand" else 0),
                        t70=2.0 + 4 * (x - 1.0) + (0.5 if arm == "alt" else 0),
                        t54=0.4 + (x - 1.0), n=8000))
    S = pd.DataFrame(rows)
    W = pd.Series(1.0, index=aliases)
    A = pd.Series(0.5, index=aliases)

    firsts = set()
    for cur in ("pure", "alt"):
        bed = O.Bed(S, W, A, [O.KINDS["n"]("cand")], current=cur)
        assert bed.rows("cand", "goals", n=5)["guard_arm"] == cur
        line = O.format_rows(bed.rows("cand", "goals", n=5)).splitlines()[0]
        assert f"guard bound to `{cur}`" in line, f"block does not name {cur}: {line}"
        firsts.add(line)
    assert len(firsts) == 2, "the first line did not change with `current` -- the marker is a fixed string"


def test_announce_that_does_not_cover_the_bed_raises_instead_of_sorting_by_alias():
    """An all-NaN announce column partitions the bed by alias sort order, silently.

    `fillna(an.median())` leaves NaN when every value is NaN, and np.argsort of an all-NaN array
    returns the input order, so the stress groups come out of the alias ordering and `rows()` prints
    plausible group sizes and binding shares for groups that mean nothing. Handing the broad bed
    (1,055 donors) rep_v33's announce file (155) gave coverage 0.0 % and a clean table naming
    `stress partial` as the binding group on 72 % of resamples.

    The control is the second half: a covering table must still build, or a check that rejected every
    announce table would pass the first assertion and break every caller.
    """
    import numpy as np
    import pandas as pd
    from loopeval_analysis import one_setting as O

    rng = np.random.default_rng(5)
    aliases = [f"a{i:03d}" for i in range(30)]
    rows = []
    for a in aliases:
        for reg in O.REGS:
            for lab, x in (("n090", 0.90), ("n095", 0.95), ("n100", 1.00),
                           ("n105", 1.05), ("n110", 1.10)):
                for arm in ("pure", "cand"):
                    base = 60 + 20 * rng.random()
                    rows.append(dict(alias=a, arm=f"{reg}_{arm}_{lab}_calc",
                                     tir=base + 8 * (x - 1.0) + (1.5 if arm == "cand" else 0),
                                     t70=2.0 + 4 * (x - 1.0), t54=0.4 + (x - 1.0), n=8000))
    S = pd.DataFrame(rows)
    W = pd.Series(1.0, index=aliases)
    dials = [O.KINDS["n"]("cand")]

    # announce for a DIFFERENT population: reindex gives all-NaN
    other = pd.Series(0.5, index=[f"z{i:03d}" for i in range(30)])
    try:
        O.Bed(S, W, other, dials)
    except KeyError as e:
        assert "0.0 %" in str(e) and "alias sort order" in str(e), str(e)
    else:
        raise AssertionError("a bed with 0 % announce coverage was built instead of raising")

    # control: the covering table must still build, or the check would break every caller
    good = pd.Series(rng.random(len(aliases)), index=aliases)
    bed = O.Bed(S, W, good, dials)
    assert bed.N == 30, bed.N


def test_partial_announce_miscoverage_is_reported_per_group():
    """Below the raise threshold, miscovered donors still sit at the median and their group is arbitrary.

    Review (via project) asked whether a 10 % gate catches PARTIAL miscoverage: 9 % missing concentrated
    at one end of the announcing distribution passes the gate and still misgroups those donors, because
    `fillna(median)` places every one of them at the median and the stress cut then falls among equal
    values. It cannot be caught by a threshold, so it is reported instead -- by weight, per group.

    Two controls, because a reporter that always fires and one that never fires both look like this one
    in a single-case test: a FULLY covered bed must report nothing, and the threshold must still be by
    WEIGHT (a few heavy donors missing matters more than many light ones, since the cut is on cumulative
    weight).
    """
    import numpy as np
    import pandas as pd
    from loopeval_analysis import one_setting as O

    rng = np.random.default_rng(7)
    aliases = [f"a{i:03d}" for i in range(40)]
    rows = []
    for a in aliases:
        for reg in O.REGS:
            for lab, x in (("n090", 0.90), ("n095", 0.95), ("n100", 1.00),
                           ("n105", 1.05), ("n110", 1.10)):
                for arm in ("pure", "cand"):
                    base = 60 + 20 * rng.random()
                    rows.append(dict(alias=a, arm=f"{reg}_{arm}_{lab}_calc",
                                     tir=base + 8 * (x - 1.0) + (1.5 if arm == "cand" else 0),
                                     t70=2.0 + 4 * (x - 1.0), t54=0.4 + (x - 1.0), n=8000))
    S = pd.DataFrame(rows)
    W = pd.Series(1.0, index=aliases)
    dials = [O.KINDS["n"]("cand")]

    # control 1: full coverage reports nothing
    full = pd.Series(rng.random(len(aliases)), index=aliases)
    bed = O.Bed(S, W, full, dials)
    assert bed.announce_missing_w == 0.0
    assert "ANNOUNCE MISCOVERAGE" not in O.format_rows(bed.rows("cand", "goals", n=5))

    # partial: 3 of 40 donors (7.5 % of weight) missing -- under the gate, so it must build AND report
    part = full.drop(aliases[:3])
    bed2 = O.Bed(S, W, part, dials)
    assert 0.0 < bed2.announce_missing_w <= 0.10, bed2.announce_missing_w
    txt = O.format_rows(bed2.rows("cand", "goals", n=5))
    assert "ANNOUNCE MISCOVERAGE" in txt, txt.splitlines()[:3]
    assert sum(v > 0 for v in bed2.announce_filled_by_group.values()) >= 1, bed2.announce_filled_by_group

    # control 2: the threshold is by WEIGHT -- 3 of 40 donors is 7.5 % by count but over 10 % by weight
    # if those donors are heavy, and must then raise
    Wh = W.copy()
    Wh[aliases[:3]] = 20.0
    try:
        O.Bed(S, Wh, part, dials)
    except KeyError as e:
        assert "% of this bed's weight" in str(e), str(e)
    else:
        raise AssertionError("heavy miscovered donors did not raise -- the threshold is not by weight")


def test_announce_fill_deciding_the_binding_group_raises():
    """The fill is only harmful when it changes the answer, so ask that rather than thresholding.

    Project's design (handoff 2026-12-19): a threshold cannot be the primary instrument here, because
    the harmful cases sit either side of every value it could take -- 4.80 % of a binding group's weight
    did damage on rep_v33, 2.75 % did not on review's bed, 10.8 % flipped a binding group on adaptive's.
    So the threshold is loosened to a 25 % catastrophic backstop and the real check re-places with the
    uncovered donors dropped, raising when the BINDING GROUP moves.

    The control is the first half: a bed where the fill changes nothing must still build and must say
    so. A guard that raised on any miscoverage would pass the second assertion and break every caller
    with a single missing donor.
    """
    import numpy as np
    import pandas as pd
    from loopeval_analysis import one_setting as O

    rng = np.random.default_rng(13)
    aliases = [f"a{i:03d}" for i in range(40)]

    def bed_for(t70_of, announce):
        rows = []
        for a in aliases:
            for reg in O.REGS:
                for lab, x in (("n090", 0.90), ("n095", 0.95), ("n100", 1.00),
                               ("n105", 1.05), ("n110", 1.10)):
                    for arm in ("pure", "cand"):
                        base = 60 + 20 * rng.random()
                        rows.append(dict(alias=a, arm=f"{reg}_{arm}_{lab}_calc",
                                         tir=base + 8 * (x - 1.0) + (1.5 if arm == "cand" else 0),
                                         t70=t70_of(a, reg, arm, x), t54=0.4 + (x - 1.0), n=8000))
        return O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=aliases), announce,
                     [O.KINDS["n"]("cand")])

    flat = lambda a, reg, arm, x: 2.0 + 4 * (x - 1.0)
    full = pd.Series(rng.random(len(aliases)), index=aliases)

    # control: miscoverage that changes nothing must build, and the block must say so
    b = bed_for(flat, full.drop(aliases[:2]))
    sens = b.announce_sensitivity("cand")
    assert sens is not None and not sens["changed"], sens
    assert "does not change the binding group" in O.format_rows(b.rows("cand", "goals", n=5))

    # and a fully covered bed reports no sensitivity line at all
    assert bed_for(flat, full).announce_sensitivity("cand") is None

    # harmful: the uncovered donors are the only ones with heavy lows, so dropping them moves which
    # group binds. Build it and require the raise.
    heavy = set(aliases[:6])
    def skew(a, reg, arm, x):
        t = 2.0 + 4 * (x - 1.0)
        return t + (6.0 if (a in heavy and reg == "fa" and arm == "cand") else 0.0)
    try:
        bed_for(skew, full.drop(sorted(heavy))).rows("cand", "goals", n=5)
    except KeyError as e:
        assert "decides the binding group" in str(e), str(e)
    else:
        # NOT `pass`. The construction demonstrably flips at this seed, so letting the positive case go
        # silent converts a future regression into green: a seed change, a cut change or a refactor that
        # stops it flipping would leave this test control-only and nobody would learn the raise had
        # stopped firing. That is the same shape as the unfailable check this guard replaced, one level
        # up -- the instrument built to catch it having a positive case allowed not to fire. (project)
        raise AssertionError(
            "the harmful construction stopped flipping the binding group, so the raise is untested -- "
            "rebuild the construction rather than deleting this assertion"
        )


def test_a_delta_below_its_column_resolution_is_labelled_flat_not_zero():
    """A placed delta of +0.00 on a column with no resolution is an absent result, not a null one.

    Adaptive's lesson 42, implemented once rather than twice. `wake_*` columns are per-DAY shares, so
    one step is 100/wake_days (2.4 to 5.0 points on 20 to 42 days) against 100/n for a sample share.
    On rep_v33 `wake_below70` printed `median 0.000 vs 0.000 (+0.000)` for every arm.

    Two controls. A column whose delta EXCEEDS its own step must print no note, or the marker fires on
    everything and says nothing. And a column a step guard does not apply to -- mean glucose, which is
    not a percentage -- must get NaN resolution and stay silent, because a wrong floor licenses exactly
    the reading it should block.
    """
    import numpy as np
    import pandas as pd
    from loopeval_analysis import one_setting as O

    rng = np.random.default_rng(23)
    aliases = [f"a{i:03d}" for i in range(30)]
    rows = []
    for a in aliases:
        for reg in O.REGS:
            for lab, x in (("n090", 0.90), ("n095", 0.95), ("n100", 1.00),
                           ("n105", 1.05), ("n110", 1.10)):
                for arm in ("pure", "cand"):
                    base = 60 + 20 * rng.random()
                    rows.append(dict(
                        alias=a, arm=f"{reg}_{arm}_{lab}_calc",
                        tir=base + 8 * (x - 1.0) + (1.5 if arm == "cand" else 0),
                        t70=2.0 + 4 * (x - 1.0), t54=0.4 + (x - 1.0),
                        n=8000, wake_days=25,
                        # one step of a 25-day share is 4.00 points. This moves by ~0.5: below it. It
                        # is also PINNED per donor (no dial term), so it is flat as well as unresolved.
                        wake_in_range=80.0 + (0.5 if arm == "cand" else 0.0),
                        # and this moves by 6 points: above it
                        wake_below70=5.0 - (6.0 if arm == "cand" else 0.0),
                        mean=160.0 - (1.0 if arm == "cand" else 0.0)))
    S = pd.DataFrame(rows)
    W = pd.Series(1.0, index=aliases)
    A = pd.Series(rng.random(len(aliases)), index=aliases)
    bed = O.Bed(S, W, A, [O.KINDS["n"]("cand")],
                extra=("wake_in_range", "wake_below70", "mean"))

    assert abs(bed.extra_resolution["wake_in_range"] - 4.0) < 1e-9, bed.extra_resolution
    assert np.isnan(bed.extra_resolution["mean"]), bed.extra_resolution

    txt = O.format_rows(bed.rows("cand", "goals", n=5))
    below = [l for l in txt.splitlines() if "wake_in_range" in l]
    above = [l for l in txt.splitlines() if "wake_below70" in l]
    mean_l = [l for l in txt.splitlines() if l.strip().startswith("mean ")]
    assert below and all("BELOW RESOLUTION" in l for l in below), below
    assert above and not any("BELOW RESOLUTION" in l for l in above), above
    assert mean_l and not any("BELOW RESOLUTION" in l for l in mean_l), mean_l

    # control 3 (adaptive's caveat, and the one that makes this more than a threshold): a column where
    # both arms GENUINELY sit at zero, on a measure with adequate resolution, must print a placed 0.00
    # and NOT `flat`. Resolution alone cannot tell the two apart -- a true shared zero is also below one
    # step -- so the guard requires the column to be flat across the dial as well.
    rows2 = []
    for a in aliases:
        for reg in O.REGS:
            for lab, x in (("n090", 0.90), ("n095", 0.95), ("n100", 1.00),
                           ("n105", 1.05), ("n110", 1.10)):
                for arm in ("pure", "cand"):
                    base = 60 + 20 * rng.random()
                    rows2.append(dict(
                        alias=a, arm=f"{reg}_{arm}_{lab}_calc",
                        tir=base + 8 * (x - 1.0) + (1.5 if arm == "cand" else 0),
                        t70=2.0 + 4 * (x - 1.0), t54=0.4 + (x - 1.0), n=8000, wake_days=25,
                        # moves with the dial for every donor, and both arms land on 0 at the placement
                        # moves across the dial for every donor (0 below x=1.00, rising above it), so
                        # the column is NOT flat -- and both arms read 0 at a placement near x=1.00.
                        truezero=max(0.0, 8.0 * (x - 1.00))))
    bed2 = O.Bed(pd.DataFrame(rows2), W, A, [O.KINDS["n"]("cand")], extra=("truezero",))
    assert bed2.extra_flat["truezero"] == 0.0, bed2.extra_flat
    tz = [l for l in O.format_rows(bed2.rows("cand", "goals", n=5)).splitlines() if "truezero" in l]
    assert tz and not any("BELOW RESOLUTION" in l for l in tz), tz


def test_dial_inert_finds_a_pinned_donor_without_being_told_the_mechanism():
    """A dial that stops moving some donors is detectable from identical outcomes alone.

    Loop Adaptive scales by clip(g*m_i, 0.5, 1.6), so at a low g the floor binds and the dial stops
    existing for the donors it binds for -- 18.07 % of rep_v33's weight at the placed g 0.697. The
    guard searched there anyway, so a setting can be found partly because the donors who would have
    objected stopped moving. `dial_inert` catches that from bit-equal outcomes between adjacent dial
    points, with no mechanism declaring itself.

    Two controls, and the second is the one that keeps it honest. A dial that moves every donor must
    report ~0, or the detector fires on everything. And a donor pinned at only ONE of two adjacent
    points is NOT detected -- that is the method's known lower-bound limit (against the real adp arms:
    expected 6.98 % at g080, reported 4.58 %), so the test pins the limit rather than pretending the
    figure is exact.
    """
    import numpy as np
    import pandas as pd
    from loopeval_analysis import one_setting as O

    rng = np.random.default_rng(31)
    aliases = [f"a{i:03d}" for i in range(40)]
    # a0xx < a008 are "floored" at the two lowest dial points: identical TIR at n090 and n095
    pinned_both = set(aliases[:8])
    pinned_one = set(aliases[8:12])      # identical at n090 only -- invisible by construction
    rows = []
    for a in aliases:
        base = 60 + 20 * rng.random()
        for reg in O.REGS:
            for lab, x in (("n090", 0.90), ("n095", 0.95), ("n100", 1.00),
                           ("n105", 1.05), ("n110", 1.10)):
                for arm in ("pure", "cand"):
                    xe = x
                    if arm == "cand" and a in pinned_both:
                        xe = max(x, 0.95)       # n090 and n095 collapse onto one value
                    if arm == "cand" and a in pinned_one:
                        xe = max(x, 0.925)      # only n090 is displaced; n095 stays its own
                    rows.append(dict(
                        alias=a, arm=f"{reg}_{arm}_{lab}_calc",
                        tir=base + 8 * (xe - 1.0) + (1.5 if arm == "cand" else 0),
                        t70=2.0 + 4 * (xe - 1.0), t54=0.4 + (xe - 1.0), n=8000))
    bed = O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=aliases),
                pd.Series(rng.random(len(aliases)), index=aliases), [O.KINDS["n"]("cand"),
                                                                     O.KINDS["n"]("pure")])

    got = bed.dial_inert("cand")
    assert abs(got["nat_n090"] - 8 / 40) < 1e-9, got        # the 8 pinned at both points
    assert abs(got["nat_n095"] - 8 / 40) < 1e-9, got
    # control 1: the far end of the dial moves everyone
    assert got["nat_n110"] == 0.0, got
    # control 2: the 4 pinned at only one point are NOT counted -- the documented lower bound
    assert got["nat_n090"] < 12 / 40, got
    # control 3: a dial that moves every donor reports nothing anywhere
    clean = bed.dial_inert("pure")
    assert max(clean.values()) == 0.0, clean


def _wake_bed(wake):
    """A bed whose only interesting column is `wake_in_range`, supplied as f(regime, x, arm)."""
    import numpy as np
    import pandas as pd
    from loopeval_analysis import one_setting as O

    rng = np.random.default_rng(7)
    aliases = [f"a{i:03d}" for i in range(30)]
    rows = []
    for a in aliases:
        base = 60 + 20 * rng.random()
        for reg in O.REGS:
            for lab, x in (("n090", 0.90), ("n095", 0.95), ("n100", 1.00),
                           ("n105", 1.05), ("n110", 1.10)):
                for arm in ("pure", "cand"):
                    rows.append(dict(
                        alias=a, arm=f"{reg}_{arm}_{lab}_calc",
                        tir=base + 8 * (x - 1.0) + (1.5 if arm == "cand" else 0),
                        t70=2.0 + 4 * (x - 1.0), t54=0.4 + (x - 1.0),
                        n=8000, wake_days=25, wake_in_range=wake(reg, x, arm)))
    return O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=aliases),
                 pd.Series(rng.random(len(aliases)), index=aliases),
                 [O.KINDS["n"]("cand")], extra=("wake_in_range",))


def _wake_marks(bed):
    """Which printed rows carry a flat / below-resolution marker, keyed by case and regime row."""
    from loopeval_analysis import one_setting as O

    out, cur = {}, None
    for line in O.format_rows(bed.rows("cand", "goals", n=5)).splitlines():
        t = line.strip()
        for c in ("central", "stress", "no entries"):
            if t.startswith(c):
                cur = c
        for g in ("stop", "partial", "full"):
            if t.startswith(g + " "):
                cur = g
        if "wake_in_range" in t:
            out[cur] = ("FLAT" in t) or ("BELOW RESOLUTION" in t)
    return out


def test_one_grid_point_moving_one_step_does_not_defeat_the_flat_guard():
    """An exact pinning test is defeated by a single grid point moving a single step (adaptive, D1).

    Two beds differing ONLY in `wake_in_range` at x = 1.05 print the identical line `+0.500`, and the
    delta in both is entirely a difference of pins -- a column taking two values one step apart has no
    more interpolable content than a pinned one. Under `max - min <= 1e-9` the first was marked on 6 of
    6 printed lines and the second on 0 of 6. `flat` is now one step of the column's own denominator.
    """
    pinned = _wake_bed(lambda r, x, arm: 80.0 + (0.5 if arm == "cand" else 0.0))
    jumped = _wake_bed(lambda r, x, arm: 80.0 + (0.5 if arm == "cand" else 0.0)
                       + (4.0 if abs(x - 1.05) < 1e-9 else 0.0))   # exactly one 25-day step
    assert pinned.extra_flat["wake_in_range"] == 1.0
    assert jumped.extra_flat["wake_in_range"] == 1.0, "a one-step jump still defeats the guard"
    assert _wake_marks(pinned) == _wake_marks(jumped), (_wake_marks(pinned), _wake_marks(jumped))
    assert all(_wake_marks(jumped).values())


def test_the_flat_marker_is_earned_on_the_rows_own_population():
    """The bed-level max must not be stamped on a group whose column sweeps (adaptive, D2).

    A column pinned in `fa` only, and sweeping 40 points across the dial in `t50` and `nat`, was
    labelled "NOT A NUMBER" on the all-`nat` central row, where the delta is +6.00 against a 4.00 step.
    A marker that fires on well-resolved responsive columns is one readers learn to skip.

    Control: a column that sweeps in EVERY regime must be marked nowhere, or the fix has merely moved
    the over-firing rather than removed it.
    """
    from loopeval_analysis import one_setting as O

    bed = _wake_bed(lambda r, x, arm: (80.0 + (0.5 if arm == "cand" else 0.0)) if r == "fa"
                    else (54.0 + 400 * (x - 1.0) + (6.0 if arm == "cand" else 0.0)))
    per = bed.extra_flat_by_regime
    assert per[("cand", "fa", "wake_in_range")] == 1.0
    assert per[("cand", "nat", "wake_in_range")] == 0.0
    m = _wake_marks(bed)
    assert m["no entries"] is True and m["stop"] is True, m     # whole-bed `fa`, and the `fa` row
    assert m["central"] is False and m["full"] is False, m      # whole-bed `nat`, where it sweeps
    assert m["stress"] is True, m                               # genuinely spans all three

    clean = _wake_bed(lambda r, x, arm: 54.0 + 400 * (x - 1.0) + (6.0 if arm == "cand" else 0.0))
    assert not any(_wake_marks(clean).values()), _wake_marks(clean)


def _shift_bed(n=60, relabel=1.05, real_gain=0.0, t70_floor=None):
    """Three arms on one bed: `c`, `d` = c with its dial RELABELLED IN THE BINDING REGIME ONLY, and
    `e` = c plus a real TIR gain.

    `d` is the case the matched comparison exists to catch, and it reproduces E91's shape rather than
    a simpler one. The relabel is applied to `fa` alone -- the regime that binds under "goals" -- so
    `d` is placed at a different setting from `c`, while in `nat` the two arms are LITERALLY THE SAME
    CURVE. So in `nat`: placement-to-placement they differ (the dial moved), and at matched t<70 the
    gap is exactly zero, because there is no mechanism to find. A bed where the relabel applies to
    every regime cannot show this at all -- the guard then places both arms at the same t<70 and the
    placement-to-placement delta is already 0.000, which is how the first version of this test failed.

    `e` carries +`real_gain` TIR at every dial point with c's t<70 unchanged, which is a mechanism. It
    is here so the test cannot pass by a method that returns zero for everything (AGENTS check 3).
    """
    rng = np.random.default_rng(1)
    rows = []
    base = {"fa": 1.5, "t50": 1.8, "nat": 2.5}
    slope = {"fa": 6.0, "t50": 4.0, "nat": 2.0}

    def curve(r, v, jit):
        return (60 + 5 * (r == "nat") + 20 * (v - 1) + 1, base[r] + jit + slope[r] * (v - 1) - .1)

    for i in range(n):
        a = f"p{i:02d}"
        jit = rng.normal(0, .2)
        for r in O.REGS:
            rows.append(dict(alias=a, arm=f"{r}_pure_n100_calc", tir=60 + 5 * (r == "nat"),
                             t70=base[r] + jit, t54=.3))
            for v, l in zip(*O.needs_dial("c").points[r]):
                tir, t70 = curve(r, v, jit)
                rows.append(dict(alias=a, arm=f"{r}_c_{l}_calc", tir=tir, t70=t70, t54=.3))
                dtir, dt70 = curve(r, v * (relabel if r == "fa" else 1.0), jit)
                rows.append(dict(alias=a, arm=f"{r}_d_{l}_calc", tir=dtir, t70=dt70, t54=.3))
                rows.append(dict(alias=a, arm=f"{r}_e_{l}_calc", tir=tir + real_gain,
                                 t70=t70 if t70_floor is None else max(t70, t70_floor), t54=.3))
    al = [f"p{i:02d}" for i in range(n)]
    return O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=al), pd.Series(np.linspace(0, 1, n), index=al),
                 [O.needs_dial("c"), O.needs_dial("d"), O.needs_dial("e")])


def test_matched_t70_reads_zero_for_a_relabelled_dial_and_the_real_gain_for_a_mechanism():
    """The E91 failure, as a known-answer test (LESSONS 25).

    In `nat`, `d` IS `c` -- same curve, no mechanism -- but its dial was relabelled in the regime that
    binds, so the guard places the two arms at different settings. `e` is `c` plus 3.0 TIR at every
    point at c's own t<70 -- all mechanism. A comparison that places each arm on the guard and
    differences it there cannot tell those two apart; a matched comparison must report ~0 for `d` and
    ~+3.0 for `e`.
    """
    bed = _shift_bed(real_gain=3.0)

    m = bed.matched("d", "c", reg="nat", metric="tir")
    assert m["status"] == "inside", m
    # The two arms are PLACED apart -- that is the whole premise. (The matched setting coincides with
    # d's placement here precisely because nat is the same curve in both arms, which is the point: the
    # match undoes the dial move exactly.)
    assert abs(m["xA"] - bed.place("c", "goals")) > 1e-3, \
        f"the relabel did not move the placement, so there is nothing to correct: {m}"
    assert abs(m["gap"]) < 0.05 and abs(m["gap_mean"]) < 0.05, \
        f"a dial relabelled in the binding regime must show no matched gap in nat, got {m}"

    g = bed.matched("e", "c", reg="nat", metric="tir")
    assert g["status"] == "inside", g
    assert abs(g["gap"] - 3.0) < 0.25 and abs(g["gap_mean"] - 3.0) < 0.25, \
        f"a +3.0 TIR mechanism must come back at +3.0, got {g}"

    # CONTROL that the placement-to-placement comparison really is the thing being corrected: on this
    # bed it must separate `d` from `c` even though there is nothing in nat to separate.
    cd = bed.compare("d", "c", case="central", bind="goals", metric="tir")
    assert abs(cd["d"]) > 0.2, (
        "the relabelled dial shows no placement-to-placement gap either, so this bed does not "
        f"reproduce the failure the matched comparison exists to catch: {cd}")

    # An arm compared with itself is the identity: same setting, exactly zero, whatever the dial.
    i = bed.matched("c", "c", reg="nat", metric="tir")
    assert i["xA"] == i["xB"] and i["gap"] == 0.0 and i["gap_mean"] == 0.0, i


def test_matched_t70_matches_the_guards_statistic_not_the_reported_one():
    """The low side must be matched on weighted-MEAN t<70, which is what `_passes` compares.

    Matching the weighted median instead reads a low side the placement never used. Here `d` and `c`
    have the same t<70 median in `nat` by construction (same curve) while the placement differs, so a
    median-matched control would move the dial by almost nothing and hand back the unmatched gap.
    The check: the matched setting must be the one where the MEAN agrees.
    """
    bed = _shift_bed(real_gain=0.0)
    m = bed.matched("d", "c", reg="nat", metric="tir")
    import numpy as _np
    xa = bed.place("d", "goals")          # unrounded: m["xA"] is rounded to 4 places for printing
    ta = float(_np.average(bed.value("d", "nat", "t70", xa), weights=bed.w))
    tb = float(_np.average(bed.value("c", "nat", "t70", m["xB"]), weights=bed.w))
    assert abs(m["xA"] - bed.place("c", "goals")) > 1e-3, "the arms are not placed apart on this bed"
    assert abs(ta - tb) < 1e-3, f"the matched setting does not equalize the weighted mean: {ta} vs {tb}"
    assert abs(m["t70_mean"] - ta) < 1e-4, m   # t70_mean is rounded to 4 places


def test_matched_t70_says_the_dial_is_exhausted_instead_of_printing_a_gap():
    """When `b` cannot reach `a`'s low side, the row must say so rather than report the distance.

    E91's no-entry row hit exactly this: `B`'s dial could not be turned down to `qZ240`'s t<70, and the
    gap it printed was the distance to the end of the dial, not a matched comparison.
    """
    bed = _shift_bed(real_gain=0.0, t70_floor=2.6)
    m = bed.matched("c", "e", reg="nat", metric="tir")
    assert m["status"] in ("below", "above"), f"the floor should exhaust e's dial: {m}"
    assert m["flags"] and "dial is exhausted" in m["flags"][0], m
    # and the unfloored version of the same bed must NOT raise the flag, or the flag says nothing
    ok = _shift_bed(real_gain=0.0).matched("c", "e", reg="nat", metric="tir")
    assert ok["status"] == "inside" and not ok["flags"], ok


def test_matched_flags_a_non_monotone_regime_instead_of_bisecting_into_one_root_of_several():
    """`match_x` bisects, which assumes t<70 rises with the dial. Where it does not, the end points
    still bracket the target and the status still reads "inside" -- the one way this method can be
    confidently wrong. It must say so.
    """
    rng = np.random.default_rng(1)
    rows = []
    base = {"fa": 1.5, "t50": 1.8, "nat": 2.5}
    slope = {"fa": 6.0, "t50": 4.0, "nat": 2.0}
    for i in range(60):
        a = f"p{i:02d}"
        jit = rng.normal(0, .2)
        for r in O.REGS:
            rows.append(dict(alias=a, arm=f"{r}_pure_n100_calc", tir=60 + 5 * (r == "nat"),
                             t70=base[r] + jit, t54=.3))
            for v, l in zip(*O.needs_dial("c").points[r]):
                t = base[r] + jit + slope[r] * (v - 1) - .1
                rows.append(dict(alias=a, arm=f"{r}_c_{l}_calc", tir=60 + 20 * (v - 1), t70=t, t54=.3))
                # `k` is genuinely NON-monotone in `nat`: t<70 rises to the middle of the dial and
                # falls again. A monotonically FALLING column is NOT a hazard any more -- `match_x`
                # takes its direction from the curve -- so the fixture has to be a turning point,
                # which is the case a bisection really cannot resolve to one root.
                tk = t if r != "nat" else base[r] + jit + slope[r] * (0.1 - abs(v - 1.0)) - .1
                rows.append(dict(alias=a, arm=f"{r}_k_{l}_calc", tir=60 + 20 * (v - 1), t70=tk, t54=.3))
    al = [f"p{i:02d}" for i in range(60)]
    bed = O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=al), pd.Series(np.linspace(0, 1, 60), index=al),
                [O.needs_dial("c"), O.needs_dial("k")])
    assert bed._rising("k", "nat").startswith("falls"), \
        f"the fixture is not non-monotone in nat, so this test shows nothing: {bed._rising('k', 'nat')!r}"

    m = bed.matched("c", "k", reg="nat", metric="tir")
    assert any("not strictly rising in nat" in f for f in m["flags"]), m
    # CONTROL: the regime where `k` IS monotone must not raise the flag, or it says nothing
    ok = bed.matched("c", "k", reg="fa", metric="tir")
    assert not any("not strictly rising" in f for f in ok["flags"]), ok
    # CONTROL: an arm that rises everywhere raises it in no regime
    cc = bed.matched("c", "c", reg="nat", metric="tir")
    assert not any("not strictly rising" in f for f in cc["flags"]), cc
    # CONTROL: `monotone()` must NOT stand in for it -- it reads a different curve. `k` falls in nat
    # on both, but the point is that the check used is the one over the bisected function.
    assert bed._rising("c", "nat") == "", bed._rising("c", "nat")
    # and a monotonically FALLING column is not flagged: direction comes from the curve, so `k` in a
    # regime where it simply decreases would be matchable. Here that regime is fa/t50, unchanged.
    assert bed._rising("k", "fa") == "", bed._rising("k", "fa")



def test_matched_names_the_unmatched_low_side_when_the_leader_carries_more_severe_lows():
    """Matching the weighted-mean t<70 matches ONE statistic, not the low side (E100, review's find).

    `f` leads `c` on TIR at any setting AND carries more t<54 at every setting. The matched row must
    say so and must carry the levels, because `AGENTS.md` asks for t<54 beside every result.
    """
    rng = np.random.default_rng(1)
    rows = []
    base = {"fa": 1.5, "t50": 1.8, "nat": 2.5}
    slope = {"fa": 6.0, "t50": 4.0, "nat": 2.0}
    for i in range(60):
        a = f"p{i:02d}"
        jit = rng.normal(0, .2)
        for r in O.REGS:
            rows.append(dict(alias=a, arm=f"{r}_pure_n100_calc", tir=60 + 5 * (r == "nat"),
                             t70=base[r] + jit, t54=.3))
            for v, l in zip(*O.needs_dial("c").points[r]):
                t = base[r] + jit + slope[r] * (v - 1) - .1
                rows.append(dict(alias=a, arm=f"{r}_c_{l}_calc", tir=60 + 20 * (v - 1), t70=t, t54=.20))
                # `f`: more TIR at the same t<70, and three times the severe lows
                rows.append(dict(alias=a, arm=f"{r}_f_{l}_calc", tir=63 + 20 * (v - 1), t70=t, t54=.60))
    al = [f"p{i:02d}" for i in range(60)]
    bed = O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=al), pd.Series(np.linspace(0, 1, 60), index=al),
                [O.needs_dial("c"), O.needs_dial("f")])

    m = bed.matched("f", "c", reg="nat", metric="tir")
    assert m["gap_mean"] > 2.5, f"the fixture must give `f` a real TIR lead, got {m}"
    assert any("HIGHER median t<54" in fl for fl in m["flags"]), m
    assert m["t54_A"] > m["t54_B"] and abs(m["t54_A"] - 0.60) < 1e-6, m

    # Read the other way round the flag must STILL fire -- it is about the leader, not about argument
    # order, and an implementation keyed on `a` rather than on the sign of the gap would pass one and
    # fail the other.
    r = bed.matched("c", "f", reg="nat", metric="tir")
    assert r["gap_mean"] < -2.5, r
    assert any("HIGHER median t<54" in fl for fl in r["flags"]), r
    assert any("`f` leads" in fl for fl in r["flags"]), r

    # CONTROL: two arms with the SAME t<54 raise no flag, or the flag says nothing about lows
    rows2 = [d for d in rows if "_f_" not in d["arm"]]
    for d in [d for d in rows if "_f_" in d["arm"]]:
        rows2.append({**d, "t54": .20})
    b2 = O.Bed(pd.DataFrame(rows2), pd.Series(1.0, index=al), pd.Series(np.linspace(0, 1, 60), index=al),
               [O.needs_dial("c"), O.needs_dial("f")])
    q = b2.matched("f", "c", reg="nat", metric="tir")
    assert q["gap_mean"] > 2.5 and not any("HIGHER median t<54" in fl for fl in q["flags"]), q


def test_matching_can_run_on_tir_and_refuses_to_compare_the_column_it_matched():
    """The dual reading: for a LOW-SIDE candidate, matching t<70 removes its benefit by construction,
    so the useful question is the other way round -- at matched TIR, does it cut lows?

    `f` is `c` with 3 TIR more at every setting and the same t<70, so matched on TIR it must sit at a
    LOWER setting and show less t<70. The sign of the matched function differs between the columns
    (TIR falls as the dial rises, t<70 rises), which is the one thing a generalization like this gets
    wrong silently -- so it is asserted, not assumed.
    """
    rng = np.random.default_rng(1)
    rows = []
    base = {"fa": 1.5, "t50": 1.8, "nat": 2.5}
    slope = {"fa": 6.0, "t50": 4.0, "nat": 2.0}
    for i in range(60):
        a = f"p{i:02d}"
        jit = rng.normal(0, .2)
        for r in O.REGS:
            rows.append(dict(alias=a, arm=f"{r}_pure_n100_calc", tir=60 + 5 * (r == "nat"),
                             t70=base[r] + jit, t54=.3))
            for v, l in zip(*O.needs_dial("c").points[r]):
                t = base[r] + jit + slope[r] * (v - 1) - .1
                rows.append(dict(alias=a, arm=f"{r}_c_{l}_calc", tir=60 + 20 * (v - 1), t70=t, t54=.3))
                rows.append(dict(alias=a, arm=f"{r}_f_{l}_calc", tir=61 + 20 * (v - 1), t70=t, t54=.3))
    al = [f"p{i:02d}" for i in range(60)]
    bed = O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=al), pd.Series(np.linspace(0, 1, 60), index=al),
                [O.needs_dial("c"), O.needs_dial("f")])

    m = bed.matched("c", "f", reg="nat", metric="t70", on="tir")
    assert m["on"] == "tir" and m["t70_mean"] is None, m
    assert m["status"] == "inside", m
    # `f` reaches `c`'s TIR at a lower setting, so it gets there with fewer lows: the gap c - f is positive
    assert m["xB"] < m["xA"] - 1e-3, f"matching on TIR should move `f` DOWN its dial: {m}"
    assert m["gap_mean"] > 0.05, f"`f` should reach the same TIR with less t<70: {m}"
    # the sign guard: a TIR match must not report every arm as non-rising
    assert not any("not strictly rising" in fl for fl in m["flags"]), m
    assert bed._rising("c", "nat", "tir") == "", bed._rising("c", "nat", "tir")

    # CONTROL: comparing the column just matched is zero by construction, and is refused rather than
    # returned -- a 0.000 there would read as "no difference".
    try:
        bed.matched("c", "f", reg="nat", metric="tir", on="tir")
    except KeyError as e:
        assert "zero by construction" in str(e), e
    else:
        raise AssertionError("matching and comparing the same column was allowed")


def test_matched_names_a_low_side_column_above_current_loop_even_when_both_arms_rise_together():
    """Review's extension: the relative flag makes the other ARM the reference, so it is silent when
    both arms rise together. Current Loop is the project's reference and `_passes`'s, and "above the
    arm the guard is bound to" needs no threshold.
    """
    rng = np.random.default_rng(1)
    rows = []
    base = {"fa": 1.5, "t50": 1.8, "nat": 2.5}
    slope = {"fa": 6.0, "t50": 4.0, "nat": 2.0}
    for i in range(60):
        a = f"p{i:02d}"
        jit = rng.normal(0, .2)
        for r in O.REGS:
            rows.append(dict(alias=a, arm=f"{r}_pure_n100_calc", tir=60 + 5 * (r == "nat"),
                             t70=base[r] + jit, t54=.10))
            for v, l in zip(*O.needs_dial("c").points[r]):
                t = base[r] + jit + slope[r] * (v - 1) - .1
                # BOTH arms carry 4x current Loop's t<54, and EQUALLY, so the relative flag is silent
                rows.append(dict(alias=a, arm=f"{r}_c_{l}_calc", tir=60 + 20 * (v - 1), t70=t, t54=.40))
                rows.append(dict(alias=a, arm=f"{r}_f_{l}_calc", tir=61 + 20 * (v - 1), t70=t, t54=.40))
    al = [f"p{i:02d}" for i in range(60)]
    bed = O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=al), pd.Series(np.linspace(0, 1, 60), index=al),
                [O.needs_dial("c"), O.needs_dial("f")])
    m = bed.matched("f", "c", reg="nat", metric="tir")
    assert not any("HIGHER median t<54" in f for f in m["flags"]), \
        f"the arms carry equal t<54, so the RELATIVE flag must be silent -- else this shows nothing: {m}"
    assert any("sit above current Loop" in f for f in m["flags"]), m
    tbl = m["above_current"]
    assert {r["arm"] for r in tbl} == {"c", "f"}, tbl
    assert all(r["column"] == "median t<54" or "t<54" in r["column"] for r in tbl), tbl
    assert any(abs(r["ratio"] - 4.0) < 1e-6 for r in tbl), tbl   # 0.40 against current Loop's 0.10
    # and ONE flag for the whole table, not one per entry -- a flag per exceedance fires everywhere
    assert sum("above current Loop" in f for f in m["flags"]) == 1, m["flags"]

    # CONTROL: arms at or below current Loop's t<54 raise nothing, or the flag says nothing
    rows2 = [{**d, "t54": .05} if "_pure_" not in d["arm"] else d for d in rows]
    b2 = O.Bed(pd.DataFrame(rows2), pd.Series(1.0, index=al), pd.Series(np.linspace(0, 1, 60), index=al),
               [O.needs_dial("c"), O.needs_dial("f")])
    q = b2.matched("f", "c", reg="nat", metric="tir")
    assert not any("above current Loop" in f for f in q["flags"]) and q["above_current"] == [], q


def test_matched_counts_resampled_placements_that_fall_off_the_replayed_grid():
    """review, 2026-12-19: for C56 the POINT placement sat 0.0043 above `sBN`'s replayed floor while a
    MAJORITY of resampled placements fell below it, so the entry could say nothing was extrapolated and
    be wrong about 166 of 300 resamples. `inA` tests the point placement only.
    """
    rng = np.random.default_rng(5)
    rows, al = [], [f"p{i:02d}" for i in range(60)]
    base = {"fa": 1.5, "t50": 1.8, "nat": 2.2}
    for i, a in enumerate(al):
        jit = rng.normal(0, .35)                     # wide, so resampled placements move a lot
        for r in O.REGS:
            rows.append(dict(alias=a, arm=f"{r}_pure_n100_calc", tir=60, t70=base[r] + jit, t54=.10))
            for v, l in zip(*O.needs_dial("c").points[r]):
                t = base[r] + jit + 6.0 * (v - 1) - .1
                rows.append(dict(alias=a, arm=f"{r}_c_{l}_calc", tir=60 + 20 * (v - 1), t70=t, t54=.10))
                rows.append(dict(alias=a, arm=f"{r}_d_{l}_calc", tir=60 + 20 * (v - 1), t70=t, t54=.10))
    bed = O.Bed(pd.DataFrame(rows), pd.Series(1.0, index=al),
                pd.Series(np.linspace(0, 1, 60), index=al), [O.needs_dial("c"), O.needs_dial("d")])
    m = bed.matched("c", "d", reg="nat", metric="tir", n=60)
    assert "resamples_off_grid" in m and "resamples_unplaced" in m and "resamples_used" in m, m
    assert m["resamples_used"] + m["resamples_unplaced"] == 60, m
    # the counters must be able to disagree with the point placement, which is what the finding was
    assert isinstance(m["resamples_off_grid"], int)
    if m["resamples_off_grid"]:
        assert any("fell OFF its replayed" in f for f in m["flags"]), m["flags"]

    # CONTROL: a bed whose guard places every resample comfortably mid-grid raises neither counter,
    # so a nonzero count above is a fact about the placement and not something the code always says.
    tight = [{**d, "t70": (1.0 if "_pure_" not in d["arm"] else 3.0)} for d in rows]
    bt = O.Bed(pd.DataFrame(tight), pd.Series(1.0, index=al),
               pd.Series(np.linspace(0, 1, 60), index=al), [O.needs_dial("c"), O.needs_dial("d")])
    q = bt.matched("c", "d", reg="nat", metric="tir", n=30)
    assert q["resamples_unplaced"] == 0, q
    assert not any("the guard admitted NO setting" in f for f in q["flags"]), q["flags"]
