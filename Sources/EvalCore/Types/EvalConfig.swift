// EvalConfig.swift — configuration for an evaluation run

import Foundation
import LoopAlgorithm

/// Configuration parameters for a Loop prediction evaluation sweep.
public struct EvalConfig: Codable, Sendable {
    /// CGM→loop processing delay (seconds). Deployed Loop `main` runs the loop a few
    /// seconds AFTER a CGM sample arrives and anchors its momentum window to wall-clock
    /// `now` (`GlucoseStore.getRecentMomentumEffect(for: now())` → `[now − 15min, …]`),
    /// which excludes the sample exactly one interval before the latest one. The
    /// LoopAlgorithm package instead anchors the momentum/RC windows to the forecast
    /// `start`; passing `start = lastGlucose + this delay` reproduces the deployed
    /// now-anchoring (the forecast itself stays anchored to `latestGlucose`, so its
    /// values are unaffected — only the windows shift). See getRecentMomentumEffect.
    public static let momentumProcessingDelay: TimeInterval = 7

    /// Whether the evaluation instant `t` IS the controller's real decision timestamp.
    ///
    /// `momentumProcessingDelay` above is an APPROXIMATION of `now`, built by nudging the
    /// latest glucose forward a few seconds. It is only defensible when the true decision
    /// instant is unknown — and it silently degrades as the CGM lags: on the instrumented
    /// rig, whose network feed runs a median 280 s behind (p95 597 s), `lastGlucose + 7 s`
    /// misses `now` by minutes and shifts the momentum/RC windows with it.
    ///
    /// Set true when `t` comes from a recorded `dosingDecision` timestamp (e.g.
    /// forecast-match driven by `--times-csv`), and the real instant is used directly
    /// instead of the approximation. Default false: sim step times follow the CGM cadence,
    /// so the approximation remains the best available estimate and all existing runs
    /// reproduce bit-for-bit.
    ///
    /// Authority is NOT spellable without instants to be authoritative about: the getter is
    /// `stored && !decisionTimeline.isEmpty`, so no caller, decoder or future flag can assert that
    /// zero recorded decisions are the controller's real timestamps. A header-only
    /// `decision_times.csv` (the normal export artifact for a window whose app uploads no
    /// `dosingDecision` — every Trio window, and 12 of 25 switcher donors' Loop windows) used to
    /// set this true with an empty timeline: the cadence correctly fell back to the CGM grid while
    /// the engine went on treating CGM sample times as decision instants, anchoring momentum and RC
    /// on them instead of `lastGlucose+7s`. It asserted a false fact about the data rather than
    /// merely dropping an effect, and the refusal guard beside it — "all recorded decisions are
    /// no-dose-guard" — could not fire on "no recorded decisions at all" (trio, 2026-12-16).
    public var decisionTimesAreAuthoritative: Bool {
        get { _decisionTimesAreAuthoritative && !decisionTimeline.isEmpty }
        set { _decisionTimesAreAuthoritative = newValue }
    }
    private var _decisionTimesAreAuthoritative: Bool

    /// Every recorded decision time, sorted (set with `decisionTimesAreAuthoritative`; not encoded).
    /// Loop computes momentum and RC when a new reading arrives and reuses them on cycles that bring
    /// none, so a decision's windows are anchored at the first decision that saw its newest reading.
    public var decisionTimeline: [Date] = []

    /// How often to advance the prediction start (seconds).  Default: 5 min.
    public var evalStep: TimeInterval

    /// Whether to include future-scheduled basal insulin in the dose window.
    /// `SimulateCommand` overrides to `false` by default (clean decision-time
    /// replay); pass `--oracle-future-inputs` for oracle/debug runs.
    public var includeFutureInsulin: Bool

    /// Whether to include future-entered carbs in the per-step input window.
    /// When false, carbs with entryDate > t are excluded (real-time replay).
    /// When true, all carbs whose meal time falls in the window are visible (oracle mode).
    public var includeFutureCarbs: Bool

    /// How far back to look for insulin doses (hours).  Default: 16.
    public var insulinLookbackHours: Double

    /// How far back to look for CGM readings (hours).  Default: 10.
    public var glucoseLookbackHours: Double

    /// Use Integral Retrospective Correction instead of standard RC.
    public var useIntegralRC: Bool

    /// Apply the deployed-LoopKit integral-correction CLAMP to IRC (only meaningful
    /// when `useIntegralRC` is true). Deployed Loop bounds the wound-up integral term
    /// by an ISF×basal-scaled, target-relative window; that clamp was dropped in the
    /// LoopAlgorithm port. ON ⇒ faithful to deployed Loop-main. OFF (default) ⇒ legacy
    /// unclamped IRC, so prior IRC experiments reproduce byte-identical.
    public var useIntegralRCClamp: Bool

    /// Asymmetric IRC gains (only used when `useIntegralRC` is true). `ircDropGainScale`
    /// scales the correction when the discrepancy run is negative (BG dropping faster
    /// than predicted = sensitivity); `ircRiseGainScale` when positive (resistance).
    /// Default 1.0/1.0 == standard symmetric IRC.
    public var ircDropGainScale: Double
    public var ircRiseGainScale: Double
    /// Apply the drop/rise gain scales to STANDARD RC as well (asymmetric standard-RC
    /// candidate for std-RC deployments). Default false == deployed symmetric RC.
    public var asymmetricStandardRC: Bool
    /// IRC low-memory carry ("remember the low"): when > 0, a positive (rebound)
    /// discrepancy run carries the immediately-preceding negative (low) run across
    /// the sign flip instead of resetting, scaled by this factor. 0 == off.
    public var ircLowMemoryScale: Double
    /// IRC asymmetric PERSISTENCE ("remember the low longer than the high"): scales how
    /// long the correction lingers in the forecast by discrepancy sign. drop>1 = a
    /// negative-discrepancy (sensitivity) correction turns off slowly/persists; rise<1 =
    /// a positive-discrepancy (resistance) correction turns off fast. 1.0/1.0 == standard.
    public var ircDropDurationScale: Double
    public var ircRiseDurationScale: Double
    /// Cross-cycle SENSITIVE MODE ("remember the low to prevent a SECOND low").
    /// A level R (EWMA of recent NEGATIVE retrospective discrepancies, mg/dL) decays
    /// with time constant `sensitiveModeTauSec` and raises effective ISF by
    /// (1 + sensitiveModeGain · R) on FUTURE cycles — so after a sensitivity event Loop stays
    /// conservative for hours, preventing a delayed second low. Input-side, EGP-safe,
    /// fires on discrepancy SIGN (not BG level). tau=0 or gain=0 == off.
    public var sensitiveModeTauSec: TimeInterval
    public var sensitiveModeGain: Double
    /// SLOW (day-scale) RC, 2026-09-29: a cross-cycle EWMA of the SIGNED per-step discrepancy (ICE minus
    /// modeled carb effect, mg/dL per step -- the residual RC integrates, here over hours to a day instead of
    /// IRC's 3 h / 1 h time constant) mapped to a controller ISF multiplier clamp(1 - gain * level, min, max).
    /// A sustained POSITIVE residual (BG running above the forecast = resistance) lowers ISF; a sustained NEGATIVE
    /// one raises it. Applied like the glucose-level ISF: dose sizing and the forecast's insulin effect both move. tau=0 = off.
    public var slowRcTauSec: TimeInterval
    public var slowRcGain: Double
    public var slowRcMin: Double
    public var slowRcMax: Double
    /// ICE RISE-BOOST ("attack a SUSTAINED, actively-driven high"). The rise side of
    /// the unified ICE-response term: at high BG with sustained POSITIVE trailing ICE
    /// (BG being actively pushed up = a real persistent high, not a resolving spike),
    /// add a POSITIVE forecast offset so Loop doses harder. Offset =
    /// gain · gate(BG) · max(0, trailingICErate − thresh), where gate ramps 0→1 over
    /// [bgLo, bgHi] and trailingICErate (mg/dL/min) is the mean ICE over the last
    /// iceRiseBoostTauSec. Forecast-side (§2 "modify the forecast"); gated to high BG
    /// and persistence so it skips transient/resolving highs (where uniform GBAF
    /// causes lows). gain=0 == off.
    public var iceRiseBoostGain: Double
    public var iceRiseBoostBgLo: Double
    public var iceRiseBoostBgHi: Double
    public var iceRiseBoostTauSec: TimeInterval
    public var iceRiseBoostThresh: Double
    /// Lows-coupling of the rise-boost (the unification): suppress the high-attack
    /// when the SENSITIVE-MODE level R (recent negative-ICE memory) is elevated — i.e.
    /// don't attack a high during a recently-sensitive period (it may flip into a low).
    /// rise-boost ×= max(0, 1 − iceRiseBoostSensSuppress · R). 0 = off (uncoupled).
    public var iceRiseBoostSensSuppress: Double
    /// ISF-fade of the rise-boost: scale the boost gain by how AGGRESSIVELY the
    /// therapy is run, so the high-attack auto-disables as you tighten the lows
    /// budget. gain ×= clamp((isfFadeHi − sensitivityMultiplier)/(isfFadeHi − isfFadeLo), 0, 1)
    /// — full boost at ISF ≤ isfFadeLo (aggressive, budget region), zero at ISF ≥
    /// isfFadeHi (conservative, deep-low region) where the config collapses to pure
    /// smairc. So an ISF sweep traces the UPPER ENVELOPE of smairc and the coupled
    /// rise-boost. isfFadeHi ≤ isfFadeLo == off (no fade, full gain always).
    public var iceRiseBoostIsfFadeLo: Double
    public var iceRiseBoostIsfFadeHi: Double
    /// Pump dose quantization: round the auto-bolus / temp-basal-rate to the pump's
    /// supported increment (real Loop delivers on this grid — e.g. Omnipod 0.05U /
    /// 0.05 U/hr — and drops sub-increment doses; the sim otherwise emits continuous
    /// micro-boluses that never match a real pump). 0 = no rounding (legacy continuous).
    /// Default 0.05 (Omnipod). See project_field_stock_match.
    public var bolusIncrement: Double
    public var tempBasalIncrement: Double
    /// Pump pulse size (U) for quantizing the candidate's BASAL delivery in the
    /// counter. A real pump delivers basal in discrete pulses and a new temp
    /// each cycle cancels the in-progress pulse, so actual deliveredAmount is
    /// floor(rate×time / pulse)×pulse — systematically LESS than rate×time
    /// (field: ~−1.1 U/day). 0 = off (legacy rate×time, over-delivers).
    public var basalPulseQuantum: Double
    /// Candidate correction-range override (mg/dL). When set, the candidate's dose
    /// decision targets this range instead of the profile's; lets us sweep target
    /// midpoint & width independently of ISF. nil = use profile target.
    public var correctionRangeOverrideLow: Double?
    public var correctionRangeOverrideHigh: Double?

    /// Smooth actual CGM with a Kalman filter before comparison (not algorithm input).
    public var kalmanSmoothing: Bool

    /// Run the SIMULATOR (Loop's decision-time glucose input, the counter
    /// trajectory, and the outcome stats) on the ORIGINAL noisy CGM samples while
    /// keeping the smoothed trace for patient-physiology estimation (ICE + the
    /// sensitivity-multiplier m(t)). Requires kalmanSmoothing; no effect with
    /// --no-kalman (already all-raw). Default TRUE: the simulator runs on the
    /// real noisy CGM while physiology stays smoothed. Set false for the legacy
    /// all-smoothed sim.
    public var simRawGlucose: Bool

    /// In-progress temp-basal handling at decision time. true (DEFAULT): treat a temp
    /// still running at the prediction instant as ENDED at t (only the elapsed portion
    /// counts; scheduled resumes after) — this MATCHES deployed Loop-main, which trims
    /// every non-bolus dose to `basalDosingEnd = now()` before forecasting (LoopKit
    /// DoseStore.getGlucoseEffects → DoseEntry.trimmed(to:)). Verified against
    /// LoopWorkspace (Loop main) 2026-08-10. false: project the running temp forward
    /// for its recorded duration — matches the recorded dosingDecision.bgForecast (an
    /// UNTRUNCATED display variant) but NOT Loop's dosing forecast; opt out only to
    /// reproduce that display curve. When a dose carries `tempRate` the truncation is
    /// exact (rate×elapsed, InputWindowBuilder behavior-1) regardless of this flag.
    public var clipInProgressTempBasal: Bool

    /// Loop's user-selected AutomaticDosingStrategy: false = automatic-bolus
    /// (default), true = temp-basal (all correction via 30-min temps, never an
    /// auto-bolus). Deployment-faithful replay for donors whose loop cycles
    /// record recommendations only in recommendedBasal (bddp02/bddp07-class).
    public var useTempBasalStrategy: Bool

    /// Forecast horizons to evaluate, in seconds.
    /// Default: every 30 min from 30 min to 360 min.
    public var horizons: [TimeInterval]

    /// If false, only net negative momentum and RC effects will be used.
    /// Default: true (same as LoopAlgorithm default).
    public var includingPositiveVelocityAndRC: Bool
    /// Emulate Loop-main (pre-#33): step-by-step RC decayEffect instead of the continuous quadratic.
    public var useLegacyRCDecay: Bool = false

    /// Where the dose correction starts reading the forecast. Deployed Loop-main (class 1) corrects from the
    /// forecast's first point, the CGM reading; LoopAlgorithm's run() (class 2, Loop next-dev) from the
    /// prediction start, a few seconds later, so a current reading below the correction range neither gates
    /// the automatic bolus nor suspends. auto = first glucose under class-1 emulation, else prediction start.
    public enum CorrectionAnchor: String, Codable, Sendable { case auto, firstGlucose = "first-glucose", predictionStart = "prediction-start" }
    public var correctionAnchor: CorrectionAnchor = .auto
    /// Class-1 (Loop-main) emulation is on: any of the D1/D2/D5 flags of docs/loop-algo-classes.md.
    public var emulatesLoopMain: Bool { !useMidAbsorptionISF || momentumGradualTransitionsThreshold == nil || useLegacyRCDecay }
    public var anchorsCorrectionAtFirstGlucose: Bool {
        switch correctionAnchor {
        case .firstGlucose: return true
        case .predictionStart: return false
        case .auto: return emulatesLoopMain
        }
    }

    /// Use mid-absorption ISF for insulin effects computation.
    /// Default: true — propagates per-future-time ISF schedule changes into
    /// the BG prediction, which is needed for `--candidate-isf-csv` oracles
    /// to actually affect Loop's forecast (not just the dose-calc sizing).
    public var useMidAbsorptionISF: Bool

    /// Carb absorption model.  Default: .piecewiseLinear.
    public var carbAbsorptionModel: CarbAbsorptionModel

