// ClosedLoopSimulator.swift — replay of a donor's data with a candidate controller.
//
// Two arms step through the same decision times (DecisionTiming.swift). The baseline arm decides on
// the field's own glucose and doses. The candidate arm depends on the mode:
//   - counterfactual (--candidate-counterfactual): the candidate decides on its OWN glucose and dose
//     history; its pump (CandidatePump.swift) delivers, its body (CandidateBody.swift: ICE replay or
//     an external plant) turns that delivery into glucose, and the person's actions come from the
//     field or the plant (CandidatePerson.swift). Full feedback.
//   - decision-time replay / open loop (no counterfactual): the candidate decides on the field's
//     glucose and doses at every step and never feeds back.
//
// Sequential by nature; cannot reuse the parallelized runSweep.

import Foundation
import LoopAlgorithm

/// Output of a closed-loop simulation. Per-step trace of the candidate's
/// behavior with feedback, plus the resulting counter_glucose timeline.
public struct ClosedLoopSimResult: Codable, Sendable {
    public struct Step: Codable, Sendable {
        public let t: Date
        public let actualBG: Double      // actual CGM at this time
        public let counterBG: Double     // candidate's effective BG (counterfactual)
        public let baselineDose: Double  // baseline's recommendedDeltaU at this t
        public let candidateDose: Double // candidate's recommendedDeltaU (with feedback)
        public let deltaDose: Double     // candidateDose - baselineDose
        public let isf: Double           // ISF used at this t (mg/dL/U)
        // Decomposition of candidate's delivery this step (automatic-bolus strategy):
        public let candidateBolus: Double       // auto-bolus units this step
        public let candidateTempRate: Double    // temp basal rate set this step (U/hr)
        /// Temp-basal-strategy ifNecessary action ("set" | "cancel" | "none"); "set" on the bolus path.
        /// Basal units the pump ACTUALLY delivered for the candidate this step: whole basal pulses
        /// from the pulse accumulator plus any scheduled remainder after a temp expired. NaN where
        /// the candidate didn't deliver (burn-in, DTR). This -- not candidateTempRate × time, which
        /// is the COMMAND -- is what belongs in an actual-delivery stream: a pulse pump re-temped
        /// every cycle delivers well below its commanded rate (i040: ~31%).
        public var candidateBasalDeliveredU: Double = .nan
        public var candidateTempAction: String = "set"
        public var baselineTempAction: String = "set"
        // Decision diagnostics — the forecast/IOB that drove the dose. Baseline =
        // sim Loop on REAL BG (directly comparable to field devicestatus eventualBG/IOB);
        // candidate = sim Loop on the counterfactual (counter) BG. NaN if not computed.
        public var baselineEventualBG: Double = .nan
        public var baselineIOB: Double = .nan
        public var baselineCOB: Double = .nan
        public var baselineMomentum: Double = .nan   // net momentum contribution to forecast (mg/dL)
        public var baselineRC: Double = .nan          // net retrospective-correction contribution (mg/dL)
        public var baselineDiscrepancy: Double = .nan // latest 30-min RC discrepancy (mg/dL); drives IRC accumulation
        public var candidateEventualBG: Double = .nan
        public var candidateIOB: Double = .nan
        public var candidateCOB: Double = .nan
        public var candidateMomentum: Double = .nan  // candidate's net momentum contribution IN ISOLATION (mg/dL)
        public var candidateRC: Double = .nan         // candidate's net RC contribution IN ISOLATION (mg/dL); = asym-IRC when enabled
        public var candidateMomentumMarginal: Double = .nan // MARGINAL effect on eventualBG: with - without momentum (accounts for blend)
        public var candidateRCMarginal: Double = .nan       // MARGINAL effect on eventualBG: with - without RC
        public var candidateAutosensRatio: Double = .nan  // OAPS autosens ratio (nan for Loop)
        public var candidateMinGuardBG: Double = .nan     // OAPS predicted-min BG that gates SMB (nan for Loop)
        public var candidateMinPredBG: Double = .nan      // OAPS predicted-min BG (nan for Loop)
        // ICE→carb/RC attribution diagnostics (mg/dL over the latest ~5-min interval).
        // candidateICE = raw insulin-counteraction effect; candidateCarbEffect = portion the
        // dynamic carb model absorbed; candidateDiscrepancy = remainder that feeds RC.
        // By construction candidateICE ≈ candidateCarbEffect + candidateDiscrepancy.
        public var candidateICE: Double = .nan
        public var candidateCarbEffect: Double = .nan
        public var candidateDiscrepancy: Double = .nan
        // Sensitive Mode state: the ISF multiplier applied this step (1.0 = inactive;
        // >1 = active, raising effective ISF from accumulated recent negative discrepancies).
        public var candidateSensModeMult: Double = .nan
        // Slow RC this step: the EWMA level and the clamped ISF multiplier it produced (nan = off).
        public var candidateSlowRcLevel: Double = .nan
        public var candidateSlowRcMult: Double = .nan
        // gr2 (guard + runway) this step, as Loop's dosingDecision records it: runway target shift (mg/dL),
        // post-low RC rise cut (1/0), band depth at the horizon (mg/dL, 0 = not applied). nan = not a Loop step.
        public var candidateRunwayShift: Double = .nan
        public var candidatePostlowRiseCut: Double = .nan
        public var candidateBandDepth: Double = .nan
        public var candidateManualBolusRecOut: Double = .nan
        // Plant behavior (v2): bolus delivered this step at the plant person's request, and
        // carbs the plant person entered during this step (0 when not in plant-behavior mode).
        public var plantBolusU: Double = 0
        public var plantCarbsG: Double = 0
        // PATIENT IOB — a single independent IOB view: field dosing and candidate
        // dosing each run through the SAME patient insulin model (net-basal,
        // fillBasalGaps) via insulinOnBoard(at:). Independent of NS devicestatus
        // timing and of any candidate-algorithm IOB changes. This is the fair
        // apples-to-apples IOB for field-vs-candidate visualization.
        public var patientIOBField: Double = .nan
        public var patientIOBCandidate: Double = .nan
        // Full baseline forecast curve (sim Loop on REAL BG), mg/dL, 5-min spaced from t.
        // For point-by-point comparison against field devicestatus predicted.values. Empty unless requested.
        public var baselinePredCurve: [Double] = []
        // The candidate's forecast curve, same spacing; empty unless requested.
        public var candidatePredCurve: [Double] = []
        public var candidateEntryRate: Double? = nil   // C50 entry gate: entries/day at this decision (nil = gate off)
        public var candidateGateAuto: Int? = nil       // C50 entry gate: 1 = auto config, 0 = entries config
        public var candidateRuleNeeds: Double? = nil   // E68c needs rule: the needs factor in force at this decision (nil = off)
    }
    public let steps: [Step]
    public let baselineLabel: String
    public let candidateLabel: String
    public let intervalStart: Date
    public let intervalEnd: Date
    /// The candidate's ACTUAL delivery history (burn-in real seed + candidate
    /// basal/auto-bolus + passed-through/resized user manual boluses). This is
    /// the ground-truth candidate delivery — use it for the delivery stream so
    /// manual boluses (automatic == false) are represented, not just auto-boluses.
    public var counterfactualDoses: [EvalInsulinDose] = []
    /// The counterfactual body's ISF (nil without a counterfactual).
    public var bodyISF: BodyISFInfo? = nil
    /// WHAT THE SIMULATED PERSON DID about an approaching low: one row per treatment the body
    /// started, with the mass in mg/dL it ultimately adds. Empty without a counterfactual body.
    ///
    /// Recorded because a bed cannot otherwise answer what the body treated. Before this the events
    /// existed only behind `LOW_RESPONSE_DUMP` on stderr, so a harness had to know to keep them:
    /// adaptive's bed kept glucose and lost the defense on all 12,090 arms, which made "how much
    /// outcome time does an approach of depth d generate" unanswerable there without a re-run
    /// (2026-12-20). The depth at the trigger is deliberately NOT here -- it is a projection whose
    /// construction has to match the consumer's sample for sample, so a consumer computes it from
    /// the glucose series rather than inheriting a number whose window it cannot see.
    ///
    /// **WARNING, and the name is the problem: these are mass increments, not treatments.** See
    /// `BodyTreatment.mgdl`. The claim this field was published with -- "records every treatment the
    /// body started", so a refit can be checked against what the body did -- is **true of the mass and
    /// false of the count**. Under the default body one approach yields a run of fractional entries.
    ///
    /// **And they are the REPLAYED side only.** The default body applies replayed-side mass minus
    /// recorded-side mass; this list is the first term. It is not what the body added to glucose: at
    /// identity it is thousands of mg/dL a month while the net is zero. Net = this minus
    /// `bodyTreatmentsRecorded`, entry for entry in time. Found 2026-12-25 by review from the glucose.
    public var bodyTreatments: [BodyTreatment] = []
    /// The recorded-side mass the body subtracted (mg/dL per entry, same convention as
    /// `bodyTreatments`). Summed `bodyTreatments` minus summed `bodyTreatmentsRecorded` over a window
    /// is the response the body applied there. Empty without a counterfactual body.
    public var bodyTreatmentsRecorded: [BodyTreatment] = []

    public struct BodyTreatment: Codable, Sendable {
        public let t: Date
        /// ISO8601, because every other time in the trace is a string and this struct is encoded by
        /// a writer that pre-formats its dates -- a bare `Date` here came out as a raw epoch double
        /// beside ISO strings everywhere else, which a consumer reads as seconds since 2001.
        public var tISO: String { ClosedLoopSimResult.isoFormatter().string(from: t) }
        /// mg/dL this ENTRY adds, NOT grams: the body's own units, already through the
        /// carb-sensitivity factor where one applied.
        ///
        /// **An entry is not a treatment under the default body, and this field's name is wrong for
        /// it** (found 2026-12-21, after the field had been published and its meaning described to two
        /// roles). `--low-response trigger` is a mass-EXPECTATION model, not a treat/don't-treat draw:
        /// each step delivers `(increment in the first-passage probability) x sizeMgdl`, so one
        /// approach produces a RUN of fractional entries summing to `delta-p x sizeMgdl`, and no entry
        /// ever reaches `sizeMgdl`. Measured on one donor over two months: 367 entries, median
        /// 0.0 mg/dL, max 39.4 against a `sizeMgdl` of 78.8. Under `--low-response curve` the entries
        /// are per-step hazard-weighted partials, which is a different quantity again.
        ///
        /// **So: sum these to get mass the body added; do NOT count them as treatments, and do not read
        /// one as an event.** There is no defend/don't-defend event in the default body to count.
        public let mgdl: Double

        enum CodingKeys: String, CodingKey { case t, mgdl }
        public init(t: Date, mgdl: Double) { self.t = t; self.mgdl = mgdl }
        public init(from d: Decoder) throws {
            let c = try d.container(keyedBy: CodingKeys.self)
            let s = try c.decode(String.self, forKey: .t)
            guard let parsed = ClosedLoopSimResult.isoFormatter().date(from: s) else {
                throw DecodingError.dataCorruptedError(forKey: .t, in: c, debugDescription: "not ISO8601: \(s)")
            }
            t = parsed
            mgdl = try c.decode(Double.self, forKey: .mgdl)
        }
        public func encode(to e: Encoder) throws {
            var c = e.container(keyedBy: CodingKeys.self)
            try c.encode(tISO, forKey: .t)
            try c.encode(mgdl, forKey: .mgdl)
        }
    }

    /// A fresh formatter per call: ISO8601DateFormatter is not Sendable, and this is used once per
    /// treatment -- tens of rows a run, not per step.
    static func isoFormatter() -> ISO8601DateFormatter {
        let f = ISO8601DateFormatter()
        f.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        return f
    }
}

extension EvaluationEngine {

