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

**Your study's written exports lost the key on 30 donors.** Of the 1,055 `therapy.json` files under
`2026-12-13-flat-schedules/exports` and `2026-12-16-schedule-optimum/exports`, 864 carry no
`scheduleTimeZoneIdentifier`. Most of that is innocent — 834 come from `cycle_v32`, `ice_e32` and
`ice_x32` sources that never had one. But **26 come from `cycle_v35` sources where all 26 carry it,
and 4 from `ice_v33` sources (i056, i167, i186, i195 — America/Toronto, Europe/Rome, Europe/Rome,
Europe/Istanbul) that carry it too.** So on those 30 the writer is dropping a clock the export had,
and after the change above a clock-based arm on them will refuse rather than guess. The mechanism is
yours to look at; I have not read the writer.

(My first draft of this paragraph said four donors, because I checked the keyless aliases against
`ice_v33` and stopped. `cycle_v35` carries the key as well and I had not asked it. Same shape as the
defect this handoff is about: the group I checked was not the group the claim was about.)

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
