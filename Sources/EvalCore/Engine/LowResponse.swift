// LowResponse.swift — re-generate the low-driven upward response in a counterfactual.
//
// Field ICE carries everything that pushed glucose back up BECAUSE it went low: rescue carbs (mostly
// unlogged) and the body's own rebound. A replay that inherits them hands a candidate that PREVENTS the low a
// rebound it never earned. The research workflow subtracts the field's low responses from the substrate (a
// cleaned data dir) and, with this model, adds them back only where the COUNTERFACTUAL itself goes low.
//
// Each counterfactual step: with the counterfactual CGM under `gateBg` and no response started within
// `refractoryMin`, a response starts with probability h = logistic(beta · z),
//   z = [1, (85 - CGM)/10, -trend (mg/dL/min over 15 min), IOB / scheduled basal (U / U/h), night (local 00-06)].
// Its size (g-equivalent) is drawn from `doses`; its glucose effect is grams × CSF(at start) × kernel, where
// `kernel` is the per-minute rate per (g × CSF) on a 5-min grid starting at the response start. Draws come from
// a seeded generator, so a run is reproducible. When this model is on, the engine's counter-regulation term
// should be off: the response already includes the physiological rebound.

import Foundation

public struct LowResponseModel: Codable, Sendable {
    public var beta: [Double]            // [one, below85, falling, iobn, night]
    public var gateBg: Double            // no response at/above this counterfactual CGM
    public var refractoryMin: Double
    public var kernel: [Double]          // per-minute rate per (g × CSF), 5-min resolution
    public var doses: [Double]           // empirical response sizes (g-equivalent) to draw from
    public var seed: UInt64
    /// Gated subtraction: the field's own detected low responses. Each is kept with weight
    /// w = min(1, h(counterfactual state) / hField), decided at its start from the counterfactual,
    /// and the rest, (1 - w) of its effect, is removed. At identity w = 1, so the field is unchanged.
    public var fieldEvents: [FieldEvent]? = nil
    /// false = no stochastic add-back (gated subtraction only). nil = on.
    public var addBack: Bool? = nil
    /// true = the depth term is beta[1] * max(0, (85 - CGM)/10): no penalty above 85, so anticipation decides there.
    public var depthRelu: Bool? = nil
    /// Depth stops growing below this CGM: depth = min(depth, (85 - depthFloor)/10). Treatment rates level off in deep lows.
    public var depthFloor: Double? = nil
    /// How soon: + a * (p0 - P)/10 with projected glucose P = CGM + horizonMin * trend - ISF * IOB + CSF * COB
    /// (the candidate's own IOB and announced COB, scheduled ISF / CR: what the person's app shows).
    public var anticipation: Anticipation? = nil
    /// The hours `night` is true for, on the donor's local clock, as a half-open [start, end).
    /// Default 0..<6, the window `beta[4]` was fitted on. `Curve` carries its OWN window
    /// (dayStartHour 7 / dayEndHour 22, so night is 22..<7) because its push curves were measured on
    /// that one; the two are not interchangeable and neither may be moved to match the other without
    /// refitting what reads it. State it here rather than inheriting whichever window the code path
    /// you landed on happens to use (research, 2026-12-17). Wrapping windows are allowed: start 22,
    /// end 7 means 22:00-07:00.
    public var nightStartHour: Double? = nil
    public var nightEndHour: Double? = nil
    /// Glucose effect per gram-equivalent (mg/dL), replacing the app's CSF (ISF / CR): the person's real response
    /// strength. With it, `kernel` should integrate to 1.
    public var mgdlPerGram: Double? = nil
    /// - highSuppress × max(0, (CGM - 100)/10): nobody treats a low at 180.
    public var highSuppress: Double? = nil
    /// Overcorrection: grams × (1 + overcorrect × max(0, 80 - CGM)/20), clipped to 3...80 g.
    public var overcorrect: Double? = nil
    /// Expected-value difference form: no draws and no field events. Every step adds h(counterfactual) × meanSize
    /// and removes h(field) × meanSize, each convolved with `kernel` (hazards capped at one start per refractory
    /// period). Needs no detection of the field's own responses, and is exactly zero at identity.
    public var expected: Bool? = nil
    public var meanSize: Double? = nil
    /// HIGH-side mirror (research): the same machinery for defenses that pull glucose DOWN from highs (walks, glucosuria
    /// beyond GE, unlogged corrections). Features mirror: depth = max(0, (CGM - pivot)/10), trend enters as +trend,
    /// anticipation as a·(P - p0)/10, highSuppress suppresses BELOW 140, and the effect is subtracted. pivot default 180.
    public var mirror: Bool? = nil
    public var pivot: Double? = nil
    /// Effect per unit of size = scheduled ISF (insulin-like defenses: unlogged or regenerated corrections) instead of CSF.
    public var useISF: Bool? = nil