    /// Adaptive carb absorption rate (deployed Loop's `.adaptiveRateNonlinear`):
    /// when observed absorption runs fast, shorten absorption / drop COB faster
    /// (adaptiveAbsorptionRateEnabled=true, initialAbsorptionTimeOverrun=1.0).
    /// Default false = the `.nonlinear` (non-adaptive, overrun 1.5) deployed default.
    public var adaptiveCarbAbsorption: Bool

    /// Carb absorption-time overrun (deployed stock = 1.5; the max/min-rate window is
    /// entered x overrun). Some custom builds ship a different constant — bddp04's field
    /// carb-forecast slope matches 2.0, not 1.5. Behavioral inference knob like GBAF.
    public var carbAbsorptionOverrun: Double = 1.5
    /// Post-exercise mitigation (gr2, 2026-10-29): exercise windows (e.g. exercise-preset overrides). For
    /// postExerciseHours after each window ENDS, ISF × postExerciseIsfMult (through the sensitivity-adjust path, classic split),
    /// fading linearly to 1 over the last postExerciseFadeHours; postExerciseRunwayOff closes the runway there.
    public var exerciseWindows: [DateInterval] = []
    public var postExerciseIsfMult: Double = 1.0
    public var postExerciseHours: Double = 0
    public var postExerciseFadeHours: Double = 0
    public var postExerciseRunwayOff: Bool = false

    /// Path to a carb-revisions overlay JSON (produced by
    /// `analysis/.../reconstruct_carb_history.py`). When set, edited carb entries
    /// are spliced into their time-ordered revision sequences so decision-time
    /// replay sees the carbs exactly as the deployed Loop saw them at each moment
    /// (a user who logs 15g then edits to 45g looks like 15g until the edit time).
    /// nil ⇒ use cached entries as-is (final grams from original entry time).
    public var carbRevisionsPath: String?

    /// Path to a devicestatus-derived override correction-range overlay
    /// (analysis/loopeval_analysis/override_targets.py). Named-preset overrides
    /// ("Sick", "Grazing", …) carry their target range only in devicestatus, not
    /// the NS treatment — this fills the gated override windows' ranges (+multiplier)
    /// so hands-on replay doses to the target Loop actually used. nil ⇒ treatment-
    /// based override targets only (misses named-preset ranges).
    public var overrideTargetsPath: String?

    /// Multiplicative scalar applied to the ISF (sensitivity) timeline before
    /// passing to LoopAlgorithm.  1.0 = use values as-is from Nightscout.
    /// Values > 1.0 → larger ISF → MORE conservative dosing.
    /// Values < 1.0 → smaller ISF → MORE aggressive dosing.
    public var sensitivityMultiplier: Double

    /// Optional 24-element vector of per-local-hour ISF multipliers, applied
    /// on top of `sensitivityMultiplier`. Index = local hour [0, 23]. nil =
    /// no per-hour variation.
    public var sensitivityHourlyMultipliers: [Double]?
    /// Per-local-hour INSULIN-NEEDS multipliers h[0...23] (candidate): basal × h,
    /// CR ÷ h (ISF ÷ h is composed into `sensitivityHourlyMultipliers` by the CLI).
    /// The hourly form of the `--candidate-insulin-needs` dial — a learned circadian
    /// needs schedule. nil = flat.
    public var needsHourlyMultipliers: [Double]?

    /// Local timezone for interpreting hour-of-day for
    /// `sensitivityHourlyMultipliers`. Default: `TimeZone.current`.
    /// Used only where `utcOffsetTimeline` is nil; see `localClock`.
    public var localTimezone: TimeZone

    /// The person's RECORDED UTC offset by interval: rows of `[epoch seconds of the interval's start,
    /// offset MINUTES east of UTC]`, as `therapy.json`'s `utcOffsetTimeline` (ETL v35) carries it and
    /// as the low-response curve already consumes it. When present this, and not `localTimezone`,
    /// decides what local hour it was for the person at each instant -- the only form that answers for
    /// a donor who moved inside the window. nil = one fixed zone (TIDEPOOL-358).
    public var utcOffsetTimeline: [[Double]]?

    /// What local hour it was for the person, built from `utcOffsetTimeline` when there is one and
    /// `localTimezone` otherwise. Build it ONCE outside a loop: the initializer sorts the timeline.
    public var localClock: LocalClock { LocalClock(zone: localTimezone, timeline: utcOffsetTimeline) }

    /// Multiplier applied to carb ratios from Nightscout (default: 1.0).
    public var carbRatioMultiplier: Double

    /// Multiplier applied to basal rates from Nightscout (default: 1.0).
    public var basalRateMultiplier: Double

    /// Lower bound of the in-target BG range (mg/dL). OPR fires when actual BG < targetLow.
    public var targetLow: Double

    /// Upper bound of the in-target BG range (mg/dL). UPR fires when actual BG > targetHigh.
    public var targetHigh: Double

    /// Clinical hypoglycemia threshold (mg/dL). Default: 70.
    public var dangerLow: Double

    /// Clinical hyperglycemia threshold (mg/dL). Default: 180.
    public var dangerHigh: Double

    /// Use asymmetric EMA momentum instead of standard linear regression.
    /// Slow to build positive momentum (alphaSlow), fast to shed it (alphaFast).
    public var useAsymmetricMomentum: Bool

    /// Slow-rise alpha for asymmetric momentum EMA (default 0.15 ≈ 33 min time constant).
    public var momentumAlphaSlow: Double

    /// Fast-drop alpha for asymmetric momentum EMA (default 0.85 ≈ 1 reading response).
    public var momentumAlphaFast: Double

    /// Cap on positive CGM momentum velocity (mg/dL/min). nil = use LoopAlgorithm
    /// default (4.0 mg/dL/min).
    public var positiveVelocityCap: Double?

    /// Momentum projection duration (minutes). Default 15 (LoopAlgorithm). Loop
    /// 3.9.3 / classic LoopKit used 30 — set 30 for 3.9.3-compatible momentum.
    public var momentumProjectionMinutes: Double = 15
    /// Momentum "how far back" — glucose window the momentum slope is fit over (minutes).
    /// Default 15 == GlucoseMath.momentumDataInterval.
    public var momentumDataIntervalMinutes: Double = 15
    /// RC "how far back" — retrospection integration window (minutes). nil ⇒ deployed default (180).
    public var rcRetrospectionMinutes: Double? = nil
    /// RC "how far forward" — correction effect duration / persistence cap (minutes). nil ⇒ deployed default.
    public var rcEffectDurationMinutes: Double? = nil

    /// Momentum gradual-transitions gate: suppress momentum when consecutive CGM
    /// readings jump > this many mg/dL. Default 40 (LoopAlgorithm). nil = no gate
    /// (Loop 3.9.3 / classic LoopKit had no such gate).
    public var momentumGradualTransitionsThreshold: Double? = 40

    /// How long to wait after `interval.start` before the first evaluated
    /// prediction (seconds). Default: `insulinLookbackHours` hours.
    public var evalWarmupHours: Double

    /// Glucose-based application factor (GBAF): when true, the auto-bolus
    /// applicationFactor scales with current BG via a piecewise-linear curve
    /// (factorLow at/below gbafLowAnchor, factorHigh at/above gbafHighAnchor).
    /// More aggressive dosing only when BG is heading high. Default false.
    public var glucoseBasedApplicationFactor: Bool
    public var gbafLowAnchor: Double
    public var gbafHighAnchor: Double
    public var gbafFactorLow: Double
    public var gbafFactorHigh: Double
    /// Forecast-keyed GBAF: key the application-factor ramp on max(currentBG, eventualBG)
    /// instead of currentBG, so Loop acts on a rising/high FORECAST even when current BG is
    /// still low-normal — but only when the predicted minimum is >= gbafForecastMinGuard
    /// (don't lift the throttle into a predicted dip). false = standard current-BG GBAF.
    public var gbafForecastKeyed: Bool
    public var gbafForecastMinGuard: Double
    /// Soft low-gate: replace Loop's hard 'predicted-min < range-floor -> zero auto-bolus'
    /// cliff with a graded ramp from the suspend threshold up to the range floor. false = original cliff.
    public var softLowGate: Bool
    /// Predicted-min cutoff (mg/dL) below which the auto-bolus gate engages. nil = the
    /// correction-range floor (standard Loop). e.g. 80 keeps the full application factor for
    /// predicted minimums down to that value before gating (a step toward the uncertainty cap).
    public var lowGateThresholdMgdl: Double?
    /// IOB-aware manual-bolus passthrough: when true, a real user bolus of `x` units delivered at
    /// real IOB `y` is resized to `x - (z - y)` (clamped to [0, maxBolus]) where `z` is the
    /// counterfactual IOB at that moment — i.e. if the candidate already carries more IOB, the user
    /// would have bolused less (Loop's bolus calc subtracts IOB), and vice versa. false = pass the
    /// real bolus through verbatim (original behavior).
    public var iobAdjustManualBoluses: Bool
    /// Manual-bolus mode: when true, REPLACE each real manual bolus with the candidate
    /// algorithm's OWN recommended manual bolus at that step (full correction vs the
    /// candidate's forecast/IOB/COB, clamped to maxBolus). Self-consistent with the
    /// candidate state, so it avoids the IOB-divergence amplification of the x−(z−y)
    /// resize. Takes precedence over `iobAdjustManualBoluses`. false = use the iobAdjust
    /// (or verbatim) passthrough.
    public var manualBolusFromRecommendation: Bool
    /// Scale applied to the recommended manual bolus in `manualBolusFromRecommendation`
    /// mode: 1.0 = full algo-calculated dose, 0.5 = half. Models deliberate meal
    /// under-bolusing. Ignored unless `manualBolusFromRecommendation` is true.
    public var manualBolusRecScale: Double
    /// UAM projection (minutes): project recent unexplained glucose appearance (ICE minus
    /// modeled carbs) forward as ongoing absorption with a linear taper over this many
    /// minutes. Continuous unannounced-meal forecast term. 0 = off.
    public var uamProjectionMinutes: Double
    /// Early-ascending-limb projection (continuous complement of GBAF). When BG is low-normal
    /// AND rising, project the rise forward as a tapering meal-shaped forecast bump so the
    /// existing dosing logic covers the meal on its ascending limb (not at the peak). Active
    /// only when earlyRiseGain > 0 AND earlyRiseMinutes > 0.
    public var earlyRiseMinutes: Double
    public var earlyRiseGain: Double
    public var earlyRiseBgLow: Double
    public var earlyRiseBgHigh: Double
    public var earlyRiseSlopeThreshold: Double
    /// Dynamic ISF (continuous): the sensitivity used for DOSE SIZING is scaled by a
    /// linear ramp of current BG — g(BG)=1 at/below dynIsfLowAnchor, dynIsfMultHigh at/above
    /// dynIsfHighAnchor. multHigh<1 = more insulin per mg/dL gap when high (insulin
    /// resistance rises with glycemia). 1.0 = off (identity). Forecast ISF unchanged.
    public var dynIsfMultHigh: Double
    public var dynIsfLowAnchor: Double
    public var dynIsfHighAnchor: Double
    /// Uncertainty-bounded dosing cap. When enabled, REPLACES the flat/GBAF application factor
    /// AND the predicted-min bolus gate with a single state-derived cap: deliver the largest dose
    /// such that, for every horizon, the WORST-CASE trajectory (insulin effect amplified by
    /// 1+uncertaintyK) WITH maximum basal suspension stays ≥ the low threshold. A LEVEL cap on
    /// committed IOB (no wind-up), bounded at uncertaintyFmax × nominal need.
    public var uncertaintyCapEnabled: Bool
    /// k: sensitivity-uncertainty multiplier (worst case = insulin effect ×(1+k)). 0 = no buffer.
    public var uncertaintyK: Double
    /// Hard ceiling on the effective application factor (allowed dose / nominal need). Default 1.
    public var uncertaintyFmax: Double
    /// Low threshold (mg/dL) the worst-case-with-suspension must stay above. 0 = use suspendThreshold.
    public var uncertaintyLow: Double
    /// Glucose-level ISF (C14; not oref autosens): sustained-resistance integral action. Scales the dose-sizing AND forecast ISF by
    /// (1 − gain × avg(BG − target) over glucoseLevelIsfWindowMin): BG persistently ABOVE target ⇒ ISF↓
    /// (more insulin, resistant/under-counted-carbs); persistently below ⇒ ISF↑. Multi-hour average
    /// ignores transient rises/rebounds (the discrimination fast IRC lacks). 0 = off. Pairs with the
    /// uncertainty cap (anti-windup bound). Folds into RC eventually; separate effect for now.
    public var glucoseLevelIsfGain: Double
    public var glucoseLevelIsfWindowMin: Double
    public var glucoseLevelIsfMin: Double
    public var glucoseLevelIsfMax: Double
    /// Decouple the uncertainty cap's worst-case ISF from the sensitivity adjustment: the cap hedges
    /// that the resistance estimate could be wrong (insulin as effective as nominal). false = coupled.
    public var uncertaintyDecoupleSensitivityAdjust: Bool

    /// Export the full baseline forecast curve per step (for point-by-point comparison
    /// against field devicestatus predicted.values). Off by default (trace-size).
    public var exportForecastCurve: Bool = false

    /// Directory to write each decision's exact algorithm input to, as a LoopAlgorithm
    /// AlgorithmInputFixture (AlgorithmInputExport.swift). nil = off. Not part of the encoded config.
    public var algorithmInputExportDir: String? = nil

    /// Flat (global) auto-bolus application factor — fraction of the recommended
    /// correction applied per cycle when GBAF is off. Loop default 0.4. The auto-bolus
    /// is FLOORED to the pump increment AFTER this factor (see EvaluationEngine), which
    /// matches real devicestatus auto-boluses (~89% user1 / ~87% user2 exact) — do not
    /// lower this factor to compensate for round-to-nearest, that was a fitting artifact.
    public var applicationFactor: Double

    /// Asymmetric HIGH correction: rise-only BG-addition (positive-discrepancy driven)
    /// with a fast-off velocity gate. Off by default.
    public var highCorrectionEnabled: Bool
    public var highCorrectionRiseGain: Double
    public var highCorrectionEffectDurationMinutes: Double
    public var highCorrectionFastOffVelocity: Double

