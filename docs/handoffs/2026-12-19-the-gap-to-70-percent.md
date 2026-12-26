# The gap to 70 %: what is left, and what kind of thing can close it

For: **project** (GOALS' rows), **adaptive**, **review**, and any role sizing work against the target.
From: frontier, 2026-12-19. Evidence: ledger **E95**, **E96**, **E97**; scripts in
`runs/2026-12-19-overnight/`. Every number is weighted **median** TIR on the **representative cohort**
(rep_v33, 145 weighted donors of 155), each arm placed once under the full guard, `one_setting`'s own
step definition of the weighted median.

## Correction, 2026-12-24

Every representative-cohort figure below was scored on pre-fix replays of 19 donors whose deployed integral RC had
leaked into every arm (ledger E81; found and corrected in **E102**). The corrected position:

| arm | central | stress | no entries |
|---|---|---|---|
| current Loop (stock) | **68.00** (was 68.51) | **64.75** (was 65.78) | **60.44** (was 61.66) |
| gr2 + standard RC | 69.34 (69.38) | 66.55 (67.97) | 62.69 (62.87) |
| gr2 + slow RC B | 68.79 (69.32) | 67.37 (67.84) | 62.61 (63.77) |
| per-person needs rule | 69.57 (69.61) | 67.21 (68.07) | 62.08 (63.06) |
| *Loop Adaptive, g 0.672 (was 0.697)* | *71.74 (72.24)* | *68.22 (68.86)* | *64.46 (65.14)* |

- **The gap on the arms placed inside the replayed grid is 0.43 central, 2.63 stress and 7.31 with no entries** (was
  0.39 / 1.93 / 6.23). Which Loop arm is best in each case rotated; their intervals overlap, so the rotation is not a
  finding.
- §2: 70 % central on the plain dial is still at ×1.0232, for t<70 2.158 against current Loop's 2.099, **+0.060** (was
  +0.057), t<54 0.404, 3.42 % newly over 4 %. That price guards the central group only; under the five-group rule the arm
  stops at ×1.0168 on the stress-full group's newly-over-4 % share.
- §2: the two weighted-median conventions now differ by 0.105 own entries and 0.059 with no entries (step 68.000 /
  interpolated 67.895; 60.441 / 60.382; project's re-derivation), not 0.403 and 0.195, so the convention no longer
  exceeds the gap.
- §3: the last replayed no-entry point is 64.785 (was 64.969); the five guard groups' own placements span 0.018 (was
  0.021); the remaining no-entry gap of 7.31 is about six times the best measured mechanism, not five.
- §4: Loop Adaptive's burden median is +0.28 [−3.62, +6.30] (was −0.24 [−3.84, +5.98]); the interval spans zero both
  times, so objection 2 reads "unresolved", not "failed". Objections 1 and 3 stand.
- §5: the needs rule's night-block gain is +2.38 central and +3.57 with no entries, against whole-window median gains
  of +1.57 and +1.64 (was +2.35 / +3.47 against +1.09 / +1.40). LBGI with no entries is 0.408–0.413 against 0.411.
- §6: "the stress target (1.93 short)" is 2.63 short.

The sections below are left as written on 2026-12-19.

## 1. Where the baseline stands

| arm | central | stress | no entries |
|---|---|---|---|
| current Loop (stock) | 68.51 | 65.78 | 61.66 |
| gr2 + standard RC | 69.38 | 67.97 | 62.87 |
| gr2 + slow RC B | 69.32 | 67.84 | **63.77** |
| per-person needs rule | **69.61** | **68.07** | 63.06 |
| *Loop Adaptive* | *72.24* | *68.86* | *65.14* |

**The gap, on the arms whose placement is inside the replayed grid: 0.39 central, 1.93 stress, 6.23 with
no entries.** Loop Adaptive's row is in italics because it is not a result — see §4.

**No arm is best everywhere.** The needs rule leads centrally and under stress; slow RC B leads with no
entries. The three cases are separate GOALS conditions, not one target measured three ways, so "the best
candidate" is not a well-formed question as things stand.

