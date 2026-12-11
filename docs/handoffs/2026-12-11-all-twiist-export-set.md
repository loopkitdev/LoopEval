# twiist export set: 300 people, type 1 and type 2 (replay → all roles; TIDEPOOL-227)

From replay, 2026-12-11. These are Tidepool donors whose pump was dosed by twiist (DEKA's automated controller), with the
four-stream export at ETL v38.

**What this set is:** observed outcomes on twiist, plus counterfactuals in which stock Loop does the dosing.

**What it is not:** a deployed-config bed. We have not identified twiist's controller. Its uploaded forecast rises with
no insulin on board, and stock Loop doses about twice what twiist delivers. So a replay here is never "twiist, faithfully
reproduced". The algorithm is not being identified on this card. Every manifest carries `bed_kind` and
`controller` fields saying so.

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

- **Location:** `~/.loop-eval/twiist_v38/full/<alias>/`. The alias map is `alias_map.json` there, private and never in
  the repo.
- **Contents:** the four streams plus `disruptions.csv` and `low_response_trigger.json`, the person's trigger, fitted for
  all 300.
- **Summary:** `summary.csv`, keyed by alias.
- **Export:** one warehouse block, 22 scans in 73 min. The code is frozen at 7052cf2f under `twiist_v38/code`, and
  `pick_cohort.py` and `export.py` are next to it.
- **Identity:** exact on the default body, with the counterfactual equal to the field at every sample, on tw001, tw151 and
  tw222 (one week each).

## Limits when you use it

- **No recorded dosing decisions.** twiist uploads no `reason='loop'` decisions, so `decision_times.csv` is empty and
  replay falls back to CGM cadence. Two consequences:
  - There is no decision-time replay against a field recommendation.
  - There is no `no_loop_dosing` or loop-offline detection: disruptions come only from suspends, pump errors and stale
    CGM.
- **Automated basal is typed `scheduled`.** It arrives as 5-min `automated` segments, which the ETL types as
  `scheduled`. Volumes are correct, and IOB agrees with twiist's own uploaded IOB (median |Δ| about 0.1 U on 3 test
  donors), so the fix is not urgent.
- **Overrides:** several people run target-only overrides for long stretches. These are baked in as usual.
- **Insulin model:** read from the formulation record where present, otherwise `rapidActingAdult`. Not verified per
  person.
- **Counterfactual numbers:** compare them across strata or against a Loop cohort only as "stock Loop on these people",
  and never as an estimate of a change to twiist.
