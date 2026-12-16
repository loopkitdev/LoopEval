// InputWindowBuilder.swift — slices pre-loaded data into per-step inputs

import Foundation
import LoopAlgorithm

// MARK: – Binary search helpers

/// Returns the index of the first element whose keyPath value is >= `date`.
private func lowerBound<T>(_ array: [T], by date: Date, key: KeyPath<T, Date>) -> Int {
    var lo = 0, hi = array.count
    while lo < hi {
        let mid = (lo + hi) / 2
        if array[mid][keyPath: key] < date { lo = mid + 1 } else { hi = mid }
    }
    return lo
}

/// Returns the index one past the last element whose keyPath value is <= `date`.
private func upperBound<T>(_ array: [T], by date: Date, key: KeyPath<T, Date>) -> Int {
    var lo = 0, hi = array.count
    while lo < hi {
        let mid = (lo + hi) / 2
        if array[mid][keyPath: key] <= date { lo = mid + 1 } else { hi = mid }
    }
    return lo
}

// MARK: – PredictionInput

/// The sliced inputs needed to call LoopAlgorithm.generatePrediction at a
/// specific point in time.
struct PredictionInput {
    let glucose: [EvalGlucoseSample]
    let doses: [EvalInsulinDose]
    let carbs: [EvalCarbEntry]
    let basal: [AbsoluteScheduleValue<Double>]
    let sensitivity: [AbsoluteScheduleValue<LoopQuantity>]
    let carbRatio: [AbsoluteScheduleValue<Double>]
    let target: [AbsoluteScheduleValue<ClosedRange<LoopQuantity>>]
}

// MARK: – InputWindowBuilder

/// Efficiently slices pre-loaded data to build inputs for
/// `LoopAlgorithm.generatePrediction()` at any point in time `t`.
///
/// All arrays must be sorted ascending by startDate before passing them in.
struct InputWindowBuilder: Sendable {
    let glucose: [EvalGlucoseSample]
    let doses: [EvalInsulinDose]
    let carbs: [EvalCarbEntry]
    let therapyTimeline: TherapyTimeline
    let config: EvalConfig

    // MARK: – Build input for time t

