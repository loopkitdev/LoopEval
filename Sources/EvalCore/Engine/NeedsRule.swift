// NeedsRule.swift — E68c (frontier): a per-person insulin-needs factor recomputed periodically from the trailing CGM
// the candidate's own Loop has seen, as a deployed Loop would compute it.
//
// Every `periodHours` from the replay start (the first decision at or after start + k·period, k = 0, 1, ...), from the
// trailing `windowDays` of CGM before that decision: field CGM before the replay start (`pre`, loaded by the CLI) and the
// replay's own counterfactual CGM after it.
//   5-min bins aligned to the Unix epoch, each the mean of its readings. A bin is a meal-like rise when it is >= 30 mg/dL
//   above the minimum of the previous 12 bins (at least 6 present) and the slope over the last 5 bins is >= 1.5 mg/dL/min.
//   A bin is quiet when no rise is within the 4 h before it (or none is in view). Bins from 5 h before the window feed the
//   rise test only.
//   t70 = % of window bins < 70; qmean = mean of quiet window bins (nil with <= minQuiet of them).
//   needs = clip(1 + a (qmean - m0)/100 - c (t70 - t0) + d, lo, hi); 1.00 when qmean is nil.
// Applied as the needs dial (basal x n, ISF and CR / n), relative to --candidate-insulin-needs; a step at each recompute.

import Foundation

public struct NeedsRule: Codable, Sendable {
    public var windowDays: Double = 7
    public var periodHours: Double = 24
    public var a: Double = 0.1
    public var m0: Double = 150
    public var c: Double = 0.01
    public var t0: Double = 5
    public var d: Double = 0
    public var lo: Double = 0.85
    public var hi: Double = 1.10
    public var minQuiet: Int = 50
    public var preCsv: String? = nil
    /// Set by the CLI, not read from JSON.
    public var baseNeeds: Double = 1
    public var pre: [Sample] = []

    public struct Sample: Codable, Sendable { public var t: Date; public var bg: Double
        public init(t: Date, bg: Double) { self.t = t; self.bg = bg } }

    enum CodingKeys: String, CodingKey {
        case windowDays = "window_days", periodHours = "period_hours", a, m0, c, t0, d, lo, hi, minQuiet = "min_quiet", preCsv = "pre_csv"
    }
    public init() {}
    public init(from dec: Decoder) throws {
        let k = try dec.container(keyedBy: CodingKeys.self)
        windowDays = try k.decodeIfPresent(Double.self, forKey: .windowDays) ?? 7
        periodHours = try k.decodeIfPresent(Double.self, forKey: .periodHours) ?? 24
        a = try k.decodeIfPresent(Double.self, forKey: .a) ?? 0.1
        m0 = try k.decodeIfPresent(Double.self, forKey: .m0) ?? 150
        c = try k.decodeIfPresent(Double.self, forKey: .c) ?? 0.01
        t0 = try k.decodeIfPresent(Double.self, forKey: .t0) ?? 5
        d = try k.decodeIfPresent(Double.self, forKey: .d) ?? 0
        lo = try k.decodeIfPresent(Double.self, forKey: .lo) ?? 0.85
        hi = try k.decodeIfPresent(Double.self, forKey: .hi) ?? 1.10
        minQuiet = try k.decodeIfPresent(Int.self, forKey: .minQuiet) ?? 50
        preCsv = try k.decodeIfPresent(String.self, forKey: .preCsv)
    }

    /// `pre_csv`: lines "unix_seconds,mg/dL" (a header line is skipped).
    public static func loadPre(_ path: String) throws -> [Sample] {
        let txt = try String(contentsOfFile: path, encoding: .utf8)
        var out: [Sample] = []
        for line in txt.split(separator: "\n") {
            let f = line.split(separator: ",")
            guard f.count >= 2, let s = Double(f[0]), let v = Double(f[1]) else { continue }
            out.append(Sample(t: Date(timeIntervalSince1970: s), bg: v))
        }
        return out.sorted { $0.t < $1.t }
    }

    /// (needs, qmean, t70) from `samples` (any order, any span) for a decision at `t`.
    public func compute(at t: Date, samples: [Sample]) -> (needs: Double, qmean: Double?, t70: Double) {
        let w0 = t.timeIntervalSince1970 - windowDays * 86400, e0 = w0 - 5 * 3600, e1 = t.timeIntervalSince1970
        let b0 = Int(floor(e0 / 300)), b1 = Int(floor((e1 - 1e-6) / 300)), wb = Int(floor(w0 / 300))
        let n = b1 - b0 + 1
        guard n > 0 else { return (1, nil, 0) }
        var sum = [Double](repeating: 0, count: n), cnt = [Int](repeating: 0, count: n)
        for s in samples {
            let x = s.t.timeIntervalSince1970
            guard x >= e0, x < e1, s.bg.isFinite else { continue }
            let i = Int(floor(x / 300)) - b0
            guard i >= 0, i < n else { continue }
            sum[i] += s.bg; cnt[i] += 1
        }
        let r = (0..<n).map { cnt[$0] > 0 ? sum[$0] / Double(cnt[$0]) : Double.nan }
        var lastRise: Int? = nil
        var qs = 0.0, qn = 0, below = 0, present = 0
        for i in 0..<n {
            var lo12 = Double.infinity, k = 0
            for j in Swift.max(0, i - 12)..<i where r[j].isFinite { lo12 = Swift.min(lo12, r[j]); k += 1 }
            let slope = i >= 5 && r[i].isFinite && r[i - 5].isFinite ? (r[i] - r[i - 5]) / 25 : Double.nan
            let rise = r[i].isFinite && k >= 6 && r[i] - lo12 >= 30 && slope.isFinite && slope >= 1.5
            if rise { lastRise = i }
            guard b0 + i >= wb, r[i].isFinite else { continue }
            present += 1; if r[i] < 70 { below += 1 }
            let quiet = lastRise.map { i - $0 >= 48 } ?? true
            if quiet { qs += r[i]; qn += 1 }
        }
        let t70 = present > 0 ? 100 * Double(below) / Double(present) : 0
        guard qn > minQuiet else { return (1, nil, t70) }
        let qm = qs / Double(qn)
        let v = Swift.min(hi, Swift.max(lo, 1 + a * (qm - m0) / 100 - c * (t70 - t0) + d))
        return (v, qm, t70)
    }

    /// `c` (built at baseNeeds) moved to needs factor `n`: basal x r, ISF / r, CR / r.
    public func withNeeds(_ cfg: EvalConfig, _ n: Double) -> EvalConfig {
        guard n != baseNeeds else { return cfg }
        var x = cfg
        let r = n / baseNeeds
        x.basalRateMultiplier *= r
        x.sensitivityMultiplier *= 1.0 / r
        x.carbRatioMultiplier *= 1.0 / r
        return x
    }
}
