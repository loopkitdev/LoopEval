// LocalClock.swift — what local hour it was FOR THE PERSON, at an instant.
//
// Every per-local-hour feature (the ISF and needs hourly multipliers, the hourly target offsets) needs
// two things of a clock and nothing else: the local hour at an instant, and the next instant at which
// that hour changes. This gives both from either of the two things an export can tell us:
//
//   - a fixed `TimeZone`, from `--local-timezone` or the export's `scheduleTimeZoneIdentifier` —
//     answered through `Calendar`, so a DST transition inside the window is handled by the zone's own
//     rules rather than by arithmetic here;
//   - the person's RECORDED offset per interval (`therapy.json`'s `utcOffsetTimeline`, ETL v35), which
//     is the only form that answers for a donor who MOVED inside the window — a traveller, or a DST
//     change the record carries directly. 34 of 155 rep_v33 and 79 of 206 ice_v35 donors move, and
//     before this they were refused outright by the hourly flags (TIDEPOOL-358), because the
//     alternative on offer was one zone for a window in which no one zone is right.
//
// The two are NOT interchangeable and the order matters: `scheduleTimeZoneIdentifier` is where the
// pump's SCHEDULES are anchored, which for a traveller is not where the person was. Preferring it
// over the recorded offset is the defect of 2026-12-19 (simulator LESSONS 35) — it silently answered
// "what hour was it" with the country the pump was set up in. A caller that has both should build
// this from the timeline.
//
// A fixed-zone clock answers exactly as the `Calendar` code it replaced did, so no run that worked
// before this existed changes: the timeline form only ADDS the donors that used to be refused.

import Foundation

public struct LocalClock: Sendable {
    /// The zone used when there is no recorded offset timeline.
    public let zone: TimeZone
    /// Interval starts, epoch seconds, ascending. Empty = fixed zone.
    private let starts: [Double]
    /// Offset east of UTC in seconds, one per start. `offsets[0]` also applies BEFORE `starts[0]`:
    /// the export's first interval begins at the first sample, and a dose or a schedule entry can
    /// precede it.
    private let offsets: [Int]
    private let calendar: Calendar

    /// - Parameter timeline: rows of `[epoch seconds of the interval's start, offset MINUTES east of
    ///   UTC]`, as `therapy.json`'s `utcOffsetTimeline` is decoded for the low-response curve. Rows
    ///   are sorted here; a nil, empty or malformed timeline gives a fixed-zone clock.
    public init(zone: TimeZone, timeline: [[Double]]? = nil) {
        self.zone = zone
        var cal = Calendar(identifier: .gregorian)
        cal.timeZone = zone
        self.calendar = cal
        // Built per call on the hourly-multiplier path, so avoid the sort when the rows already
        // ascend, which they do from every producer here.
        let given = (timeline ?? []).filter { $0.count == 2 }
        let ascending = given.count < 2 || zip(given, given.dropFirst()).allSatisfy { $0[0] <= $1[0] }
        let rows = ascending ? given : given.sorted { $0[0] < $1[0] }
        self.starts = rows.map { $0[0] }
        self.offsets = rows.map { Int(($0[1] * 60).rounded()) }
    }

    /// True when this clock is one fixed zone — nothing was recorded per interval.
    public var isFixedZone: Bool { starts.isEmpty }

    /// Seconds east of UTC at `t`. For a fixed zone, the zone's own offset (so DST is the zone's).
    public func offsetSeconds(at t: Date) -> Int {
        guard !starts.isEmpty else { return zone.secondsFromGMT(for: t) }
        return offsets[index(at: t.timeIntervalSince1970)]
    }

    /// The local hour, 0...23.
    public func hour(at t: Date) -> Int {
        guard !starts.isEmpty else { return calendar.component(.hour, from: t) }
        let local = t.timeIntervalSince1970 + Double(offsetSeconds(at: t))
        return Int(floor(local.truncatingRemainder(dividingBy: 86_400).adding86400IfNegative() / 3600))
    }

    /// The next instant strictly after `t` at which `hour(at:)` can differ: the top of the next local
    /// hour, or the start of the next recorded interval, whichever comes first. Callers walk a
    /// schedule entry hour by hour with this, so it must always advance.
    public func nextHourBoundary(after t: Date) -> Date {
        guard !starts.isEmpty else {
            let comps = calendar.dateComponents([.year, .month, .day, .hour], from: t)
            guard let top = calendar.date(from: comps),
                  let next = calendar.date(byAdding: .hour, value: 1, to: top), next > t else {
                return t.addingTimeInterval(3600)
            }
            return next
        }
        let now = t.timeIntervalSince1970
        let local = now + Double(offsetSeconds(at: t))
        let intoHour = local.truncatingRemainder(dividingBy: 3600).adding3600IfNegative()
        var next = now + (3600 - intoHour)
        if next <= now { next = now + 3600 }
        let i = index(at: now)
        if i + 1 < starts.count, starts[i + 1] > now, starts[i + 1] < next {
            next = starts[i + 1]      // the offset itself moves before the hour does
        }
        return Date(timeIntervalSince1970: next)
    }

    /// Index of the last interval starting at or before `t`, or 0 when `t` precedes the first.
    private func index(at t: Double) -> Int {
        var lo = 0, hi = starts.count - 1, found = 0
        while lo <= hi {
            let mid = (lo + hi) / 2
            if starts[mid] <= t { found = mid; lo = mid + 1 } else { hi = mid - 1 }
        }
        return found
    }
}

private extension Double {
    func adding86400IfNegative() -> Double { self < 0 ? self + 86_400 : self }
    func adding3600IfNegative() -> Double { self < 0 ? self + 3600 : self }
}