    /// Returns a `PredictionInput` suitable for calling `generatePrediction(start: t, ...)`.
    ///
    /// - Parameter includeFutureInsulin: Override for the config flag. Pass `false` to
    ///   exclude doses after `t` (useful for side-by-side comparison curves). Defaults
    ///   to `config.includeFutureInsulin`.
    ///
    /// Returns `nil` if there is insufficient data — specifically, if there is no
    /// CGM reading within the last 30 minutes of `t`.
    /// - Parameter decisionAnchor: The instant the decision is triggered, used as the
    ///   decision-time dose cutoff (doses at/after it are this cycle's OWN output and are
    ///   excluded). Pass the COMMON step time in multi-arm contexts (the closed-loop sim
    ///   passes `t` for both arms so the cutoff is symmetric and identity is preserved).
    ///   When nil (forecast-match's natural use), the CUTOFF defaults to the triggering
    ///   CGM time (the latest glucose sample ≤ `t`) — robust to `t` being a few seconds
    ///   AFTER the CGM (e.g. when `t` is the timestamp of the dose this decision enacted).
    ///   The in-progress temp's clip boundary does NOT share that default: it falls back
    ///   to `t`, because deployed Loop trims at `now`. See the note beside `clipBoundary`.
    func buildInput(at t: Date,
                    includeFutureInsulin overrideFuture: Bool? = nil,
                    includeFutureCarbs overrideFutureCarbs: Bool? = nil,
                    carbVisibilityCutoff: Date? = nil,
                    decisionAnchor: Date? = nil) -> PredictionInput? {

        let useFutureInsulin = overrideFuture ?? config.includeFutureInsulin
        let useFutureCarbs   = overrideFutureCarbs ?? config.includeFutureCarbs

        // ── Glucose ─────────────────────────────────────────────────────────────
        let glucoseWindowStart = t.addingTimeInterval(-config.glucoseLookbackHours * 3600)
        let gLo = lowerBound(glucose, by: glucoseWindowStart, key: \.startDate)
        let gHi = upperBound(glucose, by: t, key: \.startDate)
        // Visibility gate: a decision at `t` sees only samples the CONTROLLER held by
        // `t` (`receivedDate`, when set — a delayed reading is post-dated past the
        // decisions the real Loop made without it). Same causality rule as the carb
        // `entryDate` gate below. Filtering can't disturb startDate ordering, so the
        // binary-searched window stays valid.
        let glucoseSlice = gLo < gHi
            ? glucose[gLo..<gHi].filter { ($0.receivedDate ?? $0.startDate) <= t }
            : []

        // Minimum data check: at least one reading in the last 30 min
        let recentCutoff = t.addingTimeInterval(-30 * 60)
        guard glucoseSlice.last.map({ $0.startDate >= recentCutoff }) == true else {
            return nil
        }

        // ── Doses ────────────────────────────────────────────────────────────────
        // The decision is triggered by the latest CGM (`decisionTime`), NOT the
        // evaluation instant `t` (which, in field-replay, is often the timestamp of
        // the dose this very decision enacted — a few seconds AFTER the triggering
        // CGM). Loop doses strictly BEFORE the CGM that triggered it; the dose it
        // then enacts lands slightly later (startDate >= decisionTime). Including
        // that dose would feed the decision its OWN just-enacted insulin (inflated
        // IOB + a suppressed forecast → a systematic under-dose artifact). So the
        // decision-time dose window ends at the triggering CGM and EXCLUDES anything
        // at or after it.
        let decisionTime = decisionAnchor ?? glucoseSlice.last!.startDate

        // The CUTOFF above and the in-progress temp's CLIP BOUNDARY are two different
        // instants and must not be conflated. The cutoff answers "which doses are this
        // decision's own output?" and stays anchored on the triggering CGM. The clip
        // boundary answers "how much of the running temp has been delivered?", and
        // deployed Loop answers that with `now` — `DoseStore.getGlucoseEffects` is called
        // with `basalDosingEnd: now()`, never with the glucose date.
        //
        // Verified against the instrumented rig, which records `basalDosingEnd` per cycle:
        // it equals the capture instant on 389/389 cycles and the latest glucose on
        // 0/389. The two coincide on a donor whose CGM arrives promptly (~5 s), which is
        // why this went unnoticed — but on the rig, whose network CGM feed lags a median
        // 280 s (p95 597 s), anchoring on glucose clipped the running temp 281 s short.
        // Same failure as the momentum window anchoring fixed in d19d903.
        let clipBoundary = decisionAnchor ?? t
        let doseWindowStart = t.addingTimeInterval(-config.insulinLookbackHours * 3600)
        let dLo = lowerBound(doses, by: doseWindowStart, key: \.endDate)
        let dHi: Int
        if useFutureInsulin {
            // Oracle/debug: keep future doses out to +6h from t.
            dHi = upperBound(doses, by: t.addingTimeInterval(6 * 3600), key: \.startDate)
        } else {
            // Decision-time replay: lowerBound gives the first dose with
            // startDate >= decisionTime, so every kept dose has startDate < the
            // triggering CGM — doses "right at / right after" the CGM are ignored.
            dHi = lowerBound(doses, by: decisionTime, key: \.startDate)
        }
        var dosesSlice = dLo < dHi ? Array(doses[dLo..<dHi]) : []
        // Knowledge gate: a decision sees only dose records the CONTROLLER held by the
        // decision instant. Pod-initiated events (suspends) reach Loop's store only when
        // the pod reports back — a record can START before a decision yet be unknown to
        // it (bddp11 07-04 00:15: suspend started 18 s before, learned 90 s after; the
        // replay projected the unknown suspension 30 min forward → +15.8, the night's
        // worst). nil receivedDate = known at startDate, gate is a no-op.
        if !useFutureInsulin {
            dosesSlice = dosesSlice.filter { ($0.receivedDate ?? $0.startDate) <= clipBoundary }
        }
        // In-progress temp basal handling (decision-time only). Default (false): keep the
        // temp's recorded duration projected forward — this best reproduces FieldLoop,
        // which projects the enacted temp/suspend forward (clipping it to end at t worsens
        // the field-match ~3 mg/dL at 6h; projecting the full 30-min commanded duration
        // OVERshoots +10 mg/dL — recorded duration is the best-balanced). Set true for the
        // cleaner going-forward design: a temp still running at t is treated as ENDED at t
        // (only the elapsed [start,t] portion counts; scheduled resumes after).
        if !useFutureInsulin {
            // The temp the PREVIOUS loop enacted is still running at t — the record shows it
            // ending at t only because THIS loop ends it, and single-stream clipping trimmed its
            // `endDate` to t. Recreate it at its programmed rate projected to its COMMANDED end
            // (its finalized pulse-quantized `volume` under-reports the elapsed delivery). The
            // insulin model then gives IOB(t) = rate×elapsed AND keeps the forecast's future
            // rate×remaining. `>=` catches the running temp clipped to end exactly at t.
            // NS data only (tempRate/programmedEnd present); other sources fall back to the flag.
            for i in dosesSlice.indices where dosesSlice[i].deliveryType == .basal && dosesSlice[i].endDate >= clipBoundary {
                // Confirmed against a Loop Issue Report: an ENDED temp uses the pulse-floored
                // deliveredUnits (= NS `amount`), but the IN-PROGRESS temp has deliveredUnits == nil,
                // so Loop's IOB uses programmedUnits = rate×duration, trimmed at t → rate×elapsed
                // (the finalized floored `amount` under-reports the still-running elapsed delivery).
                if let rate = dosesSlice[i].tempRate {
                    if config.clipInProgressTempBasal {
                        let elapsed = max(0, clipBoundary.timeIntervalSince(dosesSlice[i].startDate))
                        dosesSlice[i].volume = rate * (elapsed / 3600.0)
                        dosesSlice[i].endDate = clipBoundary
                    } else {
                        // UNTRIMMED variant: project the running temp to its COMMANDED end at its
                        // programmed rate. This reproduces Loop's `insulinEffectIncludingPendingInsulin`
                        // (DoseStore.getGlucoseEffects with basalDosingEnd: nil) — which is what
                        // becomes dosingDecision.predictedGlucose and therefore the UPLOADED
                        // bgForecast. Loop DOSES on the trimmed variant but RECORDS this one, so
                        // forecast-vs-recorded comparisons must use it or they are apples-to-oranges.
                        //
                        // COMMANDED means 30 minutes from the temp's start — NOT the record's end.
                        // A temp that gets re-issued or superseded is CLIPPED in the final history
                        // (bddp11 suspends: 5-15 min segments), so projecting to the record end
                        // silently resumes scheduled basal for the clipped remainder. During
                        // suspends that reads ~scheduled × 20 min × ISF ≈ 8-15 mg/dL LOW — exactly
                        // partitioned by cycle: every suspend cycle -8..-14, every non-suspend ±0.4
                        // (bddp11 2026-07-03 21:00, the case that exposed it). Loop always commands
                        // 30-minute temps; use max(record, 30 min) so a full-length record is
                        // unchanged.
                        let recorded = max(0, dosesSlice[i].endDate.timeIntervalSince(dosesSlice[i].startDate))
                        let full = max(recorded, 30 * 60)
                        dosesSlice[i].endDate = dosesSlice[i].startDate.addingTimeInterval(full)
                        dosesSlice[i].volume = rate * (full / 3600.0)
                    }
                } else if config.clipInProgressTempBasal {
                    let full = dosesSlice[i].endDate.timeIntervalSince(dosesSlice[i].startDate)
                    let elapsed = max(0, clipBoundary.timeIntervalSince(dosesSlice[i].startDate))
                    dosesSlice[i].volume = full > 0 ? dosesSlice[i].volume * (elapsed / full) : 0
                    dosesSlice[i].endDate = clipBoundary
                }
            }
        }
        // A dated controller curve change re-evaluates the whole history on the curve in force
        // at this decision (see TherapySettings.insulinTypeChanges).
        if !therapyTimeline.insulinTypeChanges.isEmpty {
            let preset = therapyTimeline.insulinType(at: t)
            for i in dosesSlice.indices { dosesSlice[i].insulinType = preset }
        }

        // ── Carbs ────────────────────────────────────────────────────────────────
        // Window the absorption-relevant range by MEAL TIME (startDate), then
        // gate visibility by ENTRY TIME (entryDate): NORMAL dosing only knows about a
        // carb once the user has logged it by the forecast base time t (entryDate <= t).
        // A decision at t must NEVER see carbs entered after t. (The manual-bolus
        // recommendation path applies a tight, separate same-transaction relaxation —
        // see ClosedLoopSimulator — but normal auto-dosing stays strictly causal here.)
        // Meal time (startDate) can sit anywhere in the absorption window, incl. future.
        let carbWindowStart = t.addingTimeInterval(-config.carbLookbackHours * 3600)
        let carbWindowEnd   = t.addingTimeInterval(6 * 3600)
        let cLo = lowerBound(carbs, by: carbWindowStart, key: \.startDate)
        let cHi = upperBound(carbs, by: carbWindowEnd, key: \.startDate)
        var carbsSlice = cLo < cHi ? Array(carbs[cLo..<cHi]) : []
        if !useFutureCarbs {
            if let cutoff = carbVisibilityCutoff {
                // Manual-bolus recommendation path: gate by the TRUE entry time (entryDate),
                // bypassing the user-takeover visibility deferral that `dosingVisibleDate`
                // carries — so a carb co-logged with the bolus is visible to the bolus's own
                // recommendation even though normal dosing defers it. A future MEAL time
                // (startDate) is still kept (it's in the absorption window) so its predicted
                // absorption is in the forecast the bolus is computed against.
                carbsSlice = carbsSlice.filter { $0.entryDate <= cutoff }
            } else {
                // Normal dosing: strictly causal on the (possibly deferred) dosing gate.
                carbsSlice = carbsSlice.filter { $0.dosingVisibleDate <= t }
            }

            // ── Collapse carb REVISIONS ─────────────────────────────────────────
            // An edited carb entry is represented as several revisions sharing a
            // revisionKey (e.g. 15g visible from 11:26, 45g visible from 12:01).
            // The visibility filter above keeps EVERY revision whose gate <= t, so
            // after an edit both the 15g and 45g revisions survive and would SUM to
            // 60g. Keep only the LATEST-visible revision per key — exactly the grams
            // the deployed Loop had at the decision time. Entries with no
            // revisionKey (the non-edited common case) pass through untouched, so
            // this is a no-op for any input that carries no revisions.
            if carbsSlice.contains(where: { $0.revisionKey != nil }) {
                let useCutoff = carbVisibilityCutoff != nil
                var latestByKey: [String: EvalCarbEntry] = [:]
                var passthrough: [EvalCarbEntry] = []
                for c in carbsSlice {
                    guard let key = c.revisionKey else { passthrough.append(c); continue }
                    let gate = useCutoff ? c.entryDate : c.dosingVisibleDate
                    if let existing = latestByKey[key] {
                        let exGate = useCutoff ? existing.entryDate : existing.dosingVisibleDate
                        if gate > exGate { latestByKey[key] = c }
                    } else {
                        latestByKey[key] = c
                    }
                }
                carbsSlice = (passthrough + Array(latestByKey.values))
                    .sorted { $0.startDate < $1.startDate }
            }
        }

        // ── Earliest dose start (needed for basal + ISF alignment) ──────────────
        // Doses are overlap-filtered: some may have startDates BEFORE basalWindowStart
        // (due to the 2h extension in getDoses). LoopAlgorithm requires
        // `basal.first.startDate <= doses.first.startDate` or it sets activeInsulin = 0.
        let nominalBasalWindowStart = t.addingTimeInterval(-config.insulinLookbackHours * 3600)
        let earliestDoseStart = dosesSlice.map(\.startDate).min() ?? nominalBasalWindowStart
        let basalWindowStart = min(nominalBasalWindowStart, earliestDoseStart)

        // ── Decision-time override gating ─────────────────────────────────────────
        // Apply ONLY the Temporary Overrides the user had enabled by the decision
        // time `t` (window.start <= t). A future override (created later) must be
        // invisible to this earlier forecast — the same causal gate as carb
        // visibility. We slice the RAW (un-override) schedules and apply the gated
        // windows here, instead of reading the fully-baked schedule (which would
        // leak a not-yet-created override into earlier decisions — e.g. a 10pm
        // "high" override's higher target floor reaching back into a 6pm meal
        // forecast and spuriously gating its auto-bolus). When there are no
        // overrides, srcX == the baked fields and applyOv=false ⇒ behavior is
        // byte-identical to the pre-gating path.
        let applyOv = !therapyTimeline.overrideWindows.isEmpty && !therapyTimeline.rawBasal.isEmpty
        // Include every override that has STARTED by t (start <= t). A window must keep
        // applying to the PAST schedule even after it ended, because doses delivered
        // during it keep their delivery-time ISF/basal (dose-time ISF) for their whole
        // lifetime — dropping an ended override would wrongly revert those past doses'
        // ISF (over-dose). Each window's [start, end] confines its effect; for the
        // FORECAST horizon an ended override (end <= t) naturally contributes nothing.
        //
        // TARGET vs RATE (ISF/basal/CR) diverge for an ACTIVE override, mirroring deployed
        // Loop-main EXACTLY (LoopKit e7e2ee2):
        //  • TARGET — GlucoseRangeSchedule.value(at:) applies the override to every point
        //    `time >= override.start` as long as `now < override.end`; it does NOT check
        //    `time < end`. So while an override is active at the decision (start <= t < end),
        //    its correction range extends FLAT across the whole forecast horizon and never
        //    reverts within it — even a DEFINITE 4h override. (This is the min-guard input:
        //    an active raised target lifts the eventual target, gating the auto-bolus.)
        //  • ISF/basal/CR — DailyValueSchedule.applyingOverride(during: activeInterval) applies
        //    the multiplier only over the time-of-day window [start, end], so those DO revert at
        //    the scheduled end within the forecast.
        // An INDEFINITE active override extends in both. An active override that ended EARLY
        // (`plannedEnd` set) reverts its rates at plannedEnd, the end Loop held, not at the
        // realized `end` it could not know (ETL v40).
        let horizonEnd = t.addingTimeInterval(9 * 3600)
        let ovAtT = applyOv ? OverrideWindow.resolved(therapyTimeline.overrideWindows, at: t) : []
        let gatedTargetWindows: [OverrideWindow] = applyOv ? ovAtT.compactMap { w in
            guard w.start <= t else { return nil }
            guard t < w.end else { return w }   // ended → [start,end] as-is (past-schedule)
            return OverrideWindow(start: w.start, end: horizonEnd,
                                  factor: w.factor, targetLo: w.targetLo, targetHi: w.targetHi,
                                  indefinite: true)                       // ACTIVE → extend flat
        } : []
        let gatedRateWindows: [OverrideWindow] = applyOv ? ovAtT.compactMap { w in
            guard w.start <= t else { return nil }
            guard t < w.end else { return w }                  // ended: [start,end] as-is
            if !w.indefinite {
                guard let pe = w.plannedEnd, pe > w.end else { return w }   // ran its set duration
                return OverrideWindow(start: w.start, end: pe,
                                      factor: w.factor, targetLo: w.targetLo, targetHi: w.targetHi)
            }
            return OverrideWindow(start: w.start, end: horizonEnd,
                                  factor: w.factor, targetLo: w.targetLo, targetHi: w.targetHi,
                                  indefinite: true)                       // indefinite active → extend
        } : []
        // Future-profile-edit gate: a decision at t must not see a profile schedule the
        // user EDITED after t. Hold the decision-time-active profile's schedule across the
        // forecast horizon by clamping at the first edit time > t — drop later-edited
        // segments and extend the active-at-edit value forward. Daily transitions of the
        // active profile BEFORE the edit are preserved (they're known at decision time).
        // editClamp = nil ⇒ no edit ahead ⇒ no-op. (Profile-edit leak fix, 2026-06-22.)
        let editClamp = therapyTimeline.profileEditTimes.first { $0 > t }
        let srcBasal = holdPastEdit(applyOv ? therapyTimeline.rawBasal       : therapyTimeline.basal,       editClamp)
        let srcSens  = holdPastEdit(applyOv ? therapyTimeline.rawSensitivity : therapyTimeline.sensitivity, editClamp)
        let srcCR    = holdPastEdit(applyOv ? therapyTimeline.rawCarbRatio   : therapyTimeline.carbRatio,   editClamp)
        let srcTgt   = holdPastEdit(applyOv ? therapyTimeline.rawTarget      : therapyTimeline.target,      editClamp)

        // ── Basal ────────────────────────────────────────────────────────────────
        let basalWindowEnd = t.addingTimeInterval(2 * 3600)
        var basalSlice = sliceSchedule(
            srcBasal,
            from: basalWindowStart,
            to: basalWindowEnd
        )
        // Extend basal backward/forward to fill any schedule gaps
        if basalSlice.isEmpty {
            let fallback = srcBasal.last?.value ?? 1.0
            basalSlice = [AbsoluteScheduleValue(startDate: basalWindowStart, endDate: basalWindowEnd, value: fallback)]
        } else {
            if basalSlice[0].startDate > basalWindowStart {
                basalSlice[0] = AbsoluteScheduleValue(startDate: basalWindowStart, endDate: basalSlice[0].endDate, value: basalSlice[0].value)
            }
            let li = basalSlice.count - 1
            if basalSlice[li].endDate < basalWindowEnd {
                basalSlice[li] = AbsoluteScheduleValue(startDate: basalSlice[li].startDate, endDate: basalWindowEnd, value: basalSlice[li].value)
            }
        }
        // Apply decision-time-gated overrides to the basal slice (basal × f).
        if applyOv { basalSlice = TemporaryOverrides.applyDoubles(basalSlice, gatedRateWindows, divide: false) }

        // ── Sensitivity (ISF) ────────────────────────────────────────────────────
        // ISF must cover ALL dose startDates AND extend to t+8h (same reasoning as basal).
        let isfBackStart = basalWindowStart   // already min(nominal, earliestDose)
        let isfFwdEnd    = t.addingTimeInterval(8 * 3600)
        var sensitivitySlice = sliceSensitivity(
            srcSens,
            from: isfBackStart,
            to: isfFwdEnd
        )

        if sensitivitySlice.isEmpty {
            // No ISF data at all in range — use any available value
            let fallback = srcSens.last?.value
                ?? LoopQuantity(unit: .milligramsPerDeciliterPerInternationalUnit, doubleValue: 50)
            sensitivitySlice = [AbsoluteScheduleValue(
                startDate: isfBackStart,
                endDate: isfFwdEnd,
                value: fallback
            )]
        } else {
            // Extend first entry backward if it doesn't reach isfBackStart
            if sensitivitySlice[0].startDate > isfBackStart {
                sensitivitySlice[0] = AbsoluteScheduleValue(
                    startDate: isfBackStart,
                    endDate: sensitivitySlice[0].endDate,
                    value: sensitivitySlice[0].value
                )
            }
            // Extend last entry forward if it doesn't reach t+8h
            let lastIdx = sensitivitySlice.count - 1
            if sensitivitySlice[lastIdx].endDate < isfFwdEnd {
                sensitivitySlice[lastIdx] = AbsoluteScheduleValue(
                    startDate: sensitivitySlice[lastIdx].startDate,
                    endDate: isfFwdEnd,
                    value: sensitivitySlice[lastIdx].value
                )
            }
        }

        // Apply decision-time-gated overrides to the ISF slice (ISF ÷ f).
        if applyOv { sensitivitySlice = TemporaryOverrides.applyISF(sensitivitySlice, gatedRateWindows) }

        // Apply ISF multiplier (no-op when multiplier == 1.0)
        sensitivitySlice = applyISFMultiplier(sensitivitySlice, from: isfBackStart, to: isfFwdEnd)

        // Apply basal rate multiplier (no-op when multiplier == 1.0)
        basalSlice = applyBasalMultiplier(basalSlice)

        // ── Carb Ratio ───────────────────────────────────────────────────────────
        // Must cover ALL carb entry startDates: [t-8h, t+6h]
        let crBack = carbWindowStart    // = t - 8h
        let crFwd  = carbWindowEnd      // = t + 6h
        var carbRatioSlice = sliceSchedule(
            srcCR,
            from: crBack,
            to: crFwd
        )
        if carbRatioSlice.isEmpty {
            let fallback = srcCR.last?.value ?? 10.0
            carbRatioSlice = [AbsoluteScheduleValue(startDate: crBack, endDate: crFwd, value: fallback)]
        } else {
            if carbRatioSlice[0].startDate > crBack {
                carbRatioSlice[0] = AbsoluteScheduleValue(startDate: crBack, endDate: carbRatioSlice[0].endDate, value: carbRatioSlice[0].value)
            }
            let li2 = carbRatioSlice.count - 1
            if carbRatioSlice[li2].endDate < crFwd {
                carbRatioSlice[li2] = AbsoluteScheduleValue(startDate: carbRatioSlice[li2].startDate, endDate: crFwd, value: carbRatioSlice[li2].value)
            }
        }
        // Apply decision-time-gated overrides to the carb-ratio slice (CR ÷ f).
        if applyOv { carbRatioSlice = TemporaryOverrides.applyDoubles(carbRatioSlice, gatedRateWindows, divide: true) }

        // Apply carb ratio multiplier (no-op when multiplier == 1.0)
        carbRatioSlice = applyCarbRatioMultiplier(carbRatioSlice)

        // ── Target ───────────────────────────────────────────────────────────────
        // Start the target slice at the prediction's first point (the decision CGM,
        // which can be a little before t when the decision is triggered after the CGM),
        // NOT at t — the dose-correction is anchored there and `insulinCorrection`
        // force-unwraps `correctionRange.closestPrior(to: predictionPoint)`, so every
        // considered point (incl. the now-point) must be covered or it crashes.
        let targetStart = min(t, glucoseSlice.last?.startDate ?? t)
        let targetEnd = t.addingTimeInterval(6 * 3600)
        var targetSlice = sliceTarget(srcTgt, from: targetStart, to: targetEnd)
        // Cover the whole window, as the carb-ratio slice does: a dataset's target timeline can
        // start after the first decision (Tidepool keeps settings from the first pumpSettings
        // record on, while Loop dosed before it) or end before the last. Extend the nearest
        // known range rather than leave a gap; `insulinCorrection` traps on an uncovered point.
        if targetSlice.isEmpty, let near = srcTgt.last(where: { $0.startDate <= targetStart }) ?? srcTgt.first {
            targetSlice = [AbsoluteScheduleValue(startDate: targetStart, endDate: targetEnd, value: near.value)]
        } else if !targetSlice.isEmpty {
            if targetSlice[0].startDate > targetStart {
                targetSlice[0] = AbsoluteScheduleValue(startDate: targetStart, endDate: targetSlice[0].endDate, value: targetSlice[0].value)
            }
            let lt = targetSlice.count - 1
            if targetSlice[lt].endDate < targetEnd {
                targetSlice[lt] = AbsoluteScheduleValue(startDate: targetSlice[lt].startDate, endDate: targetEnd, value: targetSlice[lt].value)
            }
        }
        // Apply decision-time-gated overrides to the target slice (range ← override).
        if applyOv { targetSlice = TemporaryOverrides.applyTargets(targetSlice, gatedTargetWindows) }

        return PredictionInput(
            glucose: glucoseSlice,
            doses: dosesSlice,
            carbs: carbsSlice,
            basal: basalSlice,
            sensitivity: sensitivitySlice,
            carbRatio: carbRatioSlice,
            target: targetSlice
        )
    }

