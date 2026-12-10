// LoopAdapter.swift — DosingEngine implementation backed by LoopAlgorithm.
//
// Thin pass-through to `ClosedLoopSimulator.simStepDose(...)`. Keeps the
// existing canonical doses-path generatePrediction call intact so identity
// sanity (LoopAdapter on both legs, equal configs) stays bit-identical to
// pre-engine-refactor behavior.

import Foundation
import LoopAlgorithm

struct LoopAdapter: DosingEngine {
    func step(_ req: EngineStepRequest) -> EngineStepResult {
        // simStepDose lives on `EvaluationEngine` (see ClosedLoopSimulator.swift
        // which is an `extension EvaluationEngine`).
        let r = EvaluationEngine.simStepDose(
            t: req.t,
            input: req.input,
            config: req.config,
            therapy: req.therapy,
            glucoseMgdl: req.glucoseMgdl,
            glucoseSamples: req.glucoseSamples,
            extraISFMultiplier: req.extraISFMultiplier,
            forecastOffsetMgdl: req.forecastOffsetMgdl,
            perStepIsfMultByTime: req.perStepIsfMultByTime,
            isfBoostActiveOnly: req.isfBoostActiveOnly,
            egpPhysicalDecomposition: req.egpPhysicalDecomposition,
            timeBasedAFScale: req.timeBasedAFScale,
            lastAutoBolusAt: req.lastAutoBolusAt
        )
        let gr2 = req.config.sigmaBandK > 0 || req.config.runwayFraction > 0 || req.config.postlowRcRiseScale != 1.0
        return EngineStepResult(
            dose: r.dose,
            bolus: r.bolus,
            tempRate: r.tempRate,
            prediction: r.prediction,
            manualBolusRec: r.manualBolusRec,
            tempAction: r.tempAction,
            algorithmInputFixture: r.fixture,
            // gr2 diagnostics only when a gr2 part is configured: nan elsewhere, so traces without gr2 don't change.
            runwayShift: gr2 ? r.runwayShift : .nan,
            postlowRiseCut: gr2 ? (r.postlowRiseCut ? 1 : 0) : .nan,
            bandDepth: gr2 ? r.bandDepth : .nan
        )
    }
}
