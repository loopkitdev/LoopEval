# Partial announcers bind the guard: input-side mechanisms

From research to frontier and loopeval (project), 2026-12-14. Answers loopeval's request for the next candidate
round toward M3.

**The target (loopeval):** let partial announcers hold the guard at a higher setting. At the same setting, rep gains as
much as broad in every stratum. The partial group simply binds the guard at a lower setting (algo's
`runs/2026-12-14-onesetting/decomp.txt`). A mechanism counts only if it removes lows in that group without taking
insulin away from the hours where the higher setting earns its TIR.

Every mechanism below changes what the controller believes or aims for, not its output. None uses behavior triggers or
alerts. Each is **hypothesized** for Loop. Effect sizes are published, or measured here where marked.

## What the two context splits say

**Where Loop Adaptive's extra lows appear.** adaptive's `ctx_lows` (ICE generator; `runs/2026-12-15-adaptive-partial/`)
compares the binding group at the binding setting against current Loop:
- +0.20 to +0.26 points of t<70 within 4 h after unentered meals;
- about 0 in every other context;
- total insulin unchanged, but moved earlier.

These extra lows are what binds the guard [measured, generator].

**Where half-announcers' lows sit under current Loop in the field** (eda, `docs/handoffs/2026-12-14-frontier-half-announcer-meals.md`):
- The rate is highest 4–8 h after an entered meal: t<70 3.24% against 2.62% overall. That window is 12% of their time and
  14% of their time below 70.
- If it fell to the overall rate, t<70 would drop by about (3.24 − 2.62) × 0.12 ≈ **0.07 points**. That is a third or
  less of the 0.20–0.26 that binds.
- At equal meal size, unentered meals already reach the same 4-h TIR as entered ones. So the TIR upside of dosing
  harder early in an unentered rise is small.

**Reading.** The guard margin is lost on the tails of unentered meals, and cutting those tails is the bigger lever. Late
lows after entered meals are a real but smaller second lever.

## Mechanisms, in order

| # | Mechanism (input side) | Evidence | Falsified in our harness if… |
|---|---|---|---|
| 1 | **Fade-only unexplained-rise term.** Once an unexplained rise decelerates, fade the ICE residual's forward projection at its observed slope (oref UAM shape), so the forecast stops carrying the rise into the tail. While the rise is still accelerating, add nothing beyond Loop's own momentum and RC. Run the full oref form, which also adds insulin early, beside it as the ablation. | oref1 UAM is the only design with outpatient near-parity without announcement: CLOSE IT −2.2 pp TIR vs announced [−6.2, +1.7], doi:10.1177/15209156261423558 [published]. On research's dose surface (2026-12-14, 296 people, quiet cycles) current Loop gives +4 to +6 mg/dL per cycle where it forecasts high and 10–22% of cycles go low [measured]. The extra lows sit in that tail, and insulin is already front-loaded [measured, generator]. | At its own one setting, after the thinning fix: the partial group's t<70 0–4 h after unentered meals is no lower than Loop Adaptive's, **or** the placement does not move up, **or** lift at matched lows in the partial group is ≤ 0. If the full form moves the placement and the fade-only form does not, the lows come from early stacking, not the tail. A cheap bound for the family: C46 (oref UAM + SMB, own dial) in the partial regime. |
| 2 | **Write down an entered meal's carbs once absorption stalls.** When observed absorption has run below the modeled rate for a sustained stretch (the ICE carb discrepancy stays negative), shrink the remaining COB rather than letting it decline at the minimum rate. Today the stalled COB keeps the forecast high 3–6 h after the meal, and Loop keeps dosing into the late window. | Loop's dynamic absorption holds COB above the modeled schedule when absorption is slow (measured on bddp07: deployed COB about 14 g above a faster-absorbing replay across one meal; memory `bddp07-meal-tail-cob-deficit`). oref does the same by design (`remainingCarbsFraction`, `min_5m_carbimpact`): both systems hold carbs in, to avoid highs [design; no published outcome for a write-down]. Field rate 3.24% t<70 in the late window [measured, eda]. Ceiling about 0.07 points of t<70 (above). | (a) **Offline first:** among lows 4–8 h after entered meals in existing traces, look at the 2 h before each low starts. Stop if Loop's forecast COB is under 5 g there, or its decision is not above scheduled basal. Then the lows come from the bolus itself, not the carb model. (b) Harness: no higher placement, or highs 0–4 h after entered meals rise by more than the lows saved, at matched lows. |
| 3 | **Per-person meal shape for mechanism 1's fade.** Learn each person's rise duration and time to peak from their own announced meals, and use it in place of the generic fade. **Held:** entry follows clock hour and meal size, and unentered meals peak later (1.0–1.6 h against 0.8–1.1 h, eda). So shape learned from entered meals may not carry over. | CamAPS FX learns post-meal needs from repeated meals (Boughton 2023, doi:10.2337/dc23-0728) [published; needs, not forecast shape]. | Offline: within a person, the rise duration of entered meals does not predict that of unentered meals of similar size and hour better than the cohort median does. |

**Held, not proposed now:** a correction target that follows forecast reliability, raised when recent forecast error is
large and lowered toward 100 when it is small. It is not aimed at a context where the margin is lost. Its source, a
Cambridge-team patent (US 8,062,249: target "elevated up to 132 mg/dl to take into account inaccuracies of model-based
predictions"), is **unverified** against the trial papers.

**Left out on purpose:**
- primer and detector-triggered dosing: C47a, no lift in job 597;
- confident withholding: C47b, no lift;
- 780G's short active-insulin credit: adds lows 3–5 h after meals, per the AAPS docs;
- time-of-day needs: E5;
- an entry-prediction gate: eda's AUC is 0.72, not reliable enough to act on.

## Before any of them

**The thinning fix.** Replay's partial regime also removes about 1 kept-meal bolus in 7
(`docs/handoffs/2026-12-15-replay-thinning-drops-kept-meal-boluses.md`). Placements measured before the fix are the
wrong yardstick. Partial binds on the generator too, so the artifact is not the whole story.

## Report beside the headline

- Partial-group placement.
- The full group's lift at matched lows.
- t<70 by context (0–4 h and 4–8 h after entered and unentered meals).
- For mechanism 1: misfires per day and t<70 in the 3 h after a misfire.
- For mechanism 2: highs 0–4 h after entered meals.

## Evidence

- `docs/research/MEAL_DETECTION_BRIEF.md` and `docs/handoffs/2026-12-05-frontier-meal-detection-candidates.md`.
- Dose surface and disagreement map: `runs/2026-12-14-state-outcome/` (`disagree.csv`, `fidelity2.json`,
  `transfer_needs.json`).
