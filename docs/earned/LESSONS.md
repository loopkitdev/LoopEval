# Lessons — earned

Numbered, newest last. Negative results, method traps, bars changed and why.

1. **"Within the person's own range" is a coin flip for a perfect model (2026-12-10).** If a model's
   period is exchangeable with the person's real periods, |model − held| ≤ |early − held| holds for
   about 50% of people, so a pass bar of "≥ 80% of people within their own range" fails a perfect
   model. The individual bar is the gap ratio instead (`c2st.gap_ratio`: median |model − held| ÷
   median |early − held|, 1.0 = as good as another real period), with `share_within` reported
   beside it against its 0.5 reference.

2. **A stand-in controller can't screen body rungs (2026-12-10).** A simplified Loop in Python
   (temp basal, momentum, IOB; later with the person's manual boluses and an autobolus mode), fed
   each pilot person's own measured ICE over their held-out half, missed the field by gap ratios of
   3–17: mean +13 mg/dL, SD +28, t<70 +8 points, at matched total insulin (ratio 1.00). A controller
   that doses differently from the deployed one meets a frozen disturbance that already contains
   the field's rescues and meal timing, and diverges. Body rungs therefore run through LoopEval
   with each donor's deployed config (`earned.plant`, gen.py's `donor_flags`). The stand-in lives
   on in `runs/2026-12-10-earned-harness/` only.
3. **Within-person floor (2026-12-10, pilot, 183 people, halves of ~64 days).** A classifier on day
   windows can't tell a person's early half from their held-out half (AUC 0.515). A single statistic
   separates them at a mean |AUC − 0.5| of about 0.09–0.10. These are the floors for the
   two-sample test.

4. **In closed loop, behavior coupling is the first rung the data forces (2026-12-10; 30 pilot
   donors, held-out last 28 days, deployed config, `runs/2026-12-10-earned-rungs/`).**
   - *Harness:* gross ICE replayed through LoopEval with the person's real entries and boluses (Rg)
     sits within natural variation on the body of the distribution (gap ratios 0.35–0.63, mean
     −0.5 mg/dL) but overstates lows (t<70 +1.45, t<54 +1.2): replay's open low-tail problem
     (TIDEPOOL-221), so low-side rung results are read against Rg as well as the field.
   - *Folding behavior into a net disturbance (R) fails its own replay* (mean −17, t<70 +7): the
     disturbance carries the drop from a bolus Loop never sees, so Loop doses into the meal on top.
     Behavior stays an observed input.
   - *B0–B2 on gross ICE with real behavior crash* (t<70 +11 to +19): the person's boluses land on a
     disturbance with no meals in it. The next mechanism is the coupling of disturbance to the
     person's observed actions, ahead of the higher-order observational statistics.

5. **The low response is the second earned mechanism; symmetric noise is not the third (2026-12-10,
   same bed).** Fitted from ICE in the 2 h after the field's own downward crossings of 70 (taken from
   the step after the crossing: the crossing step holds the fall itself), fired by the model's own
   CGM. B0 + event kernels + low response (B0gel) is within about 1 point of the harness replay on
   lows: t<70 +2.4 / t<54 +1.6 against Rg's +1.45 / +1.2. TIR +1.8, mean −7. Adding symmetric
   Gaussian noise on top fails every time (B1, B2a, and B2r, an AR(1) on the residual after the
   kernels): t<70 +13, because the residual (15-min SD 63 mg/dL/h, phi 0.75 per 5 min) still
   holds the unannounced meals, which are one-signed pulses. The next mechanism is a positive pulse
   process for unannounced rises, with only a small symmetric remainder.
