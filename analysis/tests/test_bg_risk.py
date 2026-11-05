"""Guard the Kovatchev risk constants (scoring.bg_risk): LBGI / HBGI.
Run: python3 -m pytest analysis/tests/test_bg_risk.py   (or execute directly)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from loopeval_analysis.scoring import bg_risk, RISK_ZERO_BG, outcome_stats


def r(g):
    lo, hi = bg_risk(g); return float(lo + hi)


def test_zero_at_112_5():
    g = np.arange(40.0, 400.01, 0.05); lo, hi = bg_risk(g)
    assert abs(g[(lo + hi).argmin()] - RISK_ZERO_BG) < 0.2


def test_range_edges_equal_risk():
    # the scale's defining symmetry: the two ends of 70-180 carry the same risk
    assert abs(r(70) - r(180)) < 0.1 and abs(r(70) - 7.8) < 0.05


def test_reference_values():
    for g, want in ((40, 36.4), (54, 18.5), (100, 0.5), (250, 22.4), (400, 57.0)):
        assert abs(r(g) - want) < 0.1, (g, r(g))


def test_halves_disjoint_and_clipped():
    lo, hi = bg_risk(np.array([30.0, 40.0, 112.5, 400.0, 500.0]))
    assert (lo * hi == 0).all()
    assert lo[0] == lo[1] and hi[3] == hi[4]          # clipped to the CGM range 40-400


def test_outcome_stats_carries_both():
    import pandas as pd
    s = outcome_stats(pd.Series([60.0, 112.5, 250.0]))
    lo, hi = bg_risk(np.array([60.0, 112.5, 250.0]))
    assert abs(s["lbgi"] - lo.mean()) < 1e-12 and abs(s["hbgi"] - hi.mean()) < 1e-12


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); print("ok", k)
