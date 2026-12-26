# GOALS.md — what LoopEval is trying to find right now

Set 2026-12-05 (Pete). Supersedes the 2026-08-24 goal (find candidates that improve outcomes when
meals are unannounced), which this one sharpens into a target on a named population.

## The goal

**A Loop dosing algorithm with which a representative population of people with type 1 diabetes
reaches time in range above 70% while announcing meals as much or as little as they choose, and
still holds that when far fewer meals are announced.** No meal announcements at all is the
stretch target. (Pete, 2026-12-05: announcing stays available, and most people will keep using
it.)

It serves two aims at once: handling unannounced meals, and reducing burden. With no meal
entries the algorithm has to find the meal on its own, and every meal left unannounced is one it must handle. Needing fewer settings to manage is the
second half of burden; the Loop Adaptive role (`docs/agents/adaptive.md`) carries it.

### The population: representative, estimated from the breadth of the BDDP

**The reference** is the commercial AID population. Omnipod 5's median TIR is 69% at the common
110 mg/dL target (61% at 120, 54% at 130–150; Forlenza 2024, doi:10.1089/dia.2023.0578, abstract);
the overall median across all targets is 64.2%. In the 110-target group, the paper's results
(text, from its Supplementary Table S5) give a median TIR of 59.9% for people bolusing under 4
times a day and 72.4% for 4 or more, with t<70 at 0.85% and 1.28%. Of that group, 34.7% of
children and 49.8% of adults run above 70% TIR (Table 3). The 12,519 / 25,121 group sizes come
from Insulet's summary. Control-IQ's
mean TIR is 70.5% over the first 3 months after switching (Kovatchev 2022,
doi:10.2337/dc22-1217). The BDDP pool's median is about 75%, and its least-engaged users still run
about 72%. A result on the pool, or on the ice pilot (i001–i207, field TIR about 74%), is a
result on the easy population.

**The data** is the BDDP's full breadth wherever it helps. The pool's eligible donors (5,794 in
the 2026-09 screen) contain thousands of people in the low-engagement, low-TIR region that the
reference population is weighted toward, so a larger bed means smaller weights and tighter
intervals than any small cohort can give.

- **The replay bed** starts with eda's representative cohort: 159 eligible donors, built
  2026-09-04 (*BDDP Cohort Justification*, `analysis/dist_views/screen_cohort.py`,
  `runs/2026-08-25-distributions/cohort.csv`). Its v33 export goes to `~/.loop-eval/rep_v33/full`,
  window 2026-04-01 → 10-07.
- **It grows to a broad sample of the eligible pool**, about 1,000 donors stratified by engagement
  (dosing × settings cells) × baseline field TIR, with the low-TIR cells over-sampled and donors
  drawn by hash within each cell. eda draws it; simulator exports it. The pilot stays a
  development bed.

**Making it representative: three estimators, reported together.** We can be confident that the
target is reached when all three agree; where they disagree, the disagreement is the finding.

1. **Engagement post-stratification.** Weight the dosing × settings cells to the reference
   engagement mix (eda's `rep_weights.csv`, Forlenza's <4 / ≥4 split).
2. **Engagement and outcome calibration (the headline).** Rake the weights so the weighted field
   TIR in each engagement half matches the reference (59.9 / 72.4). Trim
   extreme weights and report the effective sample size. Check it against the peer-reviewed
   figure: the weighted overall median should come out near 68.8% (the 110 target). On the
   159-person cohort it gives 69.1%, without that figure being targeted.
3. **Model-based standardization.** Across the whole bed, fit each person's outcome and change
   against their baseline covariates (field TIR and t<70, engagement, strategy, TDD, carb-entry
   rate). Predict it over the reference population's covariate distribution, and validate on
   held-out donors before trusting it.

Every engagement stratum is reported beside the weighted figures. A pooled, unweighted figure
describes nobody.

### The target

When announcing is optional, about 12% of people stop (range 5–20%), 25–35% announce some meals
and 50–68% keep announcing most of them. Our broad bed today is 13 / 27 / 60 by entries per day,
and announcing does not taper over months (research and eda handoffs, 2026-12-05,
`docs/handoffs/2026-12-05-frontier-eda-announcement-mix.md`,
`docs/handoffs/2026-12-05-frontier-announcement-mix.md`). The target is set on that mix, with a
burden condition so it can't be met by helping announcers alone.

