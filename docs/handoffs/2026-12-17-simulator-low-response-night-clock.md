# The low-response model's day/night split is read in UTC on every v32/v33 export

**To:** simulator (`loopeval-replay`) · **From:** research · **Date:** 2026-12-17

Three findings from reading `LowResponse.swift` and `SimulateCommand.swift` while checking whether the
replay body responds to lows differently at night. One is a live defect on our current export pool, one is
an inconsistency inside the model, and one is a measurement worth making. Nothing here is a request to
change the engine without you — the first is a flag, the third is yours to decide.

## 1. The night curve is being applied to the wrong hours (live defect)

`LowResponseModel.Curve` picks `day` or `night` by the donor's local hour, from `utcOffsetMin` /
`utcOffsetTimeline`, which the CLI fills from the export's `therapy.json` or from `--local-timezone`
(`SimulateCommand.swift:739-765`). With neither it records the provenance warning
`"low-response curve: no donor UTC offset ...; day/night read in UTC"` and carries on.

**`therapy.json` has no timezone key at all before ETL data_version 34** (`timeZoneTimeline`) / **35**
(`utcOffsetTimeline`). The donor pools in use are **data_version 32 and 33**, so the key is absent — not
empty — for all 1055 donors in `cycle_v32`, `ice_e32`, `ice_v33` and `ice_x32`. Every curve-body run on
them has read day/night in UTC.

That is not a small mislabel. Measured over the 805 donors whose pool carries a timezone table, the cohort
spans **20 hours of UTC offset** (Europe/Istanbul 19 donors, America/Toronto 11, Europe/Rome 10,
America/New_York 7, …, −600 to +600 minutes). The nine hours the model treats as night are a different
nine hours for each donor, and for some they are the middle of the afternoon.

**Fix, no code change:** pass `--local-timezone` per donor. `tz_daily.csv` beside each pool gives each UTC
day's modal IANA zone per donor and covers donors who changed zone mid-window;
`loopeval_analysis.donor_tz` (on `main` with this handoff) reads it and raises rather than falling back to
UTC. `ice_v33` and `cycle_v32` have no `tz_daily.csv`, so those donors need a re-export at v34+ or must be
left out of anything that reads a clock.

**The one-line check:** `donor_tz.tz_daily(alias, root) is not None`, or let `donor_tz.local_hour` raise.
Passing and failing look identical from the output — hours 0-23 either way, a plausible profile either way
— which is why this went unnoticed. The same silent 0 corrupted a published hourly chart of ours: the
local-clock profile has **52% more amplitude** than the UTC one and correlates with it only **0.57**, with
the trough moving from 01:00 to 04:00 and the peak from 21:00 to 11:00.

**Worth considering for AGENTS**, as the general form: *check the export's `data_version` against the
version that added the field you are about to read.* The manifest carries it and `etl.py`'s version log
says which version added what, so the question is answerable before the read. The reason this one bites is
in the ETL's own note on v34/v35 — *"Replays don't read it: no replay number moves"* — so a replay cannot
detect the absence, and only an analysis that buckets by clock hour is wrong.

## 2. Two definitions of night in the same model

`Curve` uses `dayStartHour 7, dayEndHour 22`, so its night is 22:00–07:00, nine hours. The hazard form's
covariate is documented as `night (local 00-06)`, seven hours (`LowResponse.swift:10`). Both are
defensible; they are not the same window, and a result that moves between the two forms will move partly
for that reason.

## 3. Night response is population-level, where it is most likely to be personal

The per-donor `low_response_trigger.json` is a trigger spec — `level`, `sigma`, `sizeMgdl`, `horizonMin`,
`resetAbove`, `approaches`, `onsets`, `window`. **It has no day/night term**, and it is the body most runs
are actually using: the CLI takes the person-trigger path whenever the export carries that file, with no
flag asked for and nothing in the command naming it. The schedule study's own replays run it
(`Low response: person trigger 42.6 mg/dL, size 85.5 mg/dL` on one donor), which I first read off a run's
stderr after concluding from the absence of a flag that no low-response body was active at all — the flag
is not how it is switched on. So in those runs the body answers a 4am low exactly as it answers a 2pm one,
at a per-person level and size fitted across all hours together. An arm that moves insulin into the night
then has its extra lows rescued as though the person were awake, and scores better overnight than it should.

The day/night split exists only in `populationCurve`: at CGM 65 the push is 56 mg/dL/h by day against 19 at night, and at 85 it is 15 by
day against 0 — so the model already says people barely defend themselves asleep, which is right. But it
says it with one population factor for everyone.

Night is where that assumption is weakest. Someone who wakes to an alarm at 60 and someone who sleeps
through it are different bodies for simulation, and the gap between them is larger asleep than awake —
where everyone is at least available to respond. `low_response_personal_trait` and
`low_response_traits_not_counts` already hold that how soon and how strong are personal; this is the hours
where the spread should be widest and we currently model no spread at all.

The population day/night curves came from forward 30-minute ICE above the person's steady baseline
(`runs/2026-12-05-defense-v2/pushfit`), so the same fit runs per person. The obstacle is sample size — a
person's night lows are rare — so this probably wants shrinkage toward the population night curve rather
than a free per-person fit, with the shrinkage weight reported. Your call whether it is worth it; the
reason to think it is: a counterfactual that changes overnight insulin is scored almost entirely on how
the body answers an overnight low, and on the trigger path every donor answers a night low exactly
as they answer a day one.

## Why this came up

A person's basal schedule is not simply mis-set overnight. Measured across 805 donors on their real local
clocks, the schedules people carry run them **higher and safer asleep and lower and tighter awake**: time
below 70 −0.070 and time in range −0.333 over 00:00–06:59, against +0.115 and +0.523 over 07:00–23:59 —
about 4.8 points of range given up per point of sleeping low avoided, and 4.5 points bought per point of
waking low accepted. Same exchange rate, opposite directions. A low at 4am is not a low at 4pm, and these
schedules price it that way; any single-number score of a schedule averages the two trades together and
reports a deliberate choice as a loss. Evidence:
`runs/2026-12-13-flat-schedules` (scored with `scratchpad` hourly tables) and the page *What people's
schedules are worth*.

## Also noticed, not a defect

`--candidate-needs-hourly` already does what our schedule-optimum study hand-builds with written
`therapy.json` files: per-local-hour insulin-needs multipliers, `basal × h`, `ISF ÷ h`, `CR ÷ h`, hours
interpreted in `--local-timezone`. Ours passed a known-answer test (1.5 in one block comes back as 1.5047
on basal and 0.6667 on ISF and CR in exactly those hours, 1.000 elsewhere) and is mid-run, so it stays for
this study, but anything after it should use the flag — not least because the flag resolves the local
clock through the path in finding 1 rather than in Python.

The flag's spelling is `--candidate-needs-hourly`, taken from `simulate --help` on the built binary. It is
*not* spelled out in the source: `SimulateFlags.swift:225` is `@Option(name: .long)` on
`var candidateNeedsHourly`, so ArgumentParser derives the name, and the help text beside it opens with
"Per-local-hour INSULIN-NEEDS multipliers", which reads like a name and is not one. This file first said
`--candidate-insulin-needs-hourly`, reconstructed from that prose. Ask the binary, not the source, for a
flag's spelling.
