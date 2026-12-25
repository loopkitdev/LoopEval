"""An override with no end record is ended from the pump's scheduled rate (ETL v45)."""
import bisect
from loopeval_analysis.tidepool import etl

H = 3_600_000
BASE = lambda t: 1.0


def _run(ivals, srcs, stubs):
    return etl._shorten_open_override_ends("u", ivals, srcs, BASE, sorted(stubs))


def _stubs(t0, t1, rate, step=H):
    return [(t, rate) for t in range(t0, t1, step)]


def test_open_override_ends_at_first_run_of_readings_at_the_schedule():
    # x0.75 from hour 10 with no end record, exported to hour 300; the pump is at 0.75 until hour 40, at 1.0 after.
    iv = [(10 * H, 300 * H, {"basal_sf": 0.75})]
    out = _run(iv, ["next"], _stubs(11 * H, 40 * H, 0.75) + _stubs(40 * H, 300 * H, 1.0))
    assert out[0][1] == 40 * H


def test_control_override_still_running_is_left_alone():
    iv = [(10 * H, 300 * H, {"basal_sf": 0.75})]
    out = _run(iv, ["next"], _stubs(11 * H, 300 * H, 0.75))
    assert out[0][1] == 300 * H


def test_two_stray_readings_at_the_schedule_do_not_end_it():
    iv = [(10 * H, 300 * H, {"basal_sf": 0.75})]
    st = _stubs(11 * H, 300 * H, 0.75)
    st[20] = (st[20][0], 1.0); st[21] = (st[21][0], 1.0)
    assert _run(iv, ["next"], st)[0][1] == 300 * H


def test_recorded_end_is_never_shortened():
    iv = [(10 * H, 300 * H, {"basal_sf": 0.75})]
    st = _stubs(11 * H, 40 * H, 0.75) + _stubs(40 * H, 300 * H, 1.0)
    for src in ("dur", "mod"):
        assert _run(iv, [src], st)[0][1] == 300 * H


def test_factor_too_close_to_one_is_left_alone():
    iv = [(10 * H, 300 * H, {"basal_sf": 0.9})]
    assert _run(iv, ["next"], _stubs(11 * H, 300 * H, 1.0))[0][1] == 300 * H


def test_no_reading_at_the_factor_needs_a_pump_known_to_follow_overrides():
    # Nothing recorded while the open override was on. Alone, readings at the schedule prove nothing (a pump whose
    # records never carry the factor looks the same), so the end stands...
    open_iv = (500 * H, 800 * H, {"basal_sf": 0.75})
    after = _stubs(540 * H, 800 * H, 1.0)
    assert _run([open_iv], ["next"], after)[0][1] == 800 * H
    # ...but with an earlier override of this person, end recorded, whose readings sit at its factor, it is shortened.
    seen = (10 * H, 20 * H, {"basal_sf": 0.5})
    out = _run([seen, open_iv], ["dur", "next"], _stubs(11 * H, 20 * H, 0.5) + _stubs(20 * H, 500 * H, 1.0) + after)
    assert out[0][1] == 20 * H and out[1][1] == 540 * H
    # ...and not when that earlier override's readings ignore its factor.
    out = _run([seen, open_iv], ["dur", "next"], _stubs(11 * H, 500 * H, 1.0) + after)
    assert out[1][1] == 800 * H


def test_quantized_short_records_near_the_schedule_count_as_off():
    # h22's shape: short records whose rate is rounded to pump pulses read 1.05-1.12 of the schedule, not 1.00.
    iv = [(10 * H, 300 * H, {"basal_sf": 0.75})]
    st = _stubs(11 * H, 40 * H, 0.75) + [(40 * H, 1.12), (41 * H, 1.07), (42 * H, 1.05), (43 * H, 0.67), (44 * H, 1.07)]
    assert _run(iv, ["next"], st)[0][1] == 40 * H


def test_through_the_caller_with_segment_starts_as_the_only_evidence():
    # An automatic-bolus user can have no zero-duration marker at all; the scheduled segments' starts still speak.
    iv = [(10 * H, 300 * H, {"basal_sf": 0.75}, "next")]
    basal = [{"startDate": "1970-01-01T00:00:00.000Z", "value": 1.0}]
    ev = _stubs(11 * H, 40 * H, 0.75) + _stubs(40 * H, 300 * H, 1.0)
    assert etl._extend_missing_override_ends("u", iv, basal, [], 400 * H, evidence=ev)[0][1] == 40 * H
    assert etl._extend_missing_override_ends("u", iv, basal, [], 400 * H)[0][1] == 300 * H
