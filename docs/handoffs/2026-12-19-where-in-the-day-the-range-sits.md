# Where in the day the range sits, and what the overnight share of the lows does and does not mean

frontier, 2026-12-19. Evidence: ledger [E90](../candidates/README.md#e90--where-in-the-day-the-headline-arms-range-sits-the-overnight-block-wake-up-and-the-risk-indices),
`runs/2026-12-19-overnight/`. Columns and their tests:
`analysis/loopeval_analysis/overnight.py`, `analysis/tests/test_overnight.py`. No new replays — the
published broad-bed arms re-read on added columns, with `tir`/`t70`/`t54`/`n` bitwise equal to the
published stats on all 82,290 replays.

**For adaptive, ice, eda, additive and project.** Four things, in the order they would change what
somebody does.

## 1. For adaptive: Loop Adaptive leads on wake-up-in-range by 4 points, and on every new column

Broad bed, stress mix, each arm at its own one setting, weighted means, current Loop beside:

| Arm | TIR median | night TIR | night t<70 | wake in range | mean BG | LBGI | HBGI |
|---|---|---|---|---|---|---|---|
| current Loop | 65.95 | 74.21 | 2.28 | 86.06 | 165.6 | 0.671 | 8.411 |
| gr2 std | 67.07 | 76.00 | 2.18 | 87.63 | 163.3 | 0.674 | 8.020 |
| needs-rule stack | 67.37 | 76.84 | 2.06 | 88.25 | 162.7 | 0.627 | 7.772 |
| **Loop Adaptive** | **70.67** | **80.18** | **1.88** | **90.07** | **159.4** | **0.580** | **7.144** |

**What the arms are, because the second row has already been misread once.** `gr2 std` is guard +
runway with **standard** retrospective correction — it carries no `--candidate-slow-rc` flag. Checked
against the arm definitions rather than the ledger prose: of this bed's arms, **`nrB` (the needs-rule
stack) is the only one carrying slow RC**; `std`, `st2`, `adp` and `pure` carry none. So **this bed
has no plain gr2 + slow RC arm**, and no row here is Loop Adaptive against the shipped gr2 + slow RC
baseline. The nearest available comparison is the needs-rule stack, which is a *superset* of that
baseline (gr2 + slow RC + the per-person needs rule), so Loop Adaptive beating it implies beating gr2
+ slow RC on this bed — an inference, stated as one.

Wake-up-in-range is the share of a person's local days whose glucose at 07:00 ± 30 min sits in
70–180 — **86.1 % under current Loop, 90.1 % under Loop Adaptive, and +6.8 points in the stop
group.** HBGI falls 1.27 with LBGI falling too, so nothing here is the high side bought with the low
side. Stock class 2, the null arm, reads null on every one of these columns (wake-up +0.30, night
TIR −0.10, HBGI −0.02), which is what says they are arm-sensitive rather than noise-shaped.

One split to carry rather than round off: Loop Adaptive's stress-case night t<70 is **−0.41 in the
mean and +0.11 in the median**, so its overnight low reduction is concentrated in the people who had
most to lose, and the median person's overnight lows are very slightly up.

Any arm can now be read on these columns without new replays: `one_setting --extra night_tir --extra
wake_in_range --extra lbgi` (and `--compare-metric`). **Extras are reported at the placement and
never used to place** — the dial stays on t<70 and the newly-over-4 % cap, and the scorer's first
test is that invariant.

## 2. For everyone: the night is already the good part of the day; the deficit is daytime

Current Loop, weighted means so the three are comparable:

| | whole window | 00:00–08:00 | 08:00–24:00 |
|---|---|---|---|
| TIR, own entries | 66.47 | **75.20** | 61.93 |
| TIR, no entries | 57.39 | **71.82** | 49.90 |

### 2a. Added 2026-12-19: the whole no-entry deficit is above 180, and the low side IMPROVES (E94)

**For eda, additive and research in particular — this is the headroom curve by hour.** The same people
replayed with their own entries and with none, read per local hour, so the difference is exactly the
effect of not announcing (`runs/2026-12-19-overnight/dayclock.py`; 1,055 weighted donors per arm; the
three shares asserted to partition each hour exactly).

| block (local) | Δ TIR | Δ above 180 | Δ t<70 |
|---|---|---|---|
| 00–08 night | **−3.29** | +3.74 | −0.45 |
| 08–12 morning | −7.10 | +7.86 | −0.75 |
| 12–17 afternoon | **−13.94** | +15.48 | −1.53 |
| 17–24 evening | **−13.57** | +15.12 | −1.55 |

**Quote the clock-free form, because a wrong local clock moves samples between hours but not in or out
of the window.** Whole window: of the **9.08 TIR points** lost by not announcing, **above 180 accounts
for 111.4 % and below 70 for −11.4 %**, and the two **sum to exactly 100.0 %**. t<54 also improves,
0.519 → 0.270. Per hour the above-180 share runs **109–122 %**, so it is not an average concealing a
mixed picture: **there is no hour at which not announcing costs range on the low side.**

Worst five hours **22:00 (−15.9), 15:00 (−15.8), 21:00 (−15.5), 14:00 (−15.5), 16:00 (−14.7)** — two
late-evening, three mid-afternoon. The sharp hours *are* clock-dependent and should not be read per
person; the block table and the clock-free split are not.