    /// Run a closed-loop simulation: baseline as a parallel reference sweep,
    /// candidate as a sequential per-step replay with glucose + dose-history
    /// feedback. Both use the same data source for actual past activity.
    public func simulateClosedLoop(
        data: PreloadedData,
        interval: DateInterval,
        baselineConfig: EvalConfig,
        candidateConfig: EvalConfig,
        baselineLabel: String = "Baseline",
        candidateLabel: String = "Candidate",
        isfMultiplierByStep: [Date: Double]? = nil,
        forecastOffsetByStep: [Date: Double]? = nil,
        isfBoostActiveOnly: Bool = false,
        egpPhysicalDecomposition: Bool = false,
        isfBoostGateEventualMgdl: Double? = nil,
        isfBoostVetoIceRate: Double? = nil,
        outages: [Outage] = [],
        // Outage reasons during which the PUMP keeps delivering SCHEDULED basal (e.g.
        // `loop_offline`: phone away — the pod runs its schedule; only NEW adjustments
        // stop). Default empty = legacy behaviour (every outage clamps delivery to 0).
        outageBasalContinuesReasons: Set<String> = [],
        cgmStaleGuardSec: TimeInterval = 0,
        counterfactualMode: Bool = false,
        // Decision-time replay: NOT a closed loop. Both arms see the IDENTICAL real
        // (glucose, doses, carbs, settings) at every step and emit a dose recommendation
        // without acting — the candidate's glucose/dose inputs are forced to the same real
        // data the baseline sees (no counter trajectory, no perturbation, no virtual doses).
        // For same-input Loop-vs-oref dose/forecast comparison. With candidate == Loop this
        // must yield baselineDose == candidateDose at every step (fairness identity test).
        decisionTimeReplay: Bool = false,
        counterfactualBurnInSec: TimeInterval = 6 * 3600,
        // CF-IDENTITY harness: force the candidate to deliver EXACTLY the real
        // dose history (no re-dosing) through the SAME physiological advance, so
        // `counter` MUST reproduce `actual` to within rounding. This isolates the
        // patient model from the controller — the only valid test of the CF
        // advance math (candidate doses == real ⇒ counter == actual). Requires
        // counterfactualMode.
        cfIdentity: Bool = false,
        // KNOWN-ANSWER (TIDEPOOL-221): with cfIdentity, the candidate delivers THIS dose list instead of the real one;
        // the field substrate (ICE) still comes from the real doses. nil = the real doses (the identity test).
        cfIdentityDoses: [EvalInsulinDose]? = nil,
        // CGM-DRIVEN DECISIONS: trigger one automatic dosing decision per actual
        // CGM sample (the real, irregular ~5-min cadence) instead of a fixed
        // evalStep grid. The loop runs ONLY after a new CGM — never for any other
        // reason. The substrate is built on the raw CGM sample timestamps
        // (smoothed values for physiology, raw values for the controller) with
        // variable per-step dt = (next CGM − this CGM). Default (false) keeps the
        // regular 5-min substrate + grid march (byte-identical legacy path).
        decisionsFromCgm: Bool = false,
        // FIELD-CADENCE DECISIONS: step at exactly these instants — the real
        // controller's recorded dosingDecision times — instead of the CGM sample
        // cadence. Kills two divergence classes at once: synthetic steps the field
        // never made (a 1-min multi-source stream gives 5x the field's cycles, each
        // meal moment scored 2-5x), and steps DURING field skip-gaps whose state the
        // field never computed. Implies the instants are authoritative (the momentum
        // now-anchor uses them directly, not lastGlucose+7s). Empty = off.
        decisionTimes: [Date] = [],
        // Decision instants where the field controller RAN but bailed before the
        // dosing path (dosingDecision.errors pumpDataTooOld / glucoseTooOld — no
        // forecast, no recommendation stored). The guard's trigger state (pump-comms
        // freshness) is exogenous and not reconstructible from the export, but
        // Loop's own error record marks the exact cycles; the replay skips them the
        // same way it skips stale-CGM cycles. Subset of decisionTimes.
        noDoseGuardTimes: Set<Date> = [],
        // Decision instants where a bolus request was in flight (dosingDecision warning
        // bolusInProgress): Loop forecasts but recommends nothing (LoopDataManager
        // `guard lastRequestedBolus == nil`), so no dose and no temp change. Typically the
        // cycle a bolus-screen carb save triggers, milliseconds before the user's bolus.
        // Skipped like a guard cycle, but the loop COMPLETED (no error), so it still
        // advances the time-based application factor's reference. Subset of decisionTimes.
        bolusInProgressTimes: Set<Date> = [],
        // Model deployed timeBasedDoseApplicationFactor (min(1, sinceLastCompleted/5min)).
        // DEFAULT OFF: the deployed reference is the previous loop's COMPLETION instant
        // (15-40 s after its decision time), which the export does not record; the
        // decision-time approximation empirically HURT cohort match (-0.3 to -0.8 pts
        // across bolus donors, no improvements), so the approximation is opt-in for
        // study rather than default-on.
        enableTimeBasedAF: Bool = false,
        // Decision instants replayed with the TEMP-BASAL dosing strategy (mixed-
        // strategy donors switch AutomaticDosingStrategy mid-window; the per-cycle
        // mode comes from decision_times.csv `mode`, ETL v15 — detected from
        // INCREASE evidence only: rec_bolus>0 = bolus mode, rec_rate>scheduled
        // (outside raise-overrides) = temp mode; decrease cycles look identical in
        // both modes). Empty = use the configs' static useTempBasalStrategy.
        tempStrategyTimes: Set<Date> = [],
        excludeManualBoluses: Bool = false,
        suppressCarbs: Bool = false,
        counterRegOnsetMgdl: Double = 0,
        counterRegGain: Double = 0.2,
        counterRegMaxRate: Double = 6.0,
        // Research terms of the ICE replay body; see ICEReplayBody (CandidateBody.swift). Off by default.
        counterRegAbsolute: Bool = false,
        counterRegTauMin: Double = 0,
        glucoseEffectivenessPerMin: Double = 0,
        insulinGlucoseScaleCap: Double = 0,
        insulinGlucoseScalePower: Double = 1,
        // CGM-gap re-anchor: across a CGM gap longer than this, the counterfactual
        // has no ground truth and the single big-step physiological advance is
        // unreliable — manual boluses the user gave DURING the gap are in the field
        // side (realPhysDelta) but not in the candidate dose history (the per-step
        // passthrough only fires at CGM samples, of which there are none in a gap),
        // so the insulin asymmetry explodes (a 13.8h gap over meals ran the counter
        // to 700+). Re-anchor the counter to the real CGM at gap-end. Identity-safe:
        // at candidate==real, stepDelta==realBGdelta so the advance lands on the
        // actual anyway ⇒ no-op at identity. 0 disables (legacy).
        cfGapReanchorSec: TimeInterval = 1800,
        // PATIENT (body) ISF: the gain that turns a candidate-vs-field insulin difference into
        // glucose in the counterfactual. It is the body's, not the controller's: the controller
        // still runs the configured schedule (`scaledSensitivity`). See `BodyISF`.
        //
        // The patient model is a DIFFERENCE form (see the counter advance below), so with the
        // controller left at the field's own settings, candidate doses == field doses makes the
        // insulin bracket vanish and the counter reproduces the substrate for ANY body ISF.
        // Dosing is patient-ISF-invariant at identity; away from it the body ISF sets how much
        // each unit of difference costs.
        bodyISF: BodyISF = .calculated,
        // PATIENT-side insulin model: the pharmacodynamics of the SIMULATED BODY,
        // used to strip the field's insulin out of the observed trace (ICE) and to
        // put the candidate's insulin back in. Distinct from the controller's model
        // BELIEF, which stays `data.therapyTimeline.insulinType` (what --insulin-type
        // sets) and reaches LoopAlgorithm through each dose's own stamped type.
        //
        // Identity is preserved for ANY patient model: the same curve removes the
        // field's doses and adds the candidate's, so at candidate == field the two
        // terms are equal and the bracket vanishes exactly.
        //
        // nil = the plant uses the therapy insulin type, i.e. COUPLED to the
        // controller's belief (the historical behavior, so existing runs are
        // unchanged).
        patientInsulinType: ExponentialInsulinModelPreset? = nil,
        inferSensitivity: Bool = false,
        inferSensitivityMax: Double = 2.0,
        inferSensitivityWindowSec: TimeInterval = 30 * 60,
        inferSensitivitySmoothSec: TimeInterval = 0,
        inferSensitivitySmoothPrior: Double = 0,
        dumpNiePath: String? = nil,
        useOpenAPSForCandidate: Bool = false,
        useLoopMimicForCandidate: Bool = false,
        sensorCapMgdl: Double = 400.0,
        // EXTERNAL PLANT (sim-of-the-sim): replace the counterfactual's physiological
        // advance with a patient model in another process (see ExternalPlant.swift).
        // nil = the ICE replay, unchanged.
        externalPlant: ExternalPlant? = nil,
        // EXTERNAL CONTROLLER: the candidate's dose decision comes from another process
        // (ExternalControllerAdapter.swift). nil = the engine chosen by the flags above.
        externalController: ExternalController? = nil,
        // LOOP ADAPTIVE in-process: the same decision as adaptive.py through externalController, from the
        // LoopAdaptive module (LoopAdaptiveController.swift). Exclusive with externalController.
        loopAdaptive: LoopAdaptiveController? = nil,
        // PLANT BEHAVIOR (protocol v2): the plant's person makes the carb entries and manual
        // boluses. From cfActiveStart the candidate ignores the REAL ones; carbs the plant returns
        // join the candidate's carb store, boluses are delivered at the next decision as
        // ratio x the bolus-calculator recommendation there. Baseline arm untouched.
        plantBehavior: Bool = false,
        // The candidate controller's basal/ISF/CR/target schedules, when they differ from the
        // field's (a settings edit replayed in a window that ran the other settings). Limits,
        // overrides and insulin model are the field's; the patient is untouched. The candidate's
        // pump also runs this basal schedule wherever it falls back to scheduled basal.
        // nil = the field's.
        candidateTherapy: TherapyTimeline? = nil,
        // LOW RESPONSE (research): re-generate low-driven upward effects (rescue carbs + physiological rebound)
        // only where the counterfactual itself goes low (see LowResponse.swift). nil = off.
        lowResponse: LowResponseModel? = nil,
        // HIGH-side defense (research): a mirrored LowResponseModel (mirror: true, expected: true). nil = off.
        highResponse: LowResponseModel? = nil,
        // The field's own low responses per CGM sample (mg/dL, whole Unix seconds), removed from the field's
        // glucose change in the ICE replay. nil = off.
        lowResponseSubtract: [Int: Double]? = nil,
        // C50 entry-rate gate (EntryGate.swift): switch the candidate config by the person's own entry rate. nil = off.
        entryGate: EntryGate? = nil,
        // E68c needs rule (NeedsRule.swift): needs recomputed every period from the trailing CGM the candidate has seen. nil = off.
        needsRule: NeedsRule? = nil,
        // One-tap entries (frontier, M3 sizing): extra candidate-only carb entries (meal start, tap time, grams). Each is
        // dropped when a carb entry the candidate already sees starts within ±60 min of its meal start. nil = off.
        extraCarbs: [(meal: Date, tap: Date, grams: Double, dated: Date)]? = nil,
        // Stateless slow RC: the recorded history reaching its whole window before the first step (same export, fetched
        // further back). Read only by the slow RC; `data` keeps its usual span so nothing else changes. nil = `data`.
        slowRcPreData: PreloadedData? = nil,
        progress: (@Sendable (Double) -> Void)? = nil
    ) throws -> ClosedLoopSimResult {
        // var: --plant-behavior adds the plant person's Temporary Overrides to its override windows.
        var candTherapy = candidateTherapy ?? data.therapyTimeline

        // Run in the USER's timezone (the profile's), so oref's INTERNAL
        // time-of-day lookups — which use Calendar.current (basal-schedule lookup
        // in IobHistory, autosens hour-binning) — match the field's phone, just
        // like the adapter's explicit schedule reconstruction already does. The
        // host TZ would otherwise shift them (e.g. Berlin profile on a US host).
        // Common to baseline and candidate ⇒ identity (Δdose=0) is preserved.
        if let tz = data.therapyTimeline.scheduleTimeZone {
            NSTimeZone.default = tz
        }

        // 1. Set up mutable state.
        //
        // IMPORTANT: baseline and candidate must use the SAME code path so the
        // identity case (configs equal) gives Δdose = 0 at every step. Earlier
        // versions ran baseline through `runSweep` (precomputed-insulin path)
        // and candidate through an inline call (doses path); those two paths
        // are mathematically equivalent but numerically diverge, producing
        // non-zero Δdose at every step and compounding drift through the
        // feedback loop. Both sides now go through the engine's `step(_:)`
        // which (for LoopAdapter) calls one canonical doses-path
        // generatePrediction. Identity sanity therefore requires baseline and
        // candidate to share the SAME engine instance.
        let baselineEngine: DosingEngine = LoopAdapter()
        let candidateEngine: DosingEngine
        if let controller = externalController {
            candidateEngine = ExternalControllerAdapter(controller: .external(controller))
        } else if let controller = loopAdaptive {
            candidateEngine = ExternalControllerAdapter(controller: .loopAdaptive(controller))
        } else if useLoopMimicForCandidate {
            candidateEngine = LoopMimicViaOpenAPSAdapter()
        } else if useOpenAPSForCandidate {
            candidateEngine = OpenAPSAdapter()
        } else {
            candidateEngine = LoopAdapter()
        }
        let mgdlUnit = LoopUnit.milligramsPerDeciliter
        // Physical insulin model: therapy preset, unless a peak/DIA override is set
        // (experiment — run the whole sim against a custom "true" insulin, e.g. peak 90).
        //
        // The PLANT's insulin curve is carried by the doses themselves: Loop's
        // `glucoseEffects` reads each dose's own `insulinModel` (from its stamped
        // `insulinType`), so changing the plant means RE-STAMPING the doses on the
        // plant path, not passing a model alongside them. `insulinModel` below sizes
        // the effect windows; `patientInsulinPreset` is
        // what actually shapes the curve.
        let patientInsulinPreset = patientInsulinType ?? data.therapyTimeline.insulinType
        let insulinModel: InsulinModel = patientInsulinPreset.model
        // Re-stamp a dose list onto the patient's insulin model. nil preset ⇒ identity
        // (returns the input untouched) so default runs stay bit-identical.
        let plantStamp: ([EvalInsulinDose]) -> [EvalInsulinDose] = { doses in
            guard let pt = patientInsulinType else { return doses }
            return doses.map { var d = $0; d.insulinType = pt; return d }
        }
        if let pt = patientInsulinType {
            FileHandle.standardError.write(Data("patient insulin model INDEPENDENT of configuration: plant = \(pt) (peak \(Int(pt.peakActivity / 60))min, DIA \(String(format: "%.1f", pt.model.effectDuration / 3600))h); controller still believes \(data.therapyTimeline.insulinType)\n".utf8))
        }
        let activityDuration = insulinModel.effectDuration

        // SUBSTRATE: the actual-BG trace the whole sim runs on. When
        // kalmanSmoothing is on (default), this is the RTS-smoothed CGM
        // resampled onto the 5-min sim grid (single missing samples
        // interpolated, ≥2-sample gaps left out). It is the basis for ICE, the
        // counter, Loop's decision-time input, and the outcome stats.
        //
        // NOTE (deliberate, see AGENTS.md "RTS substrate"): the smoother's RTS
        // backward pass uses FUTURE samples, so this is NOT decision-time-clean
        // — by design. We explore the algorithm in a low-noise "ground truth"
        // space; baseline and candidate share this identical substrate, so the
        // future information is the same on both sides and cancels in every
        // experiment-vs-sanity delta. Use --no-kalman for the raw substrate.
        // physGlucose: the PHYSIOLOGY substrate — RTS-smoothed CGM on the 5-min
        // grid. Low-noise "ground truth" used ONLY for patient-physiology
        // estimation: ICE and the sensitivity-multiplier m(t) ("k") inference.
        let physGlucose: [EvalGlucoseSample]
        if decisionsFromCgm {
            // CGM-driven: substrate lives on the RAW CGM sample timestamps (no
            // resample to a regular grid). Physiology values are RTS-smoothed in
            // place (smoother keeps the input timestamps); raw values feed the
            // controller via simGlucose below. One substrate sample == one CGM ==
            // one decision.
            let sortedRaw = data.glucose.sorted { $0.startDate < $1.startDate }
            physGlucose = candidateConfig.kalmanSmoothing
                ? KalmanSmoother().smooth(samples: sortedRaw)
                : sortedRaw
        } else {
            physGlucose = candidateConfig.kalmanSmoothing
                ? Self.buildSmoothedGrid(raw: data.glucose,
                                         start: interval.start, end: interval.end,
                                         stepSec: candidateConfig.evalStep)
                : data.glucose
        }

        // simGlucose: the SIMULATOR substrate — what Loop's decision-time glucose
        // input, the counter trajectory, and the outcome stats actually run on.
        // Default: the same smoothed trace as physGlucose (legacy behavior). With
        // simRawGlucose: the simulator runs on the ORIGINAL (noisy) CGM samples
        // resampled onto physGlucose's EXACT timestamps — so the per-grid m(t)
        // and realPhysDelta arrays (indexed against physGlucose) stay aligned —
        // while physiology estimation keeps using the smoothed physGlucose. This
        // lets us estimate sensitivity in low-noise space but evaluate the
        // controller against the real noisy CGM it would actually see. Identity
        // holds: candidate doses == real ⇒ the counter reproduces whichever
        // substrate the sim runs on.
        let simGlucose: [EvalGlucoseSample] = (candidateConfig.kalmanSmoothing && candidateConfig.simRawGlucose)
            ? Self.rawGridMatching(grid: physGlucose, raw: data.glucose, unit: mgdlUnit)
            : physGlucose

        // counter_glucose: starts as actual; modified as Δdose impacts accumulate.
        // We mutate values in place at sample indices, preserving original
        // timestamps and metadata.
        let counterGlucose = simGlucose
        var counterMgdl = simGlucose.map { $0.quantity.doubleValue(for: mgdlUnit) }
        // Samples an external plant reported as "no reading" (reply null). They hold the last
        // reading's value so index-aligned bookkeeping stays finite, but they never reach the
        // candidate's glucose history (momentum, RC and the stale-CGM guard see a quiet sensor,
        // as with a field CGM gap) or the scored trace.
        var counterMissing = [Bool](repeating: false, count: counterMgdl.count)
        // Baseline always reads from actual glucose; precomputed once for GBAF lookups.
        let baselineMgdl = simGlucose.map { $0.quantity.doubleValue(for: mgdlUnit) }


        // Counterfactual mode state (only used if counterfactualMode == true).
        // counterfactualDoses replaces data.doses for the candidate's prediction
        // input — Loop sees only candidate's accumulated deliveries plus
        // pre-warmup real-pump seed + USER-INITIATED manual boluses from real
        // pump (preserved as pass-through user behavior; algorithm can't
        // predict these). Seeded with real-pump doses from
        // [evalStart - DIA, evalStart) so initial IOB at sim start matches
        // reality (otherwise candidate would start with 0 IOB).
        var baselineConfig = baselineConfig
        var candidateConfig = candidateConfig
        var counterfactualDoses: [EvalInsulinDose] = []
        var candLastAutoBolusAt: Date? = nil   // Control-IQ reference arm's lockout
        var candLastPrimerAt: Date? = nil      // E6 primer lockout
        var primerGiven: [(t: Date, u: Double)] = []   // smooth primer: doses, for primer insulin still on board
        var primerTempUntil: Date? = nil, primerTempRate = 0.0   // E6 retractable primer (temp-basal form)
        counterfactualDoses.reserveCapacity(2048)
        // The candidate's pump (CandidatePump.swift): temp expiry, basal pulses, disruptions.
        var pump = CandidatePump(pulseQuantum: candidateConfig.basalPulseQuantum)
        // Per-step rasterized real-pump deliveries:
        //   - realAutoOnlyPerStep: AUTO-only deliveries (auto-boluses + basal
        //     entries). Used as deltaDose baseline so candidate's algorithm-
        //     vs-algorithm comparison is clean.
        //   - Manual boluses are passed through separately (added to
        //     counterfactualDoses as they occur, preserving user input).
        var realAutoOnlyPerStep: [Date: Double] = [:]
        // The same auto-only field doses, unrasterized: field delivery (disruptions, manual
        // temps) integrates them over each step's own [t, stepEnd), which needn't sit on the grid.
        var realAutoOnlyDoses: [EvalInsulinDose] = []
        // Manual boluses (user-initiated) sorted by startDate, for in-loop
        // pass-through into counterfactualDoses.
        var realManualBoluses: [EvalInsulinDose] = []
        // Thinned announcing (EvalConfig.carbKeepFraction): which logged meals the candidate drops, and every logged
        // meal's [first, last] time (start or entry, over its revisions) with whether it is dropped. A manual bolus
        // inside some meal's window belongs to the nearest such meal and goes only if that meal is dropped, so a kept
        // meal keeps its own bolus when a dropped one is close by.
        let thinDroppedKeys: Set<String>
        var thinMeals: [(a: Date, b: Date, dropped: Bool)] = []
        if candidateConfig.carbKeepFraction < 1 || candidateConfig.carbStopAfterDays > 0 {
            func mealKey(_ c: EvalCarbEntry) -> String { c.revisionKey ?? String(Int(c.startDate.timeIntervalSince1970)) }
            let seed = candidateConfig.carbKeepSeed
            func unit(_ key: String) -> Double {   // FNV-1a 64 of key + seed -> [0, 1); deterministic across runs and hosts
                var h: UInt64 = 0xcbf29ce484222325
                for b in Array("\(key)|\(seed)".utf8) { h ^= UInt64(b); h = h &* 0x100000001b3 }
                return Double(h >> 11) / Double(UInt64(1) << 53)
            }
            var dropped = Set<String>()
            let keep = candidateConfig.carbKeepFraction, stopDays = candidateConfig.carbStopAfterDays
            let stopAt = interval.start.addingTimeInterval(stopDays * 86400)
            for c in data.carbs where (keep < 1 && unit(mealKey(c)) >= keep) || (stopDays > 0 && c.entryDate >= stopAt) {
                dropped.insert(mealKey(c))
            }
            thinDroppedKeys = dropped
            var extent: [String: (a: Date, b: Date)] = [:]
            for c in data.carbs where c.quantity.doubleValue(for: .gram) > 0 {
                let a = Swift.min(c.startDate, c.entryDate), b = Swift.max(c.startDate, c.entryDate)
                extent[mealKey(c)] = extent[mealKey(c)].map { (Swift.min($0.a, a), Swift.max($0.b, b)) } ?? (a, b)
            }
            thinMeals = extent.map { (a: $0.value.a, b: $0.value.b, dropped: dropped.contains($0.key)) }
                .sorted { ($0.a, $0.dropped ? 1 : 0) < ($1.a, $1.dropped ? 1 : 0) }
        } else { thinDroppedKeys = [] }
        func thinKeepsCarb(_ c: EvalCarbEntry) -> Bool {
            thinDroppedKeys.isEmpty || !thinDroppedKeys.contains(c.revisionKey ?? String(Int(c.startDate.timeIntervalSince1970)))
        }
        let thinBolusBefore = candidateConfig.carbThinBolusBeforeMin * 60, thinBolusAfter = candidateConfig.carbThinBolusAfterMin * 60
        let thinMealList = thinMeals
        func thinKeepsBolus(_ d: EvalInsulinDose) -> Bool {
            let before = thinBolusBefore, after = thinBolusAfter
            var nearest: (gap: TimeInterval, dropped: Bool)? = nil
            for m in thinMealList where d.startDate >= m.a.addingTimeInterval(-before) && d.startDate <= m.b.addingTimeInterval(after) {
                let gap = d.startDate < m.a ? m.a.timeIntervalSince(d.startDate)
                    : (d.startDate > m.b ? d.startDate.timeIntervalSince(m.b) : 0)
                // Nearest meal wins; on a tie the kept meal does (thinMeals lists kept before dropped at equal times).
                if nearest.map({ gap < $0.gap || (gap == $0.gap && $0.dropped && !m.dropped) }) ?? true { nearest = (gap, m.dropped) }
            }
            return !(nearest?.dropped ?? false)
        }
        // Fewer or smaller manual boluses (EvalConfig.manualBolusKeepFraction / manualBolusScale): which of the person's
        // manual boluses the candidate drops or scales. A bolus is a meal bolus when it falls inside some logged meal's
        // [first - before, last + after] window (the thinning window), a correction otherwise.
        let mbKeep = candidateConfig.manualBolusKeepFraction, mbScale = candidateConfig.manualBolusScale
        let mbClass = candidateConfig.manualBolusKeepClass, mbSeed = candidateConfig.manualBolusKeepSeed
        let mbActive = mbKeep < 1 || mbScale != 1
        var mbMealWindows: [(a: Date, b: Date)] = []
        if mbActive && mbClass != "all" {
            var extent: [String: (a: Date, b: Date)] = [:]
            for c in data.carbs where c.quantity.doubleValue(for: .gram) > 0 {
                let k = c.revisionKey ?? String(Int(c.startDate.timeIntervalSince1970))
                let a = Swift.min(c.startDate, c.entryDate), b = Swift.max(c.startDate, c.entryDate)
                extent[k] = extent[k].map { (Swift.min($0.a, a), Swift.max($0.b, b)) } ?? (a, b)
            }
            mbMealWindows = extent.values.map { (a: $0.a.addingTimeInterval(-thinBolusBefore), b: $0.b.addingTimeInterval(thinBolusAfter)) }
        }
        let mbWindows = mbMealWindows
        func mbTargets(_ d: EvalInsulinDose) -> Bool {
            guard mbActive else { return false }
            if mbClass == "all" { return true }
            let meal = mbWindows.contains { d.startDate >= $0.a && d.startDate <= $0.b }
            return mbClass == "meal" ? meal : !meal
        }
        func mbKeeps(_ d: EvalInsulinDose) -> Bool {
            guard mbKeep < 1, mbTargets(d) else { return true }
            var h: UInt64 = 0xcbf29ce484222325   // FNV-1a 64, as thinning: deterministic across runs and hosts
            for b in Array("\(Int(d.startDate.timeIntervalSince1970))|\(mbSeed)".utf8) { h ^= UInt64(b); h = h &* 0x100000001b3 }
            return Double(h >> 11) / Double(UInt64(1) << 53) < mbKeep
        }
        func mbScaled(_ d: EvalInsulinDose) -> EvalInsulinDose {
            guard mbScale != 1, mbTargets(d) else { return d }
            return EvalInsulinDose(deliveryType: d.deliveryType, startDate: d.startDate, endDate: d.endDate,
                                   volume: d.volume * mbScale, insulinType: d.insulinType, automatic: d.automatic)
        }
        // REAL IOB at each manual bolus (excluding the bolus itself), for IOB-aware passthrough.
        var realManualBolusRealIOB: [Double] = []
        // Plant behavior (v2): the plant's person (CandidatePerson.swift).
        var plantPerson = PlantPerson()
        if plantBehavior {
            guard externalPlant != nil else {
                throw NSError(domain: "ClosedLoopSimulator", code: 1,
                              userInfo: [NSLocalizedDescriptionKey: "plantBehavior requires an external plant"])
            }
            if candidateConfig.iceRiseBoostGain > 0 || isfBoostVetoIceRate != nil {
                FileHandle.standardError.write(Data("WARNING: --plant-behavior with an ICE rise-boost / ISF-boost veto: those read the FIELD trace's ICE and will not see plant-generated meals\n".utf8))
            }
        }

        // Pre-scale sensitivity once per candidate config (timeline doesn't
        // depend on dose history).
        let scaledSensitivity = Self.applySensitivityScaling(
            data.therapyTimeline.sensitivity,
            globalMultiplier: candidateConfig.sensitivityMultiplier,
            hourlyMultipliers: candidateConfig.sensitivityHourlyMultipliers,
            clock: candidateConfig.localClock
        )

        // PHYSIOLOGY sensitivity — the ISF of the SIMULATED BODY, used to strip the
        // field's insulin out of the observed trace (ICE) and to put the candidate's
        // insulin back in. Distinct from the controller's ISF BELIEF, which is always
        // `scaledSensitivity` (generatePrediction).
        //
        // Body ISF (`BodyISF`). With --candidate-infer-sensitivity the inferred m(t) scales
        // whichever base is chosen here.
        let schedLo = data.therapyTimeline.sensitivity.map { $0.value.doubleValue(for: mgdlUnit) }.min() ?? 0
        let schedHi = data.therapyTimeline.sensitivity.map { $0.value.doubleValue(for: mgdlUnit) }.max() ?? 0
        var bodyISFInfo = BodyISFInfo(source: "controller", isf: nil, tdd: nil, tddDays: nil, tddWindow: nil)
        let flatISF: Double? = {
            switch bodyISF {
            case .flat(let v):
                bodyISFInfo = BodyISFInfo(source: "flat", isf: v, tdd: nil, tddDays: nil, tddWindow: nil)
                return v
            case .calculated:
                guard counterfactualMode, externalPlant == nil else { return nil }
                let pre = Self.measuredTDD(doses: data.doses, basal: data.tddBasal, from: interval.start.addingTimeInterval(-BodyISF.tddDays * 86400), to: interval.start)
                let (tdd, window) = pre.map { ($0, "before") }
                    ?? (Self.measuredTDD(doses: data.doses, basal: data.therapyTimeline.basal, from: interval.start, to: interval.end).map { ($0, "window") } ?? (nil, "none"))
                guard let t = tdd else {
                    FileHandle.standardError.write(Data("WARNING: body ISF: under \(Int(BodyISF.minTDDDays)) days of dose history before or in the window; the body falls back to the configured schedule (\(String(format: "%.0f", schedLo))-\(String(format: "%.0f", schedHi)) mg/dL/U).\n".utf8))
                    bodyISFInfo = BodyISFInfo(source: "schedule (no TDD)", isf: nil, tdd: nil, tddDays: nil, tddWindow: nil)
                    return nil
                }
                let v = BodyISF.startRule(tdd: t.tdd)
                bodyISFInfo = BodyISFInfo(source: "calculated", isf: v, tdd: t.tdd, tddDays: t.days, tddWindow: window)
                if window == "window" {
                    FileHandle.standardError.write(Data("WARNING: body ISF: under \(Int(BodyISF.minTDDDays)) days of dose history before the window; TDD taken from the window itself.\n".utf8))
                }
                FileHandle.standardError.write(Data("body ISF: calculated \(String(format: "%.1f", v)) mg/dL/U = \(BodyISF.startRuleK) / TDD^\(BodyISF.startRuleB), TDD \(String(format: "%.2f", t.tdd)) U/day over \(String(format: "%.1f", t.days)) days \(window == "before" ? "before" : "of") the window (configured schedule \(String(format: "%.0f", schedLo))-\(String(format: "%.0f", schedHi)) runs the controller only)\n".utf8))
                return v
            case .schedule:
                bodyISFInfo = BodyISFInfo(source: "schedule", isf: nil, tdd: nil, tddDays: nil, tddWindow: nil)
                return nil
            case .controller:
                return nil
            }
        }()
        let physiologySensitivity: [AbsoluteScheduleValue<LoopQuantity>] = {
            if let absISF = flatISF {
                // One entry spanning the schedule's full coverage. Borrowing the span
                // (not the values) keeps the dose filter below unchanged, so the same
                // doses are modelled as in every other arm.
                let from = data.therapyTimeline.sensitivity.first?.startDate ?? interval.start
                let to = data.therapyTimeline.sensitivity.last?.endDate ?? interval.end
                return [AbsoluteScheduleValue(
                    startDate: from, endDate: to,
                    value: LoopQuantity(unit: mgdlUnit, doubleValue: absISF)
                )]
            }
            if case .controller = bodyISF { return scaledSensitivity }
            return data.therapyTimeline.sensitivity
        }()
        if case .flat(let absISF) = bodyISF {
            FileHandle.standardError.write(Data("patient ISF INDEPENDENT of configuration: plant = FLAT \(String(format: "%.4f", absISF)) mg/dL/U (configured schedule \(String(format: "%.2f", schedLo))-\(String(format: "%.2f", schedHi)) is NOT used for the plant; controller still runs it)\n".utf8))
        }

        // 2. Sequential walk
        let evalStart = interval.start.addingTimeInterval(candidateConfig.evalWarmupHours * 3600)

        // Counterfactual setup: rasterize real pump (auto-only) per step,
        // collect manual boluses for pass-through, and seed pre-sim IOB +
        // burn-in. During the burn-in period (default 6h after evalStart),
        // the sim uses real-pump deliveries (deltaDose=0, no perturbation)
        // so candidate has a fully-realistic recent dose history when its
        // counterfactual decisions start to apply.
        let cfActiveStart = counterfactualMode
            ? evalStart.addingTimeInterval(counterfactualBurnInSec)
            : evalStart
        // The counterfactual dose history holds the recorded doses ending after this; the slow RC seed adds those before.
        var cfDoseHistoryStart = Date.distantPast
        if counterfactualMode {
            // One insulin duration back. When exporting algorithm inputs, back as far as the insulin lookback instead, so
            // a long-lookback fixture holds the doses behind its whole glucose window from the first cycle (the package
            // recomputes counteraction, and the slow RC level, from them). Not the default: it moves every early cycle's
            // counteraction slightly, and every scored replay would differ from its stored stats.
            let warmupStart = evalStart.addingTimeInterval(-(candidateConfig.algorithmInputExportDir != nil
                ? Swift.max(activityDuration, candidateConfig.insulinLookbackHours * 3600) : activityDuration))
            cfDoseHistoryStart = warmupStart
            // Seed with EVERYTHING from real pump up to cfActiveStart so
            // candidate's prediction at cfActiveStart sees a fully-real recent
            // history (pre-warmup + burn-in real pump deliveries).
            counterfactualDoses = data.doses.filter {
                $0.endDate > warmupStart && $0.startDate < cfActiveStart
            }
            // CF-IDENTITY: seed the candidate with the FULL real dose history
            // (whole window, not just burn-in), and below we skip the per-step
            // candidate append. The advance then runs on real doses ⇒
            // candPhys == realPhysDelta ⇒ counter == actual (the test).
            if cfIdentity {
                counterfactualDoses = (cfIdentityDoses ?? data.doses).filter {
                    $0.endDate > warmupStart && $0.startDate < interval.end
                }
            }
            // Rasterize only AUTO deliveries (auto boluses + basal entries) —
            // manual boluses are passed through as user actions and excluded
            // from the perturbation reference.
            let autoOnlyDoses = data.doses.filter { dose in
                !(dose.deliveryType != .basal && !dose.automatic)
            }
            realAutoOnlyDoses = autoOnlyDoses
            realAutoOnlyPerStep = Self.rasterizeRealPumpPerStep(
                doses: autoOnlyDoses, start: cfActiveStart, end: interval.end,
                stepSec: candidateConfig.evalStep)
            // Collect user-initiated manual boluses that occur AFTER burn-in
            // ends, sorted by startDate, for pass-through into
            // counterfactualDoses as the sim progresses.
            //
            // excludeManualBoluses: drop them entirely so the sim's Loop owns ALL
            // dosing (meals covered only by its own COB-driven auto-bolusing).
            // Answers "how would the fully-automated system perform with NO user
            // intervention?". Burn-in seed (pre-cfActiveStart) still keeps real
            // manual boluses for IOB continuity; only post-burn-in ones are removed.
            realManualBoluses = (excludeManualBoluses || plantBehavior) ? [] : data.doses
                .filter { dose in
                    dose.deliveryType != .basal && !dose.automatic
                    && dose.startDate >= cfActiveStart && dose.startDate < interval.end
                    && thinKeepsBolus(dose)
                    && mbKeeps(dose)
                }
                .map { mbScaled($0) }
                .sorted { $0.startDate < $1.startDate }

            // IOB-aware passthrough: precompute the REAL IOB the user faced at each manual bolus
            // (from the real deployed dose stream, excluding the bolus itself). Later the bolus is
            // resized by (candidate IOB − this), so a candidate carrying more IOB delivers less.
            if candidateConfig.iobAdjustManualBoluses && !realManualBoluses.isEmpty {
                let realAnnotated = data.doses.annotated(with: data.therapyTimeline.basal, fillBasalGaps: true)
                realManualBolusRealIOB = realManualBoluses.map { mb in
                    Swift.max(0, realAnnotated.insulinOnBoard(at: mb.startDate) - mb.volume)
                }
            }
        }

        // Pre-compute the REAL-BG-DERIVED Insulin Counteraction Effect (ICE)
        // timeline. In physiological-counterfactual mode this carries the
        // user's non-insulin BG dynamics (carb absorption, exercise, dawn
        // phenomenon, sensor surprise) into the counter trajectory. The
        // counterfactual is: "the user's real-day physiology with different
        // insulin decisions". Insulin response differs (computed from
        // candidate doses each step); everything else is borrowed from reality.
        let realICE: [GlucoseEffectVelocity]
        // Per-grid-step PHYSICAL active-insulin effect of the REAL doses (EGP
        // zeroed), for the sensitivity-inference application. Stays 0 outside
        // inference mode.
        var realPhysDelta = [Double](repeating: 0, count: physGlucose.count)
        if counterfactualMode {
            let iceStart = Date()
            FileHandle.standardError.write(Data("Sim setup: doses=\(data.doses.count) glucose=\(physGlucose.count)\n".utf8))
            // Filter doses to those covered by the sensitivity schedule —
            // LoopAlgorithm.glucoseEffects preconditions on closestPrior(...)
            // returning a non-nil entry for each dose.startDate.
            let firstSensDate = physiologySensitivity.first?.startDate ?? .distantPast
            let lastSensDate = physiologySensitivity.last?.endDate ?? .distantFuture
            let safeDataDoses = data.doses.filter {
                $0.startDate >= firstSensDate && $0.startDate <= lastSensDate
            }
            // useMidAbsorptionISF: true switches to the PARALLELIZED
            // glucoseEffectsMidAbsorptionISF (DispatchQueue.concurrentPerform
            // across cores). Single-threaded glucoseEffects took 17 minutes for
            // 60 days; parallel + release build → ~30s. Mid-absorption ISF is
            // also what Loop's default config uses.
            let precomp = PrecomputedInsulinInput.build(
                doses: plantStamp(safeDataDoses),
                basal: data.therapyTimeline.basal,
                sensitivity: physiologySensitivity,
                effectsFrom: physGlucose.first?.startDate.addingTimeInterval(-insulinModel.effectDuration),
                effectsTo: physGlucose.last?.startDate,
                useMidAbsorptionISF: true
            )
            let insulinEffects = precomp.insulinEffects ?? []
            FileHandle.standardError.write(Data("PrecomputedInsulinInput.build done in \(Int(Date().timeIntervalSince(iceStart) * 1000))ms (effects entries=\(insulinEffects.count))\n".utf8))
            realICE = physGlucose.counteractionEffects(to: insulinEffects)
            FileHandle.standardError.write(Data("ICE done (entries=\(realICE.count))\n".utf8))
            // realPhysDelta is the field's PHYSICAL active-insulin effect on the
            // single mid-abs ISF timeline. ALWAYS precompute it (not just for
            // infer-sensitivity): the counter advance now uses the ONE patient
            // model `realBGdelta + m·(candPhys − realPhysDelta)` for every CF
            // comparison, with m≡1 when sensitivity isn't inferred. This is the
            // single ISF timeline used symmetrically to remove field doses and
            // add candidate doses.
            do {
                let physStart = Date()
                let plantDataDoses = plantStamp(safeDataDoses)
                for j in 1..<max(1, physGlucose.count) {   // no CGM in the window: nothing to do
                    realPhysDelta[j] = Self.physicalActiveEffectDelta(
                        doses: plantDataDoses, basal: data.therapyTimeline.basal,
                        sensitivity: physiologySensitivity,
                        from: physGlucose[j - 1].startDate, to: physGlucose[j].startDate,
                        insulinModel: insulinModel)
                }
                FileHandle.standardError.write(Data("realPhysActive precompute done in \(Int(Date().timeIntervalSince(physStart) * 1000))ms\n".utf8))
            }
        } else {
            realICE = []
        }

        // SENSITIVITY-INFERENCE m(t) timeline (fidelity mode). For each grid
        // sample, over a trailing window measure how much BG actually moved
        // (`bgDeltaWindow`) vs how much the scheduled-ISF insulin model
        // explains (`insReal = bgDeltaWindow - iceWindow`). If BG is still
        // DROPPING after subtracting modeled insulin (iceWindow < 0), the
        // insulin must have been more effective than scheduled — scale ISF up
        // by m = bgDelta/insReal, JUST enough to zero that negative residual
        // (never past it, so we never manufacture a spurious rise). Capped at
        // `inferSensitivityMax` (the "can't subtract more insulin than is
        // physically present" ceiling): when little insulin is active the cap
        // binds and the unexplained drop stays as additive ICE — the
        // exercise / low-IOB case, correctly left as non-insulin. Positive
        // residuals (carbs/EGP winning) are untouched (m = 1).
        var mByIndex = [Double](repeating: 1.0, count: physGlucose.count)
        if counterfactualMode && inferSensitivity {
            let velEps = 1.0  // mg/dL of modeled insulin over the window; below this we can't identify m
            var kStart = 0
            for j in 0..<physGlucose.count {
                let tEnd = physGlucose[j].startDate
                let tStart = tEnd.addingTimeInterval(-inferSensitivityWindowSec)
                while kStart + 1 < physGlucose.count && physGlucose[kStart + 1].startDate <= tStart { kStart += 1 }
                if physGlucose[kStart].startDate > tStart || physGlucose[kStart].startDate >= tEnd { continue }
                let bgDeltaWindow = physGlucose[j].quantity.doubleValue(for: mgdlUnit)
                    - physGlucose[kStart].quantity.doubleValue(for: mgdlUnit)
                let iceWindow = Self.integrateICE(realICE, from: physGlucose[kStart].startDate, to: tEnd)
                if iceWindow < 0 {
                    let insReal = bgDeltaWindow - iceWindow  // modeled insulin effect (negative)
                    if insReal < -velEps {
                        mByIndex[j] = min(bgDeltaWindow / insReal, inferSensitivityMax)
                    }
                }
            }
            // SMOOTHING (optional, `inferSensitivitySmoothSec > 0`). Physiology
            // belief: insulin sensitivity is a SLOWLY-varying latent state, not a
            // per-step spike. The raw per-step m is noisy (it's solved
            // independently each step to exactly zero that step's residual).
            // Smooth it with a Gaussian over a `smoothSec` timescale.
            // CRUCIAL: steps with m≈1 are "carbs/EGP masked the signal — NO
            // INFO", not "sensitivity is exactly scheduled". So they are treated
            // as MISSING (excluded from the weighted mean), and the elevated
            // latent is carried THROUGH meal windows. Where no identified
            // observation falls within the kernel support, m relaxes to 1
            // (no evidence of elevated sensitivity). This is the "carry-latent"
            // (Policy B) smoother. Identity is unaffected (m drops out when
            // candidate ≡ real), so this is pure patient-model fidelity.
            //
            // SHRINKAGE TOWARD 1 (`inferSensitivitySmoothPrior > 0`): pure
            // carry-latent over-attributes — it holds the elevated estimate as
            // long as ANY drop is within the kernel, so elevated m spreads to
            // ~84% of steps on user1. Adding a prior pseudo-observation at m=1
            // with weight w_prior (in "equivalent observations") shrinks the
            // estimate back toward 1 where identified drops are sparse:
            //   m = (Σ_obs w_k·m_k + w_prior·1) / (Σ_obs w_k + w_prior)
            // Dense drops → elevated m survives; isolated drops → pulled to 1.
            // w_prior = 0 reproduces pure carry-latent. Tune against field lows.
            if inferSensitivitySmoothSec > 0 {
                let stepSec = candidateConfig.evalStep
                let sigmaSteps = (inferSensitivitySmoothSec / stepSec) / 2.355  // FWHM → σ
                let half = max(1, Int((3.0 * sigmaSteps).rounded(.up)))
                let wPrior = max(0.0, inferSensitivitySmoothPrior)
                let raw = mByIndex
                let obs = raw.map { $0 > 1.0001 }   // identified observations only
                var smoothed = [Double](repeating: 1.0, count: raw.count)
                for i in 0..<raw.count {
                    let lo = max(0, i - half), hi = min(raw.count - 1, i + half)
                    var wsum = wPrior, vsum = wPrior   // prior pseudo-obs at m=1
                    var k = lo
                    while k <= hi {
                        if obs[k] {
                            let d = Double(k - i) / sigmaSteps
                            let w = exp(-0.5 * d * d)
                            wsum += w; vsum += w * raw[k]
                        }
                        k += 1
                    }
                    smoothed[i] = wsum > 0 ? min(vsum / wsum, inferSensitivityMax) : 1.0
                }
                mByIndex = smoothed
                FileHandle.standardError.write(Data("sensitivity-inference: smoothed m over \(Int(inferSensitivitySmoothSec/60))min (σ=\(String(format: "%.1f", sigmaSteps)) steps, prior=\(String(format: "%.1f", wPrior)))\n".utf8))
            }
            let active = mByIndex.filter { $0 > 1.0 }
            let meanActive = active.isEmpty ? 0 : active.reduce(0, +) / Double(active.count)
            FileHandle.standardError.write(Data("sensitivity-inference: m>1 at \(active.count)/\(mByIndex.count) steps (\(String(format: "%.1f", 100*Double(active.count)/Double(max(1,mByIndex.count))))%), mean m|active=\(String(format: "%.3f", meanActive)), max m=\(String(format: "%.3f", mByIndex.max() ?? 1))\n".utf8))
            // DUMP per-step NIE (de-insulinized real BG change = realBGdelta −
            // m·real_physical_insulin) + m + substrate BG, for the offline
            // perfect-foresight dosing oracle. NIE is candidate-INDEPENDENT
            // (property of the real day), so this dump is valid from any
            // fidelity run. NIE_i covers [i-1, i].
            if let dumpPath = dumpNiePath {
                let isoFmt = ISO8601DateFormatter(); isoFmt.formatOptions = [.withInternetDateTime]
                var csv = "t,nie,m,bg\n"
                csv.reserveCapacity(physGlucose.count * 48)
                for i in 1..<max(1, physGlucose.count) {
                    let bgPrev = physGlucose[i - 1].quantity.doubleValue(for: mgdlUnit)
                    let bgNow = physGlucose[i].quantity.doubleValue(for: mgdlUnit)
                    let nie = (bgNow - bgPrev) - mByIndex[i] * realPhysDelta[i]
                    csv += "\(isoFmt.string(from: physGlucose[i].startDate)),\(nie),\(mByIndex[i]),\(bgNow)\n"
                }
                try? csv.write(toFile: dumpPath, atomically: true, encoding: .utf8)
                FileHandle.standardError.write(Data("dumped NIE/m → \(dumpPath) (\(physGlucose.count - 1) rows)\n".utf8))
            }
        }

        // The person's manual boluses in the candidate arm (CandidatePerson.swift).
        var fieldBoluses = FieldManualBoluses(boluses: realManualBoluses, fieldIOB: realManualBolusRealIOB)

        // The candidate's body in counterfactual mode (CandidateBody.swift): the ICE replay, or an
        // external plant in its place. Without a counterfactual the candidate decides open loop on
        // the field's glucose and doses, and its glucose is the field's.
        let lrState = lowResponse.map { LowResponseState($0) }
        let hrState = highResponse.map { LowResponseState($0) }
        var iceBody = ICEReplayBody(
            substrate: counterGlucose, realPhysDelta: realPhysDelta, m: mByIndex,
            sensitivity: physiologySensitivity, insulinModel: insulinModel,
            patientInsulinType: patientInsulinType, counterRegOnsetMgdl: counterRegOnsetMgdl,
            counterRegGain: counterRegGain, counterRegMaxRate: counterRegMaxRate,
            gapReanchorSec: cfGapReanchorSec, evalStep: candidateConfig.evalStep,
            counterRegAbsolute: counterRegAbsolute, counterRegTauMin: counterRegTauMin,
            glucoseEffectivenessPerMin: glucoseEffectivenessPerMin,
            lowResponse: lrState, highResponse: hrState, lowResponseSubtract: lowResponseSubtract)
        if insulinGlucoseScaleCap > 0 {
            let vals = counterGlucose.map { $0.quantity.doubleValue(for: .milligramsPerDeciliter) }.filter { $0.isFinite }
            iceBody.insulinGlucoseScaleCap = insulinGlucoseScaleCap
            iceBody.insulinGlucoseScalePower = insulinGlucoseScalePower
            iceBody.insulinGlucoseRef = vals.isEmpty ? 0 : vals.reduce(0, +) / Double(vals.count)
        }

        // Pre-compute expected step count for progress reporting
        let totalDuration = max(0, interval.end.timeIntervalSince(evalStart))
        let totalSteps = max(1, Int(totalDuration / candidateConfig.evalStep) + 1)
        FileHandle.standardError.write(Data("sim setup done. totalSteps=\(totalSteps), realICE.count=\(realICE.count). entering main loop.\n".utf8))

        var steps: [ClosedLoopSimResult.Step] = []
        steps.reserveCapacity(totalSteps)

        // Hoist out of per-step loop: O(N) scan over 14k+ entries done once,
        // not 17k times. True if ANY map value departs from 1.0.
        let mapHasAnyBoost: Bool = isfMultiplierByStep.map {
            $0.values.contains(where: { abs($0 - 1.0) > 1e-9 })
        } ?? false

        // Candidate carbs; a plant-behavior run sees only those logged before the counterfactual starts.
        var candidateCarbs: [EvalCarbEntry] = (plantBehavior ? data.carbs.filter { $0.dosingVisibleDate < cfActiveStart } : data.carbs)
            .filter(thinKeepsCarb)

        // One-tap entries: visible from the tap (entryDate = tap), dated to `dated` (startDate; the tap or the meal start), 3 h absorption. They bypass
        // --no-carb-entries (that flag hides the person's own entries, not these).
        let extraEntries: [EvalCarbEntry] = (extraCarbs ?? []).compactMap { x in
            let seen = (suppressCarbs ? [] : candidateCarbs).contains { abs($0.startDate.timeIntervalSince(x.meal)) <= 3600 }
            return seen ? nil : EvalCarbEntry(startDate: x.dated, entryDate: x.tap, dosingVisibleDate: x.tap,
                                              quantity: LoopQuantity(unit: .gram, doubleValue: x.grams), absorptionTime: 3 * 3600)
        }
        if extraCarbs != nil { FileHandle.standardError.write(Data("One-tap entries: \(extraEntries.count) of \(extraCarbs!.count) kept (others already entered)\n".utf8)) }

        // Cross-cycle sensitive-mode level (EvalConfig.sensitiveMode*): EWMA of recent
        // NEGATIVE discrepancies that raises effective ISF on future cycles to prevent a
        // delayed second low. Off when tau==0 or gain==0.
        let sensModeDecay = candidateConfig.sensitiveModeTauSec > 0
            ? exp(-candidateConfig.evalStep / candidateConfig.sensitiveModeTauSec) : 0.0
        let sensModeOn = candidateConfig.sensitiveModeTauSec > 0 && candidateConfig.sensitiveModeGain > 0
        var sensModeLevel = 0.0
        // Slow (day-scale) RC (EvalConfig.slowRc*): EWMA of the SIGNED per-step
        // discrepancy over hours; positive level (BG running above forecast) lowers
        // effective ISF, negative raises it, clamped to [slowRcMin, slowRcMax]. Off when tau==0 or gain==0.
        let slowRcOn = (candidateConfig.slowRcTauSec > 0 || candidateConfig.slowRcIntegral) && candidateConfig.slowRcGain != 0
        var slowRcLastRise: Date? = nil   // quiet-period slow RC: last meal-like rise on the candidate's CGM
        var slowRcLevel = 0.0          // ewma: EWMA of the residual; integral: log of the ISF multiplier
        var slowRcLastLow: Date? = nil
        var slowRcResetIdx = 0
        var slowRcHistory: [(t: Date, r: Double, decay: Double)] = []   // stateless form: the residuals in the window
        var slowRcLastIceEnd: Date? = nil                                  // stateless form: the last interval counted
        var slowRcLastRecompute: Date? = nil                               // stateless form: the last full read of the window
        var slowRcExcluded = Set<Date>()                                   // stateless form: interval ends a freeze kept out
        var slowRcNewEnds: [Date] = []                                     // stateless form: intervals this step's read added
        let slowRcGated = !candidateConfig.slowRcGateWindows.isEmpty
        func slowRcClip(_ x: Double) -> Double {   // the residual clip (B form); identity when slowRcClipMgdl == 0
            let c = candidateConfig.slowRcClipMgdl, p = candidateConfig.slowRcClipP
            return c > 0 ? (p > 0 ? x / pow(1 + pow(abs(x) / c, p), 1 / p) : Swift.max(-c, Swift.min(c, x))) : x
        }
        func slowRcMinAt(_ t: Date) -> Double {
            candidateConfig.slowRcGateWindows.first { $0.start <= t && t < $0.end }?.min ?? candidateConfig.slowRcMin
        }

        // When decisions happen and which are skipped (DecisionTiming.swift).
        var timing = DecisionTiming(
            decisionTimes: decisionTimes, decisionsFromCgm: decisionsFromCgm, substrate: simGlucose,
            from: evalStart, to: interval.end, evalStep: candidateConfig.evalStep,
            cgmStaleGuardSec: cgmStaleGuardSec, noDoseGuardTimes: noDoseGuardTimes,
            bolusInProgressTimes: bolusInProgressTimes, tempStrategyTimes: tempStrategyTimes,
            outages: outages, outageBasalContinuesReasons: outageBasalContinuesReasons,
            timeBasedAF: enableTimeBasedAF)
        // The candidate's body under --external-plant (CandidateBody.swift). Doses already in
        // counterfactualDoses here are the seeded history; later ones are forwarded by insertion.
        let plantBody = externalPlant.map {
            ExternalPlantBody(plant: $0, substrate: counterGlucose, gapReanchorSec: cfGapReanchorSec,
                              seedCount: counterfactualDoses.count)
        }
        // Advance the plant to `t1` and apply its person's actions (--plant-behavior).
        // Returns the grams of carbs the plant's person entered.
        func advancePlant(through t1: Date, now: Date, state: [String: Double]) throws -> Double {
            let reply = try plantBody!.advance(through: t1, now: now, state: state, doses: counterfactualDoses,
                                               counter: &counterMgdl, missing: &counterMissing)
            return plantBehavior ? plantPerson.receive(reply, carbs: &candidateCarbs, therapy: &candTherapy) : 0.0
        }
        // A cycle with no decision still delivers; manual boluses still happen. Until 2026-10-24 nothing
        // was appended, so an external plant, which delivers only what it is sent, got no insulin
        // (additive v05073: 0.01 U over a 23 h sensor gap, BG to 442). What the pump does depends on why:
        // - no CGM near t, or a candidate CGM with no reading: the pump is fine, Loop can't decide; it
        //   runs its last command until that expires, then the schedule;
        // - the field's no-dose guard: the pump's own state is the question (pump data too old, a
        //   suspend, the pod off), so it runs what the field recorded, as in a disruption (x334 07-14:
        //   a 4.3 h field suspend inside a 92%-guard span).
        // --cf-identity keeps the real record.
        func runUnattended(_ t: Date, _ stepEnd: Date, fieldRecord: Bool) {
            guard counterfactualMode && t >= cfActiveStart else { return }
            if !cfIdentity {
                let (running, _) = fieldRecord
                    ? pump.fieldRecordRate(at: t, fieldDoses: data.doses, fieldSchedule: data.therapyTimeline.basal)
                    : pump.lastCommandRate(at: t, schedule: candTherapy.basal)
                let d = pump.deliver(from: t, to: stepEnd, rate: running, bolus: 0,
                                     fieldRecord: fieldRecord ? realAutoOnlyDoses : nil,
                                     fieldSchedule: data.therapyTimeline.basal, schedule: candTherapy.basal)
                counterfactualDoses.append(EvalInsulinDose(
                    deliveryType: .basal, startDate: t, endDate: d.tempSegEnd, volume: d.tempVolume,
                    insulinType: data.therapyTimeline.insulinType, automatic: true))
                if d.tempSegEnd < stepEnd {
                    counterfactualDoses.append(EvalInsulinDose(
                        deliveryType: .basal, startDate: d.tempSegEnd, endDate: stepEnd, volume: d.schedRemainder,
                        insulinType: data.therapyTimeline.insulinType, automatic: true))
                }
            }
            fieldBoluses.passThroughSkipped(t: t, stepEnd: stepEnd, identity: cfIdentity, into: &counterfactualDoses)
        }
        // Plant carbs entered during a catch-up call, counted into the step that made it.
        var catchUpPlantCarbsG = 0.0
        // C50 entry-rate gate state. The base and auto configs are fixed here; each decision picks one and sets its needs.
        let gateBaseConfig = candidateConfig
        let gateAutoConfig = entryGate.map { $0.autoOptions(candidateConfig) }
        var gateStarted = false, gateAuto = false, gateRate = Double.nan
        var gateSwitchAt: Date? = nil, gateRampFrom = entryGate?.baseNeeds ?? 1, gateNeedsNow = entryGate?.baseNeeds ?? 1
        // E68c needs rule state: the base config is fixed here; each recompute sets the needs in force.
        let ruleBaseConfig = candidateConfig
        var ruleNext = interval.start, ruleNeedsNow = needsRule?.baseNeeds ?? 1
        for stepIdx in 0..<timing.stepTimes.count {
            let t = timing.stepTimes[stepIdx]
            // Interval to the next decision (= next CGM in CGM-driven mode).
            let stepEnd = timing.stepEnd(stepIdx)
            let stepDur = max(1.0, stepEnd.timeIntervalSince(t))
            // Bring the external plant up to this decision. A step that ended early never called
            // it, so the samples since then still hold FIELD values, and this decision would read
            // them as the candidate's own (a withheld reading would also look present).
            if let pb = plantBody, let through = pb.advancedThrough, through < t {
                var st = pb.lastState
                let li = Self.latestGlucoseIndex(at: through, in: counterGlucose)
                st["bg"] = counterMgdl[li]
                catchUpPlantCarbsG += try advancePlant(through: t, now: t, state: st)
            }
            // C50: entry rate -> state -> this decision's candidate config (before the strategy override below).
            if let g = entryGate, let autoCfg = gateAutoConfig {
                gateRate = g.rate(at: t, carbs: suppressCarbs ? [] : candidateCarbs, start: interval.start)
                let was = gateAuto
                let first = !gateStarted
                if first { gateAuto = gateRate < g.thresholdPerDay; gateStarted = true }   // starts in its state, no ramp
                else if !gateAuto && gateRate < g.thresholdPerDay { gateAuto = true }
                else if gateAuto && gateRate >= g.thresholdPerDay + g.hysteresis { gateAuto = false }
                if gateAuto != was && !first { gateSwitchAt = t; gateRampFrom = gateNeedsNow }
                let target = gateAuto ? (g.auto.insulinNeeds ?? g.baseNeeds) : g.baseNeeds
                if g.rampHours > 0, let s0 = gateSwitchAt {
                    let f = Swift.min(1.0, Swift.max(0.0, t.timeIntervalSince(s0) / (g.rampHours * 3600)))
                    gateNeedsNow = gateRampFrom + (target - gateRampFrom) * f
                } else { gateNeedsNow = target }
                var gc = g.withNeeds(gateAuto ? autoCfg : gateBaseConfig, gateNeedsNow)
                gc.useTempBasalStrategy = candidateConfig.useTempBasalStrategy   // keep the per-cycle strategy state
                candidateConfig = gc
            }
            // E68c: recompute the needs factor at each period boundary from field CGM before the start and the replay's own after.
            if let r = needsRule {
                if t >= ruleNext {
                    var smp = r.pre.filter { $0.t < interval.start }
                    let lo = t.addingTimeInterval(-r.windowDays * 86400 - 5 * 3600)
                    for i in 0..<counterGlucose.count where !counterMissing[i] {
                        let ti = counterGlucose[i].startDate
                        if ti >= interval.start && ti >= lo && ti < t { smp.append(NeedsRule.Sample(t: ti, bg: counterMgdl[i])) }
                    }
                    ruleNeedsNow = r.compute(at: t, samples: smp).needs
                    while ruleNext <= t { ruleNext = ruleNext.addingTimeInterval(r.periodHours * 3600) }
                }
                var rc = r.withNeeds(ruleBaseConfig, ruleNeedsNow)
                rc.useTempBasalStrategy = candidateConfig.useTempBasalStrategy   // keep the per-cycle strategy state
                candidateConfig = rc
            }
            // Per-cycle dosing strategy (mixed-strategy donors).
            if let tempMode = timing.useTempBasalStrategy(at: t) {
                baselineConfig.useTempBasalStrategy = tempMode
                candidateConfig.useTempBasalStrategy = tempMode
            }
            // Scheduled basal delivered over the actual interval (over a CGM gap,
            // scheduled basal really did run, so stepDur is correct). In default
            // mode stepDur == evalStep so every duration below is byte-identical.
            // Per-step sensitive-mode decay (default mode: stepDur == evalStep ⇒
            // equals the hoisted sensModeDecay constant).
            let sensModeDecayStep = candidateConfig.sensitiveModeTauSec > 0
                ? exp(-stepDur / candidateConfig.sensitiveModeTauSec) : 0.0
            _ = sensModeDecay  // hoisted constant kept for reference; per-step value used below
            let slowRcDecayStep = candidateConfig.slowRcTauSec > 0
                ? exp(-stepDur / candidateConfig.slowRcTauSec) : 0.0
            if let progress, totalSteps > 1 {
                progress(min(Double(stepIdx) / Double(totalSteps - 1), 1.0))
            }

            // ----- SKIPPED CYCLES: no CGM near t, or the field controller couldn't dose -----
            // Manual boluses still happened and pass through into the candidate's history.
            if let why = timing.skip(at: t) {
                runUnattended(t, stepEnd, fieldRecord: why == .noDoseGuard)
                continue
            }
            let timeBasedAFScale = timing.timeBasedAFScale(at: t)

            // ----- BASELINE step: actual glucose, actual doses, baselineConfig.
            // Apply sensor cap: real CGMs (Dexcom G6/G7, Libre) peg at ~400 mg/dL,
            // so the controller never sees BG above the cap. The counter / scoring
            // still uses uncapped values. When sensorCapMgdl <= 0, no cap is applied.
            let baselineGlucose = sensorCapMgdl > 0
                ? Self.capGlucoseToSensor(simGlucose, capMgdl: sensorCapMgdl, unit: mgdlUnit)
                : simGlucose
            let baselineBuilder = InputWindowBuilder(
                glucose: baselineGlucose,
                doses: data.doses,
                carbs: suppressCarbs ? [] : data.carbs,
                therapyTimeline: data.therapyTimeline,
                config: baselineConfig
            )
            var baselineDose: Double
            var baselineTempAction = "set"
            var baselineEventualBG = Double.nan
            var baselineIOB = Double.nan
            var baselineCOB = Double.nan
            var baselineMomentum = Double.nan
            var baselineRC = Double.nan
            var baselineDiscrepancy = Double.nan
            var baselinePredCurve: [Double] = []
            // The low-response model may read each arm's forecast (anticipation source "forecast"): keep the curves then too.
            let lowResponseReadsForecast = (lrState?.usesForecast ?? false) || (hrState?.usesForecast ?? false)
            if let baselineInput = baselineBuilder.buildInput(at: t, decisionAnchor: t) {
                let br = baselineEngine.step(EngineStepRequest(
                    t: t,
                    input: baselineInput,
                    config: baselineConfig,
                    therapy: data.therapyTimeline,
                    glucoseMgdl: baselineMgdl,
                    glucoseSamples: simGlucose,
                    tddDoses: data.doses,
                    orefPumpHistoryDoses: data.doses,
                    timeBasedAFScale: timeBasedAFScale
                ))
                baselineDose = br.dose
                baselineTempAction = br.tempAction
                Self.writeAlgorithmInput(br.algorithmInputFixture, dir: baselineConfig.algorithmInputExportDir, t: t, arm: "baseline")
                baselineEventualBG = br.prediction.glucose.last?.quantity.doubleValue(for: mgdlUnit) ?? .nan
                if baselineConfig.exportForecastCurve || lowResponseReadsForecast {
                    baselinePredCurve = br.prediction.glucose.map { $0.quantity.doubleValue(for: mgdlUnit) }
                }
                baselineIOB = br.prediction.activeInsulin ?? .nan
                baselineCOB = br.prediction.activeCarbs ?? .nan
                func netMgdl(_ arr: [GlucoseEffect]) -> Double {
                    // Empty effect array = the effect was gated off / not produced ⇒ 0 contribution.
                    guard let f = arr.first, let l = arr.last else { return 0.0 }
                    return l.quantity.doubleValue(for: mgdlUnit) - f.quantity.doubleValue(for: mgdlUnit)
                }
                baselineMomentum = netMgdl(br.prediction.effects.momentum)
                baselineRC = netMgdl(br.prediction.effects.retrospectiveCorrection)
                baselineDiscrepancy = br.prediction.effects.retrospectiveGlucoseDiscrepancies.last?.quantity.doubleValue(for: mgdlUnit) ?? 0.0
                // Per-component forecast dump (diagnostic): FORECAST_COMPONENT_DUMP=<ISO-date-prefix>
                // dumps, for each cycle whose timestamp starts with that prefix, the total forecast
                // plus each component's ISOLATED contribution curve (predictGlucose with only that
                // effect), 5-min spaced from t, as one JSON line to stderr. Run the FULL window for
                // faithful IOB/RC state; the date filter limits output to the cycles under study.
                if let ddate = ProcessInfo.processInfo.environment["FORECAST_COMPONENT_DUMP"],
                   Self.isoNoFrac.string(from: t).hasPrefix(ddate),
                   let startG = br.prediction.glucose.first {
                    let eff = br.prediction.effects
                    func comp(_ mom: [GlucoseEffect], _ effs: [[GlucoseEffect]]) -> [Double] {
                        LoopMath.predictGlucose(startingAt: startG, momentum: mom, effects: effs.filter { !$0.isEmpty })
                            .map { ($0.quantity.doubleValue(for: mgdlUnit) * 10).rounded() / 10 }
                    }
                    let obj: [String: Any] = [
                        "t": Self.isoNoFrac.string(from: t),
                        "full": comp(eff.momentum, [eff.insulin, eff.carbs, eff.retrospectiveCorrection]),
                        "mom":  comp(eff.momentum, []),
                        "ins":  comp([], [eff.insulin]),
                        "carb": comp([], [eff.carbs]),
                        "rc":   comp([], [eff.retrospectiveCorrection]),
                    ]
                    if let d = try? JSONSerialization.data(withJSONObject: obj) {
                        FileHandle.standardError.write(d); FileHandle.standardError.write(Data("\n".utf8))
                    }
                }
            } else {
                baselineDose = 0
            }

            // ----- CANDIDATE step: counter glucose, doses, candidateConfig.
            // Normal mode: combined = real pump + virtual marginal deltas.
            // Counterfactual mode active (t >= cfActiveStart): candidate sees
            //   ONLY its own delivery history (real-pump warmup+burn-in seed
            //   + counterfactual deliveries so far).
            // Counterfactual burn-in (t < cfActiveStart): candidate sees real
            //   pump deliveries (counterfactualDoses already seeded with all
            //   real pump up to cfActiveStart, so it's equivalent).
            let cfActive = counterfactualMode && t >= cfActiveStart
            let combinedDoses: [EvalInsulinDose]
            if decisionTimeReplay {
                combinedDoses = data.doses                 // identical real insulin history
            } else if counterfactualMode {
                combinedDoses = counterfactualDoses
            } else {
                combinedDoses = data.doses                 // no counterfactual: open loop on the field's doses
            }

            // Snapshot candidate glucose from counter_mgdl. Unchanged samples reuse
            // the original EvalGlucoseSample object; touched indices get a new one.
            let counterSamples = zip(counterGlucose, counterMgdl).enumerated().compactMap { (i, sv) -> EvalGlucoseSample? in
                let (s, v) = sv
                if counterMissing[i] { return nil }
                if v == s.quantity.doubleValue(for: mgdlUnit) { return s }
                return EvalGlucoseSample(
                    startDate: s.startDate,
                    quantity: LoopQuantity(unit: mgdlUnit, doubleValue: v),
                    provenanceIdentifier: s.provenanceIdentifier,
                    isDisplayOnly: s.isDisplayOnly,
                    wasUserEntered: s.wasUserEntered,
                    condition: s.condition,
                    trendRate: s.trendRate,
                    receivedDate: s.receivedDate
                )
            }
            // Sensor cap (Dexcom-like 400) applied to what the candidate algorithm
            // sees. counterSamples / counterMgdl remain uncapped for advance + scoring.
            let candidateSensorSamples = decisionTimeReplay
                ? baselineGlucose                          // identical real glucose the baseline sees
                : (sensorCapMgdl > 0
                    ? Self.capGlucoseToSensor(counterSamples, capMgdl: sensorCapMgdl, unit: mgdlUnit)
                    : counterSamples)
            let candidateBuilder = InputWindowBuilder(
                glucose: candidateSensorSamples,
                doses: combinedDoses,
                carbs: extraEntries.isEmpty ? (suppressCarbs ? [] : candidateCarbs) : ((suppressCarbs ? [] : candidateCarbs) + extraEntries).sorted { $0.startDate < $1.startDate },
                therapyTimeline: candTherapy,
                config: candidateConfig
            )
            guard let candidateInput = candidateBuilder.buildInput(at: t, decisionAnchor: t) else {
                runUnattended(t, stepEnd, fieldRecord: false)
                continue
            }
            // ----- CANDIDATE step: candidate's Loop sees the per-step ISF
            // schedule (if any) and emits a dose.
            var candidateDose: Double
            var candidateBolus: Double
            var candidateManualBolusRec = Double.nan
            var stepPlantBolusU = 0.0, stepPlantCarbsG = catchUpPlantCarbsG, plantBolusNowU = 0.0
            catchUpPlantCarbsG = 0
            var candidateTempRate: Double
            var candidateTempAction = "set"
            var candidateEventualBG = Double.nan
            var candidatePredCurve: [Double] = []
            var candidateIOB = Double.nan
            var candidateCOB = Double.nan
            var candidateMomentum = Double.nan
            var candidateRC = Double.nan
            var candidateMomentumMarginal = Double.nan
            var candidateRCMarginal = Double.nan
            var candidateAutosensRatio = Double.nan
            var candidateMinGuardBG = Double.nan
            var candidateMinPredBG = Double.nan
            var candidateICE = Double.nan
            var candidateCarbEffect = Double.nan
            var candidateDiscrepancy = Double.nan
            var candidateSensModeMult = Double.nan
            var candidateSlowRcLevel = Double.nan
            var candidateSlowRcMult = Double.nan
            var candidateRunwayShift = Double.nan, candidatePostlowRiseCut = Double.nan, candidateBandDepth = Double.nan
            do {
                let csvIsfMult: Double
                if let m = isfMultiplierByStep, !m.isEmpty {
                    let rounded = Date(timeIntervalSince1970:
                        (t.timeIntervalSince1970 / candidateConfig.evalStep).rounded() * candidateConfig.evalStep)
                    csvIsfMult = m[rounded] ?? 1.0
                } else {
                    csvIsfMult = 1.0
                }
                let perStepMapForLoop = isfMultiplierByStep
                let csvIsfEnabled = abs(csvIsfMult - 1.0) > 1e-9 || mapHasAnyBoost
                // Cross-cycle sensitive-mode ISF bump (>=1 damp; always safe to apply).
                let sensModeMult = sensModeOn ? Swift.min(2.0, 1.0 + candidateConfig.sensitiveModeGain * sensModeLevel) : 1.0
                candidateSensModeMult = sensModeMult
                // Stateless form: Loop recomputes the level each cycle from its whole window of history, at the scheduled ISF
                // (LoopAlgorithm.slowRetrospectiveCorrectionLevel): carb absorption observed after an interval revises that
                // interval's residual, and the level is warm from the first cycle. Read the window here on the first step
                // and every slowRcRecomputeSec after it; between reads, each new interval is appended as computed live.
                if slowRcOn && candidateConfig.slowRcWindowSec > 0 && !candidateConfig.slowRcIntegral
                    && (candidateConfig.slowRcRecomputeSec <= 300   // every cycle, however irregular the cycles are
                        || slowRcLastRecompute.map({ t.timeIntervalSince($0) >= candidateConfig.slowRcRecomputeSec - 1 }) ?? true) {
                    slowRcLastRecompute = t
                    var seedConfig = candidateConfig
                    seedConfig.glucoseLookbackHours = candidateConfig.slowRcWindowSec / 3600
                    seedConfig.insulinLookbackHours = candidateConfig.slowRcWindowSec / 3600 + Self.slowRcSeedInsulinExtraHours
                    seedConfig.carbLookbackHours = candidateConfig.slowRcWindowSec / 3600 + Self.slowRcSeedInsulinExtraHours
                    // The candidate's own doses, and the recorded ones before them (the history before the first step).
                    let seedDoses = combinedDoses.isEmpty ? data.doses
                        : (data.doses.filter { $0.endDate <= cfDoseHistoryStart } + combinedDoses).sorted { $0.startDate < $1.startDate }
                    // Before the data's own span: the recorded glucose and carbs (thinned as the candidate's are), and the
                    // recorded therapy when the candidate runs the field's.
                    let hist = slowRcPreData ?? data
                    let gFirst = candidateSensorSamples.first?.startDate ?? t, cFirst = data.carbs.first?.startDate ?? t
                    let seedGlucose = hist.glucose.filter { $0.startDate < gFirst } + candidateSensorSamples
                    let seedCarbs = hist.carbs.filter { $0.startDate < cFirst && thinKeepsCarb($0) } + candidateBuilder.carbs
                    let seedBuilder = InputWindowBuilder(glucose: seedGlucose, doses: seedDoses, carbs: seedCarbs,
                                                         therapyTimeline: candidateTherapy == nil && !plantBehavior ? hist.therapyTimeline : candTherapy,
                                                         config: seedConfig)
                    if let seedInput = seedBuilder.buildInput(at: t, decisionAnchor: t) {
                        let seed = candidateEngine.step(EngineStepRequest(
                            t: t, input: seedInput, config: candidateConfig, therapy: candTherapy,
                            glucoseMgdl: decisionTimeReplay ? baselineMgdl : counterMgdl,
                            glucoseSamples: decisionTimeReplay ? simGlucose : counterGlucose,
                            extraISFMultiplier: sensModeMult, forecastOffsetMgdl: 0, perStepIsfMultByTime: nil,
                            isfBoostActiveOnly: isfBoostActiveOnly, egpPhysicalDecomposition: egpPhysicalDecomposition,
                            tddDoses: data.doses, orefPumpHistoryDoses: data.doses))
                        slowRcHistory.removeAll()
                        slowRcNewEnds.removeAll()
                        let previousEnd = slowRcLastIceEnd
                        for x in Self.slowRcResiduals(effects: seed.prediction.effects, input: seedInput,
                                                      absorption: candidateConfig.carbAbsorptionModel.model,
                                                      now: loopEvalPredictionStart(t: t, glucose: seedInput.glucose, config: candidateConfig),
                                                      window: candidateConfig.slowRcWindowSec) {
                            slowRcLastIceEnd = x.end
                            if slowRcExcluded.contains(x.end) { continue }
                            if previousEnd.map({ x.end > $0 }) ?? false { slowRcNewEnds.append(x.end) }
                            slowRcHistory.append((x.end, slowRcClip(x.r), exp(-x.duration / candidateConfig.slowRcTauSec)))
                        }
                        slowRcLevel = slowRcHistory.reduce(0.0) { $1.decay * $0 + (1.0 - $1.decay) * $1.r }
                    }
                }
                let slowRcRaw = candidateConfig.slowRcIntegral ? exp(slowRcLevel) : 1.0 - candidateConfig.slowRcGain * slowRcLevel
                let slowRcMult = slowRcOn
                    ? Swift.max(slowRcGated ? slowRcMinAt(t) : candidateConfig.slowRcMin, Swift.min(candidateConfig.slowRcMax, slowRcRaw))
                    : 1.0
                if slowRcOn { candidateSlowRcLevel = slowRcLevel; candidateSlowRcMult = slowRcMult }
                // ICE RISE-BOOST (rise side of the unified ICE-response term): attack a
                // SUSTAINED, actively-driven high. A positive forecast offset when BG is
                // high AND the trailing ICE rate is positive (BG being pushed up = a real
                // persistent high, not a resolving spike). Skips transient/resolving highs
                // (where uniform GBAF causes lows). Forecast-side (§2). Causal: trailing
                // ICE uses only past samples.
                var iceRiseBoostOffset = 0.0
                // ANTICIPATION forecast offset (per-step, from the meal-anticipation
                // predictor CSV): a positive BG offset added to Loop's forecast so it
                // pre-doses for predicted-but-unannounced carb pressure. Forecast-side
                // (§2). Values already scaled conservatively by the CSV producer.
                let anticipationOffset: Double = {
                    guard let om = forecastOffsetByStep, !om.isEmpty else { return 0.0 }
                    let r = Date(timeIntervalSince1970:
                        (t.timeIntervalSince1970 / candidateConfig.evalStep).rounded() * candidateConfig.evalStep)
                    return om[r] ?? 0.0
                }()
                // ISF-fade: scale the boost gain by aggressiveness so the high-attack
                // auto-disables (→ pure smairc) as the lows budget tightens (ISF rises).
                var iceRiseBoostGainEff = candidateConfig.iceRiseBoostGain
                if candidateConfig.iceRiseBoostIsfFadeHi > candidateConfig.iceRiseBoostIsfFadeLo {
                    let isfM = candidateConfig.sensitivityMultiplier
                    let fade = Swift.max(0.0, Swift.min(1.0,
                        (candidateConfig.iceRiseBoostIsfFadeHi - isfM)
                        / (candidateConfig.iceRiseBoostIsfFadeHi - candidateConfig.iceRiseBoostIsfFadeLo)))
                    iceRiseBoostGainEff *= fade
                }
                if iceRiseBoostGainEff > 0 {
                    let bIdx = Self.latestGlucoseIndex(at: t, in: counterGlucose)
                    let curBgRB = counterMgdl[bIdx]
                    let lo = candidateConfig.iceRiseBoostBgLo, hi = candidateConfig.iceRiseBoostBgHi
                    let gate = hi > lo ? Swift.max(0.0, Swift.min(1.0, (curBgRB - lo) / (hi - lo)))
                                       : (curBgRB >= hi ? 1.0 : 0.0)
                    if gate > 0 {
                        let tau = candidateConfig.iceRiseBoostTauSec
                        let iceRate = Self.integrateICE(realICE, from: t.addingTimeInterval(-tau), to: t) / (tau / 60.0)
                        let driven = Swift.max(0.0, iceRate - candidateConfig.iceRiseBoostThresh)
                        iceRiseBoostOffset = iceRiseBoostGainEff * gate * driven
                        // Lows-coupling (unification): damp the high-attack when recently
                        // sensitive (sensMode level R elevated) — don't attack a high that
                        // may flip into a low. R is the same negative-ICE memory sensMode uses.
                        if candidateConfig.iceRiseBoostSensSuppress > 0 {
                            iceRiseBoostOffset *= Swift.max(0.0, 1.0 - candidateConfig.iceRiseBoostSensSuppress * sensModeLevel)
                        }
                    }
                }
                // Decision-time replay: candidate momentum/velocity reads the SAME real
                // glucose the baseline saw (not the counter trajectory).
                let candMomentumMgdl = decisionTimeReplay ? baselineMgdl : counterMgdl
                let candMomentumSamples = decisionTimeReplay ? simGlucose : counterGlucose
                // oref pump-history window (24h) for autosens: combinedDoses only reaches
                // back to warmupStart (evalStart - activityDuration), which for a cycle
                // early in the eval is < 24h. Before the candidate went active it used
                // REAL insulin, so prepend the real doses older than the candidate's
                // earliest entry to complete the 24h window (data.doses spans the full run).
                let orefHistDoses: [EvalInsulinDose]
                if let earliest = combinedDoses.first?.startDate {
                    orefHistDoses = EvaluationEngine.mergeSorted(
                        data.doses.filter { $0.startDate < earliest }, combinedDoses)
                } else {
                    orefHistDoses = data.doses
                }
                // Needs form: the slow RC level scales basal and carb ratio with ISF, like an insulin-needs override.
                let slowRcNeeds = candidateConfig.slowRcNeeds && slowRcOn ? 1.0 / slowRcMult : 1.0
                var stepInput = Self.scaledNeeds(candidateInput, slowRcNeeds), stepOrefHist = orefHistDoses
                func doStep(_ map: [Date: Double]?, isfMult: Double? = nil) -> EngineStepResult {
                    candidateEngine.step(EngineStepRequest(
                        t: t, input: stepInput, config: candidateConfig,
                        therapy: candTherapy, glucoseMgdl: candMomentumMgdl,
                        glucoseSamples: candMomentumSamples,
                        extraISFMultiplier: isfMult ?? sensModeMult * slowRcMult,
                        forecastOffsetMgdl: iceRiseBoostOffset + anticipationOffset,
                        perStepIsfMultByTime: map,
                        isfBoostActiveOnly: isfBoostActiveOnly,
                        egpPhysicalDecomposition: egpPhysicalDecomposition,
                        tddDoses: data.doses,
                        orefPumpHistoryDoses: stepOrefHist,
                        timeBasedAFScale: timeBasedAFScale,
                        lastAutoBolusAt: candLastAutoBolusAt))
                }
                // Forecast-gated boost (lows-protection): a boost (mult<1) is only
                // applied if the candidate's UNBOOSTED forecast PEAK (highest BG
                // expected over the horizon = real headroom) exceeds the gate. Fires
                // when BG is high OR climbing (TIR-useful, incl. unannounced-meal
                // rises); suppresses only the comfortable-and-falling case where the
                // boost would float into a developing low. NB: gating on EVENTUAL BG
                // is wrong — Loop drives eventual to target, so it rarely clears the
                // gate and over-suppresses. The damp direction (mult>=1) is always kept.
                // Primary lows-protection: an INTRADAY ICE veto. Suppress the boost
                // when the recent insulin-counteraction effect is sufficiently negative
                // — non-insulin drivers are currently pulling BG down (a sensitive
                // moment, ICE<0 ⟺ high local-ISF), so adding insulin would float into a
                // developing drop. Forecast-peak gate kept as a secondary option.
                func decide() -> EngineStepResult {
                    let wantBoost = csvIsfMult < 1.0 - 1e-9
                    if wantBoost, let iceR = isfBoostVetoIceRate {
                        let iceRate = Self.integrateICE(realICE, from: t.addingTimeInterval(-1800), to: t) / 30.0
                        return (iceRate < -iceR) ? doStep(nil) : doStep(perStepMapForLoop)
                    } else if wantBoost, let gate = isfBoostGateEventualMgdl {
                        let unboosted = doStep(nil)
                        let peak = unboosted.prediction.glucose.map {
                            $0.quantity.doubleValue(for: mgdlUnit)
                        }.max() ?? .nan
                        return (peak.isFinite && peak > gate) ? doStep(perStepMapForLoop) : unboosted
                    }
                    return doStep(csvIsfEnabled ? perStepMapForLoop : nil)
                }
                var result = decide()
                var calcRecShown: Double? = nil
                // Plant behavior: the boluses the plant's person asked for during the previous step act
                // now, as ratio x the bolus-calculator recommendation computed here (plant carbs entered
                // last step are already visible to it). The bolus goes into the dose history FIRST and the
                // automatic dose is decided with it, as in real Loop, where the cycle after a user bolus
                // sees it. Deciding the automatic dose without it delivered the calculator's dose plus
                // the application factor's share of the same meal (~1.4x per meal for auto-bolus users).
                if plantBehavior && cfActive && !cfIdentity && !plantPerson.pendingBoluses.isEmpty {
                    let vol = plantPerson.takeBolus(recommendation: result.manualBolusRec,
                                                    maxBolus: data.therapyTimeline.maxBolus(at: t))
                    if vol > 0 {
                        // Dated 1 s before the decision: the input builder keeps only doses before the
                        // decision anchor (a dose at the anchor is this decision's own output).
                        let tb = t.addingTimeInterval(-1)
                        let pb = EvalInsulinDose(deliveryType: .bolus, startDate: tb, endDate: tb, volume: vol,
                                                 insulinType: data.therapyTimeline.insulinType, automatic: false)
                        plantBolusNowU = vol
                        counterfactualDoses.append(pb)
                        stepOrefHist = EvaluationEngine.mergeSorted(orefHistDoses, [pb])
                        let withBolus = InputWindowBuilder(
                            glucose: candidateSensorSamples, doses: EvaluationEngine.mergeSorted(combinedDoses, [pb]),
                            carbs: extraEntries.isEmpty ? (suppressCarbs ? [] : candidateCarbs) : ((suppressCarbs ? [] : candidateCarbs) + extraEntries).sorted { $0.startDate < $1.startDate }, therapyTimeline: candTherapy, config: candidateConfig)
                        if let inp = withBolus.buildInput(at: t, decisionAnchor: t) {
                            stepInput = Self.scaledNeeds(inp, slowRcNeeds)
                            calcRecShown = result.manualBolusRec   // what the calculator showed the person
                            result = decide()
                        }
                    }
                }
                Self.writeAlgorithmInput(result.algorithmInputFixture, dir: candidateConfig.algorithmInputExportDir, t: t, arm: "candidate")
                candidateDose = result.dose
                candidateBolus = result.bolus
                if candidateBolus > 0 { candLastAutoBolusAt = t }
                candidateManualBolusRec = calcRecShown ?? result.manualBolusRec
                candidateTempRate = result.tempRate
                candidateTempAction = result.tempAction
                pump.issued(rate: result.tempRate, at: t)
                // Manual-bolus recommendation, same-transaction carb relaxation:
                // if this step contains a real manual bolus that was co-entered with a
                // carb (entry within ±carbTol of the bolus, and the bolus covers >=50%
                // of carbs/CR — i.e. a meal bolus), recompute the candidate's manual-bolus
                // recommendation with that carb made visible (entryDate just past the step
                // base would otherwise hide it). Manual-bolus path ONLY; auto-dosing above
                // stays strictly causal. No-op unless manualBolusFromRecommendation is on.
                if candidateConfig.manualBolusFromRecommendation && !fieldBoluses.boluses.isEmpty && !suppressCarbs {
                    let carbTol: TimeInterval = 30
                    let mbStepEnd = stepEnd
                    // first real manual bolus landing in this step
                    let mbHere: EvalInsulinDose? = fieldBoluses.first(from: t, before: mbStepEnd)
                    if let mb = mbHere {
                        let visCut = mb.startDate.addingTimeInterval(carbTol)
                        let cr: Double = candidateInput.carbRatio.closestPrior(to: mb.startDate)?.value ?? 0
                        // a carb co-entered with this bolus but not yet visible at the step base,
                        // where the bolus covers >=50% of carbs/CR (i.e. it was a meal bolus)
                        // Use the TRUE entry time (entryDate, ObjectId) — the carb was
                        // co-logged with the bolus even though its normal-dosing gate
                        // (dosingVisibleDate) is deferred past it. Fire only if it's hidden
                        // at the step base (entryDate > t), within carbTol of the bolus, and
                        // the bolus covers >=50% of carbs/CR (a meal bolus).
                        var coEntered = false
                        for c in candidateCarbs {
                            let g: Double = c.quantity.doubleValue(for: LoopUnit.gram)
                            let dt: TimeInterval = abs(c.entryDate.timeIntervalSince(mb.startDate))
                            if c.entryDate > t && c.entryDate <= visCut && dt <= carbTol
                                && cr > 0 && g > 0 && mb.volume >= 0.5 * (g / cr) {
                                coEntered = true; break
                            }
                        }
                        if coEntered,
                           let relaxedInput = candidateBuilder.buildInput(at: t, carbVisibilityCutoff: visCut, decisionAnchor: t) {
                            let rr = EvaluationEngine.simStepDose(
                                t: t, input: Self.scaledNeeds(relaxedInput, slowRcNeeds), config: candidateConfig,
                                therapy: candTherapy, glucoseMgdl: candMomentumMgdl,
                                glucoseSamples: candMomentumSamples,
                                extraISFMultiplier: sensModeMult * slowRcMult,
                                perStepIsfMultByTime: csvIsfEnabled ? perStepMapForLoop : nil,
                                isfBoostActiveOnly: isfBoostActiveOnly,
                                egpPhysicalDecomposition: egpPhysicalDecomposition)
                            candidateManualBolusRec = rr.manualBolusRec
                        }
                    }
                }
                candidateEventualBG = result.prediction.glucose.last?.quantity.doubleValue(for: mgdlUnit) ?? .nan
                if baselineConfig.exportForecastCurve || lowResponseReadsForecast {
                    candidatePredCurve = result.prediction.glucose.map { $0.quantity.doubleValue(for: mgdlUnit) }
                }
                candidateIOB = result.prediction.activeInsulin ?? .nan
                candidateCOB = result.prediction.activeCarbs ?? .nan
                // Diagnostic: CAND_FC_DUMP=1 prints the candidate forecast at +30/60/90/120/180 min and eventual,
                // one line per cycle to stderr ("CANDFC <epoch> v30 v60 v90 v120 v180 eventual").
                if ProcessInfo.processInfo.environment["CAND_FC_DUMP"] != nil {
                    let g = result.prediction.glucose
                    func at(_ m: Double) -> Double {
                        g.first(where: { $0.startDate >= t.addingTimeInterval(m * 60 - 1) })?.quantity.doubleValue(for: mgdlUnit) ?? .nan
                    }
                    let line = "CANDFC \(Int(t.timeIntervalSince1970)) \(at(30)) \(at(60)) \(at(90)) \(at(120)) \(at(180)) \(g.last?.quantity.doubleValue(for: mgdlUnit) ?? .nan)\n"
                    let args = CommandLine.arguments
                    let dd = args.firstIndex(of: "--data-dir").map { args[$0 + 1] } ?? "x"
                    let path = dd + ".candfc"
                    if !FileManager.default.fileExists(atPath: path) { FileManager.default.createFile(atPath: path, contents: nil) }
                    if let fh = FileHandle(forWritingAtPath: path) { fh.seekToEndOfFile(); fh.write(Data(line.utf8)); fh.closeFile() }
                }
                func netEff(_ a: [GlucoseEffect]) -> Double {
                    guard let f = a.first, let l = a.last else { return 0.0 }
                    return l.quantity.doubleValue(for: mgdlUnit) - f.quantity.doubleValue(for: mgdlUnit)
                }
                candidateMomentum = netEff(result.prediction.effects.momentum)
                candidateRC = netEff(result.prediction.effects.retrospectiveCorrection)
                // MARGINAL contributions to eventualBG: recompute the forecast with the
                // component removed and diff the endpoint. This accounts for Loop's
                // momentum blend (LoopMath.predictGlucose blends momentum against the
                // sum of the other effects over the first 15 min) — so if the other
                // terms already imply the same near-term slope, momentum's marginal is
                // ~0 even though its isolated net is non-zero.
                if let startG = result.prediction.glucose.first {
                    let eff = result.prediction.effects
                    let withEventual = result.prediction.glucose.last?.quantity.doubleValue(for: mgdlUnit) ?? .nan
                    var nonMom: [[GlucoseEffect]] = []
                    if !eff.insulin.isEmpty { nonMom.append(eff.insulin) }
                    if !eff.carbs.isEmpty { nonMom.append(eff.carbs) }
                    if !eff.retrospectiveCorrection.isEmpty { nonMom.append(eff.retrospectiveCorrection) }
                    if !eff.momentum.isEmpty {
                        let woMom = LoopMath.predictGlucose(startingAt: startG, momentum: [], effects: nonMom)
                            .last?.quantity.doubleValue(for: mgdlUnit) ?? .nan
                        candidateMomentumMarginal = withEventual - woMom
                    }
                    if !eff.retrospectiveCorrection.isEmpty {
                        var noRC: [[GlucoseEffect]] = []
                        if !eff.insulin.isEmpty { noRC.append(eff.insulin) }
                        if !eff.carbs.isEmpty { noRC.append(eff.carbs) }
                        let woRC = LoopMath.predictGlucose(startingAt: startG, momentum: eff.momentum, effects: noRC)
                            .last?.quantity.doubleValue(for: mgdlUnit) ?? .nan
                        candidateRCMarginal = withEventual - woRC
                    }
                }
                candidateAutosensRatio = result.autosensRatio ?? .nan
                candidateMinGuardBG = result.minGuardBG ?? .nan
                candidateRunwayShift = result.runwayShift; candidatePostlowRiseCut = result.postlowRiseCut; candidateBandDepth = result.bandDepth
                candidateMinPredBG = result.minPredBG ?? .nan
                // TEMP DEBUG (minPredBG dig): dump oref reason for 06-09 cycles.
                if ProcessInfo.processInfo.environment["OREF_REASON_DUMP"] != nil,
                   let rsn = result.reason {
                    FileHandle.standardError.write(Data("RSN \(t) | \(rsn)\n".utf8))
                }
                // ICE→carb/RC split over the interval ENDING at the decision time t.
                // Read the carb attribution AUTHORITATIVELY from the carbEffects curve
                // (effects.carbs = the same cumulative curve subtracted to form RC), and ICE
                // from the counteraction curve — both matched to t. carbEffect = Δ(carbs) over
                // [t−Δ, t]; discrepancy (→RC) = ICE − carbEffect. (Deriving carbEffect as
                // ICE − model.discrepancy is unreliable: LoopMath.subtracting normalizes ICE to
                // a fixed 5-min effectInterval and trims to the carb grid, so its per-interval
                // discrepancy can exceed the raw ICE and flip the implied carb share negative.)
                let ceff = result.prediction.effects
                let tEps = t.addingTimeInterval(1)
                if let ki = ceff.carbs.lastIndex(where: { $0.startDate <= tEps }), ki > ceff.carbs.startIndex {
                    candidateCarbEffect = ceff.carbs[ki].quantity.doubleValue(for: mgdlUnit)
                        - ceff.carbs[ki - 1].quantity.doubleValue(for: mgdlUnit)
                }
                if let iceM = ceff.insulinCounteraction.last(where: { $0.endDate <= tEps }) {
                    candidateICE = iceM.effect.quantity.doubleValue(for: mgdlUnit)
                }
                if candidateICE.isFinite && candidateCarbEffect.isFinite {
                    candidateDiscrepancy = candidateICE - candidateCarbEffect
                }
                // Feed the sensitive-mode level: EWMA of the NEGATIVE part of this
                // step's discrepancy (mg/dL). Decays with sensitiveModeTauSec; raises ISF on
                // future steps via sensModeMult above (causal: this update affects t+1 onward).
                // RC-residual feed for the cross-cycle levels. candidateDiscrepancy is NaN whenever the
                // carb-effect curve is empty (no carbs on board -- 97% of steps on a hands-off bed),
                // because candidateCarbEffect stays NaN. With no carbs the carb share of ICE is exactly
                // zero, so the residual is ICE itself; feed that, not NaN. (Until 2026-09-30 the
                // sensitive-mode level was gated on candidateDiscrepancy.isFinite and so only updated
                // in carb-active steps; C08 results before pinned10 were measured with that feed.)
                let rcResidualFeed = candidateICE.isFinite
                    ? candidateICE - (candidateCarbEffect.isFinite ? candidateCarbEffect : 0.0) : Double.nan
                // Stateless slow RC (the LoopAlgorithm port): a recompute from history cannot know past multipliers,
                // so its residual is the scheduled-ISF forecast's, read from a second step at the scheduled ISF (no
                // per-step boost map). Each counteraction interval counts once, as change per 5 min weighted by its
                // duration: a step with no new CGM interval adds nothing (the running form re-reads the last one).
                var slowRcFeed = rcResidualFeed
                var slowRcFeedDuration = stepDur
                let slowRcStateless = candidateConfig.slowRcScheduleFeed || candidateConfig.slowRcWindowSec > 0
                if slowRcOn && slowRcStateless {
                    let effects = candidateConfig.slowRcScheduleFeed && abs(slowRcMult - 1.0) > 1e-12
                        ? doStep(nil, isfMult: sensModeMult).prediction.effects : result.prediction.effects
                    var carb = Double.nan
                    if let ki = effects.carbs.lastIndex(where: { $0.startDate <= tEps }), ki > effects.carbs.startIndex {
                        carb = effects.carbs[ki].quantity.doubleValue(for: mgdlUnit) - effects.carbs[ki - 1].quantity.doubleValue(for: mgdlUnit)
                    }
                    slowRcFeed = .nan
                    if let m = effects.insulinCounteraction.last(where: { $0.endDate <= tEps }),
                       slowRcLastIceEnd.map({ m.endDate > $0 }) ?? true {
                        let duration = m.endDate.timeIntervalSince(m.startDate)
                        let ice = m.effect.quantity.doubleValue(for: mgdlUnit)
                        if duration > 0, ice.isFinite {
                            slowRcFeed = (ice - (carb.isFinite ? carb : 0.0)) * 300 / duration
                            slowRcFeedDuration = duration
                            slowRcLastIceEnd = m.endDate
                        }
                    }
                }
                if sensModeOn && rcResidualFeed.isFinite {
                    sensModeLevel = sensModeDecayStep * sensModeLevel + (1.0 - sensModeDecayStep) * Swift.max(0.0, -rcResidualFeed)
                }
                if slowRcOn, !counterMgdl.isEmpty, counterMgdl[Self.latestGlucoseIndex(at: t, in: counterGlucose)] < 70 {
                    if slowRcLastLow.map({ t.timeIntervalSince($0) >= 1800 }) ?? true { slowRcLevel *= candidateConfig.slowRcLowShrink }
                    slowRcLastLow = t
                }
                if slowRcOn && candidateConfig.slowRcQuietSec > 0, !counterMgdl.isEmpty {
                    // meal-like rise test on the candidate's CGM (counter), as the primer's
                    let iNow = Self.latestGlucoseIndex(at: t, in: counterGlucose)
                    var j = iNow; var lo = Double.infinity; var ref: (Date, Double)? = nil
                    let tNow = counterGlucose[iNow].startDate, last = counterMgdl[iNow]
                    while j >= 0 && counterGlucose[j].startDate > tNow.addingTimeInterval(-3600 - 150) {
                        lo = Swift.min(lo, counterMgdl[j])
                        if ref == nil && counterGlucose[j].startDate <= tNow.addingTimeInterval(-1800 + 150) { ref = (counterGlucose[j].startDate, counterMgdl[j]) }
                        j -= 1
                    }
                    if let r = ref, last - lo >= 30, tNow.timeIntervalSince(r.0) >= 1200,
                       (last - r.1) / (tNow.timeIntervalSince(r.0) / 60) >= 1.5 { slowRcLastRise = t }
                }
                let slowRcFrozen = (candidateConfig.slowRcPostlowFreezeSec > 0
                    && slowRcLastLow.map { t.timeIntervalSince($0) < candidateConfig.slowRcPostlowFreezeSec } == true)
                    || (candidateConfig.slowRcQuietSec > 0 && slowRcLastRise.map { t.timeIntervalSince($0) < candidateConfig.slowRcQuietSec } == true)
                let resets = candidateConfig.slowRcResets
                while slowRcResetIdx < resets.count && resets[slowRcResetIdx] <= t { slowRcLevel = 0; slowRcResetIdx += 1 }
                if slowRcOn && slowRcFeed.isFinite && slowRcFrozen, let end = slowRcLastIceEnd { slowRcExcluded.insert(end) }
                // A freeze keeps out the intervals this step's read added (it read them before the freeze was known), from
                // the next step on.
                if slowRcOn && slowRcFrozen && !slowRcNewEnds.isEmpty {
                    let out = Set(slowRcNewEnds)
                    slowRcExcluded.formUnion(out)
                    slowRcHistory.removeAll { out.contains($0.t) }
                    slowRcLevel = slowRcHistory.reduce(0.0) { $1.decay * $0 + (1.0 - $1.decay) * $1.r }
                }
                slowRcNewEnds.removeAll()
                if slowRcOn && slowRcFeed.isFinite && !slowRcFrozen {
                    let r = slowRcClip(slowRcFeed)
                    if candidateConfig.slowRcWindowSec > 0 && !candidateConfig.slowRcIntegral {
                        // Stateless form: the EWMA of the window's residuals, from 0 at its start.
                        slowRcHistory.append((slowRcLastIceEnd ?? t, r, exp(-slowRcFeedDuration / candidateConfig.slowRcTauSec)))
                        let from = slowRcHistory.firstIndex { t.timeIntervalSince($0.t) < candidateConfig.slowRcWindowSec } ?? slowRcHistory.count
                        slowRcHistory.removeFirst(from)
                        slowRcLevel = slowRcHistory.reduce(0.0) { $1.decay * $0 + (1.0 - $1.decay) * $1.r }
                    } else if candidateConfig.slowRcIntegral {
                        // Integral form: step the log multiplier against the residual until the residual averages
                        // zero; clamp it to [ln min, ln max] so it cannot wind up past the clamp.
                        let leak = candidateConfig.slowRcLeakSec > 0 ? exp(-stepDur / candidateConfig.slowRcLeakSec) : 1.0
                        let lo = slowRcGated ? slowRcMinAt(t) : candidateConfig.slowRcMin
                        slowRcLevel = Swift.max(log(lo), Swift.min(log(candidateConfig.slowRcMax),
                            leak * slowRcLevel - candidateConfig.slowRcGain * r * stepDur / 300))
                    } else {
                        slowRcLevel = slowRcDecayStep * slowRcLevel + (1.0 - slowRcDecayStep) * r
                    }
                }
            }

            // ----- smooth primer (frontier 2026-12-01): logistic gates, top up to weight x dose net of primer IOB -----
            if candidateConfig.primerSmooth, candidateConfig.primerMgdl > 0, cfActive, !decisionTimeReplay {
                let recent = candidateInput.glucose.filter { $0.startDate > t.addingTimeInterval(-3600 - 150) && $0.startDate <= t }
                    .map { ($0.startDate, $0.quantity.doubleValue(for: mgdlUnit)) }
                if let last = recent.last, let lo = recent.map({ $0.1 }).min(),
                   let ref = recent.last(where: { $0.0 <= last.0.addingTimeInterval(-1800 + 150) }),
                   last.0.timeIntervalSince(ref.0) >= 1200 {
                    func gate(_ x: Double, _ w: Double) -> Double { w > 0 ? 1 / (1 + exp(-x / w)) : (x >= 0 ? 1 : 0) }
                    let slope = (last.1 - ref.1) / (last.0.timeIntervalSince(ref.0) / 60)
                    let w = gate(slope - candidateConfig.primerSlope, candidateConfig.primerSlopeW)
                        * gate(last.1 - lo - candidateConfig.primerRise, candidateConfig.primerRiseW)
                        * gate(lo - 80, candidateConfig.primerLowW)
                    let isfNow = (candidateInput.sensitivity.first(where: { $0.startDate <= t && $0.endDate > t })?.value
                        ?? candidateInput.sensitivity.closestPrior(to: t)?.value)?.doubleValue(for: mgdlUnit) ?? 0
                    if w > 0, isfNow > 0 {
                        // exponential insulin model, peak 75 / duration 360 min: fraction still to act
                        let pk = 75.0, du = 360.0, tau = pk * (1 - pk / du) / (1 - 2 * pk / du), a = 2 * tau / du
                        let sN = 1 / (1 - a + (1 + a) * exp(-du / tau))
                        func remaining(_ m: Double) -> Double {
                            m <= 0 ? 1 : m >= du ? 0 : 1 - sN * (1 - a) * ((m * m / (tau * du * (1 - a)) - m / tau - 1) * exp(-m / tau) + 1)
                        }
                        primerGiven.removeAll { t.timeIntervalSince($0.t) >= du * 60 }
                        let onBoard = primerGiven.reduce(0.0) { $0 + $1.u * remaining(t.timeIntervalSince($1.t) / 60) }
                        let u = ((w * candidateConfig.primerMgdl / isfNow - onBoard) * 20).rounded(.down) / 20   // pump's 0.05 U steps
                        if u >= 0.05 {
                            candidateBolus += u; primerGiven.append((t, u))
                            if ProcessInfo.processInfo.environment["PRIMER_LOG"] != nil {
                                FileHandle.standardError.write("PRIMER \(t) \(u) U bg \(last.1) w \(w)\n".data(using: .utf8)!)
                            }
                        }
                    }
                }
            }

            // ----- E6 PRIMER: one extra automatic bolus at a rise on the candidate's own CGM -----
            if !candidateConfig.primerSmooth, candidateConfig.primerMgdl > 0, cfActive, !decisionTimeReplay,
               candLastPrimerAt.map({ t.timeIntervalSince($0) >= candidateConfig.primerLockoutMin * 60 }) ?? true {
                let recent = candidateInput.glucose.filter { $0.startDate > t.addingTimeInterval(-3600 - 150) && $0.startDate <= t }
                    .map { ($0.startDate, $0.quantity.doubleValue(for: mgdlUnit)) }
                var primerTrig: (Double, Double)? = nil   // (bg, lo)
                if candidateConfig.primerDetThreshold > 0 {   // C47(a): eda's detector instead of the CGM rise test
                    if let s = candidateConfig.signal(at: t), s.det >= candidateConfig.primerDetThreshold, let last = recent.last { primerTrig = (last.1, 0) }
                } else if let last = recent.last, let lo = recent.map({ $0.1 }).min(), lo >= 80, last.1 - lo >= candidateConfig.primerRise,
                   let ref = recent.last(where: { $0.0 <= last.0.addingTimeInterval(-1800 + 150) }),
                   last.0.timeIntervalSince(ref.0) >= 1200,
                   (last.1 - ref.1) / (last.0.timeIntervalSince(ref.0) / 60) >= candidateConfig.primerSlope { primerTrig = (last.1, lo) }
                if let (lastBg, _) = primerTrig {
                    let isfNow = (candidateInput.sensitivity.first(where: { $0.startDate <= t && $0.endDate > t })?.value
                        ?? candidateInput.sensitivity.closestPrior(to: t)?.value)?.doubleValue(for: mgdlUnit) ?? 0
                    if isfNow > 0 {
                        let u = (candidateConfig.primerMgdl / isfNow * 20).rounded() / 20   // pump's 0.05 U steps
                        candLastPrimerAt = t
                        if candidateConfig.primerTempMin > 0 {
                            primerTempUntil = t.addingTimeInterval(candidateConfig.primerTempMin * 60)
                            primerTempRate = u / (candidateConfig.primerTempMin / 60)
                        } else { candidateBolus += u }
                        if ProcessInfo.processInfo.environment["PRIMER_LOG"] != nil {
                            FileHandle.standardError.write("PRIMER \(t) \(u) U bg \(lastBg)\n".data(using: .utf8)!)
                        }
                    }
                }
            }

            // Retractable form: the primer runs as extra temp basal until primerTempMin is up, and is cancelled for good
            // at the first cycle where the rise stalls (CGM up < 5 mg/dL over the last 15 min).
            if let until = primerTempUntil {
                let g = candidateInput.glucose.filter { $0.startDate > t.addingTimeInterval(-1800) && $0.startDate <= t }
                    .map { ($0.startDate, $0.quantity.doubleValue(for: mgdlUnit)) }
                let rising: Bool = {
                    guard let last = g.last, let ref = g.last(where: { $0.0 <= last.0.addingTimeInterval(-900 + 150) }) else { return false }
                    return last.1 - ref.1 >= 5
                }()
                if t < until && rising && cfActive {
                    candidateTempRate += primerTempRate
                    if ProcessInfo.processInfo.environment["PRIMER_LOG"] != nil {
                        FileHandle.standardError.write("PRIMERT \(t) \(primerTempRate * stepDur / 3600) U\n".data(using: .utf8)!)
                    }
                } else { primerTempUntil = nil }
            }

            // ----- DELIVERABILITY / DATA-AVAILABILITY CLAMPS -----
            // What the pump can do at t overrides the controller's decision (DecisionTiming.Conditions).
            let cond = timing.conditions(at: t, counterGlucose: counterGlucose, counterMissing: counterMissing)
            if cond.fieldDelivery && !decisionTimeReplay {
                // Delivery comes from the field record in the cfActive block below. The
                // controller's command never reached the pump, so it must not continue later
                // either (a pump_error right after the window would otherwise resume it).
                // DTR is exempt: nothing is delivered there, and the field records its
                // recommendation through these windows too, so ours stays for comparison.
                let (rate, schedRate) = pump.fieldRecordRate(at: t, fieldDoses: data.doses,
                                                             fieldSchedule: data.therapyTimeline.basal)
                candidateTempRate = rate
                candidateBolus = 0
                candidateDose = (candidateTempRate - schedRate) * stepDur / 3600.0
                baselineDose = candidateDose
            } else if cond.pumpError && !decisionTimeReplay {
                // PUMP ERROR: no new bolus or temp this cycle; the pod keeps running its last
                // command until it expires, then the schedule (CandidatePump.lastCommandRate).
                let (running, schedRate) = pump.lastCommandRate(at: t, schedule: candTherapy.basal)
                candidateTempRate = running
                candidateBolus = 0
                candidateDose = (running - schedRate) * stepDur / 3600.0
                baselineDose = candidateDose
            } else if cond.cgmStale || cond.basalContinues {
                // CGM gap (or loop-offline gap): no NEW dose adjustment, scheduled basal continues.
                // dose ADJUSTMENT (delta over scheduled) = 0, so absolute
                // delivery = scheduled. candidateTempRate reports the
                // scheduled rate to reflect "running at schedule".
                let schedRate = CandidatePump.scheduledRate(at: t, in: candTherapy.basal)
                candidateDose = 0
                baselineDose = 0
                candidateBolus = 0
                candidateTempRate = schedRate
            }

            // deltaDose semantics depend on mode:
            //   - Normal: candidate's dose minus sim-Loop-alone's dose (rule's
            //     marginal effect on top of real-pump-history)
            //   - Counterfactual: candidate's absolute delivery minus real
            //     pump's absolute delivery for this step (rule REPLACES real
            //     pump; perturbs counter_BG accordingly)
            // Candidate's actual absolute delivery this cfActive step (pump basal
            // pulses for the temp-basal stream + auto-bolus). Computed ONCE here via
            // the stateful accumulator and reused for the counterfactualDoses append
            // below (so the deltaDose report and the counter physics never diverge).
            var delivered: CandidatePump.StepDelivery? = nil
            let deltaDose: Double
            if cfActive {
                let d = pump.deliver(from: t, to: stepEnd, rate: candidateTempRate, bolus: candidateBolus,
                                     fieldRecord: cond.fieldDelivery ? realAutoOnlyDoses : nil,
                                     fieldSchedule: data.therapyTimeline.basal, schedule: candTherapy.basal)
                delivered = d
                // Against the field's AUTO-ONLY delivery: manual boluses pass through on both sides.
                let realPumpAutoAtStep = realAutoOnlyPerStep[t] ?? 0
                deltaDose = d.absolute - realPumpAutoAtStep
            } else if counterfactualMode {
                // Burn-in: no perturbation (counter = actual_BG during burn-in)
                deltaDose = 0
            } else {
                deltaDose = candidateDose - baselineDose
            }

            // ISF the candidate's decision used at t (PredictionRecord.isf, algorithm state alongside
            // COB/RC/momentum; case_study.py plots it): read from the decision's own input, so it
            // carries the overrides active at t and the candidate's schedule. The BODY's ISF is
            // `physiologySensitivity`, which differs under --patient-isf.
            let isfQty = candidateInput.sensitivity.first(where: { $0.startDate <= t && $0.endDate > t })?.value
                ?? candidateInput.sensitivity.closestPrior(to: t)?.value
            let isf = isfQty?.doubleValue(for: mgdlUnit) ?? 0

            // Counterfactual mode (post-burn-in only): append candidate's full
            // absolute delivery for this step + pass-through any user manual
            // boluses that occurred in [t, t + stepSec). This builds the
            // candidate-only dose history that future prediction inputs need
            // so Loop sees both its own decisions AND user-input manual boluses.
            // During burn-in, counterfactualDoses was pre-seeded with real
            // pump deliveries up to cfActiveStart, so no per-step append needed.
            if cfActive {
              // CF-IDENTITY: skip the candidate's own dose append entirely;
              // counterfactualDoses was pre-seeded with the full REAL history.
              // The physiological advance below still runs, on real doses.
              if !cfIdentity {
                // Candidate's actual absolute delivery this step (pump basal pulses
                // + auto-bolus) — computed once above via the stateful accumulator.
                // Record as a TEMP BASAL segment, NOT a bolus.
                // LoopAlgorithm's IOB pipeline computes `netBasalUnits = volume
                // - scheduledRate × duration` for basal segments. Recording each
                // step as a .bolus would inflate IOB by the scheduled-basal
                // contribution that should be neutral (a 6h DIA pumping
                // 0.7 U/hr scheduled basal would accumulate ~2 U of spurious
                // "phantom IOB" — sim Loop then forecasts BG dropping and
                // suspends inappropriately). Bug found 2026-05-18.
                // The temp covers only [t, cfTempSegEnd] (≤30min); across a CGM gap
                // a second SCHEDULED-basal segment covers the remainder so the temp
                // doesn't run for the whole gap (net-zero, tracks the real pump).
                let d = delivered!
                counterfactualDoses.append(EvalInsulinDose(
                    deliveryType: .basal,
                    startDate: t,
                    endDate: d.tempSegEnd,
                    volume: d.tempVolume,
                    insulinType: data.therapyTimeline.insulinType,
                    automatic: true
                ))
                if d.tempSegEnd < stepEnd {
                    counterfactualDoses.append(EvalInsulinDose(
                        deliveryType: .basal,
                        startDate: d.tempSegEnd,
                        endDate: stepEnd,
                        volume: d.schedRemainder,
                        insulinType: data.therapyTimeline.insulinType,
                        automatic: true
                    ))
                }
                // Pass through any user-initiated manual boluses falling in
                // [t, t + stepSec). Preserves user behavior on top of the
                // candidate's algorithmic decisions. (stepEnd hoisted above.)
                // Candidate insulin already committed THIS cycle before the manual bolus is
                // delivered: the auto-dose (candidateDose, issued at step start) plus any earlier
                // manual boluses passed through this same step. The manual-bolus IOB adjustment
                // must see this — using the step-start IOB alone ignores the candidate's own
                // same-cycle auto-bolus and would mis-size (even up-size) the manual bolus.
                var stepCandidateAdded = candidateDose
                fieldBoluses.deliver(t: t, stepEnd: stepEnd, config: candidateConfig,
                                     recommendation: candidateManualBolusRec, candidateIOB: candidateIOB,
                                     maxBolus: { data.therapyTimeline.maxBolus(at: $0) },
                                     committed: &stepCandidateAdded, into: &counterfactualDoses)
                // Plant behavior: the boluses the plant's person asked for during the previous
                // step act now, at this decision, as ratio x the bolus-calculator recommendation
                // computed here (plant carbs entered last step are already visible to it).
                if plantBolusNowU > 0 {                  // appended before the automatic dose was decided
                    stepCandidateAdded += plantBolusNowU
                    stepPlantBolusU = plantBolusNowU; plantPerson.recordDelivered(plantBolusNowU)
                }
              } // end !cfIdentity (skip candidate dose append in identity mode)

                // PHYSIOLOGICAL ADVANCE — the candidate's body steps counter_BG forward over
                // the samples in (t, stepEnd] (CandidateBody.swift).
                var advIdx = 0
                while advIdx < counterGlucose.count && counterGlucose[advIdx].startDate <= t {
                    advIdx += 1
                }
                // Loop's IOB is net of the SCHEDULED basal, so a candidate with a different basal schedule (the needs
                // dial) reports IOB on a different basis than the field. Rate-form defenses compare the two, so put the
                // candidate's IOB on the field's basis: + IOB of (candidate scheduled − field scheduled) basal.
                func basalOffsetIOB(_ t: Date) -> Double {
                    let model = patientInsulinPreset.model; let dur = model.effectDuration
                    var acc = 0.0, tau = 0.0
                    while tau < dur {
                        let ts = t.addingTimeInterval(-tau - 150)
                        let c = candTherapy.basal.first(where: { $0.startDate <= ts && $0.endDate > ts })?.value
                            ?? candTherapy.basal.closestPrior(to: ts)?.value ?? 0
                        let f = data.therapyTimeline.basal.first(where: { $0.startDate <= ts && $0.endDate > ts })?.value
                            ?? data.therapyTimeline.basal.closestPrior(to: ts)?.value ?? 0
                        if c != f { acc += (c - f) * (300.0 / 3600.0) * model.percentEffectRemaining(at: tau + 150) }
                        tau += 300
                    }
                    return acc
                }
                for lr in [lrState, hrState].compactMap({ $0 }) {
                    // Decide from the counterfactual's own state at t (CGM, 15-min trend, IOB, local night).
                    let ci = Self.latestGlucoseIndex(at: t, in: counterGlucose)
                    let bgNow = counterMgdl[ci]
                    let pi = Self.latestGlucoseIndex(at: t.addingTimeInterval(-900), in: counterGlucose)
                    let dtMin = counterGlucose[ci].startDate.timeIntervalSince(counterGlucose[pi].startDate) / 60
                    let trend = dtMin > 1 ? (bgNow - counterMgdl[pi]) / dtMin : .nan
                    let sched = data.therapyTimeline.basal.first(where: { $0.startDate <= t && $0.endDate > t })?.value
                        ?? data.therapyTimeline.basal.closestPrior(to: t)?.value ?? 1
                    let isfP = (physiologySensitivity.first(where: { $0.startDate <= t && $0.endDate > t })?.value
                        ?? physiologySensitivity.closestPrior(to: t)?.value)?.doubleValue(for: mgdlUnit) ?? 0
                    let crv = data.therapyTimeline.carbRatio.first(where: { $0.startDate <= t && $0.endDate > t })?.value
                        ?? data.therapyTimeline.carbRatio.closestPrior(to: t)?.value ?? 0
                    // TWO DEFINITIONS OF NIGHT live in this one model, and they are not
                    // interchangeable: the hazard form's `night` covariate below is local
                    // 00:00-06:00, seven hours, because that is the window its beta was fitted on;
                    // `Curve` splits at dayStartHour 7 / dayEndHour 22, so its night is nine hours,
                    // 22:00-07:00, because that is the window ITS push curves were measured on
                    // (runs/2026-12-05-defense-v2/pushfit). Neither window may be changed to match
                    // the other without refitting what reads it; a result that moves between the two
                    // forms moves partly for this reason. Flagged by research, 2026-12-17; a model
                    // file now states its own window in `nightStartHour`/`nightEndHour`, defaulting
                    // to the 0..<6 this line used to hardcode, so a fit carries the window it was
                    // fitted on instead of inheriting whichever path reads it.
                    // The clock is the donor's, resolved once in SimulateCommand: --local-timezone, else
                    // therapy.json's recorded utcOffsetTimeline PER INTERVAL, else its
                    // scheduleTimeZoneIdentifier. The CLI refuses a fitted model with a non-zero beta[4]
                    // when there is none, because before 2026-12-17 this silently read TimeZone.current,
                    // the host machine's zone.
                    let localHour = candidateConfig.localClock.hour(at: t)
                    let night = lr.isNight(hour: localHour)
                    let fNow = counterGlucose[ci].quantity.doubleValue(for: mgdlUnit)
                    let fTrend = dtMin > 1 ? (fNow - counterGlucose[pi].quantity.doubleValue(for: mgdlUnit)) / dtMin : .nan
                    let isfS = (data.therapyTimeline.sensitivity.first(where: { $0.startDate <= t && $0.endDate > t })?.value
                        ?? data.therapyTimeline.sensitivity.closestPrior(to: t)?.value)?.doubleValue(for: mgdlUnit) ?? 0
                    let proj = lr.usesForecast ? lr.projected(forecast: candidatePredCurve)
                        : lr.projected(bg: bgNow, trend: trend, iob: candidateIOB, cob: candidateCOB, isf: isfS, cr: crv)
                    let fproj = lr.usesForecast ? lr.projected(forecast: baselinePredCurve)
                        : lr.projected(bg: fNow, trend: fTrend, iob: baselineIOB, cob: baselineCOB, isf: isfS, cr: crv)
                    lr.step(t: t, bg: bgNow, trend: trend, iobn: candidateIOB / max(sched, 0.1), night: night,
                            csf: crv > 0 ? isfP / crv : 0, fieldBg: fNow, fieldTrend: fTrend, projected: proj,
                            fieldIobn: baselineIOB / max(sched, 0.1), fieldProjected: fproj, isf: isfS,
                            iob: candidateIOB + (lr.model.hinge != nil ? basalOffsetIOB(t) : 0), fieldIob: baselineIOB)
                }
                if let pb = plantBody {
                    // The plant, not the ICE replay, decides what the candidate's insulin does.
                    stepPlantCarbsG += try advancePlant(through: stepEnd, now: t, state: [
                        "rec_bolus": candidateManualBolusRec, "iob": candidateIOB,
                        "cob": candidateCOB, "bg": advIdx > 0 ? counterMgdl[advIdx - 1] : .nan])
                    pb.lastState = ["rec_bolus": candidateManualBolusRec, "iob": candidateIOB, "cob": candidateCOB]
                } else {
                    _ = iceBody.advance(from: advIdx, through: stepEnd, doses: counterfactualDoses,
                                             basal: candTherapy.basal, counter: &counterMgdl)
                }
            }

            // Record step. Use the latest-CGM-sample-at-or-before-t — the
            // counter perturbation loop only updates entries inside
            // (t_prev_step, t_step], so the *next-future* sample may not have
            // been advanced yet during a CGM gap and still holds its original
            // (unperturbed) actual_BG. The past sample has had all applicable
            // perturbations applied. This avoids spurious counter_BG spikes
            // at the step before a CGM gap closes. For the very first step
            // (no past sample) fall back to the first available sample.
            let actualLookupIdx = Self.latestGlucoseIndex(at: t, in: simGlucose)
            let counterLookupIdx = Self.latestGlucoseIndex(at: t, in: counterGlucose)
            let actualMgdl = simGlucose[actualLookupIdx].quantity.doubleValue(for: mgdlUnit)
            // A step whose latest sample was withheld by the plant records no counter value.
            let counterMgdlAtT = counterMissing[counterLookupIdx] ? Double.nan : counterMgdl[counterLookupIdx]
            steps.append(ClosedLoopSimResult.Step(
                t: t,
                actualBG: actualMgdl,
                counterBG: counterMgdlAtT,
                baselineDose: baselineDose,
                candidateDose: candidateDose,
                deltaDose: deltaDose,
                isf: isf,
                candidateBolus: candidateBolus,
                candidateTempRate: candidateTempRate,
                candidateTempAction: candidateTempAction,
                baselineTempAction: baselineTempAction,
                baselineEventualBG: baselineEventualBG,
                baselineIOB: baselineIOB,
                baselineCOB: baselineCOB,
                baselineMomentum: baselineMomentum,
                baselineRC: baselineRC,
                baselineDiscrepancy: baselineDiscrepancy,
                candidateEventualBG: candidateEventualBG,
                candidateIOB: candidateIOB,
                candidateCOB: candidateCOB,
                candidateMomentum: candidateMomentum,
                candidateRC: candidateRC,
                candidateMomentumMarginal: candidateMomentumMarginal,
                candidateRCMarginal: candidateRCMarginal,
                candidateAutosensRatio: candidateAutosensRatio,
                candidateMinGuardBG: candidateMinGuardBG,
                candidateMinPredBG: candidateMinPredBG,
                candidateICE: candidateICE,
                candidateCarbEffect: candidateCarbEffect,
                candidateDiscrepancy: candidateDiscrepancy,
                candidateSensModeMult: candidateSensModeMult,
                candidateSlowRcLevel: candidateSlowRcLevel,
                candidateSlowRcMult: candidateSlowRcMult,
                candidateRunwayShift: candidateRunwayShift,
                candidatePostlowRiseCut: candidatePostlowRiseCut,
                candidateBandDepth: candidateBandDepth,
                candidateManualBolusRecOut: candidateManualBolusRec,
                plantBolusU: stepPlantBolusU,
                plantCarbsG: stepPlantCarbsG,
                baselinePredCurve: baselinePredCurve,
                candidatePredCurve: candidatePredCurve
            ))
            steps[steps.count - 1].candidateBasalDeliveredU = delivered?.basal ?? .nan
            if needsRule != nil { steps[steps.count - 1].candidateRuleNeeds = ruleNeedsNow }
            if entryGate != nil { steps[steps.count - 1].candidateEntryRate = gateRate; steps[steps.count - 1].candidateGateAuto = gateAuto ? 1 : 0 }
        }

        progress?(1.0)

        // PATIENT IOB — one independent computation applied to BOTH dose
        // histories. Re-stamp every dose with the PATIENT insulin model so the
        // result is invariant to any candidate insulin-model experiment, then
        // annotate (net-basal, scheduled-basal gaps filled) and evaluate
        // insulinOnBoard at each step. Field = real pump; candidate = the
        // candidate's actual delivery (counterfactualDoses).
        let patientType = patientInsulinPreset
        // Split long basal segments into ≤5-min pieces so every basal takes the
        // SAME smooth path in insulinOnBoard. Loop's insulinOnBoard treats a
        // ≤1.05·delta segment as momentary but longer segments via a continuous
        // model whose integration bound is quantized to `delta` — which makes a
        // multi-delta segment (e.g. a 20-min suspend) produce lumpy IOB at its
        // boundaries. The candidate already delivers 5-min temp segments, so
        // splitting field basals the same way makes the two apples-to-apples.
        let splitSec: TimeInterval = 5 * 60
        func prep(_ doses: [EvalInsulinDose]) -> [EvalInsulinDose] {
            var out: [EvalInsulinDose] = []
            out.reserveCapacity(doses.count)
            for d0 in doses {
                var d = d0; d.insulinType = patientType
                let dur = d.endDate.timeIntervalSince(d.startDate)
                if d.deliveryType != .basal || dur <= 1.05 * splitSec {
                    out.append(d); continue
                }
                let rate = d.volume / dur   // U per second
                var s = d.startDate
                while s < d.endDate {
                    let e = Swift.min(s.addingTimeInterval(splitSec), d.endDate)
                    var piece = d
                    piece.startDate = s; piece.endDate = e
                    piece.volume = rate * e.timeIntervalSince(s)
                    out.append(piece)
                    s = e
                }
            }
            return out
        }
        // NB: the two-pointer iobSeries below REQUIRES start-sorted input. `annotated`
        // with gap-filling can interleave gap-fill basal segments out of start-order
        // (a later-dated fill can precede an earlier bolus), which makes `hi` stop early
        // and delays that bolus's IOB contribution by up to a fill span (~1h) — a
        // display-only artifact in patientIOBField, but a misleading one in case studies.
        // Sort defensively so the window is always correct.
        let fieldAnnotated = prep(data.doses)
            .annotated(with: data.therapyTimeline.basal, fillBasalGaps: true)
            .sorted { $0.startDate < $1.startDate }
        let candAnnotated = prep(counterfactualDoses)
            .annotated(with: data.therapyTimeline.basal, fillBasalGaps: true)
            .sorted { $0.startDate < $1.startDate }
        // Sliding-window IOB: doses are start-sorted and step times increase, so a
        // two-pointer window over the active-effect span keeps this O(N·W) instead
        // of the O(N²) whole-collection insulinOnBoard(at:) per step (which times
        // out once basal gaps are filled → ~17k dose entries).
        let effDur = patientInsulinPreset.model.effectDuration
        let iobDelta = 5.0 * 60.0
        let iobBack = effDur + 12.0 * 3600.0   // conservative: covers long scheduled-basal segments
        let iobStepTimes = steps.map { $0.t }
        _ = iobDelta
        func iobSeries(_ ann: [BasalRelativeDose]) -> [Double] {
            var out = [Double](repeating: 0, count: iobStepTimes.count)
            let n = ann.count
            var lo = 0, hi = 0
            for (i, t) in iobStepTimes.enumerated() {
                let loBound = t.addingTimeInterval(-iobBack)
                while lo < n && ann[lo].startDate < loBound { lo += 1 }
                while hi < n && ann[hi].startDate <= t { hi += 1 }
                // public Collection method on the window slice (no copy) — internal
                // per-dose insulinOnBoard(at:delta:) isn't accessible cross-module.
                out[i] = ann[lo..<hi].insulinOnBoard(at: t)
            }
            return out
        }
        let fieldIOB = iobSeries(fieldAnnotated)
        let candIOB = iobSeries(candAnnotated)
        let stepsWithPatientIOB = steps.enumerated().map { (i, step) -> ClosedLoopSimResult.Step in
            var s = step
            s.patientIOBField = fieldIOB[i]
            s.patientIOBCandidate = candIOB[i]
            return s
        }

        if plantBehavior {
            FileHandle.standardError.write(Data(String(format: "plant behavior: %d carb entries (%.0f g), %d boluses (%.1f U), %d overrides from the plant's person; real candidate carbs/manual boluses after cfActiveStart ignored\n",
                plantPerson.carbCount, plantPerson.carbsTotalG, plantPerson.bolusCount, plantPerson.bolusTotalU,
                plantPerson.overrideCount).utf8))
        }
        if let lr = lrState, ProcessInfo.processInfo.environment["LOW_RESPONSE_DUMP"] != nil {
            let f = ISO8601DateFormatter()
            let rows = lr.started.map { "\(f.string(from: $0.t)),\($0.mgdl)" }.joined(separator: "\n")
            FileHandle.standardError.write("LOW_RESPONSE_STARTS \(lr.started.count)\n\(rows)\nLOW_RESPONSE_END\n".data(using: .utf8)!)
            let g = lr.gated.map { "\(f.string(from: $0.t)),\($0.w)" }.joined(separator: "\n")
            FileHandle.standardError.write("LOW_RESPONSE_GATED \(lr.gated.count)\n\(g)\nLOW_RESPONSE_GATED_END\n".data(using: .utf8)!)
        }
        return ClosedLoopSimResult(
            steps: stepsWithPatientIOB,
            baselineLabel: baselineLabel,
            candidateLabel: candidateLabel,
            intervalStart: evalStart,
            intervalEnd: interval.end,
            counterfactualDoses: counterfactualDoses,
            bodyISF: counterfactualMode && externalPlant == nil ? bodyISFInfo : nil,
            bodyTreatments: (lrState?.started ?? []).map { .init(t: $0.t, mgdl: $0.mgdl) },
            bodyTreatmentsRecorded: (lrState?.removed ?? []).map { .init(t: $0.t, mgdl: $0.mgdl) }
        )
    }

