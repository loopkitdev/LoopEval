# Validation report — measured-ICE replay simulator

**Subject:** the LoopEval replay simulator (`loop-eval simulate --candidate-counterfactual`), the engine in
`Sources/EvalCore/Engine/`, and the scoring path in `analysis/loopeval_analysis/`.

**Report date:** 2026-12-16. **Tree this report was built against:** `main` at 9c1a310f; ETL `DATA_VERSION` 42;
controllers `LoopAlgorithm` and `OpenAPSSwift` as pinned submodules. §1.2, §6.7, §7.6, §11 and §12 were amended
later the same day against `main` at ba7cf6e2, to add a registered prediction that failed and one further scope
limitation; the rest of the report has not been re-verified against that tree.

**Amended 2026-12-17: a size claim withdrawn, and the measurement that replaces it.** §6.3, §6.6, §7.3 and §12
reported that replay under-predicts the size of a TIR change about threefold, on the ratio of the predicted spread
to the reference's. That comparison sets a component's variance against a total's and cannot support the claim; it
is withdrawn, together with the half of the operating rule that rested on it. Raised by the user. The
reference-on-prediction slope that replaces it was then fitted from the event rows by a second role and is
reported in §6.3: **the scaling is not the defect (slope +1.32, interval containing 1); an intercept of +1.88
points, at every edit and flat across edit classes, is.** No simulation was re-run for either amendment — the fit
uses the predictions and reference values as published — and no other section was re-verified.

**Status of this document.** This is an internal credibility assessment written to the structure of FDA's
*Assessing the Credibility of Computational Modeling and Simulation in Medical Device Submissions* (2023) and
ASME V&V 40. **It is not a regulatory submission and does not claim submission-grade credibility.** The project
has not frozen the model, has not pre-registered its validation plan as a whole — individual predictions *are*
registered with acceptance criteria before their runs, including one reported here as failing its criterion
(§6.7) — and has run no prospective human study.
Where the two frameworks ask for evidence we do not have, this report says so rather than substituting
something else. Its purpose is to state, in one place and in auditable terms, **what has been checked, how, on
what data, and what the model is and is not fit to answer** — so that a reader can tell a supported claim from
an unsupported one without reconstructing it from commit history.

---

## 1. Question of interest and context of use

### 1.1 Question of interest

> For a given person with type 1 diabetes using an automated insulin delivery (AID) system, what would a
> specified change to the dosing algorithm or to their therapy settings have done to their glucose control over
> a past period, had the change been in effect?

### 1.2 Context of use (COU)

The model is used to **rank and size candidate changes to an AID dosing algorithm before any of them is tried on
a person**, and to decide which candidates are abandoned, which are developed further, and which are proposed to
the upstream Loop/LoopAlgorithm project as opt-in experiments.

**Inside the COU:**

- Paired comparison of a candidate dosing algorithm against a reference algorithm, on the same people and the
  same calendar days, reported as a cohort-level difference with uncertainty.
- Ranking candidates against each other and against the *insulin-needs dial* — the aggressiveness adjustment any
  user can already make — on ΔTIR (70–180 mg/dL) and Δ time-below-70.
- Screening for safety-relevant regressions in the low range, as a disqualifier.
- Replay fidelity diagnostics: whether our reconstruction of a person's recorded therapy reproduces the dosing
  decisions their deployed app actually made.

**Outside the COU, explicitly:**

- Any claim about a named individual's expected outcome. Results are cohort statistics; single-person,
  single-window results are treated as hypotheses, not findings.
- Clinical decision support of any kind. The model informs engineering choices, not therapy.
- Absolute levels of severe hypoglycemia (see §7.2) or the magnitude of any low-range change (§6.4).
- Prediction of outcomes for a **dosing strategy** switch (temp-basal ↔ automatic bolus), for which no tool in
  the project has demonstrated ranking ability.
- Prediction of which individual gains from a **controller** switch (one app to another). This was tested
  against a floor registered before the run and the floor was not met (§6.7).
- Any population not represented in the donor pool (§8.3).

### 1.3 Model risk

Model risk under V&V 40 is *model influence* × *decision consequence*.

- **Influence: high.** For a candidate change, the simulation is at present the *only* quantitative evidence of
  therapy effect. No animal model, bench test or clinical datum substitutes for it.
- **Decision consequence: high in principle, bounded in practice.** The modeled error is insulin dosing, whose
  failure mode is hypoglycemia, which can be immediately dangerous. The consequence is bounded by the fact that
  the model's output does not reach a person directly: a candidate that passes is proposed to an open-source
  project as an **opt-in, off-by-default experiment**, reviewed independently there, and reaches users only
  through that project's own release process.

**Assessed model risk: high.** The credibility evidence below is therefore reported with its gaps named, and
the project's own rule is that no simulated outcome counts until replay fidelity is demonstrated first
(`docs/agents/verification.md`).

---

## 2. Model description

### 2.1 What is simulated and what is not

The central design choice, and the one that most determines the evidence needed, is that **the controller is not
modeled — it is executed.**

| Element | Treatment |
|---|---|
| Dosing algorithm | **Real code.** Loop's `LoopAlgorithm` package, or oref via `OpenAPSSwift`, run as pinned git submodules. Not a reimplementation. |
| Decision cadence | **Real.** Taken from the person's recorded decision times where the export has them; otherwise CGM-driven. |
| Pump actuation | **Modeled.** Delivery quantization, pulse truncation (e.g. Omnipod `floor(rate·dur/0.05)` pulses), bolus duration. |
| Insulin pharmacokinetics | **Modeled.** The deployed insulin model per donor; a custom curve where a donor ran one. |
| All other physiology | **Measured, not modeled** (see §2.2). |
| Person's behavior | **Inherited from the record** (carb entries, manual boluses, overrides, rescue carbs), at their recorded times and sizes. |

### 2.2 The counterfactual substrate

Glucose under the candidate's doses is propagated as

```
counterfactual_BG[t+5m] = counterfactual_BG[t] + observed_ICE[t] + insulin_effect(candidate doses)
```

where **ICE (insulin counteraction effect)** is everything that moved the person's glucose that the modeled
insulin action did not: carbohydrate absorption, endogenous glucose production, exercise, illness, sensor
artefact, and rescue carbohydrate. ICE is *computed from the person's own recorded trace*, not generated.

The consequences of this choice run through the whole of this report:

- **Strength.** The only physiology written down is insulin action. The rest of the person's month enters at its
  real times and real sizes, with no fitted cohort model and no scenario generator. Day-to-day variability is
  common to both arms and cancels from the paired difference, so paired effects are resolved far more tightly
  than levels.
- **Fundamental limit.** ICE is **frozen**. The person's reactions stay where the record put them even when the
  candidate changes what there was to react to. This is not a defect to be fixed within this model; it is the
  model's definition, and it bounds the COU (§7.1).

### 2.3 Two non-simulating modes used as instruments

- **Decision-time replay (DTR)** — both arms see the identical real history at every cycle and only *recommend*;
  no feedback, no trajectory. This is the fidelity instrument of §5.1–5.2, not an outcome tool.
