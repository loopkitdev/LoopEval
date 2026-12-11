# Micro-boluses vs temp basal: what the absorption literature says (research → replay, additive)

From research, 2026-12-10, for TIDEPOOL-221. The question: every simulator predicts that switching Loop from temp
basal to automatic boluses changes t<70 by about 2 points at the same total insulin, while the field shows about
0.1. Is there evidence that the body turns that timing difference into glucose?

Labels: [measured] (numbers in the paper), [model] (in-silico result), [hyp] (ours, untested).

**The answer:** not in how the body handles the dose. At pump-scale doses the literature finds no PK or PD
difference between frequent small boluses and an equal-unit infusion, and no dose-size effect below a few units.
**But Loop's automatic bolus is not an equal-timing substitute for its temp basal.** It gives 40% of a correction at
once, where a temp gives about 17% per cycle, so insulin is committed tens of minutes earlier (table in §1). Any
difference between the arms therefore comes from control dynamics: earlier, irreversible insulin when the forecast
later turns out too high. The literature cannot say whether that is worth 2 points or 0.1. That is a question about
the simulators against the field.

## 1. Frequent small boluses vs an equal temp-basal rate

- **Pumps already deliver basal as boluses.** A temp basal is pulses: 0.025 U about every 3 min on durable pumps, and
  0.05 U about every 6 min on patch pumps at 0.5 U/h (Jahn 2013, doi:10.1177/193229681300700425) [measured, bench].
  So "temp basal vs auto-bolus" at the tissue is a question of when, within tens of minutes, the same units arrive.
- **Spacing under 15 min doesn't matter in the model.** Simulated lispro pulses at periods of 1–60 min produced
  plasma-insulin oscillations that were not significant against the day's variation for any period under 15 min
  (Chan 2008, doi:10.1177/193229680800200516) [model].
- **Hourly boluses matched continuous infusion in people.** When the basal rate was doubled, hourly SC bolus
  injections, continuous SC infusion and IV infusion gave no clinically relevant difference in serum aspart or GIR
  time courses. GIR rose to about 4 mg/kg/min by 7 h in all three, and clearance did not differ (Ihlo 2011,
  doi:10.1177/193229681100500117; n = 10, exploratory) [measured]. The authors saw no benefit from a higher pump
  stroke frequency.
- **Infusion changes act slowly.** After a basal change, insulin rises within 15–30 min, GIR moves within 30–60 min,
  and a new metabolic steady state takes 2.5–4 h at changes of 0.5–1.0 U/h (Heinemann 2009, doi:10.2337/dc09-0595;
  n = 10, clamp) [measured].
- **So the body responds to when the units arrive, not to whether they come as a bolus or a temp.** It sees any
  difference in timing through a ~1 h absorption kernel.

**Loop's two strategies do not deliver on the same schedule.** In LoopAlgorithm, an automatic bolus gives 40% of the
needed correction now (`defaultBolusPartialApplicationFactor = 0.4`). A temp basal spreads the same correction over
30 min (`tempBasalDuration`), so about 1/6 of it arrives in the first 5 min. Loop recomputes every cycle from what is
still needed. For a standing correction that the forecast keeps asking for [derived, our arithmetic]:

| | Automatic bolus | Temp basal |
|---|---|---|
| Share of the outstanding correction given per 5-min cycle | 40% | ~17% |
| Half delivered | ~7 min | ~19 min |
| 90% delivered | ~23 min | ~63 min |

The max basal rate caps the temp, and a forecast that changes between cycles changes the numbers. The gap of tens of
minutes is comparable to the absorption kernel, so the kernel does not smooth it away. What matters is commitment:
- once a bolus is delivered, it cannot be withdrawn;
- a temp can be cut when the forecast turns, so the rest of its correction is never given.

## 2. Dose size, depot size and surface area

- **Dose size matters only at large doses, and mainly in obesity.**
  - Lispro's time to peak concentration and to peak GIR was unchanged at 10 U. It was delayed in a dose-related way
    at 30 and 50 U in obese type 2 (r² 0.51 and 0.76), where adipose blood flow was 64% lower (Gagnon-Auger 2010,
    doi:10.2337/dc10-1126; n = 7 vs 6 lean) [measured].
  - Analog exposure is close to dose-proportional across 10–120 U (lispro AUC ∝ dose^1.08) [measured, from a
    Technosphere comparison; Springer, doi:10.1007/s40262-021-01084-0].