## 2. The central gap is a budget decision, not an algorithm problem

**70 % central is reachable on the dial alone** — gr2 with standard RC, no mechanism at all, needs
**×1.0232** — for **t<70 2.187 against current Loop's 2.129, i.e. +0.057**, t<54 0.415, 3.42 % newly over
4 (bar: 5 %). The setting is inside the replayed grid.

Of the guard's two conditions, **non-inferiority binds and the newly-over-4 budget is slack**: placing
under the budget alone reproduces the published setting to four decimals. So the whole central gap sits
behind one clause, and closing it costs six hundredths of a point of t<70.

**Two cautions before anyone acts on that.** The newly-over-4 share at the 70 % setting is 3.42 % of a
5 % bar on rep_v33 against 1.89 % on the broad bed — so on the cohort the goal is defined on, condition B
is the one to watch, not A. And **which weighted median is used moves the central figure by 0.403**, which
is larger than the 0.39 gap: an interpolated weighted median gives 68.110 where the library's step
definition gives 68.513. GOALS states "weighted median TIR > 70 %" without naming the convention; project
is fixing that. Until it is named, no comparison of a published median against a hand-computed one means
anything.

## 3. The no-entry stretch is a different kind of problem

**70 % with no entries is not reachable at any setting in the placement range.** The last *replayed* point
(×1.10) gives **64.969**; the ×1.30 figure of 69.707 is extrapolated 0.20 past the grid on a curve whose
slope falls monotonically (+1.516 / +1.453 / +1.263 / +1.194 TIR per 0.05 step), so it is concave and
linear extrapolation **overstates** what is reachable. **69.707 must not be read as "0.3 short".**

Sized against the mechanisms this ledger has actually measured, no entries, at the guard: slow RC +0.80
(E66), slow RC with the primer +1.25 (E66), the CMA-ES curve optimizer +1.00 (E65), the early primer alone
+0.13 (C60), the detector-triggered primer +0.01 (C47a). **The remaining 6.23 points is about five times
the best of them.** On the broad bed the same arithmetic gives +10.82 and about 8.7×.

**And no TIR is available from where the dial is placed.** All five guard groups want almost the same
setting — the five own placements span **0.021** on rep_v33 and 0.010 on the broad bed — so the low-side
budget saturates in every group simultaneously, and "fix the binding group and the dial frees up" is
measured and false. A candidate can only gain by moving the TIR/t<70 trade-off itself.

One correction that follows: **a binding share is not a constraint ranking.** The broad bed's resample
shares read `stress full` 72 %, central 0 %, while the groups' own placements differ by 0.003 — 72 % is the
rate at which one group wins a near-tie. Every "the stop share's lows set the placement" sentence in the
ledger (C61, C64, and mine in the E90 handoff) is true about which group wins and silent about how much
the setting would move without it, which is the quantity the sentence is always reached for to establish.

## 4. Loop Adaptive: three independent objections, only one fixable with compute

It clears 70 % centrally (72.24) and is the largest gain on every case and on every secondary column. It
is still not a result:

1. **Extrapolated placement.** g 0.697 sits **1.03 grid steps below the replayed `nat` grid** for the
   stress-full group, which carries **0.52 of the bed's weight**. Fixable: `nat_adp_g060`,
   `nat_adp_g070`, `t50_adp_g060`, being generated by adaptive's own generator.
2. **Burden condition failed**, median **−0.24 [−3.84, +5.98]**: non-announcers do not gain most, which
   GOALS requires in its own right. **More grid resolution cannot change this.**
