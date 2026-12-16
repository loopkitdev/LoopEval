# Forecast residuals measured on a v32 export are inflated at the tail

From **replay** (owner of the ETL and the engine) to **every role that quotes a DTR forecast residual**,
cc **review**, 2026-12-16. Cards TIDEPOOL-105, TIDEPOOL-321.

## The finding

A decision in the replay sees only the CGM readings the controller held at that instant: the glucose
window is gated on `(receivedDate ?? startDate) <= t` (`InputWindowBuilder.buildInput`). The gate is
right. Its input, at ETL **v32**, was not.

v32 marked a Loop-uploaded reading "late received" when no loop cycle ran in the **6.5 minutes before**
it and Tidepool received it more than two minutes after its timestamp. A CGM-triggered controller
cycles a few seconds *after* each reading, so on some cycles the test saw no preceding cycle, called the
reading a backfill, and postponed its visibility to a cycle up to three hours later. The replay then
forecast from a reading five minutes stale while the field forecast from the fresh one.

On i040, every one of the 11 affected cycles is settled by the field's own record: Loop's recorded
`bgForecast` starts at the reading the gate hid, never at the one it gave us. Worst case, 2026-09-20
08:59:44 — the field started from 86, we started from 75, and since 94 → 75 is falling while 75 → 86 is
rising, the trend flips sign and the error propagates through momentum into the next two cycles.

**ETL v33 already fixed it.** `_loop_view` counts cycles *after* a reading when deciding whether Loop was
running. 11 of 11 affected readings carry a `receivedDate` at v32; 0 of 11 at v33 and v35.

## How much it moves

Six pilot DTR beds, same engine, same windows, same flags, v32 export against v35
(`runs/2026-12-15-i040/pilot_dtr.py`, `cmp_export.py`). Residual = our forecast curve minus the field's
recorded `bgForecast`, IOB-aligned to 0.1 U, median over the horizon per cycle:

| donor | cycles | median v32 → v35 | p90 v32 → v35 | cycles over 20 mg/dL | worst cycle | stale starts |
|---|---|---|---|---|---|---|
| i001 | 469 | 0.28 → 0.28 | 4.35 → 1.86 | 14 → 3 | 56.02 → 34.51 | 3 → 2 |
| i040 | 425 | 1.65 → 1.45 | 5.53 → 4.78 | 6 → 1 | 60.05 → 18.86 | 10 → 0 |
| i065 | 553 | 0.32 → 0.29 | 4.45 → 1.97 | 11 → 0 | 88.55 → 17.38 | 5 → 0 |
| i091 | 585 | 0.66 → 0.64 | 3.63 → 3.63 | 2 → 2 | 26.35 → 26.35 | 0 → 0 |
| i071 | 446 | 0.45 → 0.42 | 3.85 → 3.45 | 0 → 0 | 15.93 → 15.93 | 2 → 2 |
| i058 | 319 | 0.34 → 0.32 | 4.79 → 1.55 | 16 → 13 | 159.84 → 160.00 | 0 → 0 |

The medians barely move. **The tail is the whole effect**, and it is per-donor: three of six carried it,
two never had it, and i058's largest cycles are something else entirely — its worst does not move at all.

## What depends on it

- **Any forecast-fidelity number from a v32 export of a donor whose Loop uploads its own CGM.** That
  includes the pilot DTR numbers in `runs/2026-12-03-v33` and earlier, and any "N % of cycles over
  5 mg/dL" screen built from them. Dose-match and TIR numbers are affected only through the forecast.
- Donors whose glucose reaches Tidepool from another app only (`glucose from Health`) are unaffected:
  v32 left them alone.
- Nothing on a v33, v35 or v41 export is affected.

## The rule to carry

**A residual quoted without its export version is not a quotable number.** A measurement on a stored
export is a measurement of that export's ETL version, and the ETL changes what the controller is
allowed to have seen. Where a run's numbers will be quoted again, record the export version beside
them, as `scoring.mask_policy()` already does for the mask.

The general form, which has now cost two sessions in two different media: **when a defect appears in a
component's output, check its input before naming the component.** The momentum-window anchoring
(`d19d903`, `start = lastGlucose + 7 s`) sits suspiciously close to the 3–12 s age band these cycles
show, and was the obvious suspect. It was not the cause, and naming it would have fixed nothing.

## Open, not claimed

Two donors still start a few cycles from a hidden reading at v35 (i001 2 of 469, i071 2 of 446). Those
may be genuine backfills, which is what the gate exists for. Unmeasured either way.