    /// Decompose the prediction at fixed lookahead horizons into its component
    /// Rasterize real-pump deliveries (boluses + temp basals) onto the
    /// 5-min step grid. Each step's value is the total U delivered in
    /// [step_t, step_t + stepSec). Boluses count as instant at startDate;
    /// basal entries spread their volume linearly across their duration.
    /// Used by counterfactual mode to know what real pump delivered at
    /// each step so the candidate's marginal effect can be computed.
    // ── Physiological counterfactual helpers ────────────────────────────────

    /// Build the RTS-smoothed actual-BG trace resampled onto the simulation grid.
    ///
    /// Runs the Kalman + RTS backward smoother on the raw CGM, then samples the
    /// smoothed estimate at each grid time (`start + k*stepSec`). A grid point is
    /// emitted only if it lies within a real-CGM gap of at most `maxMissing`
    /// samples (the bracketing real samples are ≤ (maxMissing+1) steps apart);
    /// larger gaps are omitted so the stale-guard / disruption-exclusion handle
    /// them, and no extrapolation occurs before the first / after the last
    /// sample. The RTS pass uses future samples by design (see the SUBSTRATE
    /// note in simulateClosedLoop).
    /// Resample the RAW (unsmoothed) CGM samples onto the EXACT timestamps of
    /// `grid` (the smoothed grid) by linear interpolation. Produces a raw-valued
    /// series index-aligned 1:1 with `grid` — and therefore with the per-grid
    /// m(t) / realPhysDelta arrays — so the simulator can run on the original
    /// noisy CGM while physiology estimation stays on the smoothed grid. Every
    /// grid time falls between raw samples that are ≤ the grid's gap tolerance
    /// apart (same emission rule built it), so the interpolation is well-defined;
    /// before the first / after the last raw sample we clamp to the endpoint.
    fileprivate static func rawGridMatching(
        grid: [EvalGlucoseSample],
        raw: [EvalGlucoseSample],
        unit: LoopUnit
    ) -> [EvalGlucoseSample] {
        guard !grid.isEmpty else { return grid }
        let rs = raw.sorted { $0.startDate < $1.startDate }
        guard rs.count >= 2 else { return grid }
        let times = rs.map { $0.startDate.timeIntervalSince1970 }
        let vals  = rs.map { $0.quantity.doubleValue(for: unit) }
        var out: [EvalGlucoseSample] = []
        out.reserveCapacity(grid.count)
        var j = 0
        for g in grid {
            let tg = g.startDate.timeIntervalSince1970
            while j + 1 < times.count && times[j + 1] <= tg { j += 1 }
            let v: Double
            if tg <= times[0] {
                v = vals[0]
            } else if tg >= times[times.count - 1] {
                v = vals[times.count - 1]
            } else {
                let pT = times[j], nT = times[j + 1]
                let frac = (nT - pT) > 1e-9 ? (tg - pT) / (nT - pT) : 0.0
                v = vals[j] + frac * (vals[j + 1] - vals[j])
            }
            out.append(EvalGlucoseSample(
                startDate: g.startDate,
                quantity: .init(unit: unit, doubleValue: v),
                provenanceIdentifier: g.provenanceIdentifier,   // a second source turns Loop's momentum off
                receivedDate: g.receivedDate))
        }
        return out
    }

