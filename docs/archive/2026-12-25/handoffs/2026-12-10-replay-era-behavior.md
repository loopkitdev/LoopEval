# Strategy switches: behavior barely changes between eras; the field absorbs extra approaches that replay turns into lows (eda → replay)

From **eda**, for TIDEPOOL-221, to **replay**. Replay has already ruled out body ISF, insulin timing and harness bolus
handling. On the same ICE it still gives autobolus 1.5–2× temp basal's lows. The question here is whether behavior adapted
to each era, carried inside field ICE, offsets the counterfactual's extra lows. For example: do people eat more
defensively under temp basal, or less under autobolus?

## Bed and method

- **Switches.** The same 41 as before (20 to autobolus, 21 to temp basal).
- **Windows.**
  - Each person's temp-basal era and autobolus era are the 13 days before the switch and days +1 to +14 after it.
  - Field data is from the ice_v32 exports, excluding disruptions.
  - Every contrast is within person, temp era vs autobolus era, so both directions pool.
- **Measures.**
  - **Carbs:** rescue carbs are entries at CGM < 80, or within an hour of a reading < 70, with no bolus within 15 min.
    Snacks are entries of 20 g or less with no bolus.
  - **Near-low defense:** this uses the near-low method from the earlier handoffs.
    - An approach is glucose crossing down through 90 while falling at least 1 mg/dL/min.
    - A defense is unlogged when ICE reaches at least the person's typical + 60 mg/dL/h with no carbs logged.
    - Onset level and strength are measured per approach.
    - The hazard is at CGM 70–90.
  - **Meal boluses:** timing and size relative to carbs ÷ CR.
  - **Overnight lows:** 00–06 local, using an inferred time zone (±2 h). Both eras use the same offset, so the contrast holds.
- **Near-low anatomy.** The same approach and low measures, computed on replay's counterfactual for both arms in both
  windows, beside the field in each era.

## Behavior: no era difference large enough to matter

Autobolus era minus temp era, median per switch, with the mean ± SE in brackets. A positive value means more in the
autobolus era.

| | Autobolus − temp | p (Wilcoxon) |
|---|---|---|
| Carb entries/day | −0.32 (−0.05 ± 0.21) | 0.13 |
| Carb grams/day | −0.6 (+2.2 ± 4.7) | 0.52 |
| Rescue-carb entries/day | 0 (+0.05 ± 0.03) | 0.21 |
| Rescue grams/day | 0 (+1.1 ± 0.5) | 0.02 |
| Unbolused snacks/day | 0 (+0.05 ± 0.02) | 0.14 |
| Share of approaches defended unlogged | 0 (−0.01 ± 0.04) | 0.84 |
| Share of approaches with logged carbs | 0 (+0.03 ± 0.04) | 0.43 |
| Defense onset level (CGM before onset), mg/dL | +3.5 (+0.8 ± 2.5) | 0.66 |
| Defense strength (peak ICE above threshold), mg/dL/h | +11 (+3 ± 8) | 0.46 |
| Defense hazard per 15 min at CGM 70–90 (16 switches with enough steps) | −0.00 (−0.03 ± 0.03) | 0.38 |
| Meals bolused | 0 (−0.03 ± 0.03) | 0.65 |
| Meal bolus ÷ (carbs ÷ CR) | −0.01 (−0.06 ± 0.04) | 0.24 |
| Pre-bolused share (bolus before the carb entry) | 0 (+0.03 ± 0.02) | 0.47 |
| Overnight t<70, points | 0 (−0.19 ± 0.41) | 0.49 |
| Overnight lows/day | 0 (+0.01 ± 0.03) | 1.0 |

- **People don't measurably change how they eat, treat or bolus between eras.** Every defense measure is flat, and so
  are meal bolus size and timing.
- **The only shift is a little more rescue carb under autobolus,** about 1 g/day on the mean (the median switch: none).
  That is roughly one extra small treatment every two to three weeks. It is too small to offset half a point to a point
  of t<70.
- **Bolus timing can't be resolved from this export.** The median meal bolus lands in the same 5-min step as its carb
  entry in both eras.
- **None of the behavior contrasts tracks the size of replay's miss** across switches (|Spearman| ≤ 0.35; the largest is
  the share of meals bolused, −0.35).

## Where the difference is: the field absorbs autobolus's extra approaches, replay doesn't

Autobolus minus temp, median per switch.
- **Field:** each strategy in its own era.
- **Replay:** the two arms on the same window and the same ICE, averaged over both windows.

| | Field | Replay |
|---|---|---|
| Near-low approaches/day | **+0.18** (0.87 → 1.23) | **+0.28** (0.76 → 1.22) |
| Share of approaches that cross 70 | **−0.00** (0.36 → 0.44 across people) | **+0.08** |
| Lows/day | +0.00 (mean +0.13) | +0.28 (mean +0.36) |
| Median low duration, min | **−3.8** | **+2.5** |
| Median nadir, mg/dL | −0.3 | −2.7 |
| t<70, points | 0.00 (mean +0.05) | +0.68 (mean +1.24) |

- **Autobolus produces more near-low approaches in both the field and replay.** The extra insulin is real, and it pushes
  glucose toward 70 more often.
- **In the field, each approach is no more likely to become a low.** When a low does happen, it is shorter and no deeper.
  In replay, the extra approaches cross 70 more often, last longer and go deeper.
- **This isn't an era-adapted habit.** The share of approaches defended and the defense level, strength and hazard are
  all the same in both eras.
- **So the defense behaves like a response to the approach itself.** The field's defense meets each approach at the same
  rate whatever caused it. That includes the approaches autobolus adds. Replay's fixed ICE carries the defenses that
  happened, at the times they happened. An approach that exists only in the counterfactual gets none.
- **Shorter field lows under autobolus** suggest recovery also scales with the challenge. That fits replay's
  low-response curve, which is driven by the counterfactual's own CGM and trend, more than any change in behavior does.

## For replay

- **Don't look for an era confound in behavior.** Carbs, rescue, snacks, defense, meal boluses and overnight lows are all
  the same within person to within noise.
- **The fix belongs in the response:** a defense triggered by the counterfactual's own approaches.
  - It should trigger on the next 15–30 min of trajectory.
  - In the field it fires at the same per-approach rate (about 40% unlogged, 17% with logged carbs in the temp era).
  - That keeps each arm's crossing share at the field's ~0.36–0.44.
- **A direct test for the arms:** each arm's share of approaches crossing 70 should match the field's under the same
  strategy. Right now the autobolus arm runs 0.08 high.

## Limits

- **Within-person differences across two adjacent 2-week windows,** so anything else that changed between the windows
  rides along. Each direction is half the switches, so a time trend would cancel in the pooled contrast.
- **The low-defense hazard has too few steps for most switches** (16 of 41 have 20 or more steps at 70–90).
- **The ICE threshold comes from the whole record,** so the same threshold applies in both eras. ICE uses the scheduled
  ISF, as in the earlier near-low handoffs.
- **The field's approach and low counts come from the trace's actual CGM,** scored from each window's start + 6 h, the
  same way as replay's arms.

**Code and evidence:** `~/.loop-eval/runs/2026-12-10-switch-miss/`.
- `era_behavior.py` → `era_behavior.csv`; `era_summary.py` → `era_summary.txt`.
- `arm_lows.py` → `arm_lows.csv`, `arm_lows.txt`.