- **Target, central case:** **weighted median TIR > 70%** with each person announcing as they do
  today (the replayed with-entries arm), the weighted share of people above 70% beside it.
  - **Which weighted median, and why it is stated here** (2026-12-19). The target means
    `loopeval_analysis.one_setting.wmed`: *the lowest value whose cumulative weight reaches half* — a
    true order statistic, no interpolation. Every published row uses it, so the tables are mutually
    consistent; what is not safe is any of them against an outside median. **This is named because the
    choice is of the same order as the margin it decides, and it is not stable:** on rep_v33's current
    Loop the step and interpolated medians differ by **0.105** TIR centrally and 0.059 with no entries
    (2026-12-24, ledger E102), while the best arm inside its replayed range is **0.43** short of the
    central target. The same difference read 0.403 and 0.195 before a correction to 19 donors holding
    11.8% of the weight (E81, E102), so it moves fourfold when a few donors near the middle move.
  - **The diagnostic, which fires on the symptom rather than on suspicion:** if two parties compare a
    median and disagree, **check the means first.** Means agreeing to the digit while medians differ by
    tenths cannot be the data, so it is the estimator. **Agreement on the means says nothing about the
    inputs:** two parties reading the same stats directory agree on every mean whether or not the
    directory is the right one. The check for that is the level itself against the last corrected
    entry — rep_v33 current Loop is 68.00 / 64.75 / 60.44 (own entries / stress / no entries, E81).
- **Burden condition, both required:**
  - *Stress case:* the target still holds at a high-drift mix of 29% stop / 19% partial / 52%
    full, with the least-announcing people stopping first. Stop = fully automated; partial = each
    person's entries thinned to half (`--candidate-carb-keep-fraction 0.5`; 0.25 reported beside).
  - *Non-announcers gain most:* in the fully automated regime (no carb entries, no user
    boluses), the candidate's gain over current Loop is larger than its gain in the central case.
- **Stretch:** weighted median TIR > 70% with no meal entries at all (`--no-carb-entries`, plus
  `--no-user-boluses` for the fully automated case), reported beside every result as the bound.
  Correction boluses are the person's own behavior and stay where the harness can keep them.
- **Guard:** weighted t<70 no higher than current Loop in the same regime, and at most 5% of
  people newly over 4% t<70. In the stress case the guard holds in each regime of the mix
  separately (stop, partial, full), not only over the blended mix: a candidate whose lows rise
  for the people who stop announcing fails, even when the people who keep announcing offset
  it (Pete, 2026-12-12). t<54 is reported beside every result, and an unusually large rise in
  it disqualifies a candidate.
- **One setting per candidate:** a candidate's dial (insulin needs, scale g) is placed once and
  used in every case and regime, because a person who stops announcing keeps the same algorithm.
  The regime or case that binds the guard sets it. The stress rows and the burden comparison
  (central vs no entries) are read at that one setting.
- **Small groups:** the 5% newly-over-4% line is coarse when a regime group is small (one person in 21 is
  4.8%). Report each group's size and count beside its share, and how often each group binds across the
  resamples. A setting bound by a group of fewer than about 50 people is read with that count in view.
- **Placements outside the grid:** a row whose placement sits more than about half a grid step outside a
  replayed regime that carries over a third of the bed's weight is flagged and the point measured before
  the row is published. Extrapolating a level is not the same as extrapolating a setting: E88's rep
  Loop Adaptive row stood 1.19 steps below its full-entry grid, which carried 0.52 of rep's weight, and
  measuring it moved the central gain by 1.4 TIR (job 790). Audited across both beds, that is the only
  offender in their history (`runs/2026-12-14-onesetting/extrap_audit.py`): the rest sit a fraction of a
  step out and are left alone.