    /// Rate form (defense v2, ice's per-person field traits): the defense is an ICE rate, not hazard × size.
    /// r(state) = max(k · max(0, onset − proj), push if 70 ≤ CGM < 100 and trend ≤ −1) mg/dL/h, with
    /// proj = CGM − isf · (IOB − iobBase), clamped at proj ≥ onset − maxDepth. Expected mode only: each step adds
    /// r(counterfactual) − r(field), spread by `kernel` (which should integrate to 1).
    public var hinge: Hinge? = nil
    /// Event-state defense (opt-in, TIDEPOOL-221): the person treats ONCE per approach, when glucose projected
    /// `horizonMin` ahead (CGM + horizon x 15-min trend) first passes their trigger level tau ~ N(level, sigma), then
    /// not again until the projection is back above level + resetAbove. Expected first-passage form, per arm: the
    /// probability treated so far this episode is Phi((level - running min of the projection) / sigma); each rise of it
    /// starts that fraction of a treatment of `sizeMgdl` (mg/dL in total, spread by `kernel`). Each step adds the
    /// counterfactual's treatment mass minus the field's (from the engine's field samples), so zero at identity.
    /// Unlike a rate curve, a counterfactual that passes the trigger where the field did not gets a whole treatment.
    /// Takes precedence over `curve` and `hinge`.
    /// Guaranteed severe-low rescue (opt-in, TIDEPOOL-221), added to whichever form is active: when the
    /// counterfactual is below `level` AND below the field by more than `margin` (a low the field did not have, so
    /// its ICE carries no rescue for it), the person treats with `grams` of carbs (x the step's CSF, spread by
    /// `kernel`), at most once per `refractoryMin`. Zero at identity (counterfactual == field).
    public var severe: Severe? = nil
    public struct Severe: Codable, Sendable {
        public var level: Double
        public var margin: Double
        public var grams: Double
        public var refractoryMin: Double
    }
    public var trigger: Trigger? = nil
    public struct Trigger: Codable, Sendable {
        public var level: Double        // mg/dL, the person's median trigger (projected glucose at the start of a defense)
        public var sigma: Double        // mg/dL, within-person spread of the trigger
        public var sizeMgdl: Double     // glucose added by one treatment, mg/dL in total
        public var horizonMin: Double   // projection horizon, min
        public var resetAbove: Double   // mg/dL above level at which the episode ends
        /// mg/dL: the projection above which an episode ENDS, decoupled from `level`.
        ///
        /// **nil means `level + resetAbove` — today's behavior, bit-identical.** Present so a refit can
        /// move `level`, which is the response curve's centre, without also moving the gate that
        /// decides an episode is under way. They were the same number until 2026-12-21, which made the
        /// estimator unfittable (changing one changed the other) and the obvious artifact null
        /// unbuildable: raising `level` to saturate Φ also told the body an episode was permanently in
        /// progress, producing a body that dribbled 249 of 440 entries ≤ 5.5 min apart and read, from
        /// the outside, exactly like a working null. See TIDEPOOL-364.
        ///
        /// **Verified two ways, because a knob that defaults inert and is never exercised cannot be
        /// told from one that is ignored** (`--no-gradual-transitions-gate` was silently dropped for
        /// weeks). Golden check 26/26 identical with the key absent; and on one donor over a month,
        /// `gateAbove = level + resetAbove` written explicitly is **bit-identical** to leaving it out
        /// (295 entries, 5019.3 mg/dL, same hash), while `level` 200 with the gate held **differs**
        /// (169 entries, 12289.7 mg/dL).
        ///
        /// That second arm is also the uniform-defense null this unblocks: with the gate held, a
        /// saturating `level` makes Φ reach 1 on an episode's first step, so the body delivers **one
        /// full-size response per episode whatever the depth** — 156 of 169 entries at exactly
        /// `sizeMgdl`, median gap 122.6 min, the other 13 being floating-point dust at 1e-14 mg/dL
        /// (1.2e-15 % of mass). The faithful body on the same donor spreads fractions instead: 295
        /// entries, median 12.9 mg/dL, one at full size.
        public var gateAbove: Double? = nil
        /// Depth scaling (opt-in): each further mg/dL the projection's running minimum falls below `level` adds
        /// depthSlope mg/dL of treatment, times the probability treated so far (field: about 0.56 within person).
        public var depthSlope: Double? = nil
        /// RESEARCH, off by default (nil or false = today's body, bit-identical). When true, a recorded-side
        /// response is not subtracted beyond what the replayed side adds at the same step while the
        /// replayed glucose is at or below the recorded glucose.
        ///
        /// Why: the body treats once per approach and not again until its projection recovers past the
        /// gate, while the recorded side treats on the record's own schedule. A replay still low from
        /// an earlier episode therefore adds nothing and keeps losing the person's real treatments:
        /// on one person with the pull-back term off, from the first step under 40 to the month's end
        /// the replayed side added 0 mg/dL and the recorded side subtracted 1,316 in 182 entries
        /// (TIDEPOOL-364, 2026-12-25). The subtraction exists because a replay that is NOT low did
        /// not need the treatment the record contains; a replay lower than the record needed it at
        /// least as much.
        ///
        /// Written as a clamp on the NET, not a skip of the subtraction, so identity holds: there
        /// both sides compute the same mass at the same step and the net is zero either way.
        public var keepWhenLower: Bool? = nil
        /// The response curve's centre and spread during the model's night window (`nightStartHour`
        /// ..< `nightEndHour`, default 0..<6, by the DONOR's clock: `EvalConfig.localClock`).
        ///
        /// **nil means `level` / `sigma` at every hour — bit-identical to before these existed.**
        /// Only the curve moves: the episode gate (`gateAbove`), size, horizon and depth slope are
        /// shared, and an episode that runs across the boundary keeps its running minimum and the
        /// probability already delivered, so crossing 06:00 can add mass and never removes any.
        ///
        /// Why night and not a general hourly table: measured against a body that responds the same
        /// at every depth, the field's daytime response is flat (0.95-0.98 of that body's at every
        /// band, 5,648 approaches) and only night falls away with a shallower approach (0.94 -> 0.57,
        /// 1,840 approaches). Hours 06-07 and 22-23 were in neither fitted block. TIDEPOOL-364.
        public var nightLevel: Double? = nil
        public var nightSigma: Double? = nil
    }
    /// Measured-curve form (defense v3): r = interpolated push (mg/dL/h) at the CGM level, day or night by the donor's
    /// local hour (utcOffsetMin, not the host zone), x scale. Measured as forward 30-min ICE above the person's steady
    /// baseline (runs/2026-12-05-defense-v2/pushfit). Includes counter-regulation: run with the counter-reg term off.
    /// Expected mode: each step adds r(counterfactual) - r(field), spread by `kernel`. Takes precedence over `hinge`.
    public var curve: Curve? = nil
    public struct Curve: Codable, Sendable {
        public var bg: [Double]          // ascending knots (mg/dL)
        public var day: [Double]         // push at knots, local day
        public var night: [Double]       // push at knots, local night
        public var utcOffsetMin: Double
        public var dayStartHour: Double
        public var dayEndHour: Double
        public var scale: Double? = nil
        /// [[unix seconds, offset minutes], ...] ascending: the donor's UTC offset over time (travel, DST), from the
        /// export's therapy.json utcOffsetTimeline. Overrides utcOffsetMin from its first entry on (before it: the first).
        public var utcOffsetTimeline: [[Double]]? = nil
        /// Optional trend shaping (opt-in, TIDEPOOL-221): the push at (CGM, 15-min trend) is the curve's push times
        /// trendMult[i][j], bilinear over trendBg (ascending mg/dL, rows) and trendKnots (ascending mg/dL/min, columns),
        /// clamped at the edges; 1 when the trend is unknown. Measured as the field's response at each trend relative
        /// to its trend-averaged response at that glucose, so it redistributes the curve toward falling states.
        public var trendBg: [Double]? = nil
        public var trendKnots: [Double]? = nil
        public var trendMult: [[Double]]? = nil
        func trendFactor(_ g: Double, _ tr: Double) -> Double {
            guard tr.isFinite, g.isFinite, let xb = trendBg, let xt = trendKnots, let m = trendMult,
                  !xb.isEmpty, !xt.isEmpty, m.count == xb.count else { return 1 }
            func seg(_ x: [Double], _ v: Double) -> (Int, Double) {
                if x.count == 1 || v <= x[0] { return (0, 0) }
                if v >= x[x.count - 1] { return (x.count - 2, 1) }
                var i = 0; while x[i + 1] < v { i += 1 }
                return (i, (v - x[i]) / (x[i + 1] - x[i]))
            }
            let (i, wi) = seg(xb, g), (j, wj) = seg(xt, tr)
            func at(_ a: Int, _ b: Int) -> Double { m[min(a, m.count - 1)][min(b, m[0].count - 1)] }
            let lo = at(i, j) * (1 - wj) + at(i, j + 1) * wj, hi = at(i + 1, j) * (1 - wj) + at(i + 1, j + 1) * wj
            return max(0, lo * (1 - wi) + hi * wi)
        }
        func offsetMin(at t: Date) -> Double {
            guard let tl = utcOffsetTimeline, let first = tl.first, first.count == 2 else { return utcOffsetMin }
            let s = t.timeIntervalSince1970
            var o = first[1]
            for e in tl where e.count == 2 { if e[0] <= s { o = e[1] } else { break } }
            return o
        }
        func at(_ g: Double, _ t: Date, trend: Double = .nan) -> Double {
            guard g.isFinite, !bg.isEmpty else { return 0 }
            let h = ((t.timeIntervalSince1970 / 60 + offsetMin(at: t)).truncatingRemainder(dividingBy: 1440) + 1440)
                .truncatingRemainder(dividingBy: 1440) / 60
            let v = (h >= dayStartHour && h < dayEndHour) ? day : night
            var r: Double
            if g <= bg[0] { r = v[0] } else if g >= bg[bg.count - 1] { r = v[v.count - 1] } else {
                var i = 0; while bg[i + 1] < g { i += 1 }
                let w = (g - bg[i]) / (bg[i + 1] - bg[i]); r = v[i] + w * (v[i + 1] - v[i])
            }
            return max(0, r) * (scale ?? 1) * trendFactor(g, trend)
        }
    }
    /// The replay default (defense v3, TIDEPOOL-186, 2026-12-08): the population push curve measured across 637 donors
    /// (runs/2026-12-05-defense-v2/pushfit, models/cv/pop.json), expected-difference form, 30-min flat kernel.
    /// The default body's event-state defense (TIDEPOOL-221, Pete 2026-12-11): one treatment per approach, kernel
    /// and population trigger fitted on 85 donors (2026-06-01..10-01). Pass the person's own trigger
    /// (low_response_trigger.json from loopeval_analysis.low_response_trigger) or nil for the population one.
    public static let populationTriggerValue = Trigger(level: 50.0, sigma: 16.3308, sizeMgdl: 72.25, horizonMin: 15, resetAbove: 20)
    public static func defaultTrigger(_ trigger: Trigger?) -> LowResponseModel {
        var m = LowResponseModel(beta: [0, 0, 0, 0, 0], gateBg: 400, refractoryMin: 5,
                                 kernel: [0.016916348317003446, 0.023420143042309608, 0.02440982817105685, 0.021467447104998566,
                                          0.020083641070090783, 0.01856166291523849, 0.0166023184317097, 0.014649284725351971,
                                          0.013009895828051423, 0.011617272572667998, 0.010270864354376765, 0.0089912934671444],
                                 doses: [1], seed: 1)
        m.expected = true
        m.trigger = trigger ?? populationTriggerValue
        return m
    }

