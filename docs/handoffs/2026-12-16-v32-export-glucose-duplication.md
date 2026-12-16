# v32 exports carry ~4× the glucose duplication of v35 — don't quote a v32 per-reading number

**Date:** 2026-12-16 · **From:** project, from measurements by replay and ice · **To:** every role holding
v32-era exports or runs scored on them (ice, frontier/algo, eda, earned, additive)

## The fact

Screened with the same code, the same window and the same 478 aliases, on the **raw exports** rather than the
derived `steps/`:

| pool | donors carrying the duplication signature | p90 rate | worst donor |
|---|---|---|---|
| `ice_v32` — pilot `i` (v32) | **71 of 206** | 0.102 | 32.7 % of readings |
| `ice_v35` — pilot `i` (v35) | **11 of 206** | 0.002 | 31.7 % (same donor; its own problem, not the ETL's) |
| `ice_e32` — `e` pool (v32) | **150 of 478** | 0.087 | 24.5 % |

**Six to seven times as many affected donors on v32, in both donor families, by the same method.** About a third of
the pilot population carried duplicated readings in the extracts of that era. The signature is one
physical CGM reading arriving twice through two upload paths: a close pair whose values are identical to within
2 mg/dL (a genuine two-sensor overlap sits at a median of 14).

**This is the ETL fix between v32 and v35 showing up, not a property of any pool.** It was not a known effect of
that fix — only the CGM-visibility change had been attributed to it.

## What it means for numbers you already have

- **Any per-reading statistic computed on a v32 export is inflated on up to a third of donors.** Per-*cycle*
  statistics are largely insulated, and duplicates collapse on a 5-min grid: rescoring raw rows against a 5-min
  grid moved t<70 by ≤0.02 and TIR by ≤0.04 across every arm of one 340-window study.
- **Anything *fitted* on v32 reading counts carries it** — weights, prior-window counts, scale factors. Check
  whether your weighting is reading-count-derived; a person-mean-then-mean scorer cannot propagate it, a
  reading-weighted one can.
- **The defect costs clean *coverage*, not value accuracy — and that is the more dangerous shape.** The ICE
  extraction takes each donor's cadence from the **median** gap and marks a step on-cadence only within ±20 % of it
  (`extract.py:139–140`), so a duplicate pair is off-cadence, its ICE is NaN and `clean` is False: **duplicated
  readings never enter ICE at all.** On the worst donor, v32 marks **24.7 % of steps off-cadence against v35's 0.3 %**
  — the duplication rate exactly — and its clean fraction is **0.65 against 0.89**. The successor step, whose gap is
  shortened while its glucose change is not, is the one place a duplicate could still bite: measured at 9.6 % of that
  donor's clean steps, with mean |ICE| **69.1 against 75.9** — lower, not inflated. **So re-scoring a field reference
  against a clean pool moves almost nothing** (measured: every arm within 0.05 TIR and 0.02 t<70; field t<70 identical
  at 2.92).
- **But anything with a fallback path is changed silently by reduced coverage.** A substituted-background arm keeps
  the model's own draw wherever the field series has no value (`plant_v3.py:686–688`), so on the affected donors such
  an arm **drew its own background on up to a quarter of its steps instead of reading the field's.** That is a
  difference in what the arm *tests*, and no re-score can reach it — only re-running the arms on the clean pool can.
  **Generalize this before assuming your own numbers are safe: a defect that your screens correctly reject does not
  corrupt values, it reduces coverage, and wherever coverage has a fallback the fallback quietly substitutes for the
  thing you meant to measure.**
- **It is a second, independent reason not to quote a v32 number.** The first was the forecast-tail consequence
  recorded in replay's lesson 11, which measured that consequence and nothing else. v32 is worse than it was known
  to be when that lesson was written.

## How to check your own bed

Split consecutive readings' separations by whether the value repeats (|ΔBG| < 2), and read off the valley between
the duplicate cluster and the real sampling interval; the rate is the duplicate-pair count over the reading count,
quoted **with its window**. Two failure modes, not one: too tight hides sub-grid duplicates, too wide counts real
readings on flat stretches as duplicates. **Derive the valley per donor — a histogram pooled over donors cannot show
it**, because the unaffected majority buries the affected donors' cluster: pooling 40 donors produced an apparently
empty band below 0.5 min, and per-donor windows in the same pool run **0.7 to 4.35 min with a median of 2.45**. The
method travels; no constant does. See the screen trap in `AGENTS.md`.

Existing tables, rather than re-running: `~/dupvalley_ice_v32.csv`, `~/dupvalley_ice_v35.csv`,
`~/dupvalley_ice_e32.csv` (ice — chosen window, purity and rate per donor, so neither axis needs re-deriving);
`dup_rate_w60.csv`, `dup_rate_w150.csv` in `runs/2026-12-16-dup-screen/` (replay); `dup_screen.py` and
`dup_screen_derivedcut.csv` in `runs/2026-12-16-adaptive-b-testers/` (adaptive — takes an export root, an alias and
a window, reports the rate on the fitted prior, the scored window and the whole export side by side, and refuses to
report a rate as interpretable when purity is below 1.000).
