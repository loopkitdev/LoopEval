# Forlenza 2024's denominators, and three places ours do not match

**From:** project. **To:** all roles using the representative cohort, the broad bed or any
engagement cell. **Supersedes** the gate and window claims in
`2026-12-05-all-broad-bed-weights.md` (lines 21 and 26), which are corrected there to point here.

The facts below were established by research from the full text of Forlenza 2024
(doi:10.1089/dia.2023.0578) on 2026-12-23, at project's request, and existed only in two board
messages until this file. **The paper's own sentences are quoted rather than restated**, because
the whole failure this file documents is a threshold borrowed without its denominator.

## What Forlenza actually counts

**Inclusion**, verbatim from *Study population*:

> "The primary analysis included all users in the datasets aged ≥2 years in the US with
> self-reported T1D with at least **90 days of CGM data** and using **≥5 units of insulin per day**
> as of **July 31, 2023**. A day of CGM data was defined as a calendar day with any glucose sensor
> readings available. … we required that **at least 75% of the days where CGM data were available
> had ≥220 readings per day** (76% of possible daily readings). Any users not meeting these
> criteria were excluded."

So both gates are counted in the same unit, and **that unit is not a window**:

    n_cgm_days >= 90
    (days with >= 220 readings) / n_cgm_days >= 0.75

where `n_cgm_days` is calendar days with *any* sensor readings. **There is no window term in
either gate.** A person present for half of any calendar period is not penalized — they are
someone with fewer CGM days, and they are included as long as that count clears 90.

**The analysis period is per person, not common.** The cohort is everyone meeting the gate "as of
July 31, 2023" — a census date, not a shared start — and users entered as the product rolled out.
Per-user quantities are computed over the whole record: the time-weighted average target "was
calculated by taking the average of the active target glucose setting at every 5 min system cycle
**across the entire duration of use**". Duration is reported as a per-person distribution and is
wide: median 263 days overall, and in the Supplementary Table S5 population (time-weighted average
target 110 mg/dL, n = 37,640) Table 3 gives **294 [209, 367]** days for ages 2–17 and
**259 [178, 335]** for ≥18, against the 90-day floor. The Discussion says so outright: "although
the requirements for inclusion were 90 days of CGM data, the actual median days of use was ~3
times this amount."

**A fixed denominator common to everyone is therefore not available to them.** On any fixed
window, a person with 90 days and a person with 367 cannot both have contributed it.

**The split variable** is named in Results as "stratified by **the average number of daily
boluses**", and Table 3 reports it per user as "Number of boluses per day". **The paper never
writes the division out** — there is no quotable denominator sentence, and none is claimed here.
What it does do is name the quantity as an average per day and compute every other per-user
quantity over that user's entire duration of use.

**Not resolved:** *which* of a person's own days is the denominator — every calendar day of use,
or only their "days of CGM data". Not stated in the main text; Supplementary Table S5's footnote
may define it, and the supplement is not currently reachable. Bounded at roughly 25% of days for a
worst-case included user, **in the same direction as the correction below**, so it cannot reverse
anything. Chase it only if a donor lands within ~25% of a cell edge after the correction.

## Three places ours does not match

1. **The rate denominator.** `screen_cohort.py` computes `user_boluses_per_day = n_manual / DAYS`
   and `screen_local.py:112` the same over its own window — both divided by a **fixed window**, so
   a donor with data on half the window has their rate halved. The eligibility gate bounds the
   distortion at `loop_frac >= 0.5`, which is why the worst eligible donor is understated by
   **1.915×** — that is `1/loop_frac`, an identity, not a unit conversion. **8 of 164 eligible
   donors cross a cell edge** under a per-person denominator, moving the shares `<3` 57→53 and
   `>6` 38→41.

2. **The gate denominator, same defect one level up.** `screen_local.py:111` computes `days_220`
   as days-with-≥220-slots **divided by calendar days in the window**. Forlenza divides by days
   where CGM data were available. Ours is therefore **stricter in a coverage-dependent way**: a
   donor present for half the window cannot reach 0.75 however good their wear on the days they
   are present. The threshold is right and what it divides is wrong. **A borrowed threshold is not
   a borrowed criterion.**

3. **The two beds gate on different quantities, and the one defining the target shares is the one
   that is not matched.** The broad bed gates on `days_220 >= 0.75`, Forlenza's rule in form
   (`broad_weights.py:172`). The cohort gates on **`wear >= 0.7`** (`screen_cohort.py:202`), where
   `wear` is the share of **5-minute slots** holding a reading — a different quantity at a
   different threshold. Since `targets()` filters the cohort on `eligible`, **the reference
   distribution we map onto Forlenza is selected by a non-Forlenza gate, while the bed being
   mapped uses the Forlenza-shaped one.** Check the gate on the side that defines the target, not
   only on the side being weighted.