    fileprivate static func buildSmoothedGrid(
        raw: [EvalGlucoseSample],
        start: Date,
        end: Date,
        stepSec: TimeInterval,
        maxMissing: Int = 1
    ) -> [EvalGlucoseSample] {
        guard raw.count >= 2, stepSec > 0 else { return raw }
        let unit = LoopUnit.milligramsPerDeciliter
        let smoothed = KalmanSmoother().smooth(samples: raw.sorted { $0.startDate < $1.startDate })
        let times = smoothed.map { $0.startDate.timeIntervalSince1970 }
        let vals  = smoothed.map { $0.quantity.doubleValue(for: unit) }
        let maxGap = Double(maxMissing + 1) * stepSec + 60.0   // ≤maxMissing missing ⇒ ≤(m+1) steps + slack
        let eps = 1e-6
        var out: [EvalGlucoseSample] = []
        out.reserveCapacity(Int((end.timeIntervalSince(start)) / stepSec) + 2)
        func emit(_ tg: Double, _ bg: Double) {
            out.append(EvalGlucoseSample(
                startDate: Date(timeIntervalSince1970: tg),
                quantity: .init(unit: unit, doubleValue: bg),
                provenanceIdentifier: "rts-grid"))
        }
        var j = 0
        var tg = start.timeIntervalSince1970
        let endSec = end.timeIntervalSince1970
        while tg <= endSec + eps {
            while j + 1 < times.count && times[j + 1] <= tg { j += 1 }
            if times[j] <= tg + eps {
                if j + 1 < times.count {
                    let pT = times[j], nT = times[j + 1]
                    if (nT - pT) <= maxGap {            // ≤1 missing sample between brackets
                        let frac = (nT - pT) > eps ? (tg - pT) / (nT - pT) : 0.0
                        emit(tg, vals[j] + frac * (vals[j + 1] - vals[j]))
                    }                                   // else: gap too large → skip
                } else if abs(times[j] - tg) <= stepSec * 0.5 {
                    emit(tg, vals[j])                   // last sample, grid point coincides
                }
            }                                           // else: before first sample → skip
            tg += stepSec
        }
        return out.isEmpty ? raw : out
    }

