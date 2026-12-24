"""ETL v44: loop_offline rows for the window's edges (TIDEPOOL-386)."""
from loopeval_analysis.tidepool.etl import _edge_gaps

M = 60000
S, E = 1_000 * M, 2_000 * M


def test_head_and_tail():
    assert _edge_gaps([S + 300 * M, S + 305 * M, S + 310 * M], S, E) == [(S, S + 300 * M), (S + 310 * M, E)]


def test_dose_record_before_first_decision_is_evidence():
    decisions = [S + 300 * M, E - 5 * M]; doses = [S + 10 * M]
    assert _edge_gaps(decisions, S, E) == [(S, S + 300 * M)]
    assert _edge_gaps(decisions + doses, S, E) == []


def test_evidence_outside_the_window_is_ignored():
    assert _edge_gaps([S - 200 * M, E + 50 * M], S, E) == [(S, E)]


def test_no_evidence_is_one_gap():
    assert _edge_gaps([], S, E) == [(S, E)]


def test_covered_edges_no_gap():
    assert _edge_gaps([S + 5 * M, E - 5 * M], S, E) == []
