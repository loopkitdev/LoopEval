# The additive patient simulator — model guide

A virtual person with type 1 diabetes, assembled from named, separately evidenced parts, run in closed loop with
LoopEval's real Loop algorithm. For every part this guide gives its **form**, its current **settings**, how each value
was **set** (literature, a fit, or a donor measurement), the **rationale**, and its **personal basis** — whether the value
is the twin's own (from its donor), drawn per person, redrawn per event, or one constant for everyone.

`COMPONENTS.md` is the compact registry; `evidence/0x` holds the full citations; `LESSONS.md` holds every test behind a
value (`L n` below). Code: `analysis/loopeval_analysis/patient_sim/`. Values are the code defaults except where the reference run sets
them. **Read the reference's configuration from a run's own `cohort.json`, never from prose** — two switches have
differed silently from what these docs implied (L 657, 665, 666). The reference is **nr3** (2026-12-03, runs/2026-10-31-additive-gesplit): 112 people x 14 days. In full:
templates `templates_pilot_resid_nr2.csv`; `--enable rc_own,night_pro,uls,resid,site_clock,gb_own`;
`--disable stress,illness,menstrual,steroid,act_frag`; `--set ex_sat=0.1,p_log_pro=0.12,p_log_rescue=0.12,`
`graze_keep=0.0,flow_sd=0.0,rcl_mult=0.16667,egp_share=0.62,unl_mult=1.05,pro_onset_add=-15,si_norm=1.0`.
Everything else runs its code default, which notably leaves **`day`, `circadian`, `dawn`, `sleep`, `gh` and
`alcohol` ON** and `ppr_a` at **0.6**. Its lineage, every adoption's numbers and how to revert are in
`docs/agents/additive.md` (*Current reference*); this guide does not repeat them.

It is the evidenced core with **NO RESIDUAL LAYER** — the first reference without one (L 798, 799):
- **level:** each donor's own MEASURED quiet-night glucose (`gb_own`, L 503) plus two cohort constants,
  `egp_share` 0.62 and `unl_mult` 1.05. The constant drift `resid_m` that used to hold it is deleted, with its
  fitters;
- **low side:** the pre-emptive snack threshold relaxed 15 mg/dL (`pro_onset_add` −15, L 791-793), which takes
  over the low time the negative drift used to generate;
- **cohort sensitivity at 1.0 of the yardstick** (`si_norm`, L 813): the 8% cut is gone. Both arguments that
  kept it (L 597, 613) were properties of `resid_m`;
- **core switched off:** stress, illness (B6), cycle (B5), steroids (B14), waking fragments (C7), grazing (F9)
  and absorption fluctuation (A4c). The four life modulators and C7 are under re-test (L 813, 814): C7 is a
  measured ALTERNATIVE to `si_norm` 1.0, not a companion.

**§ 10 and the score narrative immediately below are still rf2 / kd2-era and are OWED a regeneration on nr3.**
Quote nr3's numbers from LESSONS 813 and the overlay until then, never from this page.

On the three instruments, in increasing order of power (§ 10): the cohort score is level with ov0 (0.370 against
0.372); the **paired per-person deviation is cut 57%** (2.28 against 5.36); and the change response to a settings edit
is better on all four ratios and all three rankings. The response is still damped — glucose moves about 0.75 of the
field's for the same edit — and that is now attributed rather than open: our Loop's DELIVERY reaction to an edit
matches the real deployment's (+9.96 U/day per log-unit against the field's +9.14 at matched baselines), so what is
left is glucose moved per delivered unit (L 677).

Delivery is scored by record rate, as eda reads the donors' records (L 455). Mean, CV, TIR, TDD and every low statistic
are on the donors' or close (gap < 0.35).

**Personal basis legend**

| Tag | Meaning |
|---|---|
| **Donor** | Taken from the twin's own donor record: measured or fitted on that person's Tidepool data (template column). The twin carries its donor's value. |
| **Drawn** | Drawn per person from a population distribution (literature or cohort-fitted). Personal, but not from the donor. |
| **Event** | Redrawn per meal, dose, sensor session, site, day or episode. |
| **Cohort** | One value for everyone. |

**[J]** marks a judgement still waiting for evidence.

---

## 0. Ground rules

1. **Keep unexplained terms to a minimum** (L 1; Pete 2026-11-03 — the rule is not exclusive). A source of
   variability becomes a NAMED part only once its size has its own controlled-condition evidence, and free-living
   statistics are targets the named parts must reproduce together, never inputs to a fit. What the named parts cannot
   explain goes into one separate, labelled term — the residual (§ 9), fitted per donor. The work is to SHRINK it by
   finding measured causes, not to tune the named parts until it disappears.
2. **Real-world data is the primary test.** Every twin is scored by the same code as the donors (`validate.py`).
3. **The body follows the data, not the user's entered settings** (Pete 2026-10-19). Where a donor has a data-fitted
   value (ISF from their glucose response, basal shape from delivered insulin, insulin type from Loop's recorded IOB,
   meal response per entered gram) the body takes it. The controller keeps the donor's own settings.
4. **Realism, not agreement with Loop** (Pete 2026-10-17): the body is calibrated to physiology and donor data, never to
   Loop's curves or forecasts.
5. **The patient is independent of the controller** (Pete 2026-10-18): RC mode, GBAF and strategy are controller
   configuration, never patient traits. Validation runs give each twin its donor's deployed controller (`--enable rc_own`).
6. **The person is a second controller.** Behaviour is a set of traits, mostly the donor's own.
7. **Truth and belief are separate.** Body, settings and the person's estimates are drawn separately; the gaps between
   them are simulated.
8. **Review before adding** (Pete 2026-10-18): after an adopted change, re-check every component against its own target
   (`review.py`) before adding the next.

---

## 1. Architecture

### 1.1 The minute loop (`world.py`, `World._minute`)

| # | Step | Code |
|---|---|---|
| 1 | Modulators → `si_mult`, `egp_mult` (circadian, day level, cycle, illness, nightly factors, steroids) | `modulators.Modulators.at` |
| 2 | Fat-induced insulin resistance and hyperglycaemic resistance multiply `si_mult` | `World._fat_si`, B11 |
| 3 | Exercise and everyday activity: intensity, uptake, acute + delayed SI, absorption | `exercise.Exercise.at` |
| 4 | Site state: absorption speed by site age, absorbed fraction (failing, dislodged, LH) | `device.Pump.site_state` |
| 5 | Pump delivers this minute's basal and bolus after its errors and faults | `device.Pump.deliver` |
| 6 | Insulin enters the body (basal depot; each bolus its own depot with jitter) | `physiology.Body.infuse` |
| 7 | Body integrates one minute (gut, glucose, insulin, EGP, counter-regulation) | `physiology.Body.step` |
| 8 | Sensor sees blood glucose; on a reporting minute returns a reading or a gap | `sensor.Sensor.step` |
| 9 | Behaviour: the day's plan, then defense and corrections on the latest visible reading | `behavior.Behavior.minute` |
| 10 | Truth is logged | `World.truth` |

Time is local minutes from `EPOCH` (Monday 2026-01-05 00:00).

### 1.2 Coupling to LoopEval (`loopeval_io.py`)

- **Export**: 30 h of internally driven history (an open-loop pump user at the person's settings), then the sensor grid.
  Only the candidate arm of the trace is meaningful.
- **Controller**: deployed Loop-main (`--no-mid-absorption-isf --no-gradual-transitions-gate --legacy-rc-decay`).
  Strategy (temp basal or automatic bolus) per twin from its donor's share of autobolus days (G6b). `rc_own` gives the
  donor's deployed RC mode (integral + clamp for 19 of 112); GBAF donors get their deployed GBAF.
- **Settings**: the donor's ISF / CR / basal schedule and eras, a correction range target ± 5 mg/dL (donors' median range
  width is 10, L 368), limits, suspend threshold (`suspend_own`), dated settings edits (F13), Temporary Overrides (F12).
