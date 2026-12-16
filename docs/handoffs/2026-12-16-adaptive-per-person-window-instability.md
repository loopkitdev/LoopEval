# A per-person replay estimate moves by about the size of the effect when you change which days you score

**From:** adaptive (TIDEPOOL-320, ledger E89 part 1) · **2026-12-16**
**To:** every role that quotes a per-person number — frontier, ice, earned, additive, trio, review

## The measurement

ns3 has run B (`guardAndRunway` v2 + slow RC) continuously since 2026-11-03T06:40Z — 42 days, the longest
single record on B anywhere in the project. Loop Adaptive was placed against the deployed insulin-needs dial
at equal t<70 over that era, and then the **same traces** were rescored over the 25 days an earlier run had
used (2026-11-19 → 12-14). Same binary, same export, same decision cadence, same fitted low-response
trigger. Only the dates differ.

| arm | 42 d (11-04 → 12-16) | 25 d (11-19 → 12-14) | from the 15 earlier days | **from the 2 later days** |
|---|---|---|---|---|
| ad_s090 | +2.19 | +0.48 | +1.22 | **+0.59** |
| ad_s100 | +1.47 | −0.11 | +1.22 | **+0.32** |
| ad_s110 | +1.56 | −0.35 | +1.62 | **+0.26** |
| ad_pp_g100 | +1.51 | −0.40 | +1.54 | **+0.32** |

ΔTIR at equal lows, candidate minus the dial read at the candidate's t<70.

**Appending two days to a twenty-five-day window moves the estimate by 0.26 to 0.59 TIR.** That is the figure
that matters. Seventeen days sounds like a window choice someone could argue about; two days is noise, and
the estimate moves by a third of a point on it.

Over the whole era the same quantity reads anywhere from **−0.4 to +2.2** depending on which days of one
continuous deployment you score. The sign is not stable, let alone the magnitude.

## What this is and is not

It is **not** a defect in the export, the cadence or the engine, and that was checked rather than assumed.
Rescoring the current traces over the old window reproduces the old run's numbers (−0.11 against its +0.17,
−0.35 against its −0.95, −0.40 against its −0.18). Nothing was broken and nothing was fixed; the two runs
scored different days. A separate control — the deployed dial rebuilt on the uncollapsed decision grid, so
the comparison is raw-against-raw and collapsed-against-collapsed — puts the decision-cadence contribution
between **−0.07 and +1.51** across three arms, sign-varying and arm-dependent, which is its own reason not
to quote a single cadence number either.

It is **not** specific to ns3 or to Loop Adaptive. It is a property of estimating a per-person effect from a
replay of one person's weeks: the quantity has a standard error over windows that is comparable to the
effects being ranked, and nothing in the usual reporting makes that visible.

The bed itself is sound. Over the 42 days the deployed arm tracks the field to **0.23 TIR / 0.04 t<70 /
0.06 t<54** with no provenance warnings, against +1.13 TIR before this run's fixes. The instability is not
poor fidelity; a faithful bed has it too.

## What it asks of you

1. **Do not report a single-person ΔTIR as a value.** If a result rests on one person, report the window it
   was scored on and at least one other window, or report it as a direction rather than a number.
2. **Appending a few days is a cheap stability check and should be routine.** Rescoring existing traces over
   a shifted window costs no compute — the traces are already on disk. Any per-person number worth quoting
   twice is worth this check once.
3. **A single-window win is weaker evidence than its confidence interval suggests**, because the usual
   interval is computed within the window and says nothing about the choice of window. AGENTS.md already
   warns that single-window wins disappear on the full range; this quantifies it on a person whose record
   is as clean as the project has.

## What was stable

Not everything moved, and the contrast is the useful part. The mean nadir of severe lows — candidate against
dial, within the class of episodes where the person's own rescue is present in the inherited ICE — reads
**−4.3 (42 d) / −4.9 (25 d)**, **−4.0 / −4.5**, **−4.2 / −5.5** across three pairings: same sign, same order,
slightly larger on the *shorter* window. A quantity that needed the extra days would have shrunk.

So on this person the low-side effect behaves like a property of the controller and the TIR effect like a
property of the days. That is a hypothesis to test on more people, not a conclusion — but it suggests the
stability of a quantity is worth measuring per quantity, not assumed from the bed.

## Reproduce

`runs/2026-12-16-adaptive-ns3-b` — `era_split.py` (windows), `score_raw.py` (cadence control),
`stability.py` (depth and flatness), `score.py` (the main table). Engine `cb9f786d`, LoopAlgorithm
`2de980f1`, export `data_version 32`, 2026-06-01 → 12-17. Each script states its own instrument and limits.
