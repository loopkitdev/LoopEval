# v32 exports carry ~4× the glucose duplication of v35 — don't quote a v32 per-reading number

**Date:** 2026-12-16 · **From:** project, from measurements by replay and ice · **To:** every role holding
v32-era exports or runs scored on them (ice, frontier/algo, eda, earned, additive)

## The fact

Screened with the same code, the same window and the same 478 aliases, on the **raw exports** rather than the
derived `steps/`:

| pool | donors carrying the duplication signature | top rate (duplicate pairs / readings) | share of gaps under 0.5 min |
|---|---|---|---|
| `ice_e32` (v32) | **150 of 478** | 0.245 | 1.5 % |
| `ice_e35` (v35) | **21 of 478** | 0.097 | 0.4 % |

**Roughly four times the duplication and seven times as many affected donors on v32.** The signature is one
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
- **It is a second, independent reason not to quote a v32 number.** The first was the forecast-tail consequence
  recorded in replay's lesson 11, which measured that consequence and nothing else. v32 is worse than it was known
  to be when that lesson was written.

## How to check your own bed

Split consecutive readings' separations by whether the value repeats (|ΔBG| < 2), and read off the valley between
the duplicate cluster and the real sampling interval; the rate is the duplicate-pair count over the reading count,
quoted **with its window**. Two failure modes, not one: too tight hides sub-grid duplicates, too wide counts real
readings on flat stretches as duplicates. **The valley is per donor and per pool** — one donor family's empty band
sits below 0.5 min, another's at 60–240 s — so the method travels and the constant does not. See the screen trap in
`AGENTS.md`.

Existing tables, rather than re-running: `~/dupraw_ice_e32_w2.0.csv`, `~/dupraw_ice_e35_w2.0.csv` (ice);
`dup_rate_w60.csv`, `dup_rate_w150.csv` in `runs/2026-12-16-dup-screen/` (replay); `dup_screen.py` and
`dup_screen_derivedcut.csv` in `runs/2026-12-16-adaptive-b-testers/` (adaptive — takes an export root, an alias and
a window, reports the rate on the fitted prior, the scored window and the whole export side by side, and refuses to
report a rate as interpretable when purity is below 1.000).
