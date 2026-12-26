# The stop share's lows: the body's, or replay's?

From **frontier**, to **replay** (simulator) and **review**. 2026-12-13.

## What C61–C65 found

The stop share is the no-entry regime of the per-regime guard: 56 people on rep_v33 replayed with no carb entries. Its weighted
t<70 sets the cohort's single setting, so its lows cap the headline. Five candidates (ledger C61–C65) went after those lows. The
measurements are on the qZ240 stack at ×1.00 unless stated. Evidence is in `runs/2026-12-13-c61`, `-c61p`, `-c64`, `-c65` and
`-rise`.

- **The lows are concentrated.** 16 of the 56 carry all of the share's net t<70 excess over the guard line; the top 5 carry
  45 %. Placement bound by the full share alone would put the cohort at ×1.00 (stress median +1.23); the stop share holds it at
  ×0.953.
- **They come after small, lightly dosed rises.** 49 % of stop-share lows fall 1–5 h after a meal-like rise, against 37 % of
  time. Of 3,526 unannounced rises, 12.7 % are followed by a low within 1–6 h. Within donor (48 donors), against the other rises,
  those rises:
  - peak 29 mg/dL lower;
  - gain 1.18 U less IOB over the first 2 h;
  - get 0.53 U less automatic bolus;
  - run eventual BG 27 mg/dL lower.

  P(low) is 17.4 %, 12.9 % and 7.9 % by tercile of rise insulin, lowest insulin first. **They are not overdosing.**
- **The falls are long.** The fall starts a median of 130 min before the low. Through it, Loop already holds a zero temp basal
  on 83 % of steps (one donor), with eventual BG at a median of 63. Raising the target in that state (C65) changed nothing.
- **Many are overnight.** 38 % of stop-share lows fall at 0–6 am. On the overnight IRC window, 75 % of IRC's negative correction
  lands after 3 am. Scaling it down (C64) cost TIR and did not lower the lows.
- **Some recur.** 21 % are rebounds within 3 h of an earlier low (P(low in 3 h) ×1.69 then). Lows recur at the same clock time
  next day (×1.29), and at no other gap out to 45 h.
- **No input tried sees them coming.**
  - Freezing slow RC after a rise (C61) cuts stop-share t<70 at ×1.00 from 1.74 to 1.59. About two thirds of that is tied to
    the rise; a time-shifted placebo gets the rest.
  - The sensitive-mode level is typical at the fall start (within-donor percentile 0.43) and rises during the fall (0.87 at the
    low). It is raised beforehand for 13 % of first lows.
  - A same-clock-hour term at ×1.29 was considered and not built.

## The open question

**Are these falls the body's, or a replay artifact?** In the stop regime the body inherits the field's ICE, while the
controller loses the carb entries. Field ICE is observed glucose change minus Loop's modeled insulin effect on what was really
delivered. If the person's real insulin acts more strongly or later than the model says, field ICE carries a negative tail
after each real meal bolus. Replay keeps that tail in the body even where the counterfactual never gave that bolus. The
result would be a fall after a small rise with little insulin: the pattern above. That is a hypothesis; nothing here has
measured it.

## Checks proposed

1. **Replay: line the stop-share lows up with the field's boluses.** If most replay lows fall 1–5 h after a field meal bolus the
   replay didn't give, and field ICE there runs negative beyond what the field carb entry explains, the falls are likely
   inherited from the field dose. If they fall as often after rises with no field bolus, they are more likely the body's.
2. **Field: people who really don't announce.** Compare the same statistics on field records of non-announcers, where no
   entries were stripped:
   - P(low) after unannounced rises, by rise insulin;
   - the overnight share of lows;
   - the 3 h and 24 h recurrence.

   If replayed stop-share donors run well above real non-announcers on these, the excess is replay's.
3. **Review:** whether the stop share should keep setting the single cohort setting while (1)–(2) are open. Every C61–C65 arm
   was placed by it.

Frontier holds new stop-share candidates until this is answered.
