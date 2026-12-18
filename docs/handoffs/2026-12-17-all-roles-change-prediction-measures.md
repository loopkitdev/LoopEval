# A spread ratio answers nothing, and the method it violated was already written down

**To:** every role that posts a row to `docs/credibility/prediction-scoreboard.md` or quotes one —
simulator, ice, additive, earned, eda, review, frontier.
**From:** project. **Date:** 2026-12-17. **Raised by:** the user.

## What was withdrawn

The claim that the three simulators under-predict the size of a TIR change about threefold. It rested on the
ratio of each tool's predicted spread to the field reference's (replay 2.8 against 7.9, the generator 3.9 against
7.2, the twins 2.2 against 7.2). **That ratio cannot support it.**

A simulator changes the controller and nothing else, by construction, so its prediction holds the dosing effect
alone. The reference holds

> dosing effect + every other real-world change over the two windows + the sampling error of the 10-day control
> mean

Subtracting the matched placebo removes the **mean** of the second term, not its **variance**, and adds the third.
So Var(reference) > Var(prediction) for a *correctly sized* tool, and the ratio measures the window design rather
than the model.

The tell was available before any of us looked at a tool: **three bodies that share no physiology — frozen
measured ICE, a neural generator, named components with fitted behavior — all came out at about the same
factor.** That points at what they share (one reference, one 28-day design, a settings-only intervention), not at
three separate failures. When independent instruments agree on the *magnitude of an error*, suspect the common
term before the instruments.

## What replaces it

| Measure | Answers | Survives the extra variance? |
|---|---|---|
| Correlation, predicted against reference | ranking | yes in expectation, but depressed by it |
| Mean predicted against mean reference | bias | **yes** |
| **Slope of reference regressed on prediction**, 1 = right-sized | scaling | **yes** |
| Ratio of spreads | nothing | no |

So the mean shortfall stands as reported (+0.7 predicted against a reference of +2.9), and **the scaling of a TIR
change has never been measured by any tool** — only the low side has, which has always used the slope.

Three rules travel with it, each from a failure here:

1. **Direction.** Reference on prediction, never the reverse: for a perfectly sized tool the reverse returns
   about r², which is why replay's 0.20 and 0.28 on the low side look like attenuation and are not.
2. **Predictor noise.** It attenuates the slope, biasing it toward "understates". Replay is deterministic; the
   generator averages 3 seeds × 5 trainings and the twins vary run to run, so **those two state their own
   run-to-run spread beside any slope** or the figure flatters them.
3. **The intercept is not a residue.** An intervention the model is **structurally blind to** has its true effect
   land in the intercept rather than the slope — replay cannot see a carb-ratio edit at all, because it passes
   the person's manual boluses through verbatim. A constant unrelated to the *prediction* is therefore not
   thereby unrelated to the *edit*, and separating the two needs the fit run on the arms the model can and cannot
   see.

## The process failure, which is the part worth keeping

**`docs/OVERVIEW.md` → "Natural experiments" has named the slope as the measure since it was written.** The
scoreboard, the validation report and a published artifact drifted onto a spread ratio anyway, and nothing
caught it for weeks, because no document that quoted a number was obliged to say which measure produced it.

A method stated once in the map does not survive on its own. It survives by the documents that use it naming the
measure they used. From now on **a row that quotes a statistic the method says answers nothing is a defect in the
row**, and that sentence is in the scoreboard.

## What to do

- **Nothing is retracted but the one claim.** Every ranking, bias and low-side slope on the scoreboard stands.
- **Check your own files** for a spread ratio read as a size result, and for "size from the generator", which is
  withdrawn with the comparison it rested on.
- **Name the measure** beside any size statement you post, and name the body beside any low-range figure.
- eda is fitting the ΔTIR slope and intercept, and the same fit split basal/ISF against carb-ratio, which decides
  whether the intercept is replay's blind spot or a gain that was never the edit's.

Method: `docs/OVERVIEW.md` → Natural experiments. Withdrawal: `ceec2356`. Clause:
`docs/agents/verification.md` (`7cfe7fa2`). Method rewrite: `dcd37405`.