- **Plant**: protocol v2 (`--external-plant --plant-behavior`): LoopEval sends doses; the plant returns CGM, carb
  entries and bolus requests (a ratio of Loop's recommendation, or absolute units for food dosed by hand).
- **Loop not acting** (G9): offline windows and pump errors at the donors' measured rates are written to
  `disruptions.csv`, which LoopEval honours.

### 1.3 Seeds and streams

`(person, seed)` fixes everything. Independent RNG streams (modulators, behaviour, sensor, pump, absorption, misc, and
per-trait streams such as the strategy draw, gastric-emptying draw and circadian draw) keep every `--disable` arm a
paired comparison on the same people.

---

## 2. The person — truth, settings, devices (`person.py`, `templates.py`)

The template is one of 168 ice pilot donors (DIY Loop, BDDP). `templates.py` builds its columns from the donor's
`ice_v32` export (steps, meals, therapy); `templates_pilot_logs.csv` lives outside the repo.

| Component | Form | Settings | How set | Rationale / evidence | Personal basis |
|---|---|---|---|---|---|
| G1 Template | a donor row, lightly jittered | TDD, ISF, basal ×lnN(0, 0.10) each | — | a twin stands for one ~2-week window of its donor | **Donor** |
| G2 True ISF | body ISF = the donor's data-fitted ISF | ISF_W 1.0 (fully on the data); clip 0.5–2× settings | ICE ISF yardstick (fasting OLS of glucose change on insulin absorbed, shrunk to the basal rule) × the body-model fit (`fit_body --regression`) | body follows data (rule 3); L 261 | **Donor** |
| G3 Body weight | ½ log age prior + ½ log TDD / U-per-kg(age), ×lnN(0, 0.12) | clip 15–160 kg | — | a profile age can belong to the account holder (eda L47) | **Donor** (age, TDD) + Drawn |
| G4 Insulin balance | true basal = share × TDD / 24; carbs eaten = TDD (1 − share) CR_true, covering all intake (meals, snacks, grazing, rescues, protein glucose) | share N(0.5, 0.07) shifted to centre 0.42, clip 0.25–0.7 | judgement centre below the scheduled share (donors' Loop trims night basal) | TDD is the measured constraint; L 124–125, 143 | **Donor** (TDD) + Drawn (share) |
| G5 Settings | the donor's own ISF, CR, basal schedule, target, limits, suspend threshold | — | donor therapy.json (eras) | Loop runs what the donor ran | **Donor** |
| G6 Devices | sensor family, pump, insulin formulation | formulation from the recorded brand, relabelled from Loop's recorded IOB (`add_insulin_from_iob`); unrecorded: rapid 52 : ultra-rapid 20 | IOB-curve RMSE per donor (51 of 52 recorded ultra-rapid matched) | L 248 | **Donor** |
| G6b Dosing strategy | autobolus with probability = donor's share of autobolus days | own stream | donor dose records | 40 of 50 "autobolus" donors spent days in temp mode; Loop's automated total then 1.04× (L 331) | **Donor** |
| G7 Carb sensitivity (CSF) | CSF = 1.05 · [1.85 · ISF_data · TDD / 500]^0.5 · [settings ISF/CR]^0.5, each ×lnN(0, 0.15); f = CSF·BW·VG/1000 | `csf_w` 0.5 (half data, half settings) | constant 1.05 calibrated to the labeler's g-eq per entered gram (1.21 vs donors 1.19) | ice L54; L 197, 300 | Donor + Drawn |
| G7b Per-donor meal response | CSF × the donor's labelled g-eq per entered gram over its twin's, reliability-shrunk, pooled over two rounds; intake grams held | multiplier p10 / 50 / 90 0.60 / 0.96 / 1.44 | ice labeler on donor and twin (`csf_geq_mult`); cohort level × 1.05 (`csf_lvl`) set between the labelled g-eq per gram and the post-meal ICE integral | L 358–359, 401 | **Donor** |
| G8 Effective-ISF calibration | SI_D and the EGP-arm gain solved so the TOTAL drop per unit on the linear body equals the true ISF; Ib from true basal | EGP share of the effect U(0.7, 0.9) | per-person probe; share centred on Romeres 2025 (meal EGP nadir 44 ± 17%) | L 143, 195 | Derived per person |
| G9 Loop not acting | offline windows run scheduled basal; pump errors and short missed cycles keep the last command | offline 0.9 / day, lnN(32 min, 0.86); errors 2.45 / day × 3 min; missed cycles with CGM present, single 4.4 / day and 2–3-slot 0.5 / day (median) | donors' disruptions.csv; decision_times.csv (`add_missed_cycles`) | Loop decides in 92% of donors' 5-min slots (L 60, 377) | **Donor** rates, Event draws |

---

## 3. Physiology (`physiology.py`, `insulins.py`)

| Component | Form | Settings | How set | Rationale / evidence | Personal basis |
|---|---|---|---|---|---|
| A1 Glucose kinetics | one pool; insulin-independent glucose effectiveness SG(G − Gb) | VG lnN(1.88 dL/kg, 0.15); SG lnN(0.0045 /min, 0.5); Gb N(119, 7) | SG inside the UVA/Padova range 0.0013–0.0047 | 0.003 left the level +6 (L 208); 0.5–0.7× raised the level (L 349) | **Drawn** |
| A2 Subcutaneous insulin PK | per-dose depot: delay → Isc1 →kd→ Isc2 →ka2→ plasma, ke 0.127 | kd lnN(0.030, 0.31), ka2 lnN(0.018, 0.21), VI 0.126 L/kg | ka2 centre refit to the lispro clamp profile; half the ReplayBG log-SD | L 9 | **Drawn** |
| A3 Formulations | delay, kd/ka2 multipliers, fast-route share | lispro/aspart reference; Fiasp, Lyumjev fitted to clamp contrasts; glulisine; regular | `insulins.fit_formulations` | evidence/01 §3.2 | **Donor** (via G6) |
| A4 Per-dose absorption jitter | ω scales kd, ka2, fast route per bolus | lnN CV 15% | Heise 2017 repeat clamps net of the SI share | evidence/07 | **Event** |
| A4d Dose-dependent bolus absorption | bolus depot rate × (dose / 15 U)^(−β), capped 0.7–3 | β 0.1 | Heise 2017 (aspart tmax 65.7 / 72.1 / 75.2 min at 0.1 / 0.2 / 0.4 U/kg) | L 433, 437 | **Event** |
| A4c Absorption-rate fluctuation | absorption rate × exp(log-OU), along each dose's curve | sd 0.5, τ 60 min [J] | Heinemann 2002: GIR at each time varies 25–30% across occasions vs 10–20% for summary measures (local blood flow) | L 417, 419 | **Event** |
| A4b Posture | upright absorption × (1 − p), asleep supine | p = 0.5 × U(0.19, 0.44) [J half-size] | Hildebrandt 1985 | L 163, 169 | **Drawn** |
| A5 Insulin action — disposal | X_D (rate p2) on absolute insulin; uptake X_D·M(G) − X_b·Gb; M = Gb + κ(G − Gb) above Gb, ∝ G below | p2 0.025 /min; κ lnN(1.0, 0.4) | p2: 0.2 U/kg lispro clamp (GIR peak ~100 min); κ: Best 1981 full text (uptake ∝ glucose) | L 303, 365 | Cohort p2; **Drawn** κ |
| A6 Insulin action — EGP | X_E (rate p2E) on relative insulin through a saturating hepatic signal; EGP = EGP_b · c(t) · clip(1 − sE·X_E) | EGP_b N(2.5, 0.33) mg/kg/min; p2E 0.012, faster offset 0.015; sE from G8's share | clamp GIR peak 108 min; post-meal EGP nadir vs Romeres 2025 | L 131, 193–196 | **Drawn** |
| A7 Renal excretion | Rcl(G − Rthr) above Rthr | Rthr N(180, 25); Rcl lnN(0.003, 0.3) | literature | evidence/01 §4.3 | **Drawn** |
| A8 Hypo risk amplification | S2013 form | λ 0 (off) | at 0.5 gave t<54 8.5% vs 0.13% | L 10 | Cohort (off) |
| A9 Counter-regulation + HAAF | EGP boost CRmax · h · σ((cr_g − G)/5), τ 15 min; h falls under 54 and recovers over 60 h | CRmax lnN(0.137, 0.5) mg/kg/min; cr_g N(65, 5) | fitted to the share of donor lows reaching 54 and nadir depths | L 166, 272, 360, 394 (on the FDA-held sensor) | **Drawn** |
| A10 Gut — mixed meals | per-meal parcels through stomach 1 → stomach 2 → gut; saturating energy ceiling (Vmax 3 kcal/min, Km 60 kcal) shared by everything in the stomach | f N(0.9, 0.05); per-meal speed lnN(0, 0.4); between-person Vmax lnN CV 30% and 28% delayed ×0.6–0.8 | Brener 1983, Hunt 1985, Calbet 1997; Samsom 2003 | evidence/09; L 33, 88 | **Drawn** person, **Event** meal |
| A10b Fast liquid phase | a share of each meal empties fast (0.08 /min) outside the ceiling | mean 0.35, per-meal Beta SD 0.40; 12% of main meals carry a sugary drink | donors' 5-min CGM step tail and G7 velocity kurtosis | L 268–271 | **Event** |
| A10c Slow late phase | 15% of each meal empties at Dalla Man kmin 0.008 /min | share [J] | Dalla Man 2007 | L 120; raising it flattens meals (L 364) | Cohort |
| A11 Hypoglycaemic acceleration | emptying × (1 + 1.5σ((70 − G)/5)) | ×2.5 below ~60 | Schvarcz 1995 | evidence/01 §6.4 | Cohort |
| A12 Fat and protein | early: fat slows emptying (via the energy ceiling); late: protein glucose 0.3 g / g, delay 90 min, chain 1/60; fat SI dip 1 − ρ·fat/50 from 0.5 h, full 1.5–6 h, gone by 10 h, relative to the person's own usual fat | fat / protein per carb gram from the person's carb share of energy (30 kcal/kg, rest 69 / 31% fat / protein), ±50% per meal; ρ U(0.1, 0.6) | Wolpert 2013 (+42% insulin after a high-fat dinner); Laxminarayan 2015 onset; Elleri 2013 LG meal (~0.49 g glucose per g protein + fat); Paterson 2017 | L 151, 352, 370, 373, 432 | **Personal** mix, **Drawn** ρ, **Event** composition |
| A12b Post-meal insulin action | SI × (1 − a·w) after each main meal; w in over 30–60 min, full 60–180, out by 240; relative to the person's own meals (mean 1 over the days) | a 0.4 | fitted to the donors' post-meal counteraction; no tracer study sizes it | L 321, 407, 408 (Pete: meal shape over lows), 436 | Cohort |
| A13 Fast glucose | rescue, proactive snack, exercise carbs, grazing: fast parcel, bioavailability f × 1.25 | — | Brodows 1984 (~3–4 mg/dL per g) | L 18 | Derived per person |
| A14 Circadian gastric emptying | emptying ×1.25 at 06–11 h, ×0.8 at 17–23 h, 1-h ramps | Goo 1987 ratio 1.54; split [J] | the split with the morning at 1.0 breaks dinner (L 375) | L 180, 339, 351 | Cohort |
| A15 Meal-slot composition | fat ×0.72 / 0.97 / 1.14, protein ×0.86 / 0.86 / 1.24 at breakfast / lunch / dinner | — | Vetrani 2022 (1,264 records, HCL) | L 338 | Cohort |

---

## 4. Time-varying modulators (`modulators.py`)

| Component | Form | Settings | How set | Rationale / evidence | Personal basis |
|---|---|---|---|---|---|
| B1 Circadian sensitivity | one of Visentin's 7 B/L/D classes, switches 07 / 11 / 17 h with 1-h ramps, daily mean 1 | classes equally likely; low/high N(0.40, 0.23) at the full swing (L 38) | equal classes put 09 h on the donors' (L 59); swing from circadian_amp | Hinshaw 2013 (pattern individual) | **Drawn** |
| B1b Basal-need shape | EGP × the donor's quiet-hour delivered-insulin shape (mean 1) | quiet = no entry / manual bolus in 4 h, not disrupted | `add_delivered_profile` | donors' schedule shape over-states quiet need (L 214, 250); flat or schedule^0.5 shapes trade the lows (L 371) | **Donor** |
| B1c Per-donor circadian SI | the donor's own B / L / D SI posterior (`circ_own`) | — | `fit_body --segments` | reliability B 0.53, L 0.08, D 0.37 (L 335) | Donor, **off** |
| B2 Dawn phenomenon | EGP ramp to a 07:00 peak | p 0.52; amp lnN(0.3, 0.6) [J] | Ostrovski 2020 | only for people without a donor basal shape (the shape carries dawn, L 51) | Drawn (mostly unused) |
| B3 Day-level SI | independent lognormal per day | CV 8%, no persistence | repeat clamps 6–15% (evidence/07) | no measured day-to-day persistence (evidence/07) | **Event** (day) |
| B5 Menstrual cycle | SI falls through the late luteal phase to a low at onset, recovers by day 3 | 63% respond; amp lnN(0.08, 0.5); cycle N(28, 3) d | BDDP G7 cycle logs (493 events): +2 to +4.7 mg/dL to onset | L 136 | **Drawn** (F 13–50) |
| B6 Illness | Poisson episodes 1.5–15 d; SI −10 to −35%, EGP +0–15%; 20% GI (SI up, intake ×0.7) | 3 / yr adults, 5 / yr children | Mehta 2010; Tinti 2025 | evidence/02 | **Event** |
| B7–B10 Nightly factors | sleep loss (−5% SI / h), nocturnal GH (CV 0.32 on a 20% dawn increment), evening alcohol (63% drink, 3–20% of nights), stress (1/3 react; −18% SI 1–6 h, Moberg 1994) | — | Donga 2010, Edge 1990, Turner 2001, Riazi 2004 | evidence/12; L 77 | **Drawn** + Event |
| B11 Hyperglycaemic resistance | SI × (1 − H), H → 0.26·clip((G − 140)/220), builds τ 6 h, fades τ 24 h [J τ; L 80] | — | Vuorinen-Markkola 1992; Yki-Järvinen 1987 | L 43 | Cohort |
| B14 Oral glucocorticoids | courses 0.09 / yr; morning dose; SI loss U(0.35, 0.60) tapering | — | Bevier 2008; Waljee 2017 | L 140 | **Event** |
| Scenarios (off) | pregnancy (X9), thyrotoxicosis (X12), niacin (D14), damaged insulin (D34), GLP-1 RA (B12) | `--set` / `--enable` | per factor catalog | L 87, 141, 336, 354 | — |

---

## 5. Exercise and everyday activity (`exercise.py`, `behavior.py`)

| Component | Form | Settings | How set | Rationale / evidence | Personal basis |
|---|---|---|---|---|---|
| C1 Insulin-independent uptake | ex_uptake · gain · Y · G/Gb, Y = intensity through a 7-min lag | ex_uptake lnN(3.0, 0.3) [J] | Dhaliwal 2025 glucose dependence | evidence/10 | **Drawn** |
| C2 Acute + delayed sensitivity | action × (1 + 2.0·(0.6 + k)·gain·Y/(Y + k) + Z): saturating in intensity, equal to the linear 2.0·Y at Y 0.6, ×2.5 at walking; Z driven above Y 0.12, decays τ 600 min | α 2.0, k 0.1, b 0.134 | Romeres 2021 (size at 0.6); Pemberton 2025 and the donors' workouts (no intensity dependence: METs < 4 / 4–6 / ≥ 6 net −7 / −13 / −9) for the shape; McMahon 2007 | L 34, 57, 243–246, 494–495 | Cohort |
| C3 Absorption during exercise | × (1 + 0.5 I) [J] | — | evidence/02 §1 | — | Cohort |
| C4 Anaerobic EGP surge | EGP + 28 mg/kg/min × intensity × anaerobic share above 60% of reserve | — | BDDP workouts ≥ 8 METs (rise ≥ 20 in 46%) | L 243, 247 | Cohort; **Drawn** anaerobic share |
| C5 Sessions | 0–5 / week, ~40 min, slot, pre-exercise carbs p 0.3; intensity from donors' workout METs (`ex_mets`) | — | validated against 18 k BDDP HealthKit workouts (L 137) | evidence/02, 04 | **Drawn** |
| C6 / C7 Everyday activity | episodes lnN(2 / day, 0.55), lnN(18 min, 0.75); waking background as alternating sitting and light bouts; intake covers the expected activity | METmax lnN(9, 0.25) age-adjusted; gain lnN(0, 0.5) | T1DEXI, NHANES, UK Biobank; Healy 2008 | L 34, 161, 163 | **Drawn** |
| C8 Activity and the gut | emptying up to ×1.15 walking, ×0.5 hard | — | Franke 2008 | L 344 (neutral) | off |

---

## 6. Sensor (`sensor.py`)

Per family (G6, G7, Libre 3, Libre 2, Medtronic); the twin wears its donor's family. Each session draws its own
calibration, noise level and transient rate.

| Component | Form | G7 / G6 / Libre 3 | How set | Personal basis |
|---|---|---|---|---|
| D1 BG → IG lag | first-order filter; G7 τ × 1.5 while glucose falls | τ 3.5 / 3.78 / 1.8 min | Vettoretti 2019; device studies; the fall factor sized on G7 MARD by rate of change (Garg 2022 Table 5; Cengiz & Tamborlane 2009; L 391) | **Event** (session) |
| D2 Calibration | gain a0 × drift × day-1 deficit + offset b0 | a0 N(0.98, 0.04) / N(0.96, 0.05) / N(0.965, 0.03); b0 N(3, 3) / N(2, 3) / N(0, 2) | fitted to FDA accuracy by range and two-sensor PARD (`sensor_fit.py`) | **Event** |
| D3 Sensor-specific noise | AR(2) (1.30, −0.42), Student-t (df 30 / 4 / 4), scale √(q² + (1 − q²)(IG/130)²) | σ N(1.3, 0.8) / N(1.0, 0.8) / N(1.5, 0.5); q 0.55 / 0.6 / 0.5 | G7 σ and q from the FDA accuracy tables by range (K213919, L 393); G6 q from DEN170088 (L 393), σ from donors' measurement noise (L 362) | **Event** |
| D3b Common (interstitial) noise | AR(3), continuous across sessions | σ 2.2 / 2.5 / 3.0 | Biagi 2017 form; G7 σ fitted jointly to the FDA tables and the donors' 5-min steps (L 384, 393) | **Drawn** (one process per person) |
| D3c Transient biases | ±lnN(8 mg/dL, 0.4) (Libre 3 12), τ 10 min; low first 62% / 72% / 55% | 6.5 / 7.5 / 4 per day, session lnN(0.9) | each family's own donor quiet-window reversals (L 32, 390) | **Event** |
| D3d Noise wander, slow bias, early noise | noise level × exp(log-OU); slow bias (τ 3 h); day-1 extra noise | wander sd 0.45 / 0.7 / 0.7, τ 2 / 2 / 8 h; slow bias sd 5 / 3 / 5 | form Facchinetti 2011; wander fitted to the donors' 5-min step tails, clustering and dispersion where the FDA tables do not identify it (`sensor_eda.py`, L 384); Breton & Kovatchev 2008; G6 Pro day-1 MARD | **Event** |
| D4 Device smoothing | causal EMA | Libre 3 0.35 [J] | eda L33 | Cohort |
| D5 Compression lows | while asleep; depth lnN(35), 45 min | rate Gamma(2.37, 1/75.7) / day | donor detector (ice compression run) | **Drawn** |
| D6 Availability | warm-up, session length, early failure 5% [J], random gaps | gaps 4.11 / 2.10 / 1.50 per day, scaled to the donor's own (`gap_own`) | pilot donors (L 45, 107) | **Event** |
| D7 Reporting | 5-min grid, integer, 39 / 401 clamps | — | eda L3, L6 | Cohort |

The sensor is fitted only to sensor evidence (FDA tables, donors' measurement noise), never to CGM shape (L 299, 363).

---

## 7. Pump and infusion site (`device.py`)

LoopEval records what was commanded; the body receives what the device delivered. Loop computes insulin on board from
the commanded doses, so any insulin lost on the way (flow error, a failing or occluded site, a dislodged cannula,
lipohypertrophy) is still counted by Loop. This is phantom IOB: insulin Loop believes is acting but the body never got.
The simulator logs commanded, delivered and absorbed insulin for every dose, so phantom IOB is known exactly. Real donor
records carry only the commanded side.

| Component | Form | Settings | Evidence | Personal basis |
|---|---|---|---|---|
| E2 Flow error | device bias N(0, 1.5%) + AR(1) τ 45 min | 1-h sd Omnipod 11%, durable 4.5%, twiist 3% at 1 U/h | Freckmann 2019; Ziegler 2021 | **Drawn** (device) |
| E3 Bolus error | sd c/√U, floor 0.6% | Omnipod c 0.12, durable 0.03 | evidence/06 | **Event** |
| E4 Start-up transient | after each site change, decays 4 h | Omnipod N(+5%, 5%) | evidence/06 | **Event** |
| E5 / E5b Site life | absorption 0.9 → 1.15 by day 4; efficacy −2.5% / day after day 1; per-site speed lnN CV 27% | site change every N(3.0, 0.4) d; `site_clock` (reference): whole days at an evening hour N(19.5, 1.5) (L 523) | Swan 2009; Sampson Perrin 2015; Haidar 2013 | **Event** (site), Drawn interval |
| E6 Failing site | absorbed fraction → 0.3 (τ 4 h) | p 0.012 per site | Kanapka 2022 | **Event** |
| E7–E10 Occlusion, bubble, dislodgement | partial (0.4 / wear), full + alarm (0.003), bubble (0.2), dislodge (0.004) | splits [J] | evidence/06; Kanapka 2022 | **Event** |
| E11 Lipohypertrophy | half of LH people's sites at bioavailability 0.78, dose CV 0.5 | 26% adults, 42% children | Pickup 2014; Famulla 2016 | **Drawn** |

---

## 8. Behaviour: the person as a second controller (`behavior.py`)

Traits come from the donor wherever the ice pilot measured them; otherwise from literature priors.

| Component | Form | Settings | How set | Personal basis |
|---|---|---|---|---|
| F1 Meal schedule | 3 main meals on the donor's own window clock (median and SD per window), snacks on the donor's eating clock; breakfast skipped on the donor's own share of days (`skip_own`, median 0.18), its grams carried by the other meals; weekend shift [J] | — | donor meals tables; L 51, 182, 368 | **Donor** |
| F1b Meal sizes | carbs/day split by the donor's window shares, the labelled morning load converted to grams (`slot_true`); per-event log SD = the donor's pulse spread; day total AR(1) CV 0.22, ρ 0.29 | — | Tarasuk & Beaton 1992; Levitsky 2017; L 39, 231, 346 | **Donor** + Event |
| F2 Announcement | per-window entry chance so entered grams follow the donor's window shares (`entry_win`); meals vs snacks entries split as the donor does (`entry_split`) | entries/day from the donor's raw record | carbs.json; L 280, 341, 345 | **Donor** |
| F2b Carb count | entered = eaten × exp(bias + per-meal error + size error) | bias N(−0.10, 0.10); per-meal sd lnN(0.3, 0.3); Brazeau 2013 size regression | Brazeau 2013 (692 meals) | **Drawn** + Event |
| F3 Meal bolus and top-ups | bolus with entry, timing class, split second bolus, top-ups 20–60 min later if high | rates from the donor's raw boluses-with-entry and top-ups; timing from the donor's measured lead | raw record; L 42, 47, 64, 216 | **Donor** |
| F4 Corrections | hazard per awake minute above the donor's correction level, weighted by CGM trend; size from the donor's | rate from the donor's exposure-normalised corrections, iterated per person (`corr_p_mult`) | ice corrections; L 225, 237 | **Donor** |
| F5 Low defense | proactive snack on a projected low; rescue at the donor's threshold and size; re-check 15 min, re-treat 34%; 12% of rescues and proactive snacks entered in the app (sized on the donors' logged treatments, L 500) | onset N(60, 20) (fitted to the donors' lows, L 409); proactive lnN(12 g) | ice L34, L69; Savard 2016 | **Donor** (rescue) + Drawn |
| F6 Monitoring and sleep | glances lnN(6 / day); alerts 76 / 240, Dexcom Urgent Low Soon (projected 55 in 20 min); alarm wakes p N(0.72, 0.2); woken, the person may act proactively | bed / wake N(23 h / 7 h, 50 min) | Puhr 2020; Dexcom user guides; donors' night rescues and pre-emptive carbs (L 274, 442) | **Drawn** |
| F9 Grazing | unlogged small intake on the donor's unannounced-pulse clock, absorbed fast | lnN(2 / day, 1.0) × lnN(10 g, 0.4), a quarter kept (`graze_keep` 0.25) | rate set by the donors' unannounced labelled load (97.3 vs 94.7 g-eq / day) and g-eq per entered gram (1.18 vs 1.19); Piernas & Popkin 2010; L 78, 158, 230, 382 | Drawn rate, **Donor** clock |
| F10 Food dosed by hand | an unentered eating event bolused from the person's estimate ÷ CR | the donor's lone-bolus rate × its food share | pilot lone boluses; Groat 2017 | **Donor** |
| F12 Temporary Overrides | less-insulin with activity, lowered target before entries, raised target, reactive more-insulin on rising highs | the donor's rates, factor, target and duration per class | 19,732 donor windows; L 40 | **Donor** |
| F13 Settings edits | dated multiplicative edits to basal / ISF / CR | the donor's rate per setting; size lnN(3.6%, 1.06) [J] | donor therapy timelines; L 41 | **Donor** rate |
| B13 Entered absorption time | 0.5 / 3 / 5 h by the donor's own shares, split ≤ 20 g vs larger | — | donor carbs.json (67,499 entries); L 101 | **Donor** |
| F7 / F8 Exercise habits, site changes | §5, §7 | — | — | Drawn |

---

## 9. What is personal, at a glance

**From the donor (the twin's own):** TDD, settings and their eras, true ISF (data-fitted), insulin formulation, sensor
family, pump, dosing strategy share, controller RC mode (validation), basal-need shape, per-donor meal response (carb
sensitivity), meal clock and window shares, breakfast skipping, snack and entry rates per window, absorption-time
choices, bolus habits (with-entry rate, timing, splits, top-ups), corrections (level, rate, size), food dosed by hand,
rescue threshold and size, grazing clock, Temporary Override habits, settings-edit rates, suspend threshold.

**Drawn per person (population distributions):** body weight, basal share, glucose effectiveness, volumes, insulin PK
rates, κ, EGP level and share, counter-regulation, renal threshold, gastric-emptying speed (incl. delayed emptying),
fat-resistance ρ, posture, circadian class, dawn, cycle response, alcohol and stress traits, exercise and activity
traits, compression-low rate, lipohypertrophy, carb-count bias, sleep times, glances and alarm waking.

**Redrawn per event:** per-meal size, speed, fast share, composition, count error; per-dose absorption jitter; per-day SI;
illness and steroid episodes; per-sensor-session calibration, noise and transients; per-site absorption, failures and
occlusions.

**Cohort constants:** insulin action rate p2, slow late phase share, circadian emptying factors, meal-slot composition,
exercise sensitivity sizes, hyperglycaemic resistance, protein-to-glucose 0.3 g / g, the CSF calibration constant.

---

### The data-driven residual (`world._resid`, L 513–519)

The variability the evidenced core does not carry, as an exogenous glucose rate with no named source, sized per person
on the donor's own record. Form: `u(t) = (resid_m + resid_f·z_f(t) + resid_b·x_b(t) + resid_d·L_day(t)) / 60` mg/dL/min,
entering the glucose equation as `util_drop` does.

| Part | Form | Value | Set by | Basis |
|---|---|---|---|---|
| Level `resid_m` | constant, mg/dL/h | p10 / p50 / p90 −53 / 0 / +20 | rounds of `lvl_resid.py` on the donor's mean glucose (slope 0.6–1.0 mg/dL per mg/dL/h); held out on the odd / even blocks it predicts ρ 0.93 (L 519) | Donor |
| Fast `resid_f` | OU τ 20 min, standardised-lognormal skew 0.7 | median 28 mg/dL/h × `resid_mult`, **0.0 at rf2** (0.6 at ov0 and before, L 592); 0 for 21% | NNLS on the donor's quiet 15-min-vs-2-h ICE SD over the core twin's, through the bare process's transfer (L 514) | Donor |
| Block `resid_b`, day `resid_d` | OU τ 3 h; one level per day from 04:00 | 0 for most | as above | Donor |
| Meal glucose `csf_sd_mult` (person.py, a core scale) | each meal's glucose ×, grams held | p10 / 50 / 90 0.50 / 1.00 / 1.64 | rounds of `sd_fit.py` on the donor's glucose SD, alternating with the level; held out, CV ρ 0.63 (L 529) | Donor |

The level is what carries a donor's control level (L 448's far-from-meal load). The fast part was held at 0.6x
because at full size it adds too many dips (L 514), and it is **off at rf2**: it carried the donor's volatility
(twin–donor ρ 0.15 → 0.73) but not their outcomes, and judged on per-person fidelity and on the change response it was
costing both (L 592). The volatility rows (`bg_cv`, `sigma_disp`, `vol_cluster_60m`) are level without it.

## 10. Validation: the weighted match score (`validate.py`, `lifestats.py`, `score.py`)

> **THE REFERENCE CHANGED ON 2026-11-07 and is now `kd2`** (job 230, L 729): the renal clearance term at
> UVA/Padova's 0.0005/min instead of Hovorka's 0.003 (`rcl_mult` 0.16667), with the per-person level term
> refitted for it over two further rounds. Pete adopted it on evidence, accepting a worse cohort match.
> **Every number in this section is kd2's unless it says `rf2`**, and a number measured on one body never
> mixes with one measured on the other.

**How a run is scored.**
- **Reference:** 206 pilot donors, one 13-day block per donor against each twin's 14-day window (`real_pilot_blocks.csv`,
  `life_blocks.csv`; L 330).
- **Same code on both sides:** every row is computed by one function on a donor's block and on a twin's window. The
  glucose rows use eda's code on the CGM the sensor reported. The insulin rows read delivery by record rate (L 455). The
  meal rows use the ice labeller, and the activity rows use the HealthKit workouts against the twins' sessions.
- **Sensor split:** rows that depend on the instrument are split by sensor family (G6, G7, Libre 3; eda L33).
- **Gap per row** (`score.py`, L 492): the median difference in units of the donors' between-person spread (S = 10–90%
  width / 2.563), plus half the log ratio of the two spreads. A gap within 2 bootstrap SEs is draw noise. Below 0.25
  counts as close.
- **Tiers and weights** (L 492): rows are ranked by how directly a mismatch would change a candidate algorithm's TIR /
  t<54 delta.
  - **Tier 1, weight 3:** outcome and what Loop sees. Level, time in ranges, lows, insulin total, carb entries, the meal's
    3-h change, and the activity response.
  - **Tier 2, weight 2:** dynamics the controller reacts to. CV, 5-min rate spread, day-to-day and circadian
    structure, delivery shape, user boluses. Also **what moves glucose** (L 494): meal absorption shape, unlogged rises,
    fast falls, unexplained falls, workout frequency, duration, intensity and timing after meals.
  - **Tier 3, weight 1:** the sensor's fingerprint and the distribution's shape.

  The score is the weighted mean gap (lower is better). The tiers are a judgement. The test that would earn each weight
  is whether a candidate's delta moves on twins that differ in that row alone, and it has not been run yet.
- **The activity response** is pooled over bouts, because a window holds a handful. It is Pemberton 2025's design: ΔCGM
  over a bout's first 20 min, less matched windows of the same person (start ±15 mg/dL, ROC ±0.5 mg/dL/min, IOB
  ±0.5 U, no logged entry). The workout habit rows use only donors who record a workout in at least half their blocks,
  and their twins (11 donors). Most donors with any workout record one rarely, so for them the count measures a
  recording habit (L 496).
