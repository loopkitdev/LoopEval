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

from loopeval_analysis.low_placement import (approach_table, premise_check,
                                              HOLDS, FAILS, UNKNOWN)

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


def _direct(donors, per_arm, arm_band, ref_band, arm_block, ref_block):
    """Arms built straight as approach tables, bypassing `synth`.

    Review's method, and the reason it matters: no generator can plant a discontinuity or a filter
    matching everything, so a verdict here is about `premise_check` and nothing else. Both of
    `synth`'s early bugs were invisible in the verdict.
    """
    rows = []
    for d in range(donors):
        for arm, bands, blocks in (("arm", arm_band, arm_block), ("ref", ref_band, ref_block)):
            for k in range(per_arm):
                rows.append(dict(donor=f"p{d}", arm=arm, depth=0.0, hour=0,
                                 band=bands[k % len(bands)], block=blocks[k % len(blocks)]))
    return pd.DataFrame(rows)


def test_dead_zone_cannot_say_holds():
    """One approach per donor per arm, in opposite bands AND opposite blocks.

    The most extreme disagreement a table can express -- and with one approach each the within-donor
    permutation is a coin flip that swaps them, so the null contains the observed value by
    construction and `fails` is UNREACHABLE at any alpha. The first published version returned
    `holds` here on both axes at observed 1.000, p 1.000 (review, 2026-12-20). `min_attainable_p`
    is the guard: rule 3 applied to the verdict rather than to the data.
    """
    t = _direct(1, 1, ["<30"], ["62-+"], ["night 00-05"], ["day 08-21"])
    r = {x.axis: x for x in premise_check(t, "ref", n_perm=400, seed=0).itertuples()}
    assert r["band"].state == UNKNOWN, r["band"]
    assert r["block"].state == UNKNOWN, r["block"]
    assert r["band"].min_attainable_p > 0.05


FIVE_BANDS = ["<30", "30-43", "43-53", "53-62", "62-+"]


def _sampled(donors, per_arm, bands=FIVE_BANDS, seed=7):
    """Identical arms whose bands are SAMPLED, not cycled.

    `_direct` cycles `k % len(bands)`, giving every donor exactly the same count in every band -- no
    sampling noise at all, which is not what a real table looks like and makes the probe far easier to
    detect. The sampled case is the one a donor produces, so it is the one the control uses.

    **For the n=400 behaviour read `test_probe_is_demanding_not_broken`, not a number here.** An
    earlier version of this docstring quoted "0 of 6 seeds at n=400" -- six PERMUTATION seeds on ONE
    table, which is precisely the one-table measurement the test below disowns, sitting in the helper
    a reader meets first (review, 2026-12-20). The quantity that varies is the LAYOUT.
    """
    rng = np.random.default_rng(seed)
    rows = []
    for d in range(donors):
        for arm in ("arm", "ref"):
            for _ in range(per_arm):
                rows.append(dict(donor=f"p{d}", arm=arm, depth=0.0, hour=0,
                                 band=str(rng.choice(bands)), block="day 08-21"))
    return pd.DataFrame(rows)


def test_probe_is_demanding_not_broken():
    """`detects_probe` must be able to return True, or every `holds` becomes `cannot tell`.

    **Measured over LAYOUTS, not one table.** The first version asserted detection at 40 donors x 10
    approaches from a single table and passed -- on a two-band layout, which is the optimistic case.
    Spread over five sampled bands, certification at n=400 is near a coin flip ACROSS LAYOUTS: 5 of
    10 here, at n=800 10 of 10. So n=800 is the number to quote and n=400 is the number that must not
    be quoted as a threshold.

    **The readings that preceded this were all the same mistake**, which is worth more than the number:
    review measured one table at six permutation seeds and got 4 of 6; I measured one table at six
    seeds twice and got 6 of 6, then 0 of 6. None of us was resampling the LAYOUT, which is the
    quantity that varies -- so review's 4 of 6 was a lucky draw near the answer rather than a
    measurement of it (their own correction, 2026-12-20), and my two were extremes of the same error.
    A one-table measurement returns whichever answer it likes, including the right one.

    Without this control a probe that always returned False would look like a conservative guard --
    and an earlier version did exactly that, injecting the shift into the FIRST k rows so it landed
    in a few donors where the within-donor null reproduces it. **It failed in the direction that looks
    like caution, which is the direction nobody audits.**
    """
    big = [premise_check(_sampled(40, 20, seed=ts), "ref", n_perm=400, seed=0) for ts in range(4)]
    assert all(r[r.axis == "band"].detects_probe.iloc[0] for r in big), \
        "n=800 must certify on every layout, else `holds` is effectively unreachable"
    assert all(r[r.axis == "band"].state.iloc[0] == HOLDS for r in big)

    small = [premise_check(_sampled(40, 10, seed=ts), "ref", n_perm=400, seed=0) for ts in range(10)]
    rate = sum(bool(r[r.axis == "band"].detects_probe.iloc[0]) for r in small)
    assert 2 <= rate <= 8, (
        f"n=400 certified on {rate}/10 layouts. DETERMINISTIC -- the layout seeds are fixed and the "
        f"permutation seed is 0, so this band is a tolerance for future change, NOT protection "
        f"against sampling, and it cannot fail intermittently. (Seeded from entropy it would fail "
        f"about 2 % of runs at a true rate near 0.5, teaching the re-run habit that hides a real "
        f"failure.) The documented claim is that n=400 is UNRELIABLE; 0 or 10 would mean the "
        f"docstring's n=800 guidance is wrong in one direction or the other.")


def test_power_comes_from_approaches_per_donor():
    """Not from donor count, because the permutation is within donor.

    2 donors x 8 approaches detects maximal separation; 4 x 4 -- more donors, fewer each, same total
    -- is the case the first version missed at p 0.055. Both review's prior and mine were that donor
    count would bind.
    """
    few_deep = _direct(2, 8, ["<30"] * 8, ["62-+"] * 8, ["day 08-21"], ["day 08-21"])
    r = {x.axis: x for x in premise_check(few_deep, "ref", n_perm=400, seed=0).itertuples()}
    assert r["band"].state == FAILS, r["band"]


if __name__ == "__main__":
    for fn in (test_identical_arms_hold_on_both_axes, test_injected_depth_shift_fails_on_band_only,
               test_injected_hour_shift_fails_on_block_only, test_detection_floor_is_inside_the_grid,
               test_dead_zone_cannot_say_holds, test_probe_is_demanding_not_broken,
               test_power_comes_from_approaches_per_donor):
        fn()
        print(f"ok  {fn.__name__}")
