import Testing
import Foundation
@testable import EvalCore

// What a per-local-hour multiplier lands on. The claim these tests exist to support is that
// TIDEPOOL-358 ADDED the donors who move and changed nothing for the donors who do not, so the first
// two tests are the ones that would fail if that claim were wrong.

@Suite("LocalClock")
struct LocalClockTests {

    /// A fixed-zone clock answers exactly as the `Calendar` code it replaced. Over a zone WITH a DST
    /// transition in the span, which is where arithmetic would diverge.
    @Test("Fixed zone agrees with Calendar through a DST transition")
    func fixedZoneAgreesWithCalendar() {
        let tz = TimeZone(identifier: "America/Chicago")!
        var cal = Calendar(identifier: .gregorian); cal.timeZone = tz
        let clock = LocalClock(zone: tz)
        // 2026-03-06 .. 2026-03-10 UTC spans the US spring-forward (2026-03-08).
        var t = Date(timeIntervalSince1970: 1_772_755_200)
        let end = t.addingTimeInterval(4 * 86_400)
        var sawSpringForward = false
        while t < end {
            #expect(clock.hour(at: t) == cal.component(.hour, from: t))
            let next = clock.nextHourBoundary(after: t)
            #expect(next > t, "the boundary must advance, or a splitter loops forever")
            let comps = cal.dateComponents([.year, .month, .day, .hour], from: t)
            let calNext = cal.date(byAdding: .hour, value: 1, to: cal.date(from: comps)!)!
            #expect(abs(next.timeIntervalSince(calNext)) < 1)
            if next.timeIntervalSince(t) != 3600 { sawSpringForward = true }
            t = t.addingTimeInterval(900)
        }
        // The control: this span really does contain the transition, so the agreement above is a
        // claim that could have failed rather than two identical easy paths.
        #expect(sawSpringForward, "no DST transition in the span -- the test proves less than it says")
    }

    /// A single recorded interval is the same clock as the fixed zone of that offset. This is the
    /// case that covers most of the pool (constant offset), and it is why no existing run moves.
    @Test("A constant recorded offset equals the fixed zone of that offset")
    func constantTimelineEqualsFixedZone() {
        for minutes in [-480.0, -300.0, 0.0, 60.0, 330.0] {
            let fixed = LocalClock(zone: TimeZone(secondsFromGMT: Int(minutes) * 60)!)
            let recorded = LocalClock(zone: .current, timeline: [[0, minutes]])
            #expect(!recorded.isFixedZone)
            var t = Date(timeIntervalSince1970: 1_765_000_000)
            for _ in 0..<(48 * 4) {
                #expect(recorded.hour(at: t) == fixed.hour(at: t), "offset \(minutes) at \(t)")
                t = t.addingTimeInterval(900)
            }
        }
    }

    /// The point of the change: a donor who moves gets each interval's own hours. Before this, the
    /// whole window read one zone (or the run was refused).
    @Test("A moving offset reads each interval's own hours")
    func movingOffsetReadsEachInterval() {
        let move = 1_765_000_000.0                     // the offset changes here: -360 -> +60
        let clock = LocalClock(zone: TimeZone(identifier: "UTC")!,
                               timeline: [[0, -360], [move, 60]])
        let before = Date(timeIntervalSince1970: move - 3600)
        let after = Date(timeIntervalSince1970: move + 3600)
        #expect(clock.offsetSeconds(at: before) == -360 * 60)
        #expect(clock.offsetSeconds(at: after) == 60 * 60)
        // Same UTC instant, seven hours apart on the person's clock, which is the whole quantity.
        let utc = LocalClock(zone: TimeZone(identifier: "UTC")!)
        #expect((clock.hour(at: before) - utc.hour(at: before) + 24) % 24 == 18)   // -6 h
        #expect((clock.hour(at: after) - utc.hour(at: after) + 24) % 24 == 1)      // +1 h
        // Before the first recorded interval the first offset still applies: a dose or a schedule
        // entry can precede the first CGM sample, and such a time must not read as UTC.
        #expect(clock.offsetSeconds(at: Date(timeIntervalSince1970: -1_000)) == -360 * 60)
    }

    /// A splitter walks an entry with `nextHourBoundary`; if it ever returned something not greater
    /// than its argument the walk would not terminate, and if it skipped the offset change-point a
    /// piece would carry the wrong hour's multiplier across the move.
    @Test("The boundary advances and stops at the offset change-point")
    func boundaryAdvancesAndStopsAtTheMove() {
        let move = 1_765_001_800.0                     // deliberately not on a local-hour boundary
        let clock = LocalClock(zone: .current, timeline: [[0, -360], [move, -240]])
        var t = Date(timeIntervalSince1970: move - 7200)
        var hitMove = false
        var steps = 0
        while t.timeIntervalSince1970 < move + 7200, steps < 100 {
            let next = clock.nextHourBoundary(after: t)
            #expect(next > t)
            #expect(next.timeIntervalSince(t) <= 3600 + 1e-6)
            if abs(next.timeIntervalSince1970 - move) < 1e-6 { hitMove = true }
            t = next
            steps += 1
        }
        #expect(hitMove, "walked past the offset change-point without stopping on it")
    }
}
