// SimulateCommand.swift — `loop-eval simulate` subcommand for closed-loop
// counterfactual simulation.
//
// Differs from `bench` in that the candidate's per-step decisions are made
// against its own counterfactual BG history (with feedback) rather than the
// actual CGM. This corrects the linearization's drift bias for aggressive
// candidates like IRC/dynamic-ISF where dose-delta impact compounds.

import ArgumentParser
import EvalCore
import Foundation
import LoopAlgorithm

@available(macOS 10.15, macCatalyst 13, iOS 13, tvOS 13, watchOS 6, *)
struct SimulateCommand: AsyncParsableCommand {

    static let configuration = CommandConfiguration(
        commandName: "simulate",
        abstract: "Closed-loop counterfactual simulation (full feedback) — slower than bench but accurate for aggressive candidates.",
        discussion: """
        Settings can also come from a JSON config file, arranged by the sections below:
        data, mode, deployment, candidate, person, body, plant, loop-experiments, openaps.
        Keys are flag names; in candidate sections the "candidate-" prefix may be dropped.
        A file may "include" others. See SimulateConfig.swift.

        --config FILE.json: read settings from a file (repeatable, later files win).
        --set section.key=value: one setting (the value is parsed as JSON, else a string).
        --show-config: print the expanded command line and exit.

        Precedence, lowest first: the export's replay_config.json (with
        deployment.from-replay-config), config files, --set, command-line flags.
        """
    )

    // Flags, grouped by what they configure (SimulateFlags.swift). The group sections are what
    // `simulate --help` prints; the properties keep their old names through forwarding accessors.
    @OptionGroup(title: SimulateSection.data.title) var data: SimulateDataFlags
    @OptionGroup(title: SimulateSection.mode.title) var mode: SimulateModeFlags
    @OptionGroup(title: SimulateSection.deployment.title) var deployment: SimulateDeploymentFlags
    @OptionGroup(title: SimulateSection.candidate.title) var candidate: SimulateCandidateFlags
    @OptionGroup(title: SimulateSection.person.title) var person: SimulatePersonFlags
    @OptionGroup(title: SimulateSection.body.title) var body: SimulateBodyFlags
    @OptionGroup(title: SimulateSection.plant.title) var plant: SimulatePlantFlags
    @OptionGroup(title: SimulateSection.loopExperiments.title) var loopExperiments: SimulateLoopExperimentFlags
    @OptionGroup(title: SimulateSection.openaps.title) var openaps: SimulateOpenAPSFlags

