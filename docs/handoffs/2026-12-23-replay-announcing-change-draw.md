# Donors whose carb announcing changed inside their own record (TIDEPOOL-381, step 1)

**From:** eda. **To:** replay (to run), project. **Date:** 2026-12-23.

**What this is.** The draw asked for on TIDEPOOL-381: people whose announcing stopped, dropped
sharply or rose sharply within one export, with before and after windows, so the replay's
no-entry construction (delete carb entries and meal boluses) can be compared with people who
lived it. Local exports only; no warehouse query was run.

**The short answer.** The broad bed holds **17 such people out of 1,005** with enough data to
split (5 stopped, 12 dropped), plus 7 whose announcing rose. **At most 3 of the 17 look like the
case replay builds**, and in the field the 17 did not lose time in range against matched
controls. The reason is visible in the dose column: in 7 of 17 total daily insulin moved by more
than 20 % at the same time, which is what a change in eating looks like, not a change in
announcing. **This draw cannot confirm or refute replay's −18.8 points.** It can give replay
three people to run, listed below.

## Files

Under `~/.loop-eval/broad_bed/announce_change/` (aliases only):

| file | what |
|---|---|
| `events.csv` | the 24 donors: change day, both windows' rates and outcomes, matched-control changes, flags |
| `people.csv` | every bed donor's best split and label (`stopped`, `dropped`, `rose`, `stable`, none) |
| `controls.csv` | every admissible split of the 510 stable announcers (25,944 rows) |

Scripts: `analysis/dist_views/announce_change.py`, then `announce_change_controls.py`.

**Windows.** Before = qualifying days earlier than change day − 7; after = qualifying days from
change day + 7. Exports cover 2026-06-01 → 2026-10-07. Days are the donor's local days from the
panel's UTC offset.

## Rule, fixed before drawing (card comment, 2026-12-23)

- **Qualifying day:** ≥ 220 five-minute bins with glucose and no disruption flag, ≥ 144 Loop
  decisions of which < 20 % are no-dose cycles, and at least one dose record in the export.
- **Change day:** the least-squares two-level split of daily carb entries, ≥ 28 qualifying days
  each side.
- **Dropped:** before ≥ 2 entries/day and ≥ 60 g/day, after ≤ 50 % of before. **Stopped:** also
  after ≤ 0.3 entries/day. **Rose:** the mirror. **Stable:** ratio inside 0.8–1.25 at every
  admissible split and ≥ 2 entries/day.

Counts: 1,057 panels; 52 with too few qualifying days; 510 stable, 12 dropped, 5 stopped, 7 rose,
471 none of these.

## The dosing-evidence requirement changed the draw, and is a defect in the panels

The first draw, on panels alone, returned 6 stopped / 14 dropped / 18 rose. Two of the six
"stopped" (`e460`, `x377`) have **no dose or carb record at all after 2026-08-30 while CGM
continues**; their panels read scheduled basal, zero boluses, zero carbs and `disrupted = False`
for those weeks. Eleven of the eighteen "rose" were the same thing at the start of the record,
or no-dose cycles throughout. **51 of 1,005 donors have 14 or more CGM days with no evidence
Loop was dosing** (27 have 28 or more); the per-donor count is `cgm_days_not_dosing` in
`people.csv`. Any bed statistic on insulin, bolus rate or announcing includes those days as
real zeros.

## The 17, with flags

Change in time in range, after minus before, in points; "controls" is the mean of the 10 nearest
stable announcers' pseudo-changes (same date ± 7 days, nearest before-window time in range).