    /// Pre-compute the real-BG-derived Insulin Counteraction Effect timeline.
    /// ICE is observed BG slope minus modelled insulin slope. It captures all
    /// non-insulin BG dynamics (carb absorption, exercise, dawn, sensor noise).
    /// Returns velocities in mg/dL/sec, one per CGM-sample interval.
    fileprivate static func computeRealICE(
        glucose: [EvalGlucoseSample],
        doses: [EvalInsulinDose],
        basal: [AbsoluteScheduleValue<Double>],
        sensitivity: [AbsoluteScheduleValue<LoopQuantity>],
        insulinModel: InsulinModel
    ) -> [GlucoseEffectVelocity] {
        guard let firstGlucose = glucose.first, let lastGlucose = glucose.last else { return [] }
        guard let firstSens = sensitivity.first, let lastSens = sensitivity.last else { return [] }
        // Filter real doses to the relevant window plus lookback AND to the
        // sensitivity schedule's coverage (glucoseEffects preconditions on it).
        let lookbackStart = firstGlucose.startDate.addingTimeInterval(-insulinModel.effectDuration)
        let relevantDoses = doses.filter {
            $0.endDate >= lookbackStart && $0.startDate <= lastGlucose.startDate
            && $0.startDate >= firstSens.startDate && $0.startDate <= lastSens.endDate
        }
        // Trim basal schedule to the relevant window
        let trimmedBasal = basal.trimmed(from: lookbackStart, to: lastGlucose.startDate)
        let annotated = relevantDoses.annotated(with: trimmedBasal, fillBasalGaps: true)
        let insulinEffects = annotated.glucoseEffects(
            insulinSensitivityHistory: sensitivity,
            from: lookbackStart,
            to: lastGlucose.startDate
        )
        return glucose.counteractionEffects(to: insulinEffects)
    }

