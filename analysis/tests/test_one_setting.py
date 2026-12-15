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


if __name__ == "__main__":
    for f in (test_goals_rule_binds_no_entries, test_stress_rule_ignores_whole_bed_cases, test_rows_at_one_setting_and_burden, test_non_monotone_guard_still_places):
        f(); print("ok", f.__name__)