- **A difference of threshold-crossings is not a difference.** Paired comparisons survive what absolute
  levels don't, because a data change that touches both arms cancels in the difference. The exception is
  a delta *defined by* thresholding a level: the newly-over-4% guard clause applies the 4% test to each
  arm's absolute t<70 before differencing, so it inherits the level's sensitivity in full — under one
  perturbation it moved 0.17–0.654 pp where the paired-mean clause moved 0.005 pp. So read any
  threshold-crossing count as a level statistic, and bound it: 1.62% of broad weight sits within the
  perturbation of the 4% bar, flips go both ways, and published placements sit clear of the dial top
  where near-bar donors concentrate (review and algo, 2026-12-15).
- **A number carries the object it was computed on, and a measure crossing beds carries the
  resolution and population it assumes.** Six corrections in one day (2026-12-15..16) were the same
  move, across four authors: a duplicate share measured on exports read as one about the scored
  arrays; a raw `decision_times.csv` median read as a property of a donor's scored grid, which
  carried a donor out of the bed for four hours; empty files read as unread ones, inverting a
  denominator; a deployed-era census bounded by its own query window read as complete, hiding half
  the available days (21 of 43); a module's compatibility stamp read as the behaviour of a code path
  that never calls it; and the broad bed's *sub-second* duplicate screen read as a clean result on a
  Nightscout-path export, where timestamps are stored to the second, so the screen's floor is larger
  than the quantity and it returns 0.000% by construction. So: before quoting a figure, name the
  object it describes and check the path can express it; before carrying a screen to a second bed,
  state the resolution and population it was calibrated on. The habit generalizes past measurement —
  when a defect shows up in a component's output, check its input before naming the component (the
  duplicate chain was the ETL, not the engine; the pilot forecast tails were the v32 export, not an
  engine term). **And checking the input is not sufficient, because an input error can *manufacture* a
  gradient.** The pilot residual table was wrong twice for two unrelated reasons — the v32 export, then
  an unfloored forecast comparison — and both times the shape looked like an engine finding. The second
  was worse than a confounder: it was **shaped like the finding**, touching 14.07 % of post-gap cycles in
  the 180+ band against 1.26 % of the matched reference, rising monotonically with gap length, so the
  artifact and the claimed gradient had the same shape. A uniform error would have moved every band and
  changed nothing. **So a clean monotone series is not evidence against an artifact** — the series being
  orderly is what an enriched artifact produces too (replay, 2026-12-16, TIDEPOOL-317). **The population is part of
  the frame too: a number from a subset, spent as a number about the whole.** A CGM-duplication screen run over the
  alphabetically first 40 of 210 donors was reported as a pool screen and bounded the defect at one donor; screened
  properly it is **twelve across two pools**, the densest at 1.43× the nominal reading grid. It was the second
  instance that day from the same author, and the harder one to catch, because the screen **came with a negative
  control** — three donors at 0 % confirming the discriminator separates — which is exactly what made it read as
  thorough. A negative control proves the instrument works; it says nothing about who it was pointed at. **So state
  the denominator beside the finding, and say which rows were screened** (replay, 2026-12-16). **The preventive form,
  which is cheaper than any of the detections above: compute at the point of use, and if a number must cross frames,
  carry its inputs rather than its result.** Every one of the day's frame errors — three denominators from one role
  in an afternoon, plus the window-derived parameters two others spent the day on — was a number correct in the frame
  it was computed in, carried into a frame where it was not. The role whose figures held had not been more careful;
  it had computed each one at the point of use, so there was no opportunity to carry it. **Re-measuring catches a
  wrong number; it cannot catch a correct number with a missing qualifier** — of four such errors from one author in
  a day, three were eventually caught by measuring again and the fourth could not have been, because the measurement
  was right and only the qualifier was absent (a directory listing published as "what is on disk", with no host named
  anywhere in it, from the one machine where the file was present). **For that one, only writing it for a reader with
  no context exposes it**: a stranger asks "on which box?" and the author does not, because they know. **And a carried number can
  point the wrong way, not merely be the wrong size:** the same CGM-duplication artifact read −1.02 and −1.08 TIR on
  the two windows that consume it and **+0.27 on the whole export**, so anyone deflating a scored-window estimate by
  the export-wide rate would have corrected in the opposite direction (adaptive, 2026-12-16). **And it reaches the prose, not only the figures:** C17 carried "the loss grows with
  insulin need" beside a table of TIR confidence intervals, where it reads as a TIR claim — true of the
  insulin shortfall (−9.2 U/day at ×1.0, −11.8 at ×1.2) and false of TIR, whose gap is flat. It would
  have passed any check asking *is this sentence true?* and failed one asking *true of what?* — and that
  second question has to be asked against the table the sentence sits beside, not the run directory it
  came from (trio, 2026-12-16; clause withdrawn).