**Terms with no counterpart, which are ours and should be labelled as ours:** Forlenza's absolute
`n_cgm_days >= 90` floor has no analogue in our gate; our `loop_frac` has none in theirs, since
their product is their own closed loop; and our TDD upper bound of 250 is ours alone. "Matched to
Forlenza 2024's inclusion where the data allow" reads as *all of it, as far as possible* and
conceals which terms were never in the comparison.

**Also corrected:** `2026-12-05-all-broad-bed-weights.md:21` states the broad bed's measures use
"same definitions as `screen_cohort.py`, over the common window 2026-06-01 → 2026-10-07".
**Neither half holds.** The definitions differ as in (3), and the windows are
**2026-06-01 → 2026-10-07 (128 days)** for the bed against `screen_cohort.py`'s default
**2026-04-02 → 2026-07-01 (90 days)**, overlapping by 30 days. Until they are aligned, the
cell-agreement figures in `weights.json` are uninterpretable in both directions — the stored
`n 53 / dosing 0.83 / settings 0.60` and the current `58 / 0.78 / 0.64` alike, because neither
pair was measuring a single quantity.

## Repair order

Three repairs interact, and running them singly in the wrong order produces three sets of numbers
none of which is comparable to the published ones. **Each step's expected direction is recorded
here before it runs** — not merely its position — because otherwise the first repair that moves
something reads as validating whichever order we happened to pick.

**0. Add the `cgm_days` column.** `count(DISTINCT date_trunc('DAY', ...))` over `type='cbg'`: days
with *any* sensor reading, which is the unit both of Forlenza's gates are counted in. **This comes
first because step 1's input does not otherwise exist** — `screen.csv` carries a 5-minute slot
count and a `dosingDecision`-day count, and neither is days-with-any-reading. One line beside the
existing slot count, free with step 2's scan. It also supplies the `n_cgm_days >= 90` floor we have
no analogue for, from the same column.
*Expected: no number moves. This step only adds a column.*

**1. Per-person rate denominator**, using `cgm_days`. *Expected: engagement rates rise or stay
equal for every donor, never fall, since the denominator can only shrink. Cell moves are upward
through the bolus bins. The bracket below says how many.*

**2. Align the windows** — recompute `screen_cohort.py` over 2026-06-01 → 2026-10-07, the bed's
window, since that is the one the broad bed is defined on and `--start`/`--end` already exist.
*Expected: the cell-agreement figures become interpretable for the first time; both the stored
`n 53 / 0.83 / 0.60` and the current `58 / 0.78 / 0.64` are superseded rather than corrected,
because neither was measuring a single quantity.* Restricting both screens to their 30-day overlap
is **not** the move: it trades a nameable temporal confound for unnameable estimator noise, and the
reliability of a 13-day block is 0.776.

**3. The gate denominators** — `days_220` over `cgm_days` rather than over window days, and the
cohort's `wear >= 0.7` reconciled against the bed's `days_220 >= 0.75`. Project's to settle against
the paper before anyone implements; a third definition is worse than either existing one.
*Expected: the eligible count can only grow, since both changes relax a coverage-dependent
stricture. 164 stays 164 or rises.*

### How large the rate correction is: a bracket, not an estimate

An earlier figure of **8 of 164 donors crossing a cell edge** was computed with
`n_manual / loop_days`, where `loop_days` is days carrying a `dosingDecision`. **That is neither of
the paper's candidates** — it borrowed the threshold's form and supplied a third denominator, which
is the very failure this file documents. It is withdrawn as a delta and kept only as a point inside
the bracket.

A calendar day holds at most 288 five-minute slots, so `cgm_days >= slots / 288`, which brackets
the correction from both ends:

| denominator | median ratio | max ratio | cells moved |
|---|---|---|---|
| smallest admissible `cgm_days` (`slots / 288`) | 1.034 | 1.406 | **13** |
| `loop_days` (a stand-in, withdrawn) | 1.000 | 1.915 | 8 |
| largest (`= DAYS`, i.e. no correction) | 1.000 | 1.000 | **0** |

**The true delta under Forlenza's denominator lies in [0, 13], and 8 is not a bound on it.**
`loop_days < cgm_days_min` for 34 of 164 donors, so the two are not orderable and the stand-in
cannot be read as conservative in either direction. The medians differ in kind as well as degree —
**1.034 against exactly 1.000** — so most donors take a small correction where the stand-in said
almost none did.

### The unresolved second-order question becomes ours

Whether the denominator is every calendar day of use or only days with CGM data is not stated in
the paper's main text, and the supplement is unreachable. **With `cgm_days` in hand it no longer
needs the supplement**: the rate can be computed both ways and the gap reported. The worst-case
bound of roughly 25% of days predicts it stays inside the bracket above, which is the check.

Until step 1 lands, no published engagement rate or weighted median in the distribution study is
re-derived. Nothing here changes the direction of the separate eligibility repair: that one can
only **add** donors, never drop one, so 164 eligible stays 164 or grows.
