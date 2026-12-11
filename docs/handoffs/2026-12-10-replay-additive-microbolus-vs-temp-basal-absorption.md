# Micro-boluses vs temp basal: what the absorption literature says (research → replay, additive)

From research, 2026-12-10, for TIDEPOOL-221. The question: every simulator predicts that switching Loop from temp
basal to automatic boluses changes t<70 by about 2 points at the same total insulin, while the field shows about
0.1. Is there evidence that the body turns that timing difference into glucose?

Labels: [measured] (numbers in the paper), [model] (in-silico result), [hyp] (ours, untested).

**The answer:** no. At pump-scale doses the literature finds no PK or PD difference between frequent small boluses and
an equal-unit infusion, and no dose-size effect below a few units. The ~2-point effect is therefore not in the
physiology. It must come from what differs between the two arms inside our simulators: when the controller gives the
insulin, and how a body or a frozen residual responds to that. The field's 0.1 is what the literature would predict.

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
- **So any timing difference reaches glucose filtered by a ~1 h absorption kernel.** A shift of part of a dose by
  ≤ 30 min, which is the most an automatic bolus does relative to a 30-min temp, is mostly smoothed away.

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

Since the body can't tell the two patterns apart at equal units and similar timing, look for the 2 points in:

- **Insulin timing relative to glucose, not the absorption physics.** Automatic bolusing front-loads insulin while
  glucose rises. A counterfactual whose residual or body does not respond to the earlier insulin (frozen ICE, or
  behavior copied from the field) will turn an earlier dose into a deeper later dip.
- **Whether the arms really give equal units in each 1–3 h window.** Equal totals over a day can hide timing
  differences much larger than 30 min, for example insulin moved from after meals to during meals.
- **Whether delivery is modeled the same way in both arms.** A temp basal must also be delivered as pulses, through
  the same insulin curve, and with the same truncation as an auto-bolus in replay and additive.

A quick test: run each body on a matched pair of delivery traces with the same units in every 30-min block but
different spacing within it. The literature says Δt<70 should come out about 0. If it doesn't, the simulator
amplifies sub-hour timing. If it does, the 2 points come from larger timing shifts made by the controller.

## Sources

- Jahn 2013, pump dose timing: https://pmc.ncbi.nlm.nih.gov/articles/PMC3879767
- Chan 2008, pulse period model: https://doi.org/10.1177/193229680800200516
- Ihlo 2011, hourly SC bolus vs CSII vs IV: https://pmc.ncbi.nlm.nih.gov/articles/PMC3045247
- Heinemann 2009, basal-change clamp: https://pmc.ncbi.nlm.nih.gov/articles/PMC2713639
- Gagnon-Auger 2010, dose-dependent delay: https://pmc.ncbi.nlm.nih.gov/articles/PMC2992178
- Mader 2013, dispersed injection: https://pmc.ncbi.nlm.nih.gov/articles/PMC3609526
- AAPS SMB documentation: https://androidaps.readthedocs.io/en/latest/DailyLifeWithAaps/KeyAapsFeatures.html
- Loop observational study: https://pmc.ncbi.nlm.nih.gov/articles/PMC8080906