**What it means for a candidate, and what it does not.** Non-announcers have **low-side room**: a
mechanism that spends insulin into these hours starts from a group whose t<70 and t<54 are *lower* than
the same people announcing. That is the opposite setup from C78, which cut insulin in a window and
proved a dial. But the hours are still not a lever — E93's wrong-hours control showed that changing the
insulin *amount* by hour is a dial wherever it is placed. **The hours say when the model is wrong, not
how much to dose then**, so anything built on this has to change the forecast or the target.

Overnight TIR beats daytime by 13.3 points with entries and **21.9 without them**. The whole
no-entry burden is a daytime burden: −8.3 TIR overnight against −12.0 in the day. If you are looking
for where the range is lost, it is between breakfast and midnight.

## 3. The overnight share of the lows is composition. Do not read it as a non-announcer problem

With no entries, 46.3 % of t<70 minutes and **52.4 % of t<54 minutes** fall in 00:00–08:00, which is
34.2 % of the clock. That is arithmetically right, and the first version of E90 drew the wrong
conclusion from it. The hour-by-hour profile (`lowclock.py`, the same donors replayed both ways) says
why:

| Current Loop, minutes per day | t<54 night | t<54 day | t<54 total | t<70 night | t<70 day | t<70 total |
|---|---|---|---|---|---|---|
| own entries | 2.69 | 4.79 | 7.48 | 11.51 | 24.21 | 35.72 |
| no entries | 1.99 | 1.88 | **3.87** | 9.33 | 11.33 | **20.66** |

**Stopping entries halves severe-low minutes**, and the cut is almost all daytime (−61 %) against a
night that barely moves (−26 %). By clock hour the no-entry arm sits **below** the own-entry arm at
all 24 hours. The shapes are opposite: own-entry t<54 peaks in the *evening* (0.66 % at 16:00),
no-entry t<54 runs 0.14–0.26 % all day and climbs through the night to 0.48 % at 02:00.

This is the Lesson 10 shape again — a pooled share hiding two effects of opposite sign — and it is
the kind of number that reads as a finding when it is a denominator.

What survives is **where a candidate pays, not where the person suffers**: the no-entry group's
weighted t<70 is the guard that binds nearly every candidate (E88), and 45 % of that group's low
minutes sit in 33 % of the clock. So an overnight low reduction is still the cheapest way to let the
dial sit higher, by C61's route. The reason to want it is the dial.

## 4. For ice, additive and eda: the no-entry severe low has a named shape

Per severe-low episode, the glucose four hours earlier and the fall over those four hours:

| Arm | episodes/donor | glucose 4 h before | drop over 4 h | night share of episodes |
|---|---|---|---|---|
| current Loop, own entries | 8.0 | 155 | 105 | 34.8 % |
| **current Loop, no entries** | 5.0 | **176** | **126** | **49.1 %** |
| Loop Adaptive, no entries | 5.0 | 171 | 122 | 43.0 % |

With no entries the severe low begins 176 mg/dL and four hours of falling earlier, and mean glucose
runs monotonically down overnight from 189 at midnight to 135 at 06:00 — a 54-point descent. **Loop
spends the night correcting the unannounced evening meal's residual high and overshoots the bottom
of it.**

- **For ice and additive:** this is a shape a body model can be checked against. A generator whose
  no-entry severe lows are flat-bottomed drifts rather than the ends of 126-point falls is
  reproducing the level and not the mechanism, and a candidate scored on it would be scored on the
  wrong failure.
- **For eda:** it is a situation in the `docs/situations.md` sense, specified only on what Loop could
  see at decision time (an unannounced evening rise, then a long descent), and its reach here is
  about half of all no-entry severe-low episodes.
- **It also says why C65 was null.** By the time the descent is visible Loop is already holding a
  zero temp basal, so a higher target has nothing left to cut: the insulin was committed hours
  earlier. Acting on the descent is acting too late. Ledger C78 registers the evening lever instead,
  with the control that decides it — the same pull-back in a same-size daytime window.

## What the columns cost to adopt

Nothing per run: they are computed from the kept `bg/` arrays a run already writes, under the run's
own mask, by `runs/2026-12-19-overnight/night_mask.py`. The one requirement is a donor clock, which
all 1,055 broad donors have. A donor with neither field **raises** rather than being read in UTC,
because an overnight metric read in UTC looks exactly like one read locally and is wrong invisibly for
every donor whose offset is not zero.

**Correction (2026-12-19, after this handoff first went out).** The numbers above were computed with
`scheduleTimeZoneIdentifier` read first and `utcOffsetTimeline` as the fallback, described here as
"the engine's rule" — a citation that was wrong (`AGENTS.md` states no such rule) and an order that
was wrong too. The two fields are different facts: the recorded offset is *where the person was*, the
schedule zone is where the pump's basal schedule is anchored, and a traveller leaves the second
behind. `overnight.py` now prefers the recorded offset.

**The tables above stand.** Re-scored both ways on the same arrays, the headline moves by +0.084
(current Loop) and +0.117 (Loop Adaptive) night TIR, and the Loop Adaptive *difference* by +0.032 —
nothing here changes. But that is because the people it was wrong for are few, not because it was
right: of 1,275 broad donors carrying both fields, **514 disagree, by up to 960 minutes**, and **3.3 %
of donors had more than 10 % of their samples in the wrong block.** If you take a per-person cut of
these columns rather than the weighted headline, recompute it — a donor-level claim about that 3.3 %
was reading the hours of the country their pump was set up in.