- **The KS count** ("matched of 51", KS p > 0.05) is still written to `compare_pilot.csv` / `compare_life.csv`. Its
  cut depends on the sample size, so the weighted score ranks runs.
- **THREE draws of people:** seed0 1000, 5000 and 9000 — read the mean (L 567). The draw moves the score by about 0.04
  and tier 1 by about 0.07, so a change is adopted when it holds across them (L 444, 492). **Draw 1 is this lineage's
  own development draw and scores anomalously well on it** (ad3: 0.321 against 0.425 / 0.410, which agree with each
  other), so a candidate that gives up draw-1 fit looks worse than it is; where the three disagree, discount 1000.
- **Running it:** cohort, then `python -m loopeval_analysis.patient_sim.meal_response <run>` (the labeller), then
  `python -m loopeval_analysis.patient_sim.lifestats sim <run>`, then `python -m loopeval_analysis.patient_sim.score
  <run> [<run> ...] --detail`. Scores from before L 494's rows do not compare with later ones.

**Status at the reference kd2** (2026-11-07; runs/2026-10-31-additive-gesplit, templates
`templates_pilot_resid_kd2.csv`, `--set rcl_mult=0.16667,resid_mult=0.0`, binary pinned at
runs/2026-11-07-additive-renal/loop-eval-renal; L 729):