    public static func populationCurve(utcOffsetMin: Double, utcOffsetTimeline: [[Double]]?) -> LowResponseModel {
        var m = LowResponseModel(beta: [0, 0, 0, 0, 0], gateBg: 140, refractoryMin: 5, kernel: Array(repeating: 1.0 / 30, count: 6),
                                 doses: [1], seed: 1)
        m.expected = true
        m.curve = Curve(bg: [50, 57, 65, 75, 85, 95, 110], day: [79, 68, 56, 32, 15, 6, 0], night: [45, 33, 19, 6, 0, 0, 0],
                        utcOffsetMin: utcOffsetMin, dayStartHour: 7, dayEndHour: 22, scale: nil, utcOffsetTimeline: utcOffsetTimeline)
        return m
    }

    public struct Hinge: Codable, Sendable {
        public var onset: Double
        public var k: Double            // mg/dL/h per mg/dL of projected departure below onset
        public var push: Double         // mg/dL/h while 70-100 and falling >= 1 mg/dL/min
        public var isf: Double          // isf_tdd (mg/dL/U)
        public var iobBase: Double      // basal-level IOB (U)
        public var maxDepth: Double     // mg/dL below onset where the ramp stops growing
    }

    public struct Anticipation: Codable, Sendable {
        public var a: Double
        public var p0: Double
        public var horizonMin: Double
        /// "forecast" = P is the minimum of Loop's own forecast over the next `horizonMin` minutes (the candidate's
        /// forecast for the counterfactual, the field arm's for the field): what the person's app shows them.
        /// nil = the CGM + trend − ISF·IOB + CSF·COB projection.
        public var source: String? = nil
    }

