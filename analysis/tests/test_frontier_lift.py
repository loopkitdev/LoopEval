"""frontier: lift on the t<54 guard axis and lift70 on the t<70 target axis.

One copy of the geometry, parameterized by the low-side column (TIDEPOOL-331). These tests pin the
two properties that matter: the t<54 lift is UNCHANGED (the ledger's numbers must stay comparable),
and lift70 can rank arms differently from lift, which is the whole reason the card exists.

Run: python3 -m pytest analysis/tests/test_frontier_lift.py   (or execute directly)
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import pandas as pd

from loopeval_analysis import frontier as F


def _ref():
    """A reference sweep where the two low-side axes disagree in SHAPE, not just in scale.

    t54 is near-flat across the sweep (rare events, little signal) while t70 climbs steadily --
    which is the real situation the card is about: ranking on t54 ranks on a quantity that barely
    moves. Ordered by multiplier, as the polyline requires.
    """
    return pd.DataFrame({
        "multiplier": [0.8, 0.9, 1.0, 1.1, 1.2],
        "TIR":        [60.0, 63.0, 66.0, 68.0, 69.0],
        "t54":        [0.30, 0.32, 0.34, 0.36, 0.40],
        "t70":        [1.20, 1.80, 2.50, 3.40, 4.50],
    })


def test_t54_lift_is_unchanged_by_the_refactor():
    """The guard-axis number must not move: published ledger lifts are on this axis."""
    ref = _ref()
    # Computed through the new _lift parameterization; compare against the geometry done by hand.
    got = F.lift(ref, 67.0, 0.30)
    P, span = F._ref_polyline(ref, "t54")
    q = np.array([67.0, 0.30]) / span
    best = min(
        np.hypot(*(q - (a / span + np.clip(np.dot(q - a / span, (b - a) / span)
                                           / np.dot((b - a) / span, (b - a) / span), 0, 1) * ((b - a) / span))))
        for a, b in zip(P[:-1], P[1:]))
    assert abs(abs(got) - best) < 1e-9
    assert got > 0                      # less t<54 than the reference at that TIR: better side


def test_lift70_uses_the_t70_axis():
    ref = _ref()
    # A point with reference-typical t<54 but much lower t<70 than the sweep offers at that TIR.
    assert F.lift70(ref, 66.0, 1.0) > 0
    assert F.lift70(ref, 66.0, 4.0) < 0
    # The two axes are different numbers for the same arm -- not interchangeable. Take a point OFF
    # the curve on both axes: an on-curve point reads 0.0 on either, so comparing two of those
    # compares two zeros and passes no matter what the code does.
    assert abs(F.lift(ref, 67.5, 0.31) - F.lift70(ref, 67.5, 2.00)) > 1e-6


def test_the_two_axes_can_rank_arms_differently():
    """The reason for the card: an arm can win on the guard and lose on the target.

    Arm A buys TIR while letting t<70 rise; arm B holds t<70 down. On the near-flat t<54 axis A
    looks the better of the two; on t<70 the order reverses. If this could not happen, adding
    lift70 would be hygiene rather than a correction.
    """
    ref = _ref()
    cand = pd.DataFrame({
        "mechanism":  ["A", "A", "B", "B"],
        "multiplier": [1.0, 1.1, 1.0, 1.1],
        "TIR":        [69.0, 70.0, 67.0, 68.0],
        "t54":        [0.30, 0.31, 0.36, 0.38],
        "t70":        [4.20, 4.80, 1.60, 1.90],
    })
    tab = F.summarize_mechanisms(ref, cand).set_index("mechanism")
    assert tab.loc["A", "lift_mean"] > tab.loc["B", "lift_mean"], "A should win on the guard axis"
    assert tab.loc["B", "lift70_mean"] > tab.loc["A", "lift70_mean"], "B should win on the target axis"
    # summarize_mechanisms sorts by the TARGET axis when it is present.
    assert F.summarize_mechanisms(ref, cand).iloc[0]["mechanism"] == "B"


def test_lift70_columns_absent_rather_than_nan_without_t70():
    """A missing t<70 must not render as a measured-and-neutral column of NaN."""
    ref = _ref().drop(columns=["t70"])
    cand = pd.DataFrame({"mechanism": ["A"], "multiplier": [1.0], "TIR": [67.0], "t54": [0.30],
                         "t70": [2.0]})
    out = F.add_lift(ref, cand)
    assert "lift" in out.columns
    assert "lift70" not in out.columns
    assert "lift70_mean" not in F.summarize_mechanisms(ref, cand).columns


def test_clamp_flag_works_on_both_axes():
    ref = _ref()
    _, c_in = F.lift(ref, 66.0, 0.34, detail=True)
    _, c_out = F.lift(ref, 90.0, 0.34, detail=True)
    assert not c_in and c_out
    _, c70_in = F.lift70(ref, 66.0, 2.50, detail=True)
    _, c70_out = F.lift70(ref, 90.0, 2.50, detail=True)
    assert not c70_in and c70_out


if __name__ == "__main__":
    for f in (test_t54_lift_is_unchanged_by_the_refactor, test_lift70_uses_the_t70_axis,
              test_the_two_axes_can_rank_arms_differently,
              test_lift70_columns_absent_rather_than_nan_without_t70,
              test_clamp_flag_works_on_both_axes):
        f(); print("ok", f.__name__)
