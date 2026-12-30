"""ETL: Tidepool device_data (Databricks) → the 4 EvalCore JSON files for ONE donor.

Writes glucose.json / doses.json / carbs.json / therapy.json in the exact Codable
shapes that LoopEval's JSONFileDataSource reads, so the CF sim runs on Tidepool data
with no further changes (point `simulate --data-dir <out>`).

Tidepool quirks handled:
  • all numbers Mongo-wrapped: {"$numberDouble"/"$numberInt"/"$numberLong": "x"}
  • time = {"$date":{"$numberLong": <epoch ms>}}
  • BG stored in mmol/L  → ×18.0182 → mg/dL
  • bolus subType: 'automated' (Loop SMB) vs 'normal' (manual) → automatic flag
  • basal deliveryType: scheduled / automated(temp) / suspend, rate U/hr, duration ms
  • carbs are `food` records: nutrition.carbohydrate.net (g) + estimatedAbsorptionDuration (s)
  • pumpSettings daily schedules (start = ms-from-midnight) → expanded to absolute timeline

Usage:
    from loopeval_analysis.tidepool.etl import export_donor
    export_donor("<userId>", "2026-02-01", "2026-04-01", "runs/tidepool/DONOR_ID")
"""
import json, os
from datetime import datetime, timezone, timedelta
from loopeval_analysis.tidepool.batch import query   # block-served inside batch(); direct otherwise

MMOL = 18.0182
TBL = "prod.default.device_data"

def _fin(x):
    """x if a finite number, else None (drops NULL→NaN from SQL casts)."""
    try:
        x = float(x)
        return x if x == x and x not in (float("inf"), float("-inf")) else None
    except Exception:
        return None

def _iso(ms):
    return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

def _iso_to_ms(s):
    """ISO8601 string ('…Z' or with offset) → epoch ms, or None."""
    if not s or not isinstance(s, str): return None
    try:
        return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() * 1000)
    except Exception:
        return None

def _num(j):
    """Parse a Mongo-wrapped number (dict, JSON string, or plain) → float, or None."""
    if j is None: return None
    if isinstance(j, (int, float)): return float(j)
    o = None
    if isinstance(j, dict):
        o = j
    elif isinstance(j, str) and j.startswith("{"):
        o = json.loads(j)
    if o is not None:
        for k in ("$numberDouble", "$numberInt", "$numberLong"):
            if k in o: return float(o[k])
        return None
    try: return float(j)
    except Exception: return None

def _all_guard_stretches(dts, second_app_ms, min_ms=None):
    """Runs of consecutive Loop decisions that were all no-dose guards, lasting at least `min_ms` (from the first
    guard to the next decision that wasn't one): Loop dosed nothing there. [(start_ms, end_ms, source)], source
    second_app_control when another app's dropped dose records fall inside, else all_guard."""
    min_ms = ALL_GUARD_MIN_MS if min_ms is None else min_ms
    rows = sorted((int(r["t_ms"]), int(r.get("no_dose_guard", 0) or 0)) for r in dts)
    other = sorted(int(t) for t in second_app_ms)
    import bisect as _b
    out, start, last = [], None, None
    for t, g in rows + [(None, 0)]:
        if g:
            start = t if start is None else start
            last = t
            continue
        if start is not None:
            end = t if t is not None else last + 300000
            if end - start >= min_ms:
                inside = _b.bisect_left(other, end) - _b.bisect_left(other, start)
                out.append((start, end, "tidepool/second_app_control" if inside else "tidepool/all_guard"))
            start = None
    return out