    /// OpenAPSAdapter knob for the SMB caps (--candidate-oaps-max-smb-min). Every
    /// other oref preference goes in `oapsPrefsJson`.
    /// - `oapsMaxSmbBasalMinutes`: cap on single-SMB size in minutes of
    ///   current basal (maxSMBBasalMinutes and maxUAMSMBBasalMinutes). Default 30.
    public var oapsMaxSmbBasalMinutes: Double?
    /// oref DIA (hours) = `insulin_action_curve`, which oref uses as the insulin
    /// curve END time (profile.dia). The adapter otherwise hardcodes 6; set this
    /// to the user's profile DIA (e.g. 9) so the IOB tail length matches — a too-
    /// short DIA decays IOB too fast (systematically low, proportional to IOB).
    public var oapsDia: Double?
    /// Raw oref preferences JSON (object) MERGED over the adapter's prefs dict
    /// (overrides defaults/knobs) — lets a real user's COMPLETE Trio settings be
    /// supplied verbatim for faithful reproduction (enableSMB flags, min_5m_carbimpact,
    /// maxCOB, weightPercentage, custom peak, etc.). Keys = oref pref keys. The only way to set oref preferences.
    public var oapsPrefsJson: String?
    /// Time-varying dynISF adjustmentFactor schedule as CSV rows "ISO8601,af"
    /// (one per line; header ignored). The adapter, per decision cycle, overrides
    /// prefs["adjustmentFactor"] with the last row whose start <= t (or the first
    /// row for earlier t). Reproduces a user who RE-TUNED AF over the replay period
    /// (config history, like time-varying ISF). Set post-construction; nil = fixed AF.
    public var oapsAfScheduleCSV: String? = nil
    /// Trio override presets as a JSON object: preset name → {"target": mg/dL,
    /// "percentage": 100, "smbIsOff": false, "isfAndCr": true}. Applied to the latest
    /// `TherapyTimeline.orefOverrides` event started by t while within its duration.
    /// A name missing from the map still ends the previous override (Trio semantics)
    /// but applies nothing. nil = overrides off (legacy).
    public var oapsOverridePresets: String? = nil
    /// Apply Trio's AAPS double-exponential glucose smoothing to the oref
    /// candidate's glucose feed (matches Trio's `smoothGlucose`; oref doses on
    /// the smoothed series while NS stores raw). Candidate-only; off = raw.
    public var oapsSmoothGlucose: Bool = false
    /// Pump basal-pulse increment (U) for the oref TDD (Trio floors each
    /// temp-basal segment to the supported pump increment). Omnipod = 0.05;
    /// some pumps deliver 0.025 or 0.1. Detected/set per pump.
    public var oapsPumpPulse: Double = 0.05

    /// Post-low (sustained-sensitivity) forecast suppression: when a recent low
    /// (< postlowThresholdMgdl within postlowWindowMin) occurred, lower the
    /// forecast by up to postlowSuppressMgdl (decaying over the window) so Loop
    /// backs off — a SELECTIVE lows-protector for the repeat-low/rebound regime.
    public var postlowSuppressMgdl: Double
    public var postlowWindowMin: Double
    public var postlowThresholdMgdl: Double
    /// Trend augmentation: within the post-low window, ADD this many mg/dL of
    /// forecast suppression per mg/dL/min of current DOWNTREND (causal velocity
    /// over the last ~20 min). Targets the rebound's second drop with lead time;
    /// fires only while BG is actually dropping again (not while recovering), so
    /// it adds lows-protection without the blanket-window TIR cost. 0 = off
    /// (≡ the plain recency-decay post-low protector).
    public var postlowTrendGain: Double
    /// Sustained post-low ISF REDUCTION (input-side). Within the post-low window
    /// scale Loop's effective ISF by up to this factor (>1 = insulin modeled MORE
    /// effective = Loop sizes the rebound CORRECTION down at the source, not just
    /// nudges the forecast — so it doesn't saturate at the suspend wall the way
    /// pure forecast-suppression does). Decays with recency (slow-off). EGP-safe
    /// in practice (acts at the rebound's super-basal dosing where net~physical).
    /// 1.0 = off.
    public var postlowIsfMult: Double
    /// Post-low-gated standard-RC rise-cut: within postlowWindowMin of a low and while
    /// BG < postlowRcBgMax, scale the positive RC discrepancy by this. 1.0 = off.
    public var postlowRcRiseScale: Double
    public var postlowRcBgMax: Double
    /// Fast-rise-gated standard-RC rise-cut (meal-rise-stacking corner): while the trailing
    /// 15-min BG slope >= riseGateSlope (mg/dL/min) AND BG < riseGateBgMax, scale the positive
    /// RC discrepancy by riseGateRcRiseScale. riseGateSlope 0 = off.
    public var riseGateSlope: Double
    public var riseGateRcRiseScale: Double
    public var riseGateBgMax: Double
    /// Volatility (σ) candidates — "The Shape of Glucose" (2026-08-25). σ5 = causal EWMA
    /// std of the 5-min increment of the candidate's own glucose history (λ per 5-min
    /// step, variance floored at 2·noise²). sigmaBandK > 0 widens the LOWER forecast
    /// band: each predicted point at τ min is lowered by k·σ5·(τ/5)^H up to
    /// sigmaBandHorizonMin, tapering back to 0 by sigmaBandTaperMin (eventual BG
    /// unchanged; the min-forecast guard binds earlier in volatile states).
    /// calmHighAfScale != 1 is the licence direction: when BG >= calmHighBgMin AND
    /// σ5 <= calmHighSigmaMax, the application factor is scaled by it (capped at 1).
    public var sigmaBandK: Double
    public var sigmaBandHorizonMin: Double
    public var sigmaBandTaperMin: Double
    public var sigmaScalingH: Double
    public var sigmaEwmaLambda: Double
    public var sigmaNoiseMgdl: Double
    public var calmHighAfScale: Double
    public var calmHighBgMin: Double
    public var calmHighSigmaMax: Double
    /// σ band only when no carbs are on board (unexplained volatility only; announcers'
    /// meal rises are explained volatility). Default false.
    public var sigmaBandCobGate: Bool
    /// Calm-high licence COB gate: license the larger application factor only while there are no
    /// active announced carbs. On a heavy announcer the calm highs are post-meal with insulin
    /// already on board, so the extra AF stacks into the meal bolus and adds lows (bddp03 E11c:
    /// Δt54 +0.10 at op). The same gate removed the announcer harm from the σ band (C22 E11e).
    public var calmHighCobGate: Bool
    /// Calm-high licence TREND gate: require the trailing 30-min glucose slope (mg/dL/min) to be
    /// at least this before licensing. A steady 1 mg/dL/min fall is 5 mg/dL per 5 min, i.e. σ5 ≈ 5,
    /// which passes a donor-median σ gate — so an unmodified licence fires on the calm DESCENT of a
    /// long high 31–56 % of the time (measured, `calmhigh_slope.py`), front-loading insulin into a
    /// high that was already coming down. -.infinity (default) = no trend gate.
    public var calmHighMinSlope: Double
    /// Calm-high TARGET shift (mg/dL): in the same calm-high state C23 licences, lower the correction
    /// TARGET range by this much. C23's actuator is the automatic-bolus application factor, which does
    /// not exist for a temp-basal donor — bddp02 and bddp07 deliver ZERO automatic boluses, so the
    /// licence is inert on them however long they run high (bddp02 is above 180 for half its record).
    /// A target shift acts through both delivery paths. The suspend threshold is untouched, so the
    /// low guard is unchanged. 0 (default) = off.
    public var calmHighTargetDelta: Double
    /// Rise-gated low gate (780G meal detection): while the trailing 30-min glucose slope is at least
    /// lowGateRiseSlope mg/dL/min and BG >= lowGateRiseBgMin, the automatic-bolus gate engages only when the
    /// predicted minimum falls lowGateRiseDrop below the correction-range floor (never below the suspend
    /// threshold). 0 (default) = off.
    public var lowGateRiseDrop: Double
    public var lowGateRiseSlope: Double
    public var lowGateRiseBgMin: Double
    /// Control-IQ reference arm: no automatic bolus within this many minutes of the last bolus (0 = off),
    /// and none unless the 30-min forecast exceeds autoBolusPred30Min mg/dL (0 = off).
    public var autoBolusMinIntervalMin: Double
    public var autoBolusPred30Min: Double
    /// E6 primer (moved-insulin test): at a rise seen on the candidate's own CGM (trailing 30-min slope >= primerSlope
    /// mg/dL/min, BG at least primerRise above its 60-min minimum, no BG < 80 in the last 60 min), deliver one extra
    /// automatic bolus of primerMgdl / ISF U, then none for primerLockoutMin. Loop sees it as IOB. 0 (default) = off.
    public var primerMgdl: Double
    public var primerSlope: Double
    public var primerRise: Double
    public var primerLockoutMin: Double
    /// > 0: deliver the primer as extra temp basal over this many minutes, cancelled when the rise stalls. 0 = bolus.
    public var primerTempMin: Double
    /// Runway reserve (C40). The extra correction is bounded by what Loop can still undo: with the
    /// correction it already makes, plus an extra E, the plausible path (forecast minus runwayZ*sigma5
    /// (tau/5)^H) with scheduled basal withheld from now must stay above the suspend threshold out to
    /// runwayHorizonMin. runwayFraction of that E is delivered, as an internal lowering of the
    /// correction aim (capped at runwayMaxMgdl). The user's target and the suspend threshold are not
    /// changed. 0 = off.
    public var runwayFraction: Double
    /// sigma5 cold-start prior: after a start or a CGM gap the EWMA restarts from one increment and reads calm. Until
    /// sigmaPriorSteps increments have accrued, sigma5 is pulled up toward sigmaPrior (linear fade). Raises only. 0 = off.
    public var sigmaPrior: Double
    public var sigmaPriorSteps: Double
    public var runwayZ: Double
    public var runwayHorizonMin: Double
    public var runwayMaxMgdl: Double
    public var runwayBgMin: Double
    public var runwayCobGate: Bool
    /// With runwayCobGate: carbs on board (g) the runway tolerates. 0 = any carbs close it (the original gate).
    public var runwayCobMaxG: Double
    /// With runwayCobGate: above runwayCobMaxG the runway fades out linearly over this many grams instead of closing. 0 = step.
    public var runwayCobFadeG: Double
    /// Curve-split diagnostic: when splitCurvePeakMin > 0, one part of the controller uses a second curve
    /// (custom2: this peak, splitCurveDurationMin) — "ice" (insulin counteraction → RC, carb absorption) or
    /// "correction" (the dose-sizing model in insulinCorrection). Everything else keeps the controller curve.
    public var splitCurvePeakMin: Double
    public var splitCurveDurationMin: Double
    public var splitCurvePart: String
    public var splitRiseMgdl: Double
    /// Experiment: plateau UAM. Project unexplained appearance forward over this many minutes only when BG is NOT rising (0 = off). Set post-construction.
    public var plateauUamMinutes: Double = 0
    /// Experiment: plateau UAM gain on the projected appearance rate. Set post-construction.
    public var plateauUamGain: Double = 1
    /// Experiment C75: fade RC's carry of an unexplained rise (0 off, 1 fade-only, 2 full form). Set post-construction.
    public var fadeRiseMode: Int = 0
    /// Experiment C75: longest fade, minutes. Set post-construction.
    public var fadeRiseMaxMinutes: Double = 180
    /// Slow RC integral form: log multiplier integrates -slowRcGain * residual each cycle. Set post-construction.
    public var slowRcIntegral: Bool = false
    /// Slow RC: per-step residual clip, mg/dL (0 = off). Set post-construction.
    public var slowRcClipMgdl: Double = 0
    /// Slow RC soft clip (frontier 2026-12-01): 0 = hard clip; p > 0 = r = x / (1 + |x/c|^p)^(1/p), a smooth saturation
    /// that tends to the hard clip as p grows. Set post-construction.
    public var slowRcClipP: Double = 0
    /// Smooth primer (frontier 2026-12-01): the three gates become logistic weights of width primerSlopeW / primerRiseW /
    /// primerLowW around primerSlope / primerRise / 80 mg/dL (width 0 = a step), the target primer = weight x primerMgdl /
    /// ISF, and the lockout is replaced by topping up to that target net of earlier primers' insulin still on board
    /// (exponential model, peak 75 / duration 360 min). Set post-construction.
    public var primerSmooth: Bool = false
    public var primerSlopeW: Double = 0
    public var primerRiseW: Double = 0
    public var primerLowW: Double = 0
    /// Slow RC integral form: leak of the log multiplier toward 0, seconds (0 = none). Set post-construction.
    public var slowRcLeakSec: TimeInterval = 0
    /// Slow RC: no level updates for this long after counter glucose < 70, seconds (0 = off). Set post-construction.
    public var slowRcPostlowFreezeSec: TimeInterval = 0
    /// Quiet-period slow RC (frontier 2026-12-05, AGENTS forecast rule): freeze the slow-RC update for this long after a
    /// meal-like rise on the candidate's own CGM (>= 30 mg/dL above the last hour's minimum, rising >= 1.5 mg/dL/min over
    /// 20-30 min: the primer's test), so the level learns from quiet-period residual only. 0 = off.
    public var slowRcQuietSec: TimeInterval = 0
    /// Slow RC, stateless form (the LoopAlgorithm port): the residual is read from a forecast at the SCHEDULED ISF
    /// (no slow-RC multiplier), as a recompute from history must, instead of from this cycle's scaled forecast. Set post-construction.
    public var slowRcScheduleFeed: Bool = false
    /// Slow RC, stateless form: the level is the EWMA of only the residuals of the last this-many seconds, started from 0,
    /// as a recompute from that much history gives (0 = unbounded, the running EWMA). Set post-construction.
    public var slowRcWindowSec: TimeInterval = 0
    /// Slow RC, stateless form: how often the level is recomputed from the whole window, seconds (LoopAlgorithm does it
    /// every cycle: 300). Between recomputes each new interval is appended as computed live. Set post-construction.
    public var slowRcRecomputeSec: TimeInterval = 300
    /// How far back the input carries carb entries, hours (default 8, the dosing window). A fixture exported for the
    /// package's slow RC level needs the carbs that explain its whole glucose window. Set post-construction.
    public var carbLookbackHours: Double = 8
    /// Momentum on a cycle with no new reading: false (default) keeps the momentum computed when the reading arrived,
    /// as Loop main does (LoopDataManager caches it until the samples change); true ends the window at the prediction
    /// start, as LoopAlgorithm run() and Loop next-dev do. Acts only with authoritative decision times. Set post-construction.
    public var momentumEndsAtPredictionStart = false
    /// Slow RC timing gate: inside a window the lower clamp is the window's min. Set post-construction.
    public var slowRcGateWindows: [SlowRcGateWindow] = []
    /// Slow RC: the level returns to 0 at each of these times. Set post-construction.
    public var slowRcResets: [Date] = []
    /// Slow RC needs form: the multiplier also scales basal (x 1/m) and carb ratio (x m). Set post-construction.
    public var slowRcNeeds: Bool = false
    /// Slow RC: at each low onset (< 70 after >= 30 min above) the level is multiplied by this (1 = off). Set post-construction.
    public var slowRcLowShrink: Double = 1
    /// Post-meal descent damper (frontier 2026-12-04): in the descent state (descentHighBgMin / descentWindowMin /
    /// descentSlopeMax), the forecast's ISF x descentIsfScale and the correction range + descentTargetRaise mg/dL.
    /// 1 / 0 = off. Set post-construction.
    public var descentIsfScale: Double = 1
    public var descentTargetRaise: Double = 0
    /// Per-local-hour correction-range OFFSETS in mg/dL, h[0...23] (candidate): each piece of the target schedule is
    /// shifted by the offset of the local hour it falls in, so the forecast horizon sees the schedule a person would
    /// have entered (a lower overnight target), not one number applied to every future hour. Hours are read in
    /// `localTimezone`. A negative offset never takes a bound below `targetHourlyFloor` (a bound already below it is
    /// left where it is). nil = off, and byte-identical to no flag. See `targetHourlyAsSchedule` for the two readings.
    public var targetHourlyOffsets: [Double]? = nil
    /// How the hourly offsets are read. false (default): BY DECISION TIME -- the whole range the dose is computed
    /// against is shifted by the offset of the local hour the decision is made in, so "lower at 03" changes the
    /// doses given at 03. true: AS A SCHEDULE -- each future piece carries its own hour's offset, which under the
    /// per-point target read (class 2) acts on doses up to a forecast length BEFORE the hour named, because the
    /// correction is driven by the far end of the forecast (measured: a 00-05 window moved glucose at 19-01).
    public var targetHourlyAsSchedule: Bool = false
    /// Lowest correction-range bound a negative hourly offset may produce. 87 mg/dL is Loop's own lower guardrail.
    public var targetHourlyFloor: Double = 87
    /// Thinned announcing (frontier 2026-12-05, the announcement-mix curve): the CANDIDATE keeps each logged meal with
    /// probability carbKeepFraction (deterministic per meal: FNV-1a of its revision key or meal time, with carbKeepSeed),
    /// and the person's manual boluses within [meal - carbThinBolusBeforeMin, meal + carbThinBolusAfterMin] of a dropped
    /// meal (meal = earlier of meal time and entry time; window end from the later) are dropped with it. Corrections away
    /// from meals stay. The baseline keeps every entry. 1 = off. Set post-construction.
    public var carbKeepFraction: Double = 1
    public var carbKeepSeed: Int = 0
    /// Stop entering (C50 test): the CANDIDATE drops every logged meal entered at or after replay start + this many
    /// days, with its nearby manual boluses as in thinning. Baseline unchanged. 0 = off. Set post-construction.
    public var carbStopAfterDays: Double = 0
    public var carbThinBolusBeforeMin: Double = 30
    public var carbThinBolusAfterMin: Double = 60
    /// Fewer or smaller manual boluses (frontier 2026-12-23, TIDEPOOL-384): of the person's post-burn-in manual boluses in
    /// class manualBolusKeepClass ("all", "meal" = within [meal - carbThinBolusBeforeMin, meal + carbThinBolusAfterMin] of a
    /// logged meal, "correction" = every other), the CANDIDATE keeps each with probability manualBolusKeepFraction
    /// (deterministic per bolus: FNV-1a of its start second with manualBolusKeepSeed) and delivers the kept ones at
    /// manualBolusScale x their volume. Carb entries are untouched. Baseline unchanged. 1 and 1 = off.
    /// Set post-construction.
    public var manualBolusKeepFraction: Double = 1
    public var manualBolusKeepSeed: Int = 0
    public var manualBolusKeepClass: String = "all"
    public var manualBolusScale: Double = 1
    /// IOB-cover hedge (frontier 2026-12-05): while BG >= coverBgMin and insulin on board x ISF already covers
    /// coverK x (BG - target midpoint), the forecast's ISF x coverIsfScale and the positive RC discrepancy x
    /// coverRcRiseScale. 0 K = off. Set post-construction.
    public var coverK: Double = 0
    public var coverBgMin: Double = 180
    public var coverIsfScale: Double = 1
    public var coverRcRiseScale: Double = 1
    /// Announced meal entered high (C48, frontier 2026-12-05; gate from eda's high-start meals handoff): a carb entry
    /// whose glucose had been >= entryHighBg for at least entryHighMinutes before the entry and whose 15-min trend at the
    /// entry was > entryHighTrendMin is "gated". For entryHighWindowMin after a gated entry (from its entry time),
    /// (a) its absorption time is capped at entryHighAbsorptionMin (the forecast sees the food
    /// sooner) and (b) the automatic-bolus application factor is multiplied by entryHighAfScale (capped at 1). Inputs
    /// from the candidate's own CGM. entryHighMinutes 0 = off. Set post-construction.
    public var entryHighMinutes: Double = 0
    public var entryHighBg: Double = 180
    public var entryHighTrendMin: Double = -0.5
    public var entryHighWindowMin: Double = 120
    public var entryHighAbsorptionMin: Double = 0
    public var entryHighAfScale: Double = 1
    /// (c) the gated entry's grams x entryHighCarbScale in the forecast (eda: non-insulin glucose appearance after high-start
    /// entries runs 1.8-2.0x the entered carbs). 1 = off.
    public var entryHighCarbScale: Double = 1
    /// C48c, credit carbs already eaten (research 2026-12-05, after Tandem's late-bolus RCT): a carb entry made with glucose
    /// > entryBackdateBg and rising (15-min trend > 0) has its meal time moved back to the lowest glucose within
    /// entryBackdateMinutes before the entry, so dynamic absorption credits the rise already seen. 0 = off. Independent
    /// of the entryHigh gate.
    public var entryBackdateMinutes: Double = 0
    public var entryBackdateBg: Double = 180
    /// C47 screen (frontier 2026-12-06): per-decision signals from eda's history models, evaluated out of fold on the
    /// FIELD state (broad_bed/predict/per_decision), sorted by time. det = P(this rising step is an unannounced meal-like
    /// rise) on detector steps, else NaN; noRise = P(no rise >= 30 mg/dL within 2 h), NaN out of domain.
    public var signalTimes: [Date] = []
    public var signalDet: [Double] = []
    public var signalNoRise: [Double] = []
    /// (a) > 0: the E6 primer fires when det >= this, instead of on the CGM rise test (lockout still applies).
    public var primerDetThreshold: Double = 0
    /// (b) > 0: while noRise >= this, the correction range is raised by withholdRaise mg/dL (an input, not the output).
    public var withholdNoRiseP: Double = 0
    public var withholdRaise: Double = 0
    /// The latest signal row in (t - 330 s, t + 30 s], or nil.
    public func signal(at t: Date) -> (det: Double, noRise: Double)? {
        var lo = 0, hi = signalTimes.count
        let tt = t.addingTimeInterval(30)
        while lo < hi { let m = (lo + hi) / 2; if signalTimes[m] <= tt { lo = m + 1 } else { hi = m } }
        guard lo > 0, t.timeIntervalSince(signalTimes[lo - 1]) < 330 else { return nil }
        return (signalDet[lo - 1], signalNoRise[lo - 1])
    }
    /// DESCENT-gated RC rise-cut (C32). When BG reached >= descentHighBgMin within
    /// descentWindowMin AND the trailing 60-min slope is <= descentSlopeMax (falling),
    /// scale the POSITIVE (unexplained-rise) RC discrepancy by descentRcRiseScale.
    /// Rationale: RC accumulated during a high is evidence of PAST resistance. Once the
    /// trace is falling off that high the evidence is stale, and it props the forecast
    /// up so Loop under-suspends while committed insulin is still landing. This is the
    /// complement of the post-low gate (which requires BG < postlowRcBgMax). 1.0 = off.
    public var descentRcRiseScale: Double
    /// Gate the σ-band on the DESCENT state instead of on σ's own level (C33). When true the
    /// band fires only while BG has reached descentHighBgMin within descentWindowMin AND the
    /// trailing 60-min slope is <= descentSlopeMax. Pairs with sigmaBandFixedSigma to remove
    /// the σ dependence entirely, making the displacement a function of STATE, not volatility
    /// -- σ was measured to LAG lows, the descent state leads them.
    public var sigmaBandDescentGate: Bool
    public var descentHighBgMin: Double
    public var descentWindowMin: Double
    public var descentSlopeMax: Double
    /// σ-band BASELINE (mg/dL per 5 min): widen the lower band by k·max(0, σ5 − baseline) instead of
    /// k·σ5. Keyed on absolute σ5 the band is a per-donor forecast offset of 21–49 mg/dL at 60 min at
    /// the donor's own median σ (k=1) — a donor-level aggressiveness bias wearing a state-dependent
    /// costume, and the trap the earlier volatility band already fell into. Set this to the donor's own
    /// median σ5 and the band is zero in their typical state and only opens when they are unusually
    /// volatile. One-sided by construction: it can only ever lower the forecast. 0 (default) = the
    /// original absolute-σ behaviour.
    public var sigmaBandBaseline: Double
    /// CONTROL for the σ band: replace σ5 with this CONSTANT (mg/dL per 5 min), so the band becomes a
    /// fixed lowering of the predicted trajectory with no volatility signal in it at all. Set it to the
    /// donor's own median σ5 and it reproduces the *average* band the absolute-σ form applies. If the
    /// control matches C22's lift, the lift is the level offset and not the state signal — the same
    /// control that proved C23's σ gate WAS the mechanism (E11f). 0 (default) = off.
    public var sigmaBandFixedSigma: Double
    /// GUARD-ONLY σ band (2026-09-17). The band answers a TAIL question (how low might BG go) but Loop reads one
    /// curve for both the predicted-min GUARD and the POINT correction, so a widened band also shrinks every
    /// correction — a dial. When true, the banded curve feeds only the guard (predicted min / suspend) and the
    /// unbanded curve sizes the correction. Measured basis: the realized 10 % downside is ≈k·σ5·(τ/5)^0.71 with
    /// k≈1 at 60 min on every bed, and it PLATEAUS at ~5–6 σ5 out to 6 h on the lows donors — a shape that can
    /// only be applied to the guard without lowering eventualBG by ~40 mg/dL. Default false.
    public var sigmaBandGuardOnly: Bool
    /// NEGATIVE INSULIN DAMPER (Loop and Learn customization `negative_insulin`, Marion Barker / MNK, Loop >= 3.4.4;
    /// ported 2026-09-29 from loopandlearn/customization nextdev_negative_insulin.patch). Doses delivered up to
    /// nidLagMin ago (basal-type doses clipped there, boluses kept whole) are net-basal annotated and their glucose
    /// effects summed over positive 5-min deltas = the predicted future RISE from negative insulin (posDeltaSum).
    /// anchorPoint = 0.8 * peakActivity(h) * basalRate * ISF; alpha falls linearly from 1 (slope (1-anchorAlpha)/anchorPoint)
    /// until the slope of alpha*posDeltaSum reaches nidMarginalSlope, then follows that marginal slope; damper =
    /// max(0, 1 - max(marginalSlope, alpha)), so 25 % at the anchor and capped at 95 %. Applied to the ASSEMBLED
    /// candidate forecast: every positive 5-min delta is multiplied by (1 - damper), negative deltas untouched.
    /// Targets the 'double low' (re-dosing into the rebound after a treated low). Default off.
    public var negativeInsulinDamper: Bool
    public var nidAnchorAlpha: Double
    public var nidMarginalSlope: Double
    public var nidLagMin: Double
    /// BASAL LOCK (Loop and Learn customization `basal_lock`, ported 2026-09-29 from nextdev_basal_lock.patch): while the
    /// latest glucose is ABOVE this level (mg/dL; Loop's guardrail 200-300, recommended >= 220), a recommended temp basal
    /// below the scheduled rate is raised to the scheduled rate. Output-side by construction (it is Loop's own
    /// LoopDataManager patch, applied after the recommendation). Boluses are untouched. 0 = off.
    public var basalLockBg: Double

