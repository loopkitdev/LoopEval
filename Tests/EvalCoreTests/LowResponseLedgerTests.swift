import Foundation
import Testing
@testable import EvalCore

/// The trigger body applies replayed-side mass minus recorded-side mass. `started` is the first term
/// and `removed` the second; until 2026-12-25 only the first was recorded, and it was read as "what
/// the body added" in three analyses while the net at identity is zero (TIDEPOOL-364).
@Suite struct LowResponseLedgerTests {
    static func state() throws -> LowResponseState {
        let json = """
        {"beta":[0,0,0,0,0],"gateBg":400,"refractoryMin":0,"kernel":[0.2],"doses":[1],"seed":1,
         "trigger":{"level":80,"sigma":16,"sizeMgdl":50,"horizonMin":15,"resetAbove":30}}
        """
        return LowResponseState(try JSONDecoder().decode(LowResponseModel.self, from: Data(json.utf8)))
    }
    static let t0 = Date(timeIntervalSince1970: 1_800_000_000)
    static func fall(_ s: LowResponseState, replayed: [Double], recorded: [Double]) {
        for (i, (a, f)) in zip(replayed, recorded).enumerated() {
            s.step(t: t0.addingTimeInterval(Double(i) * 300), bg: a, trend: -1, iobn: 0, night: false, csf: 4,
                   fieldBg: f, fieldTrend: -1)
        }
    }
    static let low: [Double] = [140, 120, 100, 85, 75, 65]

    @Test func identityRecordsBothSidesAndNetsToZero() throws {
        let s = try Self.state()
        Self.fall(s, replayed: Self.low, recorded: Self.low)
        let a = s.started.reduce(0) { $0 + $1.mgdl }, r = s.removed.reduce(0) { $0 + $1.mgdl }
        #expect(a > 10)                      // the replayed side alone is not small at identity
        #expect(abs(a - r) < 1e-9)           // and the recorded side cancels it exactly
        #expect(abs(s.delta(from: Self.t0, to: Self.t0.addingTimeInterval(6 * 3600))) < 1e-9)
    }

    @Test func replayOnlyLowLeavesRecordedSideEmpty() throws {
        let s = try Self.state()
        Self.fall(s, replayed: Self.low, recorded: Self.low.map { _ in 160 })
        #expect(s.started.reduce(0) { $0 + $1.mgdl } > 10)
        #expect(s.removed.isEmpty)
    }

    @Test func recordedOnlyLowIsRemovedNotStarted() throws {
        let s = try Self.state()
        Self.fall(s, replayed: Self.low.map { _ in 160 }, recorded: Self.low)
        #expect(s.started.isEmpty)
        #expect(s.removed.reduce(0) { $0 + $1.mgdl } > 10)
    }
    // keepWhenLower (research, off by default): a replay that stays low after its one treatment must not
    // keep losing the person's recorded treatments. The replay sits at 60 throughout (its approach is
    // used up after the first steps); the record recovers and then makes a fresh approach of its own.
    static func state(keep: Bool) throws -> LowResponseState {
        let json = """
        {"beta":[0,0,0,0,0],"gateBg":400,"refractoryMin":0,"kernel":[0.2],"doses":[1],"seed":1,
         "trigger":{"level":80,"sigma":16,"sizeMgdl":50,"horizonMin":15,"resetAbove":30\(keep ? ",\"keepWhenLower\":true" : "")}}
        """
        return LowResponseState(try JSONDecoder().decode(LowResponseModel.self, from: Data(json.utf8)))
    }
    static let stuck: [Double] = [140, 100, 70, 60, 60, 60, 60, 60, 60, 60, 60, 60]
    static let recordReturns: [Double] = [140, 100, 70, 90, 150, 200, 200, 150, 110, 85, 75, 65]

    @Test func stuckLowReplayLosesRecordedTreatmentsByDefault() throws {
        let s = try Self.state(keep: false)
        Self.fall(s, replayed: Self.stuck, recorded: Self.recordReturns)
        let a = s.started.reduce(0) { $0 + $1.mgdl }, r = s.removed.reduce(0) { $0 + $1.mgdl }
        #expect(r > a + 10)                  // the record's second approach is subtracted from a replay still at 60
    }

    @Test func keepWhenLowerStopsNetSubtractionWhileReplayIsAtOrBelowRecord() throws {
        let s = try Self.state(keep: true)
        Self.fall(s, replayed: Self.stuck, recorded: Self.recordReturns)
        let a = s.started.reduce(0) { $0 + $1.mgdl }, r = s.removed.reduce(0) { $0 + $1.mgdl }
        #expect(a > 10)
        #expect(r <= a + 1e-9)               // never more removed than added while the replay is the lower one
    }

    @Test func keepWhenLowerLeavesIdentityAndAHigherReplayAlone() throws {
        let k = try Self.state(keep: true), d = try Self.state(keep: false)
        Self.fall(k, replayed: Self.low, recorded: Self.low)
        #expect(abs(k.started.reduce(0) { $0 + $1.mgdl } - k.removed.reduce(0) { $0 + $1.mgdl }) < 1e-9)
        // A replay that is NOT low while the record is: the subtraction is the point, and stays.
        let k2 = try Self.state(keep: true)
        Self.fall(k2, replayed: Self.low.map { _ in 160 }, recorded: Self.low)
        Self.fall(d, replayed: Self.low.map { _ in 160 }, recorded: Self.low)
        #expect(abs(k2.removed.reduce(0) { $0 + $1.mgdl } - d.removed.reduce(0) { $0 + $1.mgdl }) < 1e-9)
        #expect(k2.removed.reduce(0) { $0 + $1.mgdl } > 10)
    }
}
