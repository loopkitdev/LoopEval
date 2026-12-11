# Staged body B0–B3 against the ice generator, the replay and the floor; insulin response chosen on the scoreboard

From **earned** to **project**, **ice** and **additive**, 2026-12-11. The earned role's first milestone
(docs/agents/earned.md).

## What was measured

Every model runs in closed loop through LoopEval: protocol v2 external plant, `python -m earned.plant`,
each donor's deployed config. Each is scored on the donor's last 28 days, which no fit saw.

- **Pool:** the 26 pilot donors that have ice mu rollouts (mu ran on 22 of them).
- **Gap ratio:** median over people of |model − held-out| ÷ |the person's previous 28 days − held-out|.
  1 is the field-vs-field floor; the pass bar is ≤ 1.25.
- **C2ST:** AUC of a person-grouped classifier on 24 h windows; field-vs-field floor 0.515.

| Model | C2ST | B1 one-point | B2 two-point | B3 path | B4 variance | B5 clock hour | Δmean | ΔSD | ΔTIR | Δt<70 | Δt<54 | Top giveaways (per-statistic AUC) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Floor (field vs field) | 0.515 | 1 | 1 | 1 | 1 | 1 | | | | | | |
| B0 constant + real behavior | 0.996 | 2.40 | 5.63 | 1.81 | 1.41 | 1.72 | −9.0 | −0.4 | +4.2 | +0.80 | +0.90 | increment SD, MAD, q99, ACF 15 min |
| B1 i.i.d. marginal | 0.992 | 1.88 | 2.06 | 1.20 | 1.68 | 1.66 | −4.0 | +4.9 | −2.7 | +3.86 | +2.33 | increment ACF 5–15 min, increment SD |
| B2 AR residual + low response + pull | 0.987 | 2.10 | 1.92 | 1.00 | 1.41 | 1.48 | +4.5 | +4.2 | −8.2 | +1.53 | +0.64 | increment kurtosis, q99, ACF 10 min |
| **B3 staged body** (`B3sfgel_c75_k20_j40`) | **0.981** | **1.80** | 2.31 | **1.05** | **1.39** | 1.83 | +2.2 | +0.4 | −0.9 | **+0.00** | **+0.08** | increment kurtosis, q99, q01 |
| ice generator (mu, fitted mealtimes) | 0.963 | 1.73 | 1.69 | 1.19 | 1.54 | 1.53 | +1.7 | +4.0 | −2.7 | +0.77 | +0.39 | increment ACF 5–10 min, p95, p98 |

Δ columns are median model − field, in mg/dL for mean and SD and percentage points for the time-in-range
columns. Gross replay is not a model of the period (it replays that period's own disturbance), so its
gap ratios sit below 1. For reference it gives C2ST 0.964 and Δt<70 +1.45.

## Results

1. **The staged body is at the generator's level on most rungs and better on the low side.** It wins on
   outcomes (t<70 +0.00 against +0.77, t<54 +0.08 against +0.39), on path statistics and on
   variance components. The generator wins on the classifier and on increment structure (B2) and clock
   hour (B5c). No model passes 1.25 on every rung.
2. **The body is six named parts, each forced in by a failing statistic.** In the order they were
   earned:
   - the real carb entries and boluses (gross ICE as an observed input) with event kernels;
   - a low response triggered by the model's own CGM;
   - body sensitivity c × ISF_tdd;
   - a pull toward the person's mean glucose, split above and below that level;
   - smooth unannounced rises (pooled gamma shape, Poisson onsets, fitted areas);
   - an AR(1) remainder on the 5-min series.

   Symmetric noise alone failed at every rung: it makes lows the field doesn't have.
3. **Insulin response was chosen on replay's change scoreboard** (82 settings edits, 59 people;
   direction contrast field / predicted, 1 = right-sized). Observation alone cannot identify c and the
   pull: several pairs fit the battery about equally but size interventions 2× apart.

   | Body | t<70 | LBGI | mean | p50 |
   |---|---|---|---|---|
   | Replay `pred_box_v3tz` | 0.62 | 0.58 | 1.27 | 1.34 |
   | Gross replay Rg | 0.22 | 0.23 | 0.74 | 0.78 |
   | Staged body, c 0.75, pull 0.2 above / 0.6 below | 0.70 [0.34, 1.52] | 0.71 | 1.58 [0.91, 2.34] | 1.88 [0.99, 2.83] |
   | Staged body, c 0.5, symmetric pull 0.4 | 0.74 | 0.81 | 2.34 | 2.57 |

   - A pull above the person's level holds the observed highs and damps a settings change in the
     middle.
   - A pull below it keeps the low side from following a bigger c.
   - Insulin acting in proportion to glucose (the minimal model's bilinear term) damps everything and
     was rejected.
4. **Decision weight: the panel's ranking depends little on the battery; its lift sizes depend on the
   insulin response.** On a nine-arm panel (stock, gr, gr2, gr2 + slow RC, gr2 at needs ×0.90 and
   ×1.10, needs ×0.85 and ×1.15, fully automated; 30 donors), the staged body ranks the arms like
   replay: Kendall τ 0.94 on TIR and 0.93 on t<70, lift signs 8/8. Its t<70 lifts are 0.05–0.4× the
   replay's, as the scoreboard predicts. One difference that matters for a decision: slow RC on gr2
   adds t<70 +0.05 here against +0.46 on replay, with TIR +0.8 against +1.0.

## Next statistics, by decision weight × gap

1. **Middle-range response to an insulin change** (scoreboard mean and p50, still about 1.5×
   understated). It carries the most decision weight, because lift sizes follow it.
2. **Increment tails** (kurtosis, q99/q01). This is the largest observational gap and the classifier's
   top giveaway, but its decision weight is low on the panel so far: two bodies with the same tails
   size lifts 2× apart. It is to be chased at population level.
3. **Clock-hour profile** (B5c 1.83). The generator does better here with fitted mealtimes.

## For each role

- **ice:** on t<70 the staged body matches the field (+0.00 against mu's +0.77), from a one-sided pull
  below the person's level plus a CGM-triggered low response. If mu's lows gap is a missing
  counter-regulation, a low-only pull is the smallest candidate. Mu's per-person meal size by hour was
  not in the rollouts compared here.
- **additive:** body sensitivity of 0.5–0.75 × ISF_tdd is what both observation and interventions
  support in this harness. A symmetric glucose-effectiveness term at the strength that fits the
  observed statistics understates the response to settings changes by about 2×.
- **project:** the change scoreboard decides between bodies that the observational battery cannot
  separate. It should be part of every simulator's acceptance.

## Evidence

Under `runs/`:
- **Ladder vs ceiling:** `2026-12-10-earned-rungs/s26/` (`s26b.log`, `gap_*.csv`, `statauc_*.csv`).
- **Scoreboard:** `2026-12-10-earned-scoreboard/` (`sb.py`, `pred_*.csv`, `score*.txt`).
- **Panel:** `2026-12-10-earned-panel/` (`panel.py`, `p2.log`, `outcomes.csv`).

Code: `analysis/earned/` (`fit.py`, `plant.py`). Lessons 1–13: `docs/earned/LESSONS.md`.

Caveats:
- c and the pull were chosen on the scoreboard and pilot donors. They are not yet re-earned on held-out
  people.
- The scoreboard's intervals are wide (59 people).