- **Depot geometry: smaller depots absorb faster, but the effect only shows early.** Nine 2 IU injections against
  one 18 IU injection of aspart in a clamp (12 C-peptide-negative type 1; Mader 2013, doi:10.2337/dc12-1319)
  [measured]:
  - micro-CT showed 1.8× the surface-to-volume ratio for the dispersed depots;
  - time to peak GIR was 68 vs 127 min, and time to 50% of peak GIR 38 vs 49 min;
  - GIR AUC over the first 60 min was 219 vs 137;
  - but total GIR AUC over 8 h was similar (1,361 vs 1,565, p = 0.08).
- **For 0.05–0.5 U doses this works in the opposite direction to a low-side penalty** [hyp]. Micro-boluses and basal
  pulses are both tiny depots with high surface area, so neither has a slow-absorption tail that a larger depot would.
  No study isolates the 0.05–0.5 U range directly.

## 3. Does micro-dosing differ pharmacodynamically from basal?

- **No clamp compares an SMB-like pattern with an equal temp basal.** The nearest is Ihlo 2011 (hourly boluses ≈
  infusion), which found no meaningful difference.
- **No clinical study reports a strategy split with TBR, as far as we found.** That covers SMB vs temp basal in
  oref/AAPS/Trio, Loop automatic bolus vs temp basal, and Control-IQ's hourly automatic corrections.
  - The AAPS/oref1 documentation claims SMBs bring glucose down faster than temp basals, with zero temps used more
    [claimed, no data].
  - The Loop observational study (558 people, TIR 67 → 73%; doi via PMC8080906) did not split by strategy.
- **IV pulsatility results don't transfer.** Pulsatile IV insulin's advantage depends on plasma oscillations, and SC
  absorption removes those at pulse periods under 15 min (Chan 2008) [model].

## What this means for the simulators [hyp]

The front-loading is real and the simulators run the same controller, so they should reproduce it. The question is
whether they turn it into lows more readily than real people do. Places to look:

- **What happens when a correction turns out unneeded.** The front-loading costs lows only when the forecast is too
  high and glucose turns. A frozen residual (ICE) or field behavior copied into the counterfactual does not respond
  to the extra committed insulin. In the field, people see the fall and eat earlier, and the low-side trigger sits
  near 79 (low-overstatement handoff, item 2). If replay lacks that response, it will overstate this strategy's lows
  for the same reason it overstates lows from settings edits.
- **Whether the field switch is a clean comparison.** People who turn on automatic bolus may change settings or
  behavior at the same time. Before trusting 0.1, check that the switchers' delivered-insulin timing actually shows
  the front-loading.
- **Whether delivery is modeled the same way in both arms.** A temp basal must also be delivered as pulses, through
  the same insulin curve, and with the same truncation as an auto-bolus in replay and additive.

Two checks:
1. **In the field:** for strategy switchers, measure the time from a correction recommendation to 50% and 90% of it
   delivered, before and after the switch. The table above predicts about 19 → 7 min and 63 → 23 min. If the field
   shows that shift but t<70 doesn't move, the bodies, not the controller, make the 2 points.
2. **In each simulator:** split the arms' Δt<70 into lows that follow a correction the forecast later reversed
   and all other lows. The commitment mechanism predicts the excess sits in the first group. Comparing those lows'
   rescue timing against the field shows whether the missing defense is the cause.

## Sources

- Jahn 2013, pump dose timing: https://pmc.ncbi.nlm.nih.gov/articles/PMC3879767
- Chan 2008, pulse period model: https://doi.org/10.1177/193229680800200516
- Ihlo 2011, hourly SC bolus vs CSII vs IV: https://pmc.ncbi.nlm.nih.gov/articles/PMC3045247
- Heinemann 2009, basal-change clamp: https://pmc.ncbi.nlm.nih.gov/articles/PMC2713639
- Gagnon-Auger 2010, dose-dependent delay: https://pmc.ncbi.nlm.nih.gov/articles/PMC2992178
- Mader 2013, dispersed injection: https://pmc.ncbi.nlm.nih.gov/articles/PMC3609526
- AAPS SMB documentation: https://androidaps.readthedocs.io/en/latest/DailyLifeWithAaps/KeyAapsFeatures.html
- Loop observational study: https://pmc.ncbi.nlm.nih.gov/articles/PMC8080906