    public struct FieldEvent: Codable, Sendable {
        public var t: Double                // Unix seconds of the response start
        public var gcsf: Double             // grams × CSF at the start (mg/dL)
        public var hField: Double           // the model hazard at the field's state (fallback when no field sample)
    }
}

final class LowResponseState {
    let model: LowResponseModel

    /// Is local hour `hour` inside this model's own night window? The caller supplies the hour,
    /// because a model file carries hours and not a zone, and because what hour it was for the PERSON
    /// is `EvalConfig.localClock`'s answer -- the recorded offset per interval where there is one, so
    /// a donor who travelled is not read on one zone (TIDEPOOL-358).
    func isNight(hour: Int) -> Bool {
        let h = Double(hour)
        let s = model.nightStartHour ?? 0, e = model.nightEndHour ?? 6
        return s <= e ? (h >= s && h < e) : (h >= s || h < e)   // wrapping window, e.g. 22..<7
    }

    private var rng: UInt64
    private var active: [(start: Date, grams: Double, csf: Double)] = []
    /// Every response the body STARTED, in mg/dL of glucose it will add (signed: a mirrored body
    /// subtracts). Surfaced as `ClosedLoopSimResult.bodyTreatments`.
    ///
    /// **mg/dL on every path, enforced by `start(_:_:_:)` below.** It was not: `active` carries
    /// (amount, factor) and this carried the amount alone, so the trigger and severe paths -- which
    /// pre-multiplied -- wrote mg/dL while the hazard and dose paths wrote grams, into a field the
    /// consumer labels `mgdl`. Found by `loopeval` reading the two appends side by side, 2026-12-22.
    private(set) var started: [(t: Date, mgdl: Double)] = []
    private var cum: [Double]                                     // cumulative effect per (g × CSF) at k × 5 min
    private var fieldNext = 0
    private var trigState: [(runMin: Double, pMax: Double)] = [(.infinity, 0), (.infinity, 0)]   // [counterfactual, field]
    private(set) var gated: [(t: Date, w: Double)] = []
    /// What the body REMOVED on the recorded side, in mg/dL, one entry per step that removed any.
    ///
    /// The difference forms apply `mass(replayed glucose) - mass(recorded glucose)`: the first term goes
    /// through `start` into `started`, the second was appended to `active` with a minus sign and left no
    /// trace. So `started` alone is one term of a difference and is NOT what reached glucose: on a replay
    /// at the person's own needs, four people showed 2,091 to 5,780 mg/dL in `started` over a month with
    /// the replay sitting on the record (2026-12-25, TIDEPOOL-364). Net applied = `started` - `removed`.
    /// Written by `remove(_:_:_:)` only, so the two ledgers cannot drift from `active`.
    private(set) var removed: [(t: Date, mgdl: Double)] = []
    private var lastSevere: Date? = nil

