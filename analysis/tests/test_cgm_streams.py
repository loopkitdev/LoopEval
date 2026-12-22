"""cgm_streams.select: the sensor-run timeline, and the cases that must NOT become runs.

The timeline exists so a sensor change WITHIN one device family is datable. A family string cannot do
it -- two successive Dexcom G7s are both `Dexcom_G7` -- and the per-sensor label can, but it carries a
serial and never leaves the process. The runs are named `type#index`, which is the file's existing
convention for every other name it emits.

Each test below has a control that fires the other branch, because a run timeline that simply never
splits would pass the first test and say nothing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from loopeval_analysis.tidepool import cgm_streams as cs


def _mk(start_ms, n, label, kind="Dexcom", base=120.0, step_ms=300_000):
    """n readings 5 min apart under one label, values wobbling so correlations are defined."""
    return [(start_ms + i * step_ms, base + (i % 7), label, kind) for i in range(n)]


def _runs(report):
    return [d for d in report if d["kind"] == "sensor_run"]


def test_successive_same_family_labels_become_separate_runs():
    """The case the timeline is for: one person's G7 replaced twice, no two ever concurrent."""
    r = (_mk(0, 200, "Dexcom_G7_AAA")
         + _mk(200 * 300_000, 200, "Dexcom_G7_BBB")
         + _mk(400 * 300_000, 200, "Dexcom_G7_CCC"))
    kept, report, summary = cs.select(r, [])
    runs = _runs(report)
    assert len(kept) == len(r), "successive sensors never conflict, so nothing may be dropped"
    assert [d["sensors"] for d in runs] == ["Dexcom#1", "Dexcom#2", "Dexcom#3"]
    assert summary["sensor_runs"] == 3


def test_no_label_reaches_the_report():
    """Labels carry device serials. The report is exported; the label must not be in any field."""
    r = _mk(0, 200, "Dexcom_G7_SERIAL123") + _mk(200 * 300_000, 200, "Dexcom_G7_SERIAL456")
    _, report, _ = cs.select(r, [])
    blob = repr(report)
    assert "SERIAL123" not in blob and "SERIAL456" not in blob
    assert _runs(report), "and the rows it does emit are not empty"


def test_single_sensor_still_gets_a_run():
    """Before this, a donor with no conflict hour had no device record anywhere in its export."""
    _, report, summary = cs.select(_mk(0, 500, "Dexcom_G7_AAA"), [])
    runs = _runs(report)
    assert len(runs) == 1 and runs[0]["sensors"] == "Dexcom#1"
    assert summary["conflict_hours"] == 0, "the point is this donor has no conflict at all"


def test_a_mirror_of_one_sensor_is_not_a_second_run():
    """HealthKit copies the same samples seconds later; union-find must fold them into one sensor."""
    a = _mk(0, 300, "Dexcom_G7_AAA")
    b = [(t + 30_000, v, None, "com.apple.HealthKit") for t, v, _, _ in a]
    _, report, summary = cs.select(a + b, [])
    assert len(_runs(report)) == 1, "a mirror must not look like a sensor change"
    assert summary["sensors"] == 1


def test_control_concurrent_sensors_still_conflict():
    """The control: two sensors worn at once must stay a two_sensors hour, not become runs.

    Without this, a timeline that split on every label change would pass every test above while
    destroying the conflict resolution the module exists for.
    """
    x = _mk(0, 300, "Dexcom_G7_AAA", base=120.0)
    y = [(t, v, l, "Abbott") for t, v, l, _ in _mk(150_000, 300, "Abbott_Libre3_ZZZ", base=160.0)]
    _, report, summary = cs.select(x + y, [])
    assert summary["conflict_hours"] > 0, "concurrent sensors 40 mg/dL apart must conflict"
    assert any(d["kind"] == "two_sensors" for d in report)


def test_a_gap_filled_by_another_source_returns_to_the_SAME_index():
    """A label-less app stream covering a gap is not concurrent, so conflict resolution never sees it.

    It should come back as three runs over two sensors, and crucially the third run must reuse
    `Dexcom#1` rather than becoming `Dexcom#2`: the index names a PHYSICAL SENSOR, not a period. So
    for any consumer, distinct names is a sensor count and row count is a period count, and the two
    are different numbers. This is also the edge case most likely to inflate run counts on real data,
    so it is pinned at three.
    """
    a = _mk(0, 200, "Dexcom_G7_AAA") + _mk(400 * 300_000, 200, "Dexcom_G7_AAA")
    hk = [(t, v, None, "com.apple.HealthKit") for t, v, _, _ in _mk(200 * 300_000, 200, "x")]
    _, report, summary = cs.select(a + hk, [])
    runs = _runs(report)
    assert [d["sensors"] for d in runs] == [
        "Dexcom#1", "com.apple.HealthKit#1 (unlabeled)", "Dexcom#1"]
    assert summary["sensors"] == 2, "two sensors, three periods -- not the same number"


def test_control_rapid_alternation_does_not_inflate_runs():
    """Two labels interleaving sub-cadence must go through conflict resolution, not become runs."""
    x = [(i * 150_000, 120 + (i % 5), "Dexcom_G7_AAA" if i % 2 == 0 else "Dexcom_G7_BBB", "Dexcom")
         for i in range(400)]
    _, report, summary = cs.select(x, [])
    assert summary["conflict_hours"] > 0, "alternating concurrent labels are a conflict"
    assert len(_runs(report)) <= 3, "and must not emit a run per alternation"


def test_control_empty_input_is_not_a_run():
    """The early-return path must carry the same summary keys as the normal one."""
    kept, report, summary = cs.select([], [])
    assert kept == [] and _runs(report) == []
    assert summary["sensor_runs"] == 0, "the empty path must not omit the key the normal path adds"