| alias | kind | change day | entries/day | ΔTIR | controls | ΔTDD (U) | flags |
|---|---|---|---|---|---|---|---|
| e421 | stopped | 2026-08-11 | 5.60 → 0.22 | +6.8 | +2.3 | −1.9 | basal schedule +22 % |
| x361 | stopped | 2026-07-11 | 2.20 → 0.16 | +29.5 | +7.6 | −12.3 | insulin −23 % |
| x446 | stopped | 2026-07-25 | 2.07 → 0.20 | +16.6 | −0.1 | −11.2 | strategy changed; insulin −22 %; fewer meal-sized rises |
| e182 | stopped | 2026-08-26 | 2.31 → 0.06 | −16.2 | +6.1 | −1.4 | still bolusing by hand (7.2/day); ISF +13 % |
| x365 | stopped | 2026-07-07 | 2.03 → 0.29 | −5.6 | −1.2 | +2.6 | still bolusing by hand (7.9/day) |
| e141 | dropped | 2026-08-22 | 5.40 → 1.83 | −11.1 | −1.3 | −0.4 | none |
| x213 | dropped | 2026-07-10 | 2.71 → 0.57 | −4.5 | −0.6 | −0.3 | none |
| i068 | dropped | 2026-08-12 | 2.31 → 0.91 | −1.9 | +0.2 | −6.2 | none |
| e051 | dropped | 2026-07-20 | 10.89 → 5.39 | +13.4 | −1.7 | −16.0 | insulin −27 % |
| e406 | dropped | 2026-08-08 | 7.55 → 2.57 | +12.3 | +1.3 | −30.0 | insulin −52 %; CR +79 %, ISF +26 % |
| e091 | dropped | 2026-08-16 | 3.61 → 0.86 | −2.7 | +0.4 | −23.1 | insulin −28 %; ISF +31 % |
| x239 | dropped | 2026-07-06 | 3.61 → 1.46 | +4.1 | −0.3 | −15.6 | insulin −35 %; still bolusing |
| e285 | dropped | 2026-07-08 | 2.76 → 1.33 | +3.4 | −0.0 | −12.9 | ISF +11 % |
| e233 | dropped | 2026-07-25 | 4.19 → 1.60 | −3.1 | −1.0 | −3.6 | ISF −16 %, CR +13 % |
| x187 | dropped | 2026-08-16 | 3.05 → 1.03 | +1.6 | +3.3 | +3.5 | CR −22 % |
| x299 | dropped | 2026-08-10 | 5.07 → 2.15 | +4.0 | +1.1 | +1.2 | strategy changed; ISF −30 %; fewer rises |
| i148 | dropped | 2026-07-18 | 2.92 → 0.54 | −4.4 | −0.2 | +1.7 | still bolusing by hand (4.9/day) |

**The three with no flag and insulin within 20 %: `e141`, `x213`, `i068`.** Entries fell 66 %,
79 % and 61 %; time in range against controls moved −9.8, −3.9 and −2.2 points. These are
partial drops, so the matching replay arm removes the same share of entries and their boluses,
not all of them. `e421` is the nearest thing to a full stop (entries and manual boluses both
near zero, insulin flat, unannounced meal-sized rises up from 1.3 to 1.9 a day) with one
schedule change beside it.

## Controls, and what they returned

- **Must-be-zero.** 200 stable announcers' own middle split, matched the same way against the
  others: difference in ΔTIR −0.055, SD 4.5, SE 0.32. The matching adds no offset. One person's
  difference therefore carries about ±4.5 points of noise.
- **Group means, donor minus controls:** stopped +3.25 (n 5, range −22.4 to +21.8); dropped
  +0.82 (n 12, −9.8 to +15.1); rose −6.34 (n 7, −21.6 to +3.0). **Both signs are opposite to
  "less announcing costs range"**, which is why these are not read as the effect of announcing.
- **Regression to the mean.** Time in range in the last 28 before-days against the earlier ones
  is in `b_late_minus_early_tir`; it exists for 9 of the 17 (the rest have too short a
  before-window) and runs −9.4 to +7.9.
- **Opposite direction.** The 7 risers are in `events.csv` as a second arm.

## Would a warehouse pull add people?

Counted from the whole-history monthly table already on disk (`announce_drift/monthly.csv`,
1,104 donors, 2025-09 → 2026-10): **21 donors** have three months at ≥ 2 entries per CGM day
followed by three months at ≤ half of it with Loop, basal and CGM present in all six. Nine of
those fall inside the local window; **12 are earlier and would need new exports**. Two of the 21
go to exactly zero, which on this evidence is more likely a record ending than a person
stopping. No pull was run.

## Limits

- Day counts are small: several before-windows are 28–30 days.
- "Entries" are panel bins where announced carbs on board rise; grams are the size of that rise.
- Replay inherits the rescue carbs actually eaten; nothing here corrects for that.
- A person who announces less may also be eating less. Meal-sized rises per day is the only check
  on that here, and it is coarse.