    /// PREDICTIVE pre-low damper: a strict-causal sustained-sensitivity trigger.
    /// Over a trailing window compute causal ICE = v_bg − v_insulin (BG dropping
    /// faster than the candidate's OWN insulin explains = a sensitivity
    /// excursion, selective vs a normal bolus drawdown where ICE≈0). When that
    /// rate is below −`sensDampThresholdRate`, raise effective ISF (dose less)
    /// PROACTIVELY — before the low, while still super-basal — so the IOB that
    /// would later crash BG never accumulates. Input-side, EGP-safe (shares the
    /// post-low ISF path). `sensDampGain` = ISF-mult increase per mg/dL/min of
    /// negative ICE beyond threshold; capped at `sensDampMax`. gain 0 = off.
    public var sensDampWindowMin: Double
    public var sensDampThresholdRate: Double
    public var sensDampGain: Double
    public var sensDampMax: Double

    // MARK: – Defaults

    /// A config with all defaults. Convenience used widely by tests and callers.
    public static var `default`: EvalConfig { EvalConfig() }

    public init(
        glucoseBasedApplicationFactor: Bool = false,
        gbafLowAnchor: Double = 140.0,
        gbafHighAnchor: Double = 220.0,
        gbafFactorLow: Double = 0.4,
        gbafFactorHigh: Double = 0.7,
        gbafForecastKeyed: Bool = false,
        gbafForecastMinGuard: Double = 85.0,
        softLowGate: Bool = false,
        lowGateThresholdMgdl: Double? = nil,
        iobAdjustManualBoluses: Bool = true,   // veracity default: resize passed-through user boluses by counterfactual−real IOB
        manualBolusFromRecommendation: Bool = false,
        manualBolusRecScale: Double = 1.0,
        uamProjectionMinutes: Double = 0,
        earlyRiseMinutes: Double = 0,
        earlyRiseGain: Double = 0,
        earlyRiseBgLow: Double = 70,
        earlyRiseBgHigh: Double = 140,
        earlyRiseSlopeThreshold: Double = 0.3,
        dynIsfMultHigh: Double = 1.0,
        dynIsfLowAnchor: Double = 100,
        dynIsfHighAnchor: Double = 200,
        uncertaintyCapEnabled: Bool = false,
        uncertaintyK: Double = 0.5,
        uncertaintyFmax: Double = 1.0,
        uncertaintyLow: Double = 0,
        glucoseLevelIsfGain: Double = 0,
        glucoseLevelIsfWindowMin: Double = 360,
        glucoseLevelIsfMin: Double = 0.7,
        glucoseLevelIsfMax: Double = 1.3,
        uncertaintyDecoupleSensitivityAdjust: Bool = false,
        applicationFactor: Double = 0.4,
        exportForecastCurve: Bool = false,
        highCorrectionEnabled: Bool = false,
        highCorrectionRiseGain: Double = 1.0,
        highCorrectionEffectDurationMinutes: Double = 60.0,
        highCorrectionFastOffVelocity: Double = 0.5,
        oapsMaxSmbBasalMinutes: Double? = nil,
        oapsDia: Double? = nil,
        oapsPrefsJson: String? = nil,
        oapsSmoothGlucose: Bool = false,
        oapsPumpPulse: Double = 0.05,
        postlowSuppressMgdl: Double = 0.0,
        postlowWindowMin: Double = 120.0,
        postlowThresholdMgdl: Double = 70.0,
        postlowTrendGain: Double = 0.0,
        postlowIsfMult: Double = 1.0,
        postlowRcRiseScale: Double = 1.0,
        postlowRcBgMax: Double = 180.0,
        riseGateSlope: Double = 0.0,
        riseGateRcRiseScale: Double = 1.0,
        riseGateBgMax: Double = 180.0,
        sigmaBandK: Double = 0.0,
        sigmaBandHorizonMin: Double = 60.0,
        sigmaBandTaperMin: Double = 120.0,
        sigmaScalingH: Double = 0.71,
        sigmaEwmaLambda: Double = 0.875,
        sigmaNoiseMgdl: Double = 1.4,
        calmHighAfScale: Double = 1.0,
        calmHighBgMin: Double = 180.0,
        calmHighSigmaMax: Double = 3.5,
        sigmaBandCobGate: Bool = false,
        calmHighCobGate: Bool = false,
        calmHighMinSlope: Double = -.infinity,
        calmHighTargetDelta: Double = 0,
        lowGateRiseDrop: Double = 0,
        lowGateRiseSlope: Double = 1.0,
        lowGateRiseBgMin: Double = 120.0,
        autoBolusMinIntervalMin: Double = 0,
        autoBolusPred30Min: Double = 0,
        primerMgdl: Double = 0,
        primerSlope: Double = 1.5,
        primerRise: Double = 30,
        primerLockoutMin: Double = 180,
        primerTempMin: Double = 0,
        runwayFraction: Double = 0,
        sigmaPrior: Double = 0,
        sigmaPriorSteps: Double = 12,
        runwayZ: Double = 1.0,
        runwayHorizonMin: Double = 180,
        runwayMaxMgdl: Double = 60,
        runwayBgMin: Double = 0,
        runwayCobGate: Bool = false,
        runwayCobMaxG: Double = 0,
        runwayCobFadeG: Double = 0,
        splitCurvePeakMin: Double = 0,
        splitCurveDurationMin: Double = 360,
        splitCurvePart: String = "ice",
        splitRiseMgdl: Double = 3,
        descentRcRiseScale: Double = 1.0,
        sigmaBandDescentGate: Bool = false,
        descentHighBgMin: Double = 180,
        descentWindowMin: Double = 120,
        descentSlopeMax: Double = -1.0,
        sigmaBandBaseline: Double = 0,
        sigmaBandFixedSigma: Double = 0,
        sigmaBandGuardOnly: Bool = false,
        negativeInsulinDamper: Bool = false,
        nidAnchorAlpha: Double = 0.75,
        nidMarginalSlope: Double = 0.05,
        nidLagMin: Double = 15,
        basalLockBg: Double = 0,
        sensDampWindowMin: Double = 45.0,
        sensDampThresholdRate: Double = 0.4,
        sensDampGain: Double = 0.0,
        sensDampMax: Double = 2.5,
        evalStep: TimeInterval = 5 * 60,
        includeFutureInsulin: Bool = true,
        includeFutureCarbs: Bool = false,
        decisionTimesAreAuthoritative: Bool = false,
        insulinLookbackHours: Double = 16,
        glucoseLookbackHours: Double = 10,
        useIntegralRC: Bool = false,
        useIntegralRCClamp: Bool = false,
        ircDropGainScale: Double = 1.0,
        ircRiseGainScale: Double = 1.0,
        asymmetricStandardRC: Bool = false,
        ircLowMemoryScale: Double = 0.0,
        ircDropDurationScale: Double = 1.0,
        ircRiseDurationScale: Double = 1.0,
        sensitiveModeTauSec: TimeInterval = 0,
        sensitiveModeGain: Double = 0,
        slowRcTauSec: TimeInterval = 0,
        slowRcGain: Double = 0,
        slowRcMin: Double = 0.7,
        slowRcMax: Double = 1.3,
        iceRiseBoostGain: Double = 0,
        iceRiseBoostBgLo: Double = 170,
        iceRiseBoostBgHi: Double = 250,
        iceRiseBoostTauSec: TimeInterval = 45 * 60,
        iceRiseBoostThresh: Double = 0,
        iceRiseBoostSensSuppress: Double = 0,
        iceRiseBoostIsfFadeLo: Double = 0,
        iceRiseBoostIsfFadeHi: Double = 0,
        bolusIncrement: Double = 0.05,
        tempBasalIncrement: Double = 0.05,
        basalPulseQuantum: Double = 0.05,
        correctionRangeOverrideLow: Double? = nil,
        correctionRangeOverrideHigh: Double? = nil,
        kalmanSmoothing: Bool = true,
        simRawGlucose: Bool = true,
        clipInProgressTempBasal: Bool = true,
        useTempBasalStrategy: Bool = false,
        horizons: [TimeInterval] = stride(from: 30.0, through: 360.0, by: 30.0)
            .map { $0 * 60 },
        includingPositiveVelocityAndRC: Bool = true,
        useMidAbsorptionISF: Bool = true,
        carbAbsorptionModel: CarbAbsorptionModel = .piecewiseLinear,
        adaptiveCarbAbsorption: Bool = false,
        carbRevisionsPath: String? = nil,
        overrideTargetsPath: String? = nil,
        sensitivityMultiplier: Double = 1.0,
        sensitivityHourlyMultipliers: [Double]? = nil,
        needsHourlyMultipliers: [Double]? = nil,
        localTimezone: TimeZone = .current,
        utcOffsetTimeline: [[Double]]? = nil,
        carbRatioMultiplier: Double = 1.0,
        basalRateMultiplier: Double = 1.0,
        targetLow: Double = 100.0,
        targetHigh: Double = 115.0,
        dangerLow: Double = 70.0,
        dangerHigh: Double = 180.0,
        positiveVelocityCap: Double? = nil,
        momentumProjectionMinutes: Double = 15,
        momentumGradualTransitionsThreshold: Double? = 40,
        useLegacyRCDecay: Bool = false,
        useAsymmetricMomentum: Bool = false,
        momentumAlphaSlow: Double = 0.15,
        momentumAlphaFast: Double = 0.85,
        evalWarmupHours: Double? = nil   // nil → use insulinLookbackHours
    ) {
        self.glucoseBasedApplicationFactor  = glucoseBasedApplicationFactor
        self.gbafLowAnchor                  = gbafLowAnchor
        self.gbafHighAnchor                 = gbafHighAnchor
        self.gbafFactorLow                  = gbafFactorLow
        self.gbafFactorHigh                 = gbafFactorHigh
        self.gbafForecastKeyed              = gbafForecastKeyed
        self.gbafForecastMinGuard           = gbafForecastMinGuard
        self.softLowGate                    = softLowGate
        self.lowGateThresholdMgdl           = lowGateThresholdMgdl
        self.iobAdjustManualBoluses         = iobAdjustManualBoluses
        self.manualBolusFromRecommendation  = manualBolusFromRecommendation
        self.manualBolusRecScale            = manualBolusRecScale
        self.uamProjectionMinutes           = uamProjectionMinutes
        self.earlyRiseMinutes               = earlyRiseMinutes
        self.earlyRiseGain                  = earlyRiseGain
        self.earlyRiseBgLow                 = earlyRiseBgLow
        self.earlyRiseBgHigh                = earlyRiseBgHigh
        self.earlyRiseSlopeThreshold        = earlyRiseSlopeThreshold
        self.dynIsfMultHigh                 = dynIsfMultHigh
        self.dynIsfLowAnchor                = dynIsfLowAnchor
        self.dynIsfHighAnchor               = dynIsfHighAnchor
        self.uncertaintyCapEnabled          = uncertaintyCapEnabled
        self.uncertaintyK                   = uncertaintyK
        self.uncertaintyFmax                = uncertaintyFmax
        self.uncertaintyLow                 = uncertaintyLow
        self.glucoseLevelIsfGain                   = glucoseLevelIsfGain
        self.glucoseLevelIsfWindowMin              = glucoseLevelIsfWindowMin
        self.glucoseLevelIsfMin                    = glucoseLevelIsfMin
        self.glucoseLevelIsfMax                    = glucoseLevelIsfMax
        self.uncertaintyDecoupleSensitivityAdjust    = uncertaintyDecoupleSensitivityAdjust
        self.applicationFactor              = applicationFactor
        self.exportForecastCurve            = exportForecastCurve
        self.highCorrectionEnabled          = highCorrectionEnabled
        self.highCorrectionRiseGain         = highCorrectionRiseGain
        self.highCorrectionEffectDurationMinutes = highCorrectionEffectDurationMinutes
        self.highCorrectionFastOffVelocity  = highCorrectionFastOffVelocity
        self.oapsMaxSmbBasalMinutes         = oapsMaxSmbBasalMinutes
        self.oapsDia                        = oapsDia
        self.oapsPrefsJson                  = oapsPrefsJson
        self.oapsSmoothGlucose              = oapsSmoothGlucose
        self.oapsPumpPulse                  = oapsPumpPulse
        self.postlowSuppressMgdl            = postlowSuppressMgdl
        self.postlowWindowMin               = postlowWindowMin
        self.postlowThresholdMgdl           = postlowThresholdMgdl
        self.postlowTrendGain               = postlowTrendGain
        self.postlowIsfMult                 = postlowIsfMult
        self.postlowRcRiseScale             = postlowRcRiseScale
        self.postlowRcBgMax                 = postlowRcBgMax
        self.riseGateSlope                  = riseGateSlope
        self.riseGateRcRiseScale            = riseGateRcRiseScale
        self.riseGateBgMax                  = riseGateBgMax
        self.sigmaBandK                     = sigmaBandK
        self.sigmaBandHorizonMin            = sigmaBandHorizonMin
        self.sigmaBandTaperMin              = sigmaBandTaperMin
        self.sigmaScalingH                  = sigmaScalingH
        self.sigmaEwmaLambda                = sigmaEwmaLambda
        self.sigmaNoiseMgdl                 = sigmaNoiseMgdl
        self.calmHighAfScale                = calmHighAfScale
        self.calmHighBgMin                  = calmHighBgMin
        self.calmHighSigmaMax               = calmHighSigmaMax
        self.sigmaBandCobGate               = sigmaBandCobGate
        self.calmHighCobGate                = calmHighCobGate
        self.calmHighMinSlope               = calmHighMinSlope
        self.calmHighTargetDelta            = calmHighTargetDelta
        self.lowGateRiseDrop = lowGateRiseDrop
        self.lowGateRiseSlope = lowGateRiseSlope
        self.lowGateRiseBgMin = lowGateRiseBgMin
        self.autoBolusMinIntervalMin = autoBolusMinIntervalMin
        self.autoBolusPred30Min = autoBolusPred30Min
        self.primerMgdl = primerMgdl
        self.primerSlope = primerSlope
        self.primerRise = primerRise
        self.primerLockoutMin = primerLockoutMin
        self.primerTempMin = primerTempMin
        self.runwayFraction                 = runwayFraction
        self.sigmaPrior                     = sigmaPrior
        self.sigmaPriorSteps                = sigmaPriorSteps
        self.runwayZ                        = runwayZ
        self.runwayHorizonMin               = runwayHorizonMin
        self.runwayMaxMgdl                  = runwayMaxMgdl
        self.runwayBgMin                    = runwayBgMin
        self.runwayCobGate                  = runwayCobGate
        self.runwayCobMaxG                  = runwayCobMaxG
        self.runwayCobFadeG                 = runwayCobFadeG
        self.splitCurvePeakMin              = splitCurvePeakMin
        self.splitCurveDurationMin          = splitCurveDurationMin
        self.splitCurvePart                 = splitCurvePart
        self.splitRiseMgdl                  = splitRiseMgdl
        self.descentRcRiseScale             = descentRcRiseScale
        self.sigmaBandDescentGate           = sigmaBandDescentGate
        self.descentHighBgMin               = descentHighBgMin
        self.descentWindowMin               = descentWindowMin
        self.descentSlopeMax                = descentSlopeMax
        self.sigmaBandBaseline              = sigmaBandBaseline
        self.sigmaBandFixedSigma            = sigmaBandFixedSigma
        self.sigmaBandGuardOnly             = sigmaBandGuardOnly
        self.negativeInsulinDamper          = negativeInsulinDamper
        self.nidAnchorAlpha                 = nidAnchorAlpha
        self.nidMarginalSlope               = nidMarginalSlope
        self.nidLagMin                      = nidLagMin
        self.basalLockBg                    = basalLockBg
        self.sensDampWindowMin              = sensDampWindowMin
        self.sensDampThresholdRate          = sensDampThresholdRate
        self.sensDampGain                   = sensDampGain
        self.sensDampMax                    = sensDampMax
        self.evalStep                       = evalStep
        self.includeFutureInsulin           = includeFutureInsulin
        self.includeFutureCarbs             = includeFutureCarbs
        self._decisionTimesAreAuthoritative = decisionTimesAreAuthoritative
        self.insulinLookbackHours           = insulinLookbackHours
        self.glucoseLookbackHours           = glucoseLookbackHours
        self.useIntegralRC                  = useIntegralRC
        self.useIntegralRCClamp             = useIntegralRCClamp
        self.ircDropGainScale               = ircDropGainScale
        self.ircRiseGainScale               = ircRiseGainScale
        self.asymmetricStandardRC           = asymmetricStandardRC
        self.ircLowMemoryScale              = ircLowMemoryScale
        self.ircDropDurationScale           = ircDropDurationScale
        self.ircRiseDurationScale           = ircRiseDurationScale
        self.sensitiveModeTauSec               = sensitiveModeTauSec
        self.sensitiveModeGain                 = sensitiveModeGain
        self.slowRcTauSec = slowRcTauSec
        self.slowRcGain = slowRcGain
        self.slowRcMin = slowRcMin
        self.slowRcMax = slowRcMax
        self.iceRiseBoostGain                  = iceRiseBoostGain
        self.iceRiseBoostBgLo                  = iceRiseBoostBgLo
        self.iceRiseBoostBgHi                  = iceRiseBoostBgHi
        self.iceRiseBoostTauSec                = iceRiseBoostTauSec
        self.iceRiseBoostThresh                = iceRiseBoostThresh
        self.iceRiseBoostSensSuppress          = iceRiseBoostSensSuppress
        self.iceRiseBoostIsfFadeLo             = iceRiseBoostIsfFadeLo
        self.iceRiseBoostIsfFadeHi             = iceRiseBoostIsfFadeHi
        self.bolusIncrement                    = bolusIncrement
        self.tempBasalIncrement                = tempBasalIncrement
        self.basalPulseQuantum                 = basalPulseQuantum
        self.correctionRangeOverrideLow     = correctionRangeOverrideLow
        self.correctionRangeOverrideHigh    = correctionRangeOverrideHigh
        self.kalmanSmoothing                = kalmanSmoothing
        self.simRawGlucose                  = simRawGlucose
        self.clipInProgressTempBasal        = clipInProgressTempBasal
        self.useTempBasalStrategy           = useTempBasalStrategy
        self.horizons                       = horizons
        self.includingPositiveVelocityAndRC = includingPositiveVelocityAndRC
        self.useLegacyRCDecay = useLegacyRCDecay
        self.useMidAbsorptionISF            = useMidAbsorptionISF
        self.carbAbsorptionModel            = carbAbsorptionModel
        self.adaptiveCarbAbsorption         = adaptiveCarbAbsorption
        self.carbRevisionsPath              = carbRevisionsPath
        self.overrideTargetsPath            = overrideTargetsPath
        self.sensitivityMultiplier          = sensitivityMultiplier
        if let h = sensitivityHourlyMultipliers, h.count != 24 {
            preconditionFailure("sensitivityHourlyMultipliers must have exactly 24 entries")
        }
        self.sensitivityHourlyMultipliers   = sensitivityHourlyMultipliers
        if let h = needsHourlyMultipliers, h.count != 24 {
            preconditionFailure("needsHourlyMultipliers must have exactly 24 entries")
        }
        self.needsHourlyMultipliers         = needsHourlyMultipliers
        self.localTimezone                  = localTimezone
        self.utcOffsetTimeline              = utcOffsetTimeline
        self.carbRatioMultiplier            = carbRatioMultiplier
        self.basalRateMultiplier            = basalRateMultiplier
        self.targetLow                      = targetLow
        self.targetHigh                     = targetHigh
        self.dangerLow                      = dangerLow
        self.dangerHigh                     = dangerHigh
        self.positiveVelocityCap            = positiveVelocityCap
        self.momentumProjectionMinutes      = momentumProjectionMinutes
        self.momentumGradualTransitionsThreshold = momentumGradualTransitionsThreshold
        self.useAsymmetricMomentum          = useAsymmetricMomentum
        self.momentumAlphaSlow              = momentumAlphaSlow
        self.momentumAlphaFast              = momentumAlphaFast
        self.evalWarmupHours                = evalWarmupHours ?? insulinLookbackHours
    }

