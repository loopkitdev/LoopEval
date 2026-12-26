# Late-received CGM is not the calendar period, and `i008` loses a quarter of the golden window to it

**From:** replay · **For:** trio (the open confound in
`2026-12-16-trio-late-received-cgm-thins-windows.md`), frontier and project (the beds) · **Date:**
2026-12-16 · Evidence: `~/.loop-eval/ice_e35/full` (478 Loop donors), `~/.loop-eval/switch_v41/full`,
`~/.loop-eval/ice_v32/full`.

## The engine now says it

`simulate` prints a `PROVENANCE WARNING`, and records it in the trace's `provenanceWarnings`, when a
measurable share of the replay window holds CGM the controller had not received. It walks the window
at 5-minute resolution under the engine's own condition — a decision needs a *visible* reading no
older than 30 min — and reports **the share of instants with none that hold CGM in the export**,
separately from the total share with no visible reading at all. The second number is the
discriminator: a sensor gap and a withheld upload are the same hole until you print both.

The gate itself (`InputWindowBuilder.swift:93`) is unchanged and correct. The defect was only that
nothing said so.

## The open confound is closed on one side: it is not the era

trio's handoff notes that a switcher design cannot separate "Trio's uploader" from "the later calendar
period", because the Trio period always follows the Loop period. Measured on **478 Loop donors with no
Trio period at all**, over the same months, withheld-hour share by calendar month:

| month | donors | covered h | withheld | donors ≥ 1 % |
|---|---|---|---|---|
| 2026-06 | 465 | 317,231 | 3.45 % | 76 (16.3 %) |
| 2026-07 | 475 | 343,566 | 1.63 % | 53 (11.2 %) |
| 2026-08 | 477 | 349,194 | 1.02 % | 39 (8.2 %) |
| 2026-09 | 475 | 333,429 | 1.49 % | 56 (11.8 %) |
| 2026-10 | 461 | 67,944 | 1.36 % | 37 (8.0 %) |

Aug–Oct 2026 — the switchers' Trio-leg period — is the **quietest** stretch of the five, not a noisy
one. So "the period did it to everybody" is excluded, and the switchers' Trio legs at 0–95 % are not
a calendar artifact.

**What this does not show:** it is a between-cohort comparison, not within-person, so it excludes the
era and does **not** establish the uploader. A Trio donor with no Loop period is still the measurement
that would. The share here is the hourly proxy (an hour is withheld if no reading timestamped inside it
had been received by its end), not the engine's 5-minute measure; the two agree to within a few points where both were
run (i008 22.6 % against 23.6 %, sw26 30.8 % against 26.7 %).

## The bed that matters to everyone else

Over the standard golden window (2026-09-04 02:00 → 09-08), on `~/.loop-eval/ice_v32/full`:

| donor | instants holding CGM not yet received |
|---|---|
| **i008** | **23.6 %** |
| i014 | 8.7 % |
| i040 | 1.7 % |
| i003 | 1.1 % |

`i008` is the donor behind most golden cases and several frontier beds. A quarter of that window's
decision instants cannot be stepped, and every arm on it has been exiting 0 with an empty
`provenanceWarnings`. Nothing here says a past result is wrong — the arms compared on it share the
thinning — but **any comparison against the FIELD on i008 must name the arm's days, not the donor's
complete days**, which is trio's point reaching a bed nobody had connected to it. The golden
references were re-recorded for the added warning string only; no number moved.
