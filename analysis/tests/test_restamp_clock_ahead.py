"""A CGM reading stamped just after the loop cycle it triggered is restamped to 1 s before it (ETL v46)."""
from loopeval_analysis.tidepool import etl

M = 60_000
T0 = 1_780_000_000_000


def _g(*rows):
    return [dict({"startDate": etl._iso(T0 + t), "quantity": v}, **extra) for t, v, extra in rows]


def _times(glucose):
    return [etl._iso_to_ms(x["startDate"]) - T0 for x in glucose]


def test_reading_stamped_after_its_cycle_is_restamped():
    # readings at 0, 5, 10 min; the 10-min reading (150) is stamped 4 s after the cycle that Loop anchored on 150
    g = _g((0, 100, {}), (5 * M, 120, {}), (10 * M + 4000, 150, {}))
    out, n = etl._restamp_clock_ahead(g, [(T0 + 10 * M, 150.0)])
    assert n == 1 and _times(out) == [0, 5 * M, 10 * M - 1000]


def test_control_cycle_anchored_on_the_reading_before_it_changes_nothing():
    g = _g((0, 100, {}), (5 * M, 120, {}), (10 * M + 4000, 150, {}))
    out, n = etl._restamp_clock_ahead(g, [(T0 + 10 * M, 120.0)])
    assert n == 0 and _times(out) == [0, 5 * M, 10 * M + 4000]


def test_anchor_that_is_not_the_next_reading_changes_nothing():
    g = _g((0, 100, {}), (5 * M, 120, {}), (10 * M + 4000, 150, {}))
    out, n = etl._restamp_clock_ahead(g, [(T0 + 10 * M, 135.0)])
    assert n == 0


def test_next_reading_more_than_a_minute_later_is_left_alone():
    g = _g((0, 100, {}), (5 * M, 120, {}), (11 * M + 1000, 150, {}))
    out, n = etl._restamp_clock_ahead(g, [(T0 + 10 * M, 150.0)])
    assert n == 0


def test_reading_with_a_received_date_is_left_alone():
    g = _g((0, 100, {}), (5 * M, 120, {}), (10 * M + 4000, 150, {"receivedDate": etl._iso(T0 + 20 * M)}))
    out, n = etl._restamp_clock_ahead(g, [(T0 + 10 * M, 150.0)])
    assert n == 0


def test_restamp_never_moves_a_reading_before_the_one_before_it():
    # one-minute stream: the reading before sits 500 ms before the cycle, so decision - 1 s would reorder
    g = _g((0, 100, {}), (10 * M - 500, 120, {}), (10 * M + 4000, 150, {}))
    out, n = etl._restamp_clock_ahead(g, [(T0 + 10 * M, 150.0)])
    assert n == 0 and _times(out) == [0, 10 * M - 500, 10 * M + 4000]


def test_two_cycles_cannot_both_claim_one_reading():
    g = _g((0, 100, {}), (10 * M + 4000, 150, {}))
    out, n = etl._restamp_clock_ahead(g, [(T0 + 10 * M, 150.0), (T0 + 10 * M + 2000, 150.0)])
    assert n == 1 and _times(out) == [0, 10 * M - 1000]


def test_flat_glucose_takes_the_nearer_reading():
    # both neighbours within 2 mg/dL of the anchor: the later one is restamped only when it is the nearer
    g = _g((0, 100, {}), (5 * M, 148.2, {}), (10 * M + 4000, 150, {}))
    assert etl._restamp_clock_ahead(g, [(T0 + 10 * M, 150.0)])[1] == 1
    g = _g((0, 100, {}), (5 * M, 150, {}), (10 * M + 4000, 150, {}))
    assert etl._restamp_clock_ahead(g, [(T0 + 10 * M, 150.0)])[1] == 0