    // MARK: – Private slicing helpers

    /// Returns schedule entries that overlap `[from, to)` using binary search.
    /// Schedules are contiguous (endDate[i] == startDate[i+1]), so we step back
    /// one from the lower bound to catch entries that start before `from` but
    /// end after it.
    /// Hold the decision-time-active profile's schedule across a future profile edit.
    /// Keeps every segment starting before `editClamp` (the active profile + its known
    /// daily transitions + all past/lookback segments) and extends the last such segment
    /// to the distant future, so forecast times after the edit use the active-at-edit
    /// value rather than the future-edited profile. `editClamp == nil` ⇒ unchanged.
    private func holdPastEdit<V>(_ s: [AbsoluteScheduleValue<V>], _ editClamp: Date?) -> [AbsoluteScheduleValue<V>] {
        guard let te = editClamp else { return s }
        var out = s.filter { $0.startDate < te }
        guard let last = out.last else { return s }   // nothing before the edit → leave as-is
        out[out.count - 1] = AbsoluteScheduleValue(startDate: last.startDate,
                                                   endDate: Date.distantFuture, value: last.value)
        return out
    }

    private func sliceSchedule(
        _ schedule: [AbsoluteScheduleValue<Double>],
        from: Date,
        to: Date
    ) -> [AbsoluteScheduleValue<Double>] {
        var lo = lowerBound(schedule, by: from, key: \.startDate)
        if lo > 0 { lo -= 1 }
        let hi = lowerBound(schedule, by: to, key: \.startDate)
        guard lo < hi else { return [] }
        return Array(schedule[lo..<hi]).filter { $0.endDate > from }
    }

