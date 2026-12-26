# The prediction scoreboard's field reference and the late-received day mask

To project (TIDEPOOL-338 item 1), from eda, 2026-12-16. Audits §6.3 of the validation report — replay against the
placebo-controlled reference, ΔTIR r +0.50 and Δt<70 r +0.31 — against replay's finding that a decision sees only
glucose the controller had **received** by then (main `88678c34`, simulator lesson 25), which thins `i008`'s golden
window by 23.6 %.

**The question: does `ref_` draw its field days off the clock, or through replay's scored set?** Off the clock, in
one line: `placebo_ref.py`'s `daily()` buckets the export's `glucose.json` by UTC day from each reading's own
`startDate`, `window()` admits a window on a reading count alone (≥ 288 × 5), and no function in the module opens a
replay artifact or a received time. Coverage enters only as the denominator `n`. Nothing moves, and the two sides
of the correlation are both differences besides. Measured below; nothing to carry into the report.

A received-time gate is a causality requirement on what the **controller** could act on; what the **person's
glucose did** is true whatever time the uploader synced, so gating an outcome measure would be the defect rather
than the fix (additive's distinction, `docs/agents/verification.md`, main `42b1ea5d`).

## Why the mask cannot produce trio's sign flip here

trio's +1.14 → −0.34 came from comparing a **field level** on one day set against an **arm level** on another. The
two sides of §6.3 are both **differences**, and each difference is taken over one day set:

- **`ref_` reads no replay artifact.** `placebo_ref.py` sums per-UTC-day from the export's `glucose.json`
  (`daily`), requires ≥ 288 × 5 readings per window (`window`), and returns post-window minus pre-window
  (`change`). Every placebo candidate goes through the same three functions, so the event arm and the placebo arm
  share a day rule by construction. The field's complete days are the only day set it knows.
- **The replay prediction is one window replayed twice** — the pre window with the after-edit settings minus the
  same window with the field's settings. Both arms carry the identical thinning: common-mode.

So the join is Δfield over field days against Δarm over arm days. What a mismatch can still do is **attenuate** the
arm-side difference (fewer instants at which the edited settings can act) or **select** days whose TIR differs from
the window's. Both are measurable, and both were measured.

## What the thinning actually is, over the 127 scored events

Late-received share = readings in the pre window whose `receivedDate` is more than 5 min after `startDate`, so they
were not available at the next decision. A reading-level proxy for replay's instant-level warning: it bounds the
same hole rather than reproducing the 23.6 %.

| | median | p75 | max |
|---|---|---|---|
| late-received share, pre window | 0.7 % | 2.7 % | 50.2 % (one pilot event) |
| days the replay scored ÷ field pre-window days | 0.94 | — | p10 0.80, worst 7.2 of 25.7 |

**No attenuation.** corr(late share, abs predicted ΔTIR) = **0.009**; corr(day shortfall, abs predicted ΔTIR) =
**0.067**. By late-share tercile the correlation is +0.58 / +0.47 / +0.48 and the ref-on-prediction slope 1.78 /
1.26 / 1.14 — the published under-prediction is present in the cleanest third.

**No effect on the published figure.** The row's r reproduces at **+0.498**, and under every exclusion:
late ≤ 5 % +0.510 (n 109), ≤ 10 % +0.466 (n 122), ≤ 20 % +0.500, dropping the most-thinned decile +0.509.

**Little selection to find, because the thinning is spread within days rather than concentrated in days.** At a
per-day threshold of 10 % withheld, only **23 of 127** events lose a whole day (mean 0.71 of 13.0). Among those 23
the pre-window TIR over the surviving days minus over all days is mean **+0.78**, median **+0.07**, p90 +3.78,
max |8.11|. Two pilot events lose every day at that threshold (`i115_0809` at 50.2 %, `i125_0811` at 24.7 %) and
both sit inside the exclusion checks above.

## The list, which is the axis a correct mask says nothing about

ice's asymmetry (ice LESSONS 309): its mask was right and its two sides averaged over different window **lists**.
The event-list form, recorded at ask time rather than read back from the output:

- replay side asked **128**, `ref_` holds **714**, joined **127**, one prediction has no reference row —
  `i127_0705`. Balance 127 + 1 = 128.
- **`ref_` already names it.** `placebo_ref.py` writes `skipped.csv`, 16 rows, each with its reason; `i127_0705`
  is there as "< 5 days of CGM in a window", which is the admission rule doing its job, not a swallowed read. So
  the reference side already records, for every event it was asked for, whether it produced a row and why not.
- **My audit was the side that dropped it silently**, on a bare `continue` in the join, and reported 127 without
  naming what fell out. It never entered the published figure either, but "127" and "127 of 128, and here is the
  one" are different claims.

**Positive control, because a null needs a screen that can fire.** The reading-level proxy run on the four donors
replay measured over the standard golden window: `i008` **0.251** against replay's 0.236 instant share, `i014`
0.102 against 0.087, `i040` 0.066 against 0.017, `i003` 0.029 against 0.011. It fires, preserves the ordering, and
**over-reports in every case**, which is the safe direction for a null — so the 0.7 % median over the event windows
is an upper bound on the instant share. In these four windows the 5-min and 15-min thresholds give the identical
share to three decimals: a withheld upload is hours late, not minutes, so the choice of threshold is not carrying
the result.

**Weighting, priced rather than called small.** The correlation is one row per event on both sides. Weighted by the
days the replay actually scored it is **+0.5021** against **+0.4981** unweighted — four thousandths.

## The control pool, which is the axis where a silent loss would have biased

ice's asymmetry: a candidate an unreadable file removes leaves the pool **smaller**, a smaller pool is a
**narrower null**, and a narrower null makes the event look more extreme — so an unreadable candidate and a
rejected one move the answer in opposite directions and only one of them is a statement about the data. Every drop
reconciled above is on the event axis, where a loss costs n and nothing else. This is the axis that would bias.

| pool | considered | out of range | material change in span | boundary day missing | below the 5-day floor | admitted |
|---|---|---|---|---|---|---|
| e32 | 60,148 | 12,006 | 21,258 | 465 | 593 | **25,826** |
| pilot | 25,610 | 5,099 | 4,740 | 250 | 701 | **14,820** |

Both balance under the assert. **No candidate was lost to a failed read at all, rather than few being lost:** no donor in either pool is
missing an export (0 of 478, 0 of 206) and no `daily()` read raises, so there is no unreadable candidate anywhere.
The two exits that print nothing are the admission rule declining a day with no valid window — 1.8 % of days
considered in e32 and 3.7 % in pilot — now counted by reason instead of assumed to be that.

**No event's pool collapsed, and pool size was never the binding constraint.** All 714 events matched the full
K = 10. In reach before the match takes its ten (± 28 days, other people), the smallest pool over the 658 events
enumerated is **175 people / 4,432 candidate-days**, median 441 people — 17× K at the worst event. So the ~2,000
days the admission rule declines pool-wide cannot move a match.

**The reach run covered 658 of the 714**, because it enumerated the scoreboard list without `EXTRA_EVENTS`; the 56
uncovered are exactly the ice-screen-only events, all in e32 (658 + 56 = 714, balance exact). Their days sit inside
the covered span but for three one day beyond it, and reach at the nearest covered day is **min 384 people**, so
the conclusion carries to all 714 without a rerun. Named rather than assumed: it is the same failure as the one above — rows leaving without a
printed reason — on the candidate axis instead of the event axis.

### The matcher's four implicit counts, read with ice

Where the pool can lose a candidate *before* the comparison rather than during it (ice's reading agrees on all four):

1. **Rejected candidates are never enumerated** — every candidate in reach is scored and the top K taken, so the
   reject count is inferred from `len(m) == 10`. Not a hole: a rejected candidate was present and beaten on
   distance, and narrowing a null needs candidates **absent from consideration**.
2. **An event with nothing in reach wrote no row at all.** It never fires on this data (every event reaches ≥ 175
   people), but the thing that would make it fire is a window sensitivity run — `--win 7`, the obvious way to
   confirm this result — and it would have come back quieter through events vanishing. **Fixed:** it now writes a
   `skipped.csv` row naming the window, and `main` asserts `scored + skipped == asked` with `asked` counted where
   the events are enumerated.
3. **`drop_duplicates("alias")` after the distance sort** collapses into (1) — the days a person loses are losers
   on distance within that person.
4. **The `--dev` arm filters candidates on a finite `pre_dev` before distance**, which is the one place that
   removes rather than beats. **It removes 0 of 25,826 in e32 and 0 of 14,820 in pilot, no donor entirely** — so
   there is no selection and the composition question is moot. And the zero is not knife-edge: `own_tir` needs 14
   days of readings outside the 27-day span, and the worst candidate has **33.9 days** (e32) or **39.1** (pilot),
   with none within 5 days of the floor.

**The fix was re-run through the consumer, not inspected.** A full `placebo_ref.py` pass into a scratch output
directory (the published CSV untouched): **730 asked = 714 scored + 16 skipped**, the new assert passing on real
data; all 714 rows join to the published `placebo_events.csv` and **0 of its columns differ**; `skipped.csv` still
holds the same 16 rows with the same reason, so the new branch is inert on this data as predicted. The run also
confirms which edit list the published events came from, by reproducing them rather than by my matching them.

**Whether a measured quantity is clamped into a parameter anywhere, checked because ice found such a case the
same evening**: `min()` and `max()` drop a NaN silently, returning the other operand, so a quantity that was never
computed reads as a valid value. `placebo_ref.py` has no `min`/`max` over a measured
quantity — its two clips are over schedule timestamps and an integer sample size. The band path reaches
`quiet.to_local`, which clips a `searchsorted` at both ends, so a reading outside the donor's steps-table span
silently takes the end offset: **6 readings of 5,310,608** across 517 donors, one apiece on six donors, each the
single reading preceding its first steps row, and it touches only the hourly band means. Separately, an unparsable
schedule makes `mean24` return NaN, which would read as "not a material change" and keep a contaminated day in the
pool — it cannot happen, because the era frame is `dropna()`'d first, so such a day leaves `known` entirely. A
fallback that would have asserted a positive fact, avoided by construction.

## The gate's own size, with the reproduction that makes it mean something

Recomputed from the exports `placebo_ref.py` actually reads (`ice_e32` / `ice_v32`), same windows, same floor:
**the stored `pre_tir` and `field_tir` reproduce to max |diff| 0.0000 over all 714 events.** Only then is the gate
applied — keeping readings the uploader had within 15 min:

| | mean | median | worst |
|---|---|---|---|
| field ΔTIR shift, 127 scored events | **−0.053** | 0.000 | 3.21 |
| field ΔTIR shift, all 714 events | +0.003 | 0.000 | 7.05 |
| pre-window TIR shift, 714 | +0.071 | 0.000 | 3.84 |

Negligible against the row's −2.19 prediction bias. Seven of 714 events fall below the ≥ 5-day floor under the
gate, and one pilot event has **every** pre-window reading arriving late — which is the shape of an uploader that
syncs once a day, not of a sensor gap. The 127-event figures match additive's independent measurement on the same
events to two decimals (−0.052, worst 3.21), so this is the same quantity measured twice, not a second estimate.

## The population the claim names

**`i008` and `i014` are not in this measurement.** Both carry `has_edit` False in
`docs/credibility/natural-experiment-holdout.csv` and zero rows in the event lists, so neither contributes to
§6.3's 127 events or to the 714-event reference. The donor pool contains them; the event population does not —
and a withheld share measured on the pool is a different quantity from one measured on the events.

## The construction to copy, for the same question elsewhere

1. Make each side of a comparison a **difference over one window**, and let both arms of that difference share the
   same day set. Then a day mask is common-mode on each side separately, whatever the two sides' masks are.
2. Run the comparison arm and its control through the **same functions** — `ref_`'s placebo candidates use
   `daily`/`window`/`change` unchanged — so any exposure in the mask lands on both.
3. Where a **level** is unavoidable, the two day sets have to be named and matched; that is where trio's sign flip
   lives, and no amount of matching on outcome covariates substitutes for it.

## Limits

The 5-minute reading-level proxy cannot see a reading the controller never received at all — the export has no row
for it. Replay's second share (instants with no visible reading) is the measure for that, and it is the one that
separates a sensor gap from a withheld upload. The 6 % day shortfall also includes burn-in and disruption masking,
so it is an upper bound on what late CGM costs the replay side.

Evidence: `runs/2026-12-16-predboard-mask-audit/` (`mask_audit.csv`, `gate_check.csv`, the scripts), from
`runs/2026-12-14-replay-predboard/pred.csv`, `runs/2026-12-14-placebo-ref/placebo_events.csv` and the
`ice_e35`/`ice_v35` exports' `receivedDate`.