    private enum CodingKeys: String, CodingKey {
        case evalStep, includeFutureInsulin, includeFutureCarbs, insulinLookbackHours, glucoseLookbackHours
        case decisionTimesAreAuthoritative
        case useIntegralRC, useIntegralRCClamp, ircDropGainScale, ircRiseGainScale, asymmetricStandardRC, ircLowMemoryScale, ircDropDurationScale, ircRiseDurationScale, sensitiveModeTauSec, sensitiveModeGain, slowRcTauSec, slowRcGain, slowRcMin, slowRcMax, iceRiseBoostGain, iceRiseBoostBgLo, iceRiseBoostBgHi, iceRiseBoostTauSec, iceRiseBoostThresh, iceRiseBoostSensSuppress, iceRiseBoostIsfFadeLo, iceRiseBoostIsfFadeHi, bolusIncrement, tempBasalIncrement, basalPulseQuantum, correctionRangeOverrideLow, correctionRangeOverrideHigh, kalmanSmoothing, simRawGlucose, clipInProgressTempBasal, useTempBasalStrategy, horizons, includingPositiveVelocityAndRC, useLegacyRCDecay, correctionAnchor
        case useMidAbsorptionISF, carbAbsorptionModel, adaptiveCarbAbsorption, carbAbsorptionOverrun, carbRevisionsPath, overrideTargetsPath, exerciseWindows, postExerciseIsfMult, postExerciseHours, postExerciseFadeHours, postExerciseRunwayOff
        case sensitivityMultiplier, carbRatioMultiplier, basalRateMultiplier
        case targetLow, targetHigh, dangerLow, dangerHigh
        case positiveVelocityCap, useAsymmetricMomentum, momentumAlphaSlow, momentumAlphaFast
        case sensitivityHourlyMultipliers, needsHourlyMultipliers, localTimezoneIdentifier, utcOffsetTimeline
        case evalWarmupHours
        case glucoseBasedApplicationFactor, gbafLowAnchor, gbafHighAnchor, gbafFactorLow, gbafFactorHigh, gbafForecastKeyed, gbafForecastMinGuard, softLowGate, lowGateThresholdMgdl, iobAdjustManualBoluses, manualBolusFromRecommendation, manualBolusRecScale, uamProjectionMinutes, earlyRiseMinutes, earlyRiseGain, earlyRiseBgLow, earlyRiseBgHigh, earlyRiseSlopeThreshold, dynIsfMultHigh, dynIsfLowAnchor, dynIsfHighAnchor, uncertaintyCapEnabled, uncertaintyK, uncertaintyFmax, uncertaintyLow, glucoseLevelIsfGain, glucoseLevelIsfWindowMin, glucoseLevelIsfMin, glucoseLevelIsfMax, uncertaintyDecoupleSensitivityAdjust
        case applicationFactor
        case highCorrectionEnabled, highCorrectionRiseGain, highCorrectionEffectDurationMinutes, highCorrectionFastOffVelocity
        case oapsMaxSmbBasalMinutes, oapsDia, oapsPrefsJson, oapsAfScheduleCSV, oapsOverridePresets, oapsSmoothGlucose, oapsPumpPulse
        case postlowSuppressMgdl, postlowWindowMin, postlowThresholdMgdl, postlowTrendGain, postlowIsfMult, postlowRcRiseScale, postlowRcBgMax, riseGateSlope, riseGateRcRiseScale, riseGateBgMax, sigmaBandK, sigmaBandHorizonMin, sigmaBandTaperMin, sigmaScalingH, sigmaEwmaLambda, sigmaNoiseMgdl, calmHighAfScale, calmHighBgMin, calmHighSigmaMax, sigmaBandCobGate, calmHighCobGate, calmHighMinSlope, calmHighTargetDelta, lowGateRiseDrop, lowGateRiseSlope, lowGateRiseBgMin, autoBolusMinIntervalMin, autoBolusPred30Min, primerMgdl, primerSlope, primerRise, primerLockoutMin, primerTempMin, runwayFraction, sigmaPrior, sigmaPriorSteps, runwayZ, runwayHorizonMin, runwayMaxMgdl, runwayBgMin, runwayCobGate, runwayCobMaxG, runwayCobFadeG, splitCurvePeakMin, splitCurveDurationMin, splitCurvePart, splitRiseMgdl, sigmaBandBaseline, sigmaBandFixedSigma, sigmaBandGuardOnly, negativeInsulinDamper, nidAnchorAlpha, nidMarginalSlope, nidLagMin, basalLockBg
        case descentRcRiseScale, descentHighBgMin, descentWindowMin, descentSlopeMax, sigmaBandDescentGate
        case sensDampWindowMin, sensDampThresholdRate, sensDampGain, sensDampMax
    }

    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        self.evalStep             = try c.decode(TimeInterval.self, forKey: .evalStep)
        self.includeFutureInsulin = try c.decode(Bool.self,         forKey: .includeFutureInsulin)
        self.includeFutureCarbs   = try c.decodeIfPresent(Bool.self, forKey: .includeFutureCarbs) ?? false
        self._decisionTimesAreAuthoritative = try c.decodeIfPresent(Bool.self, forKey: .decisionTimesAreAuthoritative) ?? false
        self.insulinLookbackHours = try c.decode(Double.self,       forKey: .insulinLookbackHours)
        self.glucoseLookbackHours = try c.decode(Double.self,       forKey: .glucoseLookbackHours)
        self.useIntegralRC        = try c.decode(Bool.self,         forKey: .useIntegralRC)
        self.useIntegralRCClamp   = try c.decodeIfPresent(Bool.self, forKey: .useIntegralRCClamp) ?? false
        self.ircDropGainScale     = try c.decodeIfPresent(Double.self, forKey: .ircDropGainScale) ?? 1.0
        self.ircRiseGainScale     = try c.decodeIfPresent(Double.self, forKey: .ircRiseGainScale) ?? 1.0
        self.asymmetricStandardRC = try c.decodeIfPresent(Bool.self, forKey: .asymmetricStandardRC) ?? false
        self.ircLowMemoryScale    = try c.decodeIfPresent(Double.self, forKey: .ircLowMemoryScale) ?? 0.0
        self.ircDropDurationScale = try c.decodeIfPresent(Double.self, forKey: .ircDropDurationScale) ?? 1.0
        self.ircRiseDurationScale = try c.decodeIfPresent(Double.self, forKey: .ircRiseDurationScale) ?? 1.0
        self.sensitiveModeTauSec     = try c.decodeIfPresent(TimeInterval.self, forKey: .sensitiveModeTauSec) ?? 0
        self.sensitiveModeGain       = try c.decodeIfPresent(Double.self, forKey: .sensitiveModeGain) ?? 0
        self.slowRcTauSec = try c.decodeIfPresent(TimeInterval.self, forKey: .slowRcTauSec) ?? 0
        self.slowRcGain = try c.decodeIfPresent(Double.self, forKey: .slowRcGain) ?? 0
        self.slowRcMin = try c.decodeIfPresent(Double.self, forKey: .slowRcMin) ?? 0.7
        self.slowRcMax = try c.decodeIfPresent(Double.self, forKey: .slowRcMax) ?? 1.3
        self.iceRiseBoostGain        = try c.decodeIfPresent(Double.self, forKey: .iceRiseBoostGain) ?? 0
        self.iceRiseBoostBgLo        = try c.decodeIfPresent(Double.self, forKey: .iceRiseBoostBgLo) ?? 170
        self.iceRiseBoostBgHi        = try c.decodeIfPresent(Double.self, forKey: .iceRiseBoostBgHi) ?? 250
        self.iceRiseBoostTauSec      = try c.decodeIfPresent(TimeInterval.self, forKey: .iceRiseBoostTauSec) ?? (45*60)
        self.iceRiseBoostThresh      = try c.decodeIfPresent(Double.self, forKey: .iceRiseBoostThresh) ?? 0
        self.iceRiseBoostSensSuppress = try c.decodeIfPresent(Double.self, forKey: .iceRiseBoostSensSuppress) ?? 0
        self.iceRiseBoostIsfFadeLo = try c.decodeIfPresent(Double.self, forKey: .iceRiseBoostIsfFadeLo) ?? 0
        self.iceRiseBoostIsfFadeHi = try c.decodeIfPresent(Double.self, forKey: .iceRiseBoostIsfFadeHi) ?? 0
        self.bolusIncrement = try c.decodeIfPresent(Double.self, forKey: .bolusIncrement) ?? 0.05
        self.tempBasalIncrement = try c.decodeIfPresent(Double.self, forKey: .tempBasalIncrement) ?? 0.05
        self.basalPulseQuantum = try c.decodeIfPresent(Double.self, forKey: .basalPulseQuantum) ?? 0
        self.correctionRangeOverrideLow  = try c.decodeIfPresent(Double.self, forKey: .correctionRangeOverrideLow)
        self.correctionRangeOverrideHigh = try c.decodeIfPresent(Double.self, forKey: .correctionRangeOverrideHigh)
        self.kalmanSmoothing      = try c.decode(Bool.self,         forKey: .kalmanSmoothing)
        self.simRawGlucose        = (try? c.decode(Bool.self,       forKey: .simRawGlucose)) ?? false
        self.clipInProgressTempBasal = (try? c.decode(Bool.self,    forKey: .clipInProgressTempBasal)) ?? true
        self.useTempBasalStrategy = (try? c.decode(Bool.self,       forKey: .useTempBasalStrategy)) ?? false
        self.horizons             = try c.decode([TimeInterval].self, forKey: .horizons)
        self.includingPositiveVelocityAndRC = try c.decode(Bool.self, forKey: .includingPositiveVelocityAndRC)
        self.useLegacyRCDecay = try c.decodeIfPresent(Bool.self, forKey: .useLegacyRCDecay) ?? false
        self.correctionAnchor = try c.decodeIfPresent(CorrectionAnchor.self, forKey: .correctionAnchor) ?? .auto
        self.useMidAbsorptionISF  = try c.decode(Bool.self,         forKey: .useMidAbsorptionISF)
        self.carbAbsorptionModel  = try c.decode(CarbAbsorptionModel.self, forKey: .carbAbsorptionModel)
        self.adaptiveCarbAbsorption = try c.decodeIfPresent(Bool.self, forKey: .adaptiveCarbAbsorption) ?? false
        self.carbAbsorptionOverrun = try c.decodeIfPresent(Double.self, forKey: .carbAbsorptionOverrun) ?? 1.5
        self.exerciseWindows = try c.decodeIfPresent([DateInterval].self, forKey: .exerciseWindows) ?? []
        self.postExerciseIsfMult = try c.decodeIfPresent(Double.self, forKey: .postExerciseIsfMult) ?? 1.0
        self.postExerciseHours = try c.decodeIfPresent(Double.self, forKey: .postExerciseHours) ?? 0
        self.postExerciseFadeHours = try c.decodeIfPresent(Double.self, forKey: .postExerciseFadeHours) ?? 0
        self.postExerciseRunwayOff = try c.decodeIfPresent(Bool.self, forKey: .postExerciseRunwayOff) ?? false
        self.carbRevisionsPath = try c.decodeIfPresent(String.self, forKey: .carbRevisionsPath)
        self.overrideTargetsPath = try c.decodeIfPresent(String.self, forKey: .overrideTargetsPath)
        self.sensitivityMultiplier = try c.decode(Double.self,      forKey: .sensitivityMultiplier)
        self.carbRatioMultiplier  = try c.decode(Double.self,       forKey: .carbRatioMultiplier)
        self.basalRateMultiplier  = try c.decode(Double.self,       forKey: .basalRateMultiplier)
        self.targetLow            = try c.decode(Double.self,       forKey: .targetLow)
        self.targetHigh           = try c.decode(Double.self,       forKey: .targetHigh)
        self.dangerLow            = try c.decodeIfPresent(Double.self, forKey: .dangerLow)  ?? 70.0
        self.dangerHigh           = try c.decodeIfPresent(Double.self, forKey: .dangerHigh) ?? 180.0
        self.positiveVelocityCap  = try c.decodeIfPresent(Double.self, forKey: .positiveVelocityCap)
        self.useAsymmetricMomentum = try c.decode(Bool.self,        forKey: .useAsymmetricMomentum)
        self.momentumAlphaSlow    = try c.decode(Double.self,       forKey: .momentumAlphaSlow)
        self.momentumAlphaFast    = try c.decode(Double.self,       forKey: .momentumAlphaFast)
        self.sensitivityHourlyMultipliers = try c.decodeIfPresent([Double].self, forKey: .sensitivityHourlyMultipliers)
        if let h = self.sensitivityHourlyMultipliers, h.count != 24 {
            throw DecodingError.dataCorruptedError(forKey: .sensitivityHourlyMultipliers, in: c,
                debugDescription: "sensitivityHourlyMultipliers must have exactly 24 entries")
        }
        self.needsHourlyMultipliers = try c.decodeIfPresent([Double].self, forKey: .needsHourlyMultipliers)
        if let tzId = try c.decodeIfPresent(String.self, forKey: .localTimezoneIdentifier),
           let tz = TimeZone(identifier: tzId) {
            self.localTimezone = tz
        } else {
            self.localTimezone = .current
        }
        self.utcOffsetTimeline    = try c.decodeIfPresent([[Double]].self, forKey: .utcOffsetTimeline)
        self.evalWarmupHours      = try c.decode(Double.self,       forKey: .evalWarmupHours)
        self.glucoseBasedApplicationFactor = try c.decodeIfPresent(Bool.self, forKey: .glucoseBasedApplicationFactor) ?? false
        self.gbafLowAnchor        = try c.decodeIfPresent(Double.self, forKey: .gbafLowAnchor)  ?? 140.0
        self.gbafHighAnchor       = try c.decodeIfPresent(Double.self, forKey: .gbafHighAnchor) ?? 220.0
        self.gbafFactorLow        = try c.decodeIfPresent(Double.self, forKey: .gbafFactorLow)  ?? 0.4
        self.gbafFactorHigh       = try c.decodeIfPresent(Double.self, forKey: .gbafFactorHigh) ?? 0.7
        self.gbafForecastKeyed    = try c.decodeIfPresent(Bool.self, forKey: .gbafForecastKeyed) ?? false
        self.gbafForecastMinGuard = try c.decodeIfPresent(Double.self, forKey: .gbafForecastMinGuard) ?? 85.0
        self.softLowGate          = try c.decodeIfPresent(Bool.self, forKey: .softLowGate) ?? false
        self.lowGateThresholdMgdl = try c.decodeIfPresent(Double.self, forKey: .lowGateThresholdMgdl)
        self.iobAdjustManualBoluses = try c.decodeIfPresent(Bool.self, forKey: .iobAdjustManualBoluses) ?? true
        self.manualBolusFromRecommendation = try c.decodeIfPresent(Bool.self, forKey: .manualBolusFromRecommendation) ?? false
        self.manualBolusRecScale = try c.decodeIfPresent(Double.self, forKey: .manualBolusRecScale) ?? 1.0
        self.uamProjectionMinutes = try c.decodeIfPresent(Double.self, forKey: .uamProjectionMinutes) ?? 0
        self.earlyRiseMinutes        = try c.decodeIfPresent(Double.self, forKey: .earlyRiseMinutes) ?? 0
        self.earlyRiseGain           = try c.decodeIfPresent(Double.self, forKey: .earlyRiseGain) ?? 0
        self.earlyRiseBgLow          = try c.decodeIfPresent(Double.self, forKey: .earlyRiseBgLow) ?? 70
        self.earlyRiseBgHigh         = try c.decodeIfPresent(Double.self, forKey: .earlyRiseBgHigh) ?? 140
        self.earlyRiseSlopeThreshold = try c.decodeIfPresent(Double.self, forKey: .earlyRiseSlopeThreshold) ?? 0.3
        self.dynIsfMultHigh       = try c.decodeIfPresent(Double.self, forKey: .dynIsfMultHigh) ?? 1.0
        self.dynIsfLowAnchor      = try c.decodeIfPresent(Double.self, forKey: .dynIsfLowAnchor) ?? 100
        self.dynIsfHighAnchor     = try c.decodeIfPresent(Double.self, forKey: .dynIsfHighAnchor) ?? 200
        self.uncertaintyCapEnabled = try c.decodeIfPresent(Bool.self, forKey: .uncertaintyCapEnabled) ?? false
        self.uncertaintyK          = try c.decodeIfPresent(Double.self, forKey: .uncertaintyK) ?? 0.5
        self.uncertaintyFmax       = try c.decodeIfPresent(Double.self, forKey: .uncertaintyFmax) ?? 1.0
        self.uncertaintyLow        = try c.decodeIfPresent(Double.self, forKey: .uncertaintyLow) ?? 0
        self.glucoseLevelIsfGain      = try c.decodeIfPresent(Double.self, forKey: .glucoseLevelIsfGain) ?? 0
        self.glucoseLevelIsfWindowMin = try c.decodeIfPresent(Double.self, forKey: .glucoseLevelIsfWindowMin) ?? 360
        self.glucoseLevelIsfMin       = try c.decodeIfPresent(Double.self, forKey: .glucoseLevelIsfMin) ?? 0.7
        self.glucoseLevelIsfMax       = try c.decodeIfPresent(Double.self, forKey: .glucoseLevelIsfMax) ?? 1.3
        self.uncertaintyDecoupleSensitivityAdjust = try c.decodeIfPresent(Bool.self, forKey: .uncertaintyDecoupleSensitivityAdjust) ?? false
        self.applicationFactor    = try c.decodeIfPresent(Double.self, forKey: .applicationFactor) ?? 0.4
        self.highCorrectionEnabled = try c.decodeIfPresent(Bool.self, forKey: .highCorrectionEnabled) ?? false
        self.highCorrectionRiseGain = try c.decodeIfPresent(Double.self, forKey: .highCorrectionRiseGain) ?? 1.0
        self.highCorrectionEffectDurationMinutes = try c.decodeIfPresent(Double.self, forKey: .highCorrectionEffectDurationMinutes) ?? 60.0
        self.highCorrectionFastOffVelocity = try c.decodeIfPresent(Double.self, forKey: .highCorrectionFastOffVelocity) ?? 0.5
        self.oapsMaxSmbBasalMinutes = try c.decodeIfPresent(Double.self, forKey: .oapsMaxSmbBasalMinutes)
        self.oapsDia = try c.decodeIfPresent(Double.self, forKey: .oapsDia)
        self.oapsPrefsJson = try c.decodeIfPresent(String.self, forKey: .oapsPrefsJson)
        self.oapsAfScheduleCSV = try c.decodeIfPresent(String.self, forKey: .oapsAfScheduleCSV)
        self.oapsOverridePresets = try c.decodeIfPresent(String.self, forKey: .oapsOverridePresets)
        self.oapsSmoothGlucose = (try c.decodeIfPresent(Bool.self, forKey: .oapsSmoothGlucose)) ?? false
        self.oapsPumpPulse = (try c.decodeIfPresent(Double.self, forKey: .oapsPumpPulse)) ?? 0.05
        self.postlowSuppressMgdl = try c.decodeIfPresent(Double.self, forKey: .postlowSuppressMgdl) ?? 0.0
        self.postlowWindowMin = try c.decodeIfPresent(Double.self, forKey: .postlowWindowMin) ?? 120.0
        self.postlowThresholdMgdl = try c.decodeIfPresent(Double.self, forKey: .postlowThresholdMgdl) ?? 70.0
        self.postlowTrendGain = try c.decodeIfPresent(Double.self, forKey: .postlowTrendGain) ?? 0.0
        self.postlowIsfMult = try c.decodeIfPresent(Double.self, forKey: .postlowIsfMult) ?? 1.0
        self.postlowRcRiseScale = try c.decodeIfPresent(Double.self, forKey: .postlowRcRiseScale) ?? 1.0
        self.postlowRcBgMax = try c.decodeIfPresent(Double.self, forKey: .postlowRcBgMax) ?? 180.0
        self.riseGateSlope = try c.decodeIfPresent(Double.self, forKey: .riseGateSlope) ?? 0.0
        self.riseGateRcRiseScale = try c.decodeIfPresent(Double.self, forKey: .riseGateRcRiseScale) ?? 1.0
        self.riseGateBgMax = try c.decodeIfPresent(Double.self, forKey: .riseGateBgMax) ?? 180.0
        self.sigmaBandK = try c.decodeIfPresent(Double.self, forKey: .sigmaBandK) ?? 0.0
        self.sigmaBandHorizonMin = try c.decodeIfPresent(Double.self, forKey: .sigmaBandHorizonMin) ?? 60.0
        self.sigmaBandTaperMin = try c.decodeIfPresent(Double.self, forKey: .sigmaBandTaperMin) ?? 120.0
        self.sigmaScalingH = try c.decodeIfPresent(Double.self, forKey: .sigmaScalingH) ?? 0.71
        self.sigmaEwmaLambda = try c.decodeIfPresent(Double.self, forKey: .sigmaEwmaLambda) ?? 0.875
        self.sigmaNoiseMgdl = try c.decodeIfPresent(Double.self, forKey: .sigmaNoiseMgdl) ?? 1.4
        self.calmHighAfScale = try c.decodeIfPresent(Double.self, forKey: .calmHighAfScale) ?? 1.0
        self.calmHighBgMin = try c.decodeIfPresent(Double.self, forKey: .calmHighBgMin) ?? 180.0
        self.calmHighSigmaMax = try c.decodeIfPresent(Double.self, forKey: .calmHighSigmaMax) ?? 3.5
        self.sigmaBandCobGate = try c.decodeIfPresent(Bool.self, forKey: .sigmaBandCobGate) ?? false
        self.calmHighCobGate = try c.decodeIfPresent(Bool.self, forKey: .calmHighCobGate) ?? false
        self.calmHighMinSlope = try c.decodeIfPresent(Double.self, forKey: .calmHighMinSlope) ?? -.infinity
        self.calmHighTargetDelta = try c.decodeIfPresent(Double.self, forKey: .calmHighTargetDelta) ?? 0
        self.lowGateRiseDrop = try c.decodeIfPresent(Double.self, forKey: .lowGateRiseDrop) ?? 0
        self.lowGateRiseSlope = try c.decodeIfPresent(Double.self, forKey: .lowGateRiseSlope) ?? 1.0
        self.lowGateRiseBgMin = try c.decodeIfPresent(Double.self, forKey: .lowGateRiseBgMin) ?? 120.0
        self.autoBolusMinIntervalMin = try c.decodeIfPresent(Double.self, forKey: .autoBolusMinIntervalMin) ?? 0
        self.autoBolusPred30Min = try c.decodeIfPresent(Double.self, forKey: .autoBolusPred30Min) ?? 0
        self.primerMgdl = try c.decodeIfPresent(Double.self, forKey: .primerMgdl) ?? 0
        self.primerSlope = try c.decodeIfPresent(Double.self, forKey: .primerSlope) ?? 1.5
        self.primerRise = try c.decodeIfPresent(Double.self, forKey: .primerRise) ?? 30
        self.primerLockoutMin = try c.decodeIfPresent(Double.self, forKey: .primerLockoutMin) ?? 180
        self.primerTempMin = try c.decodeIfPresent(Double.self, forKey: .primerTempMin) ?? 0
        self.runwayFraction = try c.decodeIfPresent(Double.self, forKey: .runwayFraction) ?? 0
        self.sigmaPrior = try c.decodeIfPresent(Double.self, forKey: .sigmaPrior) ?? 0
        self.sigmaPriorSteps = try c.decodeIfPresent(Double.self, forKey: .sigmaPriorSteps) ?? 12
        self.runwayZ = try c.decodeIfPresent(Double.self, forKey: .runwayZ) ?? 1.0
        self.runwayHorizonMin = try c.decodeIfPresent(Double.self, forKey: .runwayHorizonMin) ?? 180
        self.runwayMaxMgdl = try c.decodeIfPresent(Double.self, forKey: .runwayMaxMgdl) ?? 60
        self.runwayBgMin = try c.decodeIfPresent(Double.self, forKey: .runwayBgMin) ?? 0
        self.runwayCobGate = try c.decodeIfPresent(Bool.self, forKey: .runwayCobGate) ?? false
        self.runwayCobMaxG = try c.decodeIfPresent(Double.self, forKey: .runwayCobMaxG) ?? 0
        self.runwayCobFadeG = try c.decodeIfPresent(Double.self, forKey: .runwayCobFadeG) ?? 0
        self.splitCurvePeakMin = try c.decodeIfPresent(Double.self, forKey: .splitCurvePeakMin) ?? 0
        self.splitCurveDurationMin = try c.decodeIfPresent(Double.self, forKey: .splitCurveDurationMin) ?? 360
        self.splitCurvePart = try c.decodeIfPresent(String.self, forKey: .splitCurvePart) ?? "ice"
        self.splitRiseMgdl = try c.decodeIfPresent(Double.self, forKey: .splitRiseMgdl) ?? 3
        self.descentRcRiseScale = try c.decodeIfPresent(Double.self, forKey: .descentRcRiseScale) ?? 1.0
        self.sigmaBandDescentGate = try c.decodeIfPresent(Bool.self, forKey: .sigmaBandDescentGate) ?? false
        self.descentHighBgMin = try c.decodeIfPresent(Double.self, forKey: .descentHighBgMin) ?? 180
        self.descentWindowMin = try c.decodeIfPresent(Double.self, forKey: .descentWindowMin) ?? 120
        self.descentSlopeMax = try c.decodeIfPresent(Double.self, forKey: .descentSlopeMax) ?? -1.0
        self.sigmaBandBaseline = try c.decodeIfPresent(Double.self, forKey: .sigmaBandBaseline) ?? 0
        self.sigmaBandFixedSigma = try c.decodeIfPresent(Double.self, forKey: .sigmaBandFixedSigma) ?? 0
        self.sigmaBandGuardOnly = try c.decodeIfPresent(Bool.self, forKey: .sigmaBandGuardOnly) ?? false
        self.negativeInsulinDamper = try c.decodeIfPresent(Bool.self, forKey: .negativeInsulinDamper) ?? false
        self.nidAnchorAlpha = try c.decodeIfPresent(Double.self, forKey: .nidAnchorAlpha) ?? 0.75
        self.nidMarginalSlope = try c.decodeIfPresent(Double.self, forKey: .nidMarginalSlope) ?? 0.05
        self.nidLagMin = try c.decodeIfPresent(Double.self, forKey: .nidLagMin) ?? 15
        self.basalLockBg = try c.decodeIfPresent(Double.self, forKey: .basalLockBg) ?? 0
        self.sensDampWindowMin = try c.decodeIfPresent(Double.self, forKey: .sensDampWindowMin) ?? 45.0
        self.sensDampThresholdRate = try c.decodeIfPresent(Double.self, forKey: .sensDampThresholdRate) ?? 0.4
        self.sensDampGain = try c.decodeIfPresent(Double.self, forKey: .sensDampGain) ?? 0.0
        self.sensDampMax = try c.decodeIfPresent(Double.self, forKey: .sensDampMax) ?? 2.5
    }

    public func encode(to encoder: Encoder) throws {
        var c = encoder.container(keyedBy: CodingKeys.self)
        try c.encode(evalStep, forKey: .evalStep)
        try c.encode(includeFutureInsulin, forKey: .includeFutureInsulin)
        try c.encode(includeFutureCarbs, forKey: .includeFutureCarbs)
        try c.encode(decisionTimesAreAuthoritative, forKey: .decisionTimesAreAuthoritative)
        try c.encode(insulinLookbackHours, forKey: .insulinLookbackHours)
        try c.encode(glucoseLookbackHours, forKey: .glucoseLookbackHours)
        try c.encode(useIntegralRC, forKey: .useIntegralRC)
        try c.encode(useIntegralRCClamp, forKey: .useIntegralRCClamp)
        try c.encode(ircDropGainScale, forKey: .ircDropGainScale)
        try c.encode(asymmetricStandardRC, forKey: .asymmetricStandardRC)
        try c.encode(ircRiseGainScale, forKey: .ircRiseGainScale)
        try c.encode(ircLowMemoryScale, forKey: .ircLowMemoryScale)
        try c.encode(ircDropDurationScale, forKey: .ircDropDurationScale)
        try c.encode(ircRiseDurationScale, forKey: .ircRiseDurationScale)
        try c.encode(sensitiveModeTauSec, forKey: .sensitiveModeTauSec)
        try c.encode(sensitiveModeGain, forKey: .sensitiveModeGain)
        try c.encode(slowRcTauSec, forKey: .slowRcTauSec)
        try c.encode(slowRcGain, forKey: .slowRcGain)
        try c.encode(slowRcMin, forKey: .slowRcMin)
        try c.encode(slowRcMax, forKey: .slowRcMax)
        try c.encode(iceRiseBoostGain, forKey: .iceRiseBoostGain)
        try c.encode(iceRiseBoostBgLo, forKey: .iceRiseBoostBgLo)
        try c.encode(iceRiseBoostBgHi, forKey: .iceRiseBoostBgHi)
        try c.encode(iceRiseBoostTauSec, forKey: .iceRiseBoostTauSec)
        try c.encode(iceRiseBoostThresh, forKey: .iceRiseBoostThresh)
        try c.encode(iceRiseBoostSensSuppress, forKey: .iceRiseBoostSensSuppress)
        try c.encode(iceRiseBoostIsfFadeLo, forKey: .iceRiseBoostIsfFadeLo)
        try c.encode(iceRiseBoostIsfFadeHi, forKey: .iceRiseBoostIsfFadeHi)
        try c.encode(bolusIncrement, forKey: .bolusIncrement)
        try c.encode(tempBasalIncrement, forKey: .tempBasalIncrement)
        try c.encode(basalPulseQuantum, forKey: .basalPulseQuantum)
        try c.encodeIfPresent(correctionRangeOverrideLow, forKey: .correctionRangeOverrideLow)
        try c.encodeIfPresent(correctionRangeOverrideHigh, forKey: .correctionRangeOverrideHigh)
        try c.encode(kalmanSmoothing, forKey: .kalmanSmoothing)
        try c.encode(simRawGlucose, forKey: .simRawGlucose)
        try c.encode(clipInProgressTempBasal, forKey: .clipInProgressTempBasal)
        try c.encode(useTempBasalStrategy, forKey: .useTempBasalStrategy)
        try c.encode(horizons, forKey: .horizons)
        try c.encode(includingPositiveVelocityAndRC, forKey: .includingPositiveVelocityAndRC)
        try c.encode(useLegacyRCDecay, forKey: .useLegacyRCDecay)
        try c.encode(correctionAnchor, forKey: .correctionAnchor)
        try c.encode(useMidAbsorptionISF, forKey: .useMidAbsorptionISF)
        try c.encode(carbAbsorptionModel, forKey: .carbAbsorptionModel)
        try c.encode(adaptiveCarbAbsorption, forKey: .adaptiveCarbAbsorption)
        try c.encode(carbAbsorptionOverrun, forKey: .carbAbsorptionOverrun)
        try c.encode(exerciseWindows, forKey: .exerciseWindows)
        try c.encode(postExerciseIsfMult, forKey: .postExerciseIsfMult)
        try c.encode(postExerciseHours, forKey: .postExerciseHours)
        try c.encode(postExerciseFadeHours, forKey: .postExerciseFadeHours)
        try c.encode(postExerciseRunwayOff, forKey: .postExerciseRunwayOff)
        try c.encodeIfPresent(carbRevisionsPath, forKey: .carbRevisionsPath)
        try c.encodeIfPresent(overrideTargetsPath, forKey: .overrideTargetsPath)
        try c.encode(sensitivityMultiplier, forKey: .sensitivityMultiplier)
        try c.encode(carbRatioMultiplier, forKey: .carbRatioMultiplier)
        try c.encode(basalRateMultiplier, forKey: .basalRateMultiplier)
        try c.encode(targetLow, forKey: .targetLow)
        try c.encode(targetHigh, forKey: .targetHigh)
        try c.encode(dangerLow, forKey: .dangerLow)
        try c.encode(dangerHigh, forKey: .dangerHigh)
        try c.encodeIfPresent(positiveVelocityCap, forKey: .positiveVelocityCap)
        try c.encode(useAsymmetricMomentum, forKey: .useAsymmetricMomentum)
        try c.encode(momentumAlphaSlow, forKey: .momentumAlphaSlow)
        try c.encode(momentumAlphaFast, forKey: .momentumAlphaFast)
        try c.encodeIfPresent(sensitivityHourlyMultipliers, forKey: .sensitivityHourlyMultipliers)
        try c.encodeIfPresent(needsHourlyMultipliers, forKey: .needsHourlyMultipliers)
        try c.encode(localTimezone.identifier, forKey: .localTimezoneIdentifier)
        try c.encodeIfPresent(utcOffsetTimeline, forKey: .utcOffsetTimeline)
        try c.encode(evalWarmupHours, forKey: .evalWarmupHours)
        try c.encode(glucoseBasedApplicationFactor, forKey: .glucoseBasedApplicationFactor)
        try c.encode(gbafLowAnchor, forKey: .gbafLowAnchor)
        try c.encode(gbafHighAnchor, forKey: .gbafHighAnchor)
        try c.encode(gbafFactorLow, forKey: .gbafFactorLow)
        try c.encode(gbafFactorHigh, forKey: .gbafFactorHigh)
        try c.encode(gbafForecastKeyed, forKey: .gbafForecastKeyed)
        try c.encode(gbafForecastMinGuard, forKey: .gbafForecastMinGuard)
        try c.encode(softLowGate, forKey: .softLowGate)
        try c.encodeIfPresent(lowGateThresholdMgdl, forKey: .lowGateThresholdMgdl)
        try c.encode(iobAdjustManualBoluses, forKey: .iobAdjustManualBoluses)
        try c.encode(manualBolusFromRecommendation, forKey: .manualBolusFromRecommendation)
        try c.encode(manualBolusRecScale, forKey: .manualBolusRecScale)
        try c.encode(uamProjectionMinutes, forKey: .uamProjectionMinutes)
        try c.encode(earlyRiseMinutes, forKey: .earlyRiseMinutes)
        try c.encode(earlyRiseGain, forKey: .earlyRiseGain)
        try c.encode(earlyRiseBgLow, forKey: .earlyRiseBgLow)
        try c.encode(earlyRiseBgHigh, forKey: .earlyRiseBgHigh)
        try c.encode(earlyRiseSlopeThreshold, forKey: .earlyRiseSlopeThreshold)
        try c.encode(dynIsfMultHigh, forKey: .dynIsfMultHigh)
        try c.encode(dynIsfLowAnchor, forKey: .dynIsfLowAnchor)
        try c.encode(dynIsfHighAnchor, forKey: .dynIsfHighAnchor)
        try c.encode(uncertaintyCapEnabled, forKey: .uncertaintyCapEnabled)
        try c.encode(uncertaintyK, forKey: .uncertaintyK)
        try c.encode(uncertaintyFmax, forKey: .uncertaintyFmax)
        try c.encode(uncertaintyLow, forKey: .uncertaintyLow)
        try c.encode(glucoseLevelIsfGain, forKey: .glucoseLevelIsfGain)
        try c.encode(glucoseLevelIsfWindowMin, forKey: .glucoseLevelIsfWindowMin)
        try c.encode(glucoseLevelIsfMin, forKey: .glucoseLevelIsfMin)
        try c.encode(glucoseLevelIsfMax, forKey: .glucoseLevelIsfMax)
        try c.encode(uncertaintyDecoupleSensitivityAdjust, forKey: .uncertaintyDecoupleSensitivityAdjust)
        try c.encode(applicationFactor, forKey: .applicationFactor)
        try c.encode(highCorrectionEnabled, forKey: .highCorrectionEnabled)
        try c.encode(highCorrectionRiseGain, forKey: .highCorrectionRiseGain)
        try c.encode(highCorrectionEffectDurationMinutes, forKey: .highCorrectionEffectDurationMinutes)
        try c.encode(highCorrectionFastOffVelocity, forKey: .highCorrectionFastOffVelocity)
        try c.encodeIfPresent(oapsMaxSmbBasalMinutes, forKey: .oapsMaxSmbBasalMinutes)
        try c.encodeIfPresent(oapsDia, forKey: .oapsDia)
        try c.encodeIfPresent(oapsPrefsJson, forKey: .oapsPrefsJson)
        try c.encodeIfPresent(oapsAfScheduleCSV, forKey: .oapsAfScheduleCSV)
        try c.encodeIfPresent(oapsOverridePresets, forKey: .oapsOverridePresets)
        try c.encode(oapsSmoothGlucose, forKey: .oapsSmoothGlucose)
        try c.encode(oapsPumpPulse, forKey: .oapsPumpPulse)
        try c.encode(postlowSuppressMgdl, forKey: .postlowSuppressMgdl)
        try c.encode(postlowWindowMin, forKey: .postlowWindowMin)
        try c.encode(postlowThresholdMgdl, forKey: .postlowThresholdMgdl)
        try c.encode(postlowTrendGain, forKey: .postlowTrendGain)
        try c.encode(postlowIsfMult, forKey: .postlowIsfMult)
        try c.encode(postlowRcRiseScale, forKey: .postlowRcRiseScale)
        try c.encode(postlowRcBgMax, forKey: .postlowRcBgMax)
        try c.encode(riseGateSlope, forKey: .riseGateSlope)
        try c.encode(riseGateRcRiseScale, forKey: .riseGateRcRiseScale)
        try c.encode(riseGateBgMax, forKey: .riseGateBgMax)
        try c.encode(sigmaBandK, forKey: .sigmaBandK)
        try c.encode(sigmaBandHorizonMin, forKey: .sigmaBandHorizonMin)
        try c.encode(sigmaBandTaperMin, forKey: .sigmaBandTaperMin)
        try c.encode(sigmaScalingH, forKey: .sigmaScalingH)
        try c.encode(sigmaEwmaLambda, forKey: .sigmaEwmaLambda)
        try c.encode(sigmaNoiseMgdl, forKey: .sigmaNoiseMgdl)
        try c.encode(calmHighAfScale, forKey: .calmHighAfScale)
        try c.encode(calmHighBgMin, forKey: .calmHighBgMin)
        try c.encode(calmHighSigmaMax, forKey: .calmHighSigmaMax)
        try c.encode(sigmaBandCobGate, forKey: .sigmaBandCobGate)
        try c.encode(calmHighCobGate, forKey: .calmHighCobGate)
        try c.encode(calmHighMinSlope.isFinite ? calmHighMinSlope : -1e30, forKey: .calmHighMinSlope)
        try c.encode(calmHighTargetDelta, forKey: .calmHighTargetDelta)
        try c.encode(lowGateRiseDrop, forKey: .lowGateRiseDrop)
        try c.encode(lowGateRiseSlope, forKey: .lowGateRiseSlope)
        try c.encode(lowGateRiseBgMin, forKey: .lowGateRiseBgMin)
        try c.encode(autoBolusMinIntervalMin, forKey: .autoBolusMinIntervalMin)
        try c.encode(autoBolusPred30Min, forKey: .autoBolusPred30Min)
        try c.encode(primerMgdl, forKey: .primerMgdl)
        try c.encode(primerSlope, forKey: .primerSlope)
        try c.encode(primerRise, forKey: .primerRise)
        try c.encode(primerLockoutMin, forKey: .primerLockoutMin)
        try c.encode(primerTempMin, forKey: .primerTempMin)
        try c.encode(runwayFraction, forKey: .runwayFraction)
        try c.encode(sigmaPrior, forKey: .sigmaPrior)
        try c.encode(sigmaPriorSteps, forKey: .sigmaPriorSteps)
        try c.encode(runwayZ, forKey: .runwayZ)
        try c.encode(runwayHorizonMin, forKey: .runwayHorizonMin)
        try c.encode(runwayMaxMgdl, forKey: .runwayMaxMgdl)
        try c.encode(runwayBgMin, forKey: .runwayBgMin)
        try c.encode(runwayCobGate, forKey: .runwayCobGate)
        try c.encode(runwayCobMaxG, forKey: .runwayCobMaxG)
        try c.encode(runwayCobFadeG, forKey: .runwayCobFadeG)
        try c.encode(splitCurvePeakMin, forKey: .splitCurvePeakMin)
        try c.encode(splitCurveDurationMin, forKey: .splitCurveDurationMin)
        try c.encode(splitCurvePart, forKey: .splitCurvePart)
        try c.encode(splitRiseMgdl, forKey: .splitRiseMgdl)
        try c.encode(descentRcRiseScale, forKey: .descentRcRiseScale)
        try c.encode(sigmaBandDescentGate, forKey: .sigmaBandDescentGate)
        try c.encode(descentHighBgMin, forKey: .descentHighBgMin)
        try c.encode(descentWindowMin, forKey: .descentWindowMin)
        try c.encode(descentSlopeMax, forKey: .descentSlopeMax)
        try c.encode(sigmaBandBaseline, forKey: .sigmaBandBaseline)
        try c.encode(sigmaBandFixedSigma, forKey: .sigmaBandFixedSigma)
        try c.encode(sigmaBandGuardOnly, forKey: .sigmaBandGuardOnly)
        try c.encode(negativeInsulinDamper, forKey: .negativeInsulinDamper)
        try c.encode(nidAnchorAlpha, forKey: .nidAnchorAlpha)
        try c.encode(nidMarginalSlope, forKey: .nidMarginalSlope)
        try c.encode(nidLagMin, forKey: .nidLagMin)
        try c.encode(basalLockBg, forKey: .basalLockBg)
        try c.encode(sensDampWindowMin, forKey: .sensDampWindowMin)
        try c.encode(sensDampThresholdRate, forKey: .sensDampThresholdRate)
        try c.encode(sensDampGain, forKey: .sensDampGain)
        try c.encode(sensDampMax, forKey: .sensDampMax)
    }
}

/// A period in which the slow RC multiplier may go down to `min` (more insulin) instead of the configured slowRcMin.
public struct SlowRcGateWindow: Sendable, Equatable {
    public var start: Date
    public var end: Date
    public var min: Double
    public init(start: Date, end: Date, min: Double) { self.start = start; self.end = end; self.min = min }
}