    /// Add a single dose's glucose-effect contribution to the cumulative
    /// timeline. `cum[j] - cum[i]` = insulin glucose effect over [grid[i], grid[j]].
    /// Uses Loop's exact `glucoseEffects` on a single-dose array (bounded cost
    /// per dose since the effects window is at most DIA wide).
    fileprivate static func addDoseContribution(
        dose: BasalRelativeDose,
        grid: [Date],
        cum: inout [Double],
        sensitivity: [AbsoluteScheduleValue<LoopQuantity>],
        insulinModel: InsulinModel
    ) {
        if cum.count != grid.count {
            cum = Array(repeating: 0, count: grid.count)
        }
        guard abs(dose.netBasalUnits) > 1e-12 else { return }
        // Single-dose effect timeline over [dose.startDate, dose.endDate + DIA].
        let from = dose.startDate
        let to = dose.endDate.addingTimeInterval(insulinModel.effectDuration)
        let stepSec: TimeInterval = 5 * 60
        let effects = [dose].glucoseEffects(
            insulinSensitivityHistory: sensitivity,
            from: from,
            to: to,
            delta: stepSec
        )
        guard !effects.isEmpty else { return }
        // Effects are CUMULATIVE; effects[k].quantity = total mg/dL change due to
        // this dose at effects[k].startDate (relative to baseline at first entry).
        let mgdl = LoopUnit.milligramsPerDeciliter
        // Binary search grid for first entry > dose.startDate
        var lo = 0, hi = grid.count
        while lo < hi {
            let mid = (lo + hi) / 2
            if grid[mid] <= dose.startDate { lo = mid + 1 } else { hi = mid }
        }
        // For each grid point past dose.startDate, look up the effect at that
        // point in the dose's effects timeline (linear interp), and add it.
        var effIdx = 0
        for i in lo..<grid.count {
            let target = grid[i]
            // Advance effIdx to last entry with startDate <= target
            while effIdx + 1 < effects.count && effects[effIdx + 1].startDate <= target {
                effIdx += 1
            }
            let v: Double
            if effIdx + 1 < effects.count {
                // Linear interp
                let a = effects[effIdx], b = effects[effIdx + 1]
                let span = b.startDate.timeIntervalSince(a.startDate)
                let frac = span > 0 ? target.timeIntervalSince(a.startDate) / span : 0
                v = a.quantity.doubleValue(for: mgdl) * (1 - frac)
                  + b.quantity.doubleValue(for: mgdl) * frac
            } else if effIdx < effects.count {
                v = effects[effIdx].quantity.doubleValue(for: mgdl)
            } else {
                v = 0
            }
            cum[i] += v
        }
    }

    /// O(log N) lookup of cumulative insulin effect at a target date.
    /// Linear-interpolates between adjacent grid points.
    fileprivate static func lookupCumEffect(
        target: Date,
        grid: [Date],
        cum: [Double]
    ) -> Double {
        guard !grid.isEmpty else { return 0 }
        if target <= grid.first! { return cum.first! }
        if target >= grid.last! { return cum.last! }
        var lo = 0, hi = grid.count - 1
        while hi - lo > 1 {
            let mid = (lo + hi) / 2
            if grid[mid] <= target { lo = mid } else { hi = mid }
        }
        let span = grid[hi].timeIntervalSince(grid[lo])
        let frac = span > 0 ? target.timeIntervalSince(grid[lo]) / span : 0
        return cum[lo] * (1 - frac) + cum[hi] * frac
    }

    /// Integrate ICE velocities over a time interval to get total mg/dL change.
    /// Total scheduled-basal units delivered over [from, to], integrating across
    /// schedule segments. Used to fill the post-temp-expiry remainder of a long
    /// (CGM-gap) step with scheduled basal (net-zero IOB vs the schedule).
    static func integrateScheduledBasal(
        _ basal: [AbsoluteScheduleValue<Double>], from: Date, to: Date) -> Double {
        guard to > from else { return 0 }
        var total = 0.0
        var covered = from
        for seg in basal where seg.endDate > from && seg.startDate < to {
            let s = Swift.max(from, seg.startDate)
            let e = Swift.min(to, seg.endDate)
            if e > s { total += seg.value * e.timeIntervalSince(s) / 3600.0; covered = Swift.max(covered, e) }
        }
        // Any uncovered tail (schedule didn't reach `to`): hold the last known rate.
        if covered < to, let r = basal.closestPrior(to: covered)?.value ?? basal.last?.value {
            total += r * to.timeIntervalSince(covered) / 3600.0
        }
        return total
    }

    /// Units the field pump delivered over [from, to): automatic boluses starting in it plus
    /// basal records pro-rated by overlap. Time no basal record covers ran the schedule (a
    /// missing record is scheduled basal, not a suspend; suspends are records at rate 0).
    static func integrateFieldDelivery(
        _ doses: [EvalInsulinDose], schedule: [AbsoluteScheduleValue<Double>],
        from: Date, to: Date) -> Double {
        guard to > from else { return 0 }
        var total = 0.0
        var spans: [(Date, Date)] = []
        for d in doses where d.endDate > from && d.startDate < to || (d.startDate >= from && d.startDate < to) {
            if d.deliveryType != .basal || d.endDate.timeIntervalSince(d.startDate) < 1 {
                if d.startDate >= from && d.startDate < to { total += d.volume }
                continue
            }
            let s = Swift.max(from, d.startDate), e = Swift.min(to, d.endDate)
            guard e > s else { continue }
            total += d.volume * e.timeIntervalSince(s) / d.endDate.timeIntervalSince(d.startDate)
            spans.append((s, e))
        }
        // Scheduled basal over the gaps between basal records.
        var cur = from
        for (s, e) in spans.sorted(by: { $0.0 < $1.0 }) {
            if s > cur { total += integrateScheduledBasal(schedule, from: cur, to: s) }
            cur = Swift.max(cur, e)
        }
        if cur < to { total += integrateScheduledBasal(schedule, from: cur, to: to) }
        return total
    }

    fileprivate static func integrateICE(_ ice: [GlucoseEffectVelocity],
                                          from: Date, to: Date) -> Double {
        guard to > from, !ice.isEmpty else { return 0 }
        let perSecUnit = GlucoseEffectVelocity.perSecondUnit
        var total = 0.0
        // ICE entries are sorted by startDate. Linear scan; could binary search.
        for entry in ice {
            if entry.endDate <= from { continue }
            if entry.startDate >= to { break }
            let overlapStart = Swift.max(entry.startDate, from)
            let overlapEnd = Swift.min(entry.endDate, to)
            let overlapSec = overlapEnd.timeIntervalSince(overlapStart)
            if overlapSec > 0 {
                total += entry.quantity.doubleValue(for: perSecUnit) * overlapSec
            }
        }
        return total
    }

    /// Compute the insulin glucose effect delta over [from, to] from the
    /// candidate dose history. Result is in mg/dL (negative = BG drop from
    /// insulin). Uses Loop's public glucoseEffects timeline and diffs the
    /// cumulative value at the two boundary times.
    ///
    /// `doses` is assumed sorted ascending by startDate (counterfactualDoses
    /// always is). We binary-search the upper bound on startDate (<= to) and
    /// then walk back to find the lower bound (endDate >= lookback). This
    /// limits per-call cost to O(log N + DIA-window size) instead of O(N).
    fileprivate static func insulinEffectDelta(
        doses: [EvalInsulinDose],
        basal: [AbsoluteScheduleValue<Double>],
        sensitivity: [AbsoluteScheduleValue<LoopQuantity>],
        from: Date, to: Date,
        insulinModel: InsulinModel
    ) -> Double {
        guard to > from else { return 0 }
        let lookback = from.addingTimeInterval(-insulinModel.effectDuration)
        // Binary search for first index where startDate > to.
        var lo = 0, hi = doses.count
        while lo < hi {
            let mid = (lo + hi) / 2
            if doses[mid].startDate <= to { lo = mid + 1 } else { hi = mid }
        }
        let upperIdx = lo  // first index with startDate > to
        if upperIdx == 0 { return 0 }
        // Walk back to find the first index whose endDate >= lookback.
        // Doses are sorted by startDate; doses earlier than lookback - DIA can't
        // possibly overlap. Stop scanning once startDate < lookback - DIA.
        let scanFloor = lookback.addingTimeInterval(-insulinModel.effectDuration)
        var lowerIdx = upperIdx - 1
        while lowerIdx > 0 && doses[lowerIdx - 1].startDate >= scanFloor {
            lowerIdx -= 1
        }
        let relevantDoses = doses[lowerIdx..<upperIdx].filter { $0.endDate >= lookback }
        if relevantDoses.isEmpty { return 0 }
        guard let firstSens = sensitivity.first, let lastSens = sensitivity.last else { return 0 }
        let safeDoses = relevantDoses.filter {
            $0.startDate >= firstSens.startDate && $0.startDate <= lastSens.endDate
        }
        if safeDoses.isEmpty { return 0 }
        let trimmedBasal = basal.trimmed(from: lookback, to: to)
        let annotated = safeDoses.annotated(with: trimmedBasal, fillBasalGaps: true)
        // Compute cumulative glucose effects timeline that covers [from, to].
        // Use 5-min delta so the timeline lands at the boundaries we want.
        // MID-ABSORPTION ISF (patient model): the counter advance MUST use the
        // same ISF treatment the ICE precompute uses (realICE is built with
        // useMidAbsorptionISF: true). Using dose-time `glucoseEffects` here left
        // the added candidate insulin and the removed field insulin on different
        // ISF timelines, so they did NOT cancel at equal doses and the counter
        // drifted tens of mg/dL/day on intraday-ISF datasets. Mid-abs on both
        // sides keeps the patient model self-consistent (candidate==field ⇒
        // counter==actual).
        let delta: TimeInterval = 5 * 60
        let effects = annotated.glucoseEffectsMidAbsorptionISF(
            longestEffectDuration: insulinModel.effectDuration,
            insulinSensitivityHistory: sensitivity,
            from: from.addingTimeInterval(-delta),
            to: to.addingTimeInterval(delta),
            delta: delta
        )
        let mgdl = LoopUnit.milligramsPerDeciliter
        let valueAt: (Date) -> Double = { target in
            // Find the entry closest to target; effects are monotonically spaced
            // by `delta`. Linear interp between neighbors.
            guard !effects.isEmpty else { return 0 }
            if target <= effects.first!.startDate { return effects.first!.quantity.doubleValue(for: mgdl) }
            if target >= effects.last!.startDate { return effects.last!.quantity.doubleValue(for: mgdl) }
            for i in 0..<(effects.count - 1) {
                let a = effects[i], b = effects[i + 1]
                if a.startDate <= target && target <= b.startDate {
                    let span = b.startDate.timeIntervalSince(a.startDate)
                    let frac = span > 0 ? target.timeIntervalSince(a.startDate) / span : 0
                    return a.quantity.doubleValue(for: mgdl) * (1 - frac)
                         + b.quantity.doubleValue(for: mgdl) * frac
                }
            }
            return effects.last!.quantity.doubleValue(for: mgdl)
        }
        return valueAt(to) - valueAt(from)
    }

    /// PHYSICAL active-insulin glucose effect over [from, to]: the always-
    /// lowering effect of ABSOLUTE delivered insulin (volume), with the
    /// EGP-credit term zeroed (scheduleBaselineSensitivity = 0 ⇒ only the
    /// `volume × -activeSensitivity` term survives the .physicalDelivery split).
    /// Used by sensitivity-inference so the inferred multiplier scales ONLY the
    /// physical insulin; EGP stays in the dose-independent residual and is never
    /// magnified by m (avoids the net-basal "negative IOB raises BG" artifact).
    /// mg/dL, negative = drop. Same dose-slicing as `insulinEffectDelta`.
    static func physicalActiveEffectDelta(
        doses: [EvalInsulinDose],
        basal: [AbsoluteScheduleValue<Double>],
        sensitivity: [AbsoluteScheduleValue<LoopQuantity>],
        from: Date, to: Date,
        insulinModel: InsulinModel,
        // Re-stamp the window's doses onto the PATIENT's insulin model. Loop's
        // glucoseEffects reads each dose's own model, so this — not `insulinModel`,
        // which only sizes the lookback — is what sets the plant's curve. Applied
        // AFTER the window narrowing below, so the cost is O(window), not O(all doses).
        patientInsulinType: ExponentialInsulinModelPreset? = nil
    ) -> Double {
        guard to > from else { return 0 }
        let lookback = from.addingTimeInterval(-insulinModel.effectDuration)
        var lo = 0, hi = doses.count
        while lo < hi {
            let mid = (lo + hi) / 2
            if doses[mid].startDate <= to { lo = mid + 1 } else { hi = mid }
        }
        let upperIdx = lo
        if upperIdx == 0 { return 0 }
        let scanFloor = lookback.addingTimeInterval(-insulinModel.effectDuration)
        var lowerIdx = upperIdx - 1
        while lowerIdx > 0 && doses[lowerIdx - 1].startDate >= scanFloor { lowerIdx -= 1 }
        let relevantDoses = doses[lowerIdx..<upperIdx].filter { $0.endDate >= lookback }
        if relevantDoses.isEmpty { return 0 }
        guard let firstSens = sensitivity.first, let lastSens = sensitivity.last else { return 0 }
        var safeDoses = relevantDoses.filter {
            $0.startDate >= firstSens.startDate && $0.startDate <= lastSens.endDate
        }
        if safeDoses.isEmpty { return 0 }
        if let pt = patientInsulinType {
            safeDoses = safeDoses.map { var d = $0; d.insulinType = pt; return d }
        }
        let trimmedBasal = basal.trimmed(from: lookback, to: to)
        let annotated = safeDoses.annotated(with: trimmedBasal, fillBasalGaps: true)
        let delta: TimeInterval = 5 * 60
        // Zero baseline-sensitivity ⇒ the EGP-credit term (egpRaise × baseline)
        // vanishes; only the physical active term (volume × -activeSensitivity)
        // remains. EGP is instead carried, unscaled, by realBGdelta.
        let zeroBaseline = sensitivity.map {
            AbsoluteScheduleValue(startDate: $0.startDate, endDate: $0.endDate,
                                  value: LoopQuantity(unit: $0.value.unit, doubleValue: 0))
        }
        // MID-ABSORPTION ISF (patient model): same treatment as realICE /
        // realPhysDelta so candPhys and realPhysDelta cancel at equal doses.
        let effects = annotated.glucoseEffectsMidAbsorptionISF(
            longestEffectDuration: insulinModel.effectDuration,
            insulinSensitivityHistory: sensitivity,
            scheduleBaselineSensitivityHistory: zeroBaseline,
            from: from.addingTimeInterval(-delta),
            to: to.addingTimeInterval(delta),
            delta: delta,
            decomposition: .physicalDelivery
        )
        let mgdl = LoopUnit.milligramsPerDeciliter
        let valueAt: (Date) -> Double = { target in
            guard !effects.isEmpty else { return 0 }
            if target <= effects.first!.startDate { return effects.first!.quantity.doubleValue(for: mgdl) }
            if target >= effects.last!.startDate { return effects.last!.quantity.doubleValue(for: mgdl) }
            for i in 0..<(effects.count - 1) {
                let a = effects[i], b = effects[i + 1]
                if a.startDate <= target && target <= b.startDate {
                    let span = b.startDate.timeIntervalSince(a.startDate)
                    let frac = span > 0 ? target.timeIntervalSince(a.startDate) / span : 0
                    return a.quantity.doubleValue(for: mgdl) * (1 - frac)
                         + b.quantity.doubleValue(for: mgdl) * frac
                }
            }
            return effects.last!.quantity.doubleValue(for: mgdl)
        }
        return valueAt(to) - valueAt(from)
    }

    fileprivate static func rasterizeRealPumpPerStep(
        doses: [EvalInsulinDose], start: Date, end: Date, stepSec: TimeInterval
    ) -> [Date: Double] {
        var result: [Date: Double] = [:]
        // Guard against an empty/inverted window (e.g. a run shorter than
        // warmup+burn-in makes cfActiveStart > interval.end): a negative stepCount
        // traps `for i in 0..<stepCount`. Nothing to rasterize ⇒ empty map.
        guard end > start else { return result }
        let stepCount = Int((end.timeIntervalSince(start) / stepSec).rounded(.up)) + 1
        // Initialize all step bins to 0
        for i in 0..<stepCount {
            let bin = start.addingTimeInterval(Double(i) * stepSec)
            result[bin] = 0
        }
        let gridStartSec = start.timeIntervalSince1970
        let gridEndSec = end.timeIntervalSince1970 + stepSec
        for dose in doses {
            let dStart = dose.startDate.timeIntervalSince1970
            let dEnd = dose.endDate.timeIntervalSince1970
            if dEnd < gridStartSec || dStart > gridEndSec { continue }
            // Bolus (instant) — treat anything with duration < step as instant
            if dose.deliveryType != .basal || (dEnd - dStart) < 1 {
                let s = max(dStart, gridStartSec)
                let binIdx = Int((s - gridStartSec) / stepSec)
                if binIdx >= 0 && binIdx < stepCount {
                    let bin = start.addingTimeInterval(Double(binIdx) * stepSec)
                    result[bin, default: 0] += dose.volume
                }
                continue
            }
            // Basal entry: distribute volume across overlapping bins
            let dur = dEnd - dStart
            if dur <= 0 { continue }
            let uPerSec = dose.volume / dur
            var cur = max(dStart, gridStartSec)
            let stop = min(dEnd, gridEndSec)
            while cur < stop {
                let binIdx = Int((cur - gridStartSec) / stepSec)
                if binIdx < 0 { cur += stepSec; continue }
                if binIdx >= stepCount { break }
                let bin = start.addingTimeInterval(Double(binIdx) * stepSec)
                let binEndSec = gridStartSec + Double(binIdx + 1) * stepSec
                let segEnd = min(binEndSec, stop)
                result[bin, default: 0] += uPerSec * (segEnd - cur)
                cur = segEnd
            }
        }
        return result
    }

    // MARK: – Helpers

    /// One decision's AlgorithmInputFixture, as <dir>/<decision time>_<arm>.json.
    static func writeAlgorithmInput(_ data: Data?, dir: String?, t: Date, arm: String) {
        guard let data, let dir else { return }
        let iso = ISO8601DateFormatter(); iso.formatOptions = [.withInternetDateTime]
        let name = iso.string(from: t).replacingOccurrences(of: ":", with: "") + "_\(arm).json"
        try? data.write(to: URL(fileURLWithPath: dir).appendingPathComponent(name))
    }

