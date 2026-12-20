"""low_placement: the rule-9 premise check must be able to say holds, fails, and cannot tell.

Run: python3 -m pytest analysis/tests/test_low_placement.py   (or execute directly)

These are rule-3 controls, not unit tests: a function whose verdict has only ever been seen as one
value is not one to ship. They put a known answer into the input and require it back, on BOTH axes
and in BOTH directions, and they locate the detection floor INSIDE the grid rather than at its edge
(a floor at the smallest step tested is indistinguishable from no measurement).

Both of the first two versions of the generator below were broken in ways the verdict could not
reveal -- a planted discontinuity that put every approach in one band, then a `k % 100 < deep_frac*100`
filter that with 30 approaches matched every one of them. In both the depth axis read 0.000 for an
injected shift as readily as for identical arms. The comments on each are kept: a control that cannot
fail is the failure this module exists to prevent, and it happened twice inside the control itself.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import pandas as pd

from loopeval_analysis.low_placement import approach_table, premise_check, HOLDS, FAILS

DAYS, PER_DAY, STEP = 120, 288, 5.0


def synth(rng, n_app, deep_frac, night_frac, days=DAYS):
    """A series whose approaches land at chosen depths and hours.

    The fall is SMOOTH at a chosen rate: the rate sets both the trend at the crossing of 90 and the
    projection's minimum, so `deep_frac` really moves the depth mix. A discontinuity here (the first
    version stepped 140 -> 95) makes the trend at the crossing the jump's, identical whatever the
    rate, and every projected minimum lands in one band.
    """
    t = np.arange(days * PER_DAY, dtype=float) * STEP
    bg = np.full(len(t), 140.0)
    hours = ((t / 60.0) % 24).astype(int)
    used = []
    for k in range(n_app):
        d = int(rng.integers(0, days))
        hr = int(rng.integers(0, 6)) if k < int(n_app * night_frac) else int(rng.integers(8, 22))
        i = d * PER_DAY + hr * 12
        if i < 20 or i + 60 >= len(t) or any(abs(i - u) < 40 for u in used):
            continue
        used.append(i)
        # Per 5-min sample. -14 gives trend -2.8/min at the crossing (projection ~42), -6 gives
        # -1.2/min (projection ~68) -- which still clears the -1/min gate, so both kinds appear.
        # `rng.random() < deep_frac`, NOT `k % 100 < int(deep_frac*100)`: with n_app below 100 the
        # modulo form makes every approach deep and deep_frac has no effect at all.
        rate = -14.0 if rng.random() < deep_frac else -6.0
        for j in range(24):
            bg[i + j] = max(40.0, 140.0 + rate * j)
        for j in range(24, 48):
            bg[i + j] = min(140.0, bg[i + 23] + 4.0 * (j - 23))
    return pd.DataFrame({"bg": bg, "t_min": t, "hour": hours})


def _check(arm_kw, ref_kw, donors=40, seed=0, n_perm=400):
    rng = np.random.default_rng(seed)
    series = {}
    for d in range(donors):
        series[(f"p{d:02d}", "ref")] = synth(rng, **ref_kw)
        series[(f"p{d:02d}", "arm")] = synth(rng, **arm_kw)
    tab = approach_table(series)
    res = premise_check(tab, reference="ref", n_perm=n_perm, seed=seed)
    return {r.axis: r for r in res.itertuples()}, tab


BASE = dict(n_app=30, deep_frac=0.40, night_frac=0.30)


def test_identical_arms_hold_on_both_axes():
    """POSITIVE control: identical arms, ~1150 approaches each. Anything but `holds` is a false alarm."""
    r, tab = _check(BASE, BASE)
    assert tab.groupby("arm").size().min() > 800, "too few approaches for the control to mean anything"
    assert r["band"].state == HOLDS, r["band"]
    assert r["block"].state == HOLDS, r["block"]


def test_injected_depth_shift_fails_on_band_only():
    """NEGATIVE control, depth: an INJECTED shift (not a scaling, which shrinks the spread with it).
    The module must say `fails` on band and `holds` on block -- localising the axis is the point."""
    r, _ = _check(dict(BASE, deep_frac=0.70), BASE)
    assert r["band"].state == FAILS, r["band"]
    assert r["block"].state == HOLDS, r["block"]
    assert abs(r["band"].signed_diff) > 0.2


def test_injected_hour_shift_fails_on_block_only():
    """NEGATIVE control, hours: the mirror image. Without this the two axes could be transposed."""
    r, _ = _check(dict(BASE, night_frac=0.60), BASE)
    assert r["block"].state == FAILS, r["block"]
    assert r["band"].state == HOLDS, r["band"]


def test_detection_floor_is_inside_the_grid():
    """The smallest detectable shift must be bracketed BY the grid, not sit at its edge.

    Measured at 40 donors / ~1150 approaches per arm / 400 permutations: holds at a +0.03 shift of
    the deep fraction, fails at +0.04. Quote the floor with the n it was measured at -- it is a
    property of the sample size, not of the module.
    """
    held, failed = [], []
    for f in (0.41, 0.42, 0.43, 0.44, 0.45):
        r, _ = _check(dict(BASE, deep_frac=f), BASE, seed=1)
        (failed if r["band"].state == FAILS else held).append(round(f - 0.40, 2))
    assert held, f"nothing held: the floor is below the grid, so it is not located (failed={failed})"
    assert failed, f"nothing failed: the floor is above the grid (held={held})"
    assert max(held) < min(failed), f"not monotone in the shift: held={held} failed={failed}"


if __name__ == "__main__":
    for fn in (test_identical_arms_hold_on_both_axes, test_injected_depth_shift_fails_on_band_only,
               test_injected_hour_shift_fails_on_block_only, test_detection_floor_is_inside_the_grid):
        fn()
        print(f"ok  {fn.__name__}")
