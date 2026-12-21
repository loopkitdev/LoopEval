# LoopEval Closed-Loop Simulator — Technical Guide

> A technical primer on how the simulator works — data, the counterfactual physiology, the
> closed loop, the sensitivity-fidelity model, disruption handling, and how candidate
> algorithm changes (Loop *and* OpenAPS) are scored. **Living document** — kept current as the
> evaluator evolves.

*Last reviewed 2026-10-08 (defaults and flag behavior re-verified against the source). Renders on
GitHub: flowcharts are Mermaid, callouts are GitHub alerts, figures are the PNGs in this folder.*

## Contents

1. [What this is & why](#1-what-this-is-and-why-it-exists)
2. [Architecture at a glance](#2-architecture-at-a-glance)
3. [Data pipeline & cache](#3-data-pipeline--cache)
4. [The substrate](#4-the-substrate--what-the-sim-actually-runs-on)
5. [The insulin model (PD)](#5-the-insulin-model-pharmacodynamics)
6. [The physiological counterfactual](#6-the-physiological-counterfactual)
7. [The closed loop, step by step](#7-the-closed-loop-step-by-step)
8. [Counter-regulation floor](#8-counter-regulation-floor-a-rescue-carb-proxy)
9. [Sensitivity-inference (fidelity)](#9-sensitivity-inference-the-fidelity-model)
10. [EGP separation & decoupling](#10-egp-separation--the-controllerphysiology-decoupling)
11. [Disruption handling](#11-disruption-handling-pump-outages--cgm-gaps)
12. [Candidate levers](#12-candidate-levers-the-algorithm-changes-you-can-test)
13. [A worked counterfactual](#13-a-worked-counterfactual)
14. [Metrics & scoring](#14-metrics--scoring)
15. [The analysis layer](#15-the-analysis-layer--what-you-do-with-the-sim)
    - [15.1 Episodic (event-windowed) eval](#151-episodic-event-windowed-evaluation)
16. [Principles & traps](#16-methodological-principles--traps)
17. [Validation](#17-validation)
18. [Parameter reference](#18-parameter-reference)

---

## 1. What this is, and why it exists

If you have worked with a virtual-patient simulator — UVA/Padova, Hovorka, Cambridge, or a
home-grown compartment model — you know the shape of the bargain. You get a physiology you can
interrogate: repeatable, fully observable, safe to push into states no ethics board would approve,
and able to answer counterfactuals a trial never can. You pay for it by having to *specify* that
physiology. Parameters come from a fitted cohort; meals, exercise, sensor error and pump faults
come from scenario generators. The result is only as representative as those choices, and the
usual failure is not that the model is wrong in the small, but that the virtual cohort is tidier
than the people it stands in for.

**LoopEval makes the opposite trade.** It writes down exactly one physiological model — insulin
pharmacodynamics ([§5](#5-the-insulin-model-pharmacodynamics)) — and declines to model anything
else. It takes a real recording of CGM and insulin delivery, subtracts the glucose effect of the
insulin that was actually given, and keeps the remainder: everything that moved glucose and was
*not* the modelled insulin. That remainder is the patient. Then it runs a candidate controller
forward over the same remainder and adds *its* insulin back in.

Carb absorption, endogenous glucose production, exercise, stress, illness, dawn phenomenon and
sensor behaviour are never given equations or parameters. They are not modelled at all — they are
*observed*, once, and replayed. The insulin model earns its place because it is the one term that
has to be re-evaluated under a dose the person never received.

![the counterfactual premise](premise.png)

So the physiology is **borrowed rather than parameterised**. There is no virtual cohort, because
each recording is its own bed. There is no scenario generator, because the scenarios already
happened. What you give up in exchange is also specific, and worth being clear about up front: you
can only ask questions this person's real day can answer, and the further the candidate drifts
from what was recorded, the more the borrowed physiology is being asked to hold in a state it was
never observed in ([§6](#6-the-physiological-counterfactual), [§16](#16-methodological-principles--traps)).

It is safety-critical software: insulin dosing errors cause hypoglycemia, which can be immediately
dangerous. The guiding optimization target is to **increase Time-in-Range (70–180 mg/dL) while
keeping severe-low (<54) time as low as possible** — ideally both improve. This is a
**heavily-weighted trade-off, not a hard gate**: reducing lows is the priority and a rise in <54 is
a serious cost, but a small increase can be worth a large TIR gain. Both sides are always reported.

### The difference model

One equation carries the whole design. At each 5-minute step:

```
ΔBG_counter  =  ΔBG_recorded  +  m · ( E_cand(Sₚ) − E_field(Sₚ) )
                 └─ what glucose      └─ the insulin the candidate gave,
                    actually did          minus the insulin that was really given
```

- **`E`** is an insulin glucose-effect over the step — `E_field` from the doses in the record,
  `E_cand` from the doses the candidate's own loop chose.
- **`Sₚ`** is the **simulated patient's** insulin sensitivity: the gain that turns a dose
  *difference* into a BG difference. Both terms are evaluated at the same `Sₚ`, so it scales only
  the gap between the arms, never the trajectory itself. It is distinct from the ISF the
  *controller* believes — see [§10](#10-egp-separation--the-controllerphysiology-decoupling), which
  also covers when the two are coupled and when they are not.
- **`m`** is a per-step sensitivity correction, ≡ 1 unless sensitivity inference is enabled
  ([§9](#9-sensitivity-inference-the-fidelity-model)).

Three properties follow directly, and they are the reasons to prefer this over a virtual patient
for this particular question.

**It is an identity when nothing changes.** Dose what the field dosed and the bracket is exactly
zero, so the counterfactual reproduces the recording step for step, for any `m`. That fixed point
is not a nicety — it is the regression test the whole evaluator is anchored on
([§17](#17-validation)), and it is a check a parameterised simulator has no analogue for.

**Real-world variability arrives for free, because it is not modelled.**

![what one record already contains](realworld.png)

*Four consecutive days from one donor. Over the full 50-day record this one person contributes 61
loop-offline windows (32.6 h), 6 CGM gaps ≥ 15 min (28.3 h), 20 pump suspends and 126 manual
boluses — 2.5 a day.* Occlusions, compression lows, missed and mistimed boluses, unannounced
meals, temporary overrides, illness and phone-offline gaps are all in the substrate at their real
times and real sizes. Nothing was drawn from a noise model or a meal schedule, and nothing had to
be given a distribution. The cost is the mirror image: these events cannot be *re-derived* for a
trajectory that did not happen — most sharply with rescue carbs, which stay fixed in the substrate
even when the candidate prevents the low that provoked them
([§8](#8-counter-regulation-floor-a-rescue-carb-proxy)).

**It is built to measure *changes*, and the common mode cancels.** The bracket *is* the change — a
settings edit or the algorithm itself — scored against that person's own recorded day. Both arms
inherit the same physiology, the same sensor artefacts, the same disruptions, so those terms
subtract out of the difference even though they badly distort the levels:

![paired differencing](paired.png)

*One donor, 48 near-complete days, candidate = insulin-needs ×1.05. Daily TIR varies with SD
15.1 pp; the paired per-day difference varies with SD 3.1 pp — **4.9× tighter**, resolving a
+4.20 pp effect at 95% CI +3.33..+5.07. In levels the effect is invisible inside the day-to-day
swing; paired, it is unambiguous.* This is also why absolute figures from the sim should be read
with more suspicion than differences: compression lows and the CGM 40-floor inflate absolute
`t<54` in both arms ([§14](#14-metrics--scoring)).


> [!NOTE]
> **This guide covers measured-ICE replay.** With `--external-plant`, a patient model replaces the
> one step that advances the counterfactual glucose, and everything else in this guide is unchanged:
> the controller, the pump model, decision timing and scoring. The two plants in use are the ICE
> generator and the additive simulator. [OVERVIEW.md](../OVERVIEW.md) compares the three bodies and
> shows how natural experiments test each one.

This guide is about `simulate` — the closed-loop counterfactual — which is the primary tool for
therapy-outcome questions. It is one of three *outcome* modes:

| Mode | What it does | Answers |
|---|---|---|
| `evaluate` | Forecast replay: reconstructs Loop's predictions at historical timestamps, compares forecast curves to actual CGM. | Is the forecast biased? Where does the model diverge? |
| `bench` | A/B per-step dose-delta on the same observed trace. Fast; linearized counterfactual. | Quick diagnostic of dose deltas. *(Its TIR is **not** clinical evidence.)* |
| **`simulate`** | **Closed-loop counterfactual replay** — runs a candidate algorithm forward as an independent BG trajectory. | **How would TIR / lows actually change?** |

Alongside them is a **verification family** — the subcommands that establish whether a replay is
faithful in the first place, which is the precondition for believing any outcome number:

| Subcommand | What it checks |
|---|---|
| `insulin-effect-check` · `carb-effect-check` · `dose-set-check` | Diff our per-component output against a deployed-Loop capture (JSONL from the instrumented-Loop rig) |
| `dump-inputs` | Export per-cycle decision-time algorithm inputs as fixtures, to replay the identical inputs through an upstream LoopAlgorithm build |

`simulate --decision-time-replay` (DTR) belongs to this family too: both arms see the identical
real glucose/doses/carbs/settings at every step and emit a recommendation **without acting**, so
there is no counter trajectory and no feedback. It is the canonical same-input dose comparison —
the way to tell a dosing difference from a trajectory difference. See
[`../agents/verification.md`](../agents/verification.md).

> [!NOTE]
> **Two dosing engines.** The candidate that drives the closed loop is pluggable (the
> `DosingEngine` abstraction). Besides **Loop**, the simulator can drive **OpenAPS / oref** (the
> algorithm behind Trio, via the standalone `OpenAPSSwift` package) as the candidate — so a whole
> *different algorithm* can be compared against Loop on the same person's real data and the same
> NIE substrate. Both engines go through the identical substrate, scoring, and disruption
> handling, so the comparison is apples-to-apples. See [§12](#12-candidate-levers-the-algorithm-changes-you-can-test).

---

## 2. Architecture at a glance

The pipeline turns a data source + a date range + a candidate config into a counterfactual BG
trajectory and outcome stats. Everything downstream of the **substrate** is deterministic.

```mermaid
flowchart LR
    A["Data source<br/>NS · Tidepool · JSON"] --> B["Fetch + cache<br/>28-day chunks · range-keyed"]
    B --> C["SUBSTRATE<br/>raw sim grid +<br/>smoothed physiology"]
    C --> D["Pre-compute once<br/>ICE · m(t) sensitivity ·<br/>insulin effects"]
    D --> E["Per-step closed loop<br/>forecast → dose →<br/>clamp → advance"]
    E --> F["Counter trajectory<br/>+ scoring"]
    G["Candidate config<br/>ISF · IRC · GBAF …"] -.-> E
```

Determinism is worth stating precisely, because it is what makes a sweep readable: two runs of the
same config on the same data produce **bit-identical** counter trajectories (verified: max |Δ| =
0.000000000 mg/dL over a 5-day window). Every difference between two runs is therefore attributable
to the config difference, with no seed, no sampling and no run-to-run noise to average out.

---

## 3. Data pipeline & cache

Data is pulled from the Nightscout v1 API (`NightscoutClient`) and cached on disk under
`~/.loop-eval/cache/`, keyed by host + epoch range (e.g. `glucose_<host>_<start>_<end>.json`).
Four streams are fetched: **glucose** (CGM entries), **doses** (treatments → boluses + temp
basals), **carbs** (carb entries, with each entry's real `absorptionTime`), and **therapy** (the
time-of-day schedules: ISF, basal, carb ratio, targets, insulin type).

> [!NOTE]
> **Chunked fetch.** A full year of CGM is ~105k entries. A single request 504s on slower hosts,
> so `fetchEntries` requests in **28-day chunks** and concatenates (transparent to the cache,
> which still stores one file for the requested interval).

The **therapy schedule** is expanded across the whole window (the "current-profile backfill").
This is fine for "replay these proposed settings" but is *not* proof of the historically-active
settings.

### Input sources — Nightscout is not the only one

The four streams reach the sim through a `DataSource` abstraction, so the counterfactual is
source-agnostic. Three paths feed it:

- **Nightscout** (`--nightscout-url`, default) — the chunked/cached fetch above.
- **Tidepool Big Data Donation Project** — donor data pulled from Databricks
  (`loopeval_analysis.tidepool`: `conn`/`etl`/`cohort`) and ETL'd into the four EvalCore JSON
  files, then replayed. This opens the sim to thousands of real DIY-Loop donors beyond the
  hand-curated Nightscout sites.
- **Any JSON directory** — `--data-dir <dir>` (`JSONFileDataSource`) reads
  `glucose/doses/carbs/therapy.json` directly. Every non-Nightscout dataset (Tidepool, synthetic,
  hand-built) enters the identical downstream pipeline this way, so substrate, scoring, and
  disruption handling are unchanged.

> [!WARNING]
> **Tidepool ETL data traps** (fixed 2026-07-30, `tidepool/etl.py`). Two bugs the BDDP path
> surfaced — both silent, both cohort-wide:
> 1. **HealthKit bolus double-count.** DIY-Loop mirrors every bolus to Apple Health, so
>    `device_data` stores each bolus twice (`com.loopkit.Loop` + `com.apple.HealthKit`, different
>    `id`) — id-dedup can't catch it → 2× bolus/TDD and a corrupted ICE (the sim runs high).
>    Collapse by `(second, amount)`.
> 2. **Local-midnight schedules.** Pump-settings schedules (basal/ISF/CR/target) store `start` as
>    ms-from-*local*-midnight; expanding at UTC midnight shifts the whole schedule by the donor's
>    offset (~6–7 h for US-Mountain) → wrong scheduled basal/ISF/CR at every wall-clock time.
>    Expand on local-day boundaries (DST-aware) from the donor's `pumpSettings.timezone`.
>
> Any direct `device_data` query for TDD/dosing needs the same two corrections.

---

## 4. The substrate — what the sim actually runs on

The raw CGM is resampled onto a uniform **5-minute grid**. As of **2026-06-14** the substrate is
**split into two traces on the same grid**:

- **`physGlucose` — RTS-Kalman-smoothed** (`buildSmoothedGrid`, gated on `kalmanSmoothing`,
  default ON). Used **only for patient-physiology estimation**: the ICE and the sensitivity
  multiplier *m(t)* ("k"). Low-noise "ground-truth" space for inferring physiology.
- **`simGlucose` — what the simulator runs on**: Loop's decision-time glucose input, the
  counterfactual trajectory, and the outcome stats. **Default (`simRawGlucose`, on): the original
  noisy CGM**, resampled onto `physGlucose`'s exact timestamps (`rawGridMatching`) so the per-grid
  *m(t)* stays index-aligned. So the controller is evaluated against the *real noisy CGM it would
  actually dose on*, while sensitivity is still inferred from the smoothed trace.
  `--no-sim-raw-glucose` = legacy all-smoothed sim; `--no-kalman` = everything raw.

![raw vs smoothed substrate](substrate.png)

*The RTS smoother removes single-sample CGM noise and lands the trace on a clean 5-min grid (now
`physGlucose`, the physiology trace). Single missing samples are interpolated; gaps of ≥2 samples
are omitted (then handled by the stale-guard / disruption logic).*

> [!WARNING]
> **Deliberate future-leak — physiology only.** The RTS *backward* pass uses future samples, so
> the smoothed BG at time *t* is informed by observations after *t*. This is intentional, and now
> confined to `physGlucose` (ICE + *m(t)*) — the **simulator/controller runs on the raw causal CGM
> by default**, so Loop's decision-time input is no longer future-leaked. Fairness holds because
> baseline and every candidate share the identical substrate(s), so any remaining future
> information is common-mode and cancels in every candidate-vs-baseline delta. **Absolute numbers
> under the raw-sim default are not comparable to the 2026-05-20→06-13 all-smoothed runs** (raw
> noise pushes t<54 up / TIR down); deltas/rankings hold.

> [!NOTE]
> **Sensor cap (`--sensor-cap-mgdl`, default 400).** The glucose the *algorithm* sees is clipped
> at the sensor's reporting ceiling — real Dexcom G6/G7 and Libre peg at ~400 mg/dL, so no
> controller ever sees a higher value. The cap is applied to both the baseline and candidate
> inputs; the counter trajectory and scoring still use the uncapped values. Without it, a
> counterfactual that runs very high (e.g. an algorithm that wedges after a pump outage) could feed
> an unrealistically high reading into the controller and distort its response. Common-mode, so
> deltas are unaffected.

---

## 5. The insulin model (pharmacodynamics)

Insulin action uses Loop's exponential insulin model. The default is `RAPID_ACTING_ADULT`: 6 h
duration of action (DIA), peak activity ~75 min, 10 min delay. The **activity curve** (rate of
glucose-lowering) and the **IOB curve** (insulin remaining) are derived from it.

| Class | Presets | Peak | DIA |
|---|---|---|---|
| **RA** — rapid-acting | `rapidActingAdult` · `rapidActingChild` | 75 · 65 min | 6 h |
| **URA** — ultra-rapid | `fiasp` · `lyumjev` | 55 min | 6 h |
| inhaled | `afrezza` | 29 min | 5 h |
| experimental | `lateShort90dia4` | 90 min | 4 h |

Every RA/URA preset shares DIA 6 h, so **the class difference is peak time, not duration** — moving
to "a faster insulin" moves the peak. `fiasp` and `lyumjev` are the *same* model here (identical
peak, DIA and delay): choosing between them is a no-op, verified at max |Δ| 0.000000000 mg/dL.

![insulin PD curve](pd_curve.png)

*A unit's effect ramps in over ~10 min, peaks near 75 min, and tails out to ~6 h. The total
glucose-lowering of one unit equals the ISF (mg/dL per U); the PD curve only sets the *timing*.
This lag is fundamental — it's why even perfect foresight can't fully pre-empt a sharp carb spike.*

Insulin glucose-effects are computed via `glucoseEffects` over the dose history and the ISF
schedule. A key subtlety is how basal is accounted: Loop uses **net-basal units**
(`volume − scheduledBasal×duration`). Delivering *more* than scheduled basal is BG-lowering;
delivering *less* (suspending) is modelled as an **EGP credit** — a positive (BG-raising)
contribution representing endogenous glucose production no longer covered by basal. (This
net-basal convention has important consequences for the fidelity model — see
[§10](#10-egp-separation--the-controllerphysiology-decoupling).)

> [!IMPORTANT]
> **The curve lives on the doses, not beside them.** `glucoseEffects` reads each dose's *own*
> `insulinModel`, derived from the `insulinType` stamped on it; a model handed in alongside a dose
> list only sizes the lookback window. So changing the simulated body's pharmacodynamics means
> **re-stamping the doses** on the plant path, which is what `--patient-insulin-model` does
> ([§10](#10-egp-separation--the-controllerphysiology-decoupling)). A model passed beside the doses
> moves the counterfactual by about 0.0001 mg/dL (peak 75→150, DIA 6→9).

---

## 6. The physiological counterfactual

The core idea (CF mode, `--candidate-counterfactual`). At each step the simulator advances a
counterfactual BG, `counter_BG`, by adding two things: the glucose effect of the **candidate's**
insulin, and the person's observed **non-insulin** glucose dynamics (the ICE).

#### ICE — Insulin Counteraction Effect

The ICE is pre-computed once from the *real* day: it's the observed BG velocity minus the
modelled effect of the *real* insulin.

```
ICE(t) = v_BG_observed(t) − v_insulin_modelled, real-doses(t)
```

So the ICE captures everything that moved BG that *wasn't* the modelled insulin: carb absorption,
endogenous glucose production, exercise, dawn phenomenon, sensor surprise. It is the person's
"real-day physiology" distilled into a per-step velocity, and it is **dose-independent** — it does
not change when we change the candidate's dosing.

#### The counter advance (the recurrence at the heart of the sim)

```
counter[t+Δ] = counter[t] + insulinEffect(candidate doses) + ICE(real) + counterReg
                            └── candidate's decisions       └ borrowed    └ glucose
                                                              physiology     defense (§8)

Δ = 5 min · integrated step-by-step from the burn-in seed (§7: 22 h after --start by default)
```

Because the ICE is reused verbatim while the insulin term is recomputed from the candidate's
doses, the counterfactual is **bounded and IOB-consistent**: it can't drift to absurd values, and
it answers exactly "what if Loop had dosed differently, on this person's real day?"

![counterfactual decomposition](decomposition.png)

*Decomposition over a ~5 h meal window. The green dashed line is the no-insulin trajectory
(cumulative NIE = carbs + EGP); the red band is the insulin effect pulling BG down to the actual
(blue). The sim keeps the green part fixed and re-draws the red part for each candidate. (Shown
over a few hours on purpose: with no insulin at all the green line keeps climbing off the chart —
that runaway is exactly the scale of the continuous work insulin is doing.)*

> [!NOTE]
> Without the flag there is no candidate body: the candidate decides open loop on the field's own
> glucose and doses at every step (as in decision-time replay) and never feeds back.

---

## 7. The closed loop, step by step

The candidate side is a **sequential per-step walk** (5-min steps). Critically, the candidate runs
its *own* Loop: at each step it forecasts from its accumulated decisions and chooses a dose, which
feeds the next step. Both baseline and candidate go through one canonical dose path (`simStepDose`
→ `LoopAlgorithm.generatePrediction`) so that identical configs give Δdose ≈ 0 (see
[§17](#17-validation)).

```mermaid
flowchart TD
    A["Gather DECISION-TIME inputs at t<br/>glucose ≤ t · doses ≤ t · carbs whose entryDate ≤ t"]
    A --> B["LoopAlgorithm.generatePrediction<br/>momentum · IOB · COB · (asym) RC"]
    B --> C["Apply forecast modifiers<br/>ISF mult · GBAF · post-low offset · sens-damp"]
    C --> D["Dose recommendation<br/>temp basal / auto-bolus"]
    D --> E["DELIVERABILITY CLAMPS<br/>pump outage → deliver 0 · CGM stale → no new dose"]
    E --> F["Append candidate delivery → advance counter to t+Δ"]
    F -. "next step t+Δ · feedback" .-> A
    G["Warm-up: 16 h eval + 6 h CF burn-in<br/>uses REAL pump deliveries<br/>→ realistic initial IOB"] -.-> A
```

#### Decision-time replay (no future leak)

Loop's prediction sees only what was available at *t*: glucose and doses up to *t*, plus carbs
whose **entryDate** (DB insert time, not the back-dated meal time) is ≤ *t*. It does **not** see
future insulin or future carb entries unless `--oracle-future-inputs` is set (debug only). The one
deliberate exception is the substrate's RTS smoothing ([§4](#4-the-substrate--what-the-sim-actually-runs-on)).

#### Two warm-up stages stack before divergence

Real-pump deliveries drive the sim through a warm-up so the candidate's first real decision has a
fully realistic recent dose history (correct initial IOB). **Two stages stack, and the total is 22 h
by default:**

```
evalStart     = --start    + evalWarmupHours      (default 16 h — falls back to insulinLookbackHours)
cfActiveStart = evalStart  + counterfactualBurnIn (default  6 h — --candidate-counterfactual-burn-in-hours)
```

The two stages gate *different* things, which is worth keeping straight:

- At **`evalStart`** (16 h) the candidate begins **computing and recording its own dose
  recommendations** — so `baselineDose` vs `candidateDose` deltas appear from here.
- At **`cfActiveStart`** (22 h) those decisions begin **moving the counterfactual trajectory**.
  Before it, the trajectory is driven by real-pump deliveries, so the counter tracks the substrate
  no matter what the candidate recommends.

Measured on a 2-day window (`--start 2026-06-01T00:00Z`, candidate ISF ×0.6): trace `intervalStart`
lands at exactly +16.0 h, the first dose delta at +16.05 h, and the first counter divergence at
+22.64 h. So **a request for a single 24 h day leaves ~2 h of actual counterfactual** — size the
window accordingly.

> [!WARNING]
> **`--insulin-lookback-hours` does not move the warm-up.** `evalWarmupHours` resolves from
> `insulinLookbackHours` at `EvalConfig` init, and `SimulateCommand` builds the candidate config
> before assigning the flag — so passing `--insulin-lookback-hours 24` leaves the warm-up at 16 h.
> To see a specific day from its first minute, start the window 16 h earlier and pass
> `--candidate-counterfactual-burn-in-hours 0`; verify both arms agree at your intended t₀ before
> reading the result.

Scoring is keyed off the same boundary, not off `--start`: the trace's `intervalStart` *is*
`evalStart`, and `score_counterfactual` skips `burnin_hours` (6) past it — so the scored span
matches the diverged span.

---

## 8. Counter-regulation floor (a rescue-carb proxy)

> [!NOTE]
> Since 2026-12-08 the default body's low response (§8a) includes counter-regulation, so this term is
> off and `--counter-reg-*` are ignored. It runs only under `--low-response static`.

When `counter_BG` falls below an onset threshold, a positive BG velocity is added that ramps with
depth below onset, capped. It is applied **only when the counterfactual itself is below onset** and
as a **difference from the real trace**:

```
if counter < onset:  crVelocity = defense(counter) − defense(real_BG)
  where  defense(bg) = min( gain × (onset − bg), maxRate )  for bg < onset, else 0
```

Two subtleties make this correct. **(a) Differenced against reality.** The real day's own rescue is
already in the ICE (a treated low recovers in the real trace → positive ICE), so adding the
absolute defense on top would double-count it and break identity; subtracting `defense(real_BG)`
makes the term **0 at identity** (counter ≡ real) and gives only the *incremental* defense a
deeper-than-real low deserves. **(b) Gated on the counterfactual being low.** The term fires only
when `counter < onset`. Without this gate a *high-running* counterfactual (a less-aggressive /
lows-reducing candidate, correctly above a real low) would shed the full `defense(real_BG)` and get
driven implausibly *below* the real substrate — a systematic downward bias against exactly the
candidates we care about. *(Gate added 2026-07-16, commit `876a08a`; the difference form was
`4826d3c`.)*

**The floor is OFF by default** (`--counter-reg-onset` defaults to `0`; the floor code only runs
when onset > 0). When enabled, the CLI defaults are `gain 0.2 / max 6.0`. It exists because, before
it, counterfactual lows could run away to physically-impossible values (e.g. −100 mg/dL), which
made severe-low stats meaningless — so the canonical *whole-trace* outcome sims turn it on
(onset ~54) to keep severe-low stats physical. But enabling it is an **evaluation choice, not a
default**: some evaluations deliberately leave it off — the
[episodic event eval (§15.1)](#151-episodic-event-windowed-evaluation) does, so candidate-induced
deep lows are counted un-truncated. It is best understood as a crude proxy — and the name
"counter-regulation" is a bit of a misnomer, for two reasons.

> [!WARNING]
> **In T1D the defense is rescue carbs, not endogenous counter-regulation.** The glucagon response
> to hypoglycemia is characteristically lost in established T1D, and the epinephrine backup is
> blunted by recurrent lows (HAAF / impaired awareness). The one endogenous lever that does
> remain — less insulin → less suppression of hepatic glucose output — is *already* captured by the
> insulin model when a candidate suspends. What actually brings these lows back up is the person
> **eating**.

**And the real rescue is already in the model — as positive ICE.** A treated low recovers because
carbs were consumed; that recovery is in the real BG trace, so it rides into every counterfactual
as a positive ICE/NIE bump at that wall-clock time (and, with the fidelity `m`, cleanly so —
descent attributed to insulin, recovery to carbs). So in the tracking regime the floor isn't doing
the recovering; the ICE is.

![real low recoveries vs the floor](recovery_characterization.png)

***What real lows actually do** (243 episodes, two users, trough-aligned). Top: the median low
bottoms at ~60 mg/dL and climbs back over ~10–15 min. Bottom: the recovery is a broad, carb-shaped
positive-NIE bump (~135–150 mg/dL over 45 min) — i.e. rescue carbs, already carried by the
substrate. The floor (red dashed) is inactive for the typical low (onset 54 is below the median
trough of 60) and, where it does fire at depth, it is faster and more abrupt than any real
recovery.*

So what is the floor legitimately for? Only the **incremental** rescue at a *deeper-than-real* low.
If a candidate doses more and drives the counter to 35 when the real day bottomed at 60, the real
ICE supplies only the carbs eaten *for the 60* — it cannot supply the extra carbs the person would
have taken at 35. The floor stands in for that. Two known limitations of the current form:

- **Shape/timing is unphysical.** Rescue carbs act with a ~10–15 min lag and a gradual absorption
  curve (observed max recovery ~2.6–3.3 mg/dL/min); the floor is an *instantaneous* depth-ramp that
  at 40 mg/dL adds ~5.6 mg/dL/min. It therefore **over-recovers deep counterfactual lows →
  understates deep `t<54` → makes dose-more candidates look safer than they are** (the §1 direction
  we most want to avoid).
- **Double-counting in genuine real severe lows is largely handled** by the difference form above
  (it references the real BG via `defense(real_BG)`, so a counter merely tracking a real sub-54 low
  adds ~0 incremental defense). What remains is the shape/timing mismatch and the residual
  approximation error of attributing exactly `defense(real_BG)` of the real trace's change to
  counter-reg.

> [!NOTE]
> **Mirror image of the rescue-carb confound.** The flip side is in the *prevention* regime: a
> candidate that prevents a low still inherits the rescue carbs the person really ate (fixed in the
> ICE) → a spurious rebound high. Both come from the same root — rescue carbs are baked into the ICE
> at a fixed time and amount, and the counterfactual can't re-derive them for a different
> trajectory. The faithful fix for both is a **BG-triggered rescue-carb model** (inject a realistic,
> lagged carb-appearance curve when the counter crosses a treat threshold, and remove the real
> rescue from the ICE so it isn't double-applied). That's a planned replacement for this floor;
> until then, read deep-`t<54` deltas as mildly optimistic. *(Characterization:
> `runs/2026-06-07-creg-recovery/`.)*

### 8a. Low response and glucose effectiveness (the default)

Frozen ICE carries the person's reactions to the glucose they really had. A counterfactual that
moves glucose keeps those reactions at the old times and sizes, so a static replay overstates every
change. Since 2026-12-11 the counterfactual body makes them follow the counterfactual by default
(`--low-response trigger`):

- **The person's low defense, once per approach:** the person treats when glucose projected 15 min
  ahead (CGM + 15 × the 15-min trend) first passes their trigger level, and not again until the
  projection is back 20 mg/dL above it. The trigger is uncertain within the person (sd 16 mg/dL), so
  the expected form is used: the probability treated so far is `Φ((level − running min of the
  projection) / sd)`, and each rise of it starts that fraction of one treatment of the person's size
  (mg/dL, spread over an hour by a measured kernel). Each step adds the counterfactual's treatment
  mass minus the field's. A counterfactual that reaches the trigger where the field did not gets a
  whole treatment; one that shares the field's approach gets none extra. Level and size are the
  person's own, read from `low_response_trigger.json` in the export (written by the ETL, or by
  `python -m loopeval_analysis.low_response_trigger EXPORT_DIR`); without it the population trigger
  (50 mg/dL, 72 mg/dL) runs and `bodyResponse.lowResponse` says `trigger:population`.

  > **Because it is the expected form, no approach ever gets nothing — and the real behavior is
  > bimodal.** Every approach receives the mean response, so **this body has no rescue-frequency axis
  > at all**, only mean mass. The field, measured 2026-12-21 across the pilot pool: by day 10.5 % of
  > approaches get essentially nothing and 47.8 % get a full response; at night **19.9 % get nothing
  > and 12.4 % a full one**, with the median full response only 12 % smaller. That is a 3.9× drop in
  > the *frequency* of a full rescue against 12 % off its *magnitude* — night is not a scaled-down day.
  > Two consequences. **The body under-produces the deep tail**, because the worst real outcome — an
  > approach nobody answers — never occurs in it, and the shortfall is largest at night where the
  > field's unanswered share doubles. **And a day/night or per-person parameter cannot repair it:** a
  > level shift lands as less mass on *every* approach (at levels 103.0/65.4 and σ 38.6, an approach
  > bottoming at 40/55/70 gets Φ = 0.95/0.89/0.80 by day against 0.74/0.61/0.45 at night), which is
  > the right mean and the wrong shape. **Rank candidates on mean low-side mass, never on how often a
  > low gets answered**; arm-vs-arm contrasts matched in depth and hour are unaffected, since the
  > missing variance is shared.
  >
  > **This is also why the trigger body and ice's plant are models of different things, not two
  > parameterizations of one.** Theirs fires on a crossing and applies a stored kernel by elapsed
  > index, so uniform defense is expressible and frequency is a real axis; here the probability *is*
  > the delivery schedule, so neither is. A number carried between them needs that said.
- **Insulin acts less at lower glucose:** the counterfactual's insulin-difference effect is scaled by
  `min(1, (counter / field mean)²)`. Insulin uptake rises with glucose; a fixed ISF overstates what
  extra insulin does below the person's usual level.
- **Glucose effectiveness `SG = 0.008`** (1/min): each minute adds `−SG × (counter − real)`, the
  body's own pull at a different glucose.

All three are zero at identity. The trace's `bodyResponse` records what ran.
`--glucose-effectiveness` and `--insulin-glucose-scaling-cap/-power` override their parts.
`--low-response-model FILE.json` replaces the trigger (a `curve`, `trigger` or the research forms in
`LowResponse.swift`). `--low-response curve` is the body of 2026-12-08..12-11 ("v3"): the measured
low-response curve below plus SG, no insulin scaling. `--low-response static` restores the frozen
response of every replay before 2026-12-08: no low response, SG 0 unless given, counter-regulation as
`--counter-reg-*` set it.

Scored on 82 real settings edits and 41 strategy switches (TIDEPOOL-221), field change ÷ predicted
change on the edits is 1.03 for time below 70, 1.04 for LBGI and 0.97 for the lowest 2% (v3: the
replay over-predicted all three). On switches it predicts +0.25 time-below-70 points for the move to
automatic boluses where the field shows −0.20, and it matches the field's share of near-low
approaches that become lows (0.00).

The v3 curve (`--low-response curve`), written as a `--low-response-model` file:

```json
{"expected": true, "beta": [0,0,0,0,0], "gateBg": 140, "refractoryMin": 5, "kernel": [0.0333,0.0333,0.0333,0.0333,0.0333,0.0333],
 "doses": [1], "seed": 1,
 "curve": {"bg": [50,57,65,75,85,95,110], "day": [79,68,56,32,15,6,0], "night": [45,33,19,6,0,0,0],
           "utcOffsetMin": -360, "dayStartHour": 7, "dayEndHour": 22}}
```

The curve is the forward 30-min ICE above each person's steady baseline, measured across 637 donors.
An optional `scale` scales it per person; `utcOffsetTimeline` (`[[unix s, minutes], …]`) overrides
`utcOffsetMin`.

**How well it predicts change.** On 82 real settings edits, the drift-controlled coefficient of
field change on predicted change (1 = right-sized):

| SG (with the curve) | TIR | mean glucose | t<70 |
|---|---|---|---|
| static replay | 0.55 | 0.25 | 0.08 |
| 0.006 | 0.98 | 0.58 | 0.20 |
| 0.008 (default) | 1.14 | 0.65 | 0.23 |
| 0.010 | 1.25 | 0.73 | 0.25 |

Every interval covers 0.006–0.010, so the data can't choose within it; 0.008 is the middle. **The
change in t<70 is still overstated about 4×, and t<54 change isn't predicted:** read low-side
deltas with that in mind. On additive's twins (known truth) the default right-sizes TIR change and
gets the no-entry outcome close from below (weighted TIR 53.3 vs true 56.6; static replay 39.2).
Evidence: `runs/2026-12-05-defense-v2/` (README).

---

## 9. Sensitivity-inference (the "fidelity" model)

The plain counterfactual has a subtle bias. The ICE is a *residual* computed at the **scheduled**
ISF. If the person was actually more sensitive than scheduled at some moment, the modelled insulin
under-counted the true drop, and that leftover insulin-driven drop gets dumped into the ICE as if
it were dose-independent physiology. When a candidate then changes the dose, this matters: the
candidate's dose delta is applied at the scheduled ISF, not the person's true local sensitivity.

Fidelity mode (`--candidate-infer-sensitivity`) corrects this. Per step, over a trailing ~30 min
window, it measures how much BG actually moved versus how much the scheduled-ISF insulin explains.
**If BG is still dropping after subtracting modelled insulin, the insulin must have been more
effective** — so it scales ISF up by a multiplier `m(t)` just enough to absorb that negative
residual (never past it, so it never manufactures a rise):

```
m(t) = clamp( v_BG / v_insulin , 1 , m_max )    — only where insulin is genuinely active (else m=1)
```

![sensitivity inference](sensitivity.png)

*Where the substrate drops faster than the scheduled insulin accounts for, `m(t)` rises above 1
(purple), capped at 2.0. The cap is the "can't subtract more insulin than is physically present"
ceiling — when little insulin is active the unexplained drop stays in the additive ICE (the
exercise / low-IOB case).*

Why `m` only goes up (≥1): a downward residual is, physiologically, almost always insulin (the only
thing that *actively removes* glucose; EGP can only stop raising it, carbs are positive). Validated
against the real field on the period the device ran IRC: the fidelity sim reproduces the actual low
time, while the plain (m≡1) sim under-counts it by ~40%.

> [!TIP]
> **Field validation of the default — raw per-step m is the faithful one (2026-06-07).** The
> default fidelity model is the **raw per-step** `m` (cap 2.0, 30-min trailing window — no
> smoothing). A cross-user field check confirmed it: replaying with the real user boluses passed
> through (so sim dosing tracks the field), the simulator's time-low lands almost exactly on the
> real record on the cleanest dataset (a heavy meal-announcer, where sim and field dosing match
> within ~8 mg/dL mean). The residual severe-low gap on a sparser-announcing user traced to *dosing
> character* (the field's deep crashes are discrete meal-bolus spikes the automated sim doesn't
> reproduce), **not** to under-attributed sensitivity — confirmed by closing the mean-BG offset and
> re-checking.

> [!NOTE]
> **Smoothing knobs exist but are OFF by default.** `m(t)` solved per-step is spiky (sensitivity is
> really a slow latent state), so two optional smoothers are available:
> `--candidate-infer-sensitivity-smooth-min` (carry-latent Gaussian) and
> `--candidate-infer-sensitivity-smooth-prior` (shrinkage toward 1). They are **identity-safe**
> (they only scale a term that is zero when candidate doses ≡ real). But the same cross-user check
> found smoothing *over-attributes* — it overshoots the real low time on the clean dataset — so the
> validated default remains raw per-step `m`. The smoothers stay available for research, off by
> default.

---

## 10. EGP separation & the controller/physiology decoupling

Two correctness requirements when scaling sensitivity:

#### (a) Scale only the active insulin, not the EGP credit

Under net-basal accounting, a sub-basal (suspended) delivery shows up as a *positive* EGP-credit
term. Naively scaling the whole net effect by `m>1` would magnify that positive term and push the
forecast *up* — nonsensical. So the fidelity physiology is computed over **physical delivery** (the
always-lowering effect of the absolute insulin volume) with the EGP held separate at the scheduled
ISF (`.physicalDelivery` decomposition). `m` scales only the physical-insulin term; EGP rides,
unscaled, in the dose-independent residual.

#### (b) The controller's beliefs and the body's properties are separate inputs

Loop's *controller* always decides doses on what it **believes**. The **body** is a separate object
with its own properties: they are what strips the field's insulin out of the observed trace (the
ICE) and what converts the candidate's insulin back into a BG effect. Two of them can be set
independently of the controller:

| Body property | Flag | Controller's matching belief |
|---|---|---|
| **Insulin sensitivity** (how far 1 U moves BG) | `--patient-isf` | the scheduled/scaled ISF |
| **Insulin pharmacodynamics** (how fast it acts) | `--patient-insulin-model` | `--controller-insulin-model`, else the therapy timeline |

Both are identity-safe for the same reason: the *same* body is used to remove the field's doses and
to add the candidate's, so when the candidate doses what the field dosed, the two terms are equal
and the bracket vanishes exactly — for any patient ISF and any patient insulin model.

**ISF** is chosen by `--patient-isf`. `--candidate-infer-sensitivity`'s `m(t)` multiplies whichever
base it picks.

| `--patient-isf` | Plant ISF | Body vs. controller |
|---|---|---|
| `calculated` (**default**) | flat, the ISF yardstick's start rule 1266.76 / TDD^0.902, from the TDD of the clean days (basal record ≥ 90% complete) among the 10 before `--start` | **Independent**: one value per person, from what they were delivered, not from any setting |
| a number | that flat value | **Independent** |
| `schedule` | the configured schedule | **Decoupled**: a candidate ISF multiplier moves only the belief, but the body carries the schedule's shape |
| `controller` | `scaledSensitivity` | **Coupled**: the plant moves *with* the belief |

The trace's `bodyISF` records what ran: source, ISF, and the TDD and day count behind a calculated
value.

> [!IMPORTANT]
> **The body does not read the settings under test.** A candidate that ignores the person's
> schedule (Loop Adaptive) is not judged by a body built from that schedule, and a wrong or strongly
> shaped schedule does not set what each unit of dosing difference costs (Pete, 2026-11-17). Replay
> results before 2026-11-17 used `schedule` (with `--candidate-infer-sensitivity`, every frontier
> harness run) or `controller` (without it); pass those to reproduce them. The start rule is
> about ±25% per person. That matters less than it sounds: at field settings dosing is
> patient-ISF-invariant, and lift moves under 1% across ±10% of plant ISF on mid- and low-ISF
> donors. It matters most where the candidate's doses differ most from the field's.

**Insulin model** follows the same shape — `--patient-insulin-model` sets the body's curve,
`--controller-insulin-model` sets the belief, and with neither the two are coupled to the therapy
timeline. The mechanism is dose re-stamping, not a model argument
([§5](#5-the-insulin-model-pharmacodynamics)); the controller's belief has to move in *two* places
at once (the therapy timeline that stamps new doses, and the stamps already on the real dose
history that LoopAlgorithm reads back for IOB), or the arm believes two insulins at once.

Some donors run a Loop build with a **modified insulin curve**, which no preset reproduces.
`--controller-insulin-model custom --custom-insulin-duration-min D --custom-insulin-peak-min P`
expresses one (the 10-min delay is kept; `--patient-insulin-model custom` shares the same curve).
Two signs give it away, and both should agree before you set it. Deployed Loop's recorded
`bgForecast` runs about the model's duration plus the delay: ~380–390 min on every stock curve. And
the recorded `insulinOnBoard` decays on the custom curve, not on any preset. One pilot donor
recorded ~196-min forecasts, and its IOB fits D = 180, P = 80–84 to within 0.05 U on 95% of
decisions; on the stock curve its replay forecast missed the field by a median 27 mg/dL.

A user can also **rebuild mid-window** onto a different curve; the recorded forecast length steps at
the install. `--controller-insulin-switch ISO8601=SPEC` (repeatable; SPEC is a preset name or
`DURATION/PEAK` in minutes) changes the controller's curve from that instant. Loop maps insulin type
to curve when it computes, not when it delivers, so after a change every decision evaluates its
**whole** dose history on the new curve, older doses included. The plant keeps the curve in force
before the first change unless `--patient-insulin-model` says otherwise: rebuilding the app does not
change the insulin.

> [!WARNING]
> **The controller's belief dominates; the body's model barely matters.** Measured on one donor
> (deployment-faithful bed, verbatim boluses), 59 days, RA (peak 75 min) vs URA (peak 55 min), as a
> 2×2 of belief × body:
>
> | TIR % / t<54 % | body RA | body URA |
> |---|---|---|
> | **belief RA** | 67.3 / 0.46 *(as deployed)* | 67.3 / 0.48 |
> | **belief URA** | 70.5 / 0.86 | 71.0 / 0.77 |
>
> Paired over 60 days, moving the **belief** RA→URA buys TIR **+3.2 [+2.0, +4.5]** for t<54
> **+0.40 [+0.17, +0.63]** — a trade, in either body. Moving the **body** RA→URA under an RA belief
> changes nothing measurable: TIR +0.05 [−0.18, +0.28], t<54 +0.02 [−0.02, +0.06]. Matched URA is
> +3.7 TIR for +0.31 t<54 — still a trade, not a win under the joint target.
>
> Note the two axes are different kinds of object. The controller's model is a **settable therapy
> choice**; the body's is a **model assumption** — changing it re-derives the ICE, i.e. it changes
> how much of the observed BG motion is attributed to insulin rather than to everything else. "Body
> = URA" means *assume this person's insulin acted with URA kinetics and re-derive their physiology
> accordingly*, not *give this person a different insulin*.

```mermaid
flowchart LR
    A["real residual<br/>net-basal ICE"] --> B["infer m(t)<br/>≥ 1, capped"]
    B --> C["CONTROLLER (Loop)<br/>always doses on<br/>scheduled / candidate ISF"]
    B --> D["PHYSIOLOGY (counter)<br/>physical insulin × plant ISF<br/>(flat · sched·m · or coupled)<br/>EGP separate"]
    C --> E["counter_BG"]
    D --> E
```

*The controller's belief is always its own. Whether the physiology is independent of it depends on
which of the three cases above you selected.*

> [!TIP]
> **Bit-exact identity (the regression guard).** The fidelity counter-advance is
> ```
> counter[t+Δ] = counter[t] + realBGdelta + m·(candPhys − realPhys) + counterReg
> ```
> where `candPhys` and `realPhys` are the *physical* active-insulin effects (EGP zeroed) of the
> **candidate's** doses and the **real** doses. When the candidate's doses equal the real doses,
> `candPhys = realPhys`, so the entire `m` term is **exactly zero for any m** and the counter
> reproduces the substrate. That's the guarantee that lets the sensitivity knobs (cap, window, and
> the off-by-default smoothers) change the patient model *without* ever perturbing a no-op
> candidate — and, with the single shared dose path ([§7](#7-the-closed-loop-step-by-step)), why
> identical baseline/candidate configs give Δdose ≈ 0 and counter ≡ sanity (§17). *(Note: this
> physical/EGP-separated form is distinct from the plain CF advance in §6, which uses net-basal
> insulin + additive ICE; the fidelity path is not a drop-in `m=1` reduction of it.)*

---

## 11. Disruption handling (pump outages & CGM gaps)

Structurally different real-world events get explicit handling, both in the SIM and in scoring.

| | Pump outage (pod off) | CGM gap |
|---|---|---|
| **Detected from** | Site-change events + dose-record-gap heuristic → `--outages-csv` | ≥2 missing 5-min samples (omitted from the grid); `--cgm-stale-guard-min` |
| **In the sim, DURING** | the candidate delivers **what the field pump recorded** (0 while suspended); no dose of its own | no *new* dose adjustment (Loop won't dose on stale data); scheduled basal continues |
| **When it ends** | resumes its own closed-loop dosing immediately | resumes the moment CGM returns |
| **In scoring** | only the disruption **interval** itself is excluded — **not** the recovery window (policy 2026-05-26) | ← same |

Two further classes sit in the same CSV but do *not* mean "the pump stopped":

| Class | What happened | Correct sim behavior |
|---|---|---|
| **`loop_offline`** | Phone away / Loop not running, while CGM kept flowing. No suspend record exists — the **pod ran its schedule** and only *new* adjustments stopped. | The field's recorded basal (its last temp, then the schedule); no new automatic dose |
| **No-dose guard** (`pumpDataTooOld` / `glucoseTooOld`) | Loop's own guards fired, so it issued no recommendation *by design* — the absent dose is not a mismatch | Step skipped (`noDoseGuardTimes`) |

> [!NOTE]
> **Every disruption but a pump error replays the field's recorded delivery** — suspends (0),
> loop-offline gaps, merged windows, manual temps. The pump did what it recorded, and the controller
> enacted nothing. This matters more than it looks: one donor's open-loop days (Loop running,
> nothing enacted, scheduled basal on the pump) covered 59% of its window; replayed at zero
> delivery its mean BG ran 13 mg/dL above the field's, and with the recorded basal it matches.
> A pump error keeps its own rule: the last command runs until it expires, then the schedule.

> [!NOTE]
> **Policy change (2026-05-26):** earlier scoring also excluded the 3 h *after* each disruption.
> That was removed. Because the sim clamps only *during* an outage and then resumes its own dosing,
> the post-disruption trajectory genuinely measures the candidate ("pick up dosing when the pump
> comes back" and score it) — and in hands-off mode there's no real catch-up bolus to contaminate
> it. The exclusion mask is data-level (identical for baseline and candidate → fair); `post_hours`
> now defaults to 0.

> [!NOTE]
> **CF re-anchor across long CGM gaps.** A candidate that has already diverged before a multi-hour
> CGM gap would keep integrating ICE across the gap with no CGM to correct it, and can blow up
> (BG → 700+). So across a gap longer than `cfGapReanchorSec` (default **30 min**) the
> counterfactual resyncs to the real CGM at gap-end — but it **carries its pre-gap divergence
> across the gap** rather than snapping flat onto the real trace:
> ```swift
> let gapOffset = counterMgdl[prevIdx] - aPrev
> counterMgdl[advIdx] = abs(gapOffset) > 10.0 ? aNext + gapOffset : aNext
> ```
> Only a small offset (≤ 10 mg/dL) snaps straight to real; that threshold sits above the sub-step
> advance's numerical drift (~1 mg/dL) and far below any genuine over/under-dose divergence. The
> offset has to survive, because a candidate that legitimately drove BG away from real (an
> aggressive oref over-dosing a high) would otherwise have its accumulated insulin effect wiped at
> every gap, see a high counter, re-dose, and run away. Identity-safe either way — at
> candidate ≡ real the offset is 0, so Δ stays 0.

---

## 12. Candidate levers (the algorithm changes you can test)

A "candidate" is an `EvalConfig` + CLI flags expressing one change. The key levers:

| Lever | Flag | What it changes |
|---|---|---|
| **Insulin-needs dial** | `--candidate-insulin-needs` | Loop preset-style single aggressiveness knob `f`: basal ×f, ISF ÷f, CR ÷f together (f=0.5 → half basal, double ISF/CR = less insulin). **This is the reference-sweep axis for lift (§15)** — the realistic single dial, and a much stronger baseline than ISF alone. |
| ISF multiplier | `--candidate-sensitivity-multiplier` | Flat scale on the controller's ISF (<1 = more aggressive / dose more). A weaker aggressiveness axis than insulin-needs (corrections only). |
| Basal-rate multiplier | `--candidate-basal-rate-multiplier` | Scale the scheduled basal profile. Changes the belief (delivered basal *and* the forecast's net-basal reference), not just the output — so it reaches fasting/non-meal lows that ISF corrections can't. |
| Manual-bolus mode | `--candidate-manual-bolus-from-recommendation` (**default ON**) · `-rec-scale` | Replace each real manual bolus with the candidate's *own* recommended bolus. **This is the default**, so a hands-on replay does **not** deliver the person's boluses — see the precedence box below. |
| Application factor | `--candidate-application-factor` | Fraction of the computed correction delivered per cycle (Loop default 0.4). **Auto-bolus only, and ignored entirely when GBAF is on** — negative value inherits `--application-factor`. |
| GBAF | `--candidate-gbaf` (+ anchors/factors) | Glucose-based application factor: ramps the app-factor up with BG — aggressive only when high (fidelity-stable on lows). |
| Integral RC | `--candidate-integral-rc` (+ `-clamp`) | Integral retrospective correction (a PID-like term on accumulated forecast error). RC mode is **not** recorded in donor data — infer it per-donor by forecast-match before replaying. |
| Asymmetric IRC | `--candidate-irc-drop-scale / -rise-scale` | Sign-dependent IRC gain — damp the rise response, amplify the drop response (lows-protective). |
| Asymmetric momentum | `--candidate-asymmetric-momentum` | Turns off positive momentum fast on a downtrend. |
| Post-low protector | `--candidate-postlow-suppress / -isf-mult` | After a recent low, lower the forecast / raise ISF (slow-off) to damp the rebound re-dose. |
| Uncertainty cap | `--candidate-uncertainty-cap` (+ `-uncertainty-k`) | A unified dosing ceiling that replaces the application factor and the predicted-min gate. Per cycle, deliver at most the dose whose *worst-case* insulin effect (physical insulin × (1+`k`)) *with maximum basal suspension* still keeps the forecast ≥ a low threshold. `k` is the uncertainty knob (it plays AF's role: hedging the unknown future). Because it caps the dose *level* (not the rate), it does not wind up to 100% of need at a stable high. *(Built 2026-06-10; EvalCore-only, no fork.)* |
| Sensitivity inference | `--candidate-infer-sensitivity` | The fidelity physiology model (§9) — also a research substrate, not only a therapy lever. Tuning: `-max` (cap, default 2.0), `-window-min` (default 30), and the off-by-default smoothers `-smooth-min` / `-smooth-prior`. |
| **Double-low prevention** | `--candidate-sensitive-mode-tau-min / -gain` | An EWMA of recent *negative* discrepancy that raises effective ISF on subsequent cycles — damps re-dosing into the rebound *after* a low. A **leading lift lever** (paired with asymmetric IRC) on Loop datasets. |
| Predictive sens-damp | `--candidate-sens-damp-gain` | Causal sustained-ICE trigger → proactive ISF reduction before a low. |
| Forecast-offset (CSV) | `--candidate-forecast-offset-csv` | Per-step additive offset to the candidate's forecast, from a CSV — a general hook for testing an arbitrary "what Loop believes" shift (the §16 principle: change the controller's inputs, not its output). |
| **OpenAPS engine** | `--candidate-openaps` (+ `-oaps-*`) | Swap the candidate's whole dosing algorithm to oref/OpenAPS instead of Loop. oref preferences go verbatim in `--candidate-oaps-prefs-json` (inline or `@path`); the other `-oaps-*` flags set what is not a preference: DIA (`-oaps-dia`), a dated adjustment-factor schedule (`-oaps-af-csv`), Trio override presets (`-oaps-override-presets`), glucose smoothing (`-oaps-smooth-glucose`), the pump pulse (`-oaps-pump-pulse`) and the SMB caps (`-oaps-max-smb-min`). |
| Sensor cap | `--sensor-cap-mgdl` | Ceiling on the BG the controller sees (default 400 — real sensor behavior). §4. |
| **Overrides** | `--apply-overrides` | Replay the temp overrides (presets, target/ISF/basal/CR scaling) the person actually ran. Deployed Loop applies an **active** override's *target* flat across the whole forecast while ISF/basal/CR revert at the scheduled end — the sim matches that asymmetry. Without this flag, override windows replay as if no override ran. |
| RC decay form | `--legacy-rc-decay` | Step-by-step `decayEffect` as Loop-main computed it before LoopKit#556, for donors whose deployed Loop predates the continuous-quadratic form. |
| **Patient ISF (plant)** | `--patient-isf` | Not an algorithm lever — a **patient** parameter. Sets the simulated body's ISF: `calculated` (default, a flat per-person value from pre-window TDD), a flat number, `schedule` or `controller` (§10). The controller's belief can be swept while the body is held fixed. |
| **Patient insulin model (plant)** | `--patient-insulin-model` | Also a **patient** parameter, not an algorithm lever. The body's pharmacodynamics — how fast insulin acts — set by re-stamping the doses on the plant path (§5). Unset = coupled to the controller's model. |

> [!IMPORTANT]
> **Three manual-bolus modes, and the default is not passthrough.** The branch chain is
> `manualBolusFromRecommendation` → `iobAdjustManualBoluses` → verbatim, first match wins, and
> **both of the first two default to ON at the CLI** (`SimulateCommand.swift`; `EvalConfig`'s own
> defaults differ and are not what a `simulate` run uses). So:
>
> | flags | what the candidate delivers | one hands-off donor, 59 d (42 real boluses, 65 U) |
> |---|---|---|
> | *(default)* | the candidate's own recommended bolus | 65 → **77 U** |
> | `--no-candidate-manual-bolus-from-recommendation` | the real bolus, resized by the IOB difference | 65 → **59 U** |
> | **both** `--no-…-from-recommendation` **and** `--no-candidate-iob-adjust-manual-boluses` | **the real bolus, verbatim** | 65 → **65 U** |
>
> Only the third is passthrough. The second is where `--no-candidate-iob-adjust-manual-boluses`
> appears to "do nothing" on its own: recommendation mode takes precedence, so the flag is
> shadowed rather than broken.
>
> How much the mode matters scales with how much the person boluses by hand: on this hands-off
> donor outcomes are indistinguishable across the three (26–27 crossings below 54 each), but each
> mode rewrites manual insulin in a different direction, so **state the mode beside any hands-on
> result**, and use verbatim for fidelity work.

| Controller insulin model | `--controller-insulin-model` | What the ALGORITHM believes insulin does, for both arms. Works on every data source — unlike `--insulin-type`, which only reaches the Nightscout path and is silently ignored with `--data-dir`. |
| In-progress temp | `--no-clip-in-progress-temp-basal` | Project an in-progress temp basal to its commanded end (what the field's recorded `bgForecast` does) instead of truncating — needed when comparing against recorded forecasts. |

> [!NOTE]
> **oref / Trio fidelity.** Driving the OpenAPS engine *faithfully* (so a Loop-vs-oref comparison is
> real) meant matching Trio's internals: weighted-average TDD (`calculateTDD` with pulse-floored
> temp-basal segments), a time-varying **dynISF adjustment-factor schedule**, named **temp-target
> presets** (latest-wins, incl. Exercise targets), autosens fed a full 24 h pump history, CGM
> dedup-then-smooth (matching Trio Core Data), and running the sim in the **profile's timezone** so
> oref's day-boundary logic lines up. A golden-master oracle runs Trio's actual JS pipeline on raw
> Nightscout data as the reference.

---

## 13. A worked counterfactual

![closed-loop counterfactual example](counterfactual.png)

*Two candidates over the same 2-day real window. The hands-off sanity (ISF×1.0, blue) and an
aggressive ISF×0.70 (red) are each **independent closed-loop trajectories** built on the same ICE
substrate. The aggressive candidate runs lower (more insulin) — buying TIR but flirting with lows.
Note neither tracks the raw CGM (grey): they are *fully automated* counterfactuals (no manual meal
boluses).*

---

## 14. Metrics & scoring

Outcome stats are computed on the counter trajectory after the burn-in and after the
disruption-interval exclusion ([§11](#11-disruption-handling-pump-outages--cgm-gaps)). The headline
metrics, in priority order:

- **TIR** 70–180 mg/dL (maximize)
- **t<54** severe-low time, and **t<70** low time (minimize — heavily weighted; a rise is a serious
  cost weighed against the TIR gain, not an automatic veto)
- t>180, t>250; AUC<70, AUC>180; mean BG
- **IOB-at-crossing-54** (low-danger): `n_cross54`, `iob_cross54_med/mean/p90`,
  `iob_cross54_possum` — the net IOB the candidate carries into its severe lows (see callout below)
- total / net / max per-step dose deltas; `kept_frac` (fraction of samples surviving exclusion)

> [!TIP]
> **IOB-at-crossing-54 — a danger axis t<54 duration can't see.** The more committed insulin a
> candidate carries into a severe low, the more dangerous it is — it drives the low deeper and
> forces more rescue, *even at identical t<54*. Treated `t<54` duration is nearly flat vs
> IOB-at-crossing (rescue carbs truncate the low in real data; the counter-reg floor truncates it in
> sim), so it hides this. The committed insulin shows up instead in **depth/AUC<54** and directly in
> IOB-at-crossing. `score_counterfactual` reports it from the trace's per-step `candidateIOB`;
> `iob_cross54_possum` (∑ positive IOB across all <54 crossings) is the aggregate exposure — it
> scales with both how often the candidate goes low and how much insulin it carries in. Example
> (user1 90 d): a conservative Loop and an aggressive OAPS can both pass on t<54 framing yet differ
> ~5× on possum (8.6 vs 41.7).

Canonical scorer: `loopeval_analysis.scoring.score_counterfactual(trace, outages_csv,
cgm_gaps_csv)` (skips burn-in, applies the interval exclusion). Forecast-quality metrics (OPR/UPR)
are separate and used by the `evaluate` mode.

> [!NOTE]
> **Trace outputs for case studies.** Every `--trace-out` JSON also carries the canonical
> `delivery[]` stream (both arms, basal + bolus, auto vs manual; the candidate side is what the
> candidate's body received, so it equals the field record wherever the body ran on it: burn-in,
> `--cf-identity`, DTR and open loop) and per-step `patientIOBField /
> patientIOBCandidate` — both arms' delivered doses run through one shared patient insulin model, so
> the IOB comparison is fair and independent of any candidate IOB experiment. These feed the
> standard case-study panels (`loopeval_analysis.case_study.plot_case`; see
> [`../CASE_STUDIES.md`](../CASE_STUDIES.md)) — root-cause a surprising outcome number *there* before
> believing it. (The patient-IOB series is diagnostic only; dosing and scoring use the controller's
> `candidateIOB`/`baselineIOB`.)

> [!WARNING]
> **Severe-low metric caveat (sensor artifacts).** Real CGM contains **compression lows** — the
> sensor reads false-low (pegging at the 40 mg/dL floor) when slept on, then snaps back. These are
> physiologically impossible (huge instantaneous drops) and overnight-clustered, and they inflate
> the absolute `t<54`. The RTS smoother removes single-sample noise but not sustained 40-floor
> plateaus. They're common-mode across candidates (so deltas/rankings hold) but the *absolute* lows
> figures should be read with this in mind.

---

## 15. The analysis layer — what you do with the sim

A single (TIR, t<54) point is ambiguous, because most single levers just slide along one common
"aggressiveness" curve. The **lift** framework fits a reference curve from a dense sweep of that
aggressiveness dial, then scores each candidate by its **signed, axis-normalized closest distance
to the reference polyline** — **+** when it sits below-and-to-the-right (more TIR / less t<54 than
the dial reaches), **−** when above-left. Lift ≈ 0 = a slider; lift > 0 = a genuine structural
improvement. (This replaced an older "vertical TIR gap at matched t<54", which blew up wherever the
reference curve runs flat.) Rank a mechanism by the **mean lift over its own sweep**
(`frontier.summarize_mechanisms`), not a single point; plot with `frontier.plot_sweeps`.

> [!WARNING]
![lift analysis](lift_analysis.png)

*Four candidate mechanisms against the insulin-needs reference (ns3, 64 d). Convention: x = TIR
(right = better), **y = t<54 increasing upward (up = worse)**, dotted 1% budget line, **better =
lower-right**. Every line — reference and candidates alike — is swept over the **same** dial,
insulin-needs, on a ×0.05 grid; a candidate has lift where it sits below-right of the grey curve.
**aIRC** (red) holds below the reference from TIR 60 up, buying ~0.2 pp of t<54 at matched TIR
near the top of the band (mean lift +0.012, best +0.042 at ×1.15). **GBAF** (green) is similar
(+0.011). **DLP** (blue) sits above-left almost everywhere — negative lift (−0.009), i.e. worse
than simply turning the dial — and adding it to aIRC drags the pair back to −0.005. The red star
is the real deployment (TIR 55.8 / t<54 0.082); squares mark each sweep's ×1.0 point. Swept over
×0.80–×1.30 (TIR 29–67); the plot starts at ×0.95 because below it every arm sits at t<54 = 0 and
the curves carry no information. Lift figures are quoted as the mean over a mechanism's own sweep,
never a single point.*

#### Which dial the reference sweeps

> [!WARNING]
> **Sweep the insulin-needs dial, not ISF alone.** The reference dial should be
> `--candidate-insulin-needs f` (a Loop preset-style single knob: basal ×f, ISF ÷f, CR ÷f
> together), not `--candidate-sensitivity-multiplier`. The reason is **coverage**: insulin-needs
> moves basal, correction *and* meal dosing, so it already does trivially whatever a candidate
> achieves by "delivering less insulin." ISF-only never touches CR or basal, so a candidate that
> cuts meal boluses or basal looks structurally novel against it when it is not. Measuring a
> "halve the meal boluses" lever against ISF-only showed +0.185 apparent lift that **evaporated to
> +0.036** against insulin-needs — because insulin-needs already scales meal boluses via CR.

![the two dials](dial_choice.png)

*Both dials sweeping the **stock** algorithm on one donor, one 30.5-day window, every other flag
identical — so the only difference is which dial moves. The two meet at ×1.00, where they are the
same config (TIR 86.891 / t<54 0.831 on both, exactly; the generator asserts this). Grey
(insulin-needs) sweeps the whole trade-off space down to TIR 56.6 at t<54 **0.057**. Blue
(ISF-only) is a hook confined to TIR 79–88 that bottoms out at t<54 **0.410** and curls back on
itself: from ×1.05 to ×2.00 — nearly doubling ISF — it buys only 0.797 → 0.410 while TIR stays
pinned. A candidate scored against that blue curve gets credit for reaching lows the dial simply
could not.*

> [!NOTE]
> **How much this matters is donor-dependent — check it rather than assuming it.** The gap above is
> ~7× in the achievable t<54 floor. How much it matters across donors has not yet been measured
> on deployment-faithful exports, so check it rather than assume it. The rule still stands —
> insulin-needs is never the *worse* baseline, and it is the one that covers what candidates
> actually do — but expect "ISF-only floors high" to be a property of donors whose lows are
> basal- and meal-driven, not a universal one. *(The donor plotted is a heavy meal announcer whose
> config is annotated announcer-limited and not curve-validated: its field point sits above the
> automation curve and its sim t<54 reads about twice the field's. Read the shapes and the floor
> ratio, not the absolute values.)*

Beyond the reactive frontier, a **perfect-foresight oracle** (offline optimal dosing given the
known future ICE) bounds the best case: with perfect carb + sensitivity foresight, ~95% TIR at ~0
severe lows is achievable — and the gap to the best causal algorithm is almost entirely a
*forecasting* problem (carbs/sensitivity ~85 min ahead), not a dosing-logic one. A **regret**
analysis (best-causal vs oracle, on the same substrate) localizes that gap by regime.

### 15.1 Episodic (event-windowed) evaluation

The lift, oracle, and regret analyses above all score the **whole trace**. A complementary view
asks a narrower, more faithful question: *how well does a candidate handle one specific unannounced
meal?* This exists because a whole-trace hands-off counterfactual drifts away from the paired
pro-regulatory human behaviour (the manual boluses and rescue carbs the person actually took) — the
further the counter diverges from reality, the more it enters a contradictory-action space and the
less the comparison means. The episodic eval keeps each counterfactual **anchored to reality** and
isolates one meal at a time.

- **Detect** a real unannounced rise: ≥ 40 mg/dL within 90 min, with *no* manual bolus or carb
  entry in [−45, +15] min around onset *T*. (Validate carb loading via `entryDate`/`startDate` — a
  detector that reads `created_at` silently loads zero carbs and mislabels announced meals as
  unannounced.)
- **Window**: the candidate takes over dosing a couple hours *before* onset (`cfActive = T−2h`), so
  the IOB it carries into the meal is its *own* run-up decision, not the real Loop's. The real
  boluses/carbs are otherwise kept, and divergence is bounded to the single event.
- **Score by AUC, not peak**, over a fixed `[T−2h, T+8h]` horizon: **AUC>180** (the hyperglycemic
  burden the meal creates) and **AUC<70** (the hypo cost). Peak is misleading — a candidate can
  blunt the first peak yet, via an induced low → rebound, raise the *total* time-above-180. 8 h
  exceeds insulin DIA past the meal-response dosing (candidate-induced lows land at ~5–8 h). It is a
  **fixed window, not a recovery-detected endpoint**: overlapping grazing meals make a clean
  "recovered" moment ill-defined, and a fair ΔAUC needs both arms scored over a common span.
- **Reference**: the real *deployed* Loop sits at ΔAUC>180 = 0 by construction; its absolute AUC<70
  is plotted as a star, so you can see which candidates beat ground-truth on each axis.
- The counter-reg floor is deliberately **off** here ([§8](#8-counter-regulation-floor-a-rescue-carb-proxy)),
  so candidate-induced deep lows are counted un-truncated.

> [!TIP]
> **What it found — the benchmark brackets the value of meal foresight.** On a *heavy*
> meal-announcer, the deployed Loop is already on the meal-handling frontier and no candidate
> Pareto-beats it (the human supplies the foresight). On a *minimal* announcer, the deployed Loop
> badly under-doses unannounced rises, so candidates can cut large amounts of hyperglycemia
> (ΔAUC>180 down to −100+) — but only by dosing harder into the meal and accepting more lows (the §1
> "dose-more-into-a-low" axis). So the two datasets bracket exactly how much of the causal-vs-oracle
> gap is meal-announcement. *(Scripts: `runs/2026-06-10-unann-*-runup/`; `plot_auc.py`.)*

---

## 16. Methodological principles & traps

- **Change the controller's inputs, not its output.** Loop is a feedback controller: a rule that cuts
  the dose Loop just chose gets compensated next cycle (Loop's forecast still says "high"). Effective
  changes alter what Loop *believes* (forecast / ISF) or what it *aims for* (target, as the runway
  does), not what it *does*.
- **The suspend wall.** At the moment of most lows, Loop is already fully suspended (0 U/hr) — there
  is nothing left to cut. Real-time "reduce dose now" rules find the IOB already committed. Hypo
  prevention must act *earlier* (before the IOB pipeline crosses), or it needs foresight.
- **Hole/excess are forecast-residual diagnostics**, not dose deltas to apply directly.
- **DIA-boundary effects**: decayed doses still contribute their asymptotic glucose effect forever —
  accumulate, don't truncate at DIA.
- **Net-basal data traps**: a sparse temp-basal timeline with `.fillna(0)` mislabels scheduled basal
  as suspend; use the effective-delivery helper for TDD/rate.
- **bench TIR is diagnostic only** — it's a linearization, not closed-loop evidence.
- **A replay that doesn't match its own field is almost always being fed the wrong inputs.**
  At deployed config with verbatim boluses, one donor's replay moved like this as inputs were
  corrected, one step at a time:

  | | TIR | t<54 | crossings < 54 | within 5 mg/dL of field |
  |---|---|---|---|---|
  | field | 68.0 | 0.48 | 26 | — |
  | stale export (pre-`e128da3`) | 74.0 | 1.85 | 130 | 22% |
  | current export | 69.2 | 0.59 | 40 | 70% |
  | + the donor's class-1 flags | 67.3 | 0.46 | 26 | 88% |
  | + pump errors as failed commands | **68.0** | **0.46** | **25** | **95%** |

  The stale export had kept HealthKit mirrors of boluses, which carry no automatic flag, so 3,025
  of Loop's own automatic boluses were replayed as *manual* — the field loop's corrections injected
  on top of the candidate's own, producing lows a few hours after every field high. That looked
  exactly like physiology. Check the export's `_export_manifest.json` `data_version` against the
  ETL's before trusting any replay, and pass the donor's emulation flags from `PRIVATE.md`. A
  glucose floor is never the fix for excess low *counts*: it changes a low's depth and duration,
  not how often one starts.
- **Compare the counter to the reading it actually used.** Counter points sit on the decision-time
  grid and hold the latest CGM reading at or before them; matching them to the *nearest* reading
  instead manufactures gaps of up to 73 mg/dL around fast moves (and made a perfect identity read
  as 14 breaks). Align backward.

---

## 17. Validation

- **Identity sim (mandatory after any sim change):** identical baseline and candidate configs ⇒
  Δdose ≈ 0 at every step and counter ≡ baseline. A failed identity test invalidates everything
  downstream; the sim has had identity-breaking bugs before (asymmetric prediction paths; a CF
  dose-type bug; a float-cancellation in the fidelity formula).
- **Field validation:** on the period the device demonstrably ran a given algorithm (e.g. IRC), the
  sim — configured to match — should reproduce the actual field stats. The fidelity model reproduces
  the real low time there, where the plain sim under-counts it.
- **Cross-user field validation (2026-06-07):** with real user boluses passed through (so dosing
  tracks the field), the sim's time-low matches the real record closely on the cleanest dataset, and
  the residual gap on a sparser-announcing user is attributable to dosing character, not the
  physiology model — confirming raw per-step `m` as the faithful default (§9). Replicated on a second
  person.
- **Replay fidelity is checked per-dataset, in two ordered steps** (the current bar — see
  [`../agents/verification.md`](../agents/verification.md)): first the DTR **forecasts** must match
  the field's recorded `bgForecast` within a few mg/dL *worst-case, not on average*; only once that
  holds does a **dosing** comparison to ≤0.05 U / U-hr mean anything. A dose match on top of a
  mismatched forecast is a coincidence, not fidelity.

> [!WARNING]
> **The two outcome-level validations above are dated, and input-fidelity fixes have landed since.**
> They were measured 2026-06-07. These corrections to the data path and forecast assembly came
> afterward, and each one moved replayed dosing or forecasts on affected donors:
> `d19d903` momentum window now-anchoring · `fcd3032` a dosing-forecast flag that was silently
> ignored · `ca8ac05` + `ce8d4fe` two override-handling errors · `cc56f55` carb `absorptionTime`
> dropped by HealthKit-mirror dedup · `92fafda` basal dedup / phantom basal.
> Treat the 2026-06-07 numbers as the method's demonstrated form, not as current standing on any
> given donor: **re-run the identity check and the per-dataset forecast match before quoting
> fidelity, and re-run any sweep whose evidence predates these fixes.**
- **Full-range, not cherry-picked windows:** single-window wins frequently vanish under the full
  date range.
- **Cross-user, not single-user:** a finding on one person (e.g. "smoothing helps") can reverse on a
  second — rankings of structural changes transfer better than absolute numbers. Check both.

---

## 18. Parameter reference

| Parameter | Default | Meaning |
|---|---|---|
| eval step | 5 min | Grid + decision cadence |
| eval warm-up | 16 h (= `insulinLookbackHours`; no CLI flag) | Real-pump replay before `evalStart`; **not** movable via `--insulin-lookback-hours` (§7) |
| CF burn-in | 6 h | Further real-pump warm-up after `evalStart` before CF divergence — **total dead time from `--start` is 22 h** (§7) |
| insulin model | RAPID_ACTING_ADULT (RA) | DIA 6 h, peak 75 min, 10 min delay. RA vs URA differ in PEAK, not DIA (§5) |
| patient insulin model | = controller's (coupled) | `--patient-insulin-model` sets the body's curve independently (§10) |
| controller insulin model | therapy timeline | `--controller-insulin-model` overrides it on any data source; `--insulin-type` is ignored under `--data-dir` |
| kalman smoothing | ON | RTS-smoothed substrate (`--no-kalman` = raw) |
| low response | **trigger + insulin scaling + SG 0.008 (ON)** | Per-person once-per-approach defense, insulin effect × min(1, (G/mean)²), glucose effectiveness, all differenced vs real (§8a). `--low-response curve` = the v3 body; `static` = the frozen body |
| counter-reg | **off** (ignored under the default curve); under `static`, onset 0 unless set, gain 0.2 / max 6.0 | Glucose-defense velocity, **differenced vs real & gated on counter<onset** (§8) |
| manual-bolus mode | **recommendation (ON)** | The candidate's own recommendation replaces each real bolus. Verbatim passthrough needs BOTH `--no-candidate-manual-bolus-from-recommendation` and `--no-candidate-iob-adjust-manual-boluses` (§12) |
| sensitivity infer | window 30 min · m_max 2.0 · raw (no smoothing) | Fidelity model (§9), off by default; raw per-step `m` is the field-validated default |
| sensor cap | 400 mg/dL | Ceiling on BG the controller sees (§4); `--sensor-cap-mgdl` |
| dosing engine | Loop | Pluggable; `--candidate-openaps` swaps in oref/OpenAPS (§1, §12) |
| CGM stale guard | **0 = off** | `--cgm-stale-guard-min`; only runs when > 0. Deployed Loop's own value is 5 min — pass it explicitly to emulate that |
| CF gap re-anchor | 30 min | Resync the counter to real CGM across longer gaps, **carrying any divergence > 10 mg/dL** across (§11) |
| scoring exclusion | post_hours 0 | Disruption interval only, not recovery (§11) |

---

*LoopEval closed-loop simulator — technical guide. **Living document.** Graphs generated from real
user data; regenerate with `make_guide_assets.py`. Lives in the LoopEval repo
(`docs/simulator-guide/`) so it versions with the evaluator.*