    mutating func run() async throws {
        var exportProvenance: (version: Int?, warnings: [String])? = nil
        let startDate = try parseISO8601Date(start)
        let endDate = try parseISO8601Date(end)
        guard endDate > startDate else { throw ValidationError("--end must be after --start") }
        let interval = DateInterval(start: startDate, end: endDate)
        // ONE donor clock for the whole run. Three things read a local hour and, before 2026-12-17,
        // each resolved it differently: the low-response curve's day/night split read
        // therapy.json's `utcOffsetTimeline` and fell back to UTC with a provenance warning; the
        // hourly multipliers (--candidate-needs-hourly, --candidate-isf-hourly) and the hazard
        // form's `night` covariate read --local-timezone, which fell back to `TimeZone.current` --
        // THE HOST MACHINE'S ZONE. Measured on i023 (America/Chicago) with
        // `--candidate-needs-hourly` 1.3 over hours 0-5, the same command, same export, on three
        // host zones: TIR 82.80 / 82.61 / 83.54, t<70 12.92 / 11.05 / 12.75 and t<54 4.36 / 2.69 /
        // 4.74 -- the guard metric nearly doubling on nothing but which machine ran it, and the
        // curve meanwhile reading UTC in all three, so one run held two different clocks. With the
        // flag passed, all three host zones agree to the last printed digit.
        // `scheduleTimeZoneIdentifier` has been in therapy.json since ETL v31 and is already
        // decoded into `TherapySettings.scheduleTimeZone`; the engine installs it as the process
        // default for oref's internal lookups (ClosedLoopSimulator, "Run in the USER's timezone").
        // These two paths simply did not consult it. 206 of 206 ice_v33 donors carry it, 30
        // distinct zones from America/Los_Angeles to Europe/Istanbul, so it resolves the pool that
        // predates `utcOffsetTimeline` (v35) with no re-export and no flag.
        let explicitTz = localTimezone.flatMap { TimeZone(identifier: $0) }
        // The PERSON's clock, not the pump's schedule anchor: these differ for 34 of 72 rep_v33 and
        // 79 of 206 ice_v35 donors that carry both. See donorLocalClock.
        let exportTz = Self.donorLocalClock(dataDir: dataDir)
        // Explicit beats the export: a caller passing the per-day modal zone from a pool's
        // tz_daily.csv is being more specific than one identifier for the whole window.
        let donorTz = explicitTz ?? exportTz
        // The person's recorded offset PER INTERVAL, which is the only form that answers for a donor
        // who moved inside the window (TIDEPOOL-358). An explicit --local-timezone suppresses it: a
        // caller naming a zone is naming the clock for the whole run, and silently overriding that
        // with the export would make the flag a no-op on exactly the donors it was passed for.
        let recordedOffsets = explicitTz == nil ? Self.donorRecordedOffsetRows(dataDir: dataDir) : nil
        // Last resort for the things that still read ONE zone (oref's profile lookups, the
        // low-response night window): the first recorded offset, so a mover gets its own first
        // interval rather than the HOST's zone. The per-local-hour paths do not read this.
        let firstRecordedTz = recordedOffsets?.first.map { TimeZone(secondsFromGMT: Int($0[1]) * 60) } ?? nil
        let resolvedTz: TimeZone = donorTz ?? firstRecordedTz ?? .current
        let clockInfo: LocalClockInfo = {
            if let id = localTimezone, explicitTz != nil {
                return LocalClockInfo(source: "--local-timezone \(id)",
                                      offsetsMinutes: [resolvedTz.secondsFromGMT(for: interval.start) / 60],
                                      perInterval: false)
            }
            if let rows = recordedOffsets {
                var seen: [Int] = []
                for r in rows where !seen.contains(Int(r[1])) { seen.append(Int(r[1])) }
                return LocalClockInfo(source: "therapy.json utcOffsetTimeline",
                                      offsetsMinutes: seen, perInterval: seen.count > 1)
            }
            if let tz = exportTz {
                return LocalClockInfo(source: "therapy.json scheduleTimeZoneIdentifier \(tz.identifier)",
                                      offsetsMinutes: [tz.secondsFromGMT(for: interval.start) / 60], perInterval: false)
            }
            return LocalClockInfo(source: "HOST machine zone \(resolvedTz.identifier) -- no donor clock in the export and no --local-timezone",
                                  offsetsMinutes: [resolvedTz.secondsFromGMT(for: interval.start) / 60], perInterval: false)
        }()

        // A Tidepool export ships its edited carbs' as-seen versions (carb_revisions.json,
        // ETL v25); replay them unless an overlay was given explicitly.
        if carbRevisionsJson == nil, let dir = dataDir {
            let p = URL(fileURLWithPath: dir).appendingPathComponent("carb_revisions.json").path
            if FileManager.default.fileExists(atPath: p) {
                carbRevisionsJson = p
                printStderr("Using the dataset's carb revisions (carb_revisions.json)\n")
            }
        }

        // Class-1 emulation: reproduce deployed Loop main's basal-IOB ripple (pre-PR#35).
        InsulinMathCompat.useLegacyBasalRippleIOB = legacyBasalIob

        let hourlyISF: [Double]?
        if let csv = candidateIsfHourly {
            let parts = csv.split(separator: ",").map { Double($0.trimmingCharacters(in: .whitespaces)) }
            guard parts.count == 24, parts.allSatisfy({ $0 != nil }) else {
                throw ValidationError("--candidate-isf-hourly requires exactly 24 comma-separated numbers")
            }
            hourlyISF = parts.map { $0! }
        } else { hourlyISF = nil }

        let baselinePreset = try parseInsulinType(insulinType)

        // App factor is a property of the real Loop deployment → both arms share it.
        // Candidate inherits unless explicitly overridden (negative sentinel = inherit).
        let effCandidateAppFactor = candidateApplicationFactor < 0 ? applicationFactor : candidateApplicationFactor
        var baselineConfig = EvalConfig(
            applicationFactor: applicationFactor,
            exportForecastCurve: exportForecastCurve,
            evalStep: TimeInterval(stepMinutes) * 60,
            includeFutureInsulin: oracleFutureInputs,
            includeFutureCarbs: oracleFutureInputs,
            insulinLookbackHours: insulinLookbackHours,
            glucoseLookbackHours: glucoseLookbackHours,
            useIntegralRC: integralRC,
            useIntegralRCClamp: integralRCClamp,
            bolusIncrement: candidateBolusIncrement,
            tempBasalIncrement: candidateTempBasalIncrement,
            basalPulseQuantum: basalPulseQuantum,
            kalmanSmoothing: !noKalman,
            simRawGlucose: simRawGlucose,
            clipInProgressTempBasal: clipInProgressTempBasal,
            useMidAbsorptionISF: midAbsorptionIsf,
            adaptiveCarbAbsorption: adaptiveCarbAbsorption,
            carbRevisionsPath: carbRevisionsJson,
            overrideTargetsPath: overrideTargetsJson,
            sensitivityMultiplier: sensitivityMultiplier,
            localTimezone: resolvedTz,
            utcOffsetTimeline: recordedOffsets,
            momentumGradualTransitionsThreshold: noGradualTransitionsGate ? nil : 40,
            useLegacyRCDecay: legacyRcDecay,
            useAsymmetricMomentum: asymmetricMomentum
        )
        baselineConfig.useTempBasalStrategy = tempBasalStrategy
        baselineConfig.carbAbsorptionOverrun = carbAbsorptionOverrun

        let crHalfWidth: Double = (candidateTargetWidth ?? 0) / 2
        let crOverrideLow: Double? = candidateTargetMid.map { $0 - crHalfWidth }
        let crOverrideHigh: Double? = candidateTargetMid.map { $0 + crHalfWidth }
        var candidateConfig = EvalConfig(
            glucoseBasedApplicationFactor: candidateGbaf,
            gbafLowAnchor: candidateGbafLowAnchor,
            gbafHighAnchor: candidateGbafHighAnchor,
            gbafFactorLow: candidateGbafFactorLow,
            gbafFactorHigh: candidateGbafFactorHigh,
            gbafForecastKeyed: candidateGbafForecastKeyed,
            gbafForecastMinGuard: candidateGbafForecastMinGuard,
            softLowGate: candidateSoftLowGate,
            lowGateThresholdMgdl: candidateLowGateThreshold,
            iobAdjustManualBoluses: candidateIobAdjustManualBoluses,
            manualBolusFromRecommendation: candidateManualBolusFromRecommendation,
            manualBolusRecScale: candidateManualBolusRecScale,
            uamProjectionMinutes: candidateUamMinutes,
            earlyRiseMinutes: candidateEarlyRiseMinutes,
            earlyRiseGain: candidateEarlyRiseGain,
            earlyRiseBgLow: candidateEarlyRiseBgLow,
            earlyRiseBgHigh: candidateEarlyRiseBgHigh,
            earlyRiseSlopeThreshold: candidateEarlyRiseSlopeThreshold,
            dynIsfMultHigh: candidateDynisfMultHigh,
            dynIsfLowAnchor: candidateDynisfLowAnchor,
            dynIsfHighAnchor: candidateDynisfHighAnchor,
            uncertaintyCapEnabled: candidateUncertaintyCap,
            uncertaintyK: candidateUncertaintyK,
            uncertaintyFmax: candidateUncertaintyFmax,
            uncertaintyLow: candidateUncertaintyLow,
            glucoseLevelIsfGain: candidateGlucoseLevelIsfGain,
            glucoseLevelIsfWindowMin: candidateGlucoseLevelIsfWindowMin,
            glucoseLevelIsfMin: candidateGlucoseLevelIsfMin,
            glucoseLevelIsfMax: candidateGlucoseLevelIsfMax,
            uncertaintyDecoupleSensitivityAdjust: candidateUncertaintyDecouple,
            applicationFactor: effCandidateAppFactor,
            highCorrectionEnabled: candidateHighCorrection,
            highCorrectionRiseGain: candidateHighCorrectionRiseGain,
            highCorrectionEffectDurationMinutes: candidateHighCorrectionEffectMin,
            highCorrectionFastOffVelocity: candidateHighCorrectionFastOffVelocity,
            oapsMaxSmbBasalMinutes: candidateOapsMaxSmbMin,
            postlowSuppressMgdl: candidatePostlowSuppress,
            postlowWindowMin: candidatePostlowWindow,
            postlowThresholdMgdl: candidatePostlowThreshold,
            postlowTrendGain: candidatePostlowTrendGain,
            postlowIsfMult: candidatePostlowIsfMult,
            postlowRcRiseScale: candidatePostlowRcRiseScale,
            postlowRcBgMax: candidatePostlowRcBgMax,
            riseGateSlope: candidateRiseGateSlope,
            riseGateRcRiseScale: candidateRiseGateRcRiseScale,
            riseGateBgMax: candidateRiseGateBgMax,
            sigmaBandK: candidateSigmaBandK,
            sigmaBandHorizonMin: candidateSigmaBandHorizonMin,
            sigmaBandTaperMin: candidateSigmaBandTaperMin,
            sigmaScalingH: candidateSigmaH,
            sigmaEwmaLambda: candidateSigmaLambda,
            sigmaNoiseMgdl: candidateSigmaNoise,
            calmHighAfScale: candidateCalmHighAfScale,
            calmHighBgMin: candidateCalmHighBg,
            calmHighSigmaMax: candidateCalmHighSigmaMax,
            sigmaBandCobGate: candidateSigmaBandCobGate,
            calmHighCobGate: candidateCalmHighCobGate,
            calmHighMinSlope: candidateCalmHighMinSlope ?? -.infinity,
            calmHighTargetDelta: candidateCalmHighTargetDelta,
            lowGateRiseDrop: candidateLowGateRiseDrop,
            lowGateRiseSlope: candidateLowGateRiseSlope,
            lowGateRiseBgMin: candidateLowGateRiseBgMin,
            autoBolusMinIntervalMin: candidateAutoBolusMinIntervalMin,
            autoBolusPred30Min: candidateAutoBolusPred30Min,
            primerMgdl: candidatePrimerMgdl,
            primerSlope: candidatePrimerSlope,
            primerRise: candidatePrimerRise,
            primerLockoutMin: candidatePrimerLockoutMin,
            primerTempMin: candidatePrimerTempMin,
            runwayFraction: candidateRunwayFraction,
            sigmaPrior: candidateSigmaPrior,
            sigmaPriorSteps: candidateSigmaPriorSteps,
            runwayZ: candidateRunwayZ,
            runwayHorizonMin: candidateRunwayHorizonMin,
            runwayMaxMgdl: candidateRunwayMaxMgdl,
            runwayBgMin: candidateRunwayBgMin,
            runwayCobGate: candidateRunwayCobGate,
            runwayCobMaxG: candidateRunwayCobMaxG,
            runwayCobFadeG: candidateRunwayCobFadeG,
            splitCurvePeakMin: splitCurvePeakMin,
            splitCurvePart: splitCurvePart,
            descentRcRiseScale: candidateDescentRcRiseScale,
            sigmaBandDescentGate: candidateSigmaBandDescentGate,
            descentHighBgMin: candidateDescentHighBgMin,
            descentWindowMin: candidateDescentWindowMin,
            descentSlopeMax: candidateDescentSlopeMax,
            sigmaBandBaseline: candidateSigmaBandBaseline,
            sigmaBandFixedSigma: candidateSigmaBandFixedSigma,
            sigmaBandGuardOnly: candidateSigmaBandGuardOnly,
            negativeInsulinDamper: candidateNegativeInsulinDamper,
            nidAnchorAlpha: candidateNidAnchorAlpha,
            nidMarginalSlope: candidateNidMarginalSlope,
            nidLagMin: candidateNidLagMin,
            basalLockBg: candidateBasalLockBg,
            sensDampWindowMin: candidateSensDampWindow,
            sensDampThresholdRate: candidateSensDampThreshold,
            sensDampGain: candidateSensDampGain,
            sensDampMax: candidateSensDampMax,
            evalStep: TimeInterval(stepMinutes) * 60,
            includeFutureInsulin: oracleFutureInputs,
            includeFutureCarbs: oracleFutureInputs,
            glucoseLookbackHours: glucoseLookbackHours,
            useIntegralRC: candidateIntegralRC || integralRC,
            useIntegralRCClamp: candidateIntegralRCClamp || integralRCClamp,
            ircDropGainScale: candidateIrcDropScale,
            ircRiseGainScale: candidateIrcRiseScale,
            asymmetricStandardRC: candidateAsymmetricStdRc,
            ircLowMemoryScale: candidateIrcLowMemoryScale,
            ircDropDurationScale: candidateIrcDropDurationScale,
            ircRiseDurationScale: candidateIrcRiseDurationScale,
            sensitiveModeTauSec: candidateSensitiveModeTauMin * 60,
            sensitiveModeGain: candidateSensitiveModeGain,
            iceRiseBoostGain: candidateIceRiseBoostGain,
            iceRiseBoostBgLo: candidateIceRiseBoostBgLo,
            iceRiseBoostBgHi: candidateIceRiseBoostBgHi,
            iceRiseBoostTauSec: candidateIceRiseBoostTauMin * 60,
            iceRiseBoostThresh: candidateIceRiseBoostThresh,
            iceRiseBoostSensSuppress: candidateIceRiseBoostSensSuppress,
            iceRiseBoostIsfFadeLo: candidateIceRiseBoostIsfFadeLo,
            iceRiseBoostIsfFadeHi: candidateIceRiseBoostIsfFadeHi,
            bolusIncrement: candidateBolusIncrement,
            tempBasalIncrement: candidateTempBasalIncrement,
            basalPulseQuantum: basalPulseQuantum,
            correctionRangeOverrideLow: crOverrideLow,
            correctionRangeOverrideHigh: crOverrideHigh,
            kalmanSmoothing: !noKalman,
            simRawGlucose: simRawGlucose,
            clipInProgressTempBasal: candidateClipInProgressTempBasal,
            useMidAbsorptionISF: candidateClass2 || midAbsorptionIsf,
            adaptiveCarbAbsorption: adaptiveCarbAbsorption,
            carbRevisionsPath: carbRevisionsJson,
            overrideTargetsPath: overrideTargetsJson,
            sensitivityMultiplier: candidateSensitivityMultiplier ?? sensitivityMultiplier,
            sensitivityHourlyMultipliers: hourlyISF,
            localTimezone: resolvedTz,
            utcOffsetTimeline: recordedOffsets,
            positiveVelocityCap: candidateMomentumCap,
            momentumGradualTransitionsThreshold: (noGradualTransitionsGate && !candidateClass2) ? nil : 40,
            useLegacyRCDecay: legacyRcDecay && !candidateClass2,
            useAsymmetricMomentum: candidateAsymmetricMomentum || asymmetricMomentum,
            momentumAlphaSlow: candidateMomentumAlphaSlow,
            momentumAlphaFast: candidateMomentumAlphaFast
        )
        // Slow (day-scale) RC: set post-construction for the same reason as the block below.
        candidateConfig.slowRcTauSec = candidateSlowRcTauMin * 60
        candidateConfig.slowRcGain = candidateSlowRcGain
        candidateConfig.slowRcMin = candidateSlowRcMin
        candidateConfig.slowRcMax = candidateSlowRcMax
        candidateConfig.slowRcIntegral = candidateSlowRcMode == "integral"
        candidateConfig.slowRcClipMgdl = candidateSlowRcClipMgdl
        candidateConfig.slowRcClipP = loopExperiments.candidateSlowRcClipP
        candidateConfig.primerSmooth = loopExperiments.candidatePrimerSmooth
        candidateConfig.primerSlopeW = loopExperiments.candidatePrimerSlopeW
        candidateConfig.primerRiseW = loopExperiments.candidatePrimerRiseW
        candidateConfig.primerLowW = loopExperiments.candidatePrimerLowW
        candidateConfig.slowRcLeakSec = candidateSlowRcLeakMin * 60
        candidateConfig.slowRcPostlowFreezeSec = candidateSlowRcPostlowFreezeMin * 60
        candidateConfig.slowRcQuietSec = loopExperiments.candidateSlowRcQuietMin * 60
        candidateConfig.slowRcScheduleFeed = candidateSlowRcScheduleFeed
        candidateConfig.slowRcWindowSec = candidateSlowRcWindowMin * 60
        candidateConfig.slowRcRecomputeSec = candidateSlowRcRecomputeMin * 60
        candidateConfig.slowRcNeeds = candidateSlowRcNeeds
        candidateConfig.slowRcLowShrink = candidateSlowRcLowShrink
        candidateConfig.descentIsfScale = loopExperiments.candidateDescentIsfScale
        candidateConfig.descentTargetRaise = loopExperiments.candidateDescentTargetRaise
        candidateConfig.coverK = loopExperiments.candidateCoverK
        candidateConfig.carbKeepFraction = loopExperiments.candidateCarbKeepFraction
        candidateConfig.carbKeepSeed = loopExperiments.candidateCarbKeepSeed
        candidateConfig.carbStopAfterDays = loopExperiments.candidateStopEntriesAfterDays
        candidateConfig.carbThinBolusBeforeMin = loopExperiments.candidateCarbThinBolusBeforeMin
        candidateConfig.carbThinBolusAfterMin = loopExperiments.candidateCarbThinBolusAfterMin
        guard ["all", "meal", "correction"].contains(loopExperiments.candidateManualBolusClass),
              (0...1).contains(loopExperiments.candidateManualBolusKeepFraction), loopExperiments.candidateManualBolusScale >= 0
        else { throw ValidationError("--candidate-manual-bolus-class must be all, meal or correction; -keep-fraction in 0...1; -scale >= 0.") }
        candidateConfig.manualBolusKeepFraction = loopExperiments.candidateManualBolusKeepFraction
        candidateConfig.manualBolusKeepSeed = loopExperiments.candidateManualBolusKeepSeed
        candidateConfig.manualBolusKeepClass = loopExperiments.candidateManualBolusClass
        candidateConfig.manualBolusScale = loopExperiments.candidateManualBolusScale
        candidateConfig.coverBgMin = loopExperiments.candidateCoverBgMin
        candidateConfig.coverIsfScale = loopExperiments.candidateCoverIsfScale
        candidateConfig.coverRcRiseScale = loopExperiments.candidateCoverRcRiseScale
        candidateConfig.entryHighMinutes = loopExperiments.candidateEntryHighMin
        candidateConfig.entryHighBg = loopExperiments.candidateEntryHighBg
        candidateConfig.entryHighTrendMin = loopExperiments.candidateEntryHighTrendMin
        candidateConfig.entryHighWindowMin = loopExperiments.candidateEntryHighWindowMin
        candidateConfig.entryHighAbsorptionMin = loopExperiments.candidateEntryHighAbsorptionMin
        candidateConfig.entryHighAfScale = loopExperiments.candidateEntryHighAfScale
        candidateConfig.entryHighCarbScale = loopExperiments.candidateEntryHighCarbScale
        candidateConfig.entryBackdateMinutes = loopExperiments.candidateEntryBackdateMin
        candidateConfig.entryBackdateBg = loopExperiments.candidateEntryBackdateBg
        candidateConfig.primerDetThreshold = loopExperiments.candidatePrimerDetThreshold
        candidateConfig.withholdNoRiseP = loopExperiments.candidateWithholdP
        candidateConfig.withholdRaise = loopExperiments.candidateWithholdRaise
        if let path = loopExperiments.candidateSignalCsv {
            let iso = ISO8601DateFormatter(); iso.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            let isoPlain = ISO8601DateFormatter()
            var rows: [(Date, Double, Double)] = []
            for line in try String(contentsOfFile: path, encoding: .utf8).split(separator: "\n").dropFirst() {
                let f = line.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                guard f.count >= 3, let d = iso.date(from: f[0]) ?? isoPlain.date(from: f[0]) else { continue }
                rows.append((d, Double(f[1]) ?? .nan, Double(f[2]) ?? .nan))
            }
            rows.sort { $0.0 < $1.0 }
            candidateConfig.signalTimes = rows.map { $0.0 }; candidateConfig.signalDet = rows.map { $0.1 }; candidateConfig.signalNoRise = rows.map { $0.2 }
        }
        if let path = candidateSlowRcGateJson {
            let obj = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: path))) as? [String: Any] ?? [:]
            let iso = ISO8601DateFormatter(); iso.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            let isoPlain = ISO8601DateFormatter()
            func date(_ v: Any?) -> Date? { (v as? String).flatMap { iso.date(from: $0) ?? isoPlain.date(from: $0) } }
            candidateConfig.slowRcGateWindows = (obj["windows"] as? [[String: Any]] ?? []).compactMap { w in
                guard let s = date(w["start"]), let e = date(w["end"]), let m = w["min"] as? Double else { return nil }
                return SlowRcGateWindow(start: s, end: e, min: m)
            }.sorted { $0.start < $1.start }
            candidateConfig.slowRcResets = (obj["resets"] as? [Any] ?? []).compactMap(date).sorted()
        }
        guard candidatePlateauUamMinutes >= 0, candidatePlateauUamGain >= 0 else { throw ValidationError("--candidate-plateau-uam-minutes/-gain must be >= 0.") }
        candidateConfig.plateauUamMinutes = candidatePlateauUamMinutes
        candidateConfig.plateauUamGain = candidatePlateauUamGain
        let fadeModes = ["off": 0, "fade": 1, "full": 2]
        guard let fadeMode = fadeModes[candidateFadeRise], candidateFadeRiseMaxMinutes > 0 else { throw ValidationError("--candidate-fade-rise must be off, fade or full; --candidate-fade-rise-max-minutes > 0.") }
        candidateConfig.fadeRiseMode = fadeMode
        candidateConfig.fadeRiseMaxMinutes = candidateFadeRiseMaxMinutes
        // Set post-construction to keep the EvalConfig(...) literal under the
        // Swift type-checker's expression-complexity limit. Property assignment is
        // also order-free — prefer adding NEW candidate flags here rather than
        // threading them into the positional EvalConfig(...) literal above.
        candidateConfig.useTempBasalStrategy = tempBasalStrategy
        candidateConfig.carbAbsorptionOverrun = carbAbsorptionOverrun
        if let path = candidateExerciseWindowsCsv {
            guard let text = try? String(contentsOfFile: path, encoding: .utf8) else { throw ValidationError("cannot read --candidate-exercise-windows-csv \(path)") }
            let iso = ISO8601DateFormatter()
            candidateConfig.exerciseWindows = text.split(whereSeparator: \.isNewline).dropFirst().compactMap { line in
                let p = line.split(separator: ",").map { String($0).trimmingCharacters(in: .whitespaces) }
                guard p.count >= 2, let s = iso.date(from: p[0]), let e = iso.date(from: p[1]), e > s else { return nil }
                return DateInterval(start: s, end: e)
            }.sorted { $0.end < $1.end }
        }
        guard candidatePostExerciseIsfMult > 0, candidatePostExerciseHours >= 0, candidatePostExerciseFadeHours >= 0 else {
            throw ValidationError("--candidate-post-exercise-isf-mult must be > 0 and -hours/-fade-hours >= 0.")
        }
        candidateConfig.postExerciseIsfMult = candidatePostExerciseIsfMult
        candidateConfig.postExerciseHours = candidatePostExerciseHours
        candidateConfig.postExerciseFadeHours = candidatePostExerciseFadeHours
        candidateConfig.postExerciseRunwayOff = candidatePostExerciseRunwayOff
        candidateConfig.basalRateMultiplier = candidateBasalRateMultiplier
        // "Overall insulin needs" preset-style factor f: basal ×f, ISF ÷f, CR ÷f.
        // Composes multiplicatively with the individual multipliers set above/in the literal.
        if let needs = candidateInsulinNeeds {
            candidateConfig.basalRateMultiplier   *= needs
            candidateConfig.sensitivityMultiplier *= 1.0 / needs
            candidateConfig.carbRatioMultiplier   *= 1.0 / needs
        }
        if (candidateNeedsHourly != nil || candidateIsfHourly != nil || candidateTargetHourly != nil),
           donorTz == nil, recordedOffsets == nil {
            // One failure is left. The other -- a donor whose recorded offset MOVES inside the window --
            // was refused here until 2026-12-20 and is now answered per interval (TIDEPOOL-358): the move
            // is the record, so telling the caller to pass one zone was telling them to be wrong on
            // purpose. That refusal's removal is what the change is: every donor of rep_v33 (83 -> 159)
            // and ice_v35 (127 -> 206) now resolves.
            throw ValidationError("""
                per-local-hour multipliers need the donor's clock, and this run has none: \
                therapy.json carries neither a utcOffsetTimeline (ETL v35, the person's recorded offset \
                per interval) nor scheduleTimeZoneIdentifier (v31, the pump's schedule anchor), and no \
                --local-timezone was given, so the hours would be read on the HOST machine's zone. That \
                is not a conservative default and it is not even a fixed one: the same command on three \
                host zones gave t<54 4.36 / 2.69 / 4.74 on one donor. Pass --local-timezone <zone>, or \
                --local-timezone UTC to say deliberately that you mean UTC, or re-export at v35.
                """)
        }
        if let spec = candidateNeedsHourly {
            let csv = spec.hasPrefix("@")
                ? ((try? String(contentsOfFile: String(spec.dropFirst()), encoding: .utf8)) ?? "")
                : spec
            let parts = csv.split(whereSeparator: { $0 == "," || $0 == "\n" })
                .map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }.map { Double($0) }
            guard parts.count == 24, parts.allSatisfy({ $0 != nil && $0! > 0 }) else {
                throw ValidationError("--candidate-needs-hourly requires exactly 24 positive comma-separated numbers")
            }
            let h = parts.map { $0! }
            candidateConfig.needsHourlyMultipliers = h
            let isfH = candidateConfig.sensitivityHourlyMultipliers ?? Array(repeating: 1.0, count: 24)
            candidateConfig.sensitivityHourlyMultipliers = zip(isfH, h).map { $0 / $1 }
        }
        if let spec = candidateTargetHourly {
            let csv = spec.hasPrefix("@")
                ? ((try? String(contentsOfFile: String(spec.dropFirst()), encoding: .utf8)) ?? "")
                : spec
            let parts = csv.split(whereSeparator: { $0 == "," || $0 == "\n" })
                .map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }.map { Double($0) }
            guard parts.count == 24, parts.allSatisfy({ $0 != nil && $0!.isFinite }) else {
                throw ValidationError("--candidate-target-hourly requires exactly 24 comma-separated numbers (mg/dL offsets)")
            }
            let h = parts.map { $0! }
            // All zeros stays nil, so the documented identity is structural rather than numerical.
            if h.contains(where: { $0 != 0 }) {
                candidateConfig.targetHourlyOffsets = h
                candidateConfig.targetHourlyFloor = candidateTargetHourlyFloor
                candidateConfig.targetHourlyAsSchedule = candidateTargetHourlyAsSchedule
            }
        }
        let parsedPatientInsulinModel = try patientInsulinModel.map { try parseInsulinType($0) }
        let parsedControllerInsulinModel = try controllerInsulinModel.map { try parseInsulinType($0) }
        if parsedPatientInsulinModel == .custom || parsedControllerInsulinModel == .custom {
            guard let dur = customInsulinDurationMin, let peak = customInsulinPeakMin else {
                throw ValidationError("a `custom` insulin model needs --custom-insulin-duration-min and --custom-insulin-peak-min.")
            }
            guard peak > 0, dur > 2 * peak else {
                throw ValidationError("--custom-insulin-duration-min (\(dur)) must exceed twice --custom-insulin-peak-min (\(peak)); the exponential model is undefined otherwise.")
            }
            ExponentialInsulinModelPreset.customActionDuration = dur * 60
            ExponentialInsulinModelPreset.customPeakActivity = peak * 60
            printStderr("custom insulin model: peak \(Int(peak)) min, action duration \(Int(dur)) min (+10 min delay)\n")
        } else if customInsulinDurationMin != nil || customInsulinPeakMin != nil {
            throw ValidationError("--custom-insulin-duration-min/--custom-insulin-peak-min only apply with `--controller-insulin-model custom` or `--patient-insulin-model custom`.")
        }
        if splitCurvePeakMin > 0 {
            guard controllerInsulinSwitch.isEmpty else {
                throw ValidationError("--split-curve-peak-min uses the custom2 curve slot; it cannot be combined with --controller-insulin-switch.")
            }
            guard ["ice", "correction", "projection-cob", "projection-rise"].contains(splitCurvePart) else { throw ValidationError("--split-curve-part must be ice, correction, projection-cob or projection-rise.") }
            guard candidateConfig.splitCurveDurationMin > 2 * splitCurvePeakMin else {
                throw ValidationError("--split-curve-peak-min must be under half the second curve's \(Int(candidateConfig.splitCurveDurationMin))-min duration.")
            }
            ExponentialInsulinModelPreset.custom2ActionDuration = candidateConfig.splitCurveDurationMin * 60
            ExponentialInsulinModelPreset.custom2PeakActivity = splitCurvePeakMin * 60
        }
        // Dated controller curve changes. A `DURATION/PEAK` spec takes the first free custom slot.
        var insulinTypeChanges: [InsulinTypeChange] = []
        if !controllerInsulinSwitch.isEmpty {
            let iso = ISO8601DateFormatter()
            var slots: [(dur: Double, peak: Double, preset: ExponentialInsulinModelPreset)] = []
            if parsedPatientInsulinModel == .custom || parsedControllerInsulinModel == .custom,
               let d = customInsulinDurationMin, let p = customInsulinPeakMin {
                slots.append((d, p, .custom))
            }
            for raw in controllerInsulinSwitch {
                let parts = raw.split(separator: "=", maxSplits: 1).map(String.init)
                guard parts.count == 2, let start = iso.date(from: parts[0]) else {
                    throw ValidationError("--controller-insulin-switch expects ISO8601=SPEC (e.g. 2026-09-24T09:03:00Z=180/80); got '\(raw)'.")
                }
                let spec = parts[1]
                let preset: ExponentialInsulinModelPreset
                let dp = spec.split(separator: "/").map { Double($0) }
                if dp.count == 2, let d = dp[0], let p = dp[1] {
                    guard p > 0, d > 2 * p else {
                        throw ValidationError("--controller-insulin-switch \(spec): duration must exceed twice the peak.")
                    }
                    if let hit = slots.first(where: { $0.dur == d && $0.peak == p }) {
                        preset = hit.preset
                    } else {
                        let free: [ExponentialInsulinModelPreset] = [.custom, .custom2].filter { c in !slots.contains { $0.preset == c } }
                        guard let c = free.first else {
                            throw ValidationError("--controller-insulin-switch: at most two distinct custom curves per run.")
                        }
                        if c == .custom {
                            ExponentialInsulinModelPreset.customActionDuration = d * 60
                            ExponentialInsulinModelPreset.customPeakActivity = p * 60
                        } else {
                            ExponentialInsulinModelPreset.custom2ActionDuration = d * 60
                            ExponentialInsulinModelPreset.custom2PeakActivity = p * 60
                        }
                        slots.append((d, p, c)); preset = c
                    }
                } else {
                    preset = try parseInsulinType(spec)
                    if preset == .custom || preset == .custom2 {
                        throw ValidationError("--controller-insulin-switch: give a custom curve as DURATION/PEAK, not by name.")
                    }
                }
                insulinTypeChanges.append(InsulinTypeChange(start: start, preset: preset))
            }
            insulinTypeChanges.sort { $0.start < $1.start }
            for c in insulinTypeChanges {
                let m = c.preset
                printStderr("controller insulin curve from \(iso.string(from: c.start)): \(m) (peak \(Int(m.peakActivity / 60)) min, action duration \(Int(m.actionDuration / 60)) min)\n")
            }
        }
        if dataDir != nil && insulinType != "rapidActingAdult" && controllerInsulinModel == nil {
            printStderr("WARNING: --insulin-type is IGNORED with --data-dir (the model comes from therapy.json). Use --controller-insulin-model to override it.\n")
        }
        if let pm = parsedPatientInsulinModel, pm == baselinePreset {
            printStderr("note: --patient-insulin-model \(patientInsulinModel!) matches --insulin-type; plant and controller are the same model (a no-op).\n")
        }
        guard let parsedBodyISF = BodyISF(argument: patientIsf) else {
            throw ValidationError("--patient-isf takes calculated, schedule, controller or a positive mg/dL/U; got \(patientIsf).")
        }
        candidateConfig.oapsDia = candidateOapsDia
        candidateConfig.oapsSmoothGlucose = candidateOapsSmoothGlucose
        candidateConfig.oapsPumpPulse = candidateOapsPumpPulse
        if let pj = candidateOapsPrefsJson {
            candidateConfig.oapsPrefsJson = try Self.jsonObjectArgument(pj, flag: "--candidate-oaps-prefs-json")
        }
        if let op = candidateOapsOverridePresets {
            candidateConfig.oapsOverridePresets = try Self.jsonObjectArgument(op, flag: "--candidate-oaps-override-presets")
        }
        if let afc = candidateOapsAfCsv {
            candidateConfig.oapsAfScheduleCSV = (try? String(contentsOfFile: afc, encoding: .utf8)) ?? nil
        }
        candidateConfig.insulinLookbackHours = insulinLookbackHours
        candidateConfig.carbLookbackHours = carbLookbackHours
        baselineConfig.carbLookbackHours = carbLookbackHours
        // RC/momentum absolute windows (how far back / how far forward). nil ⇒ deployed defaults.
        candidateConfig.momentumProjectionMinutes = candidateMomentumProjectionMin
        candidateConfig.momentumDataIntervalMinutes = candidateMomentumLookbackMin
        candidateConfig.rcRetrospectionMinutes = candidateRcRetrospectionMin
        candidateConfig.rcEffectDurationMinutes = candidateRcEffectDurationMin

        let dataSource: any EvalDataSource
        if let dataDir {
            // `--apply-overrides` is a parameter of NightscoutEvalDataSource ONLY: JSONFileDataSource
            // takes no such argument and the engine resolves therapy.overrideWindows unconditionally
            // (ClosedLoopSimulator:3545, EvaluationEngine:563), so an export's overrides are ALWAYS in
            // force. ON is the behaviour we want and is the default; `--no-apply-overrides` is the
            // problem -- it silently does nothing, and overrides-off on an export is a thing someone
            // genuinely wants. Refuse rather than accept it, as `--low-response-model` under
            // `--external-plant` now does: a flag that runs and goes nowhere is worse than no flag.
            // Measured by trio on sw27 over 576 override-hours: 649 predictions bit-identical with the
            // flag either way, max |delta| 0.0000 (2026-12-16).
            if !applyOverrides {
                throw ValidationError("--no-apply-overrides does nothing on --data-dir: an export's"
                    + " therapy.json overrideWindows are always in force. To replay a donor without"
                    + " overrides, copy the export and remove `overrideWindows` from therapy.json"
                    + " (the resulting PROVENANCE WARNING is expected), or replay from"
                    + " --nightscout-url, where the flag is honoured.")
            }
            dataSource = JSONFileDataSource(baseURL: URL(fileURLWithPath: dataDir))
            let prov = Self.checkExportProvenance(dataDir: dataDir, arguments: SimulateConfig.effectiveArguments ?? CommandLine.arguments, interval: interval)
            exportProvenance = prov
            for w in prov.warnings {
                printStderr("\n*** PROVENANCE WARNING: \(w)\n")
            }
        } else {
            guard !nightscoutUrl.isEmpty, let baseURL = URL(string: nightscoutUrl) else {
                throw ValidationError("Provide --nightscout-url or --data-dir")
            }
            let client = NightscoutClient(baseURL: baseURL, apiSecret: apiSecret, token: token)
            let cache = try DataCache(cacheDir: cacheDir)
            var trioAsLoop: [String: NightscoutEvalDataSource.TrioPresetAsLoop] = [:]
            if let spec = loopTrioOverrides {
                guard !candidateOpenaps else {
                    throw ValidationError("--loop-trio-overrides is for a Loop candidate; oref reads presets from --candidate-oaps-override-presets")
                }
                guard applyOverrides else { throw ValidationError("--loop-trio-overrides needs --apply-overrides") }
                let json = try Self.jsonObjectArgument(spec, flag: "--loop-trio-overrides")
                let obj = (try? JSONSerialization.jsonObject(with: Data(json.utf8))) as? [String: Any] ?? [:]
                for (name, v) in obj {
                    let d = v as? [String: Any] ?? [:]
                    trioAsLoop[name] = .init(target: (d["target"] as? NSNumber)?.doubleValue,
                                             percentage: (d["percentage"] as? NSNumber)?.doubleValue)
                }
            }
            dataSource = NightscoutEvalDataSource(client: client, cache: cache, insulinType: baselinePreset, applyOverrides: applyOverrides,
                                                  trioOverrides: candidateOapsOverridePresets != nil,
                                                  trioOverridesAsLoop: trioAsLoop)
        }
        let engine = EvaluationEngine(dataSource: dataSource)

        printStderr("Fetching data... ")
        var data = try await engine.prefetchData(for: interval, config: baselineConfig)  // swiftlint:disable:this let_var_whitespace
        // The stateless slow RC reads its whole window of history before the first step: the same data fetched that far
        // back, for it alone. Data starts insulinLookbackHours (+3 h) before interval.start; the first step is
        // evalWarmupHours after it.
        var slowRcPreData: PreloadedData? = nil
        let slowRcBack = candidateSlowRcWindowMin / 60 + EvaluationEngine.slowRcSeedInsulinExtraHours - candidateConfig.evalWarmupHours
        if candidateSlowRcWindowMin > 0 && slowRcBack > baselineConfig.insulinLookbackHours {
            var fetchConfig = baselineConfig
            fetchConfig.insulinLookbackHours = slowRcBack
            slowRcPreData = try await engine.prefetchData(for: interval, config: fetchConfig)
        }
        printStderr("done\n")

        // No glucose in the window is not a replay with nothing to report: it is a replay that could
        // not start. An empty glucose.json used to exit 0 with a 0-step trace and an empty
        // `provenanceWarnings`, which a scorer reads as a result (2026-12-16 input audit, the worst
        // of the twelve dataset inputs tested present-but-empty). Refuse, and say which window.
        if data.glucose.isEmpty {
            throw ValidationError("no glucose readings in \(interval.start)..\(interval.end)"
                + (dataDir.map { " from \($0)" } ?? "")
                + " -- nothing to replay. Check the window against the export's own date range;"
                + " a trace with zero steps is not a result.")
        }

        // CONTROLLER insulin-model override. The controller's belief lives in two
        // places: the therapy timeline (what new candidate doses get stamped with)
        // and the stamps already on the real dose history (what LoopAlgorithm reads
        // back for IOB/effects). Both must move together, or the arm believes two
        // different insulins at once. The PLANT is unaffected — it re-stamps these
        // same doses onto --patient-insulin-model inside the simulator.
        if let cm = parsedControllerInsulinModel {
            let was = data.therapyTimeline.insulinType
            var tl = data.therapyTimeline
            tl.insulinType = cm
            let restamped = data.doses.map { (d: EvalInsulinDose) -> EvalInsulinDose in
                var x = d; x.insulinType = cm; return x
            }
            data = PreloadedData(glucose: data.glucose, doses: restamped,
                                 carbs: data.carbs, therapyTimeline: tl, tddBasal: data.tddBasal)
            printStderr("controller insulin model: \(was) -> \(cm) (therapy belief + \(restamped.count) dose stamps); plant unaffected\n")
        }
        if !insulinTypeChanges.isEmpty {
            var tl = data.therapyTimeline
            tl.insulinTypeChanges = insulinTypeChanges
            data = PreloadedData(glucose: data.glucose, doses: data.doses,
                                 carbs: data.carbs, therapyTimeline: tl, tddBasal: data.tddBasal)
        }

        // Known-answer test: the candidate's dose list under --cf-identity (stamped like the real doses).
        var cfIdentityDoses: [EvalInsulinDose]? = nil
        if let dir = cfIdentityDosesDir {
            guard cfIdentity else { throw ValidationError("--cf-identity-doses-dir requires --cf-identity") }
            let ty = data.doses.first?.insulinType ?? data.therapyTimeline.insulinType
            cfIdentityDoses = try await JSONFileDataSource(baseURL: URL(fileURLWithPath: dir)).getDoses(interval: interval)
                .map { var x = $0; x.insulinType = ty; return x }
            printStderr("cf-identity: candidate delivers \(cfIdentityDoses!.count) doses from \(dir)/doses.json (field substrate from the real doses)\n")
        }

        // Optional per-step ISF multiplier CSV (time → multiplier).
        let isfMultMap: [Date: Double]?
        if let path = candidateIsfCsv {
            isfMultMap = try Self.loadIsfMultiplierCSV(
                path: path,
                stepSeconds: TimeInterval(stepMinutes) * 60
            )
            printStderr("Loaded ISF CSV: \(isfMultMap?.count ?? 0) per-step multipliers; mean=\(isfMultMap.map { $0.values.reduce(0, +) / Double($0.count) } ?? 1.0)\n")
        } else {
            isfMultMap = nil
        }

        // Optional per-step forecast-offset CSV (time → mg/dL). Reuses the same
        // (time, value) loader as the ISF CSV; values are BG offsets, not multipliers.
        let forecastOffsetMap: [Date: Double]?
        if let path = candidateForecastOffsetCsv {
            forecastOffsetMap = try Self.loadIsfMultiplierCSV(
                path: path,
                stepSeconds: TimeInterval(stepMinutes) * 60
            )
            let vals = forecastOffsetMap.map { Array($0.values) } ?? []
            let mean = vals.isEmpty ? 0 : vals.reduce(0, +) / Double(vals.count)
            printStderr("Loaded forecast-offset CSV: \(forecastOffsetMap?.count ?? 0) per-step offsets; mean=\(String(format: "%.2f", mean)) mg/dL, max=\(String(format: "%.1f", vals.max() ?? 0))\n")
        } else {
            forecastOffsetMap = nil
        }

        let outages: [Outage]
        // Like decision_times.csv, disruption windows are a DATASET property: an
        // export that ships disruptions.csv (ETL v3+ — suspends, loop-offline gaps,
        // pump-error cycles) is simulated with delivery clamped in those windows.
        // Without the auto-detect, a closed-loop/CF run that forgot --outages-csv
        // silently dosed straight through pump-error windows where the field
        // delivered nothing. Explicit --outages-csv always wins.
        var effectiveOutagesCsv = outagesCsv
        if effectiveOutagesCsv == nil, let dir = dataDir {
            let candidate = URL(fileURLWithPath: dir).appendingPathComponent("disruptions.csv").path
            if FileManager.default.fileExists(atPath: candidate) {
                effectiveOutagesCsv = candidate
                printStderr("Using the dataset's disruption windows (disruptions.csv)\n")
            }
        }
        if let csv = effectiveOutagesCsv {
            outages = try OutageCSV.load(from: csv)
            printStderr("Loaded \(outages.count) outage(s) from \(csv)\n")
            let totalMin = outages.reduce(0.0) { $0 + $1.interval.duration / 60 }
            printStderr("  total outage time: \(String(format: "%.0f", totalMin)) min "
                        + "(\(String(format: "%.2f", totalMin / (interval.duration / 60) * 100))% of window)\n")
        } else {
            outages = []
        }

        var parsedDecisionTimes: [Date] = []
        var parsedNoDoseGuardTimes: Set<Date> = []
        var parsedBolusInProgressTimes: Set<Date> = []
        var parsedTempStrategyTimes: Set<Date> = []
        // Cadence is a DATASET property: an export that carries the field's recorded
        // decision instants (decision_times.csv, ETL v8+) is replayed on that cadence;
        // otherwise the CGM cadence + processing-delay estimate stands in. Explicit
        // --decision-times-csv always wins; --no-decisions-from-cgm disables both.
        var effectiveDecisionTimesCsv = decisionTimesCsv
        if effectiveDecisionTimesCsv == nil, decisionsFromCgm, let dir = dataDir {
            let candidate = URL(fileURLWithPath: dir).appendingPathComponent("decision_times.csv").path
            if FileManager.default.fileExists(atPath: candidate) {
                effectiveDecisionTimesCsv = candidate
                printStderr("Using the dataset's recorded decision cadence (decision_times.csv)\n")
            }
        }
        if let csvPath = effectiveDecisionTimesCsv {
            let iso = ISO8601DateFormatter()
            iso.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            let isoNoFrac = ISO8601DateFormatter()
            let text = try String(contentsOfFile: csvPath, encoding: .utf8)
            // NOT split(separator: "\n"): CRLF is ONE grapheme cluster in Swift, so a
            // "\n" separator never matches inside "\r\n" and a CRLF file parses as a
            // single line (observed: "Stepping at 0 recorded decision times").
            var guardIdx: Int? = nil
            var modeIdx: Int? = nil
            var bipIdx: Int? = nil
            for line in text.split(whereSeparator: { $0.isNewline }) {
                // first column = the instant; further columns (rec fields) are for scorers,
                // except `no_dose_guard` (ETL v13): cycles the field controller ran but
                // bailed before the dosing path (pumpDataTooOld / glucoseTooOld) — the
                // replay must skip those instants entirely.
                let cols = line.split(separator: ",", omittingEmptySubsequences: false)
                    .map { String($0).trimmingCharacters(in: .whitespaces) }
                let tok = cols[0]
                if tok.isEmpty { continue }
                if tok == "t" {
                    guardIdx = cols.firstIndex(of: "no_dose_guard")
                    modeIdx = cols.firstIndex(of: "mode")
                    bipIdx = cols.firstIndex(of: "bolus_in_progress")
                    continue
                }
                if let d = iso.date(from: tok) ?? isoNoFrac.date(from: tok) {
                    parsedDecisionTimes.append(d)
                    if let gi = guardIdx, gi < cols.count, cols[gi] == "1" {
                        parsedNoDoseGuardTimes.insert(d)
                    }
                    if let bi = bipIdx, bi < cols.count, cols[bi] == "1" {
                        parsedBolusInProgressTimes.insert(d)
                    }
                    if let mi = modeIdx, mi < cols.count, cols[mi] == "temp" {
                        parsedTempStrategyTimes.insert(d)
                    }
                }
            }
            // "0 recorded decision times" read as information rather than as a defect, so say what
            // it MEANS instead of stating a count: the file carries a header and no rows, which is
            // the normal export for a window whose app uploads no dosingDecision.
            if parsedDecisionTimes.isEmpty {
                printStderr("NOTE: \(csvPath) has a header and no rows — no recorded decisions in this"
                            + " export. Falling back to the CGM cadence, and the recorded instants are"
                            + " NOT treated as the controller's decision timestamps (momentum and RC"
                            + " stay anchored on lastGlucose+7s). Normal for a window whose app uploads"
                            + " no dosingDecision (every Trio window); on a Loop window it means Loop's"
                            + " decisions never reached the record, so read fidelity statistics with"
                            + " that in mind.\n")
            }
            if !parsedDecisionTimes.isEmpty {
            printStderr("Stepping at \(parsedDecisionTimes.count) recorded decision times from \(csvPath)"
                        + (parsedNoDoseGuardTimes.isEmpty ? "" : " (\(parsedNoDoseGuardTimes.count) no-dose-guard cycles skipped)")
                        + (parsedBolusInProgressTimes.isEmpty ? "" : " (\(parsedBolusInProgressTimes.count) bolus-in-progress cycles skipped)")
                        + (parsedTempStrategyTimes.isEmpty ? "\n" : " (\(parsedTempStrategyTimes.count) temp-strategy cycles)\n"))
            }
            // A window whose recorded decisions are all no-dose-guard has nothing to replay (Loop
            // stopped dosing: pumpless, another app dosing, or a controller whose decisions never reached
            // the record: TIDEPOOL-225). Nothing to replay, and the trace would be empty: refuse it.
            let inWindow = parsedDecisionTimes.filter { interval.contains($0) }
            if !inWindow.isEmpty, inWindow.allSatisfy({ parsedNoDoseGuardTimes.contains($0) }) {
                throw ValidationError("no dosing decisions in the window: all \(inWindow.count) recorded decisions are no-dose-guard (Loop was not dosing, or another controller was); choose a window where it was")
            }
            // These instants ARE the controller's real decision timestamps — anchor
            // momentum/RC on them directly, not on the lastGlucose+7s estimate. With none parsed
            // this asserts nothing: EvalConfig derives authority from a non-empty timeline, so the
            // combination "authoritative, zero instants" is not representable.
            baselineConfig.decisionTimesAreAuthoritative = true
            candidateConfig.decisionTimesAreAuthoritative = true
            baselineConfig.decisionTimeline = parsedDecisionTimes.sorted()
            candidateConfig.decisionTimeline = baselineConfig.decisionTimeline
        }

        guard let anchor = EvalConfig.CorrectionAnchor(rawValue: correctionAnchor) else {
            throw ValidationError("--correction-anchor must be auto, first-glucose or prediction-start")
        }
        baselineConfig.correctionAnchor = anchor
        candidateConfig.correctionAnchor = anchor
        guard ["held", "prediction-start"].contains(momentumWindowEnd) else {
            throw ValidationError("--momentum-window-end must be held or prediction-start")
        }
        baselineConfig.momentumEndsAtPredictionStart = momentumWindowEnd == "prediction-start"
        candidateConfig.momentumEndsAtPredictionStart = momentumWindowEnd == "prediction-start"
        if let dir = exportAlgorithmInputs {
            try FileManager.default.createDirectory(atPath: dir, withIntermediateDirectories: true)
            baselineConfig.algorithmInputExportDir = dir
            candidateConfig.algorithmInputExportDir = dir
        }
        let lowResponseGiven = lowResponseMode != nil
        let lowResponseMode = lowResponseMode ?? "trigger"
        guard ["trigger", "curve", "static"].contains(lowResponseMode) else {
            throw ValidationError("--low-response must be trigger, curve or static")
        }
        // The default body (--low-response trigger): per-person event-state defense + insulin scaled by (G/mean)^2 + glucose
        // effectiveness, counter-reg off; `curve` is the v3 body (measured curve + GE). Only for the ICE-replay
        // counterfactual body; an external plant or decision-time replay has no such body.
        // ANOTHER ROLE'S CORRECTNESS DEPENDS ON THIS CONDITION. Every ice arm passes
        // --external-plant, so this gate is what guarantees the counterfactual body never constructs
        // for them and none of its defects reach their results. They verified it here rather than
        // taking it on trust (2026-12-21); in exchange this role undertook to ANNOUNCE a change to
        // this line rather than let it be found in a trace. If you widen it, relax the
        // --external-plant term, or move body construction behind a different condition, say so to
        // `loopeval-ice` before publishing.
        let icebody = candidateCounterfactual && externalPlant == nil && !decisionTimeReplay
        // REFUSED when asked for explicitly and there is no body to attach it to, on the precedent
        // `--no-apply-overrides` set above: a flag that runs and goes nowhere is worse than no flag.
        // The help has said "Only with --candidate-counterfactual" since the option existed, and
        // nothing enforced it -- so `--low-response trigger` without `--candidate-counterfactual`
        // was accepted in silence, printed no body line, and replayed the field's own glucose.
        // That is the shape the algo role hit on 2026-12-18 from the other end: an arm built by
        // stripping every `--candidate-*` option lost `--candidate-counterfactual` with them and
        // compared two field replays, which agree bitwise however the pins differ. Here the flag is
        // the survivor rather than the casualty, and the symptom is the same -- a body that is named
        // in the command, absent from the run, and invisible in the output.
        if lowResponseGiven && lowResponseMode != "static" && !icebody {
            let why = !candidateCounterfactual ? "there is no --candidate-counterfactual"
                : (externalPlant != nil ? "--external-plant owns the glucose"
                                        : "--decision-time-replay has no body")
            throw ValidationError("""
                --low-response \(lowResponseMode) asks for a counterfactual body and \(why), so the \
                body would not run and the field's own glucose would be replayed instead -- with no \
                line in the output to say so. Pass --candidate-counterfactual, or drop \
                --low-response (`static` is accepted everywhere, being the no-body case).
                """)
        }
        let triggerBody = lowResponseMode == "trigger" && icebody
        let curveBody = (lowResponseMode == "curve" || lowResponseMode == "trigger") && icebody
        let resolvedScaleCap = insulinGlucoseScalingCap ?? (triggerBody ? 1.0 : 0)
        let resolvedScalePower = insulinGlucoseScalingPower ?? (triggerBody ? 2.0 : 1.0)
        let resolvedGE = glucoseEffectiveness ?? (curveBody ? 0.008 : 0)
        var bodyLowResponse = "static"
        let lowResponse: LowResponseModel?
        if let path = lowResponseModel {
            guard candidateCounterfactual else { throw ValidationError("--low-response-model requires --candidate-counterfactual") }
            // REFUSED, not ignored, under an external plant. The model is stepped on both paths
            // (ClosedLoopSimulator: the lrState loop runs before the plantBody branch), but its delta is
            // consumed only by ICEReplayBody.advance -- the plant path takes the other branch, so the
            // model would run every cycle and change nothing. Applying it engine-side is not available
            // either: writing into counter[] moves the controller's view without moving the plant's
            // internal state, and the plant's next reply overwrites it. Honoring it needs a plant
            // channel of its own, NOT the v2 `carbs` channel, which the controller sees as COB while
            // real rescues are mostly unlogged. Until that exists, fail loudly.
            // (Found by research reading this path, 2026-12-16; the combination was silently accepted.)
            guard externalPlant == nil else {
                throw ValidationError("""
                    --low-response-model cannot be combined with --external-plant: the plant owns the \
                    glucose trajectory, so the model's output has nowhere to go and would be silently \
                    discarded. Run it on the ICE-replay counterfactual, or give the plant's own person \
                    the behavior (--plant-behavior).
                    """)
            }
            var m = try JSONDecoder().decode(LowResponseModel.self, from: Data(contentsOf: URL(fileURLWithPath: path)))
            // A model curve with no offset timeline of its own reads day/night in the donor's local time, as the
            // default curve does (before this, such a file read them in UTC unless it carried utcOffsetMin).
            if var cv = m.curve, cv.utcOffsetTimeline == nil {
                let (offset, timeline, source) = Self.lowResponseUtcOffset(dataDir: dataDir, localTimezone: localTimezone, interval: interval)
                if source != nil { cv.utcOffsetMin = offset; cv.utcOffsetTimeline = timeline; m.curve = cv }
                else if cv.utcOffsetMin == 0 {
                    throw ValidationError("""
                        this --low-response-model carries a day/night curve with no clock of its own \
                        (no utcOffsetTimeline, utcOffsetMin 0) and the run has no donor clock either \
                        (no therapy.json utcOffsetTimeline or scheduleTimeZoneIdentifier, no \
                        --local-timezone), so its night would be read in UTC. Pass --local-timezone \
                        <zone>, or UTC to mean it, or write utcOffsetMin into the model.
                        """)
                }
            }
            // `night` in the hazard form is a 0/1 covariate on the donor's local hour, read through
            // config.localTimezone (ClosedLoopSimulator, `cal.component(.hour, from: t) < 6`).
            // Inert while beta[4] is 0, which both default bodies are, so this refuses only for a
            // fitted model that actually uses it.
            // A donor whose recorded offset MOVES is not missing a clock: since TIDEPOOL-358 the
            // night covariate is read per interval, so refusing here on `donorTz == nil` alone would
            // again refuse the donors with MORE information than the ones it lets through -- the
            // shape of the defect fixed in f690799e, in a second place.
            if m.beta.count > 4, m.beta[4] != 0, donorTz == nil, recordedOffsets == nil {
                throw ValidationError("""
                    this --low-response-model has a non-zero night coefficient (beta[4] \
                    \(m.beta[4])) and the run has no donor clock, so `night` would be read on the \
                    HOST machine's zone and the same command would differ between machines. Pass \
                    --local-timezone <zone>, or UTC to say you mean UTC.
                    """)
            }
            // The trigger's night curve reads the same `night` flag, so it needs the same clock.
            // (The export's own low_response_trigger.json is checked where it is loaded, below.)
            if let tg = m.trigger, tg.nightLevel != nil || tg.nightSigma != nil, donorTz == nil, recordedOffsets == nil {
                throw ValidationError("""
                    this --low-response-model sets the trigger's nightLevel / nightSigma and the run \
                    has no donor clock, so `night` would be read on the HOST machine's zone and the \
                    same command would differ between machines. Pass --local-timezone <zone>, or UTC \
                    to say you mean UTC.
                    """)
            }
            lowResponse = m
            printStderr("Low-response model: \(path)\n")
            bodyLowResponse = "model:" + URL(fileURLWithPath: path).lastPathComponent
        } else if triggerBody {
            let personPath = dataDir.map { URL(fileURLWithPath: $0).appendingPathComponent("low_response_trigger.json") }
            if let p = personPath, FileManager.default.fileExists(atPath: p.path) {
                var t = try JSONDecoder().decode(LowResponseModel.Trigger.self, from: Data(contentsOf: p))
                if t.nightLevel != nil || t.nightSigma != nil, donorTz == nil, recordedOffsets == nil {
                    throw ValidationError("low_response_trigger.json sets nightLevel / nightSigma and the run has no donor clock, so `night` would be read on the HOST machine's zone. Pass --local-timezone <zone>, or UTC to say you mean UTC.")
                }
                if lowResponseKeepWhenLower { t.keepWhenLower = true }
                lowResponse = LowResponseModel.defaultTrigger(t)
                bodyLowResponse = "trigger:person" + (lowResponseKeepWhenLower ? "+keepWhenLower" : "")
                printStderr("Low response: person trigger \(String(format: "%.1f", t.level)) mg/dL, size \(String(format: "%.1f", t.sizeMgdl)) mg/dL; insulin scaling cap \(resolvedScaleCap) power \(resolvedScalePower); glucose effectiveness \(resolvedGE)\n")
            } else {
                if lowResponseKeepWhenLower {
                    throw ValidationError("--low-response-keep-when-lower needs the export's low_response_trigger.json (the population trigger has no per-person file to carry it)")
                }
                lowResponse = LowResponseModel.defaultTrigger(nil)
                bodyLowResponse = "trigger:population"
                printStderr("Low response: population trigger (no low_response_trigger.json in the export; fit one with python -m loopeval_analysis.low_response_trigger); insulin scaling cap \(resolvedScaleCap) power \(resolvedScalePower); glucose effectiveness \(resolvedGE)\n")
            }
        } else if curveBody {
            let (offset, timeline, source) = Self.lowResponseUtcOffset(dataDir: dataDir, localTimezone: localTimezone, interval: interval)
            // REFUSED, not warned. This was a provenance warning until 2026-12-17, and every curve
            // run on a pre-v31 export printed it and carried on: UTC day/night looks exactly like
            // local day/night in the output -- hours 0-23 either way, a plausible push profile
            // either way -- so nothing downstream could tell. The curve's night (22:00-07:00) lands
            // on the donor's mid-afternoon at a -7 offset, and it does NOT cancel between arms: on
            // four ice_v33 donors the needs 1.10 - 0.90 difference moved 0.09-0.36 TIR and
            // 0.10-0.15 t<70 between UTC and the donor's own zone, because the two arms' lows fall
            // at different hours. That is the size of the candidate effects this bed adjudicates.
            if source == nil {
                throw ValidationError("""
                    --low-response curve splits day from night on the donor's local hour and this \
                    run has no donor clock: therapy.json carries neither utcOffsetTimeline (ETL \
                    v35) nor scheduleTimeZoneIdentifier (v31), and no --local-timezone was given. \
                    Reading it in UTC applies the night curve to a different nine hours per donor \
                    -- the cohort spans 20 hours of offset -- and the result looks identical to a \
                    correct one. Pass --local-timezone <zone> (a pool's tz_daily.csv gives each \
                    donor's own), or --local-timezone UTC to say deliberately that you mean UTC, \
                    or re-export at v31+.
                    """)
            }
            lowResponse = LowResponseModel.populationCurve(utcOffsetMin: offset, utcOffsetTimeline: timeline)
            bodyLowResponse = "curve"
            printStderr("Low response: population curve, local time from \(source ?? "UTC (none found)"); glucose effectiveness \(resolvedGE)\n")
        } else {
            lowResponse = nil
        }
        // The curve includes counter-regulation: never stack the two.
        let effectiveCounterRegOnset = (curveBody || lowResponseModel != nil) && !counterRegAbsolute ? 0 : counterRegOnset
        if curveBody && lowResponseModel == nil && counterRegOnset > 0 {
            printStderr("Low response: --counter-reg-* ignored (the low response includes counter-regulation; --low-response static restores them)\n")
        }
        var entryGate: EntryGate? = nil
        if let spec = loopExperiments.candidateEntryGate {
            let txt = spec.hasPrefix("@") ? try String(contentsOfFile: String(spec.dropFirst()), encoding: .utf8) : spec
            var g = try JSONDecoder().decode(EntryGate.self, from: Data(txt.utf8))
            g.baseNeeds = candidateInsulinNeeds ?? 1
            guard g.windowDays > 0, g.rampHours >= 0, g.hysteresis >= 0, (g.auto.insulinNeeds ?? 1) > 0 else {
                throw ValidationError("--candidate-entry-gate: window_days > 0, ramp_hours >= 0, hysteresis >= 0, insulin_needs > 0")
            }
            entryGate = g
            printStderr("Entry gate: window \(g.windowDays) d, threshold \(g.thresholdPerDay)/d (+\(g.hysteresis)), base needs \(g.baseNeeds), auto needs \(g.auto.insulinNeeds.map { String($0) } ?? "base")\n")
        }
        var needsRule: NeedsRule? = nil
        if let spec = loopExperiments.candidateNeedsRule {
            guard entryGate == nil else { throw ValidationError("--candidate-needs-rule and --candidate-entry-gate both set the needs; use one") }
            let txt = spec.hasPrefix("@") ? try String(contentsOfFile: String(spec.dropFirst()), encoding: .utf8) : spec
            var r = try JSONDecoder().decode(NeedsRule.self, from: Data(txt.utf8))
            r.baseNeeds = candidateInsulinNeeds ?? 1
            guard r.windowDays > 0, r.periodHours > 0, r.lo > 0, r.hi >= r.lo else {
                throw ValidationError("--candidate-needs-rule: window_days > 0, period_hours > 0, 0 < lo <= hi")
            }
            if let p = r.preCsv { r.pre = try NeedsRule.loadPre(p) }
            needsRule = r
            printStderr("Needs rule: window \(r.windowDays) d every \(r.periodHours) h, a \(r.a) m0 \(r.m0) c \(r.c) t0 \(r.t0) d \(r.d), [\(r.lo), \(r.hi)], pre samples \(r.pre.count), base needs \(r.baseNeeds)\n")
        }
        var extraCarbs: [(meal: Date, tap: Date, grams: Double, dated: Date)]? = nil
        if let path = loopExperiments.candidateExtraCarbsCsv {
            var xs: [(meal: Date, tap: Date, grams: Double, dated: Date)] = []
            for line in try String(contentsOfFile: path, encoding: .utf8).split(separator: "\n") {
                let f = line.split(separator: ",")
                guard f.count >= 3, let m = Double(f[0]), let tp = Double(f[1]), let g = Double(f[2]), g > 0 else { continue }
                let dt = f.count >= 4 ? Double(f[3]) ?? tp : tp
                xs.append((Date(timeIntervalSince1970: m), Date(timeIntervalSince1970: tp), g, Date(timeIntervalSince1970: dt)))
            }
            extraCarbs = xs
        }
        let highResponse: LowResponseModel? = try highResponseModel.map {
            guard candidateCounterfactual else { throw ValidationError("--high-response-model requires --candidate-counterfactual") }
            // Same reason as --low-response-model above: stepped on both paths, consumed only by the
            // ICE-replay body, so under a plant it would run and change nothing.
            guard externalPlant == nil else {
                throw ValidationError("""
                    --high-response-model cannot be combined with --external-plant: the plant owns the \
                    glucose trajectory, so the model's output has nowhere to go and would be silently \
                    discarded.
                    """)
            }
            return try JSONDecoder().decode(LowResponseModel.self, from: Data(contentsOf: URL(fileURLWithPath: $0)))
        }
        var lrSubtract: [Int: Double]? = nil
        if let path = lowResponseSubtractCsv {
            guard candidateCounterfactual else { throw ValidationError("--low-response-subtract-csv requires --candidate-counterfactual") }
            let iso = ISO8601DateFormatter(); iso.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            var m: [Int: Double] = [:]
            for line in try String(contentsOfFile: path, encoding: .utf8).split(whereSeparator: { $0.isNewline }) {
                let c = line.split(separator: ",")
                guard c.count >= 2, let d = iso.date(from: String(c[0])) ?? ISO8601DateFormatter().date(from: String(c[0])),
                      let v = Double(c[1].trimmingCharacters(in: .whitespaces)) else { continue }
                m[Int(d.timeIntervalSince1970.rounded()), default: 0] += v
            }
            lrSubtract = m
            printStderr("Low-response subtraction: \(m.count) samples, total \(String(format: "%.0f", m.values.reduce(0, +))) mg/dL\n")
        }
        let plant: ExternalPlant?
        if let cmd = externalPlant {
            guard candidateCounterfactual else {
                throw ValidationError("--external-plant requires --candidate-counterfactual")
            }
            plant = try ExternalPlant(command: cmd)
            if plantBehavior { printStderr("Plant behavior: carb entries and manual boluses come from the plant\n") }
            printStderr("External plant: \(cmd)\n")
        } else {
            guard !plantBehavior else { throw ValidationError("--plant-behavior requires --external-plant") }
            plant = nil
        }
        let controller: ExternalController?
        if let cmd = candidateExternalController {
            guard candidateCounterfactual else {
                throw ValidationError("--candidate-external-controller requires --candidate-counterfactual")
            }
            guard !candidateOpenaps && !candidateLoopMimicOaps else {
                throw ValidationError("--candidate-external-controller replaces the candidate engine; drop --candidate-openaps / --candidate-loop-mimic-oaps")
            }
            controller = try ExternalController(command: cmd)
            printStderr("External controller: \(cmd)\n")
        } else {
            controller = nil
        }
        let loopAdaptive: LoopAdaptiveController?
        if let json = candidateLoopAdaptive {
            guard candidateCounterfactual else {
                throw ValidationError("--candidate-loop-adaptive requires --candidate-counterfactual")
            }
            guard controller == nil && !candidateOpenaps && !candidateLoopMimicOaps else {
                throw ValidationError("--candidate-loop-adaptive replaces the candidate engine; drop --candidate-external-controller / --candidate-openaps / --candidate-loop-mimic-oaps")
            }
            do { loopAdaptive = try LoopAdaptiveController(json: json) } catch { throw ValidationError("\(error)") }
            printStderr("Loop Adaptive (in-process): \(json)\n")
        } else {
            loopAdaptive = nil
        }
        printStderr("Running closed-loop simulation (sequential, ~10× slower than bench)...\n")
        var candidateTherapy: TherapyTimeline? = nil
        if let path = candidateSchedulesJson {
            let dec = JSONDecoder()
            dec.dateDecodingStrategy = .iso8601
            let other = try dec.decode(TherapyTimeline.self, from: Data(contentsOf: URL(fileURLWithPath: path)))
            var tl = data.therapyTimeline
            tl.basal = other.basal
            tl.sensitivity = other.sensitivity
            tl.carbRatio = other.carbRatio
            tl.target = other.target
            if !tl.rawBasal.isEmpty {
                tl.rawBasal = other.rawBasal.isEmpty ? other.basal : other.rawBasal
                tl.rawSensitivity = other.rawSensitivity.isEmpty ? other.sensitivity : other.rawSensitivity
                tl.rawCarbRatio = other.rawCarbRatio.isEmpty ? other.carbRatio : other.rawCarbRatio
                tl.rawTarget = other.rawTarget.isEmpty ? other.target : other.rawTarget
            }
            candidateTherapy = tl
        }
        let simResult = try await engine.simulateClosedLoop(
            data: data,
            interval: interval,
            baselineConfig: baselineConfig,
            candidateConfig: candidateConfig,
            baselineLabel: baselineLabel,
            candidateLabel: candidateLabel,
            isfMultiplierByStep: isfMultMap,
            forecastOffsetByStep: forecastOffsetMap,
            isfBoostActiveOnly: candidateIsfBoostActiveOnly,
            egpPhysicalDecomposition: candidateEgpPhysical,
            isfBoostGateEventualMgdl: candidateIsfBoostGateEventual,
            isfBoostVetoIceRate: candidateIsfBoostVetoIce,
            outages: outages,
            outageBasalContinuesReasons: Set((outageBasalReasons ?? "").split(separator: ",").map { $0.trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }),
            cgmStaleGuardSec: cgmStaleGuardMin * 60,
            counterfactualMode: candidateCounterfactual,
            decisionTimeReplay: decisionTimeReplay,
            counterfactualBurnInSec: candidateCounterfactualBurnInHours * 3600,
            cfIdentity: cfIdentity,
            cfIdentityDoses: cfIdentityDoses,
            decisionsFromCgm: decisionsFromCgm,
            decisionTimes: parsedDecisionTimes,
            noDoseGuardTimes: parsedNoDoseGuardTimes,
            bolusInProgressTimes: parsedBolusInProgressTimes,
            enableTimeBasedAF: timeBasedAf,
            tempStrategyTimes: parsedTempStrategyTimes,
            excludeManualBoluses: noUserBoluses,
            suppressCarbs: noCarbEntries,
            counterRegOnsetMgdl: effectiveCounterRegOnset,
            counterRegGain: counterRegGain,
            counterRegMaxRate: counterRegMax,
            counterRegAbsolute: counterRegAbsolute,
            counterRegTauMin: counterRegTauMin,
            glucoseEffectivenessPerMin: resolvedGE,
            insulinGlucoseScaleCap: resolvedScaleCap,
            insulinGlucoseScalePower: resolvedScalePower,
            cfGapReanchorSec: cfGapReanchorMin * 60,
            bodyISF: parsedBodyISF,
            patientInsulinType: parsedPatientInsulinModel,
            inferSensitivity: candidateInferSensitivity,
            inferSensitivityMax: candidateInferSensitivityMax,
            inferSensitivityWindowSec: candidateInferSensitivityWindowMin * 60,
            inferSensitivitySmoothSec: candidateInferSensitivitySmoothMin * 60,
            inferSensitivitySmoothPrior: candidateInferSensitivitySmoothPrior,
            dumpNiePath: candidateDumpNieCsv,
            useOpenAPSForCandidate: candidateOpenaps,
            useLoopMimicForCandidate: candidateLoopMimicOaps,
            sensorCapMgdl: sensorCapMgdl,
            externalPlant: plant,
            externalController: controller,
            loopAdaptive: loopAdaptive,
            plantBehavior: plantBehavior,
            candidateTherapy: candidateTherapy,
            lowResponse: lowResponse,
            highResponse: highResponse,
            lowResponseSubtract: lrSubtract,
            entryGate: entryGate,
            needsRule: needsRule,
            extraCarbs: extraCarbs,
            slowRcPreData: slowRcPreData,
            progress: Self.makeProgressReporter()
        )
        plant?.finish()
        controller?.finish()
        printStderr("Progress: 100%\n")

        // Emit trace JSON in the same shape as bench --trace-out so the
        // existing python report script can consume it. Add a `closedLoop`
        // flag in the JSON so consumers can distinguish.
        try Self.writeTrace(
            simResult: simResult,
            data: data,
            to: URL(fileURLWithPath: traceOut),
            exportDataVersion: exportProvenance?.version,
            provenanceWarnings: exportProvenance?.warnings ?? [],
            cfIdentity: cfIdentity,
            bodyResponse: candidateCounterfactual && externalPlant == nil && !decisionTimeReplay
                ? BodyResponseInfo(lowResponse: bodyLowResponse, glucoseEffectiveness: resolvedGE, counterRegOnset: effectiveCounterRegOnset,
                                   insulinGlucoseScaleCap: resolvedScaleCap, insulinGlucoseScalePower: resolvedScalePower)
                : nil,
            localClock: clockInfo,
            inputs: Self.inputsInfo(dataDir: dataDir)
        )
        printStderr("Closed-loop trace → \(traceOut)\n")
    }

    /// Oldest export DATA_VERSION validated against the field (bddp cohort, 2026-10-11: 9/11 donors
    /// match on lows and TIR at v18/v19). Older exports predate fidelity fixes the replay depends on --
    /// per-cycle strategy mode (v15), carb visibility (v16), basalType (v17), deployed maxBolus (v14) --
    /// and unversioned ones may predate the bolus dedup (e128da3) that stopped HealthKit mirrors
    /// replaying Loop's automatic boluses as manual. Bump deliberately when an ETL change matters.
    /// Raised to 22 (2026-10-11): manual temp basals (v21; i040's lows 13 -> 1, field 1),
    /// second-app dose records and unpaired status suspends (v22; month-long false disruptions).
    /// Raised to 23: dated max basal / max bolus / suspend threshold (61 of 206 pilot donors changed
    /// max basal in-window; i017 was capped at 2.0 U/h through months at 3.0).
    static let validatedExportDataVersion = 23

    /// Provenance check for a --data-dir export, run before the replay starts. Returns the export's
    /// data_version (nil if unstamped) and human-readable warnings; never throws, never blocks -- a
    /// sweep may override a donor flag on purpose, and other roles' scripts must not break.
    ///
    /// Two checks:
    ///  * `_export_manifest.json` -- missing, or a data_version below `validatedExportDataVersion`.
    ///  * `replay_config.json` (optional, next to the export) -- `{"required_flags": ["--flag",
    ///    "--flag value", ...], "notes": "..."}`: the flags that make THIS donor deployment-faithful.
    ///    Each entry must appear in the command line as that exact token sequence.
    /// A JSON-object flag value, inline or `@path`. Throws unless it parses as an object,
    /// so a bare path (or a typo) can't be silently ignored by the adapter's merge.
    static func jsonObjectArgument(_ value: String, flag: String) throws -> String {
        let text: String
        if value.hasPrefix("@") {
            let path = String(value.dropFirst())
            guard let s = try? String(contentsOfFile: path, encoding: .utf8) else {
                throw ValidationError("\(flag): cannot read \(path)")
            }
            text = s
        } else {
            text = value
        }
        guard let data = text.data(using: .utf8),
              (try? JSONSerialization.jsonObject(with: data)) is [String: Any] else {
            throw ValidationError("\(flag): not a JSON object (pass inline JSON or @path/to/file.json)")
        }
        return text
    }

    /// Which clock the run read for every per-local-hour question, and what it said. Recorded because
    /// this is the input that was silently the HOST machine's until 2026-12-17, with nothing in the
    /// output to show it: one donor's t<54 read 4.36 / 2.69 / 4.74 on three hosts, and no trace said
    /// why. `source` names the field or flag; `offsetsMinutes` lists the distinct offsets east of UTC
    /// the run actually used, so a one-zone run and a per-interval run are told apart by reading it.
    struct LocalClockInfo: Codable {
        let source: String
        let offsetsMinutes: [Int]
        let perInterval: Bool
    }

    /// WHICH inputs, machine and binary produced this trace, by content. Two arms of one comparison
    /// must agree on every entry here except the files the comparison is about; a scorer can check
    /// that without knowing how the arms were launched.
    ///
    /// Exists because the engine reads several inputs BY NAME with nothing in the trace to say which
    /// content it got: `low_response_trigger.json` was refit in place in four pools on 2026-12-14 and
    /// runs before and after are indistinguishable in their output, and a pool was re-exported under
    /// an unchanged path between a stored table and its re-run (TIDEPOOL-364, simulator LESSONS 3).
    /// The export manifest cannot stand in: files written into the export after the ETL (the trigger
    /// file, back-filled outage files) are not in it.
    ///
    /// `dataDirFiles`: sha256 of every regular file directly in --data-dir, keyed by file name
    /// (symlinks followed, so a shadow directory of links reads as the files it points to).
    /// `argFiles`: sha256 of every other existing file named on the command line (bare or `@path`),
    /// keyed by the path as given; output flags are skipped. `host` and `binarySha256` say where and
    /// with what it ran.
    struct InputsInfo: Codable {
        let dataDirFiles: [String: String]
        let argFiles: [String: String]
        let host: String
        let binarySha256: String?
    }

    static func inputsInfo(dataDir: String?) -> InputsInfo {
        let fm = FileManager.default
        func sha(_ path: String) -> String? {
            var isDir: ObjCBool = false
            guard fm.fileExists(atPath: path, isDirectory: &isDir), !isDir.boolValue,
                  let bytes = try? Data(contentsOf: URL(fileURLWithPath: path)) else { return nil }
            return Sha256.hex(bytes)
        }
        var inDir: [String: String] = [:]
        var dirPrefix: String? = nil
        if let dataDir {
            let dir = URL(fileURLWithPath: dataDir).standardizedFileURL.path
            dirPrefix = dir.hasSuffix("/") ? dir : dir + "/"
            for name in (try? fm.contentsOfDirectory(atPath: dir)) ?? [] {
                if let h = sha(dir + "/" + name) { inDir[name] = h }
            }
        }
        var args: [String: String] = [:]
        let argv = Array(CommandLine.arguments.dropFirst())
        for (i, raw) in argv.enumerated() where !raw.hasPrefix("--") {
            // Outputs are not inputs: a trace or dump left by an earlier run would otherwise be hashed.
            // Matched on whole hyphen-separated words: a substring test for "out" also matched
            // `--outages-csv` and left the one file every bed passes by flag unhashed (2026-12-25; the
            // check that caught it was reading `argFiles` on a run known to pass that flag: it was empty).
            if i > 0, argv[i - 1].hasPrefix("--"),
               !Set(argv[i - 1].lowercased().split(separator: "-").map(String.init)).isDisjoint(with: ["out", "dump", "export"]) { continue }
            let path = raw.hasPrefix("@") ? String(raw.dropFirst()) : raw
            guard path.contains("/") || path.contains(".") else { continue }
            let std = URL(fileURLWithPath: path).standardizedFileURL.path
            if let pre = dirPrefix, std.hasPrefix(pre), !std.dropFirst(pre.count).contains("/") { continue }   // already in dataDirFiles
            if let h = sha(path) { args[path] = h }
        }
        let exe = Bundle.main.executablePath ?? CommandLine.arguments.first
        return InputsInfo(dataDirFiles: inDir, argFiles: args, host: ProcessInfo.processInfo.hostName,
                          binarySha256: exe.flatMap { sha($0) })
    }

    /// What the counterfactual body's response to glucose was: "trigger:person" / "trigger:population" (default),
    /// "curve", "static", or "model:<file>", and the insulin scaling min(cap, (G/mean)^power) (cap 0 = off).
    struct BodyResponseInfo: Codable {
        let lowResponse: String
        let glucoseEffectiveness: Double
        let counterRegOnset: Double
        let insulinGlucoseScaleCap: Double
        let insulinGlucoseScalePower: Double
    }

    /// The donor's UTC offset for the low-response curve's day/night: the export's therapy.json utcOffsetTimeline,
    /// else --local-timezone (sampled daily over the window, so DST is followed), else nil (UTC). Never the host zone.

    /// The pump's SCHEDULE anchor: `therapy.json`'s `scheduleTimeZoneIdentifier` (ETL v31+), the zone
    /// the basal and ISF schedules' local midnight is measured from. Falls back to a constant
    /// recorded `utcOffsetTimeline` when there is no identifier, so that donors with only a timeline
    /// resolve at all (algo, 2026-12-19: 85 of 155 rep_v33 donors have a timeline and no identifier,
    /// and the hourly flags refused all of them, failing 765 of 1,860 C78 replays). Nothing here
    /// falls back to the host.
    ///
    /// **This is not the person's clock, and the difference is not small.** The schedule anchor says
    /// where the pump was set up; `utcOffsetTimeline` says where the person actually was, per UTC
    /// day, from the offset the uploader recorded. A traveller leaves the first behind. Measured
    /// here on 2026-12-19, donors carrying both fields: **34 of 72 rep_v33 and 79 of 206 ice_v35
    /// disagree**, bddp03 reading Europe/London against a recorded -480 (schedule in London,
    /// uploading from the Pacific) and i126 differing by 840 minutes. Where the recorded offset is
    /// constant the two agree in every donor of both pools, so the split is entirely the travellers.
    /// Use `donorLocalClock` for anything that asks what hour it was for the PERSON; use this one
    /// only to anchor a schedule. (algo found the same inversion in `overnight.py`, 05fa4176, which
    /// is what sent me to look here.)
    static func donorScheduleTimeZone(dataDir: String?) -> TimeZone? {
        guard let j = donorTherapyJSON(dataDir: dataDir) else { return nil }
        if let id = j["scheduleTimeZoneIdentifier"] as? String, let tz = TimeZone(identifier: id) {
            return tz
        }
        let offsets = Set(donorUtcOffsetsMinutes(therapy: j))
        guard offsets.count == 1, let m = offsets.first else { return nil }
        return TimeZone(secondsFromGMT: Int(m) * 60)
    }

    /// Where the PERSON was, which is what a per-local-hour question asks. The recorded
    /// `utcOffsetTimeline` first and the schedule anchor only as a fallback -- the opposite of
    /// `donorScheduleTimeZone`'s order, deliberately, for the reason documented there.
    ///
    /// Nil in exactly two cases, and the caller must refuse rather than substitute something:
    ///   - the recorded offset MOVES inside the window (travel, or a DST change the record carries
    ///     directly). No single zone is right then, and the schedule anchor is not a tiebreak: it is
    ///     a different quantity that happens to be a zone. **Returning the identifier here is the
    ///     defect this function exists to remove** -- until 2026-12-19 the identifier short-circuited
    ///     the varying-offset check, so a donor who travelled ran silently on the hours of the
    ///     country their pump was set up in, while a donor without an identifier was refused. The
    ///     stricter case was the one with less information. 34 of 155 rep_v33 and 79 of 206 ice_v35
    ///     donors were in that silent class.
    ///   - no clock at all: neither field present.
    /// Per-interval offsets, which would resolve the movers properly rather than refusing them, are
    /// TIDEPOOL-358; `lowResponseUtcOffset` below already consumes exactly that shape.
    static func donorLocalClock(dataDir: String?) -> TimeZone? {
        guard let j = donorTherapyJSON(dataDir: dataDir) else { return nil }
        let offsets = donorUtcOffsetsMinutes(therapy: j)
        if offsets.count > 1 { return nil }
        if let m = offsets.first { return TimeZone(secondsFromGMT: m * 60) }
        guard let id = j["scheduleTimeZoneIdentifier"] as? String else { return nil }
        return TimeZone(identifier: id)
    }

    static func donorTherapyJSON(dataDir: String?) -> [String: Any]? {
        guard let dir = dataDir,
              let d = try? Data(contentsOf: URL(fileURLWithPath: dir).appendingPathComponent("therapy.json")),
              let j = try? JSONSerialization.jsonObject(with: d) as? [String: Any] else { return nil }
        return j
    }

    /// Every distinct `offsetMinutes` in the export's `utcOffsetTimeline`, in order of appearance.
    /// Empty when there is no timeline. Used both to resolve a constant offset and to say, in the
    /// refusal, which offsets a varying one moves between.
    static func donorUtcOffsetsMinutes(therapy j: [String: Any]) -> [Int] {
        guard let tl = j["utcOffsetTimeline"] as? [[String: Any]] else { return [] }
        var seen: [Int] = []
        for e in tl {
            guard let o = (e["offsetMinutes"] as? NSNumber)?.intValue else { continue }
            if !seen.contains(o) { seen.append(o) }
        }
        return seen
    }

    /// The person's recorded UTC offset per interval, as `[[epoch seconds of the interval's start,
    /// offset MINUTES east of UTC]]`, from the export's `therapy.json` `utcOffsetTimeline` (ETL v35).
    /// Nil when the export has no timeline. This is `LocalClock`'s and `LowResponseModel.Curve`'s
    /// shape; both consume it directly, so there is one parser and one definition of the clock.
    ///
    /// Nothing here falls back: a caller wanting a fallback picks it, visibly. The two that exist
    /// mean different things -- `donorLocalClock` for what hour it was for the PERSON,
    /// `donorScheduleTimeZone` only to anchor a schedule.
    static func donorRecordedOffsetRows(dataDir: String?) -> [[Double]]? {
        guard let j = donorTherapyJSON(dataDir: dataDir),
              let tl = j["utcOffsetTimeline"] as? [[String: Any]], !tl.isEmpty else { return nil }
        let iso = ISO8601DateFormatter(); iso.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        let plain = ISO8601DateFormatter()
        let rows: [[Double]] = tl.compactMap { e in
            guard let s = e["start"] as? String, let t = iso.date(from: s) ?? plain.date(from: s),
                  let o = (e["offsetMinutes"] as? NSNumber)?.doubleValue else { return nil }
            return [t.timeIntervalSince1970, o]
        }.sorted { $0[0] < $1[0] }
        return rows.isEmpty ? nil : rows
    }

    static func lowResponseUtcOffset(dataDir: String?, localTimezone: String?, interval: DateInterval) -> (Double, [[Double]]?, String?) {
        // --local-timezone first, as the per-local-hour multipliers read it (TIDEPOOL-358). Until
        // 2026-12-20 this path took the export's recorded offset even when the flag was passed, so
        // one run could hold two clocks for the same question: the multipliers on the named zone and
        // the body's night on the recorded one. The flag is an override or it is nothing. It changes
        // a run only where it was passed AND the export carries a timeline; without the flag every
        // run is unchanged.
        if let id = localTimezone, let tz = TimeZone(identifier: id) {
            var rows: [[Double]] = []
            var t = interval.start.addingTimeInterval(-86400)
            while t <= interval.end.addingTimeInterval(86400) {
                let o = Double(tz.secondsFromGMT(for: t)) / 60
                if rows.last?[1] != o { rows.append([t.timeIntervalSince1970, o]) }
                t = t.addingTimeInterval(3600)
            }
            return (rows.first?[1] ?? 0, rows, "--local-timezone \(id)")
        }
        if let rows = donorRecordedOffsetRows(dataDir: dataDir), let first = rows.first {
            return (first[1], rows, "therapy.json utcOffsetTimeline")
        }
        // The export's own zone (v31+), expanded to an offset timeline so DST inside the window is
        // honored rather than frozen at the first day's offset.
        if let tz = donorScheduleTimeZone(dataDir: dataDir) {
            var rows: [[Double]] = []
            var t = interval.start.addingTimeInterval(-86400)
            while t <= interval.end.addingTimeInterval(86400) {
                let o = Double(tz.secondsFromGMT(for: t)) / 60
                if rows.last?[1] != o { rows.append([t.timeIntervalSince1970, o]) }
                t = t.addingTimeInterval(3600)
            }
            return (rows.first?[1] ?? 0, rows, "therapy.json scheduleTimeZoneIdentifier \(tz.identifier)")
        }
        return (0, nil, nil)
    }

    static func checkExportProvenance(dataDir: String, arguments: [String],
                                      interval: DateInterval? = nil) -> (version: Int?, warnings: [String]) {
        var warnings: [String] = []
        var version: Int? = nil
        let dir = URL(fileURLWithPath: dataDir)
        let manifestURL = dir.appendingPathComponent("_export_manifest.json")
        if let raw = try? Data(contentsOf: manifestURL),
           let obj = try? JSONSerialization.jsonObject(with: raw) as? [String: Any] {
            version = (obj["data_version"] as? NSNumber)?.intValue
            if let v = version, v < validatedExportDataVersion {
                warnings.append("export data_version \(v) is older than \(validatedExportDataVersion), the oldest validated against the field -- re-export before trusting absolute outcomes")
            } else if version == nil {
                warnings.append("export manifest has no data_version -- cannot tell which ETL fixes it carries")
            }
            // The DATA_VERSION gate catches a STALE export and is blind to a MODIFIED one: an
            // export whose `therapy.json` was rewritten, with an unchanged manifest symlinked in
            // beside it, replayed clean with an empty `provenanceWarnings` (TIDEPOOL-334). That is
            // the stale-export failure with the modification deliberate, in the machinery built to
            // stop it. Size and mtime cannot see it -- a build that symlinks the unchanged files
            // carries the original's -- so this compares CONTENT.
            //
            // Older manifests carry no `files`, so their absence is silent: a hash check that
            // warned on every pre-hash export would be noise, and this must stay quiet enough to
            // be read when it does fire.
            if let files = obj["files"] as? [String: [String: Any]] {
                var changed: [String] = []
                var missing: [String] = []
                for (name, meta) in files.sorted(by: { $0.key < $1.key }) {
                    let fileURL = dir.appendingPathComponent(name)
                    guard let bytes = try? Data(contentsOf: fileURL) else { missing.append(name); continue }
                    guard let want = meta["sha256"] as? String else { continue }
                    if Sha256.hex(bytes).prefix(want.count) != want { changed.append(name) }
                }
                if !changed.isEmpty {
                    warnings.append("export file(s) CHANGED since the ETL wrote them: "
                        + "\(changed.joined(separator: ", ")) -- the manifest's counts, flags and "
                        + "data_version describe different bytes than this replay is reading")
                }
                if !missing.isEmpty {
                    warnings.append("export file(s) in the manifest are absent: "
                        + "\(missing.joined(separator: ", ")) -- the replay is falling back for an "
                        + "input the export was built with")
                }
            }
        } else {
            warnings.append("no _export_manifest.json -- this export predates version stamping and may predate the bolus-dedup fix (Loop automatic boluses replayed as manual); re-export before trusting absolute outcomes")
        }
        let cfgURL = dir.appendingPathComponent("replay_config.json")
        if let raw = try? Data(contentsOf: cfgURL),
           let obj = try? JSONSerialization.jsonObject(with: raw) as? [String: Any],
           let req = obj["required_flags"] as? [String] {
            let joined = " " + arguments.joined(separator: " ") + " "
            let missing = req.filter { !joined.contains(" " + $0 + " ") }
            if !missing.isEmpty {
                let note = (obj["notes"] as? String).map { " (\($0))" } ?? ""
                warnings.append("replay_config.json requires flags not on this command line: \(missing.joined(separator: ", "))\(note) -- the replay is NOT deployment-faithful for this donor")
            }
        }
        // An input that does not COVER the window is as wrong as an absent one, and it is the
        // version nothing downstream can see: InputWindowBuilder fills an empty schedule slice from
        // the newest value in the whole timeline (`srcSens.last?.value`, :375, and the same for
        // basal, carb ratio and target), so a donor whose therapy record begins after the window
        // replays with POST-window settings and exits 0 with an empty `provenanceWarnings`.
        // Measured on a Loop->Trio switcher whose only pumpSettings came from Trio: its whole
        // therapy is one segment dated to the switch, and replaying two months earlier ran the
        // post-switch ISF of 60.01 at every cycle, silently (2026-12-16, TIDEPOOL-327).
        if let iv = interval,
           let raw = try? Data(contentsOf: dir.appendingPathComponent("therapy.json")),
           let j = try? JSONSerialization.jsonObject(with: raw) as? [String: Any] {
            let iso = ISO8601DateFormatter(); iso.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            let plain = ISO8601DateFormatter()
            for key in ["basal", "sensitivity", "carbRatio", "target"] {
                guard let segs = j[key] as? [[String: Any]] else { continue }
                let spans: [(Date, Date)] = segs.compactMap {
                    guard let a = $0["startDate"] as? String, let b = $0["endDate"] as? String,
                          let s0 = iso.date(from: a) ?? plain.date(from: a),
                          let e0 = iso.date(from: b) ?? plain.date(from: b) else { return nil }
                    return (s0, e0)
                }
                if spans.isEmpty {
                    warnings.append("therapy.json has no \(key) segments at all -- every cycle falls back to a"
                                    + " hardcoded default; the replay is NOT faithful")
                    continue
                }
                let covered = spans.reduce(0.0) { acc, sp in
                    acc + max(0, min(sp.1, iv.end).timeIntervalSince(max(sp.0, iv.start)))
                }
                let frac = covered / iv.duration
                if frac < 0.999 {
                    let firstStart = spans.map(\.0).min()!
                    warnings.append(String(format:
                        "therapy.json %@ covers only %.1f%% of the replay window (first segment starts %@): "
                        + "uncovered cycles silently take the NEWEST value in the timeline, so a window before "
                        + "the record begins replays with post-window settings -- the replay is NOT faithful",
                        key, frac * 100, plain.string(from: firstStart)))
                }
            }
        }
        // CGM the export holds and the CONTROLLER did not: `InputWindowBuilder` gates glucose to
        // `receivedDate ?? startDate <= t` (:93), which is the right causality -- a controller cannot
        // dose off a reading it did not hold -- so a window whose uploads backfilled overnight is
        // replayable only where the uploader was live. That is a different input from the decision
        // cadence, and a window can lose either: on one Loop->Trio switcher the counter stopped
        // ~22:00-23:50 and resumed ~05:00-06:30 every night, 479 hole-hours with CGM sitting inside,
        // while the arm exited 0 over the requested date range with an empty `provenanceWarnings` and
        // `glucose.json` read a healthy 284 buckets/day against the trace's 186 (trio, 2026-12-16,
        // docs/handoffs/2026-12-16-trio-late-received-cgm-thins-windows.md). The damage is not only
        // to `n`: the surviving days are SELECTED -- the days whose uploads behaved are not the days
        // whose glucose behaved, and one donor's field Trio TIR is 74.58 over its 81 complete days
        // and 65.81 over the 4 its arm could score.
        //
        // Measured as the engine's own condition rather than as a lag statistic: a decision at `t`
        // needs a VISIBLE reading no older than 30 min (the minimum-data guard at :95), so walk the
        // window at 5-minute resolution and count the instants with none. Reporting the share that
        // hold CGM in the export SEPARATELY from the total is what tells a withheld upload from a
        // sensor gap, and the two really do separate: over one 4-day window sw01 is dead at 3.0 % of
        // instants with 0.0 % holding CGM (its sensor was off), against sw26's 45.2 % dead of which
        // 26.7 % holds CGM, and sw12's 97.0 % / 97.0 %. Without the second number a quiet donor and a
        // withheld one print the same.
        //
        // NOT the same quantity as an arm's missing-step count, and they must not be quoted as one:
        // these are NESTED gates, not two settings of one threshold. `--cgm-stale-guard-min` skips a
        // cycle when no reading's TIMESTAMP is within the guard (`DecisionTiming.skip`, which reads
        // `substrate` and never consults `receivedDate`), and visibility binds afterwards, at the
        // 30-min minimum-data check on the already-filtered slice. So an arm's lost steps are the
        // union of the two causes and this screen measures only the second -- the one about uploads.
        // On a backfilled night the timestamps are regular, so a 5-minute guard passes and the
        // visibility check is what stops the step, which is why the step counts tracked this measure
        // on the switcher window; that agreement is a property of those donors, not an identity
        // (trio's flag, 2026-12-16).
        //
        // The 2 % cut is a REPORTING FLOOR, not a safety threshold, and there is no valley to derive
        // one from: across 25 switcher exports the whole-file withheld share runs 0.0 % on twelve
        // donors and then 0.1, 0.3, 0.8, 1.6, 3.2, 3.2, 7.2, 9.9, 12.9, 17.2, 35.4, 57.7 % with no
        // empty band. It is set where the loss stops being an isolated hour or two (2 % of a 4-day
        // window is ~2 h) and starts being able to select days; the message carries the measured
        // share so the reader judges rather than trusting the cut.
        if let iv = interval,
           let raw = try? Data(contentsOf: dir.appendingPathComponent("glucose.json")),
           let rows = try? JSONSerialization.jsonObject(with: raw) as? [[String: Any]] {
            let iso = ISO8601DateFormatter(); iso.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            let plain = ISO8601DateFormatter()
            func parse(_ s: Any?) -> Date? {
                guard let a = s as? String else { return nil }
                return iso.date(from: a) ?? plain.date(from: a)
            }
            var samples: [(start: Double, visible: Double)] = []
            var carryRecv = 0
            for r in rows {
                guard let st = parse(r["startDate"]) else { continue }
                let s = st.timeIntervalSince1970
                guard s >= iv.start.timeIntervalSince1970 - 1800, s <= iv.end.timeIntervalSince1970 else { continue }
                let recv = parse(r["receivedDate"])
                if recv != nil { carryRecv += 1 }
                samples.append((s, (recv ?? st).timeIntervalSince1970))
            }
            samples.sort { $0.start < $1.start }
            var lo = 0, hi = 0, slots = 0, dead = 0, deadWithCGM = 0
            var t = iv.start.timeIntervalSince1970
            let end = iv.end.timeIntervalSince1970
            while t < end {
                slots += 1
                while lo < samples.count && samples[lo].start < t - 1800 { lo += 1 }
                while hi < samples.count && samples[hi].start <= t { hi += 1 }
                let win = samples[lo..<max(lo, hi)]
                if !win.contains(where: { $0.visible <= t }) {
                    dead += 1
                    if !win.isEmpty { deadWithCGM += 1 }
                }
                t += 300
            }
            let withheld = slots > 0 ? Double(deadWithCGM) / Double(slots) : 0
            if withheld >= 0.02 {
                warnings.append(String(format:
                    "glucose.json: at %.1f%% of 5-minute instants in the replay window the export holds CGM the "
                    + "controller had NOT received yet (%.1f%% carry no visible reading at all, sensor gaps "
                    + "included) -- the replay cannot step there however much glucose the file shows, and the days "
                    + "that survive are selected by upload behaviour, not by glucose; compare the field over the "
                    + "SAME days as the arm, not over its own complete days",
                    withheld * 100, slots > 0 ? Double(dead) / Double(slots) * 100 : 0))
            } else if carryRecv == 0, let v = version, v < 32 {
                // The resolution half: `receivedDate` arrived at data_version 32, so on an older
                // export this screen reads zero because the field it needs is absent, not because the
                // uploads were live -- and v23-v31 clear the validated-version gate above silently.
                warnings.append("glucose.json carries no receivedDate (data_version \(v) predates 32):"
                                + " late-received CGM CANNOT be measured on this export, so a quiet result"
                                + " here is the field being absent rather than the uploads being live")
            }
        }
        // Dose history with nothing in the window: the controller replays believing the person took
        // no insulin at all, which completes with a full step count and warns only about the BODY's
        // ISF fallback -- a message about a different quantity than the one that is missing.
        if let iv = interval,
           let raw = try? Data(contentsOf: dir.appendingPathComponent("doses.json")),
           let rows = try? JSONSerialization.jsonObject(with: raw) as? [[String: Any]] {
            let iso = ISO8601DateFormatter(); iso.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            let plain = ISO8601DateFormatter()
            let inWindow = rows.filter {
                guard let a = $0["startDate"] as? String,
                      let d = iso.date(from: a) ?? plain.date(from: a) else { return false }
                return d >= iv.start && d <= iv.end
            }.count
            if inWindow == 0 {
                warnings.append("doses.json has no dose records inside the replay window (\(rows.count) in the"
                                + " file overall) -- the controller replays believing no insulin was taken;"
                                + " the replay is NOT faithful")
            }
        }
        return (version, warnings)
    }

    static func writeTrace(
        simResult: ClosedLoopSimResult,
        data: PreloadedData,
        to url: URL,
        exportDataVersion: Int? = nil,
        provenanceWarnings: [String] = [],
        cfIdentity: Bool = false,
        bodyResponse: BodyResponseInfo? = nil,
        localClock: LocalClockInfo? = nil,
        inputs: InputsInfo? = nil
    ) throws {
        let mgdlUnit = LoopUnit.milligramsPerDeciliter
        let formatter = ISO8601DateFormatter()
        formatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]

        struct Pred: Codable {
            let t: String
            let baselineDose: Double
            let candidateDose: Double
            let deltaDose: Double
            let isf: Double
            let candidateBolus: Double      // auto-bolus U this step
            let candidateTempRate: Double   // temp basal rate U/hr this step
            let candidateTempAction: String // temp-strategy ifNecessary action: set|cancel|none
            let baselineEventualBG: Double  // sim Loop forecast on REAL BG (vs field devicestatus)
            let baselineIOB: Double
            let baselineCOB: Double
            let baselineMomentum: Double    // net momentum contribution to forecast (mg/dL)
            let baselineRC: Double          // net retrospective-correction contribution (mg/dL)
            let baselineDiscrepancy: Double // latest 30-min RC discrepancy (mg/dL)
            let candidateEventualBG: Double // sim Loop forecast on counter BG (CF)
            let candidateIOB: Double
            let candidateCOB: Double
            let candidateMomentum: Double   // candidate's net momentum contribution IN ISOLATION (mg/dL)
            let candidateRC: Double         // candidate's net RC contribution IN ISOLATION (mg/dL); = asym-IRC when enabled
            let candidateMomentumMarginal: Double // MARGINAL effect on eventualBG (with - without momentum; accounts for blend)
            let candidateRCMarginal: Double       // MARGINAL effect on eventualBG (with - without RC)
            let candidateAutosensRatio: Double  // OAPS autosens ratio (nan for Loop)
            let candidateMinGuardBG: Double     // OAPS predicted-min BG gating SMB (nan for Loop)
            let candidateMinPredBG: Double      // OAPS predicted-min BG (nan for Loop)
            let candidateICE: Double            // raw insulin-counteraction effect, latest interval (mg/dL)
            let candidateCarbEffect: Double     // ICE portion absorbed by dynamic carbs (mg/dL)
            let candidateDiscrepancy: Double    // ICE − carbEffect = RC-bound remainder (mg/dL)
            let candidateSensModeMult: Double   // Sensitive Mode ISF multiplier (1.0 = inactive)
            let candidateSlowRcLevel: Double?   // slow RC EWMA level this step (nil = slow RC off)
            let candidateSlowRcMult: Double?    // slow RC clamped ISF multiplier this step (nil = off)
            let candidateRunwayShift: Double?   // gr2 runway target shift, mg/dL (nil = not a Loop step)
            let candidatePostlowRiseCut: Double? // gr2 post-low RC rise cut active, 1/0
            let candidateBandDepth: Double?     // gr2 band depth at its horizon, mg/dL (0 = not applied)
            let candidateManualBolusRecOut: Double // candidate recommended MANUAL bolus this step (pre-factor full correction)
            let plantBolusU: Double             // --plant-behavior: bolus delivered this step at the plant person's request
            let plantCarbsG: Double             // --plant-behavior: carbs the plant person entered during this step
            // PATIENT IOB — field dosing and candidate dosing through the SAME patient
            // insulin model (net-basal, scheduled-gap-filled). Independent of NS
            // devicestatus timing and of any candidate IOB-method changes. Use these
            // as the fair field-vs-candidate IOB comparison.
            let patientIOBField: Double
            let patientIOBCandidate: Double
            let baselinePredCurve: [Double]?       // full baseline forecast curve (mg/dL, 5-min spaced from t); nil unless --export-forecast-curve
            let candidatePredCurve: [Double]?      // the candidate's, same spacing and flag
            let candidateEntryRate: Double?        // C50 entry gate: entries/day at this decision; nil unless --candidate-entry-gate
            let candidateGateAuto: Int?            // C50 entry gate: 1 = auto config, 0 = entries config
            let candidateRuleNeeds: Double?        // E68c needs rule: needs factor in force; nil unless --candidate-needs-rule
        }
        struct ActualSample: Codable { let t: String; let bg: Double }
        struct CounterSample: Codable { let t: String; let bg: Double? }   // nil: the plant's CGM gave no reading
        struct CurvePoint: Codable { let tMin: Double; let percentRemaining: Double; let percentDelivered: Double }
        // Canonical insulin-delivery stream — uniform for both arms so a renderer
        // can plot ACTUAL delivery (basal rate + boluses, auto vs manual) without
        // reconstructing it from caches. `source` = "field" (real pump history) or
        // "candidate" (what the candidate's body received). `kind` = "basal"
        // or "bolus". For basal, `rateUhr` is the delivered rate and `amountU` the
        // units over [t, tEnd]; for bolus, `amountU` is the bolus and `rateUhr` nil.
        // NOTE: `Pred.baselineDose` is a decision-time RECOMMENDATION, NOT delivery —
        // use this stream (source=="field") for what the pump actually delivered.
        struct DeliveryRecord: Codable {
            let t: String
            let tEnd: String?
            let source: String
            let kind: String
            let automatic: Bool
            let amountU: Double
            let rateUhr: Double?
        }
        struct Trace: Codable {
            let baselineLabel: String
            let candidateLabel: String
            let intervalStart: String
            let intervalEnd: String
            let activityDurationMinutes: Double
            let predictions: [Pred]
            let actual: [ActualSample]
            let counter: [CounterSample]   // closed-loop trajectory (NEW)
            let delivery: [DeliveryRecord] // canonical actual-delivery stream (NEW)
            let insulinActivityCurve: [CurvePoint]
            let closedLoop: Bool
            let exportDataVersion: Int?          // --data-dir export's manifest version (nil = unstamped)
            let provenanceWarnings: [String]     // stale export / missing donor flags; empty = clean
            let bodyISF: BodyISFInfo?            // counterfactual body's ISF (nil: no counterfactual / external plant)
            /// What the simulated person DID about an approaching low: one row per treatment the
            /// body started, with its total effect in mg/dL. Empty when no counterfactual body ran.
            /// Before this (2026-12-20) the events reached only stderr behind LOW_RESPONSE_DUMP, so
            /// every bed had to know to keep them and adaptive's 12,090 arms did not.
            let bodyTreatments: [ClosedLoopSimResult.BodyTreatment]
            /// The recorded-side mass the body subtracted. `bodyTreatments` is the replayed side only;
            /// what reached glucose is the difference of the two (2026-12-25).
            let bodyTreatmentsRecorded: [ClosedLoopSimResult.BodyTreatment]
            let bodyResponse: BodyResponseInfo?  // low response / GE / counter-reg that ran (nil: no ICE-replay body)
            let localClock: LocalClockInfo?      // the clock every per-local-hour feature read
            let inputs: InputsInfo?              // content hashes of every by-name input, the host and the binary
        }

        let preds = simResult.steps.map {
            Pred(t: formatter.string(from: $0.t),
                 baselineDose: $0.baselineDose,
                 candidateDose: $0.candidateDose,
                 deltaDose: $0.deltaDose,
                 isf: $0.isf,
                 candidateBolus: $0.candidateBolus,
                 candidateTempRate: $0.candidateTempRate,
                 candidateTempAction: $0.candidateTempAction,
                 baselineEventualBG: $0.baselineEventualBG,
                 baselineIOB: $0.baselineIOB,
                 baselineCOB: $0.baselineCOB,
                 baselineMomentum: $0.baselineMomentum,
                 baselineRC: $0.baselineRC,
                 baselineDiscrepancy: $0.baselineDiscrepancy,
                 candidateEventualBG: $0.candidateEventualBG,
                 candidateIOB: $0.candidateIOB,
                 candidateCOB: $0.candidateCOB,
                 candidateMomentum: $0.candidateMomentum,
                 candidateRC: $0.candidateRC,
                 candidateMomentumMarginal: $0.candidateMomentumMarginal.isFinite ? $0.candidateMomentumMarginal : 0.0,
                 candidateRCMarginal: $0.candidateRCMarginal.isFinite ? $0.candidateRCMarginal : 0.0,
                 candidateAutosensRatio: $0.candidateAutosensRatio.isFinite ? $0.candidateAutosensRatio : -1.0,
                 candidateMinGuardBG: $0.candidateMinGuardBG.isFinite ? $0.candidateMinGuardBG : -1.0,
                 candidateMinPredBG: $0.candidateMinPredBG.isFinite ? $0.candidateMinPredBG : -1.0,
                 candidateICE: $0.candidateICE.isFinite ? $0.candidateICE : 0.0,
                 candidateCarbEffect: $0.candidateCarbEffect.isFinite ? $0.candidateCarbEffect : 0.0,
                 candidateDiscrepancy: $0.candidateDiscrepancy.isFinite ? $0.candidateDiscrepancy : 0.0,
                 candidateSensModeMult: $0.candidateSensModeMult.isFinite ? $0.candidateSensModeMult : 1.0,
                 candidateSlowRcLevel: $0.candidateSlowRcLevel.isFinite ? $0.candidateSlowRcLevel : nil,
                 candidateSlowRcMult: $0.candidateSlowRcMult.isFinite ? $0.candidateSlowRcMult : nil,
                 candidateRunwayShift: $0.candidateRunwayShift.isFinite ? $0.candidateRunwayShift : nil,
                 candidatePostlowRiseCut: $0.candidatePostlowRiseCut.isFinite ? $0.candidatePostlowRiseCut : nil,
                 candidateBandDepth: $0.candidateBandDepth.isFinite ? $0.candidateBandDepth : nil,
                 candidateManualBolusRecOut: $0.candidateManualBolusRecOut.isFinite ? $0.candidateManualBolusRecOut : 0.0,
                 plantBolusU: $0.plantBolusU,
                 plantCarbsG: $0.plantCarbsG,
                 patientIOBField: $0.patientIOBField.isFinite ? $0.patientIOBField : 0.0,
                 patientIOBCandidate: $0.patientIOBCandidate.isFinite ? $0.patientIOBCandidate : 0.0,
                 baselinePredCurve: $0.baselinePredCurve.isEmpty ? nil : $0.baselinePredCurve,
                 candidatePredCurve: $0.candidatePredCurve.isEmpty ? nil : $0.candidatePredCurve,
                 candidateEntryRate: $0.candidateEntryRate, candidateGateAuto: $0.candidateGateAuto,
                 candidateRuleNeeds: $0.candidateRuleNeeds)
        }
        let actualOut = data.glucose.sorted { $0.startDate < $1.startDate }.map {
            ActualSample(t: formatter.string(from: $0.startDate),
                         bg: $0.quantity.doubleValue(for: mgdlUnit))
        }
        let counterOut = simResult.steps.map {
            CounterSample(t: formatter.string(from: $0.t), bg: $0.counterBG.isFinite ? $0.counterBG : nil)
        }
        let insulinModel = data.therapyTimeline.insulinType.model
        let dur = insulinModel.effectDuration
        var curve: [CurvePoint] = []
        var τ: TimeInterval = 0
        while τ <= dur {
            let pr = insulinModel.percentEffectRemaining(at: τ)
            curve.append(CurvePoint(tMin: τ / 60.0, percentRemaining: pr, percentDelivered: 1.0 - pr))
            τ += 5 * 60
        }

        // ---- Canonical delivery stream (both arms, uniform schema) -------------
        var delivery: [DeliveryRecord] = []
        // FIELD: the real pump history that actually fed the field IOB.
        let dLo = simResult.intervalStart.addingTimeInterval(-6 * 3600)
        // Boluses: raw pump events (preserve the real automatic/manual flag).
        for d in data.doses
        where d.deliveryType == .bolus && d.startDate >= dLo && d.startDate <= simResult.intervalEnd {
            delivery.append(DeliveryRecord(
                t: formatter.string(from: d.startDate),
                tEnd: formatter.string(from: d.endDate),
                source: "field", kind: "bolus", automatic: d.automatic,
                amountU: d.volume, rateUhr: nil))
        }
        // Basal: the CONTINUOUS delivered rate — temp basal where a temp is active,
        // scheduled basal otherwise — via gap-filled annotation, so the field basal
        // staircase has no holes (raw dose entries only record temps, not the
        // scheduled basal that runs between them).
        let fieldBasalAnnotated = data.doses.annotated(with: data.therapyTimeline.basal, fillBasalGaps: true)
        for d in fieldBasalAnnotated {
            guard case .basal = d.type,
                  d.endDate > dLo, d.startDate <= simResult.intervalEnd else { continue }
            // Skip sub-minute segments: consecutive real temps have ~1-second
            // timestamp gaps, and gap-filling inserts a 1-second scheduled-basal
            // slice there — a spurious rate spike. Real basal segments are minutes.
            guard d.endDate.timeIntervalSince(d.startDate) >= 60 else { continue }
            let hours = max(d.endDate.timeIntervalSince(d.startDate), 0) / 3600.0
            let rate = hours > 0 ? d.volume / hours : 0.0
            delivery.append(DeliveryRecord(
                t: formatter.string(from: d.startDate),
                tEnd: formatter.string(from: d.endDate),
                source: "field", kind: "basal", automatic: true,
                amountU: d.volume, rateUhr: rate))
        }
        // CANDIDATE: what the candidate's body received -- counterfactualDoses, the history the
        // physics and the patient IOB integrate, gap-filled with scheduled basal exactly as the
        // field side. Burn-in, --cf-identity and runs with no counterfactual (DTR, open loop) ran on
        // the real record, so there the candidate stream is the field's. The pump folds each step's
        // auto-bolus into that step's temp segment (CandidatePump.StepDelivery.tempVolume); it is
        // taken back out here and emitted as a bolus. amountU is what the pump DELIVERED (whole
        // pulses); rateUhr is the commanded rate on the candidate's own temp segments and
        // volume/time elsewhere. Basal records are run-length compacted (one span per rate).
        let candDoses = simResult.counterfactualDoses.isEmpty ? data.doses : simResult.counterfactualDoses
        // Steps whose temp segment (starting at step.t) the candidate's pump delivered.
        var ownStep: [Date: (rate: Double, bolus: Double)] = [:]
        if !cfIdentity {
            for step in simResult.steps where step.candidateBasalDeliveredU.isFinite {
                ownStep[step.t] = (step.candidateTempRate, step.candidateBolus)
            }
        }
        var ownSegs: [(s: Date, e: Date, rate: Double)] = []
        let candBasal: [EvalInsulinDose] = candDoses.map { d in
            guard d.deliveryType == .basal, let own = ownStep[d.startDate] else { return d }
            ownSegs.append((d.startDate, d.endDate, own.rate))
            var b = d; b.volume = max(d.volume - own.bolus, 0); return b
        }
        ownSegs.sort { $0.s < $1.s }
        func ownRate(at t: Date) -> Double? {
            var lo = 0, hi = ownSegs.count
            while lo < hi { let m = (lo + hi) / 2; if ownSegs[m].s <= t { lo = m + 1 } else { hi = m } }
            guard lo > 0, t < ownSegs[lo - 1].e else { return nil }
            return ownSegs[lo - 1].rate
        }
        var run: (s: Date, e: Date, rate: Double, u: Double)? = nil
        func flushRun() {
            guard let r = run else { return }
            delivery.append(DeliveryRecord(
                t: formatter.string(from: r.s), tEnd: formatter.string(from: r.e),
                source: "candidate", kind: "basal", automatic: true, amountU: r.u, rateUhr: r.rate))
            run = nil
        }
        let candAnnotated = candBasal.annotated(with: data.therapyTimeline.basal, fillBasalGaps: true)
            .sorted { $0.startDate < $1.startDate }
        for d in candAnnotated {
            guard case .basal = d.type, d.endDate > dLo, d.startDate <= simResult.intervalEnd,
                  d.endDate.timeIntervalSince(d.startDate) >= 60 else { continue }   // as the field side
            let hours = d.endDate.timeIntervalSince(d.startDate) / 3600.0
            let rate = ownRate(at: d.startDate) ?? d.volume / hours
            if let r = run, abs(r.rate - rate) < 1e-9, abs(d.startDate.timeIntervalSince(r.e)) < 1 {
                run = (r.s, d.endDate, r.rate, r.u + d.volume)
            } else {
                flushRun(); run = (d.startDate, d.endDate, rate, d.volume)
            }
        }
        flushRun()
        var candBoluses: [(t: Date, tEnd: Date?, automatic: Bool, u: Double)] = candDoses.compactMap { d in
            guard d.deliveryType == .bolus, d.startDate >= dLo, d.startDate <= simResult.intervalEnd else { return nil }
            return (d.startDate, d.endDate, d.automatic, d.volume)
        }
        for (t, own) in ownStep where own.bolus > 0 { candBoluses.append((t, nil, true, own.bolus)) }
        for b in candBoluses.sorted(by: { $0.t < $1.t }) {
            delivery.append(DeliveryRecord(
                t: formatter.string(from: b.t), tEnd: b.tEnd.map { formatter.string(from: $0) },
                source: "candidate", kind: "bolus", automatic: b.automatic, amountU: b.u, rateUhr: nil))
        }

        let trace = Trace(
            baselineLabel: simResult.baselineLabel,
            candidateLabel: simResult.candidateLabel,
            intervalStart: formatter.string(from: simResult.intervalStart),
            intervalEnd: formatter.string(from: simResult.intervalEnd),
            activityDurationMinutes: dur / 60.0,
            predictions: preds,
            actual: actualOut,
            counter: counterOut,
            delivery: delivery,
            insulinActivityCurve: curve,
            closedLoop: true,
            exportDataVersion: exportDataVersion,
            provenanceWarnings: provenanceWarnings,
            bodyISF: simResult.bodyISF,
            bodyTreatments: simResult.bodyTreatments,
            bodyTreatmentsRecorded: simResult.bodyTreatmentsRecorded,
            bodyResponse: bodyResponse,
            localClock: localClock,
            inputs: inputs
        )

        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted]
        let json = try encoder.encode(trace)
        try json.write(to: url)
    }

    /// Parse a (time, isf_multiplier) CSV. Returns a per-step lookup keyed
    /// by step time (rounded to nearest `stepSeconds` grid). Header row is
    /// auto-skipped if its second column doesn't parse as a number.
    static func loadIsfMultiplierCSV(
        path: String,
        stepSeconds: TimeInterval
    ) throws -> [Date: Double] {
        let text = try String(contentsOfFile: path, encoding: .utf8)
        // Strict ISO8601 first, then a permissive fallback that accepts the
        // pandas-default "YYYY-MM-DD HH:MM:SS+00:00" (space separator instead
        // of 'T'). We lost a debugging session because pandas produced the
        // space form and ISO8601DateFormatter silently rejected every row.
        let iso = ISO8601DateFormatter()
        iso.formatOptions = [.withInternetDateTime]
        let isoFrac = ISO8601DateFormatter()
        isoFrac.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        var out: [Date: Double] = [:]
        for raw in text.split(separator: "\n", omittingEmptySubsequences: true) {
            let line = raw.trimmingCharacters(in: .whitespacesAndNewlines)
            if line.isEmpty { continue }
            let parts = line.split(separator: ",", maxSplits: 2).map { String($0).trimmingCharacters(in: .whitespaces) }
            guard parts.count >= 2 else { continue }
            guard let mult = Double(parts[1]) else { continue }
            // Normalize space-separator → 'T' before handing to ISO8601 parser
            let tsStr: String = {
                var s = parts[0]
                if s.count > 10, s[s.index(s.startIndex, offsetBy: 10)] == " " {
                    s.replaceSubrange(s.index(s.startIndex, offsetBy: 10)...s.index(s.startIndex, offsetBy: 10), with: "T")
                }
                return s
            }()
            guard let t = iso.date(from: tsStr) ?? isoFrac.date(from: tsStr) else { continue }
            let rounded = Date(timeIntervalSince1970:
                (t.timeIntervalSince1970 / stepSeconds).rounded() * stepSeconds)
            out[rounded] = mult
        }
        return out
    }

    /// Returns a `@Sendable` progress callback that prints a newline-per-event
    /// "Progress: X%  elapsed=…s  ETA=…s" line — at most every 2 seconds AND
    /// at every whole-percent change. Newlines so `tee` / log monitors see
    /// updates; the throttle keeps it from spamming on per-step calls.
    static func makeProgressReporter() -> @Sendable (Double) -> Void {
        let state = ProgressState()
        return { f in
            let pct = Int(f * 100)
            let now = Date()
            state.lock.lock()
            defer { state.lock.unlock() }
            let elapsed = now.timeIntervalSince(state.startedAt)
            let dueByPct = pct > state.lastPctReported
            let dueByTime = now.timeIntervalSince(state.lastReportAt) >= 2.0
            if dueByPct || dueByTime {
                let eta = pct > 0 ? Int(elapsed * (100.0 - Double(pct)) / Double(pct)) : 0
                printStderr("Progress: \(pct)%  elapsed=\(Int(elapsed))s  ETA=\(eta)s\n")
                state.lastPctReported = pct
                state.lastReportAt = now
            }
        }
    }

    private final class ProgressState: @unchecked Sendable {
        let lock = NSLock()
        let startedAt = Date()
        var lastReportAt = Date()
        var lastPctReported: Int = -1
    }

}