    private func sliceSensitivity(
        _ schedule: [AbsoluteScheduleValue<LoopQuantity>],
        from: Date,
        to: Date
    ) -> [AbsoluteScheduleValue<LoopQuantity>] {
        var lo = lowerBound(schedule, by: from, key: \.startDate)
        if lo > 0 { lo -= 1 }
        let hi = lowerBound(schedule, by: to, key: \.startDate)
        guard lo < hi else { return [] }
        return Array(schedule[lo..<hi]).filter { $0.endDate > from }
    }

    private func sliceTarget(
        _ schedule: [AbsoluteScheduleValue<ClosedRange<LoopQuantity>>],
        from: Date,
        to: Date
    ) -> [AbsoluteScheduleValue<ClosedRange<LoopQuantity>>] {
        var lo = lowerBound(schedule, by: from, key: \.startDate)
        if lo > 0 { lo -= 1 }
        let hi = lowerBound(schedule, by: to, key: \.startDate)
        guard lo < hi else { return [] }
        return Array(schedule[lo..<hi]).filter { $0.endDate > from }
    }

    /// Apply `config.sensitivityMultiplier` and (optionally) per-local-hour
    /// multipliers from `config.sensitivityHourlyMultipliers` to a sensitivity
    /// slice. When hourly multipliers are present, each entry is split at
    /// local-hour boundaries (per `config.localTimezone`) so the appropriate
    /// per-hour multiplier applies to each piece.
    /// The hourly split walks every hour of every entry, and a flat profile is ONE entry spanning the
    /// whole dataset (90 days: ~2,000 local hours per call, several calls per step), so on that path
    /// the entries are clipped to the slice's own span first. Values inside the span are unchanged.
    private func applyISFMultiplier(
        _ slice: [AbsoluteScheduleValue<LoopQuantity>], from: Date, to: Date
    ) -> [AbsoluteScheduleValue<LoopQuantity>] {
        let clipped = config.sensitivityHourlyMultipliers == nil ? slice : slice.compactMap { e in
            let s = max(e.startDate, from), t = min(e.endDate, to)
            return s < t ? AbsoluteScheduleValue(startDate: s, endDate: t, value: e.value) : nil
        }
        return EvaluationEngine.applySensitivityScaling(
            clipped,
            globalMultiplier: config.sensitivityMultiplier,
            hourlyMultipliers: config.sensitivityHourlyMultipliers,
            timezone: config.localTimezone
        )
    }