    init(_ model: LowResponseModel) {
        self.model = model
        self.rng = model.seed &+ 0x9E3779B97F4A7C15
        var c = [0.0]
        for r in model.kernel { c.append(c.last! + r * 5.0) }
        self.cum = c
    }

    private func uniform() -> Double {                             // SplitMix64
        rng = rng &+ 0x9E3779B97F4A7C15
        var z = rng
        z = (z ^ (z >> 30)) &* 0xBF58476D1CE4E5B9
        z = (z ^ (z >> 27)) &* 0x94D049BB133111EB
        z = z ^ (z >> 31)
        return Double(z >> 11) / Double(1 << 53)
    }

    private func hazard(bg: Double, trend: Double, iobn: Double, night: Bool, projected: Double = .nan) -> Double {
        if model.mirror ?? false {
            let depth = max(0, (bg - (model.pivot ?? 180)) / 10)
            var z = model.beta[0] + model.beta[1] * depth + model.beta[2] * (trend.isFinite ? trend : 0)
                + model.beta[3] * (iobn.isFinite ? iobn : 0) + model.beta[4] * (night ? 1 : 0)
            if let a = model.anticipation, projected.isFinite { z += a.a * (projected - a.p0) / 10 }
            if let hu = model.highSuppress { z -= hu * max(0, (140 - bg) / 10) }
            return 1 / (1 + exp(-max(-30, min(30, z))))
        }
        var depth = (model.depthRelu ?? false) ? max(0, (85 - bg) / 10) : (85 - bg) / 10
        if let f = model.depthFloor { depth = min(depth, (85 - f) / 10) }
        var z = model.beta[0] + model.beta[1] * depth + model.beta[2] * (trend.isFinite ? -trend : 0)
            + model.beta[3] * (iobn.isFinite ? iobn : 0) + model.beta[4] * (night ? 1 : 0)
        if let a = model.anticipation, projected.isFinite { z += a.a * (a.p0 - projected) / 10 }
        if let hu = model.highSuppress { z -= hu * max(0, (bg - 100) / 10) }
        return 1 / (1 + exp(-max(-30, min(30, z))))
    }