    /// Canonical "compute one step's recommended Δdose" used for BOTH baseline
    /// and candidate inside the closed-loop sim. Keeping the two sides on the
    /// same code path is what makes the identity case (configs equal) produce
    /// Δdose = 0 at every step. Uses the raw-doses `generatePrediction` path
    /// (not `precomputedInsulin`) because the candidate's dose history changes
    /// per step — precomputing wouldn't be valid for it.
    ///
    /// `internal` (was `fileprivate`) so `LoopAdapter` (in Engine/) can call
    /// it as the Loop-backed implementation of `DosingEngine.step(_:)`.
    internal static func simStepDose(
        t: Date,
        input: PredictionInput,
        config: EvalConfig,
        therapy: TherapyTimeline,
        glucoseMgdl: [Double],
        glucoseSamples: [EvalGlucoseSample],
        extraISFMultiplier: Double = 1.0,
        forecastOffsetMgdl: Double = 0.0,
        perStepIsfMultByTime: [Date: Double]? = nil,
        isfBoostActiveOnly: Bool = false,
        egpPhysicalDecomposition: Bool = false,
        timeBasedAFScale: Double = 1.0,
        lastAutoBolusAt: Date? = nil
    ) -> (dose: Double, bolus: Double, tempRate: Double, prediction: LoopPrediction<EvalCarbEntry>, manualBolusRec: Double, tempAction: String, fixture: Data?,
          runwayShift: Double, postlowRiseCut: Bool, bandDepth: Double) {
        let momentumCap: LoopQuantity? = config.positiveVelocityCap.map {
            LoopQuantity(unit: .milligramsPerDeciliterPerMinute, doubleValue: $0)
        }

        // When asymmetric persistent-boost is active, scale sensitivity used
        // for BOTH the prediction and the dose recommendation. The prediction
        // matters: if the forecast also "knows" ISF is currently higher than
        // schedule, Loop's IOB-compensation expects less BG drop and doesn't
        // try to redistribute the under-delivered insulin forward.
        let unit = LoopUnit.milligramsPerDeciliter
        // Sustained post-low ISF reduction: within the post-low window, model
        // insulin as MORE effective (ISF × factor, decaying with recency) so
        // Loop sizes the rebound correction down at the source. Folded into the
        // effective ISF multiplier used to build effectiveSensitivity below.
        var dampFactor = 1.0  // ISF-up (dose-down) factor: post-low and/or predictive
        // Post-low: recent low → size the rebound correction down (recency-decay).
        if config.postlowIsfMult > 1.0, let lastG = input.glucose.last {
            // Scan the candidate's OWN glucose history up to t (input.glucose),
            // NOT the static substrate — its last element is the current step.
            let windowSec = config.postlowWindowMin * 60.0
            var recency = 0.0
            for s in input.glucose.reversed() {
                let age = lastG.startDate.timeIntervalSince(s.startDate)
                if age > windowSec { break }
                if s.quantity.doubleValue(for: unit) < config.postlowThresholdMgdl {
                    recency = max(0.0, 1.0 - age / windowSec); break
                }
            }
            dampFactor = max(dampFactor, 1.0 + (config.postlowIsfMult - 1.0) * recency)
        }
        // Predictive pre-low: strict-causal sustained-sensitivity trigger.
        // causal ICE = v_bg − v_insulin over a trailing window (from the
        // candidate's OWN glucose + dose history). When BG is dropping faster
        // than the candidate's modeled insulin explains, raise ISF proactively.
        if config.sensDampGain > 0, let lastG = input.glucose.last {
            let winSec = config.sensDampWindowMin * 60.0
            let nowBG = lastG.quantity.doubleValue(for: unit)
            var vbg = 0.0; var have = false
            for s in input.glucose.reversed() {
                let dt = lastG.startDate.timeIntervalSince(s.startDate)
                if dt >= winSec {
                    vbg = (nowBG - s.quantity.doubleValue(for: unit)) / (dt / 60.0); have = true; break
                }
            }
            if have {
                let insEff = Self.insulinEffectDelta(
                    doses: input.doses, basal: therapy.basal, sensitivity: therapy.sensitivity,
                    from: lastG.startDate.addingTimeInterval(-winSec), to: lastG.startDate,
                    insulinModel: therapy.insulinType(at: t).model)
                let vins = insEff / (winSec / 60.0)        // mg/dL/min, negative = drop
                let causalICE = vbg - vins                 // negative = sensitive (faster than insulin)
                if causalICE < -config.sensDampThresholdRate {
                    let f = min(1.0 + config.sensDampGain * (-causalICE - config.sensDampThresholdRate),
                                config.sensDampMax)
                    dampFactor = max(dampFactor, f)
                }
            }
        }
        // Glucose-level ISF (C14; sustained-resistance integral action, not oref autosens): scale ISF DOWN when BG has run
        // persistently ABOVE the correction target over a multi-hour window (sustained
        // resistance / under-counted carbs → need more insulin), UP when persistently below.
        // The multi-hour average ignores transient rises/rebounds — the discrimination fast
        // IRC lacks. Causal (candidate's own glucose history). Pairs with the uncertainty cap,
        // which is the anti-windup bound for this integral term.
        var sensitivityAdjustFactor = 1.0
        if config.glucoseLevelIsfGain > 0, let lastG = input.glucose.last,
           let tgt = (input.target.closestPrior(to: t)?.value ?? input.target.first?.value) {
            let winSec = config.glucoseLevelIsfWindowMin * 60.0
            let target = (tgt.lowerBound.doubleValue(for: unit) + tgt.upperBound.doubleValue(for: unit)) / 2.0
            var sum = 0.0, cnt = 0.0
            for s in input.glucose.reversed() {
                let age = lastG.startDate.timeIntervalSince(s.startDate)
                if age > winSec { break }
                sum += s.quantity.doubleValue(for: unit) - target
                cnt += 1
            }
            if cnt > 0 {
                let avgErr = sum / cnt                          // sustained BG − target (mg/dL)
                let f = 1.0 - config.glucoseLevelIsfGain * avgErr      // resistant (avgErr>0) → f<1 → lower ISF
                sensitivityAdjustFactor = Swift.max(config.glucoseLevelIsfMin, Swift.min(config.glucoseLevelIsfMax, f))
            }
        }
        // Post-exercise mitigation: inside postExerciseHours after the latest exercise window that has ended, ISF × mult
        // (fading to 1 over the last postExerciseFadeHours). It joins the glucose-level ISF factor: a whole-body sensitivity change, classic split.
        var postExerciseActive = false
        if config.postExerciseHours > 0, !config.exerciseWindows.isEmpty,
           let last = config.exerciseWindows.last(where: { $0.end <= t }) {
            let h = t.timeIntervalSince(last.end) / 3600.0
            if h < config.postExerciseHours {
                postExerciseActive = true
                let fadeStart = config.postExerciseHours - config.postExerciseFadeHours
                let w = h <= fadeStart ? 1.0 : Swift.max(0, (config.postExerciseHours - h) / Swift.max(config.postExerciseFadeHours, 1e-9))
                sensitivityAdjustFactor *= 1.0 + (config.postExerciseIsfMult - 1.0) * w
            }
        }
        let effExtraISF = extraISFMultiplier * dampFactor * sensitivityAdjustFactor
        let effectiveSensitivity: [AbsoluteScheduleValue<LoopQuantity>]

        // Fast-path: even if a map is set, if no boost falls within [t, t+DIA]
        // the schedule is effectively unchanged for this step's prediction.
        // Probe the map for any non-1.0 mult in the forecast window before
        // doing the (relatively expensive) segment expansion.
        let stepSec = config.evalStep
        let horizonEnd = t.addingTimeInterval(therapy.insulinType(at: t).model.effectDuration + stepSec)
        let mapHasBoostInWindow: Bool = {
            guard let perStepMap = perStepIsfMultByTime, !perStepMap.isEmpty else { return false }
            var probeT = Date(timeIntervalSince1970:
                (t.timeIntervalSince1970 / stepSec).rounded() * stepSec)
            while probeT < horizonEnd {
                if let m = perStepMap[probeT], abs(m - 1.0) > 1e-9 { return true }
                probeT = probeT.addingTimeInterval(stepSec)
            }
            return false
        }()

        if let perStepMap = perStepIsfMultByTime, !perStepMap.isEmpty, mapHasBoostInWindow {
            // Expand sensitivity into per-step segments ONLY over the forecast
            // horizon [t, t + DIA]. Outside that window keep the original
            // (unboosted) schedule entries — they're not consulted by the
            // dose calc (insulinCorrection only filters segments overlapping
            // the prediction's absorption window).
            //
            // CRITICAL: only apply the mult to FUTURE segments (segEnd > t).

            var fineEntries: [AbsoluteScheduleValue<LoopQuantity>] = []
            fineEntries.reserveCapacity(96)   // ~6h × 12 segs/h × bit of slack

            for entry in input.sensitivity {
                let baseVal = entry.value.doubleValue(for: unit) * effExtraISF
                // Three regions:
                //   1) entirely before t — pass through as-is (mult=1.0)
                //   2) overlaps [t, horizonEnd] — expand into 5-min segments with per-future mult
                //   3) entirely after horizonEnd — pass through as-is (no boost lookup needed)
                if entry.endDate <= t || entry.startDate >= horizonEnd {
                    // Region 1 or 3: no expansion needed, scaled by extraISFMultiplier
                    fineEntries.append(AbsoluteScheduleValue(
                        startDate: entry.startDate, endDate: entry.endDate,
                        value: LoopQuantity(unit: unit, doubleValue: baseVal)))
                    continue
                }
                // Region 2: split entry at t and horizonEnd boundaries, expand the middle.
                if entry.startDate < t {
                    fineEntries.append(AbsoluteScheduleValue(
                        startDate: entry.startDate, endDate: t,
                        value: LoopQuantity(unit: unit, doubleValue: baseVal)))
                }
                // Coalesce consecutive 5-min segments with the same mult.
                // CSV is mostly 1.0 (60-75% of entries); merging runs cuts
                // Loop's sensitivity-iteration cost (it's O(N) in schedule
                // length per dose × per prediction sample, so this matters).
                var cursor = max(entry.startDate, t)
                let expandEnd = min(entry.endDate, horizonEnd)
                var runStart = cursor
                var runMult: Double? = nil
                while cursor < expandEnd {
                    let segEnd = min(cursor.addingTimeInterval(stepSec), expandEnd)
                    let rounded = Date(timeIntervalSince1970:
                        (cursor.timeIntervalSince1970 / stepSec).rounded() * stepSec)
                    let mult = perStepMap[rounded] ?? 1.0
                    if runMult == nil {
                        runMult = mult
                        runStart = cursor
                    } else if abs(mult - runMult!) > 1e-9 {
                        // Flush previous run
                        fineEntries.append(AbsoluteScheduleValue(
                            startDate: runStart, endDate: cursor,
                            value: LoopQuantity(unit: unit, doubleValue: baseVal * runMult!)))
                        runMult = mult
                        runStart = cursor
                    }
                    cursor = segEnd
                }
                if let m = runMult {
                    fineEntries.append(AbsoluteScheduleValue(
                        startDate: runStart, endDate: cursor,
                        value: LoopQuantity(unit: unit, doubleValue: baseVal * m)))
                }
                if entry.endDate > horizonEnd {
                    fineEntries.append(AbsoluteScheduleValue(
                        startDate: horizonEnd, endDate: entry.endDate,
                        value: LoopQuantity(unit: unit, doubleValue: baseVal)))
                }
            }
            effectiveSensitivity = fineEntries
        } else if abs(effExtraISF - 1.0) > 1e-9 {
            effectiveSensitivity = input.sensitivity.map { entry in
                AbsoluteScheduleValue(
                    startDate: entry.startDate,
                    endDate: entry.endDate,
                    value: LoopQuantity(unit: unit,
                                        doubleValue: entry.value.doubleValue(for: unit) * effExtraISF))
            }
        } else {
            effectiveSensitivity = input.sensitivity
        }
        // Candidate correction-range override (study: sweep target midpoint/width
        // independent of ISF). When set, replace the profile target with a flat range.
        let effectiveTarget: [AbsoluteScheduleValue<ClosedRange<LoopQuantity>>]
        if let lo = config.correctionRangeOverrideLow, let hi = config.correctionRangeOverrideHigh {
            let s = input.target.first?.startDate ?? Date.distantPast
            let e = input.target.last?.endDate ?? Date.distantFuture
            effectiveTarget = [AbsoluteScheduleValue(
                startDate: s, endDate: e,
                value: LoopQuantity(unit: unit, doubleValue: lo)...LoopQuantity(unit: unit, doubleValue: hi))]
        } else if let offs = config.targetHourlyOffsets, offs.count == 24 {
            // Hourly target offsets (candidate): split each target entry at local-hour boundaries and shift each
            // piece by its own hour's offset, coalescing equal neighbours -- the schedule a person would have entered.
            let clock = config.localClock
            let floorV = config.targetHourlyFloor
            func shifted(_ v: Double, _ o: Double) -> Double { o < 0 ? min(v, max(v + o, floorV)) : v + o }
            var out: [AbsoluteScheduleValue<ClosedRange<LoopQuantity>>] = []
            if !config.targetHourlyAsSchedule {
                // By decision time: one offset, the deciding hour's, for the whole range this dose is computed against.
                let o = offs[clock.hour(at: t)]
                out = o == 0 ? input.target : input.target.map { e in
                    let lo = shifted(e.value.lowerBound.doubleValue(for: unit), o)
                    let hi = max(shifted(e.value.upperBound.doubleValue(for: unit), o), lo)
                    return AbsoluteScheduleValue(startDate: e.startDate, endDate: e.endDate,
                        value: LoopQuantity(unit: unit, doubleValue: lo)...LoopQuantity(unit: unit, doubleValue: hi)) }
            } else {
            // An open-ended entry is only split across the stretch a forecast can reach.
            let splitLo = t.addingTimeInterval(-3600), splitHi = t.addingTimeInterval(13 * 3600)
            for entry in input.target {
                let lo0 = entry.value.lowerBound.doubleValue(for: unit), hi0 = entry.value.upperBound.doubleValue(for: unit)
                func piece(_ a: Date, _ b: Date, _ o: Double) {
                    let lo = shifted(lo0, o), hi = max(shifted(hi0, o), lo)
                    if let last = out.last, last.endDate == a,
                       abs(last.value.lowerBound.doubleValue(for: unit) - lo) < 1e-9,
                       abs(last.value.upperBound.doubleValue(for: unit) - hi) < 1e-9 {
                        out[out.count - 1] = AbsoluteScheduleValue(startDate: last.startDate, endDate: b, value: last.value)
                    } else {
                        out.append(AbsoluteScheduleValue(startDate: a, endDate: b,
                            value: LoopQuantity(unit: unit, doubleValue: lo)...LoopQuantity(unit: unit, doubleValue: hi)))
                    }
                }
                var c = entry.startDate
                if c < splitLo {                                   // far past: one piece at the hour it starts being relevant
                    let b = min(splitLo, entry.endDate)
                    piece(c, b, offs[clock.hour(at: b.addingTimeInterval(-1))])
                    c = b
                }
                while c < entry.endDate {
                    if c >= splitHi {                              // far future: one piece, the last reachable hour's offset
                        piece(c, entry.endDate, offs[clock.hour(at: c)])
                        break
                    }
                    let b = min(clock.nextHourBoundary(after: c), entry.endDate)
                    piece(c, b, offs[clock.hour(at: c)])
                    c = b
                }
            }
            }
            effectiveTarget = out
        } else {
            effectiveTarget = input.target
        }
        // Post-low-gated RC rise-cut (corner candidate): within postlowWindowMin of a
        // <postlowThresholdMgdl sample AND while BG < postlowRcBgMax, scale the POSITIVE
        // (unexplained-rise) discrepancy in standard RC by postlowRcRiseScale — treat the
        // rebound rise as transient until BG proves it is a real high. Off = 1.0.
        var gatedRiseScale = config.ircRiseGainScale
        var postlowRiseCutOut = false   // trace: the post-low RC rise cut is active this step (gr2 postLowRiseCutActive)
        var gatedAsymStdRC = config.asymmetricStandardRC
        if config.postlowRcRiseScale != 1.0, let lastG = input.glucose.last {
            let mgdlU = LoopUnit.milligramsPerDeciliter
            if lastG.quantity.doubleValue(for: mgdlU) < config.postlowRcBgMax {
                let windowSec = config.postlowWindowMin * 60.0
                var recentLow = false
                for s in input.glucose.reversed() {
                    let age = lastG.startDate.timeIntervalSince(s.startDate)
                    if age > windowSec { break }
                    if s.quantity.doubleValue(for: mgdlU) < config.postlowThresholdMgdl { recentLow = true; break }
                }
                if recentLow { gatedRiseScale = config.postlowRcRiseScale; gatedAsymStdRC = true; postlowRiseCutOut = true }
            }
        }
        // DESCENT-gated RC rise-cut (C32): BG reached descentHighBgMin within
        // descentWindowMin AND is now falling at <= descentSlopeMax over 60 min.
        // The RC built during the high is stale evidence of resistance; leaving it
        // in props the forecast up so Loop under-suspends into the fall.
        if config.descentRcRiseScale != 1.0, let lastG = input.glucose.last {
            let mgdlU = LoopUnit.milligramsPerDeciliter
            let bgNow = lastG.quantity.doubleValue(for: mgdlU)
            var sawHigh = false
            var slope = 0.0
            var haveSlope = false
            let windowSec = config.descentWindowMin * 60.0
            for s in input.glucose.reversed() {
                let age = lastG.startDate.timeIntervalSince(s.startDate)
                if age <= windowSec, s.quantity.doubleValue(for: mgdlU) >= config.descentHighBgMin {
                    sawHigh = true
                }
                // trailing 60-min slope: first sample at or beyond 60 min back
                if !haveSlope, age >= 3600 {
                    slope = (bgNow - s.quantity.doubleValue(for: mgdlU)) / (age / 60.0)
                    haveSlope = true
                }
                if age > windowSec, haveSlope { break }
            }
            if sawHigh, haveSlope, slope <= config.descentSlopeMax {
                gatedRiseScale = config.descentRcRiseScale
                gatedAsymStdRC = true
            }
        }
        // Fast-rise-gated RC rise-cut (meal-rise-stacking corner): trailing 15-min slope.
        if config.riseGateSlope > 0, let lastG = input.glucose.last {
            let mgdlU = LoopUnit.milligramsPerDeciliter
            let bgNow = lastG.quantity.doubleValue(for: mgdlU)
            if bgNow < config.riseGateBgMax {
                var slope = 0.0
                for s in input.glucose.reversed() {
                    let dt = lastG.startDate.timeIntervalSince(s.startDate)
                    if dt >= 15 * 60 { slope = (bgNow - s.quantity.doubleValue(for: mgdlU)) / (dt / 60.0); break }
                }
                if slope >= config.riseGateSlope { gatedRiseScale = config.riseGateRcRiseScale; gatedAsymStdRC = true }
            }
        }
        // IOB-cover hedge (frontier 2026-12-05): BG high but the insulin already on board, at the current ISF, covers
        // coverK x the excursion above the target midpoint. Then the upward forecast terms are discounted: positive RC x
        // coverRcRiseScale, forecast ISF x coverIsfScale (EGP credit held at the scheduled ISF, like the damper).
        var coverDamp = false
        if config.coverK > 0, let lastG = input.glucose.last {
            let mg = LoopUnit.milligramsPerDeciliter
            let bgNow = lastG.quantity.doubleValue(for: mg)
            if bgNow >= config.coverBgMin,
               let isfNow = effectiveSensitivity.first(where: { $0.startDate <= t && t < $0.endDate }) ?? effectiveSensitivity.last,
               let tgNow = effectiveTarget.first(where: { $0.startDate <= t && t < $0.endDate }) ?? effectiveTarget.last {
                let iob = input.doses.annotated(with: input.basal, fillBasalGaps: true).insulinOnBoard(at: t)
                let mid = 0.5 * (tgNow.value.lowerBound.doubleValue(for: mg) + tgNow.value.upperBound.doubleValue(for: mg))
                if iob * isfNow.value.doubleValue(for: mg) >= config.coverK * max(bgNow - mid, 1) {
                    coverDamp = true
                    if config.coverRcRiseScale != 1.0 { gatedRiseScale = config.coverRcRiseScale; gatedAsymStdRC = true }
                }
            }
        }
        // Post-meal descent damper (frontier 2026-12-04): while BG reached descentHighBgMin within
        // descentWindowMin and the trailing 60-min slope is <= descentSlopeMax, the forecast uses ISF x
        // descentIsfScale and the correction range is raised by descentTargetRaise mg/dL. Inputs, not output:
        // Loop expects the insulin on board to carry BG further down and backs off for as long as the state holds.
        // Treated like the post-low ISF reduction: EGP credit stays at the scheduled ISF (physicalDelivery split).
        var descentDamp = false
        var dampedSensitivity = effectiveSensitivity
        var dampedTarget = effectiveTarget
        if config.descentIsfScale != 1.0 || config.descentTargetRaise != 0, let lastG = input.glucose.last {
            let mg = LoopUnit.milligramsPerDeciliter
            let bgNow = lastG.quantity.doubleValue(for: mg)
            let windowSec = config.descentWindowMin * 60.0
            var sawHigh = false, haveSlope = false, slope = 0.0
            for sm in input.glucose.reversed() {
                let age = lastG.startDate.timeIntervalSince(sm.startDate)
                if age <= windowSec, sm.quantity.doubleValue(for: mg) >= config.descentHighBgMin { sawHigh = true }
                if !haveSlope, age >= 3600 { slope = (bgNow - sm.quantity.doubleValue(for: mg)) / (age / 60.0); haveSlope = true }
                if age > windowSec, haveSlope { break }
            }
            if sawHigh, haveSlope, slope <= config.descentSlopeMax {
                if config.descentIsfScale != 1.0 {
                    descentDamp = true
                    dampedSensitivity = effectiveSensitivity.map {
                        AbsoluteScheduleValue(startDate: $0.startDate, endDate: $0.endDate,
                                              value: LoopQuantity(unit: mg, doubleValue: $0.value.doubleValue(for: mg) * config.descentIsfScale)) }
                }
                if config.descentTargetRaise != 0 {
                    let r = config.descentTargetRaise
                    dampedTarget = effectiveTarget.map {
                        AbsoluteScheduleValue(startDate: $0.startDate, endDate: $0.endDate,
                                              value: LoopQuantity(unit: mg, doubleValue: $0.value.lowerBound.doubleValue(for: mg) + r)
                                                ... LoopQuantity(unit: mg, doubleValue: $0.value.upperBound.doubleValue(for: mg) + r)) }
                }
            }
        }
        // C47(b) confident withholding: while eda's model says no rise >= 30 mg/dL within 2 h with P >= withholdNoRiseP, the
        // correction range is raised by withholdRaise (the goal changes for that state; the forecast does not).
        if config.withholdNoRiseP > 0, config.withholdRaise != 0, let s = config.signal(at: t), s.noRise >= config.withholdNoRiseP {
            let mg = LoopUnit.milligramsPerDeciliter, r = config.withholdRaise
            dampedTarget = dampedTarget.map {
                AbsoluteScheduleValue(startDate: $0.startDate, endDate: $0.endDate,
                                      value: LoopQuantity(unit: mg, doubleValue: $0.value.lowerBound.doubleValue(for: mg) + r)
                                        ... LoopQuantity(unit: mg, doubleValue: $0.value.upperBound.doubleValue(for: mg) + r)) }
        }
        if coverDamp, config.coverIsfScale != 1.0 {
            let mg = LoopUnit.milligramsPerDeciliter
            descentDamp = true
            dampedSensitivity = dampedSensitivity.map {
                AbsoluteScheduleValue(startDate: $0.startDate, endDate: $0.endDate,
                                      value: LoopQuantity(unit: mg, doubleValue: $0.value.doubleValue(for: mg) * config.coverIsfScale)) }
        }
        // C48 meal entered high (EvalConfig.entryHigh*): gate each recent carb entry on the candidate's own CGM before it.
        var entryHighActive = false
        var gatedCarbs = input.carbs
        if config.entryHighMinutes > 0, let lastG = input.glucose.last {
            let mg = LoopUnit.milligramsPerDeciliter
            let now = lastG.startDate
            let win = config.entryHighWindowMin * 60, need = config.entryHighMinutes * 60
            func gated(_ s: Date) -> Bool {
                let pre = input.glucose.filter { $0.startDate > s.addingTimeInterval(-need - 150) && $0.startDate <= s.addingTimeInterval(150) }
                guard let first = pre.first, let last = pre.last,
                      first.startDate <= s.addingTimeInterval(-need + 450),            // covered back to the start (± 7.5 min)
                      Double(pre.count) >= 0.6 * need / 300,                           // at least 60 % of the 5-min readings
                      pre.allSatisfy({ $0.quantity.doubleValue(for: mg) >= config.entryHighBg }) else { return false }
                guard let ref = pre.last(where: { last.startDate.timeIntervalSince($0.startDate) >= 13 * 60 }) else { return false }
                let dt = last.startDate.timeIntervalSince(ref.startDate) / 60
                return dt > 0 && (last.quantity.doubleValue(for: mg) - ref.quantity.doubleValue(for: mg)) / dt > config.entryHighTrendMin
            }
            gatedCarbs = input.carbs.map { c in
                let s = c.entryDate   // the gate reads glucose up to when the entry was made
                guard s <= now, now.timeIntervalSince(s) <= win, gated(s) else { return c }
                entryHighActive = true
                var c2 = c
                if config.entryHighAbsorptionMin > 0 { c2.absorptionTime = Swift.min(c.absorptionTime ?? TimeInterval(3 * 3600), config.entryHighAbsorptionMin * 60) }
                if config.entryHighCarbScale != 1 { c2.quantity = LoopQuantity(unit: .gram, doubleValue: c.quantity.doubleValue(for: .gram) * config.entryHighCarbScale) }
                return c2
            }
        }
        // C48c: credit carbs already eaten - a late entry on a rise is moved back to the trough before it.
        if config.entryBackdateMinutes > 0, input.glucose.count > 3 {
            let mg = LoopUnit.milligramsPerDeciliter, look = config.entryBackdateMinutes * 60
            gatedCarbs = gatedCarbs.map { c in
                let e = c.entryDate
                let pre = input.glucose.filter { $0.startDate >= e.addingTimeInterval(-look - 150) && $0.startDate <= e.addingTimeInterval(150) }
                guard let last = pre.last, last.quantity.doubleValue(for: mg) > config.entryBackdateBg,
                      let ref = pre.last(where: { last.startDate.timeIntervalSince($0.startDate) >= 13 * 60 }),
                      last.quantity.doubleValue(for: mg) > ref.quantity.doubleValue(for: mg),
                      let trough = pre.min(by: { $0.quantity.doubleValue(for: mg) < $1.quantity.doubleValue(for: mg) }),
                      trough.startDate < c.startDate,
                      trough.startDate >= Swift.max(input.sensitivity.first?.startDate ?? .distantFuture, input.carbRatio.first?.startDate ?? .distantFuture)   // the schedules must cover the new meal time
                else { return c }
                var c2 = c; c2.startDate = trough.startDate; return c2
            }
            gatedCarbs.sort { $0.startDate < $1.startDate }   // the carb math expects entries in meal-time order
        }
        let effectiveInput = PredictionInput(
            glucose: input.glucose,
            doses: input.doses,
            carbs: gatedCarbs,
            basal: input.basal,
            sensitivity: dampedSensitivity,
            carbRatio: input.carbRatio,
            target: dampedTarget
        )

        // Phase-1 decomposition: when `isfBoostActiveOnly` is on, pass the
        // UNBOOSTED schedule as `scheduleBaselineSensitivity` so the
        // EGP-credit term (negative netBasalUnits — implicit endogenous
        // glucose production from suspending below scheduled basal) keeps
        // using the scheduled ISF, while the dose-rec and active-insulin
        // glucose-effect use the boosted `effectiveSensitivity`. When the
        // step has no boost (effectiveSensitivity == input.sensitivity by
        // content), Phase 1's decomposed formula is bit-identical to legacy.
        // The post-low ISF reduction is also a boost-active case: hold EGP at
        // the scheduled ISF (physicalDelivery split) so the reduction scales
        // ONLY the active-insulin term — never amplifies the sub-basal EGP
        // credit (per the asym-IRC low-side "preserve EGP separately" design).
        // The glucose-level ISF factor is NOT a boost-active case: it estimates a sustained whole-body sensitivity change, so it rescales
        // the schedule like the needs dial (classic split). Under the physical split, scheduled basal itself carried a
        // (f − 1)·ISF·volume effect against an unscaled EGP credit: a sensitive factor made Loop forecast a fall from
        // ordinary basal and suspend (pinned f = 1.25: mean 203 vs 170 for plain ISF × 1.25, 23 donors, 2026-10-29).
        let postlowActive = abs(extraISFMultiplier * dampFactor - extraISFMultiplier) > 1e-12 || descentDamp
        let scheduleBaseline: [AbsoluteScheduleValue<LoopQuantity>]? =
            (isfBoostActiveOnly || postlowActive) ? input.sensitivity : nil
        // Phase-2: with `egpPhysicalDecomposition`, the active-insulin term is
        // computed over PHYSICAL delivered insulin (volume) rather than
        // net-basal-units, so an active-ISF boost amplifies real insulin even
        // when delivery is below scheduled basal. Only meaningful alongside
        // isfBoostActiveOnly (a non-nil scheduleBaseline). Default keeps the
        // classic net-basal-units split.
        let decomposition: SensitivityDecomposition =
            ((egpPhysicalDecomposition && isfBoostActiveOnly) || postlowActive) ? .physicalDelivery : .netBasalUnits
        // start = last glucose + processing delay, so the momentum/RC windows now-anchor
        // like deployed Loop main (see EvalConfig.momentumProcessingDelay).
        let predStart = loopEvalPredictionStart(t: t, glucose: effectiveInput.glucose, config: config)
        // Hoist computed args to locals so the generatePrediction call stays under the
        // Swift type-checker's complexity heuristic (adding gradualTransitionsThreshold
        // tipped it into "unable to type-check in reasonable time").
        let clampTarget: [AbsoluteScheduleValue<ClosedRange<LoopQuantity>>]? =
            (config.useIntegralRC && config.useIntegralRCClamp) ? effectiveInput.target : nil
        let rcRetroInterval: TimeInterval? = config.rcRetrospectionMinutes.map { $0 * 60 }
        let rcEffDuration: TimeInterval? = config.rcEffectDurationMinutes.map { $0 * 60 }
        let absorbOverrun: Double = config.adaptiveCarbAbsorption ? 1.0 : config.carbAbsorptionOverrun
        let maxAbsorbOverrun: Double = config.carbAbsorptionOverrun
        let momProjDuration: TimeInterval = config.momentumProjectionMinutes * 60
        let momDataIntervalSec: TimeInterval = config.momentumDataIntervalMinutes * 60
        func predictWith(_ predDoses: [EvalInsulinDose], _ iceDoses: [EvalInsulinDose]?) -> LoopPrediction<EvalCarbEntry> {
        return LoopAlgorithm.generatePrediction(
            start: predStart,
            glucoseHistory: effectiveInput.glucose,
            doses: predDoses,
            carbEntries: effectiveInput.carbs,
            basal: effectiveInput.basal,
            sensitivity: effectiveInput.sensitivity,
            scheduleBaselineSensitivity: scheduleBaseline,
            sensitivityDecomposition: decomposition,
            carbRatio: effectiveInput.carbRatio,
            target: clampTarget,
            algorithmEffectsOptions: .all,
            useIntegralRetrospectiveCorrection: config.useIntegralRC,
            ircDropGainScale: config.ircDropGainScale,
            ircRiseGainScale: gatedRiseScale,
            ircLowMemoryScale: config.ircLowMemoryScale,
            ircDropDurationScale: config.ircDropDurationScale,
            ircRiseDurationScale: config.ircRiseDurationScale,
            asymmetricStandardRC: gatedAsymStdRC,
            rcRetrospectionInterval: rcRetroInterval,
            rcEffectDuration: rcEffDuration,
            uamProjectionMinutes: config.uamProjectionMinutes,
            earlyRiseMinutes: config.earlyRiseMinutes,
            earlyRiseGain: config.earlyRiseGain,
            earlyRiseBgLow: config.earlyRiseBgLow,
            earlyRiseBgHigh: config.earlyRiseBgHigh,
            earlyRiseSlopeThreshold: config.earlyRiseSlopeThreshold,
            includingPositiveVelocityAndRC: config.includingPositiveVelocityAndRC,
                useLegacyRCDecay: config.useLegacyRCDecay,
            useMidAbsorptionISF: config.useMidAbsorptionISF,
            carbAbsorptionModel: config.carbAbsorptionModel.model,
            adaptiveCarbAbsorption: config.adaptiveCarbAbsorption,
            initialAbsorptionTimeOverrun: absorbOverrun,
            absorptionTimeOverrun: maxAbsorbOverrun,
            gradualTransitionsThreshold: config.momentumGradualTransitionsThreshold,   // WIRING FIX: was omitted → defaulted to 40 (gate always on), silently ignoring --no-gradual-transitions-gate in the dosing forecast
            momentumVelocityMaximum: momentumCap,
            momentumProjectionDuration: momProjDuration,
            momentumDataInterval: momDataIntervalSec,
            momentumStart: loopEvalMomentumStart(t: t, glucose: effectiveInput.glucose, config: config),
            useAsymmetricMomentum: config.useAsymmetricMomentum,
            momentumAlphaSlow: config.momentumAlphaSlow,
            momentumAlphaFast: config.momentumAlphaFast,
            iceDoses: iceDoses,
            plateauUamMinutes: config.plateauUamMinutes,
            plateauUamGain: config.plateauUamGain,
            fadeRiseMode: config.fadeRiseMode,
            fadeRiseMaxMinutes: config.fadeRiseMaxMinutes

            // NB: `highCorrectionEnabled` / `*RiseGain` / `*EffectDurationMinutes`
            // / `*FastOffVelocity` came from the abandoned
            // `experiment/asymmetric-high-correction` LoopAlgorithm branch.
            // They are still in EvalConfig + CLI flags (dormant) but not
            // wired through here — the canonical `feat/asymmetric-momentum`
            // LoopAlgorithm fork does not accept them. Removing the EvalConfig
            // fields + CLI flags is a separate cleanup.
        )
        }
        let splitIce: [EvalInsulinDose]? = (config.splitCurvePeakMin > 0 && config.splitCurvePart == "ice")
            ? effectiveInput.doses.map { var c = $0; c.insulinType = .custom2; return c } : nil
        var prediction: LoopPrediction<EvalCarbEntry> = predictWith(effectiveInput.doses, splitIce)
        // Curve-split "projection-cob" / "projection-rise": past doses are projected forward on the second curve
        // (custom2) only while carbs are on board / glucose is rising; insulin counteraction keeps the controller
        // curve. Otherwise the controller curve throughout.
        if config.splitCurvePeakMin > 0, config.splitCurvePart.hasPrefix("projection") {
            var on = false
            if config.splitCurvePart == "projection-cob" {
                on = (prediction.activeCarbs ?? 0) > 0
            } else if let last = effectiveInput.glucose.last {
                let mg = LoopUnit.milligramsPerDeciliter
                if let prior = effectiveInput.glucose.last(where: { last.startDate.timeIntervalSince($0.startDate) >= 15 * 60 }),
                   last.startDate.timeIntervalSince(prior.startDate) <= 25 * 60 {
                    on = last.quantity.doubleValue(for: mg) - prior.quantity.doubleValue(for: mg) >= config.splitRiseMgdl
                }
            }
            if on {
                prediction = predictWith(effectiveInput.doses.map { var c = $0; c.insulinType = .custom2; return c }, effectiveInput.doses)
            }
        }

        // Sustained-sensitivity (post-low) forecast SUPPRESSION: a SELECTIVE
        // lows-protector. When a recent low occurred (strong evidence of elevated
        // sensitivity, and the repeat-low/rebound regime), LOWER the forecast so
        // Loop backs off / holds the suspend through the rebound — preventing the
        // redose that drives the next low. Decays linearly over the window
        // (slow-off). Forecast-side, BG-subtraction (EGP-safe, no ISF/EGP coupling).
        var postlowOffset = 0.0
        if config.postlowSuppressMgdl > 0 || config.postlowTrendGain > 0,
           let lastT = effectiveInput.glucose.last?.startDate {
            let windowSec = config.postlowWindowMin * 60.0
            let mgdl = LoopUnit.milligramsPerDeciliter
            var recency = 0.0  // 1 just after a recent low, decaying to 0 over the window
            for s in effectiveInput.glucose.reversed() {
                let age = lastT.timeIntervalSince(s.startDate)
                if age > windowSec { break }
                if s.quantity.doubleValue(for: mgdl) < config.postlowThresholdMgdl {
                    recency = max(0.0, 1.0 - age / windowSec); break
                }
            }
            if recency > 0 {
                // Trend augmentation: current downtrend (causal velocity over the
                // last ~20 min). Suppress MORE when BG is dropping again toward the
                // second low; nothing extra while recovering (velocity ≥ 0).
                var dropRate = 0.0  // mg/dL per minute, positive = dropping
                if config.postlowTrendGain > 0 {
                    let g = effectiveInput.glucose
                    if let last = g.last {
                        let lastV = last.quantity.doubleValue(for: mgdl)
                        // find a sample ~20 min before the last
                        for s in g.reversed() {
                            let dt = last.startDate.timeIntervalSince(s.startDate)
                            if dt >= 20 * 60 {
                                let v = (lastV - s.quantity.doubleValue(for: mgdl)) / (dt / 60.0)
                                dropRate = max(0.0, -v); break
                            }
                        }
                    }
                }
                postlowOffset = -recency * (config.postlowSuppressMgdl
                                            + config.postlowTrendGain * dropRate)
            }
        }

        // Classifier-gated forecast modifier: shift the predicted glucose
        // trajectory by `forecastOffsetMgdl` (+ any post-low suppression) before
        // the dose calc. A true forecast modification — Loop's correction logic
        // and suspend-zone detection both see it. AGENTS.md "modify the forecast,
        // not the dose".
        let totalForecastOffset = forecastOffsetMgdl + postlowOffset
        if abs(totalForecastOffset) > 1e-9 {
            let unit = LoopUnit.milligramsPerDeciliter
            prediction.glucose = prediction.glucose.map { p in
                PredictedGlucoseValue(
                    startDate: p.startDate,
                    quantity: LoopQuantity(unit: unit,
                                           doubleValue: p.quantity.doubleValue(for: unit) + totalForecastOffset)
                )
            }
        }

        // Causal volatility σ5 (EWMA std of the 5-min increment, candidate's own history).
        // Only computed when a σ candidate is on; identity otherwise.
        // NEGATIVE INSULIN DAMPER (C37; Loop and Learn customization, ported verbatim in structure from
        // LoopDataManager.computeNegativeInsulinDamper + LoopAlgorithm.generatePrediction in
        // nextdev_negative_insulin.patch). Loop computes it from the controller's own inputs -- doses, basal schedule,
        // ISF schedule -- so here it reads effectiveInput, the candidate's view, exactly as Loop would.
        if config.negativeInsulinDamper, let latestG = effectiveInput.glucose.last {
            let mgdlU = LoopUnit.milligramsPerDeciliter
            let anchorDate = latestG.startDate
            let cutoff = anchorDate.addingTimeInterval(-config.nidLagMin * 60)
            // Loop's `doses.trimmed(to:)`: doses starting after the cutoff are dropped, basal-type doses are clipped
            // at the cutoff (volume pro-rated), boluses are kept whole.
            var lagged: [EvalInsulinDose] = []
            for d in effectiveInput.doses where d.startDate < cutoff {
                if d.deliveryType == .bolus || d.endDate <= cutoff { lagged.append(d); continue }
                var c = d
                let full = d.endDate.timeIntervalSince(d.startDate)
                c.endDate = cutoff
                c.volume = full > 0 ? d.volume * cutoff.timeIntervalSince(d.startDate) / full : d.volume
                lagged.append(c)
            }
            let nidEffects = lagged.annotated(with: effectiveInput.basal)
                .glucoseEffects(insulinSensitivityHistory: effectiveInput.sensitivity,
                                from: anchorDate.addingTimeInterval(-5 * 60))
            var posDeltaSum = 0.0
            if nidEffects.count > 1 {
                for i in 1..<nidEffects.count {
                    let dlt = nidEffects[i].quantity.doubleValue(for: mgdlU) - nidEffects[i - 1].quantity.doubleValue(for: mgdlU)
                    posDeltaSum += Swift.max(0, dlt)
                }
            }
            if let isfQ = effectiveInput.sensitivity.closestPrior(to: anchorDate)?.value,
               let basalRate = effectiveInput.basal.closestPrior(to: anchorDate)?.value {
                // anchorScale ~ 1 h for rapid-acting adult, ~44 min for the ultra-rapid presets
                let anchorPoint = 0.8 * (therapy.insulinType(at: t).peakActivity / 3600.0) * basalRate * isfQ.doubleValue(for: mgdlU)
                if anchorPoint > 0 {          // a 0 U/h basal segment would make the damper a constant 95 %: Loop disables it
                    let a0 = config.nidAnchorAlpha, ms = config.nidMarginalSlope
                    let lin = (1.0 - a0) / anchorPoint
                    let tp = (1 - ms) / (2 * lin)
                    let alpha: Double
                    if posDeltaSum < tp { alpha = 1 - lin * posDeltaSum }
                    else { let tv = (1 - lin * tp) * tp; alpha = (tv + ms * (posDeltaSum - tp)) / posDeltaSum }
                    let damper = Swift.max(0, 1 - Swift.max(ms, alpha))
                    if damper > 0 {
                        let keep = 1 - damper
                        var damped: [PredictedGlucoseValue] = []
                        damped.reserveCapacity(prediction.glucose.count)
                        var v = 0.0
                        for (i, p) in prediction.glucose.enumerated() {
                            let x = p.quantity.doubleValue(for: mgdlU)
                            if i == 0 { v = x; damped.append(p); continue }
                            let dlt = x - prediction.glucose[i - 1].quantity.doubleValue(for: mgdlU)
                            v += dlt > 0 ? keep * dlt : dlt
                            damped.append(PredictedGlucoseValue(startDate: p.startDate, quantity: LoopQuantity(unit: mgdlU, doubleValue: v)))
                        }
                        prediction.glucose = damped
                    }
                }
            }
        }
        var sigma5 = Double.nan
        if config.sigmaBandK > 0 || config.calmHighAfScale != 1.0 || config.calmHighTargetDelta > 0 || config.runwayFraction > 0 {   // NB: every consumer of sigma5 must be listed here. C31's target shift was added without it,
            // so sigma5 stayed NaN, calmHighActive was never true, and all three cht arms scored
            // EXACTLY 0.000 on both donors -- a silent no-op that looked like a clean negative result.
            let unit = LoopUnit.milligramsPerDeciliter
            // As the shipped package (GlucoseVolatility.sigma5): thin to readings >= 4 min after the last one
            // kept, then the last 60 (~5 h). CORRECTION to what this comment said on 2026-12-15 ("every
            // donor checked reads 0.0 % duplicate CGM in v33 and v35"): that was 40 of 210 donors reported as
            // a pool, and a full screen the next day found 12 donors carrying the signature -- g014 at 19.6 %
            // of readings over its export and 31.6 % over the window its arms were scored on, 10 donors in
            // ice_v35, every close pair under 2 mg/dL apart with none above 5, so duplicates rather than
            // sensor swaps. So we keep the thinning because the package does AND because our inputs need it:
            // it is what makes this sigma5 immune where the Python helper's 5-min snap was not (only 30.7 % of
            // g014's close pairs round into one bucket; `replay_inputs.sigma5` understated sigma5 by 5.4 %
            // there until it was thinned to match, 2026-12-16). Decision-time duplication is a separate
            // defect, fixed at ETL v41.
            var thinned: [EvalGlucoseSample] = []
            for s in effectiveInput.glucose {
                if let last = thinned.last, s.startDate.timeIntervalSince(last.startDate) < 240 { continue }
                thinned.append(s)
            }
            let g = thinned.suffix(60)
            let floorVar = 2.0 * config.sigmaNoiseMgdl * config.sigmaNoiseMgdl
            var v = Double.nan
            var nInc = 0.0            // valid increments since the start of the window or the last gap
            var prev: (Date, Double)? = nil
            for s in g {
                let bg = s.quantity.doubleValue(for: unit)
                if let (pt, pbg) = prev {
                    let dtMin = s.startDate.timeIntervalSince(pt) / 60.0
                    if dtMin > 2.0 && dtMin <= 7.0 {
                        let d5 = (bg - pbg) * (5.0 / dtMin)
                        v = v.isNaN ? max(d5 * d5, floorVar) : max(config.sigmaEwmaLambda * v + (1 - config.sigmaEwmaLambda) * d5 * d5, floorVar)
                        nInc += 1
                    } else if dtMin > 7.0 {
                        v = Double.nan       // gap: restart the estimator
                        nInc = 0
                    }
                }
                prev = (s.startDate, bg)
            }
            sigma5 = v.isNaN ? sqrt(floorVar) : sqrt(v)
            // Cold-start prior: a restarted estimator reads calm on one or two quiet increments. Pull it up toward
            // the prior until an hour of continuous data has accrued; never pull it down.
            if config.sigmaPrior > 0 {
                let p2 = config.sigmaPrior * config.sigmaPrior
                if v.isNaN { sigma5 = Swift.max(sigma5, config.sigmaPrior) }
                else if v < p2 {
                    let w = Swift.max(0, 1 - nInc / Swift.max(1, config.sigmaPriorSteps))
                    sigma5 = sqrt(w * p2 + (1 - w) * v)
                }
            }
        }
        // σ-widened LOWER band: lower each predicted point at τ min by k·σ5·(τ/5)^H up to
        // the horizon, tapering to 0 by taper — the eventual BG is untouched, the
        // predicted MINIMUM (min-guard / suspend logic) sees the volatility.
        // C33: descent-off-a-high gate. The band fires on STATE rather than on sigma's level.
        var descentAllowed = true
        if config.sigmaBandDescentGate {
            descentAllowed = false
            if let lastG = effectiveInput.glucose.last {
                let mg = LoopUnit.milligramsPerDeciliter
                let bgNow = lastG.quantity.doubleValue(for: mg)
                let windowSec = config.descentWindowMin * 60.0
                var sawHigh = false, haveSlope = false, slope = 0.0
                for sm in effectiveInput.glucose.reversed() {
                    let age = lastG.startDate.timeIntervalSince(sm.startDate)
                    if age <= windowSec, sm.quantity.doubleValue(for: mg) >= config.descentHighBgMin { sawHigh = true }
                    if !haveSlope, age >= 3600 {
                        slope = (bgNow - sm.quantity.doubleValue(for: mg)) / (age / 60.0); haveSlope = true
                    }
                    if age > windowSec, haveSlope { break }
                }
                descentAllowed = sawHigh && haveSlope && slope <= config.descentSlopeMax
            }
        }
        // Runway reserve (C40): how much extra correction suspending basal could still take back.
        // Uses the forecast before the sigma band lowers it (the band term here is its own).
        var runwayDelta = 0.0
        // COB gate: open up to runwayCobMaxG g, then fade out linearly over runwayCobFadeG g (0 = close at once).
        let runwayCob = prediction.activeCarbs ?? 0
        let runwayCobScale = !config.runwayCobGate || runwayCob <= config.runwayCobMaxG ? 1.0
            : config.runwayCobFadeG > 0 ? Swift.max(0, 1 - (runwayCob - config.runwayCobMaxG) / config.runwayCobFadeG) : 0.0
        if config.runwayFraction > 0, sigma5.isFinite, runwayCobScale > 0, !(config.postExerciseRunwayOff && postExerciseActive),
           let t0 = prediction.glucose.first?.startDate,
           let eventual = prediction.glucose.last?.quantity.doubleValue(for: .milligramsPerDeciliter) {
            let mg = LoopUnit.milligramsPerDeciliter
            let bgNow = effectiveInput.glucose.last?.quantity.doubleValue(for: mg) ?? eventual
            let isf = (effectiveInput.sensitivity.last(where: { $0.startDate <= t }) ?? effectiveInput.sensitivity.first)?
                .value.doubleValue(for: mg) ?? 0
            let basal = (effectiveInput.basal.last(where: { $0.startDate <= t }) ?? effectiveInput.basal.first)?.value ?? 0
            let tr = (effectiveInput.target.last(where: { $0.startDate <= t }) ?? effectiveInput.target.first)?.value
            let theta = therapy.suspendThreshold(at: t)?.doubleValue(for: mg) ?? 70.0
            if bgNow >= config.runwayBgMin, isf > 0, let tr = tr {
                let tMid = 0.5 * (tr.lowerBound.doubleValue(for: mg) + tr.upperBound.doubleValue(for: mg))
                let excess = Swift.max(0, eventual - tMid)      // Loop's own correction, in mg/dL at completion
                let model = therapy.insulinType(at: t).model
                func delivered(_ min: Double) -> Double {
                    min <= 0 ? 0 : Swift.max(0, Swift.min(1, 1 - model.percentEffectRemaining(at: min * 60)))
                }
                var eMin = Double.infinity
                var withheld = 0.0          // U·fraction of basal withheld from t0 that has acted by tau
                var lastTau = 0.0
                for p in prediction.glucose {
                    let tau = p.startDate.timeIntervalSince(t0) / 60.0
                    if tau <= 0 { continue }
                    if tau > config.runwayHorizonMin { break }
                    // withheld(tau) = basal/60 · ∫0^tau delivered(u) du, midpoint rule on the forecast grid
                    let mid = 0.5 * (tau + lastTau)
                    withheld += basal / 60.0 * delivered(mid) * (tau - lastTau)
                    lastTau = tau
                    let d = delivered(tau)
                    guard d > 0.05 else { continue }
                    let path = p.quantity.doubleValue(for: mg) - excess * d
                        - config.runwayZ * sigma5 * pow(Swift.max(tau, 5) / 5, config.sigmaScalingH)
                    eMin = Swift.min(eMin, (path + isf * withheld - theta) / (isf * d))
                }
                if eMin.isFinite {
                    runwayDelta = runwayCobScale * Swift.min(config.runwayMaxMgdl, config.runwayFraction * isf * Swift.max(0, eMin))
                }
            }
        }
        // Control-IQ reference trigger: the 30-min point of the forecast, read before any σ band.
        let pred30: Double = {
            guard config.autoBolusPred30Min > 0, let t0 = prediction.glucose.first?.startDate else { return .nan }
            return prediction.glucose.first(where: { $0.startDate.timeIntervalSince(t0) >= 30 * 60 })?
                .quantity.doubleValue(for: LoopUnit.milligramsPerDeciliter) ?? .nan
        }()
        let sigmaBandAllowed = (!config.sigmaBandCobGate || (prediction.activeCarbs ?? 0) <= 0) && descentAllowed
        var guardPrediction: [PredictedGlucoseValue]? = nil   // guard-only band: the banded curve, for the guard alone
        var bandDepthOut = 0.0   // trace: the band's depth at its horizon, mg/dL (0 = not applied; gr2 bandDepth)
        if config.sigmaBandK > 0, sigmaBandAllowed, sigma5.isFinite || config.sigmaBandFixedSigma > 0,
           let t0 = prediction.glucose.first?.startDate {
            let unbandedGlucose = prediction.glucose
            let unit = LoopUnit.milligramsPerDeciliter
            let hz = config.sigmaBandHorizonMin, tp = max(config.sigmaBandTaperMin, hz + 1)
            let sHz = pow(max(hz, 5.0) / 5.0, config.sigmaScalingH)
            do {
                let sb = config.sigmaBandFixedSigma > 0 ? config.sigmaBandFixedSigma : sigma5
                bandDepthOut = config.sigmaBandK * (config.sigmaBandBaseline > 0 ? Swift.max(0, sb - config.sigmaBandBaseline) : sb) * sHz
            }
            prediction.glucose = prediction.glucose.map { p in
                let tau = p.startDate.timeIntervalSince(t0) / 60.0
                var s = 0.0
                if tau <= 0 { s = 0 }
                else if tau <= hz { s = pow(max(tau, 5.0) / 5.0, config.sigmaScalingH) }
                else if tau < tp { s = sHz * (tp - tau) / (tp - hz) }
                // Baseline-relative when sigmaBandBaseline > 0: the band opens only above the
                // donor's own typical volatility, so it carries no per-donor level offset.
                let sigBase = config.sigmaBandFixedSigma > 0 ? config.sigmaBandFixedSigma : sigma5
                let sigEff = config.sigmaBandBaseline > 0
                    ? Swift.max(0, sigBase - config.sigmaBandBaseline) : sigBase
                let off = -config.sigmaBandK * sigEff * s
                return PredictedGlucoseValue(startDate: p.startDate,
                                             quantity: LoopQuantity(unit: unit, doubleValue: p.quantity.doubleValue(for: unit) + off))
            }
            if config.sigmaBandGuardOnly {
                // Tail question → guard; point question → dose. Hand the banded curve to the guard and
                // put the median forecast back for the correction (and for the trace's eventualBG).
                guardPrediction = prediction.glucose
                prediction.glucose = unbandedGlucose
            }
        }

        // Application factor: flat config value (default 0.4), or glucose-based
        // (GBAF) ramp keyed on the current BG (latest glucose at/before t).
        let mgdl = LoopUnit.milligramsPerDeciliter
        let curBG = effectiveInput.glucose.last?.quantity.doubleValue(for: mgdl)
            ?? prediction.glucose.first?.quantity.doubleValue(for: mgdl) ?? 0
        var appFactor = config.applicationFactor
        if config.glucoseBasedApplicationFactor {
            var keyBG = curBG
            // Forecast-keyed GBAF: act on a rising/high FORECAST even when current BG is
            // still low-normal — but ONLY when the predicted minimum stays >= the guard,
            // so we never lift the throttle into a predicted dip (momentum/RC-inflated
            // rebound). keyBG = max(currentBG, eventualBG).
            if config.gbafForecastKeyed {
                let eventualBG = prediction.glucose.last?.quantity.doubleValue(for: mgdl) ?? curBG
                let predMin = prediction.glucose.map { $0.quantity.doubleValue(for: mgdl) }.min() ?? curBG
                if predMin >= config.gbafForecastMinGuard {
                    keyBG = Swift.max(curBG, eventualBG)
                }
            }
            appFactor = EvaluationEngine.glucoseBasedApplicationFactor(
                currentBG: keyBG,
                lowAnchor: config.gbafLowAnchor, highAnchor: config.gbafHighAnchor,
                factorLow: config.gbafFactorLow, factorHigh: config.gbafFactorHigh)
        }
        // Dynamic ISF (continuous): scale the sensitivity used for DOSE SIZING by a
        // linear ramp of current BG (1 at/below lowAnchor → multHigh at/above highAnchor).
        // multHigh < 1 ⇒ more insulin per mg/dL of correction when BG is high (insulin
        // resistance rises with glycemia). The forecast's ISF is unchanged.
        var doseInput = effectiveInput
        if abs(config.dynIsfMultHigh - 1.0) > 1e-9 {
            let span = Swift.max(1.0, config.dynIsfHighAnchor - config.dynIsfLowAnchor)
            let frac = Swift.max(0, Swift.min(1, (curBG - config.dynIsfLowAnchor) / span))
            let g = 1.0 + (config.dynIsfMultHigh - 1.0) * frac
            doseInput = PredictionInput(
                glucose: effectiveInput.glucose,
                doses: effectiveInput.doses,
                carbs: effectiveInput.carbs,
                basal: effectiveInput.basal,
                sensitivity: effectiveInput.sensitivity.map {
                    AbsoluteScheduleValue(startDate: $0.startDate, endDate: $0.endDate,
                        value: LoopQuantity(unit: mgdl, doubleValue: $0.value.doubleValue(for: mgdl) * g))
                },
                carbRatio: effectiveInput.carbRatio,
                target: effectiveInput.target
            )
        }
        // Deployed multiplies the (possibly GBAF) application factor by
        // timeBasedDoseApplicationFactor = min(1, timeSinceLastCompletedLoop/5min)
        // (LoopDataManager ~873): sub-5-min loops after a COMPLETED one dose
        // proportionally less. Known divergence: deployed's maxAutomaticBolus uses
        // the UNSCALED factor (maxBolus x min(AF,1)) while our package caps on the
        // scaled one - only visible on saturated sub-5-min retries, accepted.
        appFactor *= timeBasedAFScale
        // Calm-high licence: a high with low volatility takes a larger application factor.
        var calmHighAllowed = !config.calmHighCobGate || (prediction.activeCarbs ?? 0) <= 0
        // Trend gate: a high that is already coming down does not need the licence — and the calm
        // gate does not exclude it, because a steady fall reads as moderate σ5. Trailing 30-min
        // slope from the candidate's own glucose (causal).
        if calmHighAllowed, config.calmHighMinSlope.isFinite {
            let g = effectiveInput.glucose
            var slope = Double.nan
            if let last = g.last {
                let window = last.startDate.addingTimeInterval(-30 * 60 - 150)
                if let first = g.first(where: { $0.startDate >= window }) {
                    let dtMin = last.startDate.timeIntervalSince(first.startDate) / 60.0
                    if dtMin >= 20.0 {
                        slope = (last.quantity.doubleValue(for: mgdl)
                                 - first.quantity.doubleValue(for: mgdl)) / dtMin
                    }
                }
            }
            calmHighAllowed = slope.isFinite && slope >= config.calmHighMinSlope
        }
        let calmHighActive = calmHighAllowed && sigma5.isFinite
            && curBG >= config.calmHighBgMin && sigma5 <= config.calmHighSigmaMax
        if config.calmHighAfScale != 1.0, calmHighActive {
            appFactor = min(1.0, appFactor * config.calmHighAfScale)
        }
        if config.entryHighAfScale != 1.0, entryHighActive {
            appFactor = min(1.0, appFactor * config.entryHighAfScale)
        }
        // Control-IQ reference arm: an automatic bolus only when the 30-min forecast exceeds the
        // trigger, and never within the interval after the candidate's last bolus. Output-side by
        // design: it reproduces another system's rule, it is not a candidate mechanism.
        if config.autoBolusPred30Min > 0, !(pred30 > config.autoBolusPred30Min) { appFactor = 0 }
        if config.autoBolusMinIntervalMin > 0, let lastBolus = lastAutoBolusAt,
           t.timeIntervalSince(lastBolus) < config.autoBolusMinIntervalMin * 60 {
            appFactor = 0
        }
        // Calm-high TARGET shift: the temp-basal-reachable form of the same licence. The application
        // factor above only scales an automatic BOLUS, so it is inert on a temp-basal donor (bddp02 and
        // bddp07 issue none). Lowering the correction target enlarges the correction whichever way it is
        // delivered. Suspend threshold untouched — the low guard is unchanged.
        let aimShift = (config.calmHighTargetDelta > 0 && calmHighActive ? config.calmHighTargetDelta : 0) + runwayDelta
        if aimShift > 0 {
            let d = aimShift
            doseInput = PredictionInput(
                glucose: doseInput.glucose, doses: doseInput.doses, carbs: doseInput.carbs,
                basal: doseInput.basal, sensitivity: doseInput.sensitivity,
                carbRatio: doseInput.carbRatio,
                target: doseInput.target.map {
                    let lo = $0.value.lowerBound.doubleValue(for: mgdl)
                    let hi = $0.value.upperBound.doubleValue(for: mgdl)
                    return AbsoluteScheduleValue(
                        startDate: $0.startDate, endDate: $0.endDate,
                        value: LoopQuantity(unit: mgdl, doubleValue: Swift.max(70.0, lo - d))
                            ... LoopQuantity(unit: mgdl, doubleValue: Swift.max(80.0, hi - d)))
                })
        }
        // Rise-gated low gate (780G meal detection): while glucose rises steadily, the predicted
        // minimum may sit up to lowGateRiseDrop below the correction-range floor before the automatic
        // bolus is gated off, never below the suspend threshold. The forecast and the suspend guard
        // are unchanged; only the bolus gate loosens.
        var riseLowGate: Double? = nil
        if config.lowGateRiseDrop > 0, curBG >= config.lowGateRiseBgMin, let last = effectiveInput.glucose.last,
           let floor = doseInput.target.last(where: { $0.startDate <= t })?.value.lowerBound.doubleValue(for: mgdl) {
            let window = last.startDate.addingTimeInterval(-30 * 60 - 150)
            if let first = effectiveInput.glucose.first(where: { $0.startDate >= window }) {
                let dtMin = last.startDate.timeIntervalSince(first.startDate) / 60.0
                if dtMin >= 20.0, (last.quantity.doubleValue(for: mgdl) - first.quantity.doubleValue(for: mgdl)) / dtMin
                    >= config.lowGateRiseSlope {
                    let theta = therapy.suspendThreshold(at: t)?.doubleValue(for: mgdl) ?? 70.0
                    riseLowGate = Swift.max(theta, floor - config.lowGateRiseDrop)
                }
            }
        }
        let doseRec = EvaluationEngine.computeDoseRecommendation(
            prediction: prediction,
            at: t,
            input: doseInput,
            suspendThreshold: therapy.suspendThreshold(at: t),
            maxBolus: therapy.maxBolus(at: t),
            maxBasalRate: therapy.maxBasalRate(at: t),
            insulinType: (config.splitCurvePeakMin > 0 && config.splitCurvePart == "correction") ? .custom2 : therapy.insulinType(at: t),
            evalStep: config.evalStep,
            applicationFactor: appFactor,
            softLowGate: config.softLowGate,
            guardPrediction: guardPrediction,
            basalLockBg: config.basalLockBg,
            lowGateThreshold: riseLowGate ?? config.lowGateThresholdMgdl,
            uncertaintyCap: config.uncertaintyCapEnabled
                ? (k: config.uncertaintyK, fmax: config.uncertaintyFmax, low: config.uncertaintyLow,
                   sensitivityAdjustFactor: config.uncertaintyDecoupleSensitivityAdjust ? sensitivityAdjustFactor : 1.0)
                : nil,
            bolusIncrement: config.bolusIncrement,
            tempBasalIncrement: config.tempBasalIncrement,
            useMidAbsorptionISF: config.useMidAbsorptionISF,
            useTempBasalStrategy: config.useTempBasalStrategy,
            basalOverrideActive: OverrideWindow.resolved(therapy.overrideWindows, at: t).contains {
                $0.start <= t && t < $0.end && ($0.factor ?? 1.0) != 1.0
            },
            correctionAnchor: config.anchorsCorrectionAtFirstGlucose ? nil : predStart
        )
        let fixture: Data? = config.algorithmInputExportDir == nil ? nil : algorithmInputFixtureJSON(
            t: t, predictionStart: predStart, input: effectiveInput, config: config, therapy: therapy,
            applicationFactor: appFactor, prediction: prediction, bolus: doseRec?.bolus ?? 0,
            tempRate: doseRec?.tempBasalRate ?? 0, deltaU: doseRec?.deltaU ?? 0, tempAction: doseRec?.tempAction ?? "set",
            scheduledSensitivity: input.sensitivity, isfMultiplier: effExtraISF)
        return (
            dose: doseRec?.deltaU ?? 0,
            bolus: doseRec?.bolus ?? 0,
            tempRate: doseRec?.tempBasalRate ?? 0,
            prediction: prediction,
            manualBolusRec: doseRec?.manualBolusRec ?? 0,
            tempAction: doseRec?.tempAction ?? "set",
            fixture: fixture,
            runwayShift: runwayDelta,
            postlowRiseCut: postlowRiseCutOut,
            bandDepth: bandDepthOut
        )
    }

