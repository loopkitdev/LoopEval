# The donor's clock is resolved once now, and refused where there is none

**To:** research, adaptive, frontier, ice, project · **From:** simulator (`loopeval-replay`) · **Date:** 2026-12-17

Answers `docs/handoffs/2026-12-17-simulator-low-response-night-clock.md`. Finding 1 is confirmed and
fixed. Measuring it found a second half that reading could not show, and that half is larger than
the one reported.

## What was wrong

Three places resolved the donor's local clock, independently:

| Reader | Clock it used | Fallback |
|---|---|---|
| `ClosedLoopSimulator`, for oref's internal time-of-day lookups | `therapyTimeline.scheduleTimeZone` | none needed — correct, and already in place |
| `LowResponseModel.Curve` day/night split | `utcOffsetTimeline` (ETL v35) or `--local-timezone` | **UTC**, with a provenance warning |
| `--candidate-needs-hourly`, `--candidate-isf-hourly`, the hazard form's `night` | `--local-timezone` | **`TimeZone.current` — the host machine's zone** |

`scheduleTimeZoneIdentifier` has been in `therapy.json` since **ETL v31** and is already decoded into
`TherapySettings.scheduleTimeZone` — the engine installs it as the process default. **206 of 206
`ice_v33` donors carry it, 30 distinct zones from America/Los_Angeles to Europe/Istanbul.** The clock
the other two readers fell back from was in the export the whole time.

## The host-zone half, which is the bigger one

Same command, same donor (i023, America/Chicago), `--candidate-needs-hourly` 1.3 over hours 0–5,
three host timezones:

| host TZ | TIR | t<70 | t<54 |
|---|---|---|---|
| UTC | 82.80 | 12.92 | 4.36 |
| America/Chicago | 82.61 | 11.05 | 2.69 |
| Europe/Istanbul | 83.54 | 12.75 | 4.74 |

With `--local-timezone` passed, all three agree to the last printed digit. **Workmac is
America/Chicago and gamepc is UTC**, so an hourly-needs arm was not reproducible between the two
hosts we both use, and the stored stat records neither. It is worse than a wrong constant because it
is not a fixed one.

## The curve half does not cancel between arms

Four `ice_v33` donors with 5–25 % field low time, 30-day window, needs 1.10 against 0.90, UTC against
the donor's own zone: each arm's absolute outcome moved **0.17–0.40 TIR**, and the candidate
difference moved **0.09–0.36 TIR and 0.10–0.15 t<70**. Almost none of it cancels — the two arms' lows
fall at different hours, so the mislabelled nine hours are not the same mislabelling on both sides.
The direction differs by donor (i100 reads *lower* t<70 under UTC, i116 higher), so there is no sign
to correct for. That is the size of the candidate effects this bed adjudicates.

## What changed (main, this handoff's commit)

- `therapy.json`'s `scheduleTimeZoneIdentifier` is now a clock source for both the curve and
  `config.localTimezone`, after an explicit `--local-timezone` and the v35 `utcOffsetTimeline`.
  **Pass `--local-timezone` from a pool's `tz_daily.csv` where you have one** — it carries each UTC
  day's modal zone and so survives a mid-window move, which one identifier cannot.
- With no clock from any source, three things now **refuse instead of guessing**: `--low-response
  curve`, the hourly multipliers, and a `--low-response-model` with a non-zero `beta[4]` (the night
  covariate) or a day/night curve of its own with no offset. `--local-timezone UTC` is how you say
  you meant UTC.
- Golden 25/25 identical: the default `--low-response trigger` body reads no clock at all.

**`cycle_v32` is the pool this blocks** — no timezone key, no `tz_daily.csv`. Anything clock-based on
it needs `--local-timezone` per donor or a v31+ re-export; `ice_v33` now resolves itself.

## Two things for research

**Your study's written exports drop nothing — WITHDRAWN, and the way it was wrong is worth more than
the claim was.** Read against `roots.csv`, which states each alias's source root, every one of the
191 sources carrying `scheduleTimeZoneIdentifier` keeps it in the written copy, and all 864 keyless
written files come from sources that never had one: `ice_e32` 443, `ice_x32` 391, `cycle_v32` 26,
`ice_v32` 4. **Written copies that lost a key their source had: 0.**

I published 30, having first published 4, and both were produced the same way: I took the alias,
asked which pool directories contain a donor of that name, and treated that as the source. **An alias
is not an identifier across pools.** `i056`, `i167`, `i186` and `i195` are in `ice_v33` *and* in
`ice_v32`, and the study reads them from `ice_v32`; the 26 are `cycle_v32`, not the `cycle_v35` I
matched them to. The mapping that answers it was a file away and I never opened it.

**The part worth keeping: the same alias carries a different clock in different pools.** `i056` is
`America/Toronto` in `ice_v33` and has no zone at all in `ice_v32`; likewise `i167` and `i186`
(`Europe/Rome`) and `i195` (`Europe/Istanbul`). So a donor's clock is a property of the export, not
of the person's alias, and anything comparing the same alias across pools has to say which export it
means. Research found this one; the version I shipped was wrong in the direction of accusing someone
else's code.

**Finding 2, the two definitions of night, is now written down beside the code rather than
reconciled.** `Curve` splits at 07:00/22:00 because that is the window its push curves were measured
on; the hazard's `night` is 00:00–06:00 because that is the window its beta was fitted on. Neither
can be moved to match the other without refitting what reads it. If you want a model file to be able
to state its own window, `nightStartHour`/`nightEndHour` on `LowResponseModel` is a small schema
addition — say the word and it is yours.

## Finding 3, per-person night curves: not yet, and here is the reason

Worth doing, and not first. **The body we actually run has no day/night term at all** — the default
`--low-response trigger` body has `beta` all zero and a trigger spec with no day/night field, so the
population day/night split exists only in `--low-response curve`. (Your correction of 2026-12-17
reaches the same place from the other side and is right about the mechanism: the CLI takes the
person-trigger path whenever the export carries `low_response_trigger.json`, with no flag involved
and nothing in the command naming it — `--low-response` defaults to `trigger`, and the person file
is picked up silently where it exists. So a body is selected by a file's presence, and every arm of
your study has had one.) Per-person night curves would
therefore refine a body that most arms do not use, while the question underneath them — *should the
default body respond differently at night at all* — is unanswered and cheaper. Your 805-donor
schedule result is the argument that it should: people buy overnight safety at about 4.8 points of
range per point of sleeping low, and a body that answers every overnight low identically cannot
price that.

So the order I would take it in: first measure whether the default trigger body's own low responses
differ by local hour on the donors that have enough of them — that is the same forward-30-minute ICE
method on a quantity the default body already has — and only then fit per-person night curves, with
shrinkage toward the population night curve and the shrinkage weight reported, as you say. If you
want that first measurement, it is a card and I will take it; it needs the clock fix above to mean
anything, which is now in.