    /// Projected glucose for the anticipation term (nan when the model has none or an input is missing).
    func projected(bg: Double, trend: Double, iob: Double, cob: Double, isf: Double, cr: Double) -> Double {
        guard let a = model.anticipation, bg.isFinite, isf > 0, cr > 0 else { return .nan }
        return bg + a.horizonMin * (trend.isFinite ? trend : 0) - isf * (iob.isFinite ? iob : 0)
            + isf / cr * (cob.isFinite ? cob : 0)
    }

    /// Projected glucose from a forecast curve (5-min grid from now): its minimum over `horizonMin`. nan when empty.
    func projected(forecast curve: [Double]) -> Double {
        guard let a = model.anticipation, !curve.isEmpty else { return .nan }
        let n = min(curve.count, Int(a.horizonMin / 5) + 1)
        let m = curve.prefix(n).filter { $0.isFinite }.min()
        return m ?? .nan
    }

    var usesForecast: Bool { model.anticipation?.source == "forecast" }

    /// Decide at step `t` from the counterfactual's own state.
    func step(t: Date, bg: Double, trend: Double, iobn: Double, night: Bool, csf: Double,
              fieldBg: Double = .nan, fieldTrend: Double = .nan, projected P: Double = .nan,
              fieldIobn: Double = .nan, fieldProjected PF: Double = .nan, isf: Double = .nan,
              iob: Double = .nan, fieldIob: Double = .nan) {
        if let sv = model.severe, bg.isFinite, bg < sv.level, csf.isFinite, csf > 0,
           !(fieldBg.isFinite && bg >= fieldBg - sv.margin),
           lastSevere.map({ t.timeIntervalSince($0) >= sv.refractoryMin * 60 }) ?? true {
            lastSevere = t; start(t, sv.grams, csf)
        }
        if let tg = model.trigger {
            func phi(_ z: Double) -> Double { 0.5 * erfc(-z / 2.squareRoot()) }
            func mass(_ i: Int, _ g: Double, _ tr: Double) -> Double {
                guard g.isFinite else { return 0 }
                let proj = g + tg.horizonMin * (tr.isFinite ? tr : 0)
                if proj > (tg.gateAbove ?? tg.level + tg.resetAbove) { trigState[i] = (.infinity, 0); return 0 }
                let prevMin = trigState[i].runMin
                let rm = min(prevMin, proj)
                let lv = night ? (tg.nightLevel ?? tg.level) : tg.level
                let sg = night ? (tg.nightSigma ?? tg.sigma) : tg.sigma
                let p = phi((lv - rm) / max(1, sg))
                let dm = max(0, p - trigState[i].pMax)
                var deeper = 0.0
                if let k = tg.depthSlope, rm < tg.level {
                    deeper = k * max(0, min(prevMin, tg.level) - rm) * trigState[i].pMax
                }
                trigState[i] = (rm, max(trigState[i].pMax, p))
                return dm * tg.sizeMgdl + deeper
            }
            let a = mass(0, bg, trend), f = mass(1, fieldBg, fieldTrend)
            let lower = (tg.keepWhenLower ?? false) && bg.isFinite && fieldBg.isFinite && bg <= fieldBg
            let fr = lower ? min(f, a) : f
            if a != 0 { start(t, a, 1) }
            if fr != 0 { remove(t, fr, 1); gated.append((t, fr)) }
            return
        }
        if let cv = model.curve {
            let dtH = 5.0 / 60.0
            // With `anticipation` (source: forecast), the person responds to where glucose is heading: the curve is read
            // at the lower of CGM and the minimum of the forecast over horizonMin (each arm its own forecast).
            let lc = P.isFinite ? min(bg, P) : bg, lf = PF.isFinite ? min(fieldBg, PF) : fieldBg
            let a = (bg < model.gateBg ? cv.at(lc, t, trend: trend) : 0) * dtH
            let f = (fieldBg.isFinite && fieldBg < model.gateBg ? cv.at(lf, t, trend: fieldTrend) : 0) * dtH
            if a != 0 { start(t, a, 1) }
            if f != 0 { remove(t, f, 1); gated.append((t, f)) }
            return
        }
        if let hg = model.hinge {
            func rate(_ bg: Double, _ tr: Double, _ iob: Double) -> Double {
                guard bg.isFinite, iob.isFinite, bg < model.gateBg else { return 0 }
                let proj = max(bg - hg.isf * (iob - hg.iobBase), hg.onset - hg.maxDepth)
                var r = hg.k * max(0, hg.onset - proj)
                if bg >= 70 && bg < 100 && tr.isFinite && tr <= -1 { r = max(r, hg.push) }
                return r
            }
            let dtH = 5.0 / 60.0
            let a = rate(bg, trend, iob) * dtH, f = rate(fieldBg, fieldTrend, fieldIob) * dtH
            if a != 0 { start(t, a, 1) }
            if f != 0 { remove(t, f, 1); gated.append((t, f)) }
            return
        }
        if model.expected ?? false {
            guard let m = model.meanSize else { return }
            let unit = (model.useISF ?? false) ? isf : (model.mgdlPerGram ?? csf)
            guard unit.isFinite, unit > 0 else { return }
            let cap = 5.0 / max(5.0, model.refractoryMin)
            func size(_ bg: Double) -> Double {
                guard let oc = model.overcorrect, !(model.mirror ?? false) else { return m }
                return min(80, max(3, m * (1 + oc * max(0, 80 - bg) / 20)))
            }
            let k = unit * ((model.mirror ?? false) ? -1 : 1)
            if bg.isFinite && bg < model.gateBg {
                let h = min(cap, hazard(bg: bg, trend: trend, iobn: iobn, night: night, projected: P))
                start(t, h * size(bg), k)
            }
            if fieldBg.isFinite && fieldBg < model.gateBg {
                let h = min(cap, hazard(bg: fieldBg, trend: fieldTrend, iobn: fieldIobn.isFinite ? fieldIobn : iobn,
                                        night: night, projected: PF))
                remove(t, h * size(fieldBg), k); gated.append((t, h * size(fieldBg)))
            }
            return
        }
        let u = uniform(), u2 = uniform()                          // always consume two draws: stable streams
        if let ev = model.fieldEvents {
            while fieldNext < ev.count && ev[fieldNext].t <= t.timeIntervalSince1970 {
                let e = ev[fieldNext]; fieldNext += 1
                // The field hazard from the engine's own field samples (same IOB and night as the
                // counterfactual, so only depth and trend differ): exactly 1 at identity.
                let hF = fieldBg.isFinite ? hazard(bg: fieldBg, trend: fieldTrend, iobn: iobn, night: night) : e.hField
                let w = bg.isFinite && hF > 0 ? min(1, hazard(bg: bg, trend: trend, iobn: iobn, night: night) / hF) : 1
                gated.append((Date(timeIntervalSince1970: e.t), w))
                if w < 1 { remove(Date(timeIntervalSince1970: e.t), (1 - w) * e.gcsf, 1) }
            }
        }
        guard model.addBack ?? true else { return }
        guard bg.isFinite, bg < model.gateBg, csf > 0 else { return }  // gateBg 400 = no gate
        if let last = started.last, t.timeIntervalSince(last.t) < model.refractoryMin * 60 { return }
        let h = hazard(bg: bg, trend: trend, iobn: iobn, night: night, projected: P)
        guard u < h, !model.doses.isEmpty else { return }
        var g = model.doses[min(model.doses.count - 1, Int(u2 * Double(model.doses.count)))]
        if let oc = model.overcorrect { g = min(80, max(3, g * (1 + oc * max(0, 80 - bg) / 20))) }
        start(t, g, model.mgdlPerGram ?? csf)
    }