    /// Apply `config.carbRatioMultiplier` to a carb ratio slice.
    /// Multiplier > 1 → larger CR value → less insulin per carb.
    /// Multiplier < 1 → smaller CR value → more insulin per carb.
    private func applyCarbRatioMultiplier(
        _ slice: [AbsoluteScheduleValue<Double>]
    ) -> [AbsoluteScheduleValue<Double>] {
        // CR ÷ h (hourly needs): more needs → smaller carb ratio → more insulin per carb.
        let hourly = config.needsHourlyMultipliers.map { $0.map { 1.0 / $0 } }
        return Self.applyDoubleScaling(slice, globalMultiplier: config.carbRatioMultiplier,
                                       hourlyMultipliers: hourly, timezone: config.localTimezone)
    }

    /// Global + per-local-hour scaling of a Double schedule slice (basal, CR); split at
    /// local-hour boundaries and coalesced, mirroring `applySensitivityScaling`.
    static func applyDoubleScaling(
        _ slice: [AbsoluteScheduleValue<Double>],
        globalMultiplier: Double,
        hourlyMultipliers: [Double]?,
        timezone: TimeZone
    ) -> [AbsoluteScheduleValue<Double>] {
        if globalMultiplier == 1.0 && hourlyMultipliers == nil { return slice }
        guard let hourly = hourlyMultipliers, hourly.count == 24 else {
            return slice.map { AbsoluteScheduleValue(startDate: $0.startDate, endDate: $0.endDate,
                                                     value: $0.value * globalMultiplier) }
        }
        var cal = Calendar(identifier: .gregorian)
        cal.timeZone = timezone
        var out: [AbsoluteScheduleValue<Double>] = []
        let eps = 1e-9
        for entry in slice {
            var t = entry.startDate
            while t < entry.endDate {
                let localHour = cal.component(.hour, from: t)
                let comps = cal.dateComponents([.year, .month, .day, .hour], from: t)
                guard let topOfHour = cal.date(from: comps) else { break }
                let nextHour = cal.date(byAdding: .hour, value: 1, to: topOfHour) ?? entry.endDate
                let chunkEnd = min(nextHour, entry.endDate)
                let scaled = entry.value * globalMultiplier * hourly[localHour]
                if let last = out.last, last.endDate == t, abs(last.value - scaled) < eps {
                    out[out.count - 1] = AbsoluteScheduleValue(startDate: last.startDate, endDate: chunkEnd, value: last.value)
                } else {
                    out.append(AbsoluteScheduleValue(startDate: t, endDate: chunkEnd, value: scaled))
                }
                t = chunkEnd
            }
        }
        return out
    }

    /// Apply `config.basalRateMultiplier` to a basal schedule slice.
    /// Multiplier > 1 → higher basal rate → more background insulin.
    /// Multiplier < 1 → lower basal rate → less background insulin.
    private func applyBasalMultiplier(
        _ slice: [AbsoluteScheduleValue<Double>]
    ) -> [AbsoluteScheduleValue<Double>] {
        // basal × h (hourly needs).
        return Self.applyDoubleScaling(slice, globalMultiplier: config.basalRateMultiplier,
                                       hourlyMultipliers: config.needsHourlyMultipliers,
                                       timezone: config.localTimezone)
    }
}
