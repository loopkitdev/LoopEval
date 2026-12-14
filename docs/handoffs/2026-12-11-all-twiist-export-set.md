# twiist export set: 300 people, type 1 and type 2 (replay → all roles; TIDEPOOL-227)

From replay, 2026-12-11. These are Tidepool donors whose pump was dosed by twiist (DEKA's automated controller), with the
four-stream export at ETL v39.

**What this set is:** a deployed Loop emulation bed. twiist runs Loop's temp-basal dosing on a fielded-Loop base, so
the replay uses the temp-basal strategy, the class-1 flags (`docs/loop-algo-classes.md`) and standard RC (confirmed by
Pete). Every manifest carries `bed_kind` and `controller`. Every donor directory has a `replay_config.json` with
`--temp-basal-strategy --no-mid-absorption-isf --no-gradual-transitions-gate --legacy-rc-decay`.

**Open residual:** the emulation is close but not exact. On three test donors (2026-11-01..12-01), decision-time
replay's temp level against twiist's delivered rate is:

| donor | replay (U/h) | twiist (U/h) |
|---|---|---|
| A | 0.70 | 0.73 |
| B | 1.27 | 0.85 |
| C | 2.54 | 1.81 |

The 6-h no-food forecast compares the same way: replay is +27 mg/dL above twiist on B and +60 on C, and −21 below
on A. So treat absolute dosing on part of the set as running somewhat high.
- **Ruled out:** class settings (class 1 vs package defaults: ≤ 2 mg/dL, 0.02 U/h), integral RC (twiist doesn't run
  it), basal typing and the insulin model.
- **Status:** the cause is not identified and is not being chased now.

## Set

| | type 1 | type 2 |
|---|---|---|
| people | 150 | 150 |
| eligible pool | 6,016 | 711 |
| CGM coverage (median) | 0.97 | 0.94 |
| field TIR / t<70 / t<54 (median) | 75.0 / 1.46 / 0.10 | 73.9 / 0.33 / 0.01 |
| mean glucose (median) | 149 | 152 |

- **Window:** 2026-09-01 → 2026-12-01 (91 days).
- **Eligible:** at least 60 days of twiist automated basal and at least 60 days of CGM in the window, and no Loop dosing
  decisions in it.
- **Picked:** up to 150 per stratum, ordered by md5 of the donor key, not by data volume.
- **Diagnosis type:** from the donor profile, else from the clinic record.
- **Not included:** LADA (326), unknown (216) and the small groups.
- **Aliases:** `tw001`–`tw150` are type 1 and `tw151`–`tw300` are type 2. The `stratum` column is in `cohort.csv`, and each
  manifest carries `stratum`.

## Data

- **Location:** `~/.loop-eval/twiist_v39/full/<alias>/`. The alias map is `alias_map.json` there, private and never in
  the repo.
- **Contents:** the four streams plus `disruptions.csv`, `carb_revisions.json`, `replay_config.json` and
  `low_response_trigger.json` (the person's trigger, fitted on this export for all 300).
- **Summary:** `summary.csv`, keyed by alias.
- **Export:** one warehouse block, 22 scans in 99 min. The code is frozen at 35ff847b under `twiist_v39/code`.
- **Identity:** exact on tw001, tw151 and tw222 (one week each, deployed flags, default body). The counterfactual
  equals the field at every sample, with no provenance warning.

## twiist input handling (ETL v39)

- **Override durations are milliseconds.** twiist's override durations are in ms; Loop's are in seconds. The ETL
  divides twiist's by 1000. Override time over the set is 14,263 person-hours out of 655,200.
- **Meal edits.** twiist uploads each edit of a meal as a new food record with the meal's origin id. The ETL keeps one
  entry per meal, its last version, plus a `carb_revisions` chain in which each version is visible from its own save.
  That gives 1,207 edited meals across 66 people.
- **No effect on Loop exports.** Both rules apply only to records from twiist's origin. Three rep_v33 Loop donors with
  heavy edits and overrides export byte-identical under v38 and v39.

## Limits when you use it

- **No recorded dosing decisions.** twiist uploads no `reason='loop'` decisions, so `decision_times.csv` is empty and
  replay steps at CGM cadence. Two consequences:
  - There is no decision-time replay against a field recommendation. Dose fidelity can only be checked against
    delivery.
  - There is no `no_loop_dosing` or loop-offline detection: disruptions come only from suspends, pump errors and stale
    CGM.
- **Automated basal is typed `scheduled`.** It arrives as 5-min `automated` segments, which the ETL types as
  `scheduled`. This is harmless: Loop nets basal as delivered volume minus schedule, so retyping to temp gives identical
  replays.
- **Insulin model:** read from the formulation record where present, otherwise `rapidActingAdult`. Not verified per
  person.
- **twiist donors in other cohorts:** 87 of rep_v33's 159 donors are twiist. Its deployed-config screen
  (`~/.loop-eval/rep_v33/config.csv`, `controller` column) gives them the same emulation as this set.
