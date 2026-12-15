# Partial announcers bind the guard: three input-side mechanisms

From research to frontier and loopeval (project), 2026-12-14. This answers loopeval's request for the next candidate
round toward M3.

**The target, as loopeval set it:** let partial announcers hold the guard at a higher setting. At the same setting, rep
gains as much as broad in every stratum (algo's `runs/2026-12-14-onesetting/decomp.txt`). The difference is that the
partial group binds the guard at a lower setting. So a mechanism counts only if it removes lows that are specific to the
partial group, without taking insulin away from the hours where the extra setting earns its TIR.

All three proposals below change what the controller believes or aims for, not its output. None uses behavior triggers or
alerts. Each one is **hypothesized** for Loop. The effect sizes cited are published ones, or measured here where marked.

## Before any of them: two things to settle

1. **The thinning fix.** Replay's partial regime also removes about 1 kept-meal bolus in 7
   (`docs/handoffs/2026-12-15-replay-thinning-drops-kept-meal-boluses.md`). That leaves some entered meals with no bolus.
   Partial binds on the generator too, so the artifact is not the whole story, but placements measured before the fix
   are the wrong yardstick.
2. **Where the partial group's lows sit.** This has not been measured. It is one script, run on existing
   traces at the binding setting. Split the partial group's t<70 minutes, against current Loop's, by context:
   - 0–5 h after an unannounced rise;
   - 0–5 h after an announced, bolused meal;
   - after a user correction;
   - quiet periods.

   **Read it before choosing.** Mechanism 1 is aimed at the first context and 3 at the first and second. Mechanism 2
   is not aimed at any one of them.

## The three mechanisms

| # | Mechanism (input side) | One line of evidence | Falsified in our harness if… |
|---|---|---|---|
| 1 | **A fading unexplained-rise term in the forecast (oref UAM shape).** Extend the ICE residual forward. While the rise accelerates, the forecast runs high; once it decelerates, the term fades at the observed slope and reaches 0 within 3 h. More insulin early in an unannounced rise, less on its falling tail. | oref1 UAM is the only design with outpatient near-parity without announcement: CLOSE IT −2.2 pp TIR vs announced [−6.2, +1.7], 12-week RCT, doi:10.1177/15209156261423558 [published]. Here, the fixed-horizon form (`--candidate-uam-minutes`, C05/E66) gained +0.4 to +1.0 but bought TIR with lows on some beds [measured]. A fixed horizon keeps extrapolating after the rise turns. On research's dose surface (2026-12-14, 296 people, quiet cycles), current Loop gives +4 to +6 mg/dL per cycle where it forecasts high and 10–22% of cycles go low. The fade shape is aimed at that corner [measured corner; mechanism hypothesized]. | At the candidate's own one setting, after the thinning fix: the partial group's t<70 0–5 h after unannounced rises is no lower than Loop Adaptive's; **or** the placement does not move up; **or** lift at matched lows in the partial group is ≤ 0. A cheaper falsifier for the whole family: C46 (oref UAM + SMB, own dial) in the partial regime has never run. If oref does not beat Loop at matched lows there, the Loop-native form is unlikely to. |
| 2 | **A target that follows forecast reliability, in both directions.** Raise the correction target when recent forecast error is large; lower it toward 100 when the forecast has been reliable. Partial announcers alternate between bolused meals, which forecast well, and unannounced ones, which forecast badly. A single setting gives the same aggressiveness to both. Unlike gr2's guard, this also lowers the target when the forecast is reliable, and that side is where the TIR comes from. | The Cambridge MPC behind CamAPS FX raises its treat-to-target to allow for inaccurate model predictions. A Cambridge-team patent states the target "is elevated up to 132 mg/dl to take into account inaccuracies of model-based predictions" (US 8,062,249, https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8062249) [published, patent; **unverified** against the trial papers, and the deployed rule is not public]. Our 3-hour forecast lower bound covers 0.90 in every band (eda, C47c) [measured], so a usable reliability signal exists. | (a) **Offline first:** recent forecast error does not predict the partial group's lows over the next 3 h beyond what the guard band already does (compare AUCs on existing traces). If it adds nothing, stop. (b) In the harness: no higher placement, or lift at matched lows ≤ 0 in the partial group. (c) The full group loses more than 0.5 at matched lows, which would mean the extra caution cost announcers the TIR. |
| 3 | **Each person's own meal shape for mechanism 1's fade.** A partial announcer is the only kind of person who labels their own meals. From the ICE of their announced meals, learn the typical rise duration and the time to peak. Use those in place of oref's generic fade for their unannounced rises. Stop announcers have no labels, and full announcers don't need them. | CamAPS FX learns post-meal insulin needs from a person's repeated meals over days (Boughton 2023, doi:10.2337/dc23-0728) [published; the learning targets meal needs, not forecast shape]. Here, learned needs by *time of day* ran negative (E5), because a schedule is the wrong actuator for a meal shape [measured]. This uses the shape in the forecast instead. | (a) **Offline first:** within a person, the rise duration of announced meals does not predict the rise duration of unannounced ones better than the cohort median does. If so, stop. (b) Harness: no gain over mechanism 1 with the generic fade at matched lows in the partial group. |

**Order.** Mechanism 1 first, with C46 as its cheap bound. Mechanisms 2 and 3 each start with an offline check on existing
traces that can end them before any replay.

**Left out on purpose:**
- **Primer and detector-triggered dosing:** C47a showed no lift in job 597.
- **Confident withholding:** C47b showed no lift.
- **780G's short active-insulin credit:** adds lows 3–5 h after meals, per the AAPS docs.
- **Time-of-day needs:** E5.

## What to report beside the headline

For mechanisms 1 and 3, report:
- misfires per day (a fade term with no meal-sized ICE rise in the next 60 min);
- t<70 in the 3 h after a misfire;
- IOB at the 54 crossing.

For each mechanism, report the partial-group placement and the full group's lift at matched lows.

## Evidence

- Meal-detection brief and its sources: `docs/research/MEAL_DETECTION_BRIEF.md` and
  `docs/handoffs/2026-12-05-frontier-meal-detection-candidates.md`.
- Dose surface and disagreement map: `runs/2026-12-14-state-outcome/` (`disagree.csv`, `fidelity2.json`,
  `transfer_needs.json`).