| | Tier 1 | Tier 2 | Tier 3 | Score | Close |
|---|---|---|---|---|---|
| draw 1 (1000) | 0.150 | 0.439 | 0.523 | **0.340** | 23 of 51 |
| draw 2 (5000) | 0.206 | 0.476 | 0.484 | **0.382** | 20 of 54 |
| draw 3 (9000) | 0.140 | 0.531 | 0.561 | **0.396** | 24 of 54 |
| **mean** | **0.165** | **0.482** | **0.523** | **0.373** | |

**What the adoption cost, measured three ways.** Against rf2 on the same three draws (0.328 / 0.366 / 0.404, mean
**0.366**) the score is **0.007 worse**; against the same cut UNREFITTED (`rn1`, 0.349 / 0.373 / 0.416, mean 0.379)
the level refit gave back **half** of the 0.013 it cost in job 221. **Tier 1 is BETTER** — 0.174 → **0.165**, carried
by the two activity-response rows (gap 0.227 → 0.155 and 0.162 → 0.095) and `meal_d3h` (31.7 → 33.3 against the
donors' 38.0). **The guard holds and converges:** t<54 0.168 → **0.203** against the donors' **0.190**, lows/day
1.04 → 1.07 against 1.00, t<70 1.80 → 1.92 against 1.60. **The cost is dispersion**, as registered: `bg_cv` 34.90
→ **37.28** against the donors' 34.65, which is L 727's pre-registered post-refit prediction of **37.28** to two
decimals. TIR 70.9 → 70.1 (the unrefit arm was 69.2, so the refit recovered half of that too), TDD 42.39 → 42.86
against 38.70 — inside the 1.51 U/day draw sd — and tier 3 0.477 → 0.523, most of it small-n Libre 3 cells moving
in both directions.

**The level is level in size and OPPOSITE in sign.** The refit converged (per-person |gap| p50 4.1 → 1.9 → **1.8**
mg/dL over the three rounds, twin–donor rho 0.97 → 0.98 → **0.99**, so a fourth round would not pay), but the
cohort median `bg_mean` now sits **+1.4 above** the donors (153.3 against 151.9) where rf2 sat 1.5 below (150.4) —
mean gap 0.077 → 0.088. Read a level-sensitive result against this reference knowing its sign flipped, and note
that `resid_m`'s negative tail deepened with the refit (p10 −40.7 → −43.8), which is L 639's tail-widening and part
of why `bg_cv` rose further than the mean arithmetic alone implies.

**Previous reference rf2** (2026-11-01; runs/2026-10-31-additive-gesplit, templates
`templates_pilot_resid_rf1.csv` with `--set resid_mult=0.0`, L 592):

| | Tier 1 | Tier 2 | Tier 3 | Score | Close |
|---|---|---|---|---|---|
| draw 1 (1000) | 0.135 | 0.439 | 0.464 | **0.328** | 27 of 51 |
| draw 2 (5000) | 0.209 | 0.452 | 0.442 | **0.366** | 24 of 54 |
| draw 3 (9000) | 0.178 | 0.526 | 0.526 | **0.404** | 22 of 54 |
| draw 4 (13000) | 0.289 | 0.474 | 0.444 | **0.402** | 15 of 51 |
| draw 5 (17000) | 0.156 | 0.498 | 0.455 | **0.374** | 25 of 54 |

Scored on the **corrected** donor meal labels (L 695, 2026-11-04): `lifestats.py` reads ice's regenerated
`ice_v32/meals_fit/`, the definition the twin side already used. The previous pairs — 0.332 / 0.371 / 0.406 /
0.409 / 0.380, mean 0.380 against the corrected mean **0.375** — were measured against the stale
pre-`fit_shapes` targets below and are not comparable to anything scored after this date. Only tier 2 moves;
tiers 1 and 3 are untouched, as the affected rows are tier 2.

rf2 is ov0 with the residual's dynamic part off, keeping only its per-person level. **Read its standing on three
instruments, in increasing order of power** (L 609, 610):

| instrument | rf2 against its predecessor |
|---|---|
| cohort weighted score | 0.370 against ov0's 0.372 — **level**, and the weakest instrument: the trait-draw sd is 2.19 on TIR, so 20 draws are needed to resolve a 1-point effect |
| **paired per-person deviation** (`twin.csv`, sum of \|median twin − its own donor\| over TIR, bg_mean, t70, t54, TDD) | **2.28 against ov0's 5.36 — a 57% cut**, carried by TIR (−2.03 → −0.51) and the level (+1.66 → +0.20) |
| change response, e pool (580 events) | better on **all four** ratios and **all three** rho: mean 1.33 against 1.60, TIR 1.28 against 1.37, **t70 1.15 against 1.43**, rho 0.33 / 0.16 / 0.17 against 0.26 / 0.13 / 0.15 |

Against the reference of three days earlier (sd3, 2026-10-28), scored with the same code on matched draws: score
0.370 → 0.332 and 0.454 → 0.371, with **tier 1 roughly halved** (0.243 → 0.135 and 0.401 → 0.209).

**Quote change-response ratios with their pool** (L 614): the pilot pool's 108 events give rf2 t70 2.17 against ov0's
3.51, the e pool's 580 give 1.15 against 1.43 — the ordering is the same, the levels are not comparable, and the x
pool is poorly conditioned for change questions (its field t70 response is −0.57, the unexpected sign). Pooled by
Fisher z over the 643 well-conditioned events, rf2 leads all three correlations at 0.5–1.2 SE: **consistent, not
established** (L 616). Costs: TDD, and a draw-2 level drift the refit does not fully remove (L 592).

**Previous reference ov0** (2026-11-01, L 586):

| | Tier 1 | Tier 2 | Tier 3 | Score | Close |
|---|---|---|---|---|---|
| draw 1 (1000) | 0.178 | 0.417 | 0.455 | **0.332** | 27 of 51 |
| draw 2 (5000) | 0.218 | 0.497 | 0.438 | **0.394** | 22 of 54 |
| draw 3 (9000) | 0.197 | 0.505 | 0.442 | **0.391** | 26 of 54 |

ov0 is ad3 with each override class's duration fitted over the windows the model can produce — a donor record under
5 min is a cancellation and `_override` clips at 15 min, so including them understated every window the twins ran
(`ov_less_h` 1.42 → 1.88 h; realized length 72 → 83 min against the donors' comparable 79). Mean score **0.372
against ad3's 0.385**, better on both fresh draws and on tier 2, worse only on draw 1 — ad3's own development draw.
The gain is where the mechanism predicts: more time at reduced needs, so Loop commands less (bg_mean gap 0.263 →
0.119, TDD 0.262 → 0.177 on draw 2). On the natural experiments it is level with ad3 inside the sampling error
(mean-response ratio 2.32 vs 2.25, t70 3.61 vs 3.38, t54 **4.64 vs 6.22**; the rho differences at n = 63 sit inside
their CIs). The reversal is exact on true BG (0.00e+00), which is the identity instrument — `trace.json` md5 differs
between identical runs on key order alone (L 586).

**Previous reference ad3** (2026-11-01, L 568):

| | Tier 1 | Tier 2 | Tier 3 | Score | Close |
|---|---|---|---|---|---|
| draw 1 (1000) | 0.108 | 0.444 | 0.462 | **0.321** | 26 of 51 |
| draw 2 (5000) | 0.291 | 0.505 | 0.453 | **0.425** | 17 of 54 |
| draw 3 (9000) | 0.161 | 0.555 | 0.485 | **0.410** | 23 of 54 |

ad3 is sd3 plus, in order: C4's surge threshold keyed to 8 absolute METs with session intensity capped by length and
METmax made consistent (L 554, 556, 564, 566); A12b's post-meal window at its own target, `ppr_a` 0.6 (L 558); and the
residual's fast and block parts weighted to waking hours, `resid_diurnal` 0.9 (L 568). On the natural experiments it
takes the tight − rest TIR and mean contrasts (−1.63, +0.93 against the field's −7.18, +1.65) with t70 +0.74
[+0.12, +1.39] (L 568). Previous reference sd3 reads 0.370 / 0.454 / 0.420 (L 580), so the gain is 0.049 / 0.029 /
**0.010** — it shrinks from the development draw to the fresh one, and the out-of-sample figure is ~0.010–0.029 in
score with 0.075–0.135 in tier 1. Decomposed (L 580): the soundness adoptions cost 0.010 of score on the fresh draw
while cutting tier 1 from 0.236 to 0.154; the distributional one pays 0.020 and leaves tier 1 flat.

**Configurations, each best at something — pick by the question** (all one flag plus a template from the reference).
**The score means are NOT all one vintage:** kd2's 0.373 and rf2's 0.366 are three-draw means on the corrected donor
meal labels (L 695), the rest are the figures their own lessons recorded before that correction, so compare within a
row's own lesson and not down the column.

| | score mean | best at | L |
|---|---|---|---|
| **kd2** (reference) | **0.373** | soundness: renal clearance on the value three independent lines prefer, with tier 1 and the activity response better than rf2's | 727, 729 |
| rf2 | **0.366** | the mean score, `bg_cv` (34.9 against the donors' 34.65), paired per-person fidelity (2.28 against ov0's 5.36) and the change response — t70 **1.15** on the e pool, 2.17 on the pilot pool (quote the pool, L 614) | 592, 610, 612 |
| ov0 | 0.372 | the mean score, tier 2, and t54 change response (ratio 4.64 vs ad3's 6.22) | 586 |
| ad3 | 0.385 | TDD, and the tight − rest control-level contrasts | 568 |
| `si_norm` 1.0 + level refit | **0.372** | the mean score, and the LEAST DAMPED change response (t70 ratio 2.09 vs 3.32) | 577 |
| + life modulators on | 0.386 | the glucose LEVEL (bg_mean gap 0.015 / 0.094 / 0.019, essentially exact) | 582 |
| exercise-faithful (`ex_abs`, `ex_headroom` 1.5, `ex_surge_width` 0.75) | — | C4's by-METs table (≥ 8 MET band +0.9 vs +1.2) | 566 |

`si_norm` 1.0 is **resolved OFF** (L 613): its TDD rationale fell at L 597 and its change-response rationale fell on
the e pool's 580 events, where it is more damped on every outcome row.

**Open at this reference:** `bg_cv` 37.3 / 37.0 / 37.5 against the donors' 34.65 — **new, and the price of the
renal adoption**, with Pete's registered hypothesis that it "might be explained by other factors" (L 678's
un-cancelled pair: the twins' slow disturbance is 1.15–1.17× the donors' while the restoring pull is ~1.8× too
strong, two errors that used to cancel here); the shallow-low recovery (+20 against the donors' +26 mg/dL over 30
min after a 60–70 nadir, mechanism unevidenced — L 559–563); the 6–8 MET band (−14 against −21.5, reachable only in
the exercise-faithful configuration at a score cost — L 565, 566); `entry_fast_fall` (4.1–5.9 against 14.3, which is
one defect with the potency gap and not an independent target — L 703); and TIR 71.0 / 71.0 / 68.1 against 71.9.

**Running it** (the reference, nr3): `--templates templates_pilot_resid_nr2.csv`; `--enable rc_own,night_pro,uls,resid,site_clock,gb_own`; `--disable stress,illness,menstrual,steroid,act_frag`; `--set ex_sat=0.1,p_log_pro=0.12,p_log_rescue=0.12,` `graze_keep=0.0,flow_sd=0.0,rcl_mult=0.16667,egp_share=0.62,unl_mult=1.05,pro_onset_add=-15,si_norm=1.0`,
with `--bin` pointing at an immutable copy of the binary (L 728). `day` is NOT disabled — it runs its code
default, ON. The template file lives outside the repo, beside the others: it is the pilot templates with every
`resid_*` column REMOVED and `gb_own` filled by `templates.add_gb_own` (L 798, 799). **`fit_resid.py`,
`lvl_resid.py`, `cv_resid.py` and `egp_fit.py` no longer exist** — they were deleted with the residual layer
on 2026-12-03 — and the `resid_tools/` scripts that remain (`ice_var.py`, `heldout.py`, …) are diagnostics,
not part of building the reference.

The workout duration, METs and after-meal rows have too few twins on draw 1 (4 of 112 have a consistently recording
donor), so they carry a dash there; on draw 2 they score (43.7 vs 35.4 min, 6.2 vs 5.6 METs, 0.33 vs 0.50).

| Tier | Statistic | What it measures | Donors p50 | Twins draw 1 / 2 | Gap draw 1 / 2 |
|---|---|---|---|---|---|
| 1 | `act_net20` | activity response: 20-min ΔCGM of a bout less matched windows (mg/dL), pooled over bouts | -5.71 | -8.78 / -6.30 | 0.35 / 0.07 |
| 1 | `act_net20_hi` | the same, bouts from > 150 mg/dL with IOB ≥ 2 U | -12.6 | -12.8 / -10.2 | 0.02 / 0.25 |
| 1 | `bg_mean` | mean glucose (mg/dL) | 151.9 | 153.6 / 151.5 | 0.09 / 0.04 |
| 1 | `carb_entries_per_day` | carb entries per day | 2.96 | 3.25 / 3.75 | 0.16 / 0.42 |
| 1 | `lows_per_day` | crossings below 70 per day | 1.00 | 1.00 / 1.21 | 0.05 / 0.33 |
| 1 | `meal_d3h` | bolused isolated meal: glucose change at 3 h (mg/dL) | 38.0 | 33.0 / 30.0 | 0.27 / 0.43 |
| 1 | `min_below70` | minutes per low | 20.0 | 20.0 / 20.0 | 0.13 / 0.02 |
| 1 | `p_reach54` | share of lows that reach 54 | 0.212 | 0.192 / 0.167 | 0.14 / 0.29 |
| 1 | `t180` | time > 180 (%) | 25.9 | 25.8 / 25.2 | 0.01 / 0.05 |
| 1 | `t54` | time < 54 (%) | 0.19 | 0.219 / 0.24 | 0.15 / 0.13 |
| 1 | `t70` | time < 70 (%) | 1.60 | 2.08 / 2.03 | 0.23 / 0.31 |
| 1 | `tdd` | total daily dose (U) | 38.7 | 42.8 / 43.3 | 0.27 / 0.27 |
| 1 | `tir` | time 70–180 (%) | 71.9 | 71.0 / 71.0 | 0.08 / 0.06 |
| 2 | `ac1` | day-to-day autocorrelation of TDD | 0.091 | -0.031 / -0.017 | 0.45 / 0.35 |
| 2 | `between_day_frac` | share of glucose variance between days | 0.105 | 0.117 / 0.122 | 0.46 / 0.47 |
| 2 | `bg_cv` | coefficient of variation (%) | 34.6 | 37.3 / 37.0 | 0.51 / 0.47 |
| 2 | `bg_skew` | skew of the glucose distribution | 0.873 | 0.936 / 0.909 | 0.23 / 0.18 |
| 2 | `circadian_amp` | 24-h amplitude, per person | 0.128 | 0.157 / 0.153 | 0.59 / 0.44 |
| 2 | `conc1` | share of insulin in the busiest 1% of bins (%) | 28.0 | 28.0 / 29.8 | 0.09 / 0.26 |
| 2 | `day_night` | day / night insulin per hour | 2.00 | 1.83 / 1.89 | 0.31 / 0.22 |
| 2 | `entry_fast_fall` | carb entries followed within 2 h by a fast fall (%) | 14.3 | 5.88 / 4.17 | 1.06 / 1.14 |
| 2 | `fast_fall_share` Dexcom G6 | falling 15-min windows faster than 2.5 mg/dL/min (%) | 2.41 | 1.67 / 1.41 | 0.68 / 0.91 |
| 2 | `fast_fall_share` Dexcom G7 | falling 15-min windows faster than 2.5 mg/dL/min (%) | 2.80 | 1.13 / 1.42 | 1.11 / 0.87 |
| 2 | `fast_fall_share` Libre 3 | falling 15-min windows faster than 2.5 mg/dL/min (%) | 2.63 | 1.56 / 2.29 | 0.47 / 0.80 |
| 2 | `ice_dip_day` | unexplained falls per day (ICE 70 mg/dL/h below the window median, ≥ 20 min) | 0.692 | 1.08 / 1.42 | 0.63 / 1.29 |
| 2 | `ice_dip_day_share` | share of unexplained falls between 08 and 22 h | 0.66 | 0.429 / 0.478 | 1.15 / 0.94 |
| 2 | `manual_u_day` | hand-dosed units per day | 12.2 | 12.9 / 14.3 | 0.17 / 0.29 |
| 2 | `med_nonzero` | typical nonzero 5-min delivery (U) | 0.085 | 0.096 / 0.096 | 0.32 / 0.27 |
| 2 | `night_cv` | night-to-night CV of night insulin (%) | 35.4 | 31.2 / 34.2 | 0.32 / 0.12 |
| 2 | `p99` | 99th percentile of 5-min delivery (U) | 1.83 | 1.85 / 2.00 | 0.05 / 0.18 |
| 2 | `pulse_dur_h` | meal pulse: duration (h) | 1.59 | 1.86 / 1.86 | 0.79 / 0.77 |
| 2 | `pulse_peak_h` | meal pulse: time to peak appearance (h) | 0.622 | 0.622 / 0.622 | 0.07 / 0.07 |
| 2 | `pulse_peak_per_g` | meal pulse: peak g-eq/h per g | 1.20 | 1.06 / 1.06 | 0.88 / 0.91 |
| 2 | `sigma_disp` | dispersion of volatility across days | 3.57 | 3.13 / 3.00 | 0.94 / 1.16 |
| 2 | `tdd_cv` | day-to-day CV of TDD (%) | 15.9 | 16.3 / 15.8 | 0.18 / 0.10 |
| 2 | `unann_pulses_day` | unannounced meal pulses per day (ice labeller) | 3.62 | 3.75 / 3.67 | 0.19 / 0.13 |
| 2 | `unl_rise_rate` | unlogged rise: climb rate (mg/dL/h) | 54.9 | 50.3 / 52.3 | 0.32 / 0.23 |
| 2 | `unl_rises_day` | unlogged CGM rises ≥ 40 mg/dL per day | 1.61 | 1.79 / 1.62 | 0.35 / 0.19 |
| 2 | `user_boluses_per_day` | user boluses per day | 4.58 | 4.83 / 5.33 | 0.13 / 0.33 |
| 2 | `v_sd` Dexcom G6 | SD of the 5-min CGM change | 6.37 | 6.16 / 6.24 | 0.30 / 0.21 |
| 2 | `v_sd` Dexcom G7 | SD of the 5-min CGM change | 7.19 | 6.39 / 6.34 | 0.74 / 0.75 |
| 2 | `v_sd` Libre 3 | SD of the 5-min CGM change | 5.72 | 5.08 / 6.55 | 0.53 / 1.53 |
| 2 | `vol_cluster_60m` | volatility clustering at 60 min | 0.122 | 0.118 / 0.115 | 0.15 / 0.18 |
| 2 | `workout_after_meal` | share of workouts starting within 2 h of a meal | 0.5 | — / 0.333 | — / 0.85 |
| 2 | `workout_dur` | workout duration (min, consistent recorders and their twins) | 35.4 | — / 43.7 | — / 0.56 |
| 2 | `workout_mets` | workout intensity (METs, consistent recorders and their twins) | 5.55 | — / 6.20 | — / 0.34 |
| 2 | `workouts_week` | workouts per week (consistent recorders and their twins) | 1.61 | 1.75 / 2.33 | 0.13 / 0.57 |
| 2 | `zero_frac` | share of 5-min bins with no insulin (%) | 32.5 | 31.3 / 33.5 | 0.17 / 0.18 |
| 3 | `acf_min` Dexcom G6 | minimum of the step autocorrelation | -0.11 | -0.093 / -0.12 | 0.42 / 0.23 |
| 3 | `acf_min` Dexcom G7 | minimum of the step autocorrelation | -0.11 | -0.125 / -0.117 | 0.31 / 0.21 |
| 3 | `acf_min` Libre 3 | minimum of the step autocorrelation | -0.143 | -0.29 / -0.157 | 1.99 / 0.23 |
| 3 | `acf_zero_min` | minutes until the step autocorrelation first crosses zero | 40.0 | 65.0 / 60.0 | 2.00 / 1.64 |
| 3 | `boxcox_lambda` | distribution shape (0 = log-normal) | 0 | -0.05 / -0.075 | 0.34 / 0.34 |
| 3 | `hurst_long` | long-range persistence | 0.253 | 0.285 / 0.302 | 0.32 / 0.41 |
| 3 | `hurst_short` Dexcom G6 | short-range persistence | 0.746 | 0.767 / 0.768 | 0.45 / 0.50 |
| 3 | `hurst_short` Dexcom G7 | short-range persistence | 0.735 | 0.766 / 0.763 | 0.55 / 0.55 |
| 3 | `hurst_short` Libre 3 | short-range persistence | 0.8 | 0.814 / 0.808 | 1.17 / 0.72 |
| 3 | `sd_over_mad` Dexcom G6 | tail weight of 5-min changes | 1.44 | 1.43 / 1.41 | 0.27 / 0.58 |
| 3 | `sd_over_mad` Dexcom G7 | tail weight of 5-min changes | 1.41 | 1.39 / 1.38 | 0.66 / 0.83 |
| 3 | `sd_over_mad` Libre 3 | tail weight of 5-min changes | 1.38 | 1.37 / 1.42 | 0.38 / 1.33 |
| 3 | `sigma_meas` Dexcom G6 | measurement noise | 1.24 | 1.24 / 1.37 | 0.11 / 0.23 |
| 3 | `sigma_meas` Dexcom G7 | measurement noise | 1.36 | 1.30 / 1.19 | 0.12 / 0.29 |
| 3 | `sigma_meas` Libre 3 | measurement noise | 1.27 | 1.26 / 0.931 | 0.21 / 0.69 |
| 3 | `v_kurtosis` Dexcom G6 | kurtosis of 5-min changes | 3.30 | 3.64 / 3.37 | 0.29 / 0.07 |
| 3 | `v_kurtosis` Dexcom G7 | kurtosis of 5-min changes | 2.51 | 2.98 / 2.74 | 0.60 / 0.34 |
| 3 | `v_kurtosis` Libre 3 | kurtosis of 5-min changes | 2.35 | 2.57 / 3.65 | 0.48 / 1.69 |
| 3 | `v_skew` Dexcom G6 | rises vs falls asymmetry | 0.257 | 0.401 / 0.309 | 0.62 / 0.24 |
| 3 | `v_skew` Dexcom G7 | rises vs falls asymmetry | 0.331 | 0.375 / 0.332 | 0.20 / 0.06 |
| 3 | `v_skew` Libre 3 | rises vs falls asymmetry | 0.086 | 0.419 / 0.686 | 1.52 / 3.06 |
| 3 | `wear` | sensor coverage | 0.974 | 0.976 / 0.972 | 0.09 / 0.10 |

Every twin value above is **kd2's own** (draws 1 and 2, seed0 1000 / 5000), read from job 230's `score --detail`
output; a dash is a row with too few twins on that draw. **Three pulse rows are scored like for like** (L 695,
2026-11-04): `lifestats.py` reads ice's regenerated `ice_v32/meals_fit/` instead of the pre-`fit_shapes`
`ice_v32/meals/`, so donor and twin pulses carry the same definition — per-person median then cross-person,
non-rescue. What that correction revealed:

| row | donor value as SCORED BEFORE | donor value NOW | what it was |
|---|---|---|---|
| `pulse_peak_h` | 0.750 | **0.622** | a **phantom** — exact all along; the 1.04 gap was entirely the stale definition |
| `pulse_dur_h` | 1.917 | **1.588** | **real, +19%, and scored with the wrong SIGN** (0.105 before, 0.907 now) |
| `pulse_peak_per_g` | 1.176 | 1.195 | ~13% low; barely affected, so always real |

A wrongly-signed target mis-RANKS every candidate that moves the row, not just the level: on the stale 1.917,
rf2's 1.885 looked near-exact and `act_k`'s shorter 1.823 scored further away, while on the true 1.588 the
ordering reverses (L 695). The scored `pulse_peak_h` median is pinned to one `FIT_MODES` grid cell, which is
why no arm ever moved it. The labeller itself reads ~16% early and ~10% short against twin ground truth on
isolated pulses (L 626), so none of these numbers is the body's — they are fair labelled-to-labelled only, and
**the body is never calibrated to a labelled target** (L 628), which applies to crediting an arm on one as much
as to fitting.

**Where the gaps are** (gap ≥ 0.5 on both draws, or tier 1 ≥ 0.4). **On kd2 no tier-1 row reaches 0.4** — the
largest is `tdd` at 0.27 — and the new entry is dispersion:
- **`bg_cv` 37.3 / 37.0 against the donors' 34.65** (gap 0.51 / 0.47, and 0.65 on draw 3): the price of the renal
  adoption, where rf2 was exact. L 678's identity says spread and the response to a settings change are two readings
  of one number, so this is not independently tunable; L 729 carries Pete's hypothesis for it.
- **Activity response:** the twins' sessions fall less in their first 20 min, most of all from high glucose and IOB.
  Sessions with no eating fall like the donors' workouts; 60% of the twins' sessions have eating from 30 min before to the
  end, mostly the unlogged pre-exercise carbs (RAPPID's 36% of sessions). Session timing, the C4 threshold and deferring
  eating out of sessions do not move it beyond the draw scatter (L 497). IOB is the ice extractor's total insulin on board
  on both sides.
- **Meals:**
  - Entries ending in a fast fall: 5.9 / 4.2 vs 14.3%. **Not an independent target** — the row magnifies a 26–28%
    error in the underlying fall rate into a 2.5–2.9× share deficit, and it closes if and only if the potency gap
    closes (L 703).
  - Labelled pulses last longer and peak lower: 1.86 vs 1.588 h, 1.06 vs 1.195 g-eq/h per g. Time to peak is EXACT
    (0.622 both sides) — the old "0.75 h" target was the stale definition (L 695).
  - Unlogged rises climb slower: 50–52 vs 54.9 mg/dL/h (L 494).
- **Fast falls:** the twins have two thirds of the donors' (0.97 vs 1.47 / day), all of the gap at 12–24 h and at short
  scales (15–30 min); their true glucose almost never falls faster than 2.5 mg/dL/min. No single body component restores
  it (L 498).
- **Unexplained falls:**
  - The twins have about twice the donors' rate, all of the surplus at 00–12 h, peaking 04–08 h. That is the dawn /
    night-lows limit (L 438, 495). The afternoon and evening match.
  - About a third of the twins' night dips are sensor-made, mostly the co-located AR(3) error (D3b). Quiet-night CGM
    wander still matches the donors'.
- **Level, on draw 2:** donors who keep tight control get twins that run high on more insulin (L 445–456).
- **G7 short-scale motion and the ACF zero crossing:** the twins' 5-min moves are a little smaller and turn later
  (60–65 vs 40 min). This whole direction is CLOSED — read L 713 before spending an arm on it.
- **Day-to-day structure:** `sigma_disp`, `between_day_frac`, `ac1` (L 372, 376, 457).
- **Delivery shape:** `med_nonzero` (larger nonzero deliveries) and `day_night` (1.7–1.9 vs 2.0).

**Component targets** (`review.py`) check each component against the donors with the same code: low nadirs and depths,
meal drops and the 3-h change, behaviour rates. The measure scripts sit beside each run.

## 11. Switches (`cohort.py`)

`--enable a,b` / `--disable a,b` / `--set k=v`. On by default (`--disable` to ablate): `isf_total`, `egp_sat`,
`prof_deliv`, `suspend_own`, `csf_geq`, `ge_var`, `ge_circ`, `fat`, `slot_true`, `entry_split`, `entry_win`,
`skip_own`, `missed_own`, `macro_own`, `fat_rel`, `ppr_rel`, `night_pro`, `uls`, `posture`, `act_frag`, `lipohypertrophy`, `outages`, `overrides`, `edits`, `counterreg`, `glucotox`.
Off by default (`--enable`): `rc_own` (on in every validation run), `night_own`, `circ_own`, `intake_own`,
`prof_np`, scenarios. `csf_lvl` defaults to 1.05 (L 401). Numeric: `ins_p2`, `pro_glc`, `meal_slow`, `ge_am` / `ge_pm`, `cr_mult`, `sg_mult`,
`kappa_mult`, `csf_lvl`, `ex_sat` (C2 saturation, default 0.1; 0 = linear), `ex_alpha`, `ex_up_mult`, `ex_surge_thr` (C4 threshold in %reserve, default 0.9, used only when `ex_surge_mets`=0), `ex_surge_mets` (C4 threshold in absolute METs, default 8.0; L 556), `ex_cap_fit` (session intensity capped by length + METmax made consistent, default ON; L 554), `sensor_act_k` (activity-dependent CGM noise, off), `sleep_own` (donor-own sleep window, off), sensor fit
parameters (`sensor_*`).

## 12. Open items

**Status (Pete 2026-10-20): usable with LoopEval.** The items below are documented limits, not blockers.

1. **Twins of tight-control donors run high, and twins need 5–8% more insulin than their donors** (L 445–456).
2. **Night lows build toward dawn:** 31% of lows fall at night, against the donors' 22%. Night treatment and
   post-exercise nights now match (L 438–443, 458).
3. **Meals:** the 3-h meal change is +13 to +18 against +21 (L 429–436).
4. **Reversal time and G7 short-scale motion** (§ 10).
5. **Day-to-day structure:** `sigma_disp`, `ac1` (§ 10).
6. **What moves glucose** (§ 10, L 494–497): the activity response at high IOB, entries ending in a fast fall (7 vs
   14%), slower unlogged rises, flatter meal pulses, and twice the donors' unexplained falls at 00–12 h.

## Key references

Full lists in `evidence/01 §8`, `02`, `03 §5`, `04`, `06`, `07`, `09`, `10`.

- Bergman RN et al. Am J Physiol 1979;236:E667 · Hovorka R et al. Physiol Meas 2004;25:905 · Dalla Man C et al. IEEE TBME
  2007;54:1740 · Visentin R et al. DTT 2015;17:1 · Romeres D et al. 2025 (meal EGP) · Best JD et al. 1981 (κ)
- Heise T et al. Clin Pharmacokinet 2017;56:551 · Hildebrandt P 1985 (posture) · Famulla S et al. Diabetes Care
  2016;39:1486 · Swan KL et al. 2009 (site life) · Kanapka LG et al. 2022 (site failures)
- Smart CE et al. Diabetes Care 2013;36:3897 · Wolpert HA et al. Diabetes Care 2013;36:810 · Elleri D et al.
  Diabetologia 2013;56:1108 · Paterson MA et al. Diabet Med 2017 · Laxminarayan S et al. DTT 2015 · Vetrani C et al.
  Diabetologia 2022 · Goo RH et al. 1987 (circadian emptying) · Samsom M et al. 2003 · Brazeau AS et al. 2013
- Romeres D et al. 2021 · McMahon SK et al. 2007 · Riddell MC et al. (T1DEXI) Diabetes Care 2023;46:704 · Marliss &
  Vranic 2002
- Mehta NN et al. Diabetes 2010;59:172 · Bevier WC et al. 2008 · Ostrovski I et al. Can J Diabetes 2020;44:157
- Vettoretti M et al. Sensors 2019;19:5320 · Biagi L et al. 2017 · Facchinetti A et al. 2011, 2014 · Breton M,
  Kovatchev B. JDST 2008;2:853 · FDA DEN170088 (G6), K213919 (G7), K212132 (Libre 3)