- **A comparison carries the frame it was run in.** Running the right comparison in the wrong frame
  produces a confident number about an object nobody is making a claim about. Both of 2026-12-16's
  errors were this: a 3-day DTR window standing in for the bed, and a raw decision record standing
  in for the scored set — the second turning a 6.29%-against-1.58% alarm into a 0.39–2.91% share
  sitting at or below reference in both bands that fired. So the comparison runs on the frame the
  claim is made in, and **the frame is named beside the number** (replay, 2026-12-16).
- **Baselines, both reported:** current Loop (stock, the person's own settings) in the same
  regime, which is what the candidate must beat. And the person's field record with their real
  entries, which is what they have today. Under current Loop the central case is short of 70
  (field with entries 64.7% weighted on the pilot, 68.0% on the broad bed), so the candidate has
  to lift announcers as well.

### Milestones

| | Milestone | Owner |
|---|---|---|
| M1 | Baseline: current Loop and the best candidate so far (sc3g10 + per-person needs) on the cohort in the central, stress and no-entry cases, under all three estimators and per stratum. **Done 2026-12-05 on the broad bed** (E63, `docs/handoffs/2026-12-05-all-m1-baseline.md`), and **E63's levels are superseded**: it read current Loop (stock: pre-gr2, standard RC, no slow RC, no GBAF) 66.6 central / 62.0 stress / 45.4 no-entry, and as deployed (each donor's own integral RC / glucose-based application factor) 67.7 / 63.8 / 48.7 (feabe56f), all on the earlier simulated body and mostly-v32 exports. The same quantity — same bed, same arm, same cases, both weighted medians — on the person-trigger low-response body with v35 exports and the v37 mask is **current Loop 67.69 central / 65.95 stress / 58.10 no entries** (broad bed, 1,028 weighted of 1,055 scored, `weight_cal`, job 722, E78/E88); rep_v33 (145 weighted) is 68.00 / 64.75 / 60.44 (E81). What changed is the body and the inputs, not the estimator, and the no-entry case moves most (45.4 to 58.10) because the earlier body had people with no entries responding to lows far less; the 1.1 of central movement has not been split between body, export and mask. The as-deployed arm has no successor on the broad bed, which was never ordered; on rep_v33 it is 68.51 central as a weighted median, 68.52 as a weighted mean (frontier, 2026-12-25). This changes no M2 verdict: halfway from 67.69 to 70% is 68.85, which the M2 row's 72.3 clears. **the model-based estimator is discharged**, by E88 — estimator 3 applied to the M1/M2 levels and
per-person changes on both beds, validated on held-out donors and reported beside estimator 2. Two limits of that model,
from its owner: it predicts **levels** well (R² 0.64–0.85) and **changes** poorly (R² 0.1–0.4), so estimator 3 agreeing
with estimator 2 on levels is a stronger statement than on gains; and it is standardized over the calibrated bed's
covariate mix, because the reference population is known only through its margins, so where 2 and 3 agree part of that
is shared input rather than independent confirmation | frontier |
| M2 | Central case halfway from the M1 baseline to 70%, under the guard, with the burden condition met. **Reached 2026-12-15 in replay by per-person Loop Adaptive** at one setting (E78 rescored with `one_setting`, ledger E85; estimator 3 in E88): broad bed (`weight_cal`, 1,028 of 1,055 scored donors — the rest fail the documented coverage gates, 97.4% of weight) central 72.3 vs current Loop 67.7, no entries 65.3 vs 58.1 (burden +2.6), guard held in every case — **held at the boundary, as every arm placed this way is**: the setting is the largest gain that just satisfies the no-entry guard, which therefore has exactly zero margin by construction (no entries, weighted t<70 1.4418 against current Loop's 1.4418; own entries keeps +0.52, half entries +0.17). A setting chosen on one half of the bed passes the guard on the other half exactly half the time, for any arm, any bed and any sample size, because the two halves are interchangeable (measured: 50.7% of 400 splits; 46 to 52% for the reference arms at their own placements). That is a property of every largest-setting-under-a-guard figure in this file and the ledger, the reference arms' dials included, and says nothing about Loop Adaptive. The reported **gain** is sound and owes no correction — placing on one random half and reading the other gives +4.43 against +4.44 in sample, optimism +0.004 TIR, since one scalar fitted against a bed-level constraint barely overfits. What does carry information is how far the setting must back off for the guard to hold on resamples of the bed, and what that costs against the full-bed gain of +4.62: g 0.80 holds in 93.6% of 4,000 random halves at +4.18 (0.44 less), g 0.78 in 99.3% at +3.98 (0.64 less). Full-size bootstraps give the same rates, because a half drawn from a finite bed varies as much as a resample of all of it; these are rates over resamples of this bed, and a new sample of the same size would pass less often. So read "passes the guard" as "passes at the boundary", never as a margin (adaptive, 2026-12-25; the 400-split figures re-derived by review, the 4,000-split and bootstrap figures not yet); model-based mean gain +4.0 (broad) and +2.8 (rep_v33). Stress is about 70 (70.7 broad, 68.2 rep), so M3 is open. The generator (E84, corrected in E103: its Loop arms had carried deployed integral RC for 39 of 166 donors) holds the shape with a smaller central gain (+1.8 to +3.0 median over the two trainings, 163 donors unweighted, the lower one not clear of zero); additive (E86) gains about +4 in every case but does not show non-announcers gaining most. **Rescored on the TIDEPOOL-304 fixes** (exact slow RC recompute, each bolus to its nearest meal; replay jobs 791/797, checked by review): every level row, binding group, burden verdict and guard share holds. Both sides of every comparison were scored in one run under one mask, which is what the stock full-entry arms landing at ΔTIR exactly 0.000 on all 1,055 donors demonstrates — read that row before any other, because this bed's stored job-722 stats were scored on neither disruption CSV but on the arrays' own `excl` field, and differ from either CSV by up to 0.365 TIR — the size of the effects measured here, which is why the baseline was rebuilt from the arrays (replay lesson 8; the two CSVs themselves differ by under 0.1 h of excluded time, 23 of 1,066 donors at all, and score identically on this bed — review, bed-wide). The rule the bed enforces: score from the arrays, and never mix a stored stat with a freshly scored one. The partial regime rose by +0.29 to +0.32 TIR in every arm, current Loop included, and with it t<70 by +0.025 — the thinning fix, so paired lift is unchanged and the partial regime's absolute low-side levels are read from the rescored stats. The guard is certified against the near-duplicate-sample artifact — scored arrays that are not on a uniform grid, carrying up to 48% more samples than the window has five-minute slots, so the periods holding the extras are over-weighted when samples are counted equally (created downstream of ingest: the donors ranked worst are essentially clean in their own CGM records — e324 0.39% against 41.8% in its array — and the scored grid is built from decision cycles, not CGM readings, so no ingest-side change reaches it; mechanism under investigation by replay, and bounded to 18 of 1,055 donors, bimodally rather than as the tail of a gradient. Real CGM-side duplication also exists, on almost entirely different donors, array-vs-export density correlating at Pearson +0.037 — two independent artifacts sharing one signature, and the upload-side one largely does not reach the scored arrays). Thinned to the engine's own ≥4 min convention over all 37,980 donor-arms, no arm's verdict changes on either clause, and the closest passing arm keeps 0.772 pp of headroom against a largest move of 0.215 pp. The paired clause is immune (0.00093 pp); what moves is per-donor level membership — 58 donor-arms cross 4% and 30 guard memberships flip. **Scoring convention, set 2026-12-15: TIR is scored on a uniform CGM-cadence grid** (5 min), because the published real-world TIR distributions the cohort weights are calibrated to are themselves a percentage of readings on that grid — score the quantity the calibration targets. A per-decision-cycle figure answers "what the controller experienced" and is named at the point of use. Interval weighting was considered and rejected: it gives the last reading before a gap a weight proportional to the gap, which imputes across gaps and would silently reintroduce the recovery-window exclusion ruled against above, and its magnitude is governed by the cap chosen rather than by the data (median Δt<70 moves 55-fold between a 1× and an uncapped cap). Adopting the uniform grid costs a median 0.0156 TIR — a rounding change, not a restatement — and the guard is certified under it at 5.30× margin (closest passing arm 4.100%, 0.900 pp of headroom against a 0.170 pp largest move, 31 membership flips). Separately and regardless of convention, some cycles are scored twice: the field’s own `dosingDecision` stream writes a cycle in two phases about 250 ms apart, the ETL carries both rows into `decision_times.csv` without deduplicating near-simultaneous decisions, and the replay then faithfully steps at each recorded decision time (trace timestamps match that file 100% on both the worst and a clean donor; across e324’s sub-second pairs `mode` is identical 100% of the time and the differences are a null-then-value pattern, so it is one decision written twice). That is an ETL dedup, not an engine change. Dropping the second of each pair restores e324’s median step from 185 s to 306.8 s. The duplicating state is episodic per donor rather than era-wide — a donor carries it for a month or two and leaves it, affected months differing between donors — so no pool is uniformly contaminated and no blanket re-export is owed. It does reach both beds: 46 of 1,275 donors across the five live pools are above 1% sub-second steps over their whole record, rep included (h22 4.8%, d17 3.5%, h07 3.5%). **Screen on the share inside the scored window, not over the record:** 36 donors read more than twice as high in window as over their record (e324 9.4% → 19.4%, x340 5.7% → 19.2%, cy51 0.35% → 2.5%), because a 27-day window can sit inside the duplicating episode. 21 donors are over 1% in window, 8 over 10%. Only one kind of pair reaches a scored grid, which cuts the population threefold: where the two phases land on the same millisecond `compact.py` already collapses them (46 of the 134 donors above 0.2% are mostly-exact, i040 among them, whose deduped and as-is grids are identical to 0.000 TIR), while e324's land about 250 ms apart and survive. On distinct sub-second pairs — the ones that survive — **16 donors exceed 1%, not 46**, and the worst donor on the combined measure is among the least affected in practice. The ETL dedup is still owed, because relying on a downstream `drop_duplicates` to cover the exact half is accidental protection that breaks the next time compaction changes. Two populations share the bed with structurally different grids: donors with recorded field decision times replay at those instants, while 87 of rep’s 159 donor dirs carry none and replay one step per CGM sample — the convention applies to both, and only the first can carry this artifact. Measured on the worst-affected broad donor (e324, 19.2% in window), the whole thing is worth about **0.7 TIR in the weighting and 0.2 TIR in the trajectory**: counting the same trace per-cycle rather than on a uniform grid moves TIR −0.710 (t<70 +0.55), and deduplicating the records moves it +0.233 with t<70 −0.104, which is small but not bookkeeping — the replay then doses at 8,712 instants instead of 10,785. Per-cycle counting still differs from uniform-grid by −0.562 on the deduped trace, because that donor’s Loop genuinely cycled faster than every five minutes, so the dedup does not substitute for the convention; both are needed. The remaining irregularity is genuine: that donor’s Loop really did run about 11,400 cycles in 28 days. The guard’s own gate is a threshold on an absolute per-person t<70 and so is the one place the convention reaches a comparison rather than a level: 1.62% of weight sits within the perturbation of the 4% bar and flips go both ways, but the binding group is by definition the one with the lowest own placement and therefore the one furthest from its dial top, so a published setting can only be reached if every group sits near its top at once — the binding placement is clear by construction rather than by luck (Loop Adaptive binds no entries at 0.837, 0.63 steps clear, 0.35% near-bar; the one group above its grid top, stress full at 1.70% near-bar, never sets the published value). The beds also differ in grid regime, completely rather than in mix: 81 of rep's 147 weighted donors (35.3% of its weight) carry no recorded field decision times and replay one step per CGM sample, against 0 of broad's 1,056. Those grids are near-uniform rather than uniform — median step 300.0 s and no sub-second steps, but 0.8–7.4% of steps outside 295–305 s and 1–6% of slots missing to real CGM gaps — so the convention is a small effect there rather than a null one, in the direction gaps dictate rather than duplicated decisions. Measured rather than assumed, though, the comparability worry does not survive: both rep regimes already sit at a median step of 300.0 s, so the uniform-cadence convention moves rep by a median 0.003–0.031 TIR and at worst 0.75, and the one channel by which regime could reach a *gain* is the guard gate, since a threshold on an absolute level sets the placement, and that channel is measured rather than assumed: the 31-donor group that sets rep's Loop Adaptive placement is 33.8% CGM-cadence by weight against a bed that is 35.4%, so the placement is set under both regimes in very nearly the bed's own proportion, with 0.00% of that group near the 4% bar and 10.4 grid steps of dial-top clearance. The two beds differ on Loop Adaptive's central gain, rep +2.5 against broad +4.6, for two reasons: where the setting is placed (broad binds the no-entry group, 40% of resamples over all 1,028 donors; rep binds its partial group, 73%, 31 donors, 0.20 of weight), and a rep level that E88 published from an extrapolated full regime and job 790 then measured, worth 1.4 of the gap. Estimators 2 and 3 now agree that rep's central gain is the smaller one. Rep's burden is the stronger for it (+1.75 median, up from +0.36), because the central gain fell and the no-entry gain did not | frontier, using additive's headroom curve, eda's detection numbers and research's mapped candidates |
| M3 | Central and stress cases above 70% under the guard, non-announcers gaining most, on field-calibrated replay and the natural-experiment holdout; the no-entry stretch reported | all |

### What counts as evidence

**Field-calibrated replay of the cohort** is the primary evidence, and the natural-experiment
holdout checks change prediction. The ice generator (more people, held-out behavior) and the
additive simulator (ground truth, headroom) are supporting evidence. A win that only shows on a
generator is a hypothesis until replay agrees: on goal5, the generator's +4.5 became +1.5 to
+2.5 on real data.

## Second track: situations where people reliably go low

Set 2026-12-13 (Pete). Cohort scoring averages rare situations away, so a change that matters a
great deal to someone in a rare situation never moves it. Example: a lunch bolus leaves several
units on board, then a walk starts with a 75% needs preset. This track finds those situations
and fixes them with changes that act only when the situation is present.

1. **Find (eda, field data).** Start from the lows, below 70 and below 54 separately. Describe the
   3 h before each one using only what Loop could see at the decision time: IOB, recent boluses
   and carbs, preset starts and ends, time of day, recent lows, the forecast, and pump and sensor
   events. Group lows that share a recognizable setup. For each setup report:
   - relative risk: P(low within 2–3 h | setup) against matched times without it;
   - reach: share of people affected, and events per person-year;
   - severity: depth, duration, IOB at the crossing of 54.

   Flag setups where Loop's forecast said BG was fine before a low.
2. **Catalog (project), `docs/situations.md`.** One entry per situation. Each entry gives:
   - the definition;
   - risk, reach and severity;
   - whether Loop can see the situation coming;
   - whether replay represents the mechanism (for example, the replay body does not become more
     sensitive during exercise);
   - the candidate fix and where it stands.
3. **Fix (frontier).** A targeted change acts only in its situation. It changes the controller's
   inputs, not its output (AGENTS.md).
4. **Bar.** A targeted fix passes on two counts:
   - a clear win inside the situation: its worst events, and the share of affected people who
     improve;
   - no measurable cohort cost (non-inferiority, which is cheap because the fix is off elsewhere).

   Where replay can't represent the mechanism, the additive simulator builds the situation with
   known physiology. Review checks both parts.

## Third track: simulators that predict outcomes

Set 2026-12-14 (Pete). Replay, the ice generator and the additive simulator are judged by how well
they predict what really happened when people changed something: the natural experiments in the
BDDP (settings edits, algorithm and platform switches), scored on the held-out list in
`docs/credibility/`. Better prediction makes every candidate result more trustworthy. Each
simulator tracks its prediction performance over time, and focuses on three areas:

- **lows:** the change in time below 70 and in low episodes;
- **individual variation:** per-person predicted change against the field, not only the cohort mean;
- **hourly needs variation:** the change by hour of day.

Project keeps the scoreboard, `docs/credibility/prediction-scoreboard.md`: one row per simulator and
date, on fixed metrics.

## Role milestones (detail in each overlay's *Current goal*)

| Role | Current milestone |
|---|---|
| frontier | Candidates toward M2: daytime drift (C45), detection and withholding for low-engagement people (C47); late or high-start announced meals (C48) were rejected (no lift, extra lows on meals entered high). Size them on eda's `2026-12-05-frontier-where-tir-is-lost.md` — corrected three times on 2026-12-18 and read **per column, defaulting to the recoverable one**, which *is* the quantity a candidate is sized against (what fixing the worse half of a context would return). Announced meals lead it by **+4.49 [+4.25, +4.75]** against the 2.4-point gap, every resample above. **The two columns are different estimands, not one quantity at two precisions, and can order a pair in opposite directions** — daytime drift over unannounced rises on the recoverable column (+0.19 [+0.07, +0.32]) and the reverse point estimate on the ceiling, where that pair is tied and **the column asserts no order on it** (published as `unannounced rises − daytime drift | +0.08 [−0.27, +0.41]`), the two columns differing by +0.27 [+0.04, +0.50] — so **an ordering from one column must never be read back onto the other**. Resolution floors are per pair and per column; the handoff carries them, this file quotes none |
| eda | Situations track step 1: low-precursor setups ranked by relative risk, reach and severity (above). Also: the three estimators' weights and model; the broad ~1,000-donor sample drawn; cohort refreshed on v33 |
| additive | Meal-detection headroom: TIR and t<70 recovered against detection delay and meal-size error |
| ice | Tier-3 t<70 passes; the cohort enrolled and scored per stratum |
| research | Literature review delivered; meal-detection and fully-closed-loop methods mapped to testable candidates |

## Constraints on what counts

1. **Data-driven / learned strategies are allowed**, but every such candidate must report:
   - **data needed before it becomes effective** (days/weeks of history — sweep it);
   - **reliability of the tuning over time** (does a parameter fitted on month 1 still
     hold in month 3? drift across settings-eras?);
   - **hold-out evaluation**: fit on one period, score on a disjoint later period; never
     score on the fitting window;
   - **leakage audit**: an explicit statement of what information the mechanism used at
     each decision time and proof it is all ≤ that time (no future CGM, no future carbs,
     no end-of-window settings). `--oracle-*` modes are for bounding headroom only, never
     for a deployable candidate.
   - all of the above **across multiple patients**, not one.
2. **Breadth, weighted to who gains most**: the payoff is greatest in the less-engaged, lower-TIR
   strata. Report every stratum, and never accept a candidate that helps the core by hurting the
   targeted strata.
3. **Safety axis is non-negotiable**: TIR ↑ AND t<70 ↓, with t<54 as the guard (AGENTS.md).
   A win on one that costs the other is not a win. A candidate may move overall insulin needs up
   or down to meet this, so the comparison is TIR at matched lows.
4. **Fidelity before frontier**: a candidate result on a donor whose deployment-faithful
   replay isn't validated is a hypothesis, not a result.

## How to evaluate (binding — see docs/FRONTIERS.md → Scoring for the full definition)

- Sweep reference and candidate on the **same dial** (`--candidate-insulin-needs`).
- Verdict = **dominance in the operating band**, with **block-bootstrap CIs**. The
  **weighted cohort** figure is the headline, with every stratum reported beside it.
- Run two regimes per donor:
  - **announcement-suppressed**: `--no-carb-entries` (+ `--no-user-boluses` for fully
    automated). This is the target regime;
  - **natural**: the donor's real announcement behavior passes through. A candidate must not
    hurt people who do announce.
- Report the operating-point delta alongside lift ("what changes for THIS user as tuned").

## Where the history lives

Every candidate tried — including the ones that failed — is recorded in
**[docs/candidates/](candidates/README.md)**: one entry per mechanism, with the runs it
was tried in, the numbers, and the verdict. Add an entry *before* running a new
candidate (status `planned`), and update it when the numbers are in. A candidate that
isn't in the ledger didn't happen.
