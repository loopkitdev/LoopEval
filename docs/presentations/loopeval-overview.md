# LoopEval

**Measuring a dosing change before anyone has to take it.**

*Supporting our work on Tidepool Loop 3.0 · working draft*

---

## 1 · The questions we can't answer

**What if the algorithm did X?** — IRC, GBAF, asymmetric retrospective correction, a
different application factor, something nobody has written yet.

**What if I changed my settings to X?** — a different ISF, a lower target overnight, more
basal and less correction.

Both get asked constantly, and several are live decisions for **3.0**. Both get answered the
same way today: **make our best bet and cross our fingers.** There's no objective way to say
*"this is worth 4 points of Time in Range and costs nothing in severe lows"* — only
anecdote, intuition, and slow confounded n=1 trials.

For a change that ships to real people, that's a thin basis for a decision.

---

## 2 · What patient simulators give us — and the gap that's left

![The gap](assets/the_gap.png)

Patient simulators are why we can test dosing controllers at all: rigorous, well validated
for the job they were built for, and the standard way to probe stability, stress cases, and
specific scenarios — *"what happens on a 60 g meal with a missed bolus?"*

They answer that question by modeling physiology. Which means the part of the picture they
represent is the part that **is** physiology — and a real trace moves for a lot of reasons
that aren't: compression lows, sensor warm-up, occluded sites, pod and sensor changes, heat,
illness, plain wrong settings. On many days that isn't noise around the signal; it *is* the
signal. The person matters as much as the body, too — announcing vs not, hands-on vs
hands-off.

**Digital twins** are the natural next step: fit a per-person model to observed variability,
then run counterfactuals on the fit. Right instinct, and closer to the real question. The
open one is how much of that residual is fittable in a physiological model at all — a
kinked cannula isn't really physiology.

**Different tools, different questions.** A simulator asks *"how does this controller behave
in a known situation?"* We wanted to ask *"what would this change have done to this person's
real, messy month?"*

---

## 3 · LoopEval: replay the person, don't model them

Take the real trace, compute what the insulin *should* have done, and capture everything
BG did that insulin can't explain as one measured quantity — **ICE**, the insulin
counteraction effect.

![Counterfactual decomposition](assets/decomposition.png)

Then re-run history with a different algorithm, carrying that real physiology forward:

```
counter_BG[t+5m] = counter_BG[t] + insulin_effect(candidate doses) + observed_ICE(real)
```

It's closed-loop: the candidate sees the BG *it* produced, doses again, and diverges from
history the way a real deployment would.

> **We moved the assumption rather than removing it.** Assumed: the insulin model.
> Measured: everything else — per person, at their real frequency. The cost is that insulin
> PK error propagates, which is where most of our fidelity work goes.

---

## 4 · Turning it into a number — and the bar it has to clear

**Time in Range 70–180 ↑ *and* time below 54 ↓.** A win on one that costs the other isn't a
win — that's just moving the aggressiveness dial.

![Frontier — candidates vs the insulin-needs reference](assets/frontier_bddp11.png)

The **gray line is the reference**: the stock algorithm swept across insulin needs. Anything
reachable by simply dosing more or less lives *on that line*. **Lift** — sitting below and
to the right of it — is the only evidence a mechanism does something tuning can't.

Read one real dataset that way: **aIRC (orange) sits below the reference** across most of
the sweep — more TIR at the same severe-lows, or the same TIR with fewer. **GBAF (blue)
rides the reference**, which is what a dial looks like. The star is the person's actual
deployment. *(One donor, one window, partial sweep — an illustration of the method, not a
result to generalize.)*

None of this counts unless the baseline replay reproduces the real system: every
decision-time forecast must match Loop's own recorded forecast within a **few mg/dL**
(worst-case, not average), and only then the dose, to **≤ 0.05 U**.

> **We are still evaluating the methodology itself.** The lift definition is provisional,
> and replay-fidelity work keeps turning up input bugs that change conclusions — insulin
> model, dropped suspends, override handling, carb reconstruction. Each fix has moved a
> result at least once. Treat what follows as our current best read, not a verdict.

**And some things it structurally can't settle:** insulin actuation is one-sided (at the
moment of most lows, delivery is already zero); counterfactuals inherit the rescue carbs the
person really ate; compression lows inflate absolute t<54; **meal announcement dominates
everything**; and single-window wins usually evaporate over a full date range.

---

## 5 · Candidate changes on the table for 3.0

<img src="assets/airc_asymmetry.png" width="49%"> <img src="assets/double_low_prevention.png" width="49%">

**Asymmetric retrospective correction.** Weight the drop side of RC more than the rise
side — quick to believe BG is falling, slow to believe it's climbing.

**Double-low prevention.** An EWMA of recent negative discrepancy raises effective ISF for
the following cycles, so the controller doesn't re-dose into the rebound after a low.

Both are **forecast-side** changes — they adjust what the controller *believes*, so the
computed dose shrinks naturally. A rule that overrides the *output* instead just gets
compensated away on the next cycle, because the forecast still says "high."

**Dials, not mechanisms:** application factor, flat ISF multiplier, and **GBAF** ride
*along* the reference curve rather than above it — real tuning, but they trade TIR for lows
like any aggressiveness knob. Worth saying plainly, since GBAF is often assumed to be a win.

Each of these is exactly the kind of change that used to be a judgement call. The point of
the tooling is to arrive with a number attached — and with the caveats above still visible.

> The goal isn't a simulator that's right about everything — it's being less blind than
> *best bet and fingers crossed*.
