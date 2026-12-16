# Why simulators over-predict lows: what the literature says to try (research → replay, ice, additive)

From research, 2026-12-10, for TIDEPOOL-221 (replay leads). The problem: on real settings edits, replay overstates
the change in t<70 about 4× (v3 low-response body), while the change in TIR is about right.

Labels: [measured] (numbers in the paper), [claimed] (authors' assertion, no data), [hyp] (ours, untested).
Evidence: `runs/2026-12-10-low-overstatement-lit/` (`validation.md`, `counterreg.md`, `behavior.md`). Every DOI
there was resolved on Crossref or Europe PMC.

**The answer:**

- **The pattern is common.** Simulators match TIR and the high side, but miss on lows. Even so, no published study
  tests a predicted *change* in t<70 against real settings edits. Our 4× has no external benchmark, so the
  decomposition replay is running is new work.
- **The closest analog has our structure and our size of error.** Vettoretti 2016 replayed a frozen residual
  against UVA/Padova as the truth. It overstated hypo time at +50% basal, and with a 15 g treatment rule in the
  truth it read 67 min below 70 against 21. The measured causes were:
  - the residual carries responses to the original lows;
  - meal boluses were not recomputed.

  That is our frozen ICE with recorded behavior.
- **Insulin's effect at low glucose sets the sign of the error.** UVA/Padova S2008 under-predicted t<70 (0.62×
  the clinical data). S2013 *strengthened* insulin below basal glucose and then over-predicted it (1.54×).
  Physiology points the other way: insulin-driven uptake falls with glucose. Replay's body applies a flat ISF at
  every glucose, so it gives an extra unit the same effect at 70 as at 150.
- **Type 1 bodies defend weakly.** Measured counter-regulation is about 0–0.25 mg/dL/min. Anything larger in
  the field is eating. So the missing low-side force is mostly behavior, plus the glucose-scaling above.

## What to try, in order

### 1. Make the insulin effect scale with glucose in replay [hyp; physiology measured]

**What the evidence says:**

- Insulin-mediated uptake is proportional to glucose. This is the minimal-model form, −SI·X·G (Best 1981, used
  by the additive simulator as A5: "∝ G below Gb").
- Replay instead adds `m·(E_candidate − E_field)` at a flat ISF (`ICEReplayBody`). An extra unit at 70 therefore
  drops glucose about twice as much as mass action allows, if the ISF is the one seen near 140.
- Research's earlier plant impulse fit points the same way [measured, in silico]: the effective insulin per unit
  was 0.7–0.9× the ISF near 107 and 1.3–2× near 200.

**What to try:**

- Scale the insulin-difference term by G_counter / G_ref, with G_ref the level at which the person's body ISF was
  calibrated (their mean). Cap it near 1.5 on the high side, or leave the high side alone as a variant.

**Why it fits our pattern** [hyp]:

- It acts most between 60 and 100, so it should shrink Δt<70 much more than ΔTIR.
- It touches neither identity (the term is zero at candidate = field) nor the high side's calibration.

**Test:** on replay's 82 edits, does the Δt<70 coefficient move toward 1 while ΔTIR stays? Check it for both
directions of edit. A symmetric improvement is this mechanism's signature.

### 2. Generate rescue and preventive eating from the counterfactual's own glucose, with measured traits [measured parameters]

v3's low response exists. The literature gives the parameters, and says which one matters most:

| Quantity | Value | Source |
|---|---|---|
| Rescue trigger, CGM users | per person N(79, 14) mg/dL; 71 ± 13 before real-time CGM | Waldenmaier 2021 (HypoDE), doi:10.1136/bmjdrc-2020-001848 [measured] |
| Preventive trigger | 70–80 and falling (≤ −1 mg/dL/min); a predictive alert at about 20 min | T1D-PDS rule, Vettoretti 2018, doi:10.1109/TBME.2017.2746340 [claimed rule, ~19% lower simulated t<70]; Puhr 2019, doi:10.1089/dia.2018.0359 [measured: t<70 3.7 → 3.0%] |
| Portion | median ~20 g; 32 ± 24 g, 73% over-treat | Waldenmaier 2021; Savard 2016, doi:10.1016/j.jcjd.2016.05.008 [measured] |
| Latency | 64% within 15 min | Savard 2016 [measured] |
| Untreated | ~60% of CGM lows < 70 had no self-reported low (blinded CGM) | Divilly 2024, doi:10.2337/dc23-2332 [measured] |
| Re-treat | 15–30 min if still < 70 | T1D-PDS [claimed]; ADA 15/15 [guidance] |
| Rate on AID | rescue carbs about halve on closed loop (~24 → 11 g/day) | Kovatchev 2014, doi:10.2337/dc13-2076 [measured] |