    /// Record a started response in BOTH ledgers, so they cannot diverge: `active` integrates
    /// `amount x factor` over the effect curve and `started` holds that same product. Six paired
    /// appends written separately is what let two of them pre-multiply and two not.
    private func start(_ t: Date, _ amount: Double, _ factor: Double) {
        active.append((t, amount, factor))
        started.append((t, amount * factor))
    }

    /// The recorded-side counterpart of `start`: subtract `amount x factor` mg/dL and record it.
    private func remove(_ t: Date, _ amount: Double, _ factor: Double) {
        active.append((t, -amount, factor))
        removed.append((t, amount * factor))
    }

    private func cumAt(_ sec: Double) -> Double {
        guard sec > 0 else { return 0 }
        let k = sec / 300.0, i = Int(k)
        if i >= cum.count - 1 { return cum.last! }
        return cum[i] + (cum[i + 1] - cum[i]) * (k - Double(i))
    }

    /// Glucose added by all active responses over (from, to], mg/dL.
    func delta(from: Date, to: Date) -> Double {
        var d = 0.0
        let horizon = Double(model.kernel.count) * 300
        active.removeAll { from.timeIntervalSince($0.start) > horizon }
        for a in active {
            d += a.grams * a.csf * (cumAt(to.timeIntervalSince(a.start)) - cumAt(from.timeIntervalSince(a.start)))
        }
        return d
    }
}
