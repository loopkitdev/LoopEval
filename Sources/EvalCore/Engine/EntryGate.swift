// EntryGate.swift — C50 (frontier): switch the candidate's configuration by the person's own meal-entry rate.
//
// Signal: carb entries (grams > 0) the candidate sees (after --candidate-carb-keep-fraction thinning; none under
// --no-carb-entries), one per meal (revisions count once), by ENTRY time, over the trailing `windowDays`:
//   rate = entries with entryDate in [max(t - window, replay start), t] / clamp(t - replay start, 1 d, window).
// Strictly causal. Pre-start carb history is not counted.
// State: "entries" (the base flags) or "auto" (the base flags plus `auto`). Switch to auto when rate < threshold,
// back when rate >= threshold + hysteresis; the first decision starts in auto only if its rate is already below.
// The needs factor in `auto.insulinNeeds` is absolute (replaces --candidate-insulin-needs) and ramps linearly over
// `rampHours` (0 = step); every other auto option switches at the next decision.

import Foundation

public struct EntryGate: Codable, Sendable {
    public var windowDays: Double = 3
    public var thresholdPerDay: Double = 1.0
    public var hysteresis: Double = 0.25
    public var rampHours: Double = 0
    public var auto: Auto = Auto.defaults
    /// The base config's --candidate-insulin-needs (1 when unset). Set by the CLI, not read from JSON.
    public var baseNeeds: Double = 1

    public struct Auto: Codable, Sendable {
        public var insulinNeeds: Double? = nil
        public var gbaf: Bool? = nil
        public var uamMinutes: Double? = nil
        public var dynisfMultHigh: Double? = nil
        public var primer: Primer? = nil
        public static let defaults = Auto(insulinNeeds: 0.76, gbaf: true, uamMinutes: 30, dynisfMultHigh: 0.8,
                                          primer: Primer(mgdl: 20, slope: 1.0, rise: 15))
        enum CodingKeys: String, CodingKey {
            case insulinNeeds = "insulin_needs", gbaf, uamMinutes = "uam_minutes", dynisfMultHigh = "dynisf_mult_high", primer
        }
    }
    public struct Primer: Codable, Sendable {
        public var mgdl: Double
        public var slope: Double? = nil
        public var rise: Double? = nil
    }

    enum CodingKeys: String, CodingKey {
        case windowDays = "window_days", thresholdPerDay = "threshold_per_day", hysteresis, rampHours = "ramp_hours", auto
    }
    public init() {}
    /// Missing top-level keys take the defaults above; a given `auto` block replaces the default one (its missing
    /// keys mean "no change").
    public init(from d: Decoder) throws {
        let c = try d.container(keyedBy: CodingKeys.self)
        windowDays = try c.decodeIfPresent(Double.self, forKey: .windowDays) ?? 3
        thresholdPerDay = try c.decodeIfPresent(Double.self, forKey: .thresholdPerDay) ?? 1.0
        hysteresis = try c.decodeIfPresent(Double.self, forKey: .hysteresis) ?? 0.25
        rampHours = try c.decodeIfPresent(Double.self, forKey: .rampHours) ?? 0
        auto = try c.decodeIfPresent(Auto.self, forKey: .auto) ?? Auto.defaults
    }

    /// The base config with the auto options applied, needs unchanged.
    public func autoOptions(_ base: EvalConfig) -> EvalConfig {
        var x = base
        if let g = auto.gbaf { x.glucoseBasedApplicationFactor = g }
        if let u = auto.uamMinutes { x.uamProjectionMinutes = u }
        if let m = auto.dynisfMultHigh { x.dynIsfMultHigh = m }
        if let p = auto.primer {
            x.primerMgdl = p.mgdl
            if let s = p.slope { x.primerSlope = s }
            if let r = p.rise { x.primerRise = r }
        }
        return x
    }

    /// `c` (built at baseNeeds) moved to needs factor `n`, as the needs dial does: basal ×r, ISF ÷r, CR ÷r.
    public func withNeeds(_ c: EvalConfig, _ n: Double) -> EvalConfig {
        guard n != baseNeeds else { return c }
        var x = c
        let r = n / baseNeeds
        x.basalRateMultiplier *= r
        x.sensitivityMultiplier *= 1.0 / r
        x.carbRatioMultiplier *= 1.0 / r
        return x
    }

    /// Entries per day at `t` (see the header).
    public func rate(at t: Date, carbs: [EvalCarbEntry], start: Date) -> Double {
        let w = windowDays * 86400
        let lo = Swift.max(t.addingTimeInterval(-w), start)
        var keys = Set<String>()
        for c in carbs where c.entryDate >= lo && c.entryDate <= t && c.quantity.doubleValue(for: .gram) > 0 {
            keys.insert(c.revisionKey ?? String(Int(c.startDate.timeIntervalSince1970)))
        }
        let days = Swift.min(windowDays, Swift.max(1.0, t.timeIntervalSince(start) / 86400))
        return Double(keys.count) / days
    }
}