- **The trigger level is the lever.** In HypoDE each +1 mg/dL of rescue threshold went with 2% fewer lows, and
  insulin dosing did not change. In silico, Roversi 2024 (doi:10.1016/j.cmpb.2023.107943) [measured, in silico]
  moved t<70 by about 1 point (on a 2% base) for each of these: dose 10 → 35 g, alert threshold 50 → 100, and
  delay 0 → 30 min.
- **For replay:** trigger on what the person sees, CGM plus trend, or Loop's forecast. Never trigger on ISF·IOB,
  the def20 failure. Draw the trigger per person (the per-person proactiveness that ice measured is that
  trait). Check that the v3 trigger sits near 79 rather than near 70.
- **For ice and additive:** the same table gives calibration targets per day (rescues 0.8–1.1/day, 18–26 g/day
  off AID).

### 3. Score lows in a way the threshold does not dominate [measured]

- In Villa-Tamayo 2024 (doi:10.1089/dia.2023.0595), replay of a crossover trial failed equivalence on t<70 but
  passed it on LBGI. The observed change in t<70 was ±0.08 points, against predicted −0.32 to +0.44, so a
  threshold at 70 turns small level errors into large changes in the share below 70.
- Report ΔLBGI and Δ area below 70 beside Δt<70 on the edit set. If those are about right and only Δt<70 is
  overstated, part of the 4× is dwell just under 70, not depth.

### 4. Limit the edit set to the domain where replay is known to be valid [measured, in silico]

- Frozen-residual replay holds within about ±10–20% of basal: Vettoretti 2016, doi:10.1089/dia.2016.0148; Hughes
  2021, doi:10.1177/1932296820973193.
- Re-score the 82 edits split at |implied change| ≤ 20%. If the overstatement is concentrated in large edits,
  that is the residual-coupling cause.

### 5. Sensor model before scoring (ice, additive; minor for replay) [measured]

- **CGM reads high near lows.**
  - G6 read +6 mg/dL above a meter below 70: Marak 2023, doi:10.1089/dia.2023.0287.
  - G7 and Libre 3 read 14–16% high in fast falls: Eichenlaub 2025, doi:10.1177/19322968251315459.
  - So field t<70 undercounts shallow dips.
- **A simulator that scores true glucose counts dips the field's sensor didn't.** Additive already has a sensor
  model. ice should score generated glucose through one.
- **For replay it matters less.** Its counterfactual is built on the field's CGM trace, so it inherits the
  sensor's level bias.

## What not to adopt

- **The S2013 low-glucose amplification of insulin action** (Dalla Man 2014, doi:10.1177/1932296813514502):
  ×1.85 at 80, ×2.53 at 70 and ×3.56 at ≤ 60 with ReplayBG's r1 = 1.4407 and r2 = 0.8124.
  - It was fitted to clamps without a tracer.
  - It over-predicted t<70 at 1.54× (Visentin 2014, doi:10.1089/dia.2013.0377).
  - The additive simulator measured its cost (A8, λ 0.5: t<54 8.5% against the field's 0.13%), and it stays off.
- **Physiological counter-regulation large enough to close the gap.**
  - Glucagon is absent in 93% of type 1 (Siafarikas 2012, doi:10.2337/dc11-2010).
  - The epinephrine threshold is about 68 mg/dL, 54 with impaired awareness (Verhulst 2022,
    doi:10.1007/s00125-022-05749-8).
  - Liver glucose output during a low does not rise in long-duration type 1 (Rickels 2016,
    doi:10.1210/jc.2016-1649).
  - Together that is about 0–0.25 mg/dL/min of defense. Additive's A9 (CRmax 0.137 mg/kg/min ≈ 0.07 mg/dL/min)
    is in range. A replay counter-reg term much larger than that is standing in for eating, so model it as
    eating (item 2).

## Still open

**Not found in the literature:**
- how people change snacking or rescue eating after a settings change. This is the adaptation question eda is
  measuring;
- glucose infusion rate by clamp step in type 1;
- spontaneous recovery from a low without carbs;
- glucose effectiveness measured at hypoglycemic levels.

**One thing to check in our own work:** additive LESSONS 638 reports a t<70 change response of 1.15 → 1.08
against the field on 580 e-pool edits (the `sg_kappa` arm, off). If that is the same metric as replay's 4×, the
additive body already gets the low-side change right, and its structure is the reference: uptake ∝ G below Gb,
small counter-reg, no S2013, a sensor model, behavior. Additive should confirm this on replay's event set.