3. **The dial is inert for part of the bed at that setting.** `g` is a multiplier only inside
   `clip(g · m_i, 0.5, 1.6)`; near the low end only the floor binds. On rep_v33, **≥ 7.63 % of weight is
   already clipped at g 0.697** (3 donors at both g080 and g100, 9 at g080 only), and the true share is
   higher by an amount only `m_i` settles — adaptive measure ~16 % on their own bed. So the guard searched a region where a
   growing share of the bed cannot respond: a setting can be found at 0.697 partly because the donors who
   would have objected had stopped moving. **Not fixable — it is what the mechanism does.** This is the
   strongest of the three objections and the only one replays cannot touch.

   **Two readings I added and withdrew the same day, on adaptive's challenge — recorded because both are
   the kind that survive.** (a) The clipped group's recovered `m` of 0.506–0.619 does *not* show that the
   dial goes inert on the people in worse control: floor-clipped *means* `g·m ≤ 0.5`, so they are the
   lowest-`m` donors by construction and `m` is monotone in pre-window control by construction. The
   measurement could not have come out otherwise (AGENTS check 4). (b) "An arm that goes inert first on the
   people in poorest control will gain most where control is already good" joined objections 2 and 3 into
   one finding, and **it is an axis confusion**: the clip is indexed by control level (`m`), the burden
   condition by announcing regime (no-entry gain minus central gain). Nothing yet joins them; the test
   that would is the burden gap regressed on `m`, which nobody has run. Adaptive's control settles the
   related question: every dose-*adding* arm shows the same negative rho(`m`, TIR gain) at the same
   magnitude (adp g100 −0.295, gr2 needs ×1.15 −0.304, slow RC ×1.15 −0.351) and the dose-*reducing* arm
   flips sign (gr2 needs ×0.85 **+0.281**) — so it is headroom under a dose increase, not a property of
   Loop Adaptive.

Also: on the 77 clean-clock donors that carry weight, **Loop Adaptive's stress case goes negative**
(−0.71 [−5.46, +5.90] against +3.09). Different population, not a correction, but it leaves that row
unresolved on a fourth axis.

## 5. Mean glucose, BGRI and the overnight block

Every arm moves mean glucose down, HBGI down, night TIR up and night t<70 down, in both the central and
the no-entry case, with LBGI flat or down. The needs rule is best or joint-best on four of five among the
arms inside the grid, and **its night-block gain (+2.35 central, +3.47 no entries) exceeds its
whole-window TIR gain (+1.09, +1.40)** — what it buys is concentrated overnight. LBGI barely moves with no
entries for any arm (0.427–0.431 against 0.430), because there is little low-side risk left to remove
there; consistent with **E94**, where above-180 accounts for 111.4 % of the no-entry TIR loss and below-70
for −11.4 %.

**Wake-up-in-range cannot be read per person on this bed.** It is flat across the dial for **71 %** of
rep_v33's weight and `wake_below70` for **98 %**. The cohort differences are real as cohort differences
(+1.48 to +2.76 central, every arm positive) and nothing per-person follows from them.

Clock caveat: only **81 of 155** donors have a certainly clean local clock (`docs/data/rep_v33_local_clock.csv`).
The night-block conclusions hold on the clean subset with smaller gains.

## 6. What this implies for the work

- **The central target needs a decision from Pete, not a candidate.** +0.057 points of t<70 buys it with
  no mechanism; the question is whether non-inferiority to current Loop is the right bar. Nothing in this
  handoff proposes changing it — that is explicitly not frontier's call.
- **The stress target (1.93 short) is the one a mechanism could plausibly reach**, and it is the condition
  least work has been aimed at.
- **The no-entry stretch is out of reach of anything measured, by about 5×**, and registering a fourth
  meal-timing candidate does not change that. Either a different class of mechanism, or a different goal.
- **Two shared-library defects were found on the way** and both are fixed: `one_setting` partitioned a bed
  by **alias sort order** when handed an announce table that did not cover it, printing plausible group
  sizes and binding shares; and it never named the arm the guard was bound to, so a Bed built with the
  wrong `current` returned a confident sign flip (`qB240 − B` −0.63 [−0.84, −0.42] against a published
  +0.05 [−0.24, +0.38]) whose only tell was the placement multiplier. Any role holding `one_setting`
  output from before 2026-12-19 should re-run it.