- **Identity configurations** — `--cf-identity` (candidate delivers exactly the field's doses) and `same_config`
  (candidate and baseline configured identically). Used as the regression gate of §4.1.

---

## 3. Data

### 3.1 Provenance

| Source | Description |
|---|---|
| Tidepool Big Data Donation Project exports | The working pool. Device and app records from consenting donors, extracted via a data warehouse and transformed by the ETL in `analysis/loopeval_analysis/tidepool/`. |
| Nightscout sites | A small number of individually consented users, fetched live, carrying the project's longest windows. |

All donors are identified in this report and in the repository **only by alias**. Real identities, site URLs and
tokens are excluded from the repository by standing policy (`AGENTS.md` → Privacy). Donor data is held only on
machines enumerated in private configuration.

### 3.2 Working pools

- **pilot** — a little over 200 Tidepool donors, stratified by dosing strategy and carb-entry habit, exported at
  the current ETL version.
- **e32 / broad bed** — a larger pool used for population-scale scoring; 1,055 donors scored, 1,028 carrying
  weight after three pre-declared gates (≥ 75 % of days with closed-loop data, TDD ≥ 5 U, ≥ 50 % Loop fraction).
  The 27 scored-but-unweighted donors were individually verified against the measures file: **all 27 fail the
  day-coverage gate and none passes all three.**
- **bddpNN** — a handful of older, longer exports carrying the earliest fidelity work.
- **switcher cohort** — 27 people who moved from Loop to Trio, used for cross-controller work; 13 replayable.

### 3.3 Data quality controls in the ETL

The ETL is versioned (`DATA_VERSION`, currently 42) and each export carries a manifest. Defects found and fixed
include: double-counted boluses mirrored through HealthKit; schedules stored as offsets from *local* midnight;
per-donor insulin model inference; dated delivery limits; user-set temp basals that block algorithm dosing;
second-app dose records on co-uploading days; pump-clock schedule shifts; edited-carb reconstruction; and
`dosingDecision` rows written twice per cycle (merged in v41 within a threshold **derived** from the measured
separation, p95 742 ms, against the shortest genuinely distinct cycle gap on a clean donor, ~1.9 s — not a
chosen constant).

**A quality control the project added after being burned:** each export may carry `replay_config.json` naming
the flags a faithful replay of that donor requires. `simulate` checks every run against it and against the
export manifest, prints a `PROVENANCE WARNING`, and records it in the trace, which the scorer re-raises. Two
failures of this control cost whole analyses before it existed — a stale export that replayed automatic boluses
as manual (130 severe lows against the field's 26), and a donor run without its required flags showing ~9× the
field's time below 54.

**As of 2026-12-16 the manifest also carries a per-file sha256 and byte count**, compared on load, because the
previous check (presence and age) could not detect a modified export. A deliberately modified export now warns
and names the file; an unmodified one warns zero times.

### 3.4 Holdout discipline

A 30 % holdout was drawn 2026-11-18 (`scripts/draw_holdout.py`, seed 20261118), by person, stratified by pool ×
whether the person has a settings edit:

| Stratum | People | Held out |
|---|---|---|
| pilot, settings edits | 82 | 25 |
| pilot, controls only | 121 | 36 |
| e32, settings edits | 280 | 84 |

**Rule:** held-out people are excluded from any analysis that chooses a setting, gain, tolerance or tool.
Scoring them is permitted; if anything changes because of their scores they become calibration data and a new
list is required.

**Honest limit, stated in the source document:** settings already chosen on the full event set before the
holdout was drawn — specifically the faithful filter and the 0.41 budget discount — are **calibrated, not
validated**, on these events.

---

## 4. Verification

Verification asks whether the model is solved correctly — whether the code does what it was specified to do.

### 4.1 Identity checks (mandatory regression gate)

After any change to the engine or the dose path: an identical baseline and candidate configuration must give
**Δdose ≈ 0 at every step**, and the counterfactual must equal the recorded trace. A failed identity check
invalidates everything downstream of it, and the project treats it as a hard stop rather than a tolerance.

The strongest form, used as the primary gate where stored traces are involved: **bitwise equality of the stored
glucose arrays**, which implies equal TIR, t<70 and t<54 under *any* subsequent mask, and therefore cannot be
defeated by a masking discrepancy.

### 4.2 Golden reference suite

`python scripts/golden.py check` runs **25 short cases, one per simulation mode**, and compares *every* trace
field against recorded references. The suite covers:

| Group | Cases |
|---|---|
| Counterfactual, manual-bolus policies | `frontier_a`, `frontier_b`, `frontier_iob_adjust` |
| Controller variants | `frontier_ircc_gbaf` (integral RC + glucose-based adjustment factor), `frontier_timeaf`, `frontier_temp` (temp-basal strategy), `frontier_curve` (custom insulin curve) |
| Shipped experiments | `frontier_gr` (guard + runway), `frontier_slowrc` (gr2 + slow RC as shipped) |
| Input manipulations | `frontier_thin` (thinned meal entries), `candidate_schedules` (replayed settings edit), `patient_isf` (body decoupled from controller), `grid` (legacy fixed 5-min grid) |
| Identities | `cf_identity`, `same_config` |
| Non-counterfactual | `open_loop`, `dtr`, `dtr_ircc`, `dtr_gr`, `dtr_pkg`, `dtr_gr_dup` |
| Other controllers | `openaps`, `loop_mimic` |
| External plant | `plant_behavior`, `plant_v1` |

**Discipline:** a change that should move nothing must return all identical; a change that moves numbers on
purpose must name the cases it moves in its commit message and re-record them. Plant cases replay a *recorded
transcript* and stop at the first request that differs, so the doses sent to a plant are verified too — a class
of defect identity checks cannot see, because the controller's IOB counts a dose the body never received and
every step still looks self-consistent. One historical commit sent no plant bolus to the plant at all and passed
every other check.

**Most recent full result: 25/25 identical** (2026-12-16, after the input-path audit of §4.4).

### 4.3 Scoring-path verification

One scoring exclusion is in force, and only one (ratified 2026-12-15): the **outage interval**, with
`post_hours=0`, an empty CGM-gap list, and the valid reading bracketing a gap **kept**.

Verification of the scoring path has produced its own defects, each silent:

- **A missing mask file read as "no outages."** A scorer whose mask paths did not resolve scored every replay
  unmasked: one donor read 7,119 points instead of 1,411, worth **+27 TIR**, and turned a clean identity check
  into 296 donors apparently differing. An absent mask is now a hard error, never a default.
- **Mask timestamps are sub-second.** Flooring to whole seconds widens each window and drops boundary samples —
  one donor, 59 of 6,192 samples, 0.15 TIR. Comparison is now at full precision.

**Provenance stamping.** `scoring.build_exclusion(...)` returns the mask *and* a record derived from the
arguments actually used: policy, post-hours, the pool-relative outage path with its sha256, and explicit counts
of what was excluded. A mask that excluded nothing says so numerically rather than by absence. The reason this
is a verification control and not bookkeeping: a stored statistic whose record does not say what it masked
**cannot be compared with a freshly scored one**, and two scoring conventions in circulation previously forced a
baseline rebuild.

**Quantified cost of the superseded convention**, so stored results remain readable: also excluding the pre-gap
reading moves a paired lift by **−0.0003 TIR with no donor changing sign** — so stored statistics scored that
way are usable *for deltas* but must not be mixed with fresh ones in one table. Excluding a 60-minute recovery
window after a gap is a materially different proposition: it moves absolute TIR by **+0.44** and flips 7 donors
in 250, and is therefore admitted only as a fidelity exclusion with evidence, never on the argument that the
controller was flying blind.

### 4.4 Input-path verification (fault injection)

Completed 2026-12-16 (`main` 72a81303). **Each of the twelve files of a donor export was emptied in turn, with
the same two-day replay run each time.** This was done because reading source code predicts a system's behavior
on *present* inputs well and its behavior on *absent* inputs badly — fallback branches execute only in the state
no normal run is in. Three defects were found, and the author reports **four of the twelve behaved otherwise
than source reading had predicted**:

1. **An empty glucose file turned a 357-step window into zero steps and exited 0** — no notice, empty provenance
   warnings. No number was produced, so no downstream reader could have noticed. The engine now refuses: a trace
   with zero steps is not a result.
2. **A partial therapy file silently used the newest settings at every cycle.** The input builder fills an empty
   slice from the last available value, for sensitivity, basal, carb ratio and target alike. Measured on one
   donor as running a post-switch ISF of 60.01 at every cycle, printed as though it were a configuration. Now
   four provenance warnings carrying the covered fraction **and the first segment's date**.
3. **An empty dose file warned only about a body-sensitivity fallback**, not about the material fact that the
   controller replays believing no insulin was taken. Now warned explicitly.

**Verification of the fix:** golden suite 25/25 identical, and the new therapy warning confirmed **absent** for a
donor replayed inside its coverage — i.e. the warning was checked for false positives, not only for firing.

### 4.5 A verification defect found in a verification artifact

Recorded because it bears on how much weight the above can carry. An end-to-end hash test written to catch
silent-failure defects **passed on its first run because a flag was misspelled**: the binary exited on the
argument error and the replay never happened. The project's standing conclusion, written into its shared
standard, is that **a check that cannot fail is worse than no check, because it gets quoted** — and that the
remedy is structural (make the empty case a hard error, a null digest, or an explicit count) rather than
attentional.

---

## 5. Validation — replay fidelity

Fidelity validation asks whether the model reproduces the real system **as it behaved**. It is a necessary
precondition, not the claim the COU rests on; §6 is that claim.

The checks are ordered, and the order is enforced: **nothing downstream of a failed forecast check means
anything.**

### 5.1 Forecast fidelity (primary)

**Standard.** Under DTR, every simulated forecast must match the field's recorded `bgForecast` within a few
mg/dL, **ranked by worst case (maximum point delta), not average.** Comparison is restricted to IOB-aligned,
same-dose-state cycles: a field record whose IOB is measured after a just-decided dose is not comparable with a
pre-dose simulated forecast. Agreement at t₀ is discarded as meaningless, since both arms share the current CGM
value.

**Accepted exclusions — three, and only when concretely proven for the specific cycle, never assumed:**

| # | Exclusion | Evidence required |
|---|---|---|
| a | Cancelled or incomplete bolus | Requested bolus ≫ delivered; sync-id amount ≠ delivered; transient IOB spike-and-revert |
| b | Backfilled glucose (a reading the app received late) | Not directly observable; manifests as a missed loop cycle |
| c | Sub-second CGM timestamp wobble | Second-precision storage; effect necessarily tiny |

**Anything else is a real discrepancy to be fixed** — decoding, settings or model — not an exclusion. This is the
control that has done the most work: the project's record is that *most* of its historical wrong answers came
from inputs (stale exports, dropped suspends, mis-flagged boluses, wrong retrospective-correction mode), and
**physics was rarely the cause.**

**Illustrative per-donor result** (one donor, 425 cycles, after its input defects were fixed): median per-step
error **1.46 mg/dL**, median eventual-BG error **2.00 mg/dL**, with **9 of 425 cycles (2.1 %) above 20 mg/dL** in
two clusters and the sign balanced 207/218. The same investigation records a methodological caution worth more
than the number: the ten worst cycles sharing a sign is a property of a *tail*, not a bias — rank worst-case
first, but read the distribution before naming a cause.

**Mode screening.** Re-running the same DTR under standard, integral and clamped-integral retrospective
correction showed standard winning by 2.6× on every statistic, which *confirmed* the recorded configuration
rather than leaving it an open possibility. The project's rule is to run such a screen even when the expected
answer is "already correct".

### 5.2 Dose fidelity (secondary — only meaningful once §5.1 passes)

**Standard:** worst-case agreement **≤ 0.05 U (bolus) or U/hr (temp basal)** on matched cycles.

**Critical measurement convention, which has twice produced spurious mismatches:** the comparison must be made
against **what was actually delivered** (the trace's `delivery[]` stream, or real dose history), never against
`devicestatus`, which is a *post-dose* snapshot whose dose fields are residuals after the just-enacted dose; and
never against `predictions[].baselineDose`, which is a **recommendation**, not a delivery. Recommendation and
delivery are different streams that legitimately diverge — a deployed app records its recommendation straight
through cycles where the pump is disconnected while delivering nothing.

### 5.3 External-plant reconciliation

Where an external body model is attached, the insulin the plant reports receiving must equal the candidate's
delivery stream over the same window, and plant boluses must equal the trace's `plantBolusU`. As noted in §4.2,
identity checking cannot substitute for this.

### 5.4 Deployment-faithful configuration

Replay fidelity is conditional on reproducing the *deployed app*, which differs from the algorithm package.
Per donor: insulin model, retrospective-correction mode and era, deployed-app emulation flags, overrides,
edited-carb reconstruction, and hidden toggles (one donor's glucose-based adjustment factor was found only by a
replay screen, from a `UserDefaults` toggle with no visible setting). `docs/loop-algo-classes.md` enumerates the
behavior classes.

**A validation step specific to new data sources:** a stock sensitivity sweep's TIR-versus-t<54 curve must pass
through the site's real deployed operating point. If it does not, the recorded configuration is wrong and is
fixed before any number from that site is used.

---

## 6. Validation — predictive validity under change

**This is the validation that the context of use actually rests on.** Section 5 shows that replay reproduces a
person's month as it happened. It does **not** show that replay predicts what happens *when dosing changes*, and
every candidate verdict depends on that second claim.

### 6.1 Design: natural experiments

**The method this section applies, including which measure answers which question and which answers none, is
`docs/OVERVIEW.md` → "Natural experiments".** It is stated there once and quoted here; where a figure below
names a measure, it names the one the method prescribes for that question.

The donor record contains real changes made by real people. The validation uses:

- **Settings edits** — basal, ISF, carb ratio or target changed by ≥ 10 % (or target by ≥ 10 mg/dL) and held for
  two weeks or more. ~500 edits across three pools.
- **Dosing-strategy switches** — temp basal ↔ automatic bolus.
- **Retrospective-correction mode switches** — too rare to test.

For each event, 14 days before and after. The person is simulated on both the old and the new settings in each
window; the predicted change is new minus old. The scoreboard reports the **honest "before trying it" case**:
the prediction made from the **pre-edit window alone**.

Three guards: a **faithful filter** (the run on the person's own settings must reproduce their field within
tolerance), a **need-shift covariate** (change in mean ICE between windows — people mostly edit settings because
their needs changed), and a **noise floor** (the same scoring around random dates with no event).

### 6.2 The field reference is placebo-controlled

A simulator's prediction is **not** scored against the raw field change. It is scored against
`ref = field − placebo`, where placebo is the mean change over **10 matched placebo days** drawn from *other*
people in the same pool with no material settings change anywhere in [day−13, day+14], matched within ±28
calendar days on pre-window TIR, pre-window t<70, and TIR over the last 4 days, each scaled by the pool's SD.

**Verification of the matching:** matched sets agree with the edits on all three matching variables (e32
held-out edits 73.6 / 3.32 / 72.2 against their placebos 73.8 / 3.20 / 72.5).

**What an event can be.** The same `[day−13, day+14)` window pair means an edit made less than 14 days after the
person's previous edit would place that edit inside its own window, so it is not an event here at all. On the
published event file, the 197 consecutive asked-event intervals have a **minimum of exactly 14.0 days with none
below it** (median 32, 8 at the floor), and **349 of 517 donors contribute exactly one event**. So every slope,
correlation and mean in this report is measured on people's **isolated** settings changes rather than on their
settings changes. Nothing here is wrong because of it — the window pair is what makes a before-and-after
comparison possible at all — but the population it defines is narrower than "edits", and the +0.68 selection
term in §6.3 is measured on the same narrower population. Separately, **16 events (2.2 % of those asked) are
dropped for having fewer than 5 days of CGM in a window**, all 16 under that one reason; on the 12 of them with
clear-span columns their edits sit farther from the previous edit (58.5 days against the kept set's 37.0) and
closer to the next (26.0 against 41.0), neither at p < 0.05, and a detection floor drawn on the kept set flags a
real selection of that size only 48 % of the time — so the honest record is a point estimate consistent with
mild selection, and unmeasurable, since under 5 days of CGM is exactly what nothing can score (eda, 2026-12-18).

**What the reference establishes, independent of any simulator:**

| | e32, 83 people | pilot, 15 people |
|---|---|---|
| ΔTIR field / placebo / **ref** | +2.33 / −0.43 / **+2.76** [+1.48, +4.04] | +5.27 / +1.30 / **+3.97** [−0.76, +8.48] |
| Δt<70 | −0.11 / −0.14 / **+0.03** | +0.00 / +0.13 / **−0.13** |
| Lows per person-week | −0.53 / −0.36 / **−0.17** | +0.34 / +0.21 / **+0.13** |

(90 % person-bootstrap intervals.) Editors are **not** preceded by a worse stretch than their placebos, so
regression to the mean is not the main story — except among low-TIR pilot people, where about a quarter of the
raw gain is selection. **On the low side the reference is close to zero**: an edit's net effect on lows is
small, which materially limits what any simulator can be scored on there.

### 6.3 Result — replay, held-out people

From `docs/credibility/prediction-scoreboard.md`, row dated 2026-12-14, engine `88b90ccd`, default
(trigger) body, scored against `ref_`, **held-out people only**, prediction made from the pre-edit window:

| Metric | Value |
|---|---|
| ΔTIR bias (predicted − reference) | **−2.19** points |
| ΔTIR correlation, per person | **+0.50** [+0.32, +0.66] |
| Δt<70 bias | **−0.04** points |
| Δt<70 correlation | **+0.31** [+0.15, +0.50] |
| Δlows per person-week, predicted / reference | **−0.06 / −0.18** |
| Hourly mean-BG RMSE across eight 3-hour bands | **20.3** mg/dL (reference SD 21.5) |
| n | **97 people, 127 events** |

**A day-mask check against this result was opened after the row was published, and is closed.** Because
late-received glucose makes parts of some windows unsteppable (§7.6), the field reference and the replay
prediction must compute their changes over the same days — on another cohort that choice alone moved a field
mean ΔTIR from +1.14 to −0.34. Audited at source: the reference buckets each reading by its own sensor
timestamp, admits a window on a reading count alone, and **no function in it opens a replay artifact or a
received time**; every placebo candidate passes through the same three functions, so the event arm and the
placebo arm share a day rule by construction. Re-derivation first: stored pre- and post-window TIR reproduce
from the exports to **max |difference| 0.0000 over all 714 events**. Then the sensitivity — recomputing every
window under a 15-minute receipt gate shifts field ΔTIR by a **mean of −0.053, worst event 3.21** over the 127
scored events, **independently reproduced to two decimals by a second role on a different tool** (−0.052). The
correlation reproduces at **+0.498** (**+0.502** weighted by the days the replay actually scored) and holds under
every exclusion of thinned events (+0.510 / +0.466 / +0.500, and +0.509 dropping the most-thinned decile).

**The figure carrying the conclusion is the association, on all 127 events: corr(an event's late share,
|predicted ΔTIR|) = 0.009.** Splitting by late tercile gives r +0.58 / +0.47 / +0.48, which is consistent with
it, but at n = 42 per tercile there are too few events to separate those three values, and they are **not** evidence that any
particular third under-predicts more. The claim supported is the narrow one: **an event's late share does not
track how large a change replay predicts for it.** (Until 2026-12-17 this read "thinning does not explain the
under-prediction of size", which presumed the size claim since withdrawn; the negative result itself is unchanged
and does not depend on it.) The screen behind it has a positive control — on the four donors measured over the
standard window the reading-level proxy returns 0.251 / 0.102 / 0.066 / 0.029 against the engine's instant
measure of 0.236 / 0.087 / 0.017 / 0.011, so it fires, preserves the ordering, and **over-reports in every
case**, making an event-window median an upper bound on the instant share rather than an estimate of it. The
5-minute and 15-minute receipt thresholds agree to three decimals in those windows, so a withheld upload is
hours late rather than minutes and the threshold is not carrying the result.

**Also corrected in the course of that audit:** the two donors named as affected on the routing card carry no
rows in either event list. The donor *pool* contains them; the **event population does not** — a withheld share
measured on the pool is a different quantity from one measured on the events. The event lists themselves
reconcile with the one miss named: 128 predictions asked, 127 joined, and the single prediction without a
reference row is already enumerated in the reference's own skipped-event file with its reason (under five days
of glucose in a window), one of 16 so recorded. **"127" and "127 of 128, and here is the one" are different
claims**, and only the second was checkable.

**Interpretation, stated as the project states it:**

- **Ranking is the demonstrated capability.** ΔTIR correlation +0.50 is the best of the project's three
  simulators, and consistent across pools (e32 r +0.50; pilot r +0.50).
- **Direction tracks the edit.** Predicted change correlates r 0.68 with the log insulin change implied by the
  edit. Edits that cut insulin predict t<70 −0.8 against a reference of −1.1; edits that add insulin predict
  +0.5 against +0.4.
- **Size on TIR has no calibrated measure yet, and the one reported until 2026-12-17 was invalid.** The claim
  was that the predicted spread is a third of the reference's (ΔTIR predicted SD 2.8 against reference 7.9).
  **That comparison cannot support it.** The field change is the dosing effect plus every other thing that
  happened over the two windows; subtracting the matched placebo removes the *mean* of those other things and
  not their *variance*, and adds the sampling variance of a 10-day mean taken from other people. So
  Var(reference) = Var(dosing effect) + Var(other real-world change) + Var(placebo estimate), while
  Var(prediction) is the dosing term alone: **a correctly sized simulator must show the smaller spread**, and the
  ratio measures the design, not the model. Withdrawn as evidence of mis-sizing (raised by the user, 2026-12-17).
- **Size on TIR, measured** (eda, 2026-12-17, `docs/handoffs/2026-12-17-project-predboard-tir-slope.md`, evidence
  in `runs/2026-12-17-predboard-tir-slope/`; nothing re-run, every prediction and reference value as published).
  The reference regressed on the prediction, 95 % intervals bootstrapped over people:

  | Tool | Slope (1 = right-sized) | Intercept, points | r | n |
  |---|---|---|---|---|
  | replay, trigger body | **+1.32** [+0.85, +1.76] | **+1.88** [+0.65, +3.11] | +0.50 | 127 events, 97 people |
  | replay, same fit per person | +1.40 [+0.86, +1.97] | +1.92 [+0.61, +3.09] | +0.499 | 97 people |
  | additive twins, nr5 | +1.00 [+0.41, +1.49] | +2.68 [+1.46, +3.91] | +0.39 | 127, 96 |
  | additive twins, nr5 + `pro_own` | +1.03 [+0.41, +1.62] | +2.79 [+1.52, +4.02] | +0.39 | 127, 96 |

  **Every slope interval contains 1, and every intercept interval excludes 0.** So the simulators are **not**
  understating the scaling of a TIR change — the threefold claim was an artifact of the withdrawn measure — and
  **about two points of TIR appear at every edit that no tool predicts.** The mean shortfall (+0.7 against +2.9)
  is that intercept, not a scaling error. Robustness: the fit returns slope 1.000 / intercept −0.000 on the
  reference itself and 2.000 on it halved; Theil–Sen gives +1.30 / +1.89; trimming the extreme 5 % moves the slope
  to +0.98 while the intercept holds between +1.1 and +1.9 under every trim and leave-one-person-out, so the
  slope's excess over 1 rests on a few large events and the intercept does not. **Independently reproduced by a
  second role** from the prediction file joined to the reference by event id, at both aggregations (per person
  +1.40 / +1.92, per event +1.32 / +1.88), which also settles that the row's r and its two SDs are computed on one
  per-person table after the merge and so are not over different subsets. The decomposition it gives is the
  clearest statement of the result: of the reference's +2.9, **scaling accounts for about +0.9 (1.4 × 0.67) and
  the constant for about +1.9** — the scaling is roughly right and the level is not. The generator's row is missing —
  its scoreboard file exists only on the compute host. The twins' slope is **not yet readable as right-sized**:
  their run-to-run spread is needed first, because noise in the *predictor* attenuates this slope toward
  "understates", and additive reports a per-seed SD of 2.965 / 2.837 giving a reliability of 0.665 — computed from
  the variance of the three-seed *mean*, which is the error in the number fitted, and verified as such against the
  per-seed alternative, which would have returned an impossible −0.178 — moving +1.00 to about +1.50. Replay
  re-runs bit-identical under the mandatory identity gate (§4.1), so its slope needs no reliability correction.
- **The slope is conditional on the simulated body's insulin sensitivity, and this had not been stated.** An error
  in the patient-side sensitivity is common-mode in an arm-versus-arm difference — the usual reason to set it
  aside — but it also sets how far an insulin-side edit moves glucose, so it does **not** cancel in a
  reference-on-prediction slope for a basal or ISF edit. Replay's patient sensitivity comes from the yardstick
  rule rather than the person's own schedule (`--patient-isf` selects otherwise), so **+1.32 is conditional on
  that choice**. Raised by a staged-body harness about its own future slope; it applies to this one. **First quantification, on
  the calibration people** (322 events, 228 people), all three arms refitted inside one person bootstrap with the
  difference taken per replicate rather than by comparing overlapping intervals: a 25 % more sensitive body moves
  the slope by **−0.09** [−0.14, −0.06] and the person's own schedule by **−0.13** [−0.19, −0.06], both in the
  direction they should go, while **the intercept does not move** (+0.03 [−0.00, +0.05] and −0.04 [−0.13, +0.02],
  on the same resamples where the slope's difference cleared zero — which is also the check that the paired test
  could have returned a difference and did not). So the sensitivity is **about 0.1 of slope per 25 % of body
  sensitivity**: an error large enough to carry +1.32 to 3 would have to be a factor of several, not a quarter,
  and the intercept — the finding — is untouched.
- **Measured on the held-out events themselves** (2026-12-17, the same 127 events and 97 people, only
  `--patient-isf` differing; `runs/2026-12-14-replay-predboard/isf_arms_ho.sh`, `tirslope_paired_ho.log`). The
  calibration figure would have understated it, so running these was not redundant:

  | Simulated body's insulin sensitivity | Slope | Intercept | Paired difference in slope / in intercept |
  |---|---|---|---|
  | ×0.75 of calculated | +1.59 [+1.15, +2.06] | +1.81 | **+0.27** [+0.18, +0.38] / −0.08 [−0.18, +0.01] |
  | calculated (yardstick, the default) | **+1.32** [+0.95, +1.70] | **+1.88** | — |
  | ×1.25 of calculated | +1.17 [+0.84, +1.51] | +1.94 | **−0.15** [−0.20, −0.10] / +0.06 [+0.00, +0.11] |
  | the person's own schedule | +1.11 [+0.81, +1.45] | +1.79 | **−0.21** [−0.33, −0.09] / −0.09 [−0.27, +0.07] |

  **Monotone, sub-proportional, and about −0.17 of slope per +25 % of body sensitivity** — larger than the
  calibration people's −0.09, so the dependence is a property of the population as well as of the body. Three
  things follow. **The intercept is invariant**: 1.79 to 1.94 across a range of body sensitivity that moves the
  slope by 0.4, every paired difference within ±0.1 of zero and every interval touching it, so the constant gain
  is not an artifact of the sensitivity choice. **The sign of the conclusion is invariant**: every arm's slope is
  above 1, so no body in this range makes replay *overstate* the size of a TIR change. **Whether the scaling is
  distinguishable from right-sized is not invariant**: at the default and above, the interval contains 1; at
  ×0.75 it excludes it (+1.15 at the low end), where replay would read as understating by about 1.6×. So "the
  scaling is not refuted" is a statement about the yardstick body, and a reader moving the body down must expect
  the scaling claim to change even though the intercept does not.
- **The determinism claim holds for a fixed binary and a fixed export**, not unconditionally: the identity gate
  covers the engine's own reproducibility and not the export beneath it, and a refit of a shared input has broken
  a role's bit-reproduction once before. Any slope quoted against determinism in place of a reliability correction
  names its engine commit and pool version, as the scoreboard rows do.
- **The deficit is localized, not global.** Basal and ISF edits that cut insulin are right-sized (ΔTIR −1.2
  against reference −1.1). The missing gain sits in **carb-ratio edits** (about 2–3 points short in each
  direction) and in edits that *add* insulin.
- **The carb-ratio deficit sits in the slope, not the intercept** (eda, 2026-12-17, same fit). Fitted as one model
  with a class term, carb-ratio-only against basal/ISF-only edits: the **slope difference is +0.89**
  [−0.25, +1.88], 95 % of resamples positive and stable at a 2, 5 and 10 % class threshold; the **intercept
  difference is +0.17** [−2.78, +2.91], flat, with the sign unsettled. So replay under-predicts a carb-ratio
  edit's effect by about half while sizing a basal or ISF edit correctly, and the ~2-point intercept above is
  flat across both classes. (At a 20 % threshold only 7 carb-ratio-only events survive and the sign reverses; that
  is the sample size.) **The "flat" reading is withdrawn by its own author — see two bullets down. What survives
  from this fit is the slope difference, not any statement about where the intercept sits.**
- **A second, independent fit of the same split disagrees, and the question is open.** Review fitted it from the
  replay row's own prediction file joined to the reference by event id, classing edit kind from a different
  source, and found the intercept carrying the difference instead: **+2.53** [+0.85, +4.16] where the carb ratio
  was touched (40 events) against **+1.54** [−0.35, +3.17] on basal/ISF-only edits (47), with slopes +1.72 and
  +0.92. **The two fits are not over the same populations** — review's blind set is *carb ratio touched*, which
  includes edits that also moved basal or ISF; eda's is *carb-ratio-only* — and that difference alone could
  produce the disagreement, so neither result is quotable as the split yet. Review's own cautions stand with it:
  the split was chosen after seeing the pooled fit, both slopes cover 1, and only 87 of the 127 events carry an
  edit-kind row of which 83 are from one pool, making it effectively a single-pool result. **Recorded as
  unresolved rather than resolved in the direction this report's author proposed:** review's reading supports the
  structural-blindness hypothesis that eda's refutes, and the author raised that hypothesis, so it waits for the
  two fits to be reconciled on one definition of the classes.
- **Reconciled, and the answer is neither of the two classes.** Both definitions fitted on one table, same events,
  same fit (review, 2026-12-17, `runs/2026-12-17-review-tirslope/tir_classes.py`). Of the 87 events carrying an
  edit-kind row: **carb-ratio-only 9, basal/ISF-only 42, mixed carb ratio + basal/ISF 31, target-only 5.**

  | Class | n | Slope | Intercept, points |
  |---|---|---|---|
  | carb-ratio-only | 9 | +2.00 [+0.25, +4.80] | +0.80 [−0.96, +2.52] |
  | basal/ISF-only, strictly | 42 | +0.70 [+0.07, +1.43] | +1.00 [−0.89, +2.64] |
  | **mixed carb ratio + basal/ISF** | **31** | — | **+3.03** [+0.91, +5.11] |
  | carb ratio *touched* (review's original class) | 40 | +1.72 [+0.86, +2.29] | +2.53 [+0.85, +4.16] |

  **The intercept is a property of mixed edits, not of carb-ratio edits.** Review's "blind" class was 31 mixed
  edits and 9 actual carb-ratio ones, and the mixed set alone carries it: reference +3.08 against a prediction of
  +0.03. Review also corrected its own seeing-side figure — its first basal/ISF set of 47 had swept in 5
  target-only edits; strictly basal/ISF-only is 42, and the numbers are weaker than first reported, unchanged in
  direction. **Nine carb-ratio-only events fit nothing**, so any coefficient comparison with eda's carb-ratio-only
  class needs the edit sources compared first: if eda's is better determined than ±2.3, it is not this population.
- **Withdrawn by its author: neither class definition locates the intercept** (eda, 2026-12-17). Fitted on both
  definitions from an edit table covering **127 of 127** replay events, every intercept *difference* interval
  contains zero: +1.43 [−0.99, +3.93] on "carb ratio touched", +0.58 [−2.00, +2.92] at a 10 % threshold, +0.17
  [−2.78, +2.91] on the only-classes. Review's +2.53 and +1.54 both reproduce and both sit inside those intervals.
  **So this was never a disagreement about where the intercept sits — neither definition can locate it, and
  reading an ordering as a location is what produced two opposite answers from the same 127 events.** eda records
  its own earlier "flat across classes" as the same error in the other direction. What has support in every
  definition and at 2, 5 and 10 % thresholds is the **slope** difference, so a class contrast should be quoted on
  the slope and not the intercept. Counts for whoever fits next: carb ratio touched in 58 of 127 and ≥ 10 % in 34;
  basal or ISF touched in 104 and ≥ 10 % in 92. **The classes are not exclusive**, which is why the definitions
  diverge, so one must be chosen before any by-class figure is published.
- **About half the reference's mean change is reproduced with no edit at all, because people edit when they are
  below their own level — and on a reference that matches for it, replay's intercept stops clearing zero** (eda,
  2026-12-17, `docs/handoffs/2026-12-17-project-predboard-tir-slope.md`). The placebo match is on the pre-window
  *level*, so a control is someone normally at that level rather than someone temporarily below their own, and
  regression toward a person's own mean lands in the field arm alone. Measured on the pre-window only: deviation
  from the person's own level is **−2.06** [−3.20, −0.94] at the 127 events against **+0.48** [+0.20, +0.77] at
  random settings-free days. On days with no edit the same machinery returns a reference change that tracks that
  deviation (+0.09 overall, +3.53 in the most-below band), and **reweighted to the edits' own deviation
  distribution it returns +1.445 against the +2.758 observed** — so the edit-attributable remainder is about
  **+1.31**. **Amended within the hour, in the direction that favours the result:** that own-level column is
  computed outside the span and so includes post-edit data, which manufactures part of the correlation. Recomputed
  from a level built **strictly before** the window pair (every day earlier than `day−13`, 14 days minimum,
  available for 107 of the 127 events whose reference mean is +2.84, so the subset does not carry the effect), the
  deviation at the edits is **−1.59** [−2.79, −0.40] against **+0.31** [−0.07, +0.70] at no-edit days, the
  reweighted no-edit reference is **+1.095**, and the remainder is **+1.75**. Part of the first estimate was
  manufactured by the leak and most of it was not, so the figures to quote are brackets: **selection 1.1 to 1.45
  points and edit effect 1.3 to 1.75, of a reference mean of 2.8.** Two things the leak does not touch, which is
  why the finding stands rather than collapsing with its first estimate: **the deviation gap between edit days and
  no-edit days is 1.9 points measured on the pre-window against a level built entirely from earlier data**, and
  the no-edit reference's dependence on the deviation holds at every band on days with no edit at all (−0.24 at
  [−1, +3), +1.53 at [−5, −1), +2.95 at [−10, −3)). Re-running the reference with the deviation in the match reproduces the reweighting to three decimals
  from a different construction (+1.45 on the same 127 events), and refitting every tool against it:

  | Tool | Base reference (every published row above) | Deviation-matched reference |
  |---|---|---|
  | replay, trigger | +1.32 [+0.85, +1.76], intercept +1.88 [+0.64, +3.08] | +0.85 [+0.41, +1.26], intercept +0.89 [−0.06, +1.83] |
  | twins, nr5 | +1.00 [+0.40, +1.49], +2.68 [+1.40, +3.91] | +0.79 [+0.33, +1.15], +1.42 [+0.51, +2.31] |
  | generator, mu | +0.69 [+0.30, +1.08], +2.26 [+1.10, +3.38] | +0.47 [+0.13, +0.76], +1.39 [+0.50, +2.25] |

  **The selection term is now demonstrated through the reference's own machinery rather than inferred, and it is
  smaller than the reweighting said.** 6,000 pseudo-events drawn from settings-free days so that their pre-window
  deviation carries the edit events' own distribution (drawn mean −1.609 against the events' −1.592, both from
  data strictly before the window pair), scored with the same base level-only matching: **the machine returns
  +0.676 [+0.362, +0.978]**, against **+0.086 [−0.248, +0.410]** on days drawn at random — +2.92 below −3, +1.29
  between −3 and −1, −1.35 above −1. Their matched controls come back at a deviation of −0.040 against the
  pseudo-events' own −1.609, which is the mechanism in one line: **level-only matching does not match the
  deviation.** eda withdrew its own +1.095 on this, the reweighting having leaned on a handful of extreme-deviation
  days through tail-heavy weights. This is the must-not-be-zero half of the control pair, and it fired.
  **The comparison between the two draws is now tested rather than read off their intervals (review, 2026-12-18),
  which it was until today.** Quoting +0.676 beside +0.086 and concluding that drawing on the deviation gives
  what random days do not is a statement about their *difference*, and neither marginal is a test of it — the
  mildest of the six instances of that error found in these documents, because both marginals point the same way,
  and the most load-bearing, because the term it establishes is subtracted from every row of the scoreboard.
  Fitted as a difference in one bootstrap over donors, taken per replicate: **+0.590 [+0.298, +0.876]**, fraction
  above zero 1.0000. **It holds, and what makes it valid is that both arms carry the same matching:** the
  deviation-carrying draw and `self0` are both level-only matched — the base reference's own matching — so the
  two differ only in how their days were drawn, which is the comparison intended. **The test is therefore
  specified on the base reference and is silent on the deviation-matched column**; the analogous test there would
  need a deviation-matched version of the deviation-carrying draw, and that artifact does not exist. (Two earlier
  figures were withdrawn by their author the same day: +0.534 [+0.247, +0.815], which pooled the two self-test
  directories — one sample of 3,000 days scored twice, not 6,000 days — and a claim that the difference held
  "against either matching", which compared a level-only numerator with a deviation-matched denominator and so
  mixed the matching effect with the draw effect. `self1` is not a second matching of this control; it is the
  control for a different reference column.) Review's deviation arm reproduces to three decimals (+0.676, [+0.366, +0.980]),
  and the mechanism sits beside it in one line: pre-window deviation **−1.609** on the deviation-carrying draw
  against **+0.481** on the random one. The provenance of the random arm was open for an hour and is
  closed (eda, 2026-12-18): **+0.086 [−0.230, +0.406] is `runs/2026-12-14-placebo-ref/self0/` alone**, 3,000
  pseudo-events on 617 donors, reproducing to the digit. Review's +0.142 came from pooling `self0` with `self1`,
  and **that pool is not 6,000 pseudo-events: all 3,000 `(alias, day)` pairs are identical between the two
  directories**, with `pre_tir`, `pre_dev` and `n_placebo` agreeing row for row and only `match_dist` (0.174
  against 0.376) and `ref_tir` differing. `--selftest` draws its days on a fixed seed, so the two runs score the
  same 3,000 days under two different matchings; pooling them averages two instruments over one sample and
  reports the row count as if the sample had doubled. That is exactly why one arm reproduced and the other did
  not — the deviation arm is a single run with nothing to pool. The contrast above is refitted on `self0` alone, which
  widened the gap as expected (+0.676 against +0.086 rather than +0.142). **The identity was verified on every
  checkable column by the author of the pooling** — same 3,000 `(alias, day)` as a multiset, `pre_tir`, `pre_dev`
  and `n_placebo` identical row for row — and the symmetric check nobody asked for was run on the other arm:
  the deviation draw is **6,000 rows with 6,000 distinct `(alias, day)`**, 3,002 `e32` and 2,998 pilot, no row
  shared across the two pools, so that arm is two pools of distinct days and not one sample scored twice. The
  one-line check that distinguishes them: **`self0` and `self1` agree on `pre_dev` row for row, and two
  independent draws of 3,000 days from 25,826 cannot.**
  **And one control has been sitting beside the wrong column.** `self0` is the level-only self-test and belongs
  beside the base reference, while **`self1` at +0.198 [−0.035, +0.434] is the must-be-zero control for the
  deviation-matched column**, which has had the level-only figure quoted next to it. **This is read off the runs'
  own output, not inferred and not re-run** (review, 2026-12-18): `plc_pre_dev` is present in every one of these
  directories, and deviation matching drives the correlation between an event's `pre_dev` and its controls'
  toward 1 while level-only matching leaves it near the pool's — `base` +0.412 (median |residual| 3.52),
  `dev`/`dev2` +0.995/+0.999, `dev_before` +0.994, `self_match` +0.308, **`self0` +0.320, `self1` +0.987**. So
  `self1` is the `--dev` run and `self0` is not, on the artifacts themselves; the `--selftest 3000` re-run that
  would have settled it is not needed. The outputs still carry no flag line — `summary.txt` records pool sizes
  and the event count and not one flag — but **a run that will not state its flags can often be interrogated for
  what the flag did, which is the better evidence anyway.**

  **The clean fits**, own level taken strictly before the window pair, in a scratch output with the published
  reference untouched:

  | Tool | Base reference | `--dev`, leaking column | **`--dev`, clean** |
  |---|---|---|---|
  | replay, trigger | +1.32, int +1.88 [+0.62, +3.08], ref +2.76 | +0.85, int +0.89 [−0.06, +1.83], ref +1.45 | **+1.18** [+0.75, +1.60], int **+0.95 [−0.19, +2.08]**, ref +1.73 |
  | twins, nr5 | +1.00, int +2.68, ref +2.77 | +0.79, int +1.42, ref +1.49 | +0.93, int **+1.68** [+0.50, +2.82], ref +1.76 |
  | generator, mu | +0.69, int +2.26, ref +2.65 | +0.47, int +1.39, ref +1.66 | +0.64, int **+1.65** [+0.51, +2.75], ref +2.02 |

  The leaking column was the pessimistic end on every row and the clean run sits between it and the base fit.
  **Replay's intercept is the only one that stops clearing zero; the twins' and the generator's survive at about
  +1.7.** Identity check that makes the three columns comparable: with base matching, replacing the own-level
  column changes the reference by **0.000000 over all 714 events**, since it enters only the matching distance and
  only under `--dev` — so the columns differ by the matching and by nothing else.

  **Decision, the user, 2026-12-17: the base reference stays primary and the measured selection term is disclosed
  beside every result.** `--dev` is not adopted and no published row is regenerated. The reason is in the gap
  below: deviation matching removes about 1.03 points where the self-test demonstrates 0.68, so adopting it
  over-corrects by about 0.35 points of something this run cannot identify, and a disclosed bias of known size is
  preferable to a correction of unknown excess. **So every number in this report that rests on the field arm
  carries a known upward bias of +0.68 [+0.36, +0.98] points from people editing when they are below their own
  level**, and the ~2-point constant should be read as about 1.2 points after it.

  **The constant is carried jointly by the selection term and the target-only edits, and removing both leaves
  nothing distinguishable from zero in the two arms that have real slopes.** Target-only means the correction
  target moved and basal, ISF and carb ratio were exactly unchanged — 10 of replay's 127, 9 of the twins', 7 of
  the generator's 120, the counts differing because the arms scored different event sets and not because the
  definition does:

  | Tool | Reference | All events | Without target-only |
  |---|---|---|---|
  | replay | base | +1.32, int +1.88 [+0.61, +3.10] | +1.26, int **+1.46** [+0.11, +2.71] |
  | replay | clean `--dev` | +1.18, int +0.95 [−0.21, +2.09] | +1.13, int **+0.65** [−0.61, +1.78] |
  | twins nr5 | base | +1.00, int +2.68 | +1.02, int +2.07 [+0.78, +3.35] |
  | twins nr5 | clean `--dev` | +0.93, int +1.68 | +0.94, int **+1.22** [−0.08, +2.45] |
  | generator | base | +0.69, int +2.26 | +0.75, int +1.96 [+0.76, +3.20] |
  | generator | clean `--dev` | +0.64, int +1.65 | +0.67, int **+1.46** [+0.31, +2.63] |

  **No slope moves by more than 0.06 in any row**, and the constant loses 0.3 to 0.6 on either reference. On the
  clean reference with target-only removed, only the generator's intercept still clears zero — **and that is not
  the generator doing better.** An intercept is the reference mean less the slope times the mean prediction, so
  **the arm with the weakest slope keeps the most in its constant by construction**: the generator's +1.46 survives
  because it predicts least. Flagged by eda before publishing the row, and it is the fourth time in one day that a
  comparison of tools was available to be read off a quantity that cannot compare them.

  **Where the +2.76 stands: selection 0.68 to 1.03, edit effect 1.73 to 2.08**, of which the ten target-only edits
  carry about 0.4. **The two routes bracket rather than agree, and the gap is itself the open question:** 0.68 is
  the self-test on days with no edit, 1.03 is what deviation matching removes from the edits themselves, so
  matching removes more than the selection term the self-test measures, and part of what it removes is either a
  real effect correlated with the deviation or a second difference the deviation proxies. **Nothing in this run
  separates those two**, and no fit can settle it.

  **That earlier refit used the leaking column and is therefore the most pessimistic reading available, not the best
  estimate** (eda's own correction, within the hour): a deviation-matched reference built on the before-only level
  would sit between it and the base fit, so **replay's intercept is somewhere between "not clear of zero" and
  +1.88** and +0.89 must not be quoted as the corrected figure. The clean run — `--dev` with the before-only level
  as the matching column — is one change to `placebo_ref.change()` and a rerun, and it is being built in a scratch
  output rather than over the published reference.

  **Every slope falls as well, so this is not a correction that flatters any tool** — against the deviation-matched
  reference all three look less right-sized, not more. **The limit, stated and not buried:** the person's own level
  is computed outside `[day−13, day+14)` and therefore includes data *after* the edit, so an edit that raised
  someone's level makes their pre-window read as further below it and manufactures part of the correlation. **Both
  routes share that column**, so their agreement does not address it; the leakage-free version, with the own level
  taken strictly before the window pair, is running. Until it exists **+1.31 is a lower bound on the edit effect
  and +1.45 an upper bound on the selection part, not a settled split.** What no post-edit data can reach either
  way: the 2.5-point deviation gap is measured on the pre-window alone, and the no-edit reference's dependence on
  the deviation is measured on days with no edit at all. **Consequence for the decomposition above: the
  "+0.9 scaling, +1.9 constant" reading is on the base reference and is now bracketed rather than estimated** —
  on the deviation-matched reference it reads about +0.6 and +0.9 for replay, with the constant touching zero. No
  constant should be quoted without naming which reference it is on.
- **The within-person drift term is now measured on the reference's own pool, and it does not threaten the
  intercept** (eda, closing the item a staged-body harness opened). 40,646 settings-free person-days on 666 donors, no material
  settings change in the 27-day span: contiguous window-pair sd **6.67** against **4.34** interleaved by day
  parity, so **58 % of the variance is drift between the halves** — close to the 47 % on one person with a
  deterministic body, and the same in both pools. But it is a variance term with **no mean** (−0.27), the
  bootstrap interval already carries it, and the reference's own placebo-on-placebo self-test already existed:
  3,000 settings-free days scored as pseudo-events through the identical machinery return **+0.086**
  [−0.248, +0.410]. **With no edit, the machine returns zero.** That self-test cannot see the selection effect
  above, because its days are drawn at random and an edit is not.
- **The intercept is not an artifact of the window pair** (eda, answering ice's objection, which could have
  overturned it). The prediction replays one window twice while the field change is post minus pre, so a drift
  across the window pair would land in an intercept. The reference already carries the arm that tests it:
  regressed on replay's prediction, the **matched placebo arm alone gives slope +0.02** [−0.22, +0.29] **and
  intercept −0.34** [−0.87, +0.20], against the field arm's +1.34 / +1.54, with `field − placebo = ref` to
  0.000000 on every row. A window-pair drift of the intercept's size would have appeared there. It did not. What
  survives is the narrower statement: a matched placebo removes what *other people* did in the same calendar
  window, not what the edited person did at the time of their own edit.
- **That narrower term is established to exist and its size on this design is unmeasured.** Within-person
  non-stationarity of the record has been demonstrated at a measurable size **on an unrelated statistic and a
  longer window** — 47 % of a contiguous-split variance is drift between the halves of a ~6-month window, read
  off the *same deterministic body*, so it cannot be a model artifact (a staged-body harness, 2026-12-17). The field arm of the reference is post-window minus pre-window on one person, so a drift of that kind is a
  term in it that the cross-person placebo does not remove. **Corrected 2026-12-17, by its own author against this
  report:** the first version of this bullet called 47 % the first size on that term, and it is not a size on it at
  all. The statistic is a body-to-field glucose *level*-spread ratio, not ΔTIR and not any quantity the reference
  fit contains; the timescale is six months against this design's 28-day windows and 10-day control mean, and the
  drift sits at long lags, so six-month non-stationarity says little about ten days; the population is an 86-donor
  bed at one needs-dial setting, not the 61 control people or the 87 edits. A correct measurement pointed at the
  wrong artifact — rule 2 — and it establishes that the term should be checked rather than how big it is.
  **"Unmeasured" is itself the tilted word, and the neutral reading is weaker again:** because the drift has power
  at long lags and not short ones, a 28-day window pair is exposed to it only if short-lag power exists, which is
  **evidence that the term may be small at this design's timescale** rather than a hidden term awaiting
  measurement. Recorded this way at the number's author's insistence, against its own earlier wording.
  **What is reported about settling it is a mean and not a spread:** over all 4,310 settings-free days of the 61 control
  people the drift is −0.20 points, which bounds the *bias* and says nothing about the per-person variance that
  the intercept's interval would have to absorb. The cheap test is that harness's — interleave alternate days rather
  than halving the window — on the settings-free pool, where a window pair can be placed with no edit in it. Open,
  and assigned to whoever owns the reference fit; the intercept survives ice's objection on the arm eda ran, but
  this is the one term neither that arm nor the placebo controls.
- **10 of the 127 events record no basal, ISF or carb-ratio move at all**, and their reference mean is **+9.71**
  points against +2.76 over all 127, on a predicted mean of +1.92. Either the four settings columns do not capture
  their edit kind or they were selected on something else. They are 8 % of the list and carry a disproportionate
  share of the gain being decomposed above, so **the +0.9 scaling / +1.9 constant decomposition must either
  exclude them or state that they are in it** — at present they are in it. Found by eda, unprompted, and not
  previously named by anyone.
- **A second tool puts the constant in the same class — and the comparison is not yet valid.** The additive twins,
  fitted the same way on 133 events, give **mixed carb-ratio-plus-basal/ISF +3.17** [+0.74, +5.28] on 40 events
  against replay's +3.03 on 31, with basal/ISF-only +1.26 and carb-ratio-only +2.64, neither clearing zero. Two
  tools with different bodies, substrates and failure modes locating the unexplained constant in the same class
  would be evidence that **the intercept is a property of the events rather than of either simulator**, which is a
  stronger claim than either row supports alone. **It is withheld, because the classification rules are not known
  to match.** Additive classes from its own event table — target-only as |Δtarget| > 0.5 mg/dL with no other
  change, mixed as carb ratio and basal/ISF both moving with target unchanged — and replay's partition of edits
  that touch target *and* something else is not written down. This is the two-party comparison in which each side
  verifies its own half and the join goes unchecked, and it is the same defect as the class disagreement above one
  level up. Raised by additive against its own result before quoting it.
- **The twins are not short on scaling either, which makes the intercept the whole of the difference between the
  tools.** Corrected for the twins' own run-to-run noise inside a bootstrap that re-estimates the reliability in
  each replicate — rather than scaling an interval by a point ratio — their ΔTIR slope is **+1.42** [+0.65, +2.26]
  (reliability 0.725 — see below) against replay's +1.32 [+0.85, +1.76]. **The verdict survives; the route to it did not, and
  was corrected 2026-12-18.** "No longer distinguishable on scaling" was read off those two marginal intervals —
  the same error as the withdrawn three-tool headline below, still live in this bullet after that one was fixed,
  and the harder case, because the corrected point estimate puts the twins *above* replay so the uncorrected
  contrast does not even report the same sign. Fitted as a paired contrast with the reliability re-estimated
  inside each replicate (review, 2026-12-18, `runs/2026-12-18-review-pairslope/`): replay − twins corrected is
  **−0.07 [−0.72, +0.46]** base and **−0.13 [−0.76, +0.40]** clean — so the two tools really are not separated
  on scaling, on a test that could have said otherwise. Two limits travel with it: the resolving power of that
  corrected pair is only about ±0.6, wider than the uncorrected one, and review's reliability comes out **0.733**
  against the 0.709 above — near enough not to matter here, but which per-seed file and which seed-mean divisor
  give which needs settling before the figure is republished.
  What separates them is the intercept, **−0.70 [−1.35, −0.16]** base and **−0.61 [−1.18, −0.14]** clean as a
  paired difference (+1.88 against +2.68 as point estimates), which for a twin is a structural zero because it
  has no calendar. **The interval is carried because that sentence is load-bearing** — it is the only cross-tool
  difference in either coefficient besides the replay − generator slope. By the same test **the generator's
  intercept is not different from either arm's** (replay − generator −0.36 [−0.83, +0.05] clean, twins −
  generator +0.17 [−0.21, +0.72]), so its +2.26 against replay's +1.88 must not be read as a difference. Limits stated with it: the `pro_own` arm has no per-seed file and borrows the base
  arm's variance, and the per-seed file recomputes TIR with a burn-in and no clean mask, so it agrees with the
  posted row at r 0.975 and a median absolute difference of 0.40 points rather than exactly. **That disclosure
  was also the reason the reliability itself was wrong, which nobody drew until 2026-12-18** (review): the
  divisor was never in dispute — both candidate figures use the seed-mean form, and the single-seed form gives
  reliability 0.127 and a corrected slope of +7.9, so it was never live — but the error variance was taken from
  the **unmasked** per-seed file while the predictor being corrected is masked, which puts an error term from one
  TIR construction over an observed variance from another, and the 0.4-point median discrepancy above is the size
  of that mismatch. On the same 127 events and 3 seeds: unmasked gives pooled within-event variance 8.709,
  reliability 0.709, corrected slope +1.415; **masked gives 8.262, reliability 0.725, corrected slope +1.385 base
  and +1.287 clean.** The masked file matches its own predictor and is the one to use. Nothing material moves —
  +1.42 to +1.39 sits well inside [+0.65, +2.26] and the corrected paired contrast goes from −0.07 to −0.05 — so
  this is provenance, not a correction, but it is republished on the matching file with the reason stated rather
  than left as two numbers. Independently,
  review fitted the twins' artifact directly and gets slope +1.02 [+0.32, +1.61] uncorrected with intercept
  +2.66 [+1.45, +3.88] — consistent, and **held as review's own derivation until additive sees the numbers**,
  which it has not; review notes this is its second result favouring the reframing proposed by this report's
  author, so it asks for eda's fit rather than offering its agreement.
- **Read as an intercept, the worst cell is target-only edits, and it dwarfs everything else:** **+10.67**
  [+4.57, +16.64] on 9 events, reference +11.02 against a prediction of +0.47. The cell is already named by both
  tools as their worst (additive ΔTIR −10.68; replay −7.79 and −7.88 across two bodies), so the population is not
  new — what is new is its size relative to the mixed class once expressed this way. Nine events, and the three
  classes reconciled above account for 82 of 87, so target-only was outside that reconciliation rather than absent
  from it. It belongs in the comparison and does not yet have a reconciled class rule either.
- **A third explanation, which needs no model deficiency at all.** Mixed edits carry a *smaller* visible component
  than pure ones (median |Δbasal| 0.041 against 0.105, median |ΔISF| 0.061 against 0.090), a correspondingly
  smaller median |prediction| (1.57 against 2.15), and the *largest* reference change of the three classes
  (+3.08). So the class where the intercept lives is the one where the model sees least and the field moved most.
  **Changing three settings at once may be a selection on who the person is and how large the intervention was —
  a property of the reference rather than of the model's scaling.** Recorded as live beside the blind-spot and
  placebo-residual explanations, and the one that would require nothing of any simulator.
- **Corrected 2026-12-17: "replay cannot see a carb-ratio edit" is too strong**, and the correction is why the
  shortfall can land in the slope at all. It holds for the **manual bolus** and not for the **forecast** — an
  edited carb ratio enters Loop's carb-effect forecast and so reaches automatic dosing. On the 12 events where the
  carb ratio moved and basal and ISF are exactly unchanged, replay predicts a ΔTIR with a spread of 1.27 points
  and a largest magnitude of 3.18, not zero, and fitted on those alone the slope is +2.68. The control that
  settles it: a predictor that truly sees nothing returns slope 0 and an intercept equal to the mean reference,
  which is exactly what this fit returns when handed a column of zeros — and these events do not match that shape.
- **Diagnosed cause of the carb-ratio deficit, with the fix measured.** Replay gives the person's manual boluses
  verbatim, so a carb-ratio edit cannot reach **meal** insulin. A flag was added to make the meal bolus
  follow the edited ratio. **The mechanism works** — the bolus tracks the edit at slope 0.72 — **and the
  automatic arm gives it back**: total insulin slope 0.16, against a registered bar of 0.41. The field agrees
  with the replay here (manual / automatic / total insulin slopes: field 0.63 / −0.06 / 0.17; replay with the
  flag 0.61 / 0.01 / 0.17). **This is a feedback controller closing the gap, not a simulator defect**, and it is
  recorded as such.
- **On the low side the default body is right-sized.** Over all 127 events, the reference regressed on the
  prediction gives slope **0.73** for Δt<70 and **0.94** for Δlows (1 = right-sized), with r 0.38 and 0.52.

### 6.4 Sensitivity of the result to the body model — the dominant uncertainty

The same events, the same prediction method, the same engine, **changing only the low-glucose response model**:

| Body | ΔTIR bias | Δt<70 bias | Δlows pred / ref | Reference-on-prediction slope, Δt<70 / Δlows | Same slope, ΔTIR |
|---|---|---|---|---|---|
| trigger (default) | −2.19 | **−0.04** | −0.06 / −0.18 | **0.73 / 0.94** | **+1.32** [+0.85, +1.76] |
| static counter-regulation | −4.01 | **+1.93** | **+2.78** / −0.18 | **0.18 / 0.27** | **+0.45** [+0.29, +0.62] |

**The static body overstates low-side change by three to five times**, predicting more lows after an edit where
the reference shows slightly fewer, and losing 4 points of TIR. Lowering its counter-regulation gain across
0.1–0.3 changes none of this, so the overstatement is **not** the counter-regulation term.

The ΔTIR column was added 2026-12-17 and is also the clearest demonstration of why the withdrawn measure had to
go (§6.3, simulator LESSONS 29). The static body's predicted ΔTIR spread **matches** the reference's — ratio 0.94,
against the trigger body's 0.38 — and this row read, until 2026-12-17, as the static body being the better-sized
of the two on TIR. By the measure the method names it is the worse by a factor of three: slope +0.45 against
+1.32. **On these two bodies the predicted-to-reference spread ratio and the slope order them oppositely**, so the ratio was not a weak
form of the right measure but a different quantity, free to point either way. Fitted from the same stored
predictions as §6.3 (`runs/2026-12-14-replay-predboard/tirslope.py`).

This is reported as the single most important sensitivity in the model: **the low-range result is a property of
the body model, not of the engine**, and a reader must know which body produced any low-side number.

### 6.5 Independent corroboration of the low-side magnitude

Two bodies run on **identical commands** — same pool, window, 86 donors, controller flags, arms and engine pin,
both legs scored on the shared clean field steps — agree on mean glucose to **0.03 mg/dL** (152.12 against
152.09), with per-person divergence unbiased (mean 0.03, SD 6.74), and still differ by **2.2× in time below 70**
(4.31 against 1.97) and **7× in time below 54** (2.35 against 0.34), with lower TIR for 88 % of people.

The conclusion drawn, and written into the project's shared standard: **a matched glucose centre admits a TIR
level and says nothing about the tail.** It does not forbid a correct tail — a replay anchor at |Δmean| < 1
(n = 90) sits at Δt<70 +0.22 (1.07×) with an essentially intact tail — but a body sitting on the centre cannot
be assumed readable in the low range on that basis. Limits travel with the figure: the two bodies differ in more
than their low response, so the magnitude is an **upper bound** on what a missing low defense costs; the legs
cover slightly different instants, so the figures are on the shared-step intersection; and the aggregation
matters little (sample-weighting gives 2.3× and 7.7× against 2.2× and 7.0×).

### 6.6 Cross-tool agreement

The project runs three independent body models. Their validated division of labour, from the same events:

| | Measured-ICE replay | ICE generator | Additive simulator |
|---|---|---|---|
| Ranks ΔTIR / Δmean | **best**, r +0.50 | close behind, r +0.48 | weaker, r +0.35…+0.37 |
| Ranks Δt<70 | r +0.31 | **best**, r +0.51 | weaker, r +0.23…+0.29 |
| **Size** of a low-range change, as a reference-on-prediction slope | **0.73 / 0.94** (default body) | not reported in this form | 0.61 / 0.74, improving to 0.76 / 0.79 with each twin's own defense |
| **Size** of a TIR change, as the same slope | **+1.32** [+0.85, +1.76], interval contains 1 | missing (file on the compute host) | +1.00 [+0.41, +1.49], not yet readable: needs its run-to-run spread, which would move it to about +1.50 |
| **Intercept** of that fit, points of TIR | **+1.88** [+0.65, +3.11] | — | +2.68 [+1.46, +3.91] |
| Δt<54 | **no tool beats predicting no change** | same | same |

**Operating rule, as it stands.** Rank on ΔTIR and Δt<70 from replay and the generator; where the two disagree on
the *direction* of a t<70 change, there is no verdict.

**The size half of the rule has been withdrawn.** It read *"read the size of a change from the generator, never
from replay's raw delta"*, and it rested on the 2026-10-21 three-tool comparison against the raw field change,
before the placebo reference, the drawn holdout and the current bodies. The predicted-to-reference spread ratios
that ranked the tools are invalid for the reason given in §6.3, and on the low range the ordering has reversed,
with replay's default body the best-sized of the three. **All three tools have since been fitted on the method's
measure, and the withdrawn rule named the wrong tool:**

| Tool | Slope, reference on prediction | Corrected for run-to-run noise | Intercept, points | n |
|---|---|---|---|---|
| measured-ICE replay (trigger body) | **+1.32** [+0.85, +1.76] | n/a — deterministic | +1.88 [+0.65, +3.11] | 127 |
| additive twins (nr5) | +1.00 [+0.41, +1.49] | **+1.42** [+0.65, +2.26] | +2.68 [+1.47, +3.92] | 127 |
| ICE generator (mu) | **+0.69** [+0.29, +1.08] | **+0.72** | +2.26 | 120 |

**The rule named a tool to size from, and this measure supports naming none of the three** — but **"no pair of
these slopes is distinguishable" was wrong, and is withdrawn (2026-12-18).** It was read off the overlap of the
separately fitted intervals above, which is not a null about their difference. Fitted as a paired contrast on the
shared events — arm dummy on slope and intercept, bootstrap over people, so the event-level reference variance
both arms share cancels — **replay's slope exceeds the generator's by +0.70 [+0.43, +0.95] on the base reference
and +0.59 [+0.30, +0.85] on the clean one**, on the **105 events both arms score** (eda, 2026-12-18;
verified here by joining the two prediction files on `eid` — replay 128 rows, generator 125, shared 105).
**That pair is `e32` only, and the ordering claim's population is the `e32` donors, not the 127-event population
the marginal rows describe** (review, 2026-12-18): the generator has no pilot rows, so all 20 of replay's pilot
events drop and the shared 105 are 105 of replay's 108 `e32` events; twins − generator (106) is likewise all
`e32`. The restriction is near-neutral on the reference (kept mean +1.77 against dropped +1.58) and not on the
predictor — the dropped events carry the wider prediction spread, sd 4.10 against 2.88 — but both arms lose the
same events, so the contrast is sound and it is the population sentence that needs the qualifier. Neither arm's
own slope moves materially on the restriction (replay +1.179, generator +0.637 → +0.592 clean). Independently
re-derived from the artifacts with its own join, seed and 20,000 replicates, reproducing every digit but the
last percentile; a delete-one-person jackknife, which does not resample at all, gives [+0.45, +0.95] base and
[+0.31, +0.86] clean, and no single donor carries it (delete-one range +0.65 to +0.75). The other two pairs are not separated at this n:
replay − twins +0.29 [−0.10, +0.74] and twins − generator +0.31 [−0.11, +0.72] on the base reference. **No pair
is thin**, and — better than a count — **both unseparated pairs can resolve a difference the size of the one
that separates**: injecting a synthetic predictor with a known slope offset into each pair, on its own events and
people, both recover +0.50 and +0.70 (interval excluding zero) and both return nothing at +0.30 and at a true
zero (review, 2026-12-18). So the statement is not merely "not separated at this n" but **a difference as large
as replay − generator's would have been seen in either pair and was not**, while their real differences of +0.21
and +0.24 sit below the floor — undetermined, not shown to be absent. The overlaps:
joining the three prediction files on `eid`, replay & twins share **125** events (98 % of 128 and of 127),
replay & generator **105** (82 / 84 %) and twins & generator **106** (83 / 85 %) — the two unseparated pairs are
contrasted on as many shared events as the pair that separates, or more. **The generator's two contrasts are not
two independent samples:** the generator scores only the `e32` pool, and the same 20 events are missing from both,
so a donor absent from its list is absent from both rows — they are nearly the same people and their agreement
supports only what one of them does. **One input defect was raised against these contrasts and measured to zero
effect** (additive, 2026-12-18): the fit reads the twins' predictions from `pb_lb1.csv`, whose pilot half is the
screened list additive withdrew, while the published twins row takes its pilot half from `pb_lb2p.csv`, rebuilt
on the unscreened list. Checked rather than argued — all **17** shared pilot predictions are byte-identical
between the two files (maximum absolute difference 0.0000), and the **6** events `pb_lb2p.csv` adds appear in
neither replay's list, nor the generator's, nor the reference itself, so they cannot enter a shared-event
contrast at all. The exposure is real and reaches none of these numbers. So the
accurate statement is **replay's slope exceeds the generator's, and the remaining two pairs are not separated**,
which is a stronger result about the scoreboard than the one it replaces and was available from the events
already scored. The distances from 1 are unchanged — **0.31 for the generator, 0.32 for replay and 0.42 for the
twins**, each arm's own interval still containing 1 — and the two facts are consistent: both arms can be
individually compatible with right-sized while differing from each other, because the comparison that separates
them is the one their shared reference cancels out of. **This report carried a clause since 2026-12-17 requiring
every arm to be refit inside one bootstrap with the difference taken per replicate, written after side-by-side
intervals hid a difference of exactly this size in the body-sensitivity arms; the headline above was then read
off side-by-side intervals.** **Corrected 2026-12-17, hours after the first
version of this paragraph, by the role whose tool it favoured:** that version said the generator was "materially
below 1" while replay's was "the closest to 1", which is an asymmetry in the wording and not in the numbers, and
it read a tool ordering off the replacement measure exactly as the retired rule had read one off the withdrawn
measure. The correction to the rule does not need an ordering to stand on and must not be read as "size from
replay instead", which is not measured either. What the fits do establish about the generator is narrower and
holds: **its low point estimate is not an artifact of predictor noise.** For the corrected slope to reach 1.00 the
error variance of its posted mean would have to be 8.6 times the measured value — a per-event SD of 9.16 against a
measured median of 2.42 and a maximum over all 120 events of 8.66 — and reaching even 0.85 needs 5.2 times. That
bound needs only the measured SDs to be roughly right, where the point correction (reliability 0.964) assumes
measurement error independent of the true value, which does not hold here: Spearman(|predicted change|, per-event
SD) is **+0.66**, the SD running 1.75 → 4.39 across quartiles of prediction size. Replay re-runs bit-identical on
a fixed binary and a fixed export; the twins correct by 41 % on three seeds. **What the three agree on is the intercept — +1.88, +2.68 and
+2.26 across bodies sharing no physiology** — which is the part that points at the reference and the 28-day design
rather than at any tool. Replaced 2026-12-17: the size of a TIR gain is a floor from every tool, and the reason is
not any tool's physiology.

### 6.7 A registered prediction that was not met: cross-controller switch

Design registered **before** the run, with a pre-specified acceptance floor: rank the people who gained from
switching controllers by Pearson correlation between replay-predicted and field ΔTIR, **floor r = 0.55 at
n = 13**, calibration by mean signed error, three pre-specified cuts. Executed as 78 arms over 13 people who
moved from Loop to Trio, each person replayed on both hosts over both periods, with overrides stripped as the
primary and as-recorded as a sensitivity.

**The floor was not met, and nothing approached it.** Every correlation's Fisher-z interval contains zero — on
both hosts, in all three cuts, and under both ways of computing the field change — over all of each period's
own complete field days, and over only the days the replay arms could score. Host correlations are **−0.08
[−0.60, +0.50]** (first-app host) and **+0.19 [−0.43, +0.69]** (second-app host), both in the primary cut with
the field change over each period's own complete days. The largest magnitude over every host, field-change
construction and cut run is **0.52 [−0.85, +0.11]** (first-app host, field change over only the days the arms
could score, one pre-specified cut); within the primary cut it is **0.45 [−0.81, +0.17]**. Both are negative,
i.e. pointing the wrong way, and neither excludes zero.

**The per-person numbers look entirely plausible and carry no per-person information.** Predicted ΔTIR spans
−2.7 to +5.3 against the field's −4.0 to +5.5 — the same size, uncorrelated. The identified cause is not a
simulator defect: these windows replay on **default second-app preferences, never the person's own**, because
the record does not contain them. A per-person claim here is a claim about a controller the record cannot
reconstruct.

**The calibration leg must be read as "no bias detectable", never "no bias".** Detectable bias at n = 13 is
0.54·SD_d = **2.2 TIR points** when the field change covers all of each period's own complete days, and
**3.2–3.4** when it covers only the days the replay arms could score. The first-app host's
mean signed error of **+0.16** is agreement to a fifth of a point at the cohort mean and is silent about any
systematic error smaller than that floor.

**The cohort-mean bracket is reported as uninformative, not as support.** Replay cohort-mean ΔTIR is **+1.30**
(first-app host) and **+1.92** (second-app host) against the field's **+1.14**: the hosts are 0.62 apart and the
field sits 0.16 below the lower one, which is consistent with the bracket containing the field value and far too
wide at this n to be evidence either way. It must **not** be read against the 2026-10-24 pilot's −17.8 to −2.1,
which are TIR gaps at *matched* time below 54 along each engine's dial; these are single-setting differences.
Different quantity.

**Why this belongs in a credibility report.** The result is negative, the floor was registered before the data
existed, and it is recorded as unmet rather than reinterpreted. The capability it was built to test —
**ranking which individual gains from a controller switch** — is accordingly listed as not validated in §7.3,
and is excluded from the COU in §1.2.

---

## 7. Known limitations, confounds and quantified biases

These are reported because they bound the COU, not as caveats to be discounted.

### 7.1 Structural — inherent to the model

- **Frozen ICE / inherited rescue carbohydrate.** A candidate that prevents a low still inherits the carbs eaten
  to treat it; one that causes a deeper low receives no additional rescue. This biases *against*
  hypoglycemia-prevention candidates and makes the field's own time below 54 read lower than an untreated
  trajectory would. **Partially quantified**: on episodes where the field's rescue is present, one candidate's
  lows ran 17.5 min against 13.9, and 65–82 % of its extra time below 54 sat in episodes displaced away from a
  field rescue — an **upper bound** on the artifact.
- **Frozen behavior degrades with trajectory distance.** Inherited actions land where the person really acted,
  which fits the *field's* trajectory, not the candidate's. Per person, an arm's mean-glucose divergence from the
  field correlates **+0.64** with its excess time below 70. This yields an **admission criterion checkable before
  a run**: state how far the arm is expected to move, and read its levels only if that distance is small.
  Contrasts between arms carrying the artifact equally remain sound.
- **Insulin actuation is one-sided.** A controller can add or withhold insulin, never remove it. At the moment
  of most lows, delivery is already zero. This bounds the achievable benefit of any "dose less" mechanism and is
  a property of the therapy, not of the simulator.
- **Meal announcement outweighs any algorithm change measured so far.** Any comparison that does not hold
  announcement behavior fixed is measuring announcement.

### 7.2 Measurement — properties of CGM data

- **The 40 mg/dL floor and compression lows inflate absolute time below 54 in every arm.** Common-mode: deltas
  and rankings hold; absolute values are overstated. The counterfactual is *not* floored at 40, so its lows can
  read deeper than the field trace during a floored event.
- **The 400 mg/dL ceiling reaches the forecast, not only the level statistics.** A railed segment — consecutive
  readings at ~401 where recorded glucose does not move and real glucose does — corrupts anything computed from
  recent glucose change, and such a stream is otherwise flawless (clean cadence, no gaps, no duplicates), so
  nothing about it invites a check. Measured on one donor over 21,997 no-COB cycles, forecast error by time
  since the last ≥ 400 reading: **< 1 h median 5.72 mg/dL and 8.0 % of cycles over 20 mg/dL; 1–3 h 0.87 / 8.3 %;
  3–6 h 0.31 / 2.2 %; > 24 h or none 0.28 / 0.36 %** — a **23× enrichment decaying over ~6 h**, with **30 % of
  that donor's worst surviving cycles within 3 h of a rail against 2.1 % of all cycles.** Every pilot donor that
  rails shows it (20.0×, 14.5×, 3.7×). **Required screen:** check `(glucose >= 400).mean()` and the share of
  cycles within a few hours of such a reading **before** reading any forecast-fidelity statistic. The mechanism
  is not established and this explained 30 % of one donor's residual, not all of it.
- **A glucose value is not an identifier across streams.** The same physical reading reaches different records
  through different roundings; values recur up to 897 times in one 126-day record. Value-based matching rules
  are ruled out **as a family**, not individually.

### 7.3 Scope — what has not been validated

| Claim | Status |
|---|---|
| Ranking candidates on ΔTIR | **Validated** on held-out people, r +0.50 (§6.3) |
| Ranking candidates on Δt<70 | **Validated**, r +0.31; tied with the generator pooled |
| Size of a TIR change | **Scaling is not refuted and not demonstrated:** the reference-on-prediction slope is +1.32 [+0.85, +1.76], interval containing 1. What is established is an **intercept of +1.88** [+0.65, +3.11] — about two points of TIR at every edit that no tool predicts (§6.3) |
| Size of a low-range change | **Not validated for replay generally** — overstated ~2×; the default body is right-sized on these events (slope 0.73/0.94) but this is a body property (§6.4) |
| Any change in time below 54 | **Not validated. No tool in the project beats predicting no change.** Reported as a guard only |
| Dosing-strategy switch outcomes | **Not validated.** No tool ranks their t<70 change |
| Which individual gains from a **controller** switch | **Not validated — tested and negative.** Registered floor r = 0.55 at n = 13; primary cut measured −0.08 and +0.19 on the two hosts, largest magnitude over all cuts 0.52 and negative, every interval containing zero (§6.7) |
| Retrospective-correction mode switches | **Untested** — too rare in the record |
| Individual-person prediction | **Not supported.** Field changes at single edits are mostly need and noise; on the largest pool, TIR changes at real edits are barely more spread than at random dates |
| Populations outside the donor pool | **Not assessed** (§8.3) |
| Prospective human outcomes | **No evidence.** No prospective study has been run |

### 7.4 An open engine defect, found during this reporting period

**A windowed replay begins 16 hours into the window it was asked for**, so the first day is partial and is
scored as whole. Measured by comparing each run's logged start against its trace's own interval start: **six
arms, four donors, two window types, exactly +16:00 every time**, and **invariant to the insulin-lookback flag**
(24 h and 12 h both give 16:00), which excludes the one documented mechanism. The composition of the 16 hours is
**unidentified**.

**Severity is length-dependent and the failure is silent**: the first scored day covers 8 hours of 24, is
compared against a whole field day, the run exits cleanly and the day count matches. On a 36-day window it is
1 day in 36. **On a 2-day window it is a third of the first day — and 2 days is the length at which audit and
probe replays run**, including the fault-injection work of §4.4.

**Mitigation adopted** (does not depend on the unexplained constant): give each run lead days, then derive the
day mask from each trace's *own* coverage and require a day to be complete in **both** arms before scoring it.

### 7.5 The decision cadence is a dataset property, and can collapse silently

Documented, and demonstrated again during this reporting period. With `--data-dir` and no explicit
`--decision-times-csv`, `simulate` **adopts the export's recorded decision times as the decision cadence.** This
is deliberate — cadence is a property of the dataset, not of the run — but it means that *moving a donor onto an
export changes the cadence as well as the inputs*, and that a dataset whose decision record is sparse or absent
produces a sparse replay with no error.

The instance: the recorded decision file is built from one app's decision records, and the other app in a
cross-controller comparison uploads none. Measured across 13 donors, decision rows per window:

| Window | Decision rows per donor |
|---|---|
| First app | 9,796 – 37,019 |
| **Second app** | **0 for eleven donors, 1 for one, 271 for one** |

A second-app arm therefore stepped **187 times across 97 days**, while every arm printed a success code, produced
a well-formed trace, and reported the expected day count. **The only thing in the output that looked wrong was a
wall-clock time** — one arm finished in 15 seconds.

A related artefact in the opposite direction: on a Nightscout-path export the recorded grid can step two or
three times per bolusing cycle, 1–5 s apart (the decision, the enact write, and the post-dose residual), with
**44 % of steps in one era a repeat of the cycle before** against 17 % over the whole export — concentrated on
exactly the cycles that dose.

**Required check before any cross-dataset or cross-controller comparison:** verify that each arm's step count
and counter points per day are of the expected order, and set the cadence explicitly rather than inheriting it,
so that the two arms differ in the thing being compared and not in clock.

### 7.6 Late-received glucose silently selects which days can be scored

Same family as §7.5, and found in the same work. A decision at time *t* sees only samples the controller
actually held by then (`receivedDate ?? startDate <= t`, `InputWindowBuilder.swift:93`). **This is faithful, not
a defect** — a controller cannot dose off a reading it did not have. But where an app's uploads **backfill
overnight**, the replay cannot step through those hours, and the arm still exits successfully with a well-formed
trace, the right date range and no warning.

Measured on 13 donors across two apps, as the share of glucose readings received more than an hour after their
timestamp, against the days surviving a ≥ 80 %-of-288-bucket completeness rule:

| | First app window | Second app window |
|---|---|---|
| Late share, range over donors | **0–18 %** | **0–95 %** |
| Worst case | one donor 18 % late: 70 export days → 55 scored | one donor 95 % late: 88 export days → **5 scored**; another 41 % late: 46 days → **1** |

On the worst donor, 94–96 % of readings timestamped 00:00–04:00 UTC arrived over an hour late (overall median
lag ~1 minute, p90 **725 minutes**, max 1,436).

**The consequence is not a sample-size note — the surviving days are selected, not a random subsample.** On one
donor the field TIR over its 81 complete days is **74.58** and over the 4 days its arm could score is **65.81**,
an 8.8-point gap. Across that cohort the **field** cohort-mean ΔTIR changes sign (+1.14 → −0.34) depending on
whether the field delta is taken over each period's own days or over the days the replay could score.

**Required discipline, which is §4's two-party rule reached from the day mask instead of from the units: the
field side of any replay-versus-field comparison must name the same days as the replay side**, or the comparison
joins two different populations. Report both constructions where they differ.

Whether late receipt is a property of the app or of the later calendar period is **not identified** by that
design: the second period always follows the first, so app and era are confounded. **The era half is since
excluded**, measured on 478 donors of the first app with no second-app period at all over the same months:
withheld share 3.45 / 1.63 / 1.02 / 1.49 / 1.36 % for June–October 2026, making the switchers' second-app
period the *quietest* of the five. That is a between-cohort comparison, not within-person, so it excludes the
era and does **not** establish any particular uploader.

**This is not confined to the switcher cohort, and the engine now reports it.** `simulate` prints a provenance
warning, and records it in the trace, giving two shares: instants holding glucose the controller had not
received, and instants with no visible reading at all. The second discriminates a sensor gap from a withheld
upload — they are the same hole until both are printed (one donor reads 3.0 % of instants unusable with 0.0 %
holding glucose, a sensor that was off; another 45.2 % with 26.7 % holding it, an uploader that was behind).

Measured over the **standard golden and frontier window** on the pilot pool, the donor behind most golden cases
has **23.6 %** of the window's decision instants that the export could not make visible to a controller, with
three others at 8.7 %, 1.7 % and 1.1 %. Every arm on that bed had been exiting successfully with an empty
warning list.

**That share is not a count of steps any arm lost, and the two must not be quoted together.** Two gates are
nested, not two settings of one threshold: a cycle is first dropped on reading-**timestamp** proximity
(`DecisionTiming.skip`, which never consults the received time), and visibility binds afterwards on the
already-filtered slice. **An arm's lost steps are therefore the union of both causes, while this share measures
only the upload one.** On a backfilled night the timestamps are regular, so a stale-reading guard passes and
visibility is what stops the step — which is why the two track each other on some donors and why that agreement
is a property of those donors rather than an identity.

**The resulting exposure, in its narrowest correct form:** any figure from such a donor read as a **level** over
that window is a level over 76.4 % of it, selected by upload behavior. Arm-versus-arm deltas remain common-mode
and safe.

**The distinction this report draws, and the reason it is a limitation and not a retraction:** comparisons
**between arms** on such a donor are sound, because both arms carry the same thinning, so it cancels in the
difference between them (§7.2) — and the golden references re-recorded for the new warning string moved **no
number** (16 of 25 cases gained the string, maximum absolute difference 0, 25/25 identical afterwards). What is
exposed is every comparison against the **field**, where the two sides can name different days. Each such
comparison in the project has since been audited and all three were found clean (§6.3).

---

## 8. Applicability of the validation evidence to the context of use

V&V 40 asks whether the validation conditions resemble the conditions of use.

### 8.1 Where applicability is strong

- **Same quantity.** The validation measures predicted-versus-actual change in TIR and time below 70 — the exact
  quantities the COU ranks candidates on.
- **Same instrument.** The natural experiments are run through the same engine, the same scoring path and the
  same masking policy as a candidate evaluation.
- **Same direction of use.** The scoreboard scores the **pre-edit-window-only** prediction, which is
  structurally the same problem as evaluating a candidate that has never been run.
- **Independent reference.** The field comparator is placebo-controlled (§6.2), so the validation is against an
  estimated causal effect rather than a raw before/after difference.

### 8.2 Where applicability is limited

- **A settings edit is not an algorithm change.** The validation exercises the model's response to *parameter*
  changes (basal, ISF, carb ratio, target). Candidates typically change the *forecast* or the *target
  trajectory*. The project's design principle — change the controller's inputs, not its output — means a
  candidate's effect arrives through the same forecast-and-dose path the edits exercise, but **this is an
  argument from mechanism, not a validated equivalence.**
- **Edits are self-selected.** People edit settings because something changed. The need-shift covariate and
  matched placebos address this; they do not eliminate it.
- **The low-side reference is near zero**, which limits the resolving power of any low-range validation on these
  events and is part of why time below 54 is unvalidatable here.
- **Settings chosen before the holdout** (the faithful filter, the 0.41 budget discount) are calibrated, not
  validated.

### 8.3 Population applicability — not assessed

The donor pool is a convenience sample of people who use a DIY automated insulin delivery system and consented
to donate data. It is not a random or representative sample of people with type 1 diabetes. **No analysis in
this report establishes that the model's performance transfers to any other population.** Donor sex is not
available in the source data. The pool skews toward people with the technical means and motivation to run a DIY
system, and toward glucose control better than typical. For the COU — ranking candidate changes for *this*
software's users — the pool and the population of interest substantially overlap, which is the basis on which
the evidence is offered; for any wider claim it is not evidence.

---

## 9. Configuration management and reproducibility

- **Controller code** is pinned as git submodules. Replay fidelity is reported against named behavior classes
  (`docs/loop-algo-classes.md`).
- **Data** is versioned (`DATA_VERSION`), with per-export manifests carrying per-file sha256 and byte counts
  (§3.3). A version-effect record now distinguishes **"superseded but equivalent for this donor"** from
  **"known-wrong for this donor, re-export"**, so a version bump no longer marks every export invalid — verified
  on a 25-donor pool as 25 reported safe, 0 stale. An uncharacterized version counts as affected, so the
  mechanism can only narrow a staleness claim, never widen one.
- **Scoring provenance** is stamped into every statistics record (§4.3).
- **Runs** are executed from frozen code copies named for their commit, not from a live checkout. A policy added
  to the trunk is **inert** until the frozen copy is remade — a known hazard, documented, with the requirement
  that a shared-scoring change be tested against the frozen path.
- **Known reproducibility failures, recorded.** Two 2026-12 runs could not be reproduced: one whose compaction
  code was modified after its statistics were written, and one whose pinned binary no longer existed. Both were
  discovered only when someone tried to re-derive a number already quoted. The standing requirement is that any
  run whose numbers will be quoted again keeps its pinned binary (or the commit and build recipe) and lets its
  statistics record the policy and inputs they were produced under.
- **A derived constant transcribed by hand is treated as an input change, not a constant.** One instance
  silently broke a bitwise identity on 18 deliberately frozen events (25.802 against 25.779 — too small to look
  wrong, large enough to fail the assertion), and a diff could not show it. The rule adopted: extend an artifact
  by appending to the original file rather than recomputing it, and derive a constant in the script with the
  filter that produced it.

---

## 10. Independent review

A dedicated **review** role checks other roles' results before they reach the project owner — claims,
statistics, reproducibility and faithful replay — running the same verification standard independently, on top
of each role's self-check rather than instead of it. Review findings during this reporting period include the
withdrawal of one candidate's framing, correction of a published range's endpoints, and correction of a clause in
the shared standard that had been stated more strongly than its evidence supported.

**The project's self-assessed dominant failure mode**, recorded in its shared standard and relevant to how much
weight any single check carries here: *a check that runs, passes, and is about a different object than the claim
it was meant to settle.* Seven instances across five authors were recorded on 2026-12-16 alone. The adopted
remedies are structural rather than attentional — name the population beside every count, assert that handled
plus skipped equals inputs, re-run the **consumer** of a fix rather than inspecting what was edited, price a
co-occurrence share against a null placed on the same instrument, and check that a registered bar is capable of
failing before registering it.

---

## 11. Credibility gaps and planned work

| Gap | Current state | Planned |
|---|---|---|
| Model freeze / pre-registration | Not done, by decision — the project is in an exploratory phase | Cheap, non-constraining credibility work first: known-answer tests, held-out events, input uncertainty quantification |
| Input uncertainty quantification | Partial: body sensitivity ×0.75 / ×1.25 / schedule, and both insulin curves, reported beside results | Systematize |
| The 16-hour window start | Measured, unexplained, mitigated (§7.4) | Identify the composition; or make the coverage-derived day mask standard |
| Strategy-switch prediction | No tool ranks it | Open |
| Controller-switch prediction, per person | **Tested against a pre-registered floor and failed it** (§6.7). Identified cause: the second app's own settings are not in the record, so those windows replay on defaults | Not reopenable on this record. A cohort-mean bracket is reachable at larger n; a per-person claim needs the settings |
| Late-received glucose selecting scored days | Measured, faithful behavior now reported by the engine, consequence quantified (§7.6); reaches the core pilot bed at 23.6 % of one donor's instants | **Audit closed, three of three comparisons clean** (§6.3): the prediction reference is clock-defined and never opens a replay artifact; the forward simulator generates every instant of its window; the generator's shared mask is a per-arm row filter, not a grid. Remaining work is to keep any future **level** comparison matched on days, since differences are common-mode and levels are not |
| Time below 54 | Unvalidatable at single events | Remains a reported guard, not a ranking axis |
| Carb-ratio edit gain | Diagnosed; mechanism implemented and measured; the controller compensates (§6.3) | Understood, not closed |
| Population transfer | Not assessed | Out of scope for the current COU |

---

## 12. Conclusion

**Supported by the evidence in this report, within the context of use of §1.2:**

1. The replay simulator **reproduces the dosing decisions of deployed AID systems** on donor records, to within
   a few mg/dL of forecast worst-case and 0.05 U of dose, under a configuration-fidelity and exclusion
   discipline that treats each remaining mismatch as a defect to be found (§5).
2. It **ranks the direction and relative magnitude of real therapy changes** on people held out from every
   calibration decision, at ΔTIR r +0.50 [+0.32, +0.66] and Δt<70 r +0.31 [+0.15, +0.50] against a
   placebo-controlled field reference (§6.3) — the best of the project's three independent simulators.
3. Its software is **verified against a 25-case golden reference suite covering every simulation mode**, with
   mandatory identity gating, fault-injected input paths, and provenance stamping of the scoring policy (§4).

**Not supported, and stated as such wherever a result is reported:**

4. The **magnitude** of a predicted change, with the failure now located. The scaling is **not** the defect: the
   reference-on-prediction slope on TIR is +1.32 [+0.85, +1.76], an interval containing 1, and the threefold
   under-prediction reported until 2026-12-17 was an artifact of comparing a predicted spread with the field's
   (§6.3). What the same fit establishes is an **intercept of +1.88 points** [+0.65, +3.11], flat across edit
   classes: a gain at every edit that tracks no tool's prediction, and that a settings-only simulation should not
   be expected to produce. On the low range the magnitude is a property of the body model, right-sized for the
   default body on these events and overstated three to five times by the previous one (§6.4).
5. Any **change in time below 54**, for which no tool in the project outperforms predicting no change (§7.3).
6. Any claim about an **individual person**, any **dosing-strategy switch**, any **controller switch** — the
   last tested against a floor registered before the run and failing it, with the cause identified (§6.7) — or
   any **population outside the donor pool** (§7.3, §8.3).
7. **Any prospective clinical claim whatsoever.** No prospective study has been run, and the model's role in the
   project's own process ends at proposing an off-by-default experiment to an independently reviewed
   open-source project.

The project's own operating rule is the honest summary of the above: **rank on replay and the generator, treat
the size of a TIR gain as a floor from every tool, name the body beside any low-range number, and give no verdict
where the two disagree on the direction of a low-range change.** Its middle clause read *"size on the
generator"* until 2026-12-17; §6.6 records why that was withdrawn and what is not yet measured in its place.

---

## Appendix A — Primary source documents

| Document | Contents |
|---|---|
| `docs/agents/verification.md` | The verification standard every role self-checks against |
| `docs/credibility/prediction-scoreboard.md` | Predictive-validity results, all simulators, dated rows |
| `docs/credibility/natural-experiment-placebo.md` | Construction and validation of the field reference |
| `docs/credibility/README.md` | Holdout draw, strata and the rule governing its use |
| `docs/OVERVIEW.md` | The three simulators and the fidelity-before-frontier ordering |
| `docs/simulator-guide/README.md` | Technical description of measured-ICE replay |
| `docs/simulator/LESSONS.md` | Dated defect and verification record for the engine |
| `docs/loop-algo-classes.md` | Deployed-app versus algorithm-package behavior classes |
| `docs/FRONTIERS.md`, `docs/candidates/README.md` | Candidate scoring method and the full ledger, failures included |
| `scripts/golden.py` | The reference-trace suite |
| `AGENTS.md` | Shared working rules, including the trap register cited throughout §7 |

## Appendix B — Terms

| Term | Meaning |
|---|---|
| **ICE** | Insulin counteraction effect: everything that moved glucose that modeled insulin action did not |
| **DTR** | Decision-time replay: both arms see identical real history and only recommend; no feedback |
| **TIR** | Time in range, 70–180 mg/dL |
| **t<70 / t<54** | Percentage of time below 70 / 54 mg/dL |
| **Insulin-needs dial** | `--candidate-insulin-needs f`: basal ×f, ISF ÷f, carb ratio ÷f — the aggressiveness adjustment any user can already make, and the reference a candidate must beat |
| **Lift** | Signed closest-point distance from a candidate's (TIR, low-range) point to the reference algorithm's own swept dial |
| **Field** | The recorded real-world data, as against a simulated arm |
| **Faithful replay** | A replay that reproduces the person's recorded decisions within the §5 tolerances |
