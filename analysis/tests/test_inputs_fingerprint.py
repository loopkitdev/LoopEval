"""inputs_fingerprint / inputs_diff: a changed input file must show, and an unstamped trace must not read as "same"."""
import pytest
from loopeval_analysis.scoring import inputs_fingerprint, inputs_diff


def tr(trigger="aa", binary="b1", host="h1", extra=None):
    return {"inputs": {"dataDirFiles": {"glucose.json": "g1", "low_response_trigger.json": trigger},
                       "argFiles": dict(extra or {}), "host": host, "binarySha256": binary}}


def test_same_inputs_same_fingerprint_and_empty_diff():
    assert inputs_fingerprint(tr()) == inputs_fingerprint(tr())
    assert inputs_diff(tr(), tr()) == []


def test_refit_trigger_file_shows_in_both():
    a, b = tr(trigger="aa"), tr(trigger="bb")
    assert inputs_fingerprint(a)["inputs_sha"] != inputs_fingerprint(b)["inputs_sha"]
    assert inputs_diff(a, b) == ["dir:low_response_trigger.json: differs"]


def test_binary_host_and_one_sided_file():
    d = inputs_diff(tr(extra={"/x/outages.csv": "o1"}), tr(binary="b2", host="h2"))
    assert d == ["arg:outages.csv: only in first", "binary: differs", "host: h1 vs h2"]


def test_command_line_file_matched_by_base_name_across_directories():
    assert inputs_diff(tr(extra={"/pool_a/p1/disruptions.csv": "d"}), tr(extra={"/pool_b/p1/disruptions.csv": "d"})) == []


def test_unstamped_trace_is_not_same():
    assert inputs_fingerprint({}) == {"inputs_sha": "", "binary_sha": "", "host": ""}
    with pytest.raises(ValueError):
        inputs_diff({}, tr())