def _ms_bounds(start, end):
    s = int(datetime.strptime(start, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
    e = int(datetime.strptime(end, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
    return s, e

# t_ms expression reused everywhere. Tidepool stores `time` two ways: {"$date":{"$numberLong":"<ms>"}}
# and, on some uploads, {"$date":"2025-09-22T20:30:08Z"}. Reading only the first gave the second a NULL
# time, so it fell outside every window filter (i083: 33 overrides; one crashed _overrides).
_TMS = ("COALESCE(CAST(get_json_object(time,'$.$date.$numberLong') AS BIGINT), "
        "unix_millis(try_to_timestamp(get_json_object(time,'$.$date'))))")

# Public name, because seven scripts under analysis/dist_views/ each had their own
# narrow copy of the FIRST branch only and so inherited the bug this comment
# describes. The trap was written down here, two directories from every consumer,
# which is the wrong place for a trap: it belongs where the next person querying
# `time` will look. Import this; never re-type the expression.
T_MS = _TMS

from .provenance import write_manifest as _write_manifest
from . import cgm_streams as _cgm

# ---------------------------------------------------------------------------
# BUMP THIS whenever an ETL change alters the DATA an export produces (dedup
# rules, decoding, reconstruction, new/changed fields). It is the staleness
# gate: `provenance.scan()` marks every export written at a lower version as
# STALE so it can be re-exported or deleted instead of silently re-analysed.
# Cosmetic edits (comments, prints, refactors) must NOT bump it.
#
#   1  pre-2026-08-12 baseline
#   2  basal dedup keeps the LATEST version of an id (92fafda) — earlier exports
#      carry 21-88 h of phantom basal [[stale-preFix-cohort-exports]]
#   3  disruptions.csv gains `pump_error` rows from dosingDecision.errors — cycles
#      Loop decided but the pump never received (bddp11: 220 cycles / 72.5 U in two
#      weeks). Earlier exports let the sim deliver through a disconnected pump.
#   4  new stale_cgm.csv: decisions Loop anchored on a stale sample
#      (bgForecast[0] vs the export's latest sample) — comparability exclusions
#      for verification, NOT delivery clamps.
#   5  post-dating guarded: >2% stale-detection rate = multi-source/1-min CGM
#      (bddp03 post-dated 12,358 samples at v4 — a wholesale input rewrite on a
#      heuristic validated only for clean 5-min streams); such donors keep
#      stale_cgm.csv but post-date nothing.
#   6  overrides: mid-flight slider edits expand to per-version sub-windows
#      (distinct ids under one enactment, activation = createdTime). bddp09's
#      24.5h window replayed the 02:04 slider position (×0.9) back into 21:58;
#      reality was ×1.04 → none → ×0.9.
#   7  carb visibility pairs FORWARD-only to the bolus that SAVED the entry
#      (bddp03: nearest-bolus pairing made a 70g meal visible 85 s before the
#      field's own carb-free forecast proves the store held it).
#   8  new decision_times.csv: every reason='loop' decision instant + recorded
#      recommendation — field-cadence stepping and no-rec cycle flags become
#      dataset properties instead of per-analysis Databricks queries.
#   9  carb visibility = payload.addedDate (Loop's recorded store-save instant),
#      proven exact on bddp03; bolus-pairing demoted to fallback for records
#      without addedDate. v7/v8 forward-pairing could defer a standalone entry
#      to an unrelated later bolus (bddp03 05-21: 7 min late, missed a 3.7 U rec).
#  10  exclude soft-deleted records (_active='false' + archivedTime): user-deleted
#      carbs/boluses stayed in every export (bddp03: 9 carbs incl. the 2.75 U
#      residual's phantom 80 g; bddp04: 7 deleted boluses = phantom insulin).
#  11  basal dedup prefers the NATIVE Loop row over its HealthKit mirror — mirror
#      `rate` is unreliable (0.00 for a real 0.15 temp; delivered-average vs
#      programmed). bddp11: 5,346 conflicting-rate groups, up to 1.25 U/hr.
#  12  pod-reported suspends carry receivedDate=createdTime (prompt-upload
#      evidence only) — a decision must not see a suspension Loop hadn't
#      learned yet (bddp11 07-04 00:15: +15.8 mg/dL from an unknown suspend
#      projected 30 min forward).
#  13  decision_times.csv gains `no_dose_guard`: loop cycles Loop ran but bailed
#      before the dosing path (errors pumpDataTooOld/glucoseTooOld, no forecast,
#      no rec stored). The replay skips those cycles — the guard's trigger
#      (pump-comms freshness) is exogenous, but Loop's error record marks the
#      exact cycles (bddp11: 107+18 over 2 mo; 07-04 00:55-01:00 read as 1.0-U
#      "mismatches" until this).
#  14  therapy maxBolus/maxBasalRate from deployed pumpSettings (bolus.amountMaximum /
#      basal.rateMaximum) instead of hard-coded 12.0/8.0 — the guess saturated replay
#      recs on big-correction cycles (bddp04: deployed 30/10.8; field rec 15.25 U vs
#      ours clamped at 12×AF=4.8).
#  15  decision_times.csv gains `mode` (bolus|temp): per-cycle AutomaticDosingStrategy
#      detected from INCREASE evidence only (rec_bolus>0 = bolus; rec_rate above
#      override-scaled scheduled = temp; decreases look identical in both modes,
#      forward-filled). Mixed-strategy donors (bddp03/04/05/06/08/10) switch
#      mid-window; a fixed-strategy replay fabricates auto-boluses against temps.
#  16  carb dosingVisibleDate from evidence MERGED across duplicates: payload.addedDate
#      (any dup) wins outright; createdTime is only the late-upload fallback gate. A
#      late-uploaded HealthKit mirror seen first let its createdTime pose as the save
#      instant (bddp02 05-21: carb hidden 65 min; replay suspended into a meal the
#      field temped 5.65 U/hr for). Mirror-preference family, carb edition.
#  17  basal doses carry basalType (Tidepool deliveryType: temp|scheduled|suspend) so
#      the temp-strategy continuation logic only treats COMMANDED temps as running
#      (post-cancel scheduled resumption misread as a running temp -> spurious
#      "cancel" actions on temp-mode donors).
#  19  schedules expanded against the PREVAILING timezone timeline (per-decision
#      `timezone` change-points) instead of the settings-era row's tz. A traveler's
#      era row keeps the trip tz (bddp04: Alaska-uploaded era mis-anchored 3
#      post-trip Denver days by 2 h — scheduled-basal reference wrong at every
#      hour, +1 U/hr phantom netting, +2 U IOB, suspend-vs-lowtemp inversions).
#  18  missing-end overrides reconstructed from the scheduled-stub ratio timeline:
#      Loop normally uploads an end-version (same syncIdentifier, realized duration
#      in SECONDS) when an override ends; when that upload is missing, the old
#      fallback used the start-row's modifiedTime — the UPLOAD instant — as the end
#      (bddp10 'partay' ×0.5: ended 03:46 in replay, ran to ~15:19 on the pump;
#      +1 U IOB gap, RC echo, 2-3 U phantom recs). stub_rate/base_schedule = the
#      active factor per instant, cross-checked against the recorded factor.
#  20  glucose split into physical sensors (cgm_streams): where two CGMs report at once the one Loop
#      anchored on is kept — the minute-dedup of the union interleaved them into a sawtooth (pilot
#      i171: 26% of its record, two sensors ~40 mg/dL apart). New cgm_quality.csv: two-sensor hours,
#      unresolved interleaving, clipped and flat runs, smoothed days.
#  21  disruptions.csv gains `manual_temp` rows: temp basals the USER set on the pump (Tidepool
#      deliveryType 'temp', native row), during which Loop enacts nothing. They take precedence
#      over overlapping suspend/offline/pump_error windows. The replay delivers the field's
#      recorded basal there (i040: 197 h, where it kept dosing through the user's pauses).
#  22  second-app dose records (Trio, twiist; the app that recorded the dosing decisions is the
#      controller): another app's bolus matching a controller bolus within +-2 min at the same
#      units is dropped (i156: 86.5% of Trio's boluses), and so is its basal on controller-basal
#      days. Days with unmatched second-app boluses go to the new dose_doubt.csv.
#      Also: a status `suspended` with no `resumed` now ends at the first delivery after it,
#      not at the window end (i156: one unpaired manual suspend held a 4-month disruption).
#  23  therapy.json gains maxBasalRateTimeline / maxBolusTimeline / suspendThresholdTimeline:
#      dated limits from the pumpSettings history. The scalars kept only the last value, so
#      i017 (max basal 3.0 from 07-16 to 10-05, exported 2.0) was capped 1 U/h short.
#  24  `time` stored as an ISO string ({"$date":"...Z"}) is now read (it was NULL and dropped by
#      every window filter); override rows with no time at all are skipped instead of crashing.
#  25  carb_revisions.json: the versions of each EDITED carb as the deployed Loop held them. The
#      food records keep only the final version, visible from its last save (i003 09-10: 25 g held
#      by Loop from 11:04, edited to 20 g at 11:26; the export showed no carbs until 11:26). Loop's
#      bolus-screen dosingDecisions record every save (`food`, and `originalFood` = the version it
#      replaced); chained, they give each version's grams, meal time and save instant. The replay
#      splices them in (--carb-revisions-json, loaded from --data-dir); carbs.json is unchanged.
#      The food record can also keep an EARLIER version than Loop's last save (i003 07-20: 15 g
#      exported, 25 g saved at 17:03); the chain then supplies the later grams.
#  26  an EDITED override's versions each span the whole override (revisionKey + visibleFrom).
#      Loop keeps the original start date on an edit and deletes the previous version from
#      its override history (LoopKit TemporaryScheduleOverrideHistory.record), so from the
#      edit on, the new factor also re-scales the override's PAST: the net-basal reference
#      and the dose-time ISF of insulin already given. v18-v25 applied each version only from
#      its save. IOB vs Loop's, from the last edit to 4 h past the override: i187 median
#      0.160 -> 0.143 U; i124 better on 8 overrides, worse on 1.
#  27  edits uploaded in ONE batch (every version stamped with the same createdTime, so their
#      order and timing were lost and one arbitrary version covered the override) are timed
#      from the pump's scheduled-basal rates: rate / base schedule = the factor it ran, and each
#      change inside the override is an edit (i003 10-03: 1.5 -> 1.6 at ~18:12 -> unscaled at
#      ~20:22, where Loop's recorded IOB jumps +0.38 U with no dose; the export had held 1.6 all
#      evening). i003: auto-bolus recs on field inputs 33.4 -> 24.0 U (field 20.7); closed-loop
#      t<54 4.33 -> 0.74% (field 0.20), TIR 88.6 -> 91.4 (field 94.2).
#  28  pump-history re-imports: a bolus stamped on a whole second (pump clock) with a native
#      millisecond-stamped bolus of the same units within +-60 s is a copy Loop uploaded after
#      re-reading Medtronic pump history (raw pump-event syncIdentifier, uploaded hours later,
#      as a MANUAL bolus); Loop's IOB never counted it. Dropped.
#  29  decision_times.csv gains `bolus_in_progress`: loop cycles that ran while a bolus request
#      was in flight (dosingDecision warning bolusInProgress). Loop forecasts but recommends
#      nothing there (LoopDataManager `guard lastRequestedBolus == nil`); it is the cycle a
#      bolus-screen carb save triggers, milliseconds before the user's bolus. The replay saw the
#      carbs, not yet the bolus, and auto-dosed for the meal on top of it (i044 09-30: +1.4 U
#      before a 3.5 U bolus, replay down to 38 mg/dL vs field ~100). The replay skips them.
#  30  manual boluses Loop delivered and counted (its IOB rose by the requested amount) that never
#      reached Tidepool as a bolus record are restored from the bolus screen's requestedBolus
#      (see _unrecorded_boluses). Pilot pool: ~10 cases; i001 09-07 23:43 5.4 U, whose absence drove
#      a 3 h replay low to 20 mg/dL (field >= 69).
#  31  schedules run on the PUMP's clock: a per-day shift (+-1 h) inferred from the pump's own
#      scheduled-basal records moves basal/ISF/CR/target where the pump's time zone differs from
#      the phone's (a pod paired in winter time; therapy.json `scheduleShifts`). i008 decision-time
#      replay bolus exact 88.5 -> 92.1%, worst 2.35 -> 0.65 U. 22 of 207 donors shift somewhere in
#      06-01..10-07 (manifest `schedule_shift_days`); long-running: i008 i071 i076 i078 i122 i147 i165.
#  32  glucose.json `receivedDate` on CGM readings Loop did not upload itself, taken while it was not
#      running (no loop cycle in the 6.5 min before) and received by Tidepool later: the replay sees
#      them from Tidepool's createdTime, not their timestamp (i008 09-24 04:23 after a loop gap:
#      forecast +95 mg/dL RC with them, matches Loop to 0.6 mg/dL without). Donors with no
#      Loop-uploaded readings (glucose from Health) are unchanged. Manifest `cgm_late_received`.
#      no_dose_guard also on missingDataError(glucose): Loop had no reading (i008 09-17).
#  33  CGM as Loop held it, for donors whose Loop uploads its own CGM (_loop_view): Loop's own copy of each
#      reading (another app's twin of it dropped: v32 kept the late Dexcom/G7 copy, post-dating readings Loop
#      had, or kept both as two live streams); a reading only another app had carries provenanceIdentifier
#      "other" (a second source turns Loop's momentum off) and is visible from the first cycle whose forecast
#      starts at it; Loop's own backfill after a gap is visible from the first cycle after its upload; "Loop
#      running" counts guard cycles. Pilot beds (6 x 3 d) >5 mg/dL forecast cycles: i001 12.4 -> 7.9 %,
#      i058 8.2 -> 3.6, i065 10.8 -> 5.8. Edited carbs: the record is the chain's final version only if grams
#      AND absorption match (an absorption-only edit left it on the original; 565 chains; i009 p99 forecast
#      error 94.6 -> 18.7 mg/dL). Boluses carry the pump's delivery time as endDate (payload.duration).
#      therapy.json `scheduleTimeZoneIdentifier` (the phone's zone; oref replays run their clock in it).
#  34  therapy.json `timeZoneTimeline` [{start, identifier}]: every zone change Loop recorded in the window, from
#      the per-decision `timezone` (_tz_timeline). scheduleTimeZoneIdentifier is the zone in force longest,
#      wrong for a traveler's other stints; local clock-hour analyses read the timeline. Inferred zones put
#      about half the broad-bed donors 1-2 h off (eda lesson 58). Replays don't read it: no replay number moves.
#  35  therapy.json `utcOffsetTimeline` [{start, offsetMinutes}] + `utcOffsetSource`: each UTC day's dominant
#      Tidepool `timezoneOffset`, from the CGM rows when they carry it (twiist; Loop's CGM rows don't), else from
#      Loop's dosingDecision rows. For local clock hours where Loop recorded no zone (87 of the rep 159: twiist
#      and some Omnipod). timeZoneTimeline stays the first choice. Replays don't read it: no replay number moves.
#  36  Per-dose insulin curve as Loop picks it. A LoopKit dose with no insulinType, or a rapid brand (NovoLog,
#      Humalog, Apidra), takes Loop's DEFAULT rapid model: Rapid-Acting Adult unless pumpSettings
#      insulinModel.modelType says rapidChild. (1) Suspends carry no insulinFormulation, so Loop computes their
#      negative IOB on the default curve, not the donor's Fiasp/Lyumjev curve (area 2.19 h vs 1.81 h): i058's
#      recorded IOB levels off 1.2x deeper through 3-8 h pod-change suspends and stays 0.45 U below the export's
#      into the next bolus; pod-day p90 |recorded - Loop construction| 0.29-0.45 -> 0.02-0.05 U. (2) Each bolus
#      and basal record takes its own record's brand: i047's pen dose logged as NovoLog inside a Lyumjev pod change
#      (p95 0.21 -> 0.08 U); donors who fill pods with another insulin for days (i191 NovoLog from 09-2026, i099,
#      i155, i156). Records with no brand keep the donor's type (making them adult fits worse). Rapid-brand
#      donors whose setting is rapidChild now replay on the child curve.
#  37  disruptions.csv gains `no_loop_dosing` rows: stretches of at least 3 h in which every Loop decision was a
#      no-dose guard (pumpDataTooOld / glucoseTooOld), so Loop dosed nothing while insulin was still delivered.
#      Source `tidepool/second_app_control` when another app's dose records (dropped as copies or kept) fall
#      inside, i.e. a second app was controlling (e231 on Trio from 2026-08); else `tidepool/all_guard` (a
#      controller that uploads no decisions, x443 from 2026-06). The replay delivers the field's record there
#      and scorers leave it out. Manifest: no_loop_dosing_stretches / _hours, second_app_control_hours (TIDEPOOL-225).
#  38  pumpSettings snapshots with a zero or empty ISF / carb ratio are skipped (a settings upload caught mid-edit;
#      twiist p32 2026-11-06 carried a 55-s ISF-0 era). The previous era carries on (TIDEPOOL-227).
#  39  twiist (origin com.dekaresearch.twiist), two input fixes (TIDEPOOL-227):
#      (a) each EDIT of a meal is its own food record sharing the meal's origin id: one entry per id (its last
#      version), the versions as a carb_revisions chain, each visible from its own save. Kept separately, an edited
#      meal counted once per version (g14: COB +13 g over twiist's own, +19 g within 4 h of an edited meal).
#  39  (b) twiist override durations are milliseconds (Loop's are seconds): divided by 1000 for origin
#      com.dekaresearch.twiist. Read as seconds, each 1-h pre-meal / workout override ran until superseded, so a
#      lowered target covered most of the month (p43: 984 h of target 82 in 720 h) and replay over-dosed ~2x (TIDEPOOL-227).
#  40  overrides as Loop held them before they ended (TIDEPOOL leak, algo D1 premise §4): every window was
#      definite at its REALIZED end, so the forecast reverted ISF/basal/CR at an end Loop could not see for an
#      indefinite preset or an early cancel. Now `indefinite` is set when the first upload had no duration, and an
#      override that ended before its set duration carries `plannedEnd` (expectedDuration on the end-version, else the
#      first upload's duration). The engine extends an active indefinite override across the horizon and an active
#      early-ended one to plannedEnd; from the realized end on, the window is [start, end] as before.
#  41  decision_times.csv collapses TWO-PHASE WRITES: one Loop cycle recorded twice a fraction of a second
#      apart, the first row without a recommendation and the second with it. The replay steps at every
#      recorded decision time, and the scored grid is one row per decision cycle, so both rows ran as cycles
#      and the period was weighted twice -- up to 48% more samples than the window has five-minute slots on
#      the worst donors. Pairs within 1 s are merged, keeping the later instant and any non-null field from
#      either row. Episodic, not a donor or era property: 46 of 1,275 donor files above 1%, and 36 donors
#      read more than twice as high inside a scored window as over their whole record, so screen in-window
#      (TIDEPOOL-317).
#  42  override windows are SUPERSEDED: two windows of DIFFERENT enactments overlapping is a state
#      deployed Loop cannot be in (enacting an override ends the one running), and reached the file
#      because _extend_missing_override_ends reconstructs an end that can pass the cap _overrides
#      applied. 32 of 1,410 donors using overrides carried one, all at depth 2 (TIDEPOOL-334).
#      Versions of ONE override still overlap by design and are untouched. The manifest also carries
#      per-file content hashes now, so a MODIFIED export cannot pass as the one the ETL wrote.

#  43  cgm_quality.csv gains `sensor_run` rows: one per contiguous run of the KEPT stream's physical
#      sensor, named `type#index` (Dexcom#1, Dexcom#2, ...) with its start, end and reading count.
#      ADDITIVE -- no existing row, column or field changes, and consumers that filter cgm_quality by
#      `kind` are unaffected; one that counts its rows is not. Emitted for EVERY donor, so a
#      single-sensor donor now has a device record at all: 336 of 478 in the 2026-12 pool had none
#      anywhere in their export, because the family was written only on conflict and quality events.
#      Dates a sensor change WITHIN one family, which no exportable field could before -- two
#      successive G7s are both `Dexcom_G7`, and the per-sensor label that distinguishes them carries a
#      serial and still never leaves the process (eda's h08: 20 successive labels over 189 days, 9.4
#      days each against the G7's 10-day session). Successive labels are not a conflict, so a swap
#      arrives as two runs rather than a two_sensors hour. Tests: analysis/tests/test_cgm_streams.py,
#      including controls that concurrent sensors still conflict and a HealthKit mirror is not a swap.
#      READ BEFORE COUNTING: the index names a PHYSICAL SENSOR, not a period, so a record that leaves
#      a sensor and returns to it reuses its index (Dexcom#1, HealthKit#1, Dexcom#1 when another app
#      covers a gap). Distinct names is therefore a sensor count and row count is a period count, and
#      they are different numbers.

#  44  (a) disruptions.csv gains `loop_offline` rows with source `tidepool/window_edge`: window start to the first
#      record of a running system and its last record to window end, when longer than 20 min. A record is a Loop
#      decision or a dose row. Before, only gaps between two decisions were rows, so CGM days before a person
#      started or after they stopped were replayed and scored with nothing behind them (broad bed, v35 pools: 24
#      donors, 447 CGM days; TIDEPOOL-386). Dose rows count so that days with automatic dosing and no uploaded
#      decisions (69 donors, 1,353 days) stay unmasked. Manifest: loop_offline_edge_hours.
#      (b) therapy.json gains `insulinTypeSource` (brand | default | forced) and `insulinBrand`: whether
#      `insulinType` was read from a known insulinFormulation brand, fell back to the rapid default because no brand
#      was recorded, or was passed in by the caller. ADDITIVE. Until now only the export log said which, and a
#      defaulted rapidActingAdult could not be told from a recorded one (rep_v33: 87 of 138) (TIDEPOOL-380).
#  45  an override with NO end record is ended from the pump's scheduled rate (_shorten_open_override_ends). Such an
#      override ran to the next enactment, or to the end of the export when there was none; the scheduled-rate pass
#      only ever moved an end LATER. h22 (rep_v33): indefinite x0.75, target 130-150, enacted 09-23 04:06Z, exported
#      as running nine days to the export's end; Loop's recorded recommendations put its end on 09-24 between 12:00Z
#      and 15:00Z (match 0.91-1.00 with it before, 0.97-1.00 without it after) and the first scheduled-basal record
#      back at the schedule is 09-24 12:37Z. 308 scored hours were replayed at 0.75 of the person's needs. Applies
#      only where the factor is 0.15 or more from 1 and the pump's readings are known to follow overrides; of 155
#      rep_v33 people one has such an override inside a replay window. Tests: analysis/tests/test_open_override_end.py.
#  46  a CGM reading stamped up to 60 s AFTER the loop cycle it triggered is restamped to 1 s before that cycle
#      (_restamp_clock_ahead). A sensor whose clock runs ahead of the phone's stamps its reading a few seconds after
#      the decision the reading caused; the replay shows a decision only readings stamped at or before it, so it
#      handed Loop the previous reading, 5 minutes old. Applied only where Loop's recorded forecast start
#      (bgForecast[0]) equals, within 2 mg/dL, the reading stamped just after the decision and is nearer to it than
#      to the latest reading at or before the decision. rep_v33: 5 of 70 Loop people above 1.5 % of decisions (h08 27 %, bddp05 13 %,
#      d12 12 %, d06 7 %, bddp03 3 %); h08 recommendation match 0.695 -> 0.786 (TIDEPOOL-402). Because these cycles
#      no longer count as stale, a person can drop under the 2 % stale-rate guard and have the remaining stale
#      readings post-dated where before none were. Tests: analysis/tests/test_restamp_clock_ahead.py.
DATA_VERSION = 46
TWIIST_ORIGIN = "com.dekaresearch.twiist"
ALL_GUARD_MIN_MS = 3 * 3600000


def _dedup(cols, where, typ, order="_id"):
    """One row per Tidepool logical `id` (the table has exact-duplicate rows AND
    edit-versions sharing an id; without this everything is 2-3× over-counted).
    `cols` are inner expressions ("EXPR AS alias" or a plain column); the outer
    query selects only the aliases. `order` picks WHICH version of an id survives
    (ROW_NUMBER rn=1) — default `_id` (earliest). For BASAL pass `_id DESC`: a temp
    basal is uploaded as an interim `dur=0` record FIRST and the authoritative
    completed segment (e.g. a `dur=20m` suspend) LATER, both sharing the id; keeping
    the earliest grabs the interim `dur=0`, which the clip then drops (en<=st),
    leaving a GAP that `annotated(fillBasalGaps:true)` backfills with SCHEDULED basal
    — crediting phantom insulin during suspends the pump delivered 0. Keep the LATEST
    (final) version instead. [[phantom-basal-dropped-suspends]]"""
    inner = ", ".join(cols)
    aliases = [c.split(" AS ")[-1].strip() if " AS " in c else c.strip() for c in cols]
    outer = ", ".join(aliases)
    return (f"SELECT {outer} FROM (SELECT {inner}, ROW_NUMBER() OVER (PARTITION BY id ORDER BY {order}) rn "
            f"FROM {TBL} WHERE {where} AND type='{typ}') WHERE rn=1 ORDER BY t_ms")

# brand (insulinFormulation.simple.brand) → EvalCore ExponentialInsulinModelPreset
_BRAND_MAP = {
    "fiasp": "fiasp", "lyumjev": "lyumjev", "afrezza": "afrezza",
    "novolog": "rapidActingAdult", "novorapid": "rapidActingAdult",
    "humalog": "rapidActingAdult", "admelog": "rapidActingAdult",
    "apidra": "rapidActingAdult",
}

_ULTRA = {"fiasp", "lyumjev", "afrezza"}


def _default_rapid_model(user, e_ms):
    """Loop's default rapid-acting model (PresetInsulinModelProvider.defaultRapidActingModel): the curve for a
    dose with no insulinType or a rapid brand. pumpSettings insulinModel.modelType, latest up to window end;
    Rapid-Acting Adult when the record carries none (most donors)."""
    # No LIMIT: a plain row query batches across a block (batch.py); the latest row is taken here.
    df = query(f"SELECT {_TMS} AS t_ms, get_json_object(CAST(insulinModel AS STRING),'$.modelType') AS mt FROM {TBL} "
               f"WHERE _userId='{user}' AND type='pumpSettings' AND insulinModel IS NOT NULL AND {_TMS} <= {e_ms} "
               f"ORDER BY t_ms")
    df = df.dropna(subset=["mt"]) if not df.empty else df
    mt = str(df.iloc[-1]["mt"]) if not df.empty else ""
    return "rapidActingChild" if mt == "rapidChild" else "rapidActingAdult"


def _dose_type(brand, donor_type, default_rapid):
    """A record's own brand when it has one (rapid brands -> Loop's default rapid model), else the donor's type."""
    if not brand:
        return donor_type
    m = _BRAND_MAP.get(str(brand).strip().lower())
    if m is None:
        return donor_type
    return default_rapid if m == "rapidActingAdult" else m


def _insulin_type_from_data(user, s_ms, e_ms, default="rapidActingAdult"):
    """Read the actual insulin brand from insulinFormulation on bolus/basal records
    (Tidepool: {"simple":{"actingType":"rapid","brand":"Fiasp"}}) → EvalCore preset.
    Returns (preset, brand_str). Falls back to `default` if absent/unknown."""
    q = (f"SELECT get_json_object(insulinFormulation,'$.simple.brand') AS brand, count(*) n "
         f"FROM {TBL} WHERE _userId='{user}' AND {_TMS} BETWEEN {s_ms} AND {e_ms} "
         f"AND insulinFormulation IS NOT NULL GROUP BY brand ORDER BY n DESC LIMIT 1")
    df = query(q)
    if df.empty or not df.iloc[0]["brand"]:
        return default, None
    brand = str(df.iloc[0]["brand"])
    return _BRAND_MAP.get(brand.strip().lower(), default), brand

def _overrides(user, s_ms, e_ms, e_win_ms):
    """Fetch temporary-override usage (deviceEvent/pumpSettingsOverride) and build
    absolute-time intervals with the effective scale factors + target.

    An enactment is a group of rows sharing one `time`; WITHIN it there are two kinds of
    versioning, and conflating them mis-replays hours of therapy:

    • SAME `id`, several rows — Tidepool edit-versions of one state (e.g. the finite
      `duration` stamped when the override ends). Resolve by LATEST modifiedTime — the
      early-cancel fix (a 2.6h "hypo" override otherwise runs its 4h scheduled length,
      ISF held ×3.33 for 84 extra minutes → spurious severe lows).

    • DIFFERENT `id`s — MID-FLIGHT EDITS: the user moved the needs slider while the
      override ran, and each slider position is its own record whose `createdTime` is
      when it took effect. bddp09 2026-06-05 21:58 (the case that exposed this): enacted
      ×1.04, edited to no-factors at 23:34, to ×0.90 at 06-06 02:04, ended 22:32.
      Collapsing to the final version replayed ×0.90 across all 24.5h — the under-dose
      cluster at 23:28-23:48 ran under ×1.04 in reality (confirmed by the pod's scheduled
      basal: 1.04 until ~23:23, 1.00 after). Emit ONE SUB-WINDOW PER VERSION:
      [activation, next version's activation), first from the enactment instant.
      `createdTime` is server ingestion, so activation can lag the true edit by an
      upload batch — bddp09's boundaries land within minutes of the pod-basal evidence.

    Enactment END: last version's finite duration (start+dur), else its modifiedTime
    (indefinite turned off), else the next enactment; always cut by supersession.
    Returns sorted (start_ms, end_ms, {isf_sf, basal_sf, cr_sf, tgt_low, tgt_high,
    preset})."""
    q = (f"SELECT {_TMS} AS t_ms, "
         f"CAST(get_json_object(duration,'$.$numberInt') AS BIGINT) AS dur_s, "
         f"CAST(get_json_object(expectedDuration,'$.$numberInt') AS BIGINT) AS exp_s, "
         f"overridePreset AS preset, "
         f"get_json_object(insulinSensitivityScaleFactor,'$.$numberDouble') AS isf_sf, "
         f"get_json_object(basalRateScaleFactor,'$.$numberDouble') AS basal_sf, "
         f"get_json_object(carbRatioScaleFactor,'$.$numberDouble') AS cr_sf, "
         f"get_json_object(bgTarget,'$.low.$numberDouble') AS tgt_low, "
         f"get_json_object(bgTarget,'$.high.$numberDouble') AS tgt_high, "
         f"CAST(get_json_object(modifiedTime,'$.$date.$numberLong') AS BIGINT) AS mod_ms, "
         f"CAST(get_json_object(createdTime,'$.$date.$numberLong') AS BIGINT) AS crt_ms, id, "
         f"get_json_object(CAST(origin AS STRING),'$.name') AS app "
         # NO id-dedup: Tidepool stores an override as EDIT-VERSIONS sharing one id — it's
         # first uploaded INDEFINITE (duration null), then EDITED with the resolved finite
         # duration when it ends. Keeping rn=1 (oldest _id) drops the finite end → the
         # override looks indefinite and over-extends. Fetch all versions; the per-timestamp
         # collapse below keeps the finite (resolved) one.
         f"FROM {TBL} WHERE _userId='{user}' AND type='deviceEvent' AND subType='pumpSettingsOverride'")
    df = query(q)
    if df.empty:
        return []
    # A row with no `time` can't be placed (i083: such a row crashed the export); skip it.
    no_time = int(df["t_ms"].isna().sum())
    if no_time:
        print(f"{user}: skipping {no_time} override row(s) with no time")
        df = df[df["t_ms"].notna()]
    # Group rows: enactment (t//1000, preset) -> logical record (id) -> versions.
    enact = {}
    for r in df.itertuples():
        t = int(r.t_ms); key = (t // 1000, r.preset)
        _m = _fin(r.mod_ms); _c = _fin(r.crt_ms)
        # twiist uploads the duration in MILLISECONDS (a 1-h pre-meal override is 3600000), Loop in seconds:
        # read as seconds, every twiist override ran ~42 days, i.e. until superseded (v39).
        _d = _fin(r.dur_s); _x = _fin(getattr(r, "exp_s", None))
        if getattr(r, "app", None) == TWIIST_ORIGIN:
            _d = _d / 1000.0 if _d is not None else None
            _x = _x / 1000.0 if _x is not None else None
        ver = dict(t=t, dur=_d, exp=_x,
                   mod=int(_m) if _m is not None else None,
                   crt=int(_c) if _c is not None else None,
                   preset=r.preset,
                   isf=_fin(r.isf_sf) or 1.0, basal=_fin(r.basal_sf) or 1.0, cr=_fin(r.cr_sf) or 1.0,
                   tlo=_fin(r.tgt_low), thi=_fin(r.tgt_high))
        enact.setdefault(key, {}).setdefault(r.id, []).append(ver)

    evs = []   # one entry per enactment: ordered sub-versions + resolved end
    for key, byid in enact.items():
        subs = []
        for _id, vers in byid.items():
            # Same-id edit-versions: content from the LATEST modifiedTime (early-cancel
            # fix — it holds the resolved duration); ACTIVATION from the EARLIEST
            # createdTime (the end-stamp's late createdTime is when the override ENDED,
            # not when this slider position began).
            best = max(vers, key=lambda v: (v["mod"] is not None, v["mod"] or 0))
            act = min((v["crt"] for v in vers if v["crt"] is not None), default=best["t"])
            # The duration Loop SET (v40): an early end re-uploads the record with the realized
            # `duration` and the set one as `expectedDuration`; otherwise the first upload's
            # `duration` is the set one, and null there means indefinite.
            exps = [v["exp"] for v in vers if v["exp"] is not None]
            first = min(vers, key=lambda v: (v["mod"] is None, v["mod"] or 0))
            planned = max(exps) if exps else first["dur"]
            subs.append(dict(best, act=act, planned=planned))
        subs.sort(key=lambda v: v["act"])
        subs[0]["act"] = subs[0]["t"]          # first version runs from the enactment instant
        evs.append(dict(t=subs[0]["t"], subs=subs))
    evs.sort(key=lambda e: e["t"])

    ivals = []
    for i, ev in enumerate(evs):
        nxt = evs[i + 1]["t"] if i + 1 < len(evs) else e_win_ms
        last = ev["subs"][-1]
        if last["dur"] is not None:
            end = ev["t"] + int(last["dur"] * 1000)             # finite: start + duration
            src = "dur"
        elif last["mod"] is not None and last["mod"] > ev["t"]:
            # Indefinite with NO end-version: Loop normally uploads a v2 (same
            # syncIdentifier) carrying the realized duration when the override ends;
            # when that upload is MISSING, modifiedTime here is just the START row's
            # upload instant — NOT an end (bddp10 06-24 'partay' ×0.5: start row
            # uploaded 4 h late, end-version never uploaded; this fallback
            # manufactured a 03:46 end while the pump provably ran ×0.5 until
            # ~15:19). Marked so the stub-ratio pass can reconstruct the real end.
            end = last["mod"]
            src = "mod"
        else:
            end = nxt                                             # truly-open: until next enactment
            src = "next"
        end = min(end, nxt, e_win_ms)
        subs = ev["subs"]
        content = lambda v: (v["basal"], v["isf"], v["cr"], v["tlo"], v["thi"])
        if len(subs) > 1 and len({v["act"] for v in subs[1:]}) == 1 \
                and len({content(v) for v in subs}) > 1 and max(s_ms, ev["t"]) < end:
            # Edits uploaded in ONE batch share one createdTime: their order and timing are
            # lost (i003 10-03: five versions, all stamped at the override's end). Emit the
            # override once, carrying every version; _time_batched_edits recovers when each
            # ran from the pump's scheduled-basal rates.
            first = subs[0]
            ivals.append((max(ev["t"], s_ms), end,
                          {"isf_sf": first["isf"], "basal_sf": first["basal"], "cr_sf": first["cr"],
                           "tgt_low": first["tlo"], "tgt_high": first["thi"], "preset": first["preset"],
                           "enact": ev["t"], "act": ev["t"], "planned": subs[-1]["planned"],
                           "batch": [{"isf_sf": v["isf"], "basal_sf": v["basal"], "cr_sf": v["cr"],
                                      "tgt_low": v["tlo"], "tgt_high": v["thi"], "preset": v["preset"]}
                                     for v in subs]},
                          src))
            continue
        for j, sub in enumerate(subs):
            sub_end = ev["subs"][j + 1]["act"] if j + 1 < len(ev["subs"]) else end
            st = max(sub["act"], s_ms)
            en = min(sub_end, end)
            if en <= st:
                continue
            is_final = (j == len(ev["subs"]) - 1)
            ivals.append((st, en, {"isf_sf": sub["isf"], "basal_sf": sub["basal"], "cr_sf": sub["cr"],
                                   "tgt_low": sub["tlo"], "tgt_high": sub["thi"], "preset": sub["preset"],
                                   "enact": ev["t"], "act": sub["act"], "planned": sub["planned"]},
                          src if is_final else "sub"))
    return ivals


def _scheduled_stubs(user, s_ms, e_ms):
    """Zero-duration scheduled-basal markers from the pump stream: their `rate` is the
    pump's WORKING schedule at that instant (override-scaled while an override runs).
    stub_rate / base_schedule_rate = the active override basal factor, per instant,
    causally — the ground-truth backstop when an override's end-version upload is
    missing."""
    q = (f"SELECT {_TMS} AS t_ms, "
         f"COALESCE(CAST(get_json_object(rate,'$.$numberDouble') AS DOUBLE),"
         f"CAST(get_json_object(rate,'$.$numberInt') AS DOUBLE)) AS rate "
         f"FROM {TBL} WHERE _userId='{user}' AND type='basal' "
         f"AND {_TMS} BETWEEN {int(s_ms)} AND {int(e_ms)} "
         f"AND CAST(_active AS STRING) != 'false' AND suppressed IS NULL "
         f"AND COALESCE(CAST(get_json_object(duration,'$.$numberInt') AS BIGINT),0) < 2000 "
         f"ORDER BY t_ms")
    df = query(q)
    return [(int(r.t_ms), float(r.rate)) for r in df.itertuples() if _fin(r.rate) is not None]


def _scheduled_rate_evidence(user, s_ms, e_ms):
    """(t_ms, rate) of every scheduled-basal record's start, any duration: like the stubs, the
    rate is the pump's working schedule at that instant (override-scaled). Loop uploads its
    scheduled segments as deliveryType 'automated' with a 'BasalRateSchedule ...' syncIdentifier."""
    q = (f"SELECT {_TMS} AS t_ms, "
         f"COALESCE(CAST(get_json_object(rate,'$.$numberDouble') AS DOUBLE),"
         f"CAST(get_json_object(rate,'$.$numberInt') AS DOUBLE)) AS rate "
         f"FROM {TBL} WHERE _userId='{user}' AND type='basal' AND (deliveryType='scheduled' "
         f"OR get_json_object(CAST(payload AS STRING),'$.syncIdentifier') LIKE 'BasalRateSchedule%') "
         f"AND {_TMS} BETWEEN {int(s_ms)} AND {int(e_ms)} "
         f"AND CAST(_active AS STRING) != 'false' AND suppressed IS NULL ORDER BY t_ms")
    df = query(q)
    return [(int(r.t_ms), float(r.rate)) for r in df.itertuples() if _fin(r.rate) is not None]


def _time_batched_edits(user, ivals, basal_segments, evidence):
    """Time the versions of an override whose edits were uploaded in one batch (see
    _overrides: "batch"). The pump's scheduled rate / base schedule is the basal factor it
    was running; each change in that ratio inside the override is an edit, placed midway
    between the last reading of the old factor and the first of the new, and given to a
    version with that factor (order of the batch preserved among equals). A version whose
    factor never shows is dropped (it ran between readings, if at all); with no change
    visible, the version matching the factor seen stands for the whole override. Versions
    that differ only in target cannot be told apart: the first one listed is used."""
    import bisect
    bst = [_iso_to_ms(b["startDate"]) for b in basal_segments]
    bval = [float(b["value"]) for b in basal_segments]
    def base(t):
        i = bisect.bisect_right(bst, t) - 1
        return bval[i] if i >= 0 else None
    ev = sorted(set(evidence))
    et = [t for t, _ in ev]
    out, n_timed = [], 0
    for st, en, d in ivals:
        batch = d.pop("batch", None)
        if not batch:
            out.append((st, en, d)); continue
        reads = []
        for t, rate in ev[bisect.bisect_left(et, st):bisect.bisect_left(et, en)]:
            b = base(t)
            if b:
                reads.append((t, rate / b))
        segs = []                                  # [first_t, last_t, ratio]
        for t, r in reads:
            if segs and abs(segs[-1][2] - r) <= 0.03:
                segs[-1][1] = t
            else:
                segs.append([t, t, r])
        def pick(r, used):
            for i, v in enumerate(batch):
                if i not in used and abs((v["basal_sf"] or 1.0) - r) <= 0.03:
                    return i
            for i, v in enumerate(batch):          # factor already used: reuse its first version
                if abs((v["basal_sf"] or 1.0) - r) <= 0.03:
                    return i
            return None
        chosen, used = [], set()
        for k, (t0, t1, r) in enumerate(segs):
            i = pick(r, used)
            if i is None:
                continue
            act = st if not chosen else (segs[k - 1][1] + t0) // 2
            if chosen and chosen[-1][1] == i:
                continue
            used.add(i); chosen.append((act, i))
        if not chosen:
            out.append((st, en, {**d, **batch[0]})); continue
        chosen[0] = (st, chosen[0][1])
        for act, i in chosen:
            out.append((st, en, {**d, **batch[i], "act": act}))
        n_timed += len(chosen) > 1
    if n_timed:
        print(f"{user}: {n_timed} batch-uploaded override edit sequence(s) timed from scheduled-basal rates")
    return out


def _extend_missing_override_ends(user, ivals, basal_segments, stubs, e_win_ms, evidence=None):
    """For enactment-final override intervals whose end came from the mod/next
    FALLBACK (no end-version upload), reconstruct the real end from the stub-ratio
    timeline: while stub_rate/base ≈ the recorded basal factor, the override is still
    running; it ends at the first stub back at ratio ≈ 1 (or a different state /
    the next override / window end)."""
    import bisect
    if (not stubs and not evidence) or not ivals:
        return [iv[:3] for iv in ivals]
    bst = [_iso_to_ms(b["startDate"]) for b in basal_segments]
    bval = [float(b["value"]) for b in basal_segments]
    def base(t):
        i = bisect.bisect_right(bst, t) - 1
        return bval[i] if i >= 0 else None
    stub_t = [t for t, _ in stubs]
    starts = sorted(iv[0] for iv in ivals)
    out = []
    n_ext = 0
    for st, en, d, src in ivals:
        bsf = d.get("basal_sf")
        if src in ("mod", "next") and bsf is not None and abs(bsf - 1.0) > 0.02:
            j = bisect.bisect_right(starts, en)
            cap = starts[j] if j < len(starts) else e_win_ms
            new_en = en
            k = bisect.bisect_right(stub_t, en)
            matched = False
            while k < len(stubs) and stubs[k][0] < cap:
                t, rate = stubs[k]
                b = base(t)
                if not b:
                    break
                ratio = rate / b
                if abs(ratio - bsf) <= 0.03:
                    matched = True
                    new_en = t
                elif matched and abs(ratio - 1.0) <= 0.03:
                    new_en = t      # ended between last matching stub and this one
                    break
                else:
                    break
                k += 1
            if matched and new_en > en:
                print(f"{user}: override end reconstructed from stub ratio — "
                      f"{_iso(en)} -> {_iso(new_en)} (factor {bsf}, preset {d.get('preset')})")
                n_ext += 1
                en = min(new_en, cap, e_win_ms)
        out.append((st, en, d))
    if n_ext:
        print(f"{user}: {n_ext} missing-end override(s) extended via stub-ratio timeline")
    # Shortening reads every scheduled-rate reading (`evidence`: the markers plus each scheduled segment's
    # start), since an automatic-bolus user can go a day without a marker.
    return _shorten_open_override_ends(user, out, [iv[3] for iv in ivals], base, sorted(evidence or stubs))


OPEN_END_MIN_FACTOR_GAP = 0.15   # |basal factor - 1| below this cannot be told from the schedule in pump records
OPEN_END_OFF_RUN = 3             # consecutive scheduled-rate readings at the schedule that end an open override


def _shorten_open_override_ends(user, ivals, srcs, base, stubs):
    """An override with NO end record at all (src "next") runs to the next enactment, or to the end
    of the export when there is none: h22 (rep_v33) had an indefinite x0.75 override enacted
    09-23 04:06Z whose end upload is missing, exported as running nine days to the export's end. Loop's
    recorded recommendations and the pump's scheduled rate both put its real end on 09-24 between
    12:00Z and 15:00Z, so for 308 h the replay dosed at three quarters of the person's needs.

    The pump's scheduled-basal rate over the base schedule is the basal factor in force. Such an
    override ends at the first of OPEN_END_OFF_RUN consecutive readings that are nearer the schedule
    (ratio 1) than the override's factor. Only where the evidence can speak: the factor differs from 1
    by OPEN_END_MIN_FACTOR_GAP or more, and this pump's readings are known to follow an override,
    either inside this one before the run or inside the person's overrides whose end IS recorded
    (at least 3 readings there, 80% of them nearer the factor). A pump whose scheduled records do
    not carry the factor would otherwise end every open override at its first reading."""
    import bisect
    if not stubs or not ivals:
        return ivals
    stub_t = [t for t, _ in stubs]

    def readings(st, en, bsf):
        """[(t, True if nearer the factor than the schedule)] for readings strictly inside (st, en)."""
        out = []
        for k in range(bisect.bisect_right(stub_t, st + 60_000), bisect.bisect_left(stub_t, en)):
            t, rate = stubs[k]
            b = base(t)
            if b:
                r = rate / b
                out.append((t, abs(r - bsf) < abs(r - 1.0)))
        return out

    told = lambda d: d.get("basal_sf") is not None and abs(d["basal_sf"] - 1.0) >= OPEN_END_MIN_FACTOR_GAP
    known = [on for (st, en, d), src in zip(ivals, srcs) if src == "dur" and told(d)
             for _, on in readings(st, en, d["basal_sf"])]
    pump_follows = len(known) >= 3 and sum(known) / len(known) >= 0.8
    out, n = [], 0
    for (st, en, d), src in zip(ivals, srcs):
        if src == "next" and told(d):
            rd = readings(st, en, d["basal_sf"])
            for i in range(len(rd) - OPEN_END_OFF_RUN + 1):
                if not any(on for _, on in rd[i:i + OPEN_END_OFF_RUN]):
                    if pump_follows or any(on for _, on in rd[:i]):
                        print(f"{user}: open override (no end record) ended from the pump's scheduled rate: "
                              f"{_iso(en)} -> {_iso(rd[i][0])} (factor {d['basal_sf']}, preset {d.get('preset')})")
                        en = rd[i][0]; n += 1
                    break
        out.append((st, en, d))
    if n:
        print(f"{user}: {n} open override(s) shortened to the pump's scheduled-rate evidence")
    return out

def _overlay_overrides(base, overrides, apply_fn):
    """Split base segments (dicts w/ startDate/endDate ISO + values) at override
    boundaries; apply_fn(rec, ov_or_None) yields the effective value dict per piece."""
    if not overrides:
        return base
    def pms(iso):
        return int(datetime.strptime(iso, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc).timestamp() * 1000) \
            if "." in iso else int(datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() * 1000)
    segs = [(pms(r["startDate"]), pms(r["endDate"]), r) for r in base]
    bnds = sorted(set([s for s, _, _ in segs] + [e for _, e, _ in segs]
                      + [o[0] for o in overrides] + [o[1] for o in overrides]))
    out = []
    for i in range(len(bnds) - 1):
        s, e = bnds[i], bnds[i + 1]
        if e <= s:
            continue
        rec = next((r for (bs, be, r) in segs if bs <= s and be >= e), None)
        if rec is None:
            continue
        ov = next((o[2] for o in overrides if o[0] <= s and o[1] >= e), None)
        val = apply_fn(rec, ov)
        row = {"startDate": _iso(s), "endDate": _iso(e)}
        row.update(val)
        # merge with previous if identical value (keep the file compact)
        if out and out[-1]["endDate"] == row["startDate"] and \
           {k: v for k, v in out[-1].items() if k not in ("startDate", "endDate")} == val:
            out[-1]["endDate"] = row["endDate"]
        else:
            out.append(row)
    return out

def _suspends(user, s_ms, e_ms):
    """Manual / pump-suspend intervals (basal deliveryType='suspend'). A suspend is
    the pump PHYSICALLY stopping delivery — a manual suspend or pod fault — which is
    exogenous to the control loop: deployed Loop STOPS auto-dosing while suspended
    (no reason='loop' dosingDecisions across the suspend), and it can't deliver. So
    the sim must clamp delivery to 0 over the interval and the scorer must exclude it;
    replaying dose logic through a suspend just measures the sim dosing where Loop
    didn't. Emitted as the standard outage/disruption CSV (loopeval_analysis.outage
    schema) so `--outages-csv` clamps both arms and scoring drops the window.

    TWO record shapes carry suspends and BOTH must be read:
      1. `basal deliveryType='suspend'` — a suspend with an explicit `duration` (ms).
      2. `deviceEvent subType='status'` with `status='suspended'`/`'resumed'` — a PUMP
         STATUS suspend (manual suspend, or the pod expiring / coming off and no new pod
         put on). It has NO duration; the interval is [suspended, next resumed]. These are
         the LONG ones (a pod-off can run tens of hours) and were previously MISSED —
         bddp10 07-05 19:21→07-07 20:28 was a 49h pod-off (every dosingDecision across it
         carried `pumpDataTooOld`, BG pinned at 401, IOB→0) that the sim then dosed into
         and cratered. 55 such intervals / 139h (4.6% of window) for bddp10 alone.
    Look back 7 days for status events so a suspend straddling the window start (and its
    opening `suspended` edge) is captured; merge overlapping/adjacent windows."""
    iv = []
    # (1) basal deliveryType='suspend' (has duration)
    q = (f"SELECT {_TMS} AS t_ms, "
         f"COALESCE(CAST(get_json_object(duration,'$.$numberInt') AS BIGINT), "
         f"CAST(get_json_object(duration,'$.$numberLong') AS BIGINT)) AS dur_ms "
         f"FROM {TBL} WHERE _userId='{user}' AND type='basal' AND deliveryType='suspend' "
         f"AND {_TMS} BETWEEN {int(s_ms - 6 * 3600 * 1000)} AND {int(e_ms)}")
    for r in query(q).itertuples():
        dur = _fin(r.dur_ms)
        if dur and dur > 0:
            iv.append((int(r.t_ms), int(r.t_ms) + int(dur)))
    # (2) deviceEvent status suspended->resumed (no duration; pair the edges)
    qs = (f"SELECT {_TMS} AS t_ms, CAST(status AS STRING) st FROM {TBL} "
          f"WHERE _userId='{user}' AND type='deviceEvent' AND subType='status' "
          f"AND {_TMS} BETWEEN {int(s_ms - 7 * 86400 * 1000)} AND {int(e_ms)} ORDER BY {_TMS}")
    ds = query(qs)
    if not ds.empty:
        # A status suspend also ends at the first DELIVERY after it. The `resumed` edge is not
        # always recorded: i156 has a manual suspend on 06-06 with no resume, after which Loop
        # made ~15k decisions a month and delivered, yet the pairing held the pump suspended to
        # the window end (176,496 min). Same shape on i130, i105, i053. A real pod-off (bddp10's
        # 49 h) has no delivery records until the new pod, so it is unaffected.
        dq = (f"SELECT {_TMS} AS t_ms FROM {TBL} WHERE _userId='{user}' "
              f"AND CAST(_active AS STRING) != 'false' AND {_TMS} BETWEEN {int(s_ms - 7 * 86400 * 1000)} AND {int(e_ms)} "
              f"AND ((type='bolus' AND COALESCE(CAST(get_json_object(normal,'$.$numberDouble') AS DOUBLE), "
              f"CAST(get_json_object(normal,'$.$numberInt') AS DOUBLE)) > 0) "
              f"OR (type='basal' AND deliveryType != 'suspend' AND COALESCE(CAST(get_json_object(rate,'$.$numberDouble') AS DOUBLE), "
              f"CAST(get_json_object(rate,'$.$numberInt') AS DOUBLE)) > 0))")
        import bisect as _bis
        deliv = sorted(int(x) for x in query(dq).t_ms.dropna())

        def _first_delivery_after(t):
            i = _bis.bisect_right(deliv, t + 1000)
            return deliv[i] if i < len(deliv) else None
        # An explicit `resumed` edge is authoritative (bddp10's pod-off carries basal records
        # claiming delivery inside it, but BG pinned at 401 and IOB fell to 0). Delivery
        # evidence only bounds a suspend that never gets its own resume: the next edge is
        # another `suspended`, or there is none.
        ev = [(int(r.t_ms), r.st) for r in ds.drop_duplicates("t_ms").itertuples()]
        st_iv = []
        for i, (t, st) in enumerate(ev):
            if st != "suspended" or (st_iv and st_iv[-1][1] > t):
                continue
            nxt = ev[i + 1] if i + 1 < len(ev) else None
            if nxt is not None and nxt[1] == "resumed":
                st_iv.append((t, nxt[0])); continue
            bound = nxt[0] if nxt is not None else int(e_ms)
            fd = _first_delivery_after(t)
            st_iv.append((t, min(fd, bound) if fd is not None else bound))
        iv.extend(st_iv)
    # clip to the window (+6h lead) and drop intervals entirely before it
    lo = int(s_ms - 6 * 3600 * 1000)
    iv = [(max(a, lo), min(b, int(e_ms))) for a, b in iv if b > lo and a < e_ms]
    iv = [(a, b) for a, b in iv if b > a]
    iv.sort()
    merged = []
    for st, en in iv:
        if merged and st <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], en)
        else:
            merged.append([st, en])
    return [(s, e) for s, e in merged]

def _loop_offline_gaps(user, s_ms, e_ms, min_gap_min=20):
    """Loop-OFFLINE gaps: stretches with NO reason='loop' dosingDecision for longer than
    `min_gap_min` (Loop's decision cadence is ~5 min, so a 20+ min gap is 4+ consecutive
    missed cycles). Deployed Loop wasn't running its loop over the gap — phone off, out of
    range, app killed — so it auto-dosed NOTHING and simply ran scheduled basal. CGM keeps
    flowing (Dexcom uploads independently), so the sim, still fed readings, keeps
    recommending corrections into the rising BG → spurious over-dose (and, on a falling
    trace, over-lows). Same disruption family as a pump suspend (real system not
    controlling) but there is NO suspend record — it can only be seen from the
    dosingDecision cadence. Emitted to the same outage CSV so `--outages-csv` clamps both
    arms' delivery and the scorer drops the window; without it these gaps are the largest
    remaining DTR over-dose residual (bddp11 2026-05-15 17:12→17:58, 47 min: sim wants
    1.5 U into a spike Loop never touched). Distinct from a CGM outage (no readings), which
    `--cgm-stale-guard-min` already handles; clamping a gap that is both is harmless.

    Look back 6h before the window so a gap straddling the start is captured."""
    q = (f"SELECT {_TMS} AS t_ms FROM {TBL} WHERE _userId='{user}' AND type='dosingDecision' "
         f"AND CAST(reason AS STRING)='loop' "
         f"AND {_TMS} BETWEEN {int(s_ms - 6 * 3600 * 1000)} AND {int(e_ms)} ORDER BY {_TMS}")
    df = query(q)
    if len(df) < 2:
        return []
    ts = [int(x) for x in df["t_ms"].tolist()]
    gap_ms = min_gap_min * 60 * 1000
    return [(a, b) for a, b in zip(ts, ts[1:]) if b - a > gap_ms]


def _edge_gaps(evidence_ms, s_ms, e_ms, min_gap_min=20):
    """The window's two EDGES with no sign of a running system (v44): window start to the first evidence and the
    last evidence to window end, when longer than `min_gap_min`. `evidence_ms` is every time something was
    recorded besides glucose: Loop decisions AND dose records (start and end). `_loop_offline_gaps` only sees
    gaps BETWEEN two decisions, so a person who started inside the window or stopped before its end had CGM
    days with nothing behind them and no disruption row (e460: 42 days after the last record; i152: 62 before
    the first). No evidence at all makes the whole window one gap.

    Dose records count as evidence on purpose. Decisions alone would be wrong: on the broad bed 69 donors have
    1,353 CGM days before their first uploaded decision that carry ~200 automatic dose rows a day, i.e. a
    system dosing whose decisions were not uploaded. Those are not offline and stay unmasked."""
    gap_ms = min_gap_min * 60 * 1000
    ev = [int(x) for x in evidence_ms if s_ms <= x <= e_ms]
    if not ev:
        return [(int(s_ms), int(e_ms))] if e_ms - s_ms > gap_ms else []
    out = []
    if min(ev) - s_ms > gap_ms:
        out.append((int(s_ms), min(ev)))
    if e_ms - max(ev) > gap_ms:
        out.append((max(ev), int(e_ms)))
    return out


def _stale_cgm_decisions(user, s_ms, e_ms, glucose, tol_mgdl=2.0):
    """Decisions Loop made on a STALE CGM sample — the reading existed but hadn't reached
    Loop yet, so its anchor (and, for the next ~2 cycles, its momentum/RC windows)
    differ from any replay fed the complete export.

    Detection: `dosingDecision.bgForecast[0]` IS the sample Loop anchored on. Compare it
    with the export's latest sample at/before the decision; a mismatch that instead
    equals an EARLIER sample = Loop ran on stale glucose. Proven on bddp11
    2026-06-15 21:37 (the only such cycle in 3,746): Loop anchored 174 (the 21:32
    sample) while the 21:37 sample (181) already existed; deleting that one sample from
    the replay made the next two cycles match Loop EXACTLY (dose 0.65→0.30=rec,
    forecast Δ 34.7→0.4 mg/dL) — and re-diverge at 21:52, bracketing the late arrival
    at 10–15 min. Loop never anchored on a sample the export lacks; the failure mode is
    purely timing.

    This is a COMPARABILITY exclusion, not a delivery clamp: Loop dosed and the pump
    delivered, so these cycles must NOT go into disruptions.csv (clamping would falsify
    real delivery). Written to stale_cgm.csv for verification tooling to exclude the
    stale cycle and the following two (momentum window 15 min + RC retrospection 30 min
    heal as the sample lands).

    `glucose`: the export's [{startDate, quantity}] list (mg/dL), already built.
    NOTE bgForecast is uploaded in mmol/L; detect by magnitude (<40) as elsewhere."""
    import bisect
    q = (f"SELECT {_TMS} AS t_ms, "
         f"COALESCE(CAST(get_json_object(bgForecast,'$[0].value.$numberDouble') AS DOUBLE), "
         f"         CAST(get_json_object(bgForecast,'$[0].value.$numberInt') AS DOUBLE), "
         f"         CAST(get_json_object(bgForecast,'$[0].value') AS DOUBLE)) AS t0 "
         f"FROM {TBL} WHERE _userId='{user}' AND type='dosingDecision' "
         f"AND CAST(reason AS STRING)='loop' AND bgForecast IS NOT NULL "
         f"AND {_TMS} BETWEEN {int(s_ms)} AND {int(e_ms)} ORDER BY {_TMS}")
    df = query(q)
    gt = [(_iso_to_ms(g["startDate"]), float(g["quantity"])) for g in glucose]
    gt = [(t, v) for t, v in gt if t is not None]
    gt.sort()
    times = [t for t, _ in gt]
    out = []
    for t_ms, t0 in zip(df["t_ms"].tolist(), df["t0"].tolist()):
        v = _fin(t0)
        if v is None:
            continue
        if v < 40:                       # mmol/L upload
            v *= MMOL
        i = bisect.bisect_right(times, int(t_ms)) - 1
        if i < 1:                        # need a latest AND an earlier sample
            continue
        latest_v = gt[i][1]
        if abs(v - latest_v) <= tol_mgdl:
            continue                     # anchored on the sample we'd feed the replay
        # stale only if the anchor matches some EARLIER sample (not an unknown one)
        prior = next((j for j in range(i - 1, max(-1, i - 5), -1)
                      if abs(gt[j][1] - v) <= tol_mgdl), None)
        out.append(dict(t_ms=int(t_ms), loop_anchor=round(v, 2),
                        our_sample=round(latest_v, 2),
                        our_sample_t_ms=gt[i][0],
                        matched_earlier_t_ms=(gt[prior][0] if prior is not None else None)))
    return out



CLOCK_AHEAD_MS = 60_000    # a reading stamped this soon after a cycle can be the one that triggered it
CLOCK_AHEAD_MGDL = 2.0     # ... when Loop's recorded forecast start equals it (mmol rounding)


def _restamp_clock_ahead(glucose, anchors, window_ms=CLOCK_AHEAD_MS, tol_mgdl=CLOCK_AHEAD_MGDL):
    """Restamp readings a clock-ahead sensor stamped just after the loop cycle they triggered (DATA_VERSION 46).

    `glucose`: the export's [{startDate, quantity, ...}] list; `anchors`: [(decision t_ms, Loop's recorded forecast
    start in mg/dL)]. For a decision whose anchor equals (within `tol_mgdl`) the first reading stamped within
    `window_ms` after it, and is nearer to that reading than to the latest one at or before the decision, that
    reading's startDate becomes decision - 1 s. Readings carrying a
    receivedDate are left alone, and so is a reading whose new stamp would not stay after the reading before it.
    Returns (glucose sorted by startDate, number restamped). Moving the decision instead does not work: the cycle
    then sees its own dose (h08 0.735 against 0.786).
    """
    import bisect
    rows = sorted(((_iso_to_ms(x["startDate"]), x) for x in glucose if _iso_to_ms(x["startDate"]) is not None),
                  key=lambda r: r[0])
    times = [t for t, _ in rows]
    moved = {}                                   # index -> new t_ms
    for t_ms, v in sorted(anchors):
        t_ms = int(t_ms)
        i = bisect.bisect_right(times, t_ms) - 1
        j = i + 1
        if j >= len(rows) or j in moved or times[j] - t_ms > window_ms:
            continue
        x = rows[j][1]
        off = abs(float(x["quantity"]) - v)
        if "receivedDate" in x or off > tol_mgdl:
            continue
        if i >= 0 and abs(float(rows[i][1]["quantity"]) - v) <= off:
            continue                             # the reading the replay would feed fits the anchor at least as well
        new = t_ms - 1000
        if i >= 0 and new <= moved.get(i, times[i]):
            continue
        moved[j] = new
    for j, new in moved.items():
        rows[j][1]["startDate"] = _iso(new)
    out = sorted((x for _, x in rows), key=lambda x: _iso_to_ms(x["startDate"]))
    return out, len(moved)


def _dedup_minute(glucose):
    """First reading per 1-min bucket (Tidepool has duplicate uploads; dupes break the velocity/ICE grid)."""
    seen, out = set(), []
    for x in sorted(glucose, key=lambda x: (x["startDate"], "provenanceIdentifier" in x)):
        k = _iso_to_ms(x["startDate"]) // 60000
        if k in seen:
            continue
        seen.add(k); out.append(x)
    return out


LOOP_TWIN_MS = 30_000      # another upload of a reading Loop holds: within 30 s ...
LOOP_TWIN_MGDL = 2.0       # ... and 2 mg/dL (mmol rounding)
LATE_UPLOAD_MS = 120_000   # an upload > 2 min after the reading is a backfill
RUNNING_MS = 390_000       # Loop was running if it cycled within 6.5 min after the reading
ANCHOR_MATCH_MS = 10_000


def _loop_view(g, kept, cycles, fc_anchor):
    """Glucose as Loop held it (DATA_VERSION 33), for donors whose Loop uploads its own CGM.

    - Loop's own copy of each reading (origin loopkit.Loop), at its own timestamp and value. Where a reading also
      reached Tidepool from another app (Dexcom/G7 app, HealthKit), that copy is dropped: it is the same reading
      seconds off and was kept as a second live stream (i058) or post-dated in Loop's place (i065).
    - An own copy uploaded > 2 min late with no loop cycle within 6.5 min after it is a backfill after a gap
      (phone away): visible from the first cycle triggered by a reading newer than the upload (i058).
    - A reading of the kept sensor that Loop has no copy of came from another app (Loop reads HealthKit where
      its own CGM missed one: i001). It carries provenanceIdentifier "other" -- a second source in
      the momentum window turns Loop's momentum off -- and is visible from the first cycle whose forecast starts
      at it, else from Tidepool's createdTime.
    """
    import bisect
    own = {}
    for r in g.itertuples():
        v = _fin(r.mmol)
        if v is None or not bool(r.loop_origin):
            continue
        own.setdefault(int(r.t_ms), (round(v * MMOL, 2), _fin(r.created_ms)))
    ot = sorted(own)
    at = [a for a, _ in fc_anchor]
    out = []
    for t in ot:
        v, c = own[t]
        x = {"startDate": _iso(t), "quantity": v}
        k = bisect.bisect_left(cycles, t)
        running = k < len(cycles) and cycles[k] <= t + RUNNING_MS
        if not running and c is not None and c - t > LATE_UPLOAD_MS:
            j = bisect.bisect_right(at, int(c))
            if j < len(fc_anchor) and fc_anchor[j][0] != t:
                x["receivedDate"] = _iso(max(t, fc_anchor[j][1] - 1000))
        out.append(x)
    created = {}
    for r in g.itertuples():
        if not bool(r.loop_origin) and _fin(r.created_ms) is not None:
            created.setdefault(int(r.t_ms), int(r.created_ms))
    for t, v in kept:
        k = bisect.bisect_left(ot, t - LOOP_TWIN_MS)
        if any(ot[q] <= t + LOOP_TWIN_MS and abs(own[ot[q]][0] - v) <= LOOP_TWIN_MGDL for q in range(k, min(k + 3, len(ot)))):
            continue
        i, j = bisect.bisect_left(at, t - ANCHOR_MATCH_MS), bisect.bisect_right(at, t + ANCHOR_MATCH_MS)
        c = min((fc_anchor[q][1] for q in range(i, j)), default=None)
        recv = max(t, c - 1000) if c is not None else max(t, created.get(t, t))
        x = {"startDate": _iso(t), "quantity": v, "provenanceIdentifier": "other"}
        if recv > t:
            x["receivedDate"] = _iso(recv)
        out.append(x)
    return _dedup_minute(out)

def _decision_times(user, s_ms, e_ms):
    """Every reason='loop' dosingDecision: its instant plus the recorded automatic
    recommendation (bolus U / temp rate+duration), for decision_times.csv.

    Two consumers: (1) `simulate --decision-times-csv` steps the replay at the field's
    REAL cadence instead of CGM samples — kills synthetic steps the field never computed
    (multi-source 1-min streams score every meal moment 2-5x) and steps inside field
    skip-gaps; (2) scorers compare ours-vs-recommendation directly, with an ABSENT
    recommendation scored as ZERO — a loop cycle that ran and stored no recommendation
    recommended nothing (a real algorithmic outcome to MATCH; corroborated by the
    same-instant updateRemoteRecommendation rows recording 0.0). A cycle a user's bolus
    actually BLOCKED reports through the errors channel ("Bolus in progress"
    pumpManagerError) and is excluded by the pump_error clamp, not by rec-absence.
    Cadence choice is dataset-level: field cadence when this file exists, CGM+delay
    otherwise."""
    q = (f"SELECT {_TMS} AS t_ms, "
         f"COALESCE(CAST(get_json_object(recommendedBolus,'$.amount.$numberDouble') AS DOUBLE), "
         f"         CAST(get_json_object(recommendedBolus,'$.amount.$numberInt') AS DOUBLE)) AS rec_bolus, "
         f"COALESCE(CAST(get_json_object(recommendedBasal,'$.rate.$numberDouble') AS DOUBLE), "
         f"         CAST(get_json_object(recommendedBasal,'$.rate.$numberInt') AS DOUBLE)) AS rec_rate, "
         f"CAST(get_json_object(recommendedBasal,'$.duration.$numberInt') AS BIGINT) AS rec_dur_ms, "
         f"CASE WHEN bgForecast IS NULL THEN 1 ELSE 0 END AS no_fc, "
         f"CAST(errors AS STRING) AS errors, "
         f"CASE WHEN CAST(warnings AS STRING) LIKE '%bolusInProgress%' THEN 1 ELSE 0 END AS bip "
         f"FROM {TBL} WHERE _userId='{user}' AND type='dosingDecision' "
         f"AND CAST(reason AS STRING)='loop' AND {_TMS} BETWEEN {int(s_ms)} AND {int(e_ms)} "
         f"ORDER BY {_TMS}")
    df = query(q)
    out = []
    for r in df.itertuples():
        # no_dose_guard: the loop RAN but bailed before the dosing path — no forecast
        # and no recommendation stored, with an input-staleness error recorded
        # (pumpDataTooOld / glucoseTooOld: Loop refuses to dose on pump data or
        # glucose older than its freshness limit). The guard's trigger state
        # (pump-comms freshness) is exogenous and not reconstructible from the
        # export, but Loop's own error record marks exactly which cycles it fired
        # on; the replay skips those cycles (bddp11 07-04 00:55-01:00: three
        # no-rec cycles, 22-27 min after the pump went silent, read as 1.0-U
        # "mismatches" until this). Distinct from pumpManagerError, where the
        # recommendation IS computed and only delivery fails (pump_error clamp).
        guard = 0
        if r.no_fc and _fin(r.rec_bolus) is None and _fin(r.rec_rate) is None and r.errors:
            try:
                errs = [e for e in json.loads(r.errors) if isinstance(e, dict)]
            except (ValueError, TypeError):
                errs = []
            ids = {e.get("id") for e in errs}
            # missingDataError(glucose): no reading in Loop at all (i008 09-17, phone away)
            if ids & {"pumpDataTooOld", "glucoseTooOld"} or any(
                    e.get("id") == "missingDataError" and (e.get("metadata") or {}).get("detail") == "glucose"
                    for e in errs):
                guard = 1
        out.append(dict(t_ms=int(r.t_ms), rec_bolus=_fin(r.rec_bolus),
                        rec_rate=_fin(r.rec_rate), rec_dur_ms=_fin(r.rec_dur_ms),
                        no_dose_guard=guard,
                        # A bolus request was in flight: Loop forecast but recommended nothing
                        # (LoopDataManager `guard lastRequestedBolus == nil`, warning
                        # bolusInProgress), so no dose and no temp change. Mostly the cycle a
                        # bolus-screen carb save triggers, milliseconds before the bolus.
                        bolus_in_progress=int(getattr(r, "bip", 0) or 0)))
    return _merge_two_phase_decisions(out)


# One Loop cycle is sometimes WRITTEN TWICE, a fraction of a second apart, in two phases: the
# first row carries no recommendation and the second does. Measured on e324 (4,397 such pairs):
# `mode` identical 100%, rec_rate and rec_dur identical 98.3%, rec_bolus 95.4%, and the
# differences follow that null-then-value pattern. Separation median 246 ms, p95 742 ms; the
# shortest separation between two GENUINELY distinct cycles on a clean donor is ~1.9 s (i091,
# p5 of its sub-minute gaps), and Loop's own cycle interval is 5 min. So one second separates
# the two populations with an order of magnitude of margin on either side -- the threshold is
# read off that measurement, not chosen.
#
# Left in, the replay steps twice at one decision, because the scored grid is one row per
# decision cycle: up to 48% more samples than the window has five-minute slots on the worst
# donors, which over-weights those periods wherever samples are counted equally. It is
# episodic rather than a donor trait -- an affected donor carries it for weeks and then stops,
# and the affected weeks differ between donors -- so it cannot be screened by donor or by era,
# only inside the window actually scored (2026-12-15, TIDEPOOL-317).
#
# The 1 s window is read off the measured separation, not chosen: the pairs sit at a median
# 246 ms and a p95 of 742 ms, while the shortest genuinely distinct cycle gap on a clean donor
# is about 1.9 s. Steps 1-10 s apart (2.7% of them) are deliberately left unmerged -- widening
# the window to take those in would merge real double-cycles.
#
# THIS RULE KEEPS THE LATER ROW, AND IT DOES NOT GENERALIZE TO THE NIGHTSCOUT PATH, which
# collapses its clusters keeping the FIRST row. Both are right, for opposite reasons. Here the
# pair is null-then-value, so the second row carries the recommendation. There the cluster reads
# decision -> enact write -> post-dose residual, so the first row is the one Loop dosed on and
# the last is a `devicestatus` snapshot (see the devicestatus trap in AGENTS.md). Nightscout also
# stores `created_at` only to the second, so sub-second pairs cannot exist on that path at all:
# a sub-second screen there returns 0.000% by construction, which is a floor, not a result.
# Anyone reconciling the two rules into agreement would silently replace a decision with a
# residual on one path or the other (loopeval-adaptive, 2026-12-16; the mirror note is in that
# path's run README).
TWO_PHASE_WRITE_MS = 1000


def _merge_two_phase_decisions(rows, window_ms=TWO_PHASE_WRITE_MS):
    """Collapse decisions written within `window_ms` of each other into one cycle.

    Keeps the LATER instant (the complete phase) and merges field-wise, preferring any
    non-null value from either row, so a two-phase write cannot lose the recommendation
    whichever phase recorded it. `no_dose_guard` is recomputed after the merge -- the first
    phase looks like a guard cycle precisely because it has no recommendation yet, and
    asserting that over a cycle that did recommend would be the same error as a mask record
    that declares a policy it never observed. `bolus_in_progress` is OR'd: a warning in either
    phase means a bolus was in flight.
    """
    out = []
    for r in rows:
        if out and r["t_ms"] - out[-1]["t_ms"] <= window_ms:
            prev = out[-1]
            merged = dict(r)
            for k in ("rec_bolus", "rec_rate", "rec_dur_ms"):
                if merged.get(k) is None:
                    merged[k] = prev.get(k)
            merged["bolus_in_progress"] = max(prev.get("bolus_in_progress", 0),
                                              r.get("bolus_in_progress", 0))
            # a merged cycle that recommended something was never a no-dose-guard cycle
            merged["no_dose_guard"] = (max(prev.get("no_dose_guard", 0), r.get("no_dose_guard", 0))
                                       if all(merged.get(k) is None for k in
                                              ("rec_bolus", "rec_rate", "rec_dur_ms")) else 0)
            out[-1] = merged
        else:
            out.append(r)
    return out


def _pump_error_cycles(user, s_ms, e_ms, half_window_ms=90 * 1000):
    """Cycles where Loop DECIDED but the pump could not be reached, so nothing was
    delivered.

    `dosingDecision.errors` records why a cycle failed to enact. Measured on bddp11 over
    2026-06-10..06-23 (3954 'loop' cycles), `pumpManagerError` separates delivery
    perfectly:

        error kind                              cycles w/ rec>0.05    delivered nothing
        (no error)                                     844                 0   (0%)
        pumpManagerError :: Pod not connected           196               196 (100%)
        pumpManagerError :: No pod paired                 4                 4 (100%)
        pumpManagerError :: Bolus in progress             2                 2 (100%)

    i.e. 220 cycles / 72.5 U that Loop asked for and the person never received — an
    out-of-range Omnipod, mostly. There is no bolus record for them in the dose stream OR
    in raw Tidepool, so nothing else in the export reveals them: without this the sim
    happily delivers through a disconnected pump and the dose-match score blames the
    replay for the pod being offline.

    Only `pumpManagerError` is treated as non-delivery. `pumpDataTooOld` also appears in
    `errors` but did not coincide with a suppressed dose in the measured window, so it is
    deliberately NOT clamped — clamping on an unverified signal would silently discard
    real delivery. Widen only with evidence.

    Interval is a TIGHT window centred on the failing decision (±`half_window_ms`), not a
    forward cadence span. Two reasons: the replay's step for a given decision can sit a few
    seconds either side of the field timestamp, so a window starting exactly at it misses
    the step it is meant to clamp; and a full 5-min span reaches the NEXT decision, which
    usually succeeded. Measured on bddp11: forward-span [T, T+5min] covered only 32% of the
    known non-delivered cycles while falsely clamping 15% of delivered ones.

    Only the COMMANDED dose is clamped, not basal — a disconnected pod keeps running its
    last programmed basal autonomously; what fails is Loop's new command.

    Errors are stored as a JSON array whose key order varies between otherwise identical
    entries, so match on a parse, never on the raw string."""
    q = (f"SELECT {_TMS} AS t_ms, CAST(errors AS STRING) AS errors FROM {TBL} "
         f"WHERE _userId='{user}' AND type='dosingDecision' AND CAST(reason AS STRING)='loop' "
         f"AND errors IS NOT NULL "
         f"AND {_TMS} BETWEEN {int(s_ms)} AND {int(e_ms)} ORDER BY {_TMS}")
    df = query(q)
    out = []
    for t_ms, raw in zip(df["t_ms"].tolist(), df["errors"].tolist()):
        try:
            entries = json.loads(raw) if isinstance(raw, str) else []
        except (ValueError, TypeError):
            continue
        if any(isinstance(e, dict) and e.get("id") == "pumpManagerError" for e in entries):
            out.append((int(t_ms) - half_window_ms, int(t_ms) + half_window_ms))
    return out


def _carbs(win, manual_ms):
    """Build the carb entries (food records) for a window. `manual_ms` = sorted list of
    manual-bolus epoch-ms (for the paired-bolus visibility gate). Independent of the giant
    glucose query, so carbs.json can be regenerated on its own."""
    import bisect
    f = query(_dedup([f"{_TMS} AS t_ms", "nutrition",
                      "get_json_object(CAST(payload AS STRING), '$.addedDate') AS added_iso",
                      f"CAST(get_json_object(createdTime,'$.$date.$numberLong') AS BIGINT) AS created_ms",
                      "get_json_object(CAST(origin AS STRING),'$.name') AS app",
                      "get_json_object(CAST(origin AS STRING),'$.id') AS oid"],
                     win, "food"))
    PAIR_WIN = 10 * 60 * 1000   # forward window: the SAVING bolus follows the entry
    POST_BOLUS_DELAY = 10 * 1000  # dosingVisibleDate = saving bolus + 10s (matches NS postBolusVisibilityDelay)
    def paired_bolus(t):
        """The manual bolus that SAVED this entry — the FIRST one AT/AFTER the entry
        timestamp, never one before it.

        A carb typed in Loop's bolus flow is not persisted when typed: the store save
        happens when the user hits deliver, so visibility rides the FOLLOWING bolus.
        Proven on bddp03 2026-06-10: entry stamped 17:51:57, boluses at 17:51:56 (0.55 U)
        and 17:53:21 (7 U meal). Nearest-bolus pairing picked the 0.55 (1.4 s BEFORE the
        entry) → visible 17:52:06 — but the field's own 17:53:20 forecast is carb-free
        (eventual 108 where 70 g adds ~+350), so the store held nothing until the 7 U
        save; carbs appear by 17:58. Forward-only pairing picks the 7 U → visible
        17:53:31, inside the proven bracket. No backward tolerance at all: same-flow
        ordering can put a small bolus a second before the entry stamp, and any backward
        slack re-introduces exactly this bug.

        A carb with NO manual bolus in the forward window was saved standalone at entry
        time → visible then (the back-dated-entry gate below still applies on top). Cost
        of the forward window: a standalone entry followed within 10 min by an UNRELATED
        manual bolus defers visibility to that bolus — rarer and milder than the
        early-visibility bug this replaces (auto-dosing covering a meal the store did
        not yet contain)."""
        i = bisect.bisect_left(manual_ms, t)
        if i < len(manual_ms) and manual_ms[i] - t <= PAIR_WIN:
            return manual_ms[i]
        return None
    BACKDATE_TOL = 5 * 60 * 1000  # ignore <5min upload lag on real-time entries
    carbs = []; cby = {}
    for r in f.itertuples():
        try: nut = json.loads(r.nutrition)
        except Exception: continue
        grams = _fin(_num(((nut.get("carbohydrate") or {}).get("net"))))
        if not grams: continue
        t = int(r.t_ms)
        absorb = _fin(_num(nut.get("estimatedAbsorptionDuration")))  # seconds
        # addedDate = when the deployed Loop's carb store first held this entry (Loop-local),
        # falling back to createdTime (Tidepool server receive). For a carb the user logged
        # LATE and back-stamped to an earlier eat-time, this is hours after t.
        # Keep the two evidence classes SEPARATE across duplicates: payload.addedDate
        # is Loop's own store-save instant (exact); createdTime is only a server
        # receive time (a late-uploaded HealthKit mirror's createdTime can be HOURS
        # after the save — bddp02 05-21: native addedDate 21:46:29, mirror created
        # 22:51:03; folding them together let the mirror's createdTime masquerade as
        # the save instant and hide the carb from replay for 65 min while the field
        # dosed 3.95/5.65 U/hr on it).
        added_real_ms = _iso_to_ms(getattr(r, "added_iso", None))
        cm = _fin(getattr(r, "created_ms", None)); created_ms = int(cm) if cm is not None else None
        # dedup: Tidepool food records are re-uploaded many times AND HealthKit-mirrored;
        # collapse to one real entry per (SECOND, grams). CRITICAL: the mirror copies carry
        # NO estimatedAbsorptionDuration (only the native Loop upload does), and they may
        # sort first — so keeping the first-seen record silently drops the real absorption
        # time and the carb defaults to 3h, systematically under-forecasting fast meals.
        # Keep the first-seen entry but MERGE in the absorption from whichever duplicate has
        # it (native Loop record). (Same family as the HealthKit bolus double-count.)
        # Key on the SECOND, not the minute: a native carb and its HealthKit mirror share the
        # EXACT event second (verified across donors), so (second, grams) still collapses them,
        # BUT two GENUINELY-DISTINCT carbs the user logged seconds apart with the same grams
        # (e.g. two 30g entries at 00:09:25 and 00:09:33) are no longer wrongly merged — the
        # minute key dropped one, undercounting COB by a whole meal on those cycles.
        key = (t // 1000, round(grams, 1))
        if key in cby:
            if absorb and "absorptionTime" not in cby[key]:
                cby[key]["absorptionTime"] = absorb   # backfill from the version that has it
            e = cby[key]
            if added_real_ms is not None and (e["_added_real_ms"] is None or added_real_ms < e["_added_real_ms"]):
                e["_added_real_ms"] = added_real_ms   # earliest true store-save across dup copies
            if created_ms is not None and (e["_created_ms"] is None or created_ms < e["_created_ms"]):
                e["_created_ms"] = created_ms         # earliest server receive across dup copies
            continue
        # dosingVisibleDate: defer past the paired manual meal bolus so the sim's
        # auto-dosing doesn't cover the carb BEFORE the (passed-through) manual bolus
        # does — avoids double-covering announced meals (crash-low). startDate = meal
        # time (drives absorption); entryDate = meal time (best available).
        # dosingVisibleDate = payload.addedDate — Loop's OWN record of the store-save
        # instant. PROVEN exact on bddp03 06-10: entry stamped 17:51:57, addedDate
        # 17:53:20.561 — 0.4 s after the field's loop cycle whose forecast is carb-free
        # and just before the 7 U meal command; and on 05-21: a standalone 85 g entry
        # saved 4 s after typing, which the field auto-dosed 2 min later (the v7
        # forward-pairing wrongly deferred it 7 min to an unrelated later bolus).
        # No heuristic needed when the save instant is recorded; forward-pairing to the
        # saving bolus remains the FALLBACK for records without addedDate.
        # dosingVisibleDate is finalized in the pass below, from evidence MERGED
        # across all duplicates — computing it here from the first-seen row let a
        # mirror's createdTime win over the native record's addedDate.
        pb = paired_bolus(t)
        base_vis = (pb + POST_BOLUS_DELAY) if pb is not None else t
        e = {"startDate": _iso(t), "entryDate": _iso(t), "dosingVisibleDate": _iso(base_vis),
             "grams": round(grams, 1), "_base_vis": base_vis,
             "_added_real_ms": added_real_ms, "_created_ms": created_ms}
        if absorb: e["absorptionTime"] = absorb
        if getattr(r, "app", None) == TWIIST_ORIGIN and getattr(r, "oid", None):
            e["_oid"] = r.oid    # twiist: one meal's edits share this id (v39)
        cby[key] = e            # same dict object is appended below; later backfill reflects here
        carbs.append(e)

    # Causal carb visibility for BACK-DATED entries: a carb the user logged late and
    # back-stamped to an earlier eat-time was NOT in the deployed Loop's carb store until
    # `addedDate`, so the real Loop never dosed for it at the eat-time. Absorption still
    # starts at the eat-time (startDate unchanged — the ICE/physiology is real), but dosing
    # can only see it from when Loop learned it → dosingVisibleDate = max(paired-bolus gate,
    # addedDate). A truly back-dated carb is mostly absorbed by addedDate → contributes ~0 to
    # dosing, exactly as it did for the real Loop. Real-time entries (addedDate ≈ eat-time)
    # are unchanged. Data-level → applies to BOTH arms → identity-preserving.
    for e in carbs:
        base_vis = e.pop("_base_vis")
        added_real = e.pop("_added_real_ms"); created = e.pop("_created_ms")
        if added_real is not None:
            # Loop's own store-save instant, merged from whichever duplicate carries
            # it — exact, use it directly (earlier OR later than the fallback).
            e["dosingVisibleDate"] = _iso(added_real)
        elif created is not None and created > base_vis + BACKDATE_TOL:
            # No addedDate on any duplicate: keep the paired-bolus/entry-time
            # fallback, gated by the EARLIEST server receive (late-logged entry).
            e["dosingVisibleDate"] = _iso(created)
    # twiist uploads every EDIT of a meal as a new food record (same origin id, its own time and grams, created when
    # saved); kept as separate entries, an edited meal counted once per version (g14 2026-11-06: 60+65+70+85 g for
    # one meal). Collapse each id to its LAST version and carry the versions as a revision chain (v39), each visible
    # from its own save; _carb_revisions emits the chain.
    groups = {}
    for e in carbs:
        if e.get("_oid"): groups.setdefault(e["_oid"], []).append(e)
    drop = set()
    for vs in groups.values():
        for e in vs: e.pop("_oid", None)
        if len(vs) < 2: continue
        vs.sort(key=lambda e: (_iso_to_ms(e["dosingVisibleDate"]), _iso_to_ms(e["startDate"])))
        fin = vs[-1]
        fin["_twiist_revs"] = [dict(visibleFrom=e["dosingVisibleDate"], grams=e["grams"], startDate=e["startDate"],
                                    **({"absorptionTime": e["absorptionTime"]} if e.get("absorptionTime") else {}))
                               for e in vs]
        drop.update(id(e) for e in vs[:-1])
    for e in carbs: e.pop("_oid", None)
    return [e for e in carbs if id(e) not in drop]


def _carb_revisions(win, carbs):
    """Revision overlay for edited carbs (see DATA_VERSION 25): {"version": 1, "edited": [spec]}.

    Each bolus-screen save is a dosingDecision carrying `food` (the saved version) and, for an edit,
    `originalFood` (the version it replaced). Chaining replaced -> saved gives every version's grams,
    meal time and absorption, visible from the save instant. The chain's final version is the
    exported entry (same meal second and grams). The record can instead hold an EARLIER version
    (i003 07-20: 15 g exported, Loop saved 25 g at 17:03 and its later forecasts carry it), and then
    the chain stands as recorded. When a later edit outside the bolus screen changed the grams or
    nudged the meal time (<= 2 min), the exported entry is appended as the last version, visible
    from its own save (its dosingVisibleDate). A chain with no exported entry (deleted, or
    its meal moved further) is left out: when Loop stopped holding it is not recorded."""
    d = query(_dedup([f"{_TMS} AS t_ms", "CAST(food AS STRING) AS food",
                      "CAST(originalFood AS STRING) AS ofood"],
                     win + " AND food IS NOT NULL", "dosingDecision"))
    def ver(sj):
        if not sj: return None
        try: j = json.loads(sj)
        except Exception: return None
        t = (j.get("time") or {}).get("$date")
        t = int(_num(t.get("$numberLong"))) if isinstance(t, dict) else _iso_to_ms(t)
        n = j.get("nutrition") or {}
        g = _fin(_num((n.get("carbohydrate") or {}).get("net")))
        if t is None or g is None: return None
        return (t, round(g, 1), _fin(_num(n.get("estimatedAbsorptionDuration"))))
    chains, tail = [], {}
    seen = set()
    for r in d.itertuples():
        if r.t_ms != r.t_ms: continue
        f, o = ver(r.food), ver(r.ofood)
        if f is None or (int(r.t_ms), f, o) in seen: continue
        seen.add((int(r.t_ms), f, o))
        if o is not None and o in tail:
            i = tail.pop(o)
            chains[i].append((f, int(r.t_ms)))
        else:
            chains.append([(f, int(r.t_ms))] if o is None else [(o, None), (f, int(r.t_ms))])
            i = len(chains) - 1
        tail[f] = i
    by_sec = {}
    for e in carbs:
        by_sec.setdefault(_iso_to_ms(e["startDate"]) // 1000, []).append(e)
    edited, used = [], set()
    for e in carbs:   # twiist edit chains from the food records themselves (v39); bolus-screen chains don't re-splice them
        revs = e.pop("_twiist_revs", None)
        if revs:
            used.add(id(e))
            edited.append(dict(matchStartDate=e["startDate"], revisionKey=f"twiist-edit-{len(edited)}", revisions=revs))
    for k, ch in enumerate(chains):
        if len(ch) < 2:
            continue
        (t_last, g_last, a_last), vis_last = ch[-1]
        # The record is the final version only if grams AND absorption match: an edit that changed only the
        # absorption time leaves the record on the original (v33; i009).
        same = lambda e, g, a: e["grams"] == g and (a is None or e.get("absorptionTime") is None
                                                    or abs(e["absorptionTime"] - a) < 1)
        cands = [e for e in by_sec.get(t_last // 1000, []) if same(e, g_last, a_last)]
        exact = bool(cands)
        if not cands:   # the record kept an EARLIER version (the later saves never reached it)
            cands = [e for (t, g, a), v in reversed(ch[:-1]) for e in by_sec.get(t // 1000, [])
                     if same(e, g, a)]
            stale = bool(cands)
        else:
            stale = False
        if not cands:   # edited again outside the bolus screen: same second, or meal nudged <= 2 min
            cands = sorted((e for sec in range(t_last // 1000 - 120, t_last // 1000 + 121)
                            for e in by_sec.get(sec, [])
                            if _iso_to_ms(e["dosingVisibleDate"]) >= vis_last),
                           key=lambda e: abs(_iso_to_ms(e["startDate"]) - t_last))
        if not cands or id(cands[0]) in used:
            continue
        fin = cands[0]; used.add(id(fin))
        fin_ms = _iso_to_ms(fin["startDate"])
        def vis(t, g, v):   # an original saved outside the bolus screen: the record's own save
            if v is None and t // 1000 == fin_ms // 1000 and g == fin["grams"]:
                return fin["dosingVisibleDate"]
            return _iso(v) if v is not None else None
        revs = [dict(visibleFrom=vis(t, g, v), grams=g, startDate=_iso(t),
                     **({"absorptionTime": a} if a else {}))
                for (t, g, a), v in ch if vis(t, g, v) is not None]
        if exact:
            revs[-1]["visibleFrom"] = fin["dosingVisibleDate"]   # the record's own save instant
        elif stale:
            pass                                                 # the chain is the truth; its last save stands
        else:
            revs.append(dict(visibleFrom=fin["dosingVisibleDate"], grams=fin["grams"],
                             startDate=fin["startDate"],
                             **({"absorptionTime": fin["absorptionTime"]} if fin.get("absorptionTime") else {})))
        if len(revs) < 2:
            continue
        edited.append(dict(matchStartDate=fin["startDate"], revisionKey=f"tp-edit-{k}",
                           revisions=revs))
    return {"version": 1, "edited": edited}


def _unrecorded_boluses(user, s_ms, e_ms, bolus_ms, bolus_u):
    """Manual boluses Loop delivered and counted that never reached Tidepool as a bolus record (v30).

    The bolus screen's dosingDecision (reason normalBolus) records `requestedBolus`; normally a
    bolus record follows within seconds. Rarely none exists, of any record type and at any
    nearby time, yet Loop's recorded IOB rises by the requested amount at the next loop cycle and
    decays normally after it, so the insulin went into Loop's dose store and only the upload was
    lost (i001 2026-09-07 23:43: 45 g saved, 5.4 U requested, IOB 0.69 -> 6.03 U; the replay
    without it took 45 g with no bolus and gave ~4.5 U for it). Cancelled or failed requests
    leave IOB flat (898 of 1044 unmatched requests in the pilot pool) and stay out.

    Restored when: requested >= 0.5 U; no bolus record from 1 min before to 15 min after; no
    bolus of the same units within +-3 h (a drifted pump clock); and Loop's IOB at the first loop
    cycle after (within 11 min) exceeds its IOB at the request by 75-125% of the
    request. The baseline is the IOB the bolus-screen decision itself records (at the request,
    before the bolus), so an automatic bolus given just before does not count toward the rise.
    Returns [(t_ms, units)] at the request instant."""
    amt = ("COALESCE(CAST(get_json_object(CAST(requestedBolus AS STRING),'$.amount.$numberDouble') AS DOUBLE), "
           "CAST(get_json_object(CAST(requestedBolus AS STRING),'$.amount.$numberInt') AS DOUBLE))")
    iob = ("COALESCE(CAST(get_json_object(CAST(insulinOnBoard AS STRING),'$.amount.$numberDouble') AS DOUBLE), "
           "CAST(get_json_object(CAST(insulinOnBoard AS STRING),'$.amount.$numberInt') AS DOUBLE))")
    req = query(f"SELECT {_TMS} AS t_ms, {amt} AS rq, {iob} AS iob0 FROM {TBL} WHERE _userId='{user}' AND type='dosingDecision' "
                f"AND CAST(reason AS STRING)='normalBolus' AND requestedBolus IS NOT NULL "
                f"AND {_TMS} BETWEEN {int(s_ms)} AND {int(e_ms)} ORDER BY {_TMS}")
    req = [(int(r.t_ms), float(r.rq), _fin(r.iob0)) for r in req.itertuples()
           if _fin(r.rq) is not None and float(r.rq) >= 0.5 and _fin(r.iob0) is not None]
    if not req:
        return []
    import bisect
    order = sorted(range(len(bolus_ms)), key=lambda i: bolus_ms[i])
    bt = [bolus_ms[i] for i in order]; bu = [bolus_u[i] for i in order]
    cand = []
    for t, rq, iob0 in req:
        if bisect.bisect_left(bt, t - 60000) < bisect.bisect_right(bt, t + 900000):
            continue
        lo, hi = bisect.bisect_left(bt, t - 3 * 3600000), bisect.bisect_right(bt, t + 3 * 3600000)
        if any(abs(bu[j] - rq) < 0.051 for j in range(lo, hi)):
            continue
        cand.append((t, rq, iob0))
    if not cand:
        return []
    loops = query(f"SELECT {_TMS} AS t_ms, {iob} AS iob FROM {TBL} WHERE _userId='{user}' AND type='dosingDecision' "
                  f"AND CAST(reason AS STRING)='loop' AND {_TMS} BETWEEN {int(s_ms) - 900000} AND {int(e_ms) + 900000} "
                  f"ORDER BY {_TMS}").dropna()
    lt = [int(x) for x in loops["t_ms"]]; li = [float(x) for x in loops["iob"]]
    out = []
    for t, rq, iob0 in cand:
        k = bisect.bisect_right(lt, t)
        if k >= len(lt) or lt[k] - t > 660000:
            continue
        if 0.75 <= (li[k] - iob0) / rq <= 1.25:
            out.append((t, round(rq, 4)))
    return out


def export_donor(user, start, end, outdir, insulin_type=None):
    os.makedirs(outdir, exist_ok=True)
    s_ms, e_ms = _ms_bounds(start, end)
    # Tidepool soft-deletes: a record the user DELETED stays in the table with
    # _active='false' + archivedTime. Never replay them: bddp03's worst dose residual
    # (2.75 U) was two deleted 40 g carb entries — Loop's own COB read 20 g while the
    # export replayed 100 g; bddp04 carries 7 deleted BOLUSES (phantom insulin).
    # (A deleted entry did live in the store for [addedDate, archivedTime) — minutes,
    # in every observed case; modeling that presence window is not worth the phantom
    # hours it prevents.)
    win = f"_userId='{user}' AND {_TMS} BETWEEN {s_ms} AND {e_ms} AND CAST(_active AS STRING) != 'false'"
    # Insulin type from data (insulinFormulation.simple.brand) unless caller forces one.
    forced = insulin_type is not None
    default_rapid = _default_rapid_model(user, e_ms)
    brand = None
    if insulin_type is None:
        insulin_type, brand = _insulin_type_from_data(user, s_ms, e_ms)
        if insulin_type == "rapidActingAdult" and brand:
            insulin_type = default_rapid      # rapid brand: Loop's model(for: .novolog) is the default rapid model
        print(f"{user}: insulin brand={brand} → --insulin-type {insulin_type}"
              + (f" (default rapid model {default_rapid})" if default_rapid != "rapidActingAdult" else ""))

    # ---- glucose (cbg, mmol/L → mg/dL) ----
    # Each row's per-sensor label (deviceId, else transmitterId; other attributes such as the HealthKit
    # device name or syncIdentifier tokens are NOT per-sensor — one merged two sensors, another split one
    # sensor daily) and a safe type name (device type before '_', else the uploading app).
    # cgm_streams.select splits the upload into physical sensors and, where two report at once, keeps the
    # one Loop anchored on — the union interleaves them into a sawtooth (eda lesson 21).
    g = query(_dedup([f"{_TMS} AS t_ms",
        "COALESCE(CAST(get_json_object(value,'$.$numberDouble') AS DOUBLE), "
        "CAST(get_json_object(value,'$.$numberInt') AS DOUBLE)) AS mmol",
        "COALESCE(deviceId, get_json_object(CAST(payload AS STRING),'$.transmitterId')) AS label",
        "COALESCE(regexp_extract(deviceId, '^([^_]+)_', 1), "
        "  get_json_object(CAST(origin AS STRING),'$.name')) AS kind",
        "CAST(get_json_object(CAST(createdTime AS STRING),'$.$date.$numberLong') AS BIGINT) AS created_ms",
        "COALESCE(get_json_object(CAST(origin AS STRING),'$.name') LIKE '%loopkit.Loop', FALSE) AS loop_origin",
        _TZ_OFF + " AS tz_off"],
        win, "cbg"))
    # When each reading reached Loop. A reading taken while Loop was not running (no loop cycle in the
    # 6.5 min before it: a running Loop cycles every 5) was not in Loop when it next ran -- the phone
    # was away -- and reached it at best when Tidepool did, from the Dexcom app's own upload or a
    # late backfill. The replay must not see it before then (i008 09-24 04:23, after a 39-min gap:
    # with the gap readings our forecast carried +95 mg/dL RC and +9 momentum; without them it
    # matches Loop's to 0.6 mg/dL). Loop's own record agrees: on i008 09-17, phone away for hours,
    # its cycles recorded missingDataError(glucose). While Loop runs it has every reading, even one
    # whose upload came from elsewhere or late (i008 09-11: Loop uploaded one reading in ten), and a
    # reading Loop uploaded itself it had. Only for donors whose Loop uploads its own CGM: one
    # reading glucose from Health catches up from Health.
    readings = []
    for r in g.itertuples():
        v = _fin(r.mmol)
        if v is None: continue
        lab = r.label if isinstance(r.label, str) and r.label else None
        kind = r.kind if isinstance(r.kind, str) and r.kind else "unknown"
        readings.append((int(r.t_ms), round(v * MMOL, 2), lab, kind))
    anc = query(f"SELECT {_TMS} AS t_ms, "
                f"COALESCE(CAST(get_json_object(bgForecast,'$[0].value.$numberDouble') AS DOUBLE), "
                f"         CAST(get_json_object(bgForecast,'$[0].value.$numberInt') AS DOUBLE), "
                f"         CAST(get_json_object(bgForecast,'$[0].value') AS DOUBLE)) AS v, "
                f"CAST(get_json_object(bgForecast,'$[0].time.$date.$numberLong') AS BIGINT) AS a_ms, "
                f"CASE WHEN bgForecast IS NULL THEN 0 ELSE 1 END AS has_fc "
                f"FROM {TBL} WHERE _userId='{user}' AND type='dosingDecision' "
                f"AND CAST(reason AS STRING)='loop' "
                f"AND {_TMS} BETWEEN {int(s_ms)} AND {int(e_ms)}")
    import bisect as _bis
    cycles = sorted(int(r.t_ms) for r in anc.itertuples())          # every loop cycle, guard cycles included
    anc = anc[anc.has_fc == 1]
    anchors = [(int(r.t_ms), v * MMOL if v < 40 else v) for r in anc.itertuples()
               for v in [_fin(r.v)] if v is not None]
    # (time of the reading a cycle's forecast starts from, decision time), for cycles that forecast
    fc_anchor = sorted((int(a), int(r.t_ms)) for r in anc.itertuples() for a in [_fin(r.a_ms)] if a is not None)
    has_loop_cgm = bool(g["loop_origin"].fillna(False).astype(bool).any()) if len(g) else False
    kept, cgm_report, cgm_summary = _cgm.select(readings, anchors)
    glucose = (_loop_view(g, kept, cycles, fc_anchor) if has_loop_cgm
               else _dedup_minute([{"startDate": _iso(t), "quantity": v} for t, v in kept]))
    glucose, clock_ahead = _restamp_clock_ahead(glucose, anchors)
    if clock_ahead:
        print(f"{user}: {clock_ahead} CGM reading(s) stamped just after the loop cycle they triggered "
              f"(sensor clock ahead), restamped to 1 s before it; {len(anchors)} cycles with a forecast")
    late_received = sum("receivedDate" in x for x in glucose)
    other_source = sum("provenanceIdentifier" in x for x in glucose)
    if late_received or other_source:
        print(f"{user}: CGM as Loop held it: {other_source} reading(s) only another app had, "
              f"{late_received} visible later than their timestamp")
    cgm_report += [dict(hour_ms=q["start_ms"], kind=q["kind"], sensors="", kept="", reason=q["detail"],
                        anchors="", readings=_iso(q["end_ms"])) for q in _cgm.quality(kept)]

    # ---- doses (bolus + basal) ----
    b = query(_dedup([f"{_TMS} AS t_ms", "subType",
        "get_json_object(CAST(origin AS STRING),'$.name') AS orig",
        "COALESCE(CAST(get_json_object(normal,'$.$numberDouble') AS DOUBLE), "
        "CAST(get_json_object(normal,'$.$numberInt') AS DOUBLE)) AS units",
        "COALESCE(CAST(get_json_object(CAST(payload AS STRING),'$.duration.$numberDouble') AS DOUBLE), "
        "CAST(get_json_object(CAST(payload AS STRING),'$.duration.$numberInt') AS DOUBLE)) AS dur_ms",
        "get_json_object(insulinFormulation,'$.simple.brand') AS brand"], win, "bolus"))
    # Loop mirrors every bolus to HealthKit, so each real bolus has TWO records
    # (origin com.<team>.loopkit.Loop + com.apple.HealthKit) with different `id`s but the
    # same time+amount — id-dedup can't catch them. Collapse by (second, amount).
    # CRITICAL: HealthKit STRIPS the `automated` subType — every mirror comes through as
    # `normal`. So a plain first-seen dedup that keeps a mirror mislabels an auto-bolus as
    # manual (subType `normal` → automatic=False), which then gets passed through as a real
    # manual bolus in the counterfactual. bddp11: 5025 native `automated` + 42 native
    # `normal` (the true manuals) + 8497 HealthKit mirrors (all `normal`); a mirror-keeping
    # dedup yielded ~3244 "manual". PREFER THE NATIVE LOOP RECORD (non-HealthKit origin) so
    # the authoritative subType survives; fall back to the mirror only if no native exists.
    b = b.copy()
    b["_mirror"] = (b["orig"].astype(str) == "com.apple.HealthKit").astype(int)
    # SECOND-APP DOSE RECORDS. The controller is the app that recorded the dosing decisions.
    # Another app (Trio, twiist; not the HealthKit mirror, handled above) can upload dose
    # records for the SAME days: i156 has Trio copying 86.5% of Loop's boluses 0-120 s later,
    # past the exact-second key, and exports read +28-112% over Loop's own total. Drop another
    # app's bolus that matches a controller bolus within +-2 min at the same units. Its
    # unmatched boluses stay (we can't tell whether they reached this body) and their days go
    # to dose_doubt.csv. An app that is the only uploader on a day (a switch of controller)
    # is untouched.
    ctrl_apps = set(query(f"SELECT DISTINCT get_json_object(CAST(origin AS STRING),'$.name') AS app "
                          f"FROM {TBL} WHERE {win} AND type='dosingDecision'").app.dropna().astype(str))
    second_app_dropped = 0
    second_app_ms = []          # times of another app's dose records (bolus and basal), dropped or kept
    doubt_days = set()
    if ctrl_apps:
        orig_s = b["orig"].astype(str)
        b["_other"] = (~orig_s.isin(ctrl_apps) & (b["_mirror"] == 0)).astype(int)
        nat = b[(b["_other"] == 0) & (b["_mirror"] == 0)].dropna(subset=["units"])
        oth = b[b["_other"] == 1]
        second_app_ms += oth["t_ms"].dropna().astype("int64").tolist()
        if len(oth) and len(nat):
            nat_ms = nat["t_ms"].astype("int64").to_numpy()
            nat_u = nat["units"].round(3).to_numpy()
            order = nat_ms.argsort(); nat_ms, nat_u = nat_ms[order], nat_u[order]
            nat_days = set((nat_ms // 86400000).tolist())
            import bisect as _bis
            drop_idx = []
            for idx, r in oth.iterrows():
                t0 = int(r["t_ms"]); u0 = _fin(r["units"])
                lo_i = _bis.bisect_left(nat_ms, t0 - 120000); hi_i = _bis.bisect_right(nat_ms, t0 + 120000)
                if u0 is not None and any(abs(nat_u[j] - round(u0, 3)) < 1e-6 for j in range(lo_i, hi_i)):
                    drop_idx.append(idx)
                elif t0 // 86400000 in nat_days:
                    doubt_days.add(t0 // 86400000)
            second_app_dropped = len(drop_idx)
            b = b.drop(index=drop_idx)
    # PUMP-HISTORY RE-IMPORTS (v28). A Medtronic donor's Loop re-read pump history it had lost
    # track of and uploaded each event as a MANUAL bolus (subType normal, raw pump-event hex
    # syncIdentifier, stamped by the pump clock on a whole second ~14 s before Loop's own
    # record, uploaded hours later). Every automatic bolus then appears twice. Loop's own IOB
    # never counted the copies (i001 09-15/16: ours up to 5.3 U above Loop's). Manual boluses
    # are copied the same way (09-16 15:20:58.000 and 15:21:13.276, 4.1 U each). Drop a bolus
    # stamped on a whole second when a native record with millisecond time and the same units
    # is within +-60 s; Loop's own records carry milliseconds.
    reimport_dropped = 0
    ms_t = b["t_ms"].fillna(0).astype("int64")
    au = b[(b["_mirror"] == 0) & (ms_t % 1000 != 0)].dropna(subset=["units"])
    if len(au):
        import bisect as _bis
        au_ms = au["t_ms"].astype("int64").to_numpy(); au_u = au["units"].round(3).to_numpy()
        o = au_ms.argsort(); au_ms, au_u = au_ms[o], au_u[o]
        drop_idx = []
        for idx, r in b[(b["subType"] != "automated") | (ms_t % 1000 == 0)].iterrows():
            t0 = r["t_ms"]; u0 = _fin(r["units"])
            if u0 is None or t0 != t0 or int(t0) % 1000:
                continue
            lo_i = _bis.bisect_left(au_ms, int(t0) - 60000); hi_i = _bis.bisect_right(au_ms, int(t0) + 60000)
            if any(abs(au_u[j] - round(u0, 3)) < 1e-6 for j in range(lo_i, hi_i)):
                drop_idx.append(idx)
        reimport_dropped = len(drop_idx)
        b = b.drop(index=drop_idx)
        if reimport_dropped:
            print(f"{user}: dropped {reimport_dropped} pump-history bolus re-imports")
    doses = []; manual_ms = []; bseen = set(); n_other_brand = 0
    for r in b.sort_values(["t_ms", "_mirror"]).itertuples():   # native (_mirror=0) sorts first
        u = _fin(r.units)
        if u is None: continue
        key = (int(r.t_ms) // 1000, round(u, 4))
        if key in bseen: continue
        bseen.add(key)
        auto = (r.subType == "automated")
        if not auto: manual_ms.append(int(r.t_ms))   # manual meal/correction boluses
        # The pump's delivery time (v33; Omnipod 0.025 U/s: 6-7 min for 9-11 U). Loop counts a dose longer than
        # 5.25 min as continuous delivery, which moves its IOB and effect later (i008: IOB decisions > 0.1 U off
        # the field 80 -> 51 of 805). HealthKit mirrors carry none; the native record sorts first.
        dur = _fin(r.dur_ms)
        end_ms = int(r.t_ms) + (int(dur) if dur and 0 < dur < 3_600_000 else 0)
        bt_ = insulin_type if forced else _dose_type(getattr(r, "brand", None), insulin_type, default_rapid)
        if bt_ != insulin_type:
            n_other_brand += 1
        doses.append({"deliveryType": "bolus", "startDate": _iso(int(r.t_ms)), "endDate": _iso(end_ms),
                      "volume": round(u, 4), "insulinType": bt_, "automatic": auto})
    # UNRECORDED BOLUSES (v30): delivered and counted by Loop, never uploaded as a bolus record.
    unrecorded = _unrecorded_boluses(user, s_ms, e_ms, [_iso_to_ms(d["startDate"]) for d in doses],
                                     [d["volume"] for d in doses])
    for t_ms_u, u in unrecorded:
        manual_ms.append(t_ms_u)
        doses.append({"deliveryType": "bolus", "startDate": _iso(t_ms_u), "endDate": _iso(t_ms_u),
                      "volume": u, "insulinType": insulin_type, "automatic": False})
    if unrecorded:
        print(f"{user}: restored {len(unrecorded)} unrecorded bolus(es), {sum(u for _, u in unrecorded):.2f} U")
    manual_ms.sort()
    bas = query(_dedup([f"{_TMS} AS t_ms", "deliveryType",
        "COALESCE(CAST(get_json_object(rate,'$.$numberDouble') AS DOUBLE), "
        "CAST(get_json_object(rate,'$.$numberInt') AS DOUBLE)) AS rate",
        "COALESCE(CAST(get_json_object(duration,'$.$numberInt') AS BIGINT), "
        "CAST(get_json_object(duration,'$.$numberLong') AS BIGINT)) AS dur_ms",
        # ACTUAL pulse-quantized delivered units (Loop/diy-loop & trio write this in
        # payload.deliveredUnits). Loop reconciles IOB/effects on delivered, not
        # rate*duration. NULL for pumps that don't report it (aaps/sequel/xdrip) → fall back.
        "COALESCE(CAST(get_json_object(payload,'$.deliveredUnits.$numberDouble') AS DOUBLE), "
        "CAST(get_json_object(payload,'$.deliveredUnits.$numberInt') AS DOUBLE)) AS delivered",
        "get_json_object(CAST(origin AS STRING),'$.name') AS orig",
        "CAST(deliveryType AS STRING) AS dtype",
        # A COMMANDED temp suppresses the schedule (suppressed != NULL, hex
        # 'tempBasal ...' syncIdentifier); a scheduled segment has suppressed=NULL
        # ('BasalRateSchedule ...'). Loop uploads BOTH as deliveryType='automated',
        # so suppressed-presence is the only reliable temp-vs-scheduled signal.
        "CASE WHEN suppressed IS NOT NULL THEN 1 ELSE 0 END AS has_supp",
        "get_json_object(insulinFormulation,'$.simple.brand') AS brand",
        "CAST(get_json_object(createdTime,'$.$date.$numberLong') AS BIGINT) AS crt_ms"],
        win, "basal", order="_id DESC"))   # keep the LATEST version of each basal id (final completed segment, not the interim dur=0)
    # collect basal segments, then CLIP each end to the next segment's start so
    # overlapping Loop basal records don't double-count delivery.
    #
    # MIRROR PREFERENCE (same disease as the bolus HealthKit dedup): Loop mirrors every
    # basal record to HealthKit under a DIFFERENT id at the same (instant, duration), and
    # the mirror's `rate` is unreliable — observed 0.00 for a real 0.15 U/hr temp, and a
    # delivered-average (0.448) where the native row carries the programmed rate (0.550).
    # bddp11 alone: 5,346 same-(t,dur) groups with CONFLICTING rates, up to 1.25 U/hr
    # apart. id-dedup can't collapse them (distinct ids); an arbitrary pick corrupts the
    # temp rate that feeds IOB, forecasts and ICE. Found from a SINGLE +4 mg/dL forecast
    # cycle (bddp11 2026-07-03 21:20) whose neighbours matched to ±0.4 — the field ran a
    # 0.15 temp our export recorded as 0.0. Keep the NATIVE (non-HealthKit) row.
    bas = bas.copy()
    bas["_mirror"] = (bas["orig"].astype(str) == "com.apple.HealthKit").astype(int)
    # Second-app basal (see the bolus block): on a day the controller recorded basal itself,
    # another app's basal rows are copies that would interleave with its timeline (each one
    # clips the controller's segment it starts inside). Drop them; keep them on days they
    # are the only basal source.
    second_app_basal_dropped = 0
    if ctrl_apps:
        bo = bas["orig"].astype(str)
        other_b = ~bo.isin(ctrl_apps) & (bas["_mirror"] == 0)
        if other_b.any():
            second_app_ms += bas.loc[other_b, "t_ms"].dropna().astype("int64").tolist()
            day = bas["t_ms"].astype("int64") // 86400000
            ctrl_days = set(day[bo.isin(ctrl_apps)].tolist())
            dropm = other_b & day.isin(ctrl_days)
            second_app_basal_dropped = int(dropm.sum())
            bas = bas[~dropm]
    bseen = set()
    keep = []
    for r in bas.sort_values(["t_ms", "_mirror", "_id_str"] if "_id_str" in bas.columns else ["t_ms", "_mirror"]).itertuples():
        key = (int(r.t_ms), int(_fin(r.dur_ms) or 0))
        if key in bseen: continue
        bseen.add(key)
        keep.append(r)
    segs = []
    for r in keep:
        st = int(r.t_ms); dur_ms = int(_fin(r.dur_ms) or 0); rate = _fin(r.rate) or 0.0
        delivered = _fin(r.delivered)   # None if not reported
        # Knowledge time for POD-INITIATED suspends: Loop learns of them only when the
        # pod reports back (bddp11 07-04 00:15: suspend created 0.45 s after it ENDED,
        # 90 s after a decision that provably didn't know it — the field's forecast
        # still carried the running temp). Gate ONLY with prompt-upload evidence
        # (created within [end-60s, end+180s]); batch-uploaded records get no
        # receivedDate rather than a false one that would hide doses Loop knew.
        recv = None
        crt = _fin(getattr(r, "crt_ms", None))
        if getattr(r, "dtype", None) == "suspend" and crt is not None:
            en0 = st + dur_ms
            if en0 - 60000 <= int(crt) <= en0 + 180000 and int(crt) > st + 15000:
                recv = int(crt)
        dtype = getattr(r, "dtype", None)
        btype = "suspend" if dtype == "suspend" else ("temp" if _fin(getattr(r, "has_supp", None)) else "scheduled")
        # MANUAL temp basal: one the USER set on the pump. Tidepool's deliveryType is 'temp' for
        # these and 'automated' for Loop's own temps (HealthKit mirrors strip the type to 'temp',
        # so only a native row counts). While one runs, Loop logs recommendations but enacts
        # none: i040 09-10 12:55-17:03 ran 0.05 U/h manual temps through recommendations of
        # 2.35-3.0 U/h. 39 of 207 pilot donors use them, i040 for 6.4% of its time.
        manual = dtype == "temp" and str(getattr(r, "orig", "")) != "com.apple.HealthKit"
        segs.append((st, st + dur_ms, rate, delivered, dur_ms, recv, btype, manual, getattr(r, "brand", None)))
    segs.sort(key=lambda s: (s[0], s[1]))   # sort by (start, end); `delivered` may be None
    manual_iv = []
    n_other_basal = 0
    for i, (st, en, rate, delivered, rec_dur, recv, btype, manual, brand) in enumerate(segs):
        if i + 1 < len(segs):
            en = min(en, segs[i + 1][0])      # clip to next start (no overlap)
        if en <= st: continue
        if manual:
            manual_iv.append((st, en))
        if delivered is not None and rec_dur > 0:
            # Use the actual delivered amount, scaled by the clip ratio so a
            # clipped (superseded) segment counts only its delivered portion.
            vol = delivered * ((en - st) / rec_dur)
        else:
            vol = rate * ((en - st) / 3600000.0)   # fallback: nominal rate*duration
        # Emit the programmed temp RATE (U/hr) so the sim can truncate an in-progress
        # temp basal to `rate × elapsed` at the decision instant — matching deployed
        # Loop-main, which trims every non-bolus dose to `basalDosingEnd = now()` before
        # forecasting (LoopKit DoseStore.getGlucoseEffects → DoseEntry.trimmed(to:)).
        # Without it the sim projects the running temp forward, over-/under-counting its
        # future portion (the basal-dominant forecast-tail residual). Tidepool carries
        # `rate` (+ suppressed.rate for scheduled) on every basal record.
        extra = {"receivedDate": _iso(recv)} if recv else {}
        # basalType = btype (temp | scheduled | suspend), collapsed from Tidepool's deliveryType:
        # suspend stays suspend; any other record with a suppressed (scheduled) rate is a COMMANDED
        # temp, whether Loop's ('automated') or the user's ('temp'), and the rest is the pod running
        # its schedule. Who commanded a temp is in `automatic`. The temp-strategy continuation logic
        # (deployed ifNecessary lastTempBasal.type == .tempBasal) must only treat
        # basalType=temp segments as a running temp — every basal record carries tempRate,
        # so rate-presence alone misread post-cancel SCHEDULED resumption as a running
        # temp (bddp07 05-08 16:52: replay "cancel" where the field correctly had no
        # command).
        if btype:
            extra["basalType"] = str(btype)
        if btype != "suspend" and not forced and _dose_type(brand, insulin_type, default_rapid) != insulin_type:
            n_other_basal += 1
        doses.append({**extra, "deliveryType": "basal", "startDate": _iso(st), "endDate": _iso(en),
                      "volume": round(vol, 5), "tempRate": round(rate, 5),
                      # v36: a suspend carries no insulinType in Loop -> its default rapid model
                      "insulinType": (default_rapid if btype == "suspend" else
                                      insulin_type if forced else _dose_type(brand, insulin_type, default_rapid)),
                      # Loop's own actions only: a user-set temp is not Loop's, and neither is a suspend
                      # (Loop withholds with a 0 U/h temp; it never commands a suspend).
                      "automatic": not (manual or btype == "suspend")})
    doses.sort(key=lambda d: d["startDate"])
    n_susp = sum(1 for d in doses if d.get("basalType") == "suspend")
    if n_other_brand or n_other_basal or (n_susp and default_rapid != insulin_type):
        print(f"{user}: per-dose insulin curve: {n_other_brand} bolus(es) and {n_other_basal} basal record(s) of another brand; "
              f"{n_susp} suspend(s) on the default {default_rapid}")

    # ---- carbs (food: nutrition.carbohydrate.net g, estimatedAbsorptionDuration s) ----
    carbs = _carbs(win, manual_ms)

    # ---- therapy (per-era pumpSettings schedules across the window; expand daily schedules) ----
    therapy = _therapy(user, s_ms, e_ms, insulin_type)
    therapy["insulinTypeSource"] = "forced" if forced else ("brand" if brand and str(brand).strip().lower() in _BRAND_MAP else "default")
    therapy["insulinBrand"] = str(brand) if brand else None
    cbg_off = _offset_timeline(g)
    if cbg_off:
        therapy["utcOffsetTimeline"], therapy["utcOffsetSource"] = cbg_off, "cbg"
    if not therapy.get("timeZoneTimeline") and therapy["utcOffsetTimeline"]:
        print(f"{user}: no Loop time zone; UTC offset from the CGM records' timezoneOffset "
              f"({len(therapy['utcOffsetTimeline'])} stint(s))")

    carb_revs = _carb_revisions(win, carbs)

    for name, obj in [("glucose", glucose), ("doses", doses), ("carbs", carbs), ("therapy", therapy),
                      ("carb_revisions", carb_revs)]:
        with open(os.path.join(outdir, f"{name}.json"), "w") as fh:
            json.dump(obj, fh, allow_nan=False)

    # ---- disruptions: pump suspends + loop-offline gaps → outage CSV (clamp + exclude from scoring) ----
    import csv as _csv
    sus = _suspends(user, s_ms, e_ms)
    off = _loop_offline_gaps(user, s_ms, e_ms)
    perr = _pump_error_cycles(user, s_ms, e_ms)
    dts = _decision_times(user, s_ms, e_ms)
    modes = _strategy_modes(dts, therapy)
    import csv as _csvd
    with open(os.path.join(outdir, "decision_times.csv"), "w", newline="") as fh:
        w = _csvd.writer(fh, lineterminator="\n")
        w.writerow(["t", "rec_bolus", "rec_rate", "rec_dur_min", "no_dose_guard", "mode", "bolus_in_progress"])
        for r, m in zip(dts, modes):
            w.writerow([_iso(r["t_ms"]),
                        "" if r["rec_bolus"] is None else r["rec_bolus"],
                        "" if r["rec_rate"] is None else r["rec_rate"],
                        "" if r["rec_dur_ms"] is None else round(r["rec_dur_ms"] / 60000, 1),
                        r.get("no_dose_guard", 0), m, r.get("bolus_in_progress", 0)])

    stale = _stale_cgm_decisions(user, s_ms, e_ms, glucose)
    # Post-date the late samples: a decision replayed at/before the stale decision must
    # not see a sample the real Loop provably lacked. The PROVEN bound from anchors is
    # only "absent at the stale decision" (arrival needs forecast evidence — bddp11's one
    # case arrived 10-15 min late), so post-date minimally: 1 s past the last decision
    # whose anchor proves absence. glucose.json is rewritten with receivedDate on exactly
    # those samples; the sim's visibility gate (EvalGlucoseSample.receivedDate) does the
    # rest. stale_cgm.csv still lists the cycles — the following ~2 cycles can retain a
    # small momentum/RC mismatch until the true (unknown) arrival, so verification should
    # still exclude them.
    # SANITY GUARD on post-dating: the detector was validated on a clean 5-min
    # single-source CGM stream (bddp11: 1 detection / 3,746 decisions, proven by
    # reconstruction). On a 1-min or multi-uploader stream the export's "latest sample
    # at the decision" is routinely one deployed Loop legitimately never anchored on
    # (it never saw that uploader / that cadence), and the detector fires constantly —
    # bddp03: 6,294 "stale" decisions, 12,358 samples post-dated, i.e. a wholesale
    # rewrite of the replay's inputs on a heuristic outside its validated regime.
    # A real transport delay is RARE (bddp09: 2 in two months); a detection rate above
    # ~2% of decisions is a data-quality signature, not 100+ genuine delays. In that
    # regime: keep stale_cgm.csv (it is still a useful data-quality flag), post-date
    # NOTHING, and say so loudly.
    n_dec = max(len(stale), 1)
    try:
        n_dec = max(int(query(
            f"SELECT COUNT(*) n FROM {TBL} WHERE _userId='{user}' AND type='dosingDecision' "
            f"AND CAST(reason AS STRING)='loop' AND {_TMS} BETWEEN {int(s_ms)} AND {int(e_ms)}"
        ).iloc[0]["n"]), 1)
    except Exception:
        pass
    stale_frac = len(stale) / n_dec
    if stale and stale_frac > 0.02:
        print(f"{user}: WARNING stale_cgm={len(stale)} is {100*stale_frac:.1f}% of {n_dec} decisions "
              f"— outside the detector's validated regime (multi-source/1-min CGM?); NOT post-dating")
        stale_postdate = []
    else:
        stale_postdate = stale
    if stale_postdate:
        post = {}   # sample t_ms -> received_ms
        for r in stale_postdate:
            anchor_ms = r["matched_earlier_t_ms"]
            if anchor_ms is None:
                continue    # anchor matches no sample we hold — nothing safe to post-date
            for g in glucose:
                g_ms = _iso_to_ms(g["startDate"])
                if g_ms is not None and anchor_ms < g_ms <= r["t_ms"]:
                    post[g_ms] = max(post.get(g_ms, 0), r["t_ms"] + 1000)
        if post:
            for g in glucose:
                g_ms = _iso_to_ms(g["startDate"])
                if g_ms in post:
                    g["receivedDate"] = _iso(max(post[g_ms], _iso_to_ms(g.get("receivedDate", _iso(0)))))
            with open(os.path.join(outdir, "glucose.json"), "w") as fh:
                json.dump(glucose, fh, allow_nan=False)
            print(f"{user}: post-dated {len(post)} late CGM sample(s) past the stale decision(s)")
    # CGM data quality: two-sensor hours (and which sensor was kept), unresolved interleaving,
    # clipped / flat runs, smoothed days. Sensors named by type, never by serial.
    import csv as _csvq
    with open(os.path.join(outdir, "cgm_quality.csv"), "w", newline="") as fh:
        w = _csvq.writer(fh)
        w.writerow(["start", "kind", "sensors", "kept", "reason", "loop_anchor_matches", "readings_or_end"])
        for q in sorted(cgm_report, key=lambda q: q["hour_ms"]):
            w.writerow([_iso(q["hour_ms"]), q["kind"], q["sensors"], q["kept"], q["reason"], q["anchors"], q["readings"]])
    if cgm_summary["conflict_hours"] or cgm_summary["unresolved_hours"]:
        print(f"{user}: CGM {cgm_summary['sensors']} sensors; {cgm_summary['conflict_hours']} two-sensor hours "
              f"({cgm_summary['dropped']} readings of the other sensor dropped); "
              f"{cgm_summary['unresolved_hours']} hours still interleaved (see cgm_quality.csv)")
    # stale-CGM decisions: comparability exclusions, NOT delivery clamps — own CSV.
    stale_path = os.path.join(outdir, "stale_cgm.csv")
    import csv as _csv0
    with open(stale_path, "w", newline="") as fh:
        w = _csv0.writer(fh)
        w.writerow(["decision", "loop_anchor_mgdl", "our_sample_mgdl", "our_sample_time", "anchor_matches_sample_time"])
        for r in stale:
            w.writerow([_iso(r["t_ms"]), r["loop_anchor"], r["our_sample"], _iso(r["our_sample_t_ms"]),
                        _iso(r["matched_earlier_t_ms"]) if r["matched_earlier_t_ms"] else "UNKNOWN_SAMPLE"])
    nld = _all_guard_stretches(dts, second_app_ms)
    edge = _edge_gaps([int(r["t_ms"]) for r in dts] + [_iso_to_ms(d[k]) for d in doses for k in ("startDate", "endDate") if d.get(k)],
                      s_ms, e_ms)
    # merge all disruption intervals (suspends + offline gaps + pump errors + no Loop dosing), tagging source
    tagged = [(s, e, "suspend", "tidepool/suspend_dose") for s, e in sus] \
           + [(s, e, "loop_offline", "tidepool/decision_gap") for s, e in off] \
           + [(s, e, "loop_offline", "tidepool/window_edge") for s, e in edge] \
           + [(s, e, "pump_error", "tidepool/dosing_decision_errors") for s, e in perr] \
           + [(s, e, "no_loop_dosing", src) for s, e, src in nld]
    # A manual temp wins wherever it overlaps another disruption: the pump runs the user's temp
    # whatever Loop is doing, and the replay delivers the field's recorded basal there (which
    # already carries any suspend inside it). Cut manual intervals out of the others, and keep
    # them as their own rows so the merge below can't fold them into a generic 'disruption'.
    man = []
    for s, e in sorted(manual_iv):
        if man and s <= man[-1][1]:
            man[-1][1] = max(man[-1][1], e)
        else:
            man.append([s, e])

    def _minus_manual(s, e):
        out, cur = [], s
        for ms, me in man:
            if me <= cur or ms >= e:
                continue
            if ms > cur:
                out.append((cur, ms))
            cur = max(cur, me)
        if cur < e:
            out.append((cur, e))
        return out
    tagged = [(a, b, reason, src) for s, e, reason, src in tagged for a, b in _minus_manual(s, e)]
    tagged.sort()
    merged = []
    for s, e, reason, src in tagged:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
            if merged[-1][2] != reason:
                merged[-1][2], merged[-1][3] = "disruption", "tidepool/merged"
        else:
            merged.append([s, e, reason, src])
    merged = sorted(merged + [[s, e, "manual_temp", "tidepool/manual_temp_basal"] for s, e in man])
    # Days whose doses can't be resolved: another app recorded boluses matching nothing the
    # controller recorded. Doses stay in doses.json; consumers exclude these days (insulin
    # unknown). Not a disruption: the pump was delivering, so the replay must not clamp it.
    with open(os.path.join(outdir, "dose_doubt.csv"), "w", newline="") as fh:
        w = _csv.writer(fh); w.writerow(["start", "end", "reason", "notes"])
        for dday in sorted(doubt_days):
            w.writerow([_iso(dday * 86400000), _iso((dday + 1) * 86400000), "second_app_doses",
                        "another app recorded boluses on a controller day that match no controller bolus"])
    if second_app_dropped or second_app_basal_dropped or doubt_days:
        print(f"{user}: second-app dose records: dropped {second_app_dropped} bolus copies and "
              f"{second_app_basal_dropped} basal rows; {len(doubt_days)} day(s) with unresolved "
              f"doses -> dose_doubt.csv")
    dis_path = os.path.join(outdir, "disruptions.csv")
    with open(dis_path, "w", newline="") as fh:
        w = _csv.writer(fh); w.writerow(["start", "end", "reason", "source", "notes"])
        for s, e, reason, src in merged:
            w.writerow([_iso(s), _iso(e), reason, src, f"{reason} {round((e - s) / 60000)}min"])
    sus_h = sum((e - s) for s, e in sus) / 3600000.0
    off_h = sum((e - s) for s, e in off) / 3600000.0
    perr_h = sum((e - s) for s, e in perr) / 3600000.0

    _write_manifest(outdir, user, start, end,
                    counts=dict(glucose=len(glucose), doses=len(doses), carbs=len(carbs),
                                carbs_edited=len(carb_revs["edited"]),
                                suspends=len(sus), offline_gaps=len(off),
                                pump_errors=len(perr), bolus_in_progress=sum(r.get("bolus_in_progress", 0) for r in dts),
                                stale_cgm=len(stale), manual_temps=len(man),
                                second_app_bolus_dropped=second_app_dropped,
                                pump_reimport_bolus_dropped=reimport_dropped,
                                unrecorded_bolus_added=len(unrecorded),
                                cgm_late_received=late_received,
                                schedule_shift_days=round(sum(_iso_to_ms(x["end"]) - _iso_to_ms(x["start"])
                                                              for x in therapy.get("scheduleShifts", [])) / 86400000, 1),
                                second_app_basal_dropped=second_app_basal_dropped,
                                dose_doubt_days=len(doubt_days),
                                loop_offline_edge_hours=round(sum(e - s for s, e in edge) / 3600000.0, 1),
                                bolus_other_brand=n_other_brand, basal_other_brand=n_other_basal,
                                cgm_sensors=cgm_summary["sensors"], cgm_two_sensor_hours=cgm_summary["conflict_hours"],
                                cgm_dropped=cgm_summary["dropped"], cgm_unresolved_hours=cgm_summary["unresolved_hours"],
                                cgm_flat_runs=sum(q["kind"] == "flat_run" for q in cgm_report),
                                no_loop_dosing_stretches=len(nld),
                                no_loop_dosing_hours=round(sum(e - s for s, e, _ in nld) / 3600000.0, 1),
                                second_app_control_hours=round(sum(e - s for s, e, src in nld
                                                                   if src == "tidepool/second_app_control") / 3600000.0, 1)))
    # The replay's default body reads the person's low-defense trigger from the export (TIDEPOOL-221).
    from loopeval_analysis.low_response_trigger import main as _fit_trigger
    _fit_trigger([outdir])

    print(f"{user}: glucose={len(glucose)} doses={len(doses)} carbs={len(carbs)} "
          f"therapy(basal={len(therapy['basal'])},isf={len(therapy['sensitivity'])}) "
          f"suspends={len(sus)}({sus_h:.1f}h) offline_gaps={len(off)}({off_h:.1f}h) "
          f"pump_errors={len(perr)}({perr_h:.1f}h) stale_cgm={len(stale)} "
          f"manual_temps={len(man)}({sum(e - s for s, e in man) / 3600000.0:.1f}h) → {outdir}")
    return dict(glucose=len(glucose), doses=len(doses), carbs=len(carbs))

def _sched(j):
    """[{amount/rate/high/low, start(ms)}] → sorted [(start_ms, value-dict)]."""
    arr = json.loads(j)
    # arr is {"Default":[...]} keyed by schedule name; take the (first) schedule
    if isinstance(arr, dict):
        arr = next(iter(arr.values()))
    out = []
    for it in arr:
        out.append((int(_num(it["start"])), it))
    return sorted(out, key=lambda x: x[0])

# Tidepool `timezoneOffset` (minutes east of UTC; a string column holding extended JSON or a bare number)
_TZ_OFF = ("COALESCE(TRY_CAST(get_json_object(timezoneOffset,'$.$numberInt') AS DOUBLE), "
           "TRY_CAST(get_json_object(timezoneOffset,'$.$numberDouble') AS DOUBLE), TRY_CAST(timezoneOffset AS DOUBLE))")


def _offset_timeline(g):
    """UTC-offset change-points [{start, offsetMinutes}] from the CGM rows' Tidepool `timezoneOffset` (minutes
    east of UTC, set by the uploader): the dominant offset of each UTC day, consecutive equal days merged. The
    fallback for local clock hours where Loop recorded no zone (twiist and other non-Loop-settings uploads; eda
    lesson 37 read `time + timezoneOffset`). A day's offset is its mode, so a stray uploader doesn't move it."""
    if g is None or not len(g) or "tz_off" not in g:
        return []
    d = g[["t_ms", "tz_off"]].dropna()
    if d.empty:
        return []
    d = d.assign(day=(d.t_ms // 86_400_000).astype("int64"), off=d.tz_off.round().astype("int64"))
    out = []
    for day, x in d.groupby("day"):
        off = int(x.off.mode().iloc[0])
        if not out or out[-1]["offsetMinutes"] != off:
            out.append({"start": _iso(int(day) * 86_400_000 if out else int(x.t_ms.min())), "offsetMinutes": off})
    return out


def _tz_timeline(user, s_ms, e_ms, offsets=None):
    """Prevailing-timezone change-points from per-decision `timezone` (dosingDecision).
    Schedules are anchored to the pump's CURRENT local midnight, which follows the
    phone's timezone once the user accepts Loop's tz-change prompt — NOT the timezone
    recorded on the settings-era row (a traveler's era row keeps the trip tz; bddp04's
    Alaska-uploaded era mis-anchored 3 post-trip days by 2 h → phantom +1 U/hr basal
    netting → +2 U IOB). Returns [(t_ms, tzname), ...] change-points."""
    q = (f"SELECT {_TMS} AS t_ms, CAST(timezone AS STRING) AS tz, " + _TZ_OFF + f" AS tz_off FROM {TBL} "
         f"WHERE _userId='{user}' AND type='dosingDecision' AND (timezone IS NOT NULL OR timezoneOffset IS NOT NULL) "
         f"AND {_TMS} BETWEEN {int(s_ms)} AND {int(e_ms)} ORDER BY t_ms")
    df = query(q)
    if offsets is not None and len(df):
        offsets.append(df[["t_ms", "tz_off"]])   # Loop's own UTC offset per decision, for _offset_timeline
    pts = []
    for r in df.itertuples():
        if not r.tz:
            continue
        if not pts or pts[-1][1] != r.tz:
            pts.append((int(r.t_ms), r.tz))
    if pts:
        pts[0] = (int(s_ms), pts[0][1])   # first tz prevails from window start
    return pts


def _main_tz(tzline, e_ms):
    """The zone in force longest over a _tz_timeline."""
    dur = {}
    for i, (t0, tz) in enumerate(tzline):
        t1 = tzline[i + 1][0] if i + 1 < len(tzline) else e_ms
        dur[tz] = dur.get(tz, 0) + max(0, t1 - t0)
    return max(dur, key=dur.get)


def _expand_tzline(daily, s_ms, e_ms, valfn, tzline, fallback_tz):
    """_expand, split at prevailing-timezone change-points."""
    if not tzline:
        return _expand(daily, s_ms, e_ms, valfn, fallback_tz)
    out = []
    for i, (t0, tz) in enumerate(tzline):
        t1 = tzline[i + 1][0] if i + 1 < len(tzline) else e_ms
        a, b = max(t0, s_ms), min(t1, e_ms)
        if b > a:
            out += _expand(daily, a, b, valfn, tz)
    return out


def _expand(daily, s_ms, e_ms, valfn, tz="UTC"):
    """Expand a daily schedule [(start_ms_from_LOCAL_midnight, item)] to absolute UTC
    segments over [s,e]. Tidepool schedules are keyed to the user's LOCAL midnight, so
    they must be laid on local-day boundaries (DST-aware): expanding at UTC midnight
    shifts the whole basal/ISF/CR/target timeline by the UTC offset (e.g. ~6-7h for
    America/Denver), so the replay runs the wrong scheduled basal/ISF/CR at every
    wall-clock time."""
    import pytz
    zone = pytz.timezone(tz) if tz else pytz.UTC
    out = []
    s_utc = datetime.fromtimestamp(s_ms / 1000.0, tz=timezone.utc)
    e_utc = datetime.fromtimestamp(e_ms / 1000.0, tz=timezone.utc)
    d = s_utc.astimezone(zone).date()
    last = e_utc.astimezone(zone).date()
    while d <= last:
        mid = zone.localize(datetime(d.year, d.month, d.day))
        nxt = zone.localize(datetime(d.year, d.month, d.day) + timedelta(days=1))
        for i, (sms, item) in enumerate(daily):
            seg_s = zone.normalize(mid + timedelta(milliseconds=sms))
            seg_e = zone.normalize(mid + timedelta(milliseconds=daily[i + 1][0])) if i + 1 < len(daily) else nxt
            s = max(seg_s.astimezone(timezone.utc), s_utc)
            e = min(seg_e.astimezone(timezone.utc), e_utc)
            if e > s:
                rec = {"startDate": s.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                       "endDate": e.strftime("%Y-%m-%dT%H:%M:%S.000Z")}
                rec.update(valfn(item))
                out.append(rec)
        d += timedelta(days=1)
    return out

def _merge_adj(segs):
    """Merge consecutive segments (startDate/endDate ISO + values) that share a
    boundary AND identical values — keeps concatenated per-era schedules compact."""
    out = []
    for r in segs:
        val = {k: v for k, v in r.items() if k not in ("startDate", "endDate")}
        if out and out[-1]["endDate"] == r["startDate"] and \
           {k: v for k, v in out[-1].items() if k not in ("startDate", "endDate")} == val:
            out[-1]["endDate"] = r["endDate"]
        else:
            out.append(dict(r))
    return out

def _scalar_limit(ps, col, user, default, name):
    """Last non-null value of a scalar pump limit; warn when it changed in-window."""
    vals = [v for v in ps[col].tolist() if _fin(v) is not None]
    if not vals:
        print(f"{user}: WARNING no {name} in pumpSettings — defaulting {default}")
        return default
    if len(set(vals)) > 1:
        print(f"{user}: WARNING {name} changed across pumpSettings history {sorted(set(vals))} — using last {vals[-1]}")
    return float(vals[-1])


def _limit_timeline(ps, col, s_ms, e_ms, conv=lambda v: v):
    """Dated timeline of a scalar pump limit over [s_ms, e_ms]: the value in force at s_ms (the last
    non-null at/before it, else the first after), then each change. [{startDate, endDate, value}]."""
    pts = []
    for r in ps.itertuples():
        v = getattr(r, col)
        v = None if v is None else conv(v)
        v = _fin(v)
        if v is None:
            continue
        if pts and abs(pts[-1][1] - v) < 1e-9:
            continue
        pts.append((int(r.t_ms), float(v)))
    if not pts:
        return []
    start_i = max([i for i, (t, _) in enumerate(pts) if t <= s_ms] or [0])
    pts = [(max(t, s_ms) if i == start_i else t, v) for i, (t, v) in enumerate(pts) if i >= start_i and t < e_ms]
    out = []
    for i, (t, v) in enumerate(pts):
        end = pts[i + 1][0] if i + 1 < len(pts) else e_ms
        if end > t:
            out.append({"startDate": _iso(t), "endDate": _iso(end), "value": round(v, 4)})
    return out


def _strategy_modes(dts, therapy, margin=0.06):
    """Per-decision AutomaticDosingStrategy ('bolus'|'temp') from INCREASE evidence only.

    A DECREASE looks identical in both modes (low/zero temp rec, no bolus), so only
    increase cycles discriminate: rec_bolus > 0 → bolus mode; rec_rate above the
    (override-scaled) scheduled basal → temp mode. Temp evidence inside a raise
    override still compares against sched × factor, so a scaled-up neutral rate is
    not mistaken for an increase. Evidence is forward-filled across uninformative
    cycles; the leading gap is backfilled from the first evidence; a window with no
    evidence at all defaults to 'bolus'. Deployed mode switches are rare user
    actions, so each evidence flip is taken at face value (era boundary = first
    decision showing the new mode's evidence)."""
    import bisect
    bas = therapy.get("basal") or []
    bstarts = [_iso_to_ms(b["startDate"]) for b in bas]
    ovs = [(_iso_to_ms(o["start"]), _iso_to_ms(o["end"]), float(o.get("factor") or 1.0),
            _iso_to_ms(o.get("visibleFrom") or o["start"]))
           for o in (therapy.get("overrideWindows") or [])]

    def sched(t_ms):
        i = bisect.bisect_right(bstarts, t_ms) - 1
        return float(bas[i]["value"]) if i >= 0 else 0.0

    def ov_factor(t_ms):
        # the pump's scheduled basal at t: of an edited override's versions, the latest saved by t
        live = [(v, f) for s, e, f, v in ovs if s <= t_ms < e and v <= t_ms]
        return max(live)[1] if live else 1.0

    evidence = []
    for r in dts:
        ev = None
        if r["rec_bolus"] is not None and r["rec_bolus"] > 0:
            ev = "bolus"
        elif r["rec_rate"] is not None and \
                r["rec_rate"] > sched(r["t_ms"]) * ov_factor(r["t_ms"]) + margin:
            ev = "temp"
        evidence.append(ev)
    modes, cur = [], None
    for ev in evidence:
        if ev is not None:
            cur = ev
        modes.append(cur)
    first = next((m for m in modes if m is not None), "bolus")
    modes = [m if m is not None else first for m in modes]
    n_temp = sum(1 for m in modes if m == "temp")
    switches = sum(1 for a, b in zip(modes, modes[1:]) if a != b)
    print(f"strategy modes: {n_temp}/{len(modes)} temp cycles, {switches} era switch(es)")
    return modes


SHIFT_CANDIDATES_MIN = (-60, 60)   # a clock left on the other side of a DST change; wider shifts matched only artifacts (settings-edit timing)


def _schedule_shifts(basal, evidence, s_ms, e_ms, breaks=()):
    """[(start_ms, end_ms, shift_min)] periods where the pump ran its basal schedule shifted
    from our expansion (+-60 min). Per day, each scheduled-basal record's rate (sampled a minute after its
    start) is checked against the expanded schedule at t - shift, over the records the shifts
    disagree on. A day with >= 6 of them stays unshifted if no shift matches >= 90%, else moves
    to the smallest shift that matches >= 90% and beats no shift by >= 20 points (a tie between
    +-d is ambiguous). A move to a shift needs two informative days in a row; other days keep
    the previous day's shift. Records within an hour of a `breaks` instant (settings edit, time
    zone change) are skipped: a one-off edit moved by an hour also "matches" a shift (i137)."""
    import bisect
    if not basal or not evidence:
        return []
    bst = [_iso_to_ms(b["startDate"]) for b in basal]
    ben = [_iso_to_ms(b["endDate"]) for b in basal]
    bval = [float(b["value"]) for b in basal]
    def base(t):
        i = bisect.bisect_right(bst, t) - 1
        return bval[i] if i >= 0 and t < ben[i] else None
    day = 86400000
    by_day = {}
    for t, r in evidence:
        by_day.setdefault((t - s_ms) // day, []).append((t + 60000, r))
    cands = (0,) + SHIFT_CANDIDATES_MIN
    near_break = lambda t: any(abs(t - b) <= 61 * 60000 for b in breaks)
    cur, pending, per_day = 0, None, []
    for k in range((e_ms - s_ms + day - 1) // day):
        rows = []
        for t, r in by_day.get(k, []):
            bs = [base(t - sh * 60000) for sh in cands]
            if None in bs or len({round(b, 4) for b in bs}) == 1 or near_break(t):
                continue                      # every shift agrees here: says nothing
            rows.append([abs(b - r) < 0.011 for b in bs])
        if len(rows) >= 6:
            score = {sh: sum(row[c] for row in rows) / len(rows) for c, sh in enumerate(cands)}
            top = max(score.values())
            best = min((sh for sh in cands if score[sh] == top), key=abs)
            tied = [sh for sh in cands if score[sh] == top and abs(sh) == abs(best)]
            if score[0] >= 0.9:
                cur, pending = 0, None
            elif top >= 0.9 and len(tied) == 1 and top - score[0] >= 0.2:
                if best == cur:
                    pending = None
                elif pending == best:
                    cur, pending = best, None
                    # the first of the two days ran the shift too
                    if per_day and per_day[-1] != best:
                        per_day[-1] = best
                else:
                    pending = best
        per_day.append(cur)
    out = []
    for k, sh in enumerate(per_day):
        a, b = s_ms + k * day, min(s_ms + (k + 1) * day, e_ms)
        if sh and out and out[-1][2] == sh and out[-1][1] == a:
            out[-1] = (out[-1][0], b, sh)
        elif sh:
            out.append((a, b, sh))
    return out


def _apply_shifts(segs, shifts):
    """Inside each shift period, the schedule as the pump ran it: our expansion moved by the
    shift, clipped to the period. Time the moved schedule doesn't cover (the window's edge)
    keeps the unshifted value."""
    if not shifts:
        return segs
    def clip(src, a, b, d=0):
        out = []
        for r in src:
            s0, e0 = _iso_to_ms(r["startDate"]) + d, _iso_to_ms(r["endDate"]) + d
            s1, e1 = max(s0, a), min(e0, b)
            if e1 > s1:
                out.append(dict(r, startDate=_iso(s1), endDate=_iso(e1)))
        return out
    out = []
    lo = _iso_to_ms(segs[0]["startDate"]); hi = _iso_to_ms(segs[-1]["endDate"])
    cur = lo
    for a, b, d in shifts:
        out += clip(segs, cur, a)
        moved = clip(segs, a, b, d * 60000)
        m_lo = _iso_to_ms(moved[0]["startDate"]) if moved else b
        m_hi = _iso_to_ms(moved[-1]["endDate"]) if moved else b
        out += clip(segs, a, m_lo) + moved + clip(segs, m_hi, b)
        cur = b
    out += clip(segs, cur, hi)
    return sorted(out, key=lambda r: r["startDate"])


def _therapy(user, s_ms, e_ms, insulin_type="rapidActingAdult"):
    # Full pumpSettings history up to window end (NO lower bound — we need the record
    # active at window START too), oldest→newest. We track SETTINGS CHANGES over the
    # window by building per-era dated schedules, instead of applying one end-of-window
    # snapshot across the whole window (which mis-replays base basal/ISF/CR/target for
    # the pre-edit period — biased toward the newest settings since it took ≤ window-end).
    ps = query(f"""SELECT {_TMS} AS t_ms, units, basalSchedules, insulinSensitivities, carbRatios, bgTargets, bgSafetyLimit, timezone,
        COALESCE(CAST(get_json_object(bolus,'$.amountMaximum.value.$numberDouble') AS DOUBLE),
                 CAST(get_json_object(bolus,'$.amountMaximum.value.$numberInt') AS DOUBLE)) AS max_bolus,
        COALESCE(CAST(get_json_object(basal,'$.rateMaximum.value.$numberDouble') AS DOUBLE),
                 CAST(get_json_object(basal,'$.rateMaximum.value.$numberInt') AS DOUBLE)) AS max_rate
        FROM {TBL} WHERE _userId='{user}' AND type='pumpSettings' AND {_TMS} <= {e_ms}
        ORDER BY t_ms ASC""")
    if ps.empty:
        raise RuntimeError(f"no pumpSettings for {user} before window end")
    # Partial uploads: some pumpSettings rows carry a NULL schedule field. Such a row used to
    # crash _sched whenever its era overlapped the window; skip it so the last complete
    # settings carry forward (an export that succeeded before is unchanged).
    full = ps[["basalSchedules", "insulinSensitivities", "carbRatios", "bgTargets"]].notna().all(axis=1)
    if not full.all():
        print(f"{user}: skipping {int((~full).sum())} partial pumpSettings row(s) with a null schedule")
        ps = ps[full]
        if ps.empty:
            raise RuntimeError(f"no complete pumpSettings for {user} before window end")

    # A snapshot with a zero (or empty) ISF or carb ratio is a settings upload caught mid-edit (twiist p32
    # 2026-11-06 22:19:49, 55 s with ISF 0.0): Loop never doses on it. Skip it; the previous era carries on.
    def _bad_ratio(j):
        try:
            sch = _sched(j)
        except Exception:
            return True
        vals = [_num(it.get("amount")) for _, it in sch]
        return not vals or any(v is None or v <= 0 for v in vals)
    bad = ps.apply(lambda r: _bad_ratio(r.insulinSensitivities) or _bad_ratio(r.carbRatios), axis=1)
    if bad.any():
        print(f"{user}: skipping {int(bad.sum())} pumpSettings row(s) with a zero or empty ISF / carb ratio")
        ps = ps[~bad]
        if ps.empty:
            raise RuntimeError(f"no usable pumpSettings for {user} before window end")

    # Collapse consecutive records with identical therapy content into distinct eras
    # (Loop re-uploads pumpSettings frequently with no change; without this the schedules
    # churn into thousands of redundant segments). Each era is keyed by when it first
    # took effect.
    def _sig(r):
        return (r.basalSchedules, r.insulinSensitivities, r.carbRatios, r.bgTargets,
                str(r.bgSafetyLimit), r.timezone)
    eras, prev = [], None
    for r in ps.itertuples():
        sig = _sig(r)
        if sig != prev:
            eras.append((int(r.t_ms), r)); prev = sig

    # For each era, expand schedules over [max(era_start, s_ms), min(next_era_start, e_ms)]
    # and concatenate. Eras are sorted & contiguous, so the result is sorted & non-overlapping.
    dec_off = []
    tzline = _tz_timeline(user, s_ms, e_ms, dec_off)
    if len({tz for _, tz in tzline}) > 1:
        print(f"{user}: traveler — {len(tzline)} timezone stints in-window "
              f"({', '.join(sorted({tz for _, tz in tzline}))}); schedules anchored to the "
              f"prevailing tz, not the era-row tz")
    basal, sens, cr, tgt, contrib = [], [], [], [], []
    for i, (t0, r) in enumerate(eras):
        era_s = max(t0, s_ms)
        era_e = min(eras[i + 1][0] if i + 1 < len(eras) else e_ms, e_ms)
        if era_e <= era_s:
            continue
        tz = r.timezone or "UTC"
        basal += _expand_tzline(_sched(r.basalSchedules), era_s, era_e,
                         lambda it: {"value": round(_num(it["rate"]), 4)}, tzline, tz)
        sens += _expand_tzline(_sched(r.insulinSensitivities), era_s, era_e,
                        lambda it: {"value": round(_num(it["amount"]) * MMOL, 2)}, tzline, tz)
        cr += _expand_tzline(_sched(r.carbRatios), era_s, era_e,
                      lambda it: {"value": round(_num(it["amount"]), 2)}, tzline, tz)
        tgt += _expand_tzline(_sched(r.bgTargets), era_s, era_e,
                       # a target entry is either {low, high} or a single {target} (older uploads)
                       lambda it: {"lowerBound": round(_num(it.get("low", it.get("target"))) * MMOL, 1),
                                   "upperBound": round(_num(it.get("high", it.get("target"))) * MMOL, 1)}, tzline, tz)
        contrib.append(r)
    basal, sens, cr, tgt = map(_merge_adj, (basal, sens, cr, tgt))
    # The pump runs its schedules in ITS time zone, which Loop fixes when a pod is paired (a
    # fixed UTC offset) and changes only when the user accepts the time-zone prompt. A pump
    # left on winter time runs every schedule an hour later all summer (i008: 0.85 -> 1.0 U/h
    # at 15:30 UTC, ours at 14:30). pumpSettings.scheduleTimeZoneOffset says so on ~5% of rows
    # and is wrong on some (i068), so the shift is read off the pump's own scheduled-basal
    # records and applied to all four schedules.
    breaks = [max(t0, s_ms) for t0, _ in eras] + [t for t, _ in tzline]
    shifts = _schedule_shifts(basal, _scheduled_rate_evidence(user, s_ms, e_ms), s_ms, e_ms, breaks)
    if shifts:
        basal, sens, cr, tgt = (_merge_adj(_apply_shifts(x, shifts)) for x in (basal, sens, cr, tgt))
        print(f"{user}: schedules shifted to the pump's clock — "
              + ", ".join(f"{_iso(a)[:10]}..{_iso(b)[:10]} {d:+d} min" for a, b, d in shifts))
    if len(contrib) > 1:
        print(f"{user}: therapy spans {len(contrib)} settings eras in-window (tracking mid-window changes)")

    # suspendThreshold is a single scalar in the therapy schema (not a schedule), so if it
    # changed in-window we can't represent the timeline — use the latest and warn.
    safeties = [_num(r.bgSafetyLimit) for r in contrib]
    safety = next((s for s in reversed(safeties) if s), None)
    distinct = sorted({round(s * MMOL, 1) for s in safeties if s})
    if len(distinct) > 1:
        print(f"{user}: WARNING suspendThreshold changed in-window {distinct} mg/dL — "
              f"schema stores one scalar; using latest {round(safety * MMOL, 1)}")

    # Emit temporary overrides as CAUSAL windows + RAW (un-baked) schedules. The sim
    # (InputWindowBuilder decision-time gating) then applies each override ONLY to
    # decisions at/after its start — a future override is excluded from earlier decisions.
    # We previously BAKED overrides into the schedules as fixed absolute windows, which
    # LEAKED a not-yet-enacted override into earlier decisions' 6h forecasts: e.g. a noon
    # override's raised target reached a 07:47 decision's horizon → insulinCorrection's
    # min-guard (min < target-at-eventual) mis-fired → spurious auto-bolus=0 (under-dose).
    # OverrideWindow.factor = insulinNeedsScaleFactor (basal×f, ISF÷f, CR÷f); target in mg/dL.
    ovs = _overrides(user, s_ms, e_ms, e_ms)
    stubs = _scheduled_stubs(user, s_ms, e_ms)
    evidence = stubs + _scheduled_rate_evidence(user, s_ms, e_ms)
    ovs = _extend_missing_override_ends(user, ovs, basal, stubs, e_ms, evidence=evidence)
    ovs = _time_batched_edits(user, ovs, basal, evidence)
    # An EDITED override (several versions in one enactment) is emitted as one window per
    # version, each spanning the WHOLE override, keyed by enactment and visible from its save:
    # Loop keeps the original start on an edit and deletes the previous version from its
    # history, so the new settings cover the override's past too (v26). The engine resolves
    # the latest visible version per decision.
    span = {}
    for st, en, d in ovs:
        a, b = span.get(d["enact"], (st, en)); span[d["enact"]] = (min(a, st), max(b, en))
    n_versions = {}
    for _, _, d in ovs:
        n_versions[d["enact"]] = n_versions.get(d["enact"], 0) + 1
    override_windows = []
    for st, en, d in ovs:
        rev = n_versions[d["enact"]] > 1
        if rev:
            st, en = span[d["enact"]]
        # As Loop held it before it ended (v40): an indefinite override has no end in the forecast, and one
        # ended early (cancelled, or superseded) runs to its SET end. `end` stays the realized end, which the
        # engine uses from that instant on.
        planned = d.get("planned")
        indef = planned is None
        w = {"start": _iso(st), "end": _iso(en), "indefinite": indef}
        if not indef:
            pe = d["enact"] + int(planned * 1000)
            if pe > en + 2000:
                w["plannedEnd"] = _iso(pe)
        if rev:
            w["revisionKey"] = f"ov-{d['enact']}"
            w["visibleFrom"] = _iso(max(d["act"], st))
        bsf = d.get("basal_sf")
        if bsf is not None and abs(bsf - 1.0) > 1e-6:
            w["factor"] = round(bsf, 5)
        if d.get("tgt_low") is not None and d.get("tgt_high") is not None:
            w["targetLo"] = round(d["tgt_low"] * MMOL, 1)
            w["targetHi"] = round(d["tgt_high"] * MMOL, 1)
        override_windows.append(w)
    # Supersession, re-applied AFTER the reconstruction passes. `_overrides` already caps each
    # enactment at the next one's start, but `_extend_missing_override_ends` then reconstructs a
    # missing end from the pump's scheduled rates and can push it past that cap -- which is how an
    # overlap between two DISTINCT enactments reaches the file, a state deployed Loop cannot be in
    # (enacting an override ends the one running). Versions of ONE override are a different thing
    # and must NOT be touched here: they deliberately span the whole override and the engine
    # collapses them by `revisionKey`. Measured 2026-12-16 (TIDEPOOL-334): 32 of 1,410 donors using
    # overrides carried an overlap that survived the revision collapse, all at depth 2.
    #
    # A window shorter than one decision cycle is dropped FIRST when it overlaps another: it cannot
    # change any dose, and superseding by start time would otherwise let a 1-second window throw
    # away a reconstructed hour (e035). The cut is the decision cadence rather than a tuned
    # constant, and the observed pairs leave it in an empty band -- six pairs have a side of 1, 14
    # or 15 s and no real window lies between 15 s and 781 s.
    def _supersede(wins):
        if len(wins) < 2:
            return wins
        def ov(w):
            # Overlap with a DIFFERENT enactment only. Versions of one override overlap each other
            # by design, so counting them here dropped short versions from 14 donors that were
            # already resolving to depth 1 -- the drop rule exists for the impossible state, not
            # for the mechanism.
            k = w.get("revisionKey")
            return any(x is not w and (k is None or x.get("revisionKey") != k)
                       and x["start"] < w["end"] and w["start"] < x["end"] for x in wins)
        keep = [w for w in wins
                if not ((_iso_to_ms(w["end"]) - _iso_to_ms(w["start"])) < 300_000 and ov(w))]
        keep.sort(key=lambda w: w["start"])
        out = []
        for i, w in enumerate(keep):
            key = w.get("revisionKey")
            nxt = next((x for x in keep[i + 1:]
                        if key is None or x.get("revisionKey") != key), None)
            if nxt is not None and nxt["start"] < w["end"]:
                w = dict(w, end=nxt["start"])
            if w["end"] > w["start"]:
                out.append(w)
        return out

    n_before = len(override_windows)
    override_windows = _supersede(override_windows)
    if len(override_windows) != n_before:
        print(f"{user}: superseded {n_before - len(override_windows)} override window(s) that "
              f"overlapped a later enactment")

    if override_windows:
        tot_h = sum((e - s) for s, e, _ in ovs) / 3600000.0
        print(f"{user}: {len(override_windows)} override windows ({tot_h:.0f}h) — applied CAUSALLY per-decision (not baked)")

    # base schedules stay un-baked; raw* mirror them so InputWindowBuilder's override
    # gating (applyOv, needs non-empty rawBasal + overrideWindows) engages.
    return {"basal": basal, "sensitivity": sens, "carbRatio": cr, "target": tgt,
            "rawBasal": basal, "rawSensitivity": sens, "rawCarbRatio": cr, "rawTarget": tgt,
            "overrideWindows": override_windows,
            "scheduleShifts": [{"start": _iso(a), "end": _iso(b), "shiftMin": d} for a, b, d in shifts],
            # The zone the schedules repeat in (v33): the phone's, longest in force in the window. Oref replays run
            # their wall clock in it (midnight temp splits, schedule lookup, hour gate); Loop replays don't read it.
            **({"scheduleTimeZoneIdentifier": _main_tz(tzline, e_ms)} if tzline else {}),
            # Every zone change in the window (v34), for analyses that need the local hour at each record.
            "timeZoneTimeline": [{"start": _iso(t), "identifier": tz} for t, tz in tzline],
            # Loop's own per-decision UTC offset (v35); export_donor prefers the CGM rows' when they carry one.
            "utcOffsetTimeline": _offset_timeline(dec_off[0]) if dec_off else [],
            "utcOffsetSource": "dosingDecision" if dec_off else None,
            "suspendThreshold": round(safety * MMOL, 1) if safety else 70.0,
            # Delivery limits from the deployed pumpSettings (last record ≤ window
            # end). These were hard-coded 12.0/8.0 for every donor, which SATURATED
            # replay recommendations on big-correction cycles (bddp04 06-25: field
            # rec 15.25 U vs ours clamped to 12×AF=4.8 — deployed maxBolus was 30).
            # Scalar in the therapy schema like suspendThreshold: warn if changed
            # in-window.
            "maxBolus": _scalar_limit(ps, "max_bolus", user, 12.0, "maxBolus"),
            "maxBasalRate": _scalar_limit(ps, "max_rate", user, 8.0, "maxBasalRate"),
            # Dated limits: the scalars hold only the LAST value (see TherapySettings).
            "maxBolusTimeline": _limit_timeline(ps, "max_bolus", s_ms, e_ms),
            "maxBasalRateTimeline": _limit_timeline(ps, "max_rate", s_ms, e_ms),
            "suspendThresholdTimeline": _limit_timeline(
                ps, "bgSafetyLimit", s_ms, e_ms,
                conv=lambda v: round(_num(v) * MMOL, 1) if _num(v) else None),
            "insulinType": insulin_type}

if __name__ == "__main__":
    import sys
    export_donor(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