    /// Insulin-needs scaling of a step's schedules: basal x n, carb ratio / n (ISF is scaled through
    /// extraISFMultiplier). n == 1 returns the input unchanged.
    static func scaledNeeds(_ i: PredictionInput, _ n: Double) -> PredictionInput {
        guard n != 1 else { return i }
        return PredictionInput(
            glucose: i.glucose, doses: i.doses, carbs: i.carbs,
            basal: i.basal.map { AbsoluteScheduleValue(startDate: $0.startDate, endDate: $0.endDate, value: $0.value * n) },
            sensitivity: i.sensitivity,
            carbRatio: i.carbRatio.map { AbsoluteScheduleValue(startDate: $0.startDate, endDate: $0.endDate, value: $0.value / n) },
            target: i.target)
    }

    /// Find the index of the glucose sample closest to `t` (binary-search).
    static func bestGlucoseIndex(at t: Date, in samples: [EvalGlucoseSample]) -> Int {
        var lo = 0, hi = samples.count - 1
        while lo < hi {
            let mid = (lo + hi) / 2
            if samples[mid].startDate < t { lo = mid + 1 } else { hi = mid }
        }
        return min(max(lo, 0), samples.count - 1)
    }

    /// Largest index with `samples[idx].startDate <= t`; if none, returns 0.
    /// Differs from `bestGlucoseIndex` (which returns the *first* sample at
    /// or after t). For the closed-loop trace writer, the "past sample" is
    /// what carries advanced counter perturbations; the "next future"
    /// sample may sit in an unprocessed CGM gap and still hold its
    /// un-advanced original value.
    static func latestGlucoseIndex(at t: Date, in samples: [EvalGlucoseSample]) -> Int {
        guard !samples.isEmpty else { return 0 }
        if samples[0].startDate > t { return 0 }
        var lo = 0, hi = samples.count - 1
        while lo < hi {
            let mid = (lo + hi + 1) / 2  // upper bisect
            if samples[mid].startDate <= t { lo = mid } else { hi = mid - 1 }
        }
        return lo
    }

    /// Doses read for the slow RC seed beyond its glucose window, hours: the insulin acting at the window's start.
    public static let slowRcSeedInsulinExtraHours = 8.0

    /// The slow RC residuals as LoopAlgorithm.slowRetrospectiveCorrectionLevel reads them: each counteraction interval
    /// ending within `window` before `now`, less the dynamic carb effect over the 5-min carb step ending at or before its
    /// end, as change per 5 min. `input` must hold the carbs that explain the window.
    static func slowRcResiduals(effects: LoopAlgorithmEffects<EvalCarbEntry>, input: PredictionInput,
                                absorption: CarbAbsorptionComputable, now: Date, window: TimeInterval)
        -> [(end: Date, r: Double, duration: TimeInterval)] {
        let unit = LoopUnit.milligramsPerDeciliter
        let carbEffects = effects.carbStatus.dynamicGlucoseEffects(
            from: now.addingTimeInterval(-window - 300), carbRatios: input.carbRatio,
            insulinSensitivities: input.sensitivity, absorptionModel: absorption)
        var out: [(end: Date, r: Double, duration: TimeInterval)] = []
        var k = carbEffects.startIndex
        for ice in effects.insulinCounteraction where now.timeIntervalSince(ice.endDate) < window && ice.endDate <= now {
            let duration = ice.endDate.timeIntervalSince(ice.startDate)
            guard duration > 0 else { continue }
            while k + 1 < carbEffects.endIndex && carbEffects[k + 1].startDate <= ice.endDate.addingTimeInterval(1) { k += 1 }
            var carb = 0.0
            if k > carbEffects.startIndex && carbEffects[k].startDate <= ice.endDate.addingTimeInterval(1) {
                carb = carbEffects[k].quantity.doubleValue(for: unit) - carbEffects[k - 1].quantity.doubleValue(for: unit)
            }
            let change = ice.effect.quantity.doubleValue(for: unit)
            guard change.isFinite, carb.isFinite else { continue }
            out.append((ice.endDate, (change - carb) * 300 / duration, duration))
        }
        return out
    }

    /// Merge two sorted dose arrays in O(N+M).
    /// Cap CGM samples at the sensor's report ceiling (Dexcom G6/G7 = 400 mg/dL;
    /// Libre similar). Real-world CGMs peg at this ceiling — the controller
    /// ISO8601 (no fractional seconds) for the FORECAST_COMPONENT_DUMP date filter.
    nonisolated(unsafe) fileprivate static let isoNoFrac: ISO8601DateFormatter = {
        let f = ISO8601DateFormatter(); f.formatOptions = [.withInternetDateTime]; return f
    }()

    /// never sees BG above it — so the sim mirrors that for fairness across
    /// algorithms. Counter trajectory and outcome scoring use uncapped values.
    fileprivate static func capGlucoseToSensor(
        _ samples: [EvalGlucoseSample],
        capMgdl: Double,
        unit: LoopUnit
    ) -> [EvalGlucoseSample] {
        samples.map { s in
            let v = s.quantity.doubleValue(for: unit)
            if v <= capMgdl { return s }
            return EvalGlucoseSample(
                startDate: s.startDate,
                quantity: LoopQuantity(unit: unit, doubleValue: capMgdl),
                provenanceIdentifier: s.provenanceIdentifier,
                isDisplayOnly: s.isDisplayOnly,
                wasUserEntered: s.wasUserEntered,
                condition: s.condition,
                trendRate: s.trendRate,
                receivedDate: s.receivedDate
            )
        }
    }

    private static func mergeSorted(_ a: [EvalInsulinDose], _ b: [EvalInsulinDose]) -> [EvalInsulinDose] {
        if b.isEmpty { return a }
        if a.isEmpty { return b }
        var out: [EvalInsulinDose] = []
        out.reserveCapacity(a.count + b.count)
        var i = 0, j = 0
        while i < a.count && j < b.count {
            if a[i].startDate <= b[j].startDate {
                out.append(a[i]); i += 1
            } else {
                out.append(b[j]); j += 1
            }
        }
        while i < a.count { out.append(a[i]); i += 1 }
        while j < b.count { out.append(b[j]); j += 1 }
        return out
    }
}

