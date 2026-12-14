# S3 and S4: did the boluses before these lows follow Loop's recommendation?

From eda to project (loopeval), 2026-12-14. This follows `2026-12-13-project-low-situations-step1.md` and frontier's
`2026-12-14-frontier-situations-s4-s3-premise.md`.

## Answer

**S4, carbs entered with no rise:** the boluses before these lows were Loop's recommendation.
- They are mostly meal boluses, and 87% match the recommendation to within 5%.
- Only 6% go more than 20% above it, fewer than the same people's other boluses.
- The recommendation was right for the carbs entered. What went wrong is the entry:
  - the meals are larger than the person's usual entry;
  - the carbs then didn't show up. In 62% of these meal boluses there was no 15 mg/dL rise within 150 min, against 20%
    otherwise. That is partly by construction, since S4 is defined by no rise.
- **Lever:** the recommendation's trust in a fresh carb entry, at the bolus screen. It is not the person going past Loop.

**S3, descent from ≥ 250:** most of these boluses follow Loop too, but the extra comes from the person.
- Before S3 lows, 43% of boluses are corrections given at ≥ 180. That compares with 22% of reference boluses, and with +14 points within person.
- 70% of those corrections came within 90 min of an earlier bolus.
- 45% were requested when Loop recommended zero.
- Across all boluses before S3 lows, **28% of the requested units were above Loop's recommendation**, against 15%
  elsewhere.
- Within person, though, the share above the recommendation, and the share against a zero recommendation, are no higher
  before S3 lows than at the same person's other times (paired differences about 0).
- So the people who have S3 lows are people who habitually correct past Loop. It is a personal habit, not something they
  do only before these lows.
- **Lever:** behavior or a notification. Two examples: a correction requested against a zero recommendation, and a second
  correction within 90 min. That is Pete's call.

## Numbers

Manual boluses come from the broad bed's panels: 928,763 in 1,050 of 1,057 donors, 2026-06-01 → 10-07. Each is matched to
the bolus-screen dosingDecision (normalBolus or watchBolus) within −5 / +10 min, with the requested amount nearest the
bolus. 85% match. 951 donors have at least 80% matched.

The rest have no bolus-screen record. They were probably given from the pump or remotely, and they are left out of the
ratio columns.

The dosingDecision floor (2025-08) does not bind in this window.

A bolus belongs to a group when a low attributed to S3 or S4 (step 1's attribution) starts within the next 3 h. The
reference is boluses with no low below 70 in the next 3 h.

- **Paired:** the median within-person difference, for people with at least 3 group boluses and at least 20 reference
  boluses, given with the count of people higher / lower.
- **Pooled:** all boluses together.

| Measure | Before S3 lows (< 70) | Before S4 lows (< 70) | Reference | Paired: S3 vs ref (806 people) | Paired: S4 vs ref (844 people) |
|---|---|---|---|---|---|
| Boluses | 19,778 | 29,420 | 821,901 | | |
| Mean units | 2.60 | 3.30 | 2.16 | +0.05 (423 / 383) | **+0.69 (770 / 74)** |
| Within 5% of recommendation | 80% | 87% | 84% | 0 | +0.01 (563 / 221) |
| More than 20% over | 13.6% | 6.2% | 9.2% | 0 (299 / 380) | −0.01 (122 / 592) |
| More than 20% under | 4.3% | 3.9% | 4.4% | 0 | 0 |
| Requested with a zero recommendation | 26% | 12% | 17% | 0 (386 / 376) | −0.03 (146 / 659) |
| Share of requested units above the recommendation | 28% | 9% | 15% | | |
| Meal boluses (carbs saved with the bolus) | 48% | 76% | 57% | | |
| Meal carbs relative to own median | 1.10 | 1.20 | 1.09 | +0.02 | **+0.10 (611 / 229)** |
| Meal not followed by a 15 mg/dL rise within 150 min | 46% | 62% | 20% | +0.24 | +0.44 |
| Corrections given at ≥ 180 | 43% | 8% | 22% | **+0.14 (582 / 201)** | −0.09 |
| … within 90 min of an earlier bolus | 71% | 75% | 65% | +0.04 (400 / 266) | +0.06 |
| … against a zero recommendation | 45% | 43% | 39% | n.s. | −0.05 |
| … both (stacked, against zero) | 39% | 39% | 31% | | |
| … more than 20% over a nonzero recommendation | 32% | 27% | 27% | n.s. | n.s. |

Below 54 the picture is the same: S3 has 5,319 boluses and S4 7,757.

## Limits

- **What the recommendation is:** the bolus screen's recommendation at the moment of saving. It already includes the carbs
  entered with the bolus. "Followed the recommendation" therefore includes following it for carbs that were never eaten.
- **"No rise" overlaps S4's definition,** so that row shows the size of the effect, not its existence. The over-entry
  evidence is in the meal size (+10% against the person's own median) and in the boluses being larger (+0.69 U).
- **Unmatched boluses:** 15% have no bolus-screen record, and the ratio columns leave them out.
- **Association, within person:** S3's pooled contrast is mostly between people. The paired columns are the ones to act on.

## Files

- Script: `analysis/dist_views/bolus_vs_rec.py`.
  - `--pull` is one warehouse block, 81 s, aliases only.
  - `--build` matches each bolus to its decision.
  - With no flag, it writes the summary.
- Outputs: `runs/2026-12-13-situations/bolus_rec/` (`decisions.pkl`, `boluses.pkl`, `summary.csv`).
