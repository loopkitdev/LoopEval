# D1 at preset starts and ends, by insulin on board: premise check for an asymmetric D1

*Frontier, 2026-12-14, for loopeval and Pete.* This is a premise check on existing traces, with no new compute and no ledger
candidate.

The case behind it is Pete's: a lunch bolus leaves high IOB, then a walk starts with a 75% needs preset. Class 1 values that IOB
at the ISF in effect when it was delivered, so the forecast misses the stronger effect it has during the walk.

**Data**
- Job 747: stock Loop, s1D1 (mid-absorption ISF) against s1 (dose-time ISF).
- Job 755: the shipped stack, B (D1 on) against Bc1 (D1 off).
- rep_v33, each donor's E79 window, needs ×1.00, own entries and no entries.

**Method**
- Events are override starts and ends inside the window (2 h margins). They are split into more-sensitive presets (factor < 1)
  and less-sensitive presets (factor > 1).
- Strata use the class-1 arm's IOB at the event.
- **Δmin** is the change in the 2 h window minimum after the event minus the 2 h before, D1 arm minus class-1 arm. Positive
  means D1 runs higher (safer).
- Means are donor-clustered bootstrap (1,000 resamples). Worst cases are per event.
- Scripts: `runs/2026-12-14-d1asym/` (`strat.py`, `report.py`, `build.py`; output `report.txt`).

## The replay limit, first

The replay body does not become more sensitive when a preset starts. The walk reaches it only through the field's ICE, which is
the same in both arms. So these comparisons measure what D1 changes in **dosing**, not the low that class 1's unrevalued forecast
would cause in a body that really did become more sensitive. They understate the harm of not revaluing at starts.

A sense of scale (arithmetic, not measured):
- Take 3 U still to act, an ISF of 50 mg/dL/U and a 0.75 preset.
- D1 forecasts 3 × 50 × (1/0.75 − 1) = 50 mg/dL more drop than class 1 does.
- If the body really changes that much, class 1 misses that 50 mg/dL.

There is a second limit, at ends. In replay, Loop knows each preset's end in advance: every end in these windows is a scheduled
one. A person who cancels early gives no such warning.

## 1. More-sensitive preset starts: D1's benefit grows with IOB, but stays small in replay

Clean starts only, with no override ending in the 2 h before. Results are given as own entries / no entries; worst cases are
per event.

| Class-1 IOB at start | Stock s1D1 − s1, Δmin | Shipped B − Bc1, Δmin | Events / donors (stock, own) | Worst 5% of events (stock, own / none) |
|---|---|---|---|---|
| 0.5–1 U | +0.1 / −0.7 | −0.4 / −1.3 | 45 / 20 | −4.6 / −6.7 |
| 1–2 U | −0.4 / +0.2 | +0.2 / −0.6 | 93 / 31 | −9.0 / −7.1 |
| 2–3 U | +0.9 / +2.5 | −0.2 / +0.9 | 87 / 30 | −5.8 / −7.7 |
| ≥3 U | **+2.4 [+0.7, +4.7] / +4.4 [+1.8, +7.6]** | **+2.9 [+0.9, +5.7] / +6.2 [+2.6, +10.4]** | 164 / 32 | −3.3 / −2.6 |
| all ≥0.5 U | +1.1 / +1.4 | +1.2 / +1.3 | 389 / 40 | −4.7 / −6.1 |

- D1's benefit grows with IOB: Δmin correlates +0.20 to +0.36 with IOB, and −0.39 to −0.65 with D1's IOB difference. At
  ≥3 U, D1 holds back 0.1–0.3 U and runs 2–6 mg/dL higher.
- Window t<70 and t<54 barely move. The body never gets more sensitive here, so there is no low to prevent (the limit above).
- **Per event, D1 is not always protective at starts.** The worst events go 20–54 mg/dL *lower* under D1. Most of the large ones
  fall in the 1–2 U stratum.
- **Pete's case: a meal bolus (≥1 U with a carb entry within 30 min) in the 2 h before a start with factor ≤ 0.8.** Own entries
  only: 145 clean events from 21 donors.
  - Δmin is +0.2 [−0.8, +1.1] (stock) and +0.1 [−0.8, +1.0] (shipped). Null in replay.
  - By IOB stratum: 1–2 U +1.4 / +0.7, 2–3 U −3.2 / −0.7, ≥3 U −0.1 / −0.3.
  - Hypothesis, not tested: after a meal, ICE is dominated by the meal's absorption. The replay body's sensitivity is unchanged,
    so the difference in dosing is small. The real-world risk Pete describes sits behind the replay limit and can't be read from
    these traces.

## 2. Preset ends: D1's harm is large, grows with IOB, and is mostly anticipation

| Event | Stock s1D1 − s1, Δmin (own / none) | Shipped B − Bc1, Δmin (own / none) | D1 extra IOB at the event | Worst 5% of events |
|---|---|---|---|---|
| **More-sensitive preset ends**, IOB ≥ 0.5 U | −6.9 / −9.1 | −7.9 / −10.1 | +0.6 to +1.0 U | −39 to −48 |
| same, IOB 2–3 U | −9.5 / −12.0 | −10.7 / −13.2 | +0.7 to +1.3 U | −49 to −74 |
| Less-sensitive (factor > 1) preset ends, IOB ≥ 0.5 U | **+2.9 / +5.2** | **+2.9 / +5.0** | −0.3 to −0.6 U | −8 to −17 |
| same, IOB ≥ 3 U | +3.5 / +7.6 | +3.5 / +7.4 | −0.4 to −0.8 U | — |
| Less-sensitive preset starts, IOB ≥ 0.5 U | +0.8 / +0.8 | +0.8 / +1.3 | −0.1 U | −17 to −24 |

- More-sensitive ends:
  - Δmin correlates −0.78 to −0.84 with D1's extra IOB.
  - Window t<54 is about doubled under D1 (for example 0.96 vs 0.48, shipped, own entries).
- **When the extra IOB builds** (`build.py`, ends with IOB ≥ 0.5 U, D1 minus class 1):
  - It is near zero 2 h before a more-sensitive preset's end. It grows over the last hour: +0.2 at 60 min, +0.3–0.4 at 30 min,
    and +0.6–1.0 U at the end.
  - It grows with the preset's length: +0.4–0.7 U for presets ≤ 2 h, +1.2–1.7 for 2–6 h, and +1.7–2.1 for longer.
  - So the harm is not the revaluation at the moment of the end. D1's forecast knows the scheduled end and values insulin that
    will act after it at the weaker ISF, so it predicts less drop and doses more in the preset's last hour. Then the end comes
    and the person is carrying that insulin.
- Ends of a less-sensitive preset are the mirror image: ISF gets stronger, and there D1 helps (+3 to +8 mg/dL at high IOB).

## 3. Asymmetric D1: feasible, and the traces support the form

**The form.** Over each dose's absorption, value the insulin at the higher of two ISFs: the one at its delivery time, and the one
at the moment it acts. Insulin on board is revalued only toward a stronger effect, never toward a weaker one. Behavior by event:

| Event | ISF change | Asymmetric D1 behaves like |
|---|---|---|
| More-sensitive preset starts | ISF rises | D1: Pete's lunch-then-walk protection |
| Less-sensitive preset ends | ISF rises | D1 |
| More-sensitive preset ends, and insulin forecast past a scheduled end | ISF falls | class 1 |
| Less-sensitive preset starts | ISF falls | class 1 |

The forecast-horizon part matters. Insulin dosed during a more-sensitive preset that acts after its scheduled end keeps the
preset's ISF. That is what removes the last-hour build-up. A rule that only skipped revaluation at the end moment would keep most
of the harm.

**Estimate from the traces.** It is composed from the event windows above, not a run; mean Δmin, IOB ≥ 0.5 U, own / no entries,
both stacks.

| Event | Against class 1 | Against D1 |
|---|---|---|
| More-sensitive starts (D1 kept) | +1.1 to +1.4; +2.4 to +6.2 at ≥3 U | 0 |
| Less-sensitive ends (D1 kept) | +2.9 to +5.2 | 0 |
| More-sensitive ends (class 1 kept) | 0 | +6.9 to +10.1, window t<54 about halved |
| Less-sensitive starts (class 1 kept) | 0 | −0.8 to −1.3 |
| Starts within 2 h after an end | about 0 | +3.2 to +4.8, since the same end build-up is removed |

- **Bottom line:** asymmetric D1 keeps D1's start and factor > 1 end benefits, and drops E82b's end lows. Against both forms,
  it is better or equal in every event class but one. The exception is factor > 1 starts, about −1 mg/dL against D1, with few
  donors (24–25).
- **Limits of the estimate:**
  - Events overlap: starts follow ends, and IOB carries across windows.
  - The composition assumes each window behaves as it does in whichever arm the asymmetric rule copies there. A run would test
    that.
  - At the cohort level, E82 and E83 found nothing in TIR at equal lows for either symmetric form, so a cohort-level gain is not
    expected. Any case for it rests on these windows and on the replay limit above.

**Engine feasibility (not built).**
- The change sits where D1 builds each dose's ISF timeline: a running maximum over the dose-time value. The correction's ISF
  timeline gets the same rule.
- It could be a single flag next to `--no-mid-absorption-isf`.
- Identity checks:
  - flat ISF and no presets: equal to both forms;
  - a donor with only more-sensitive presets and no ISF schedule steps: equal to D1 at starts and to class 1 at ends;
  - ISF schedule steps: covered by the same rule. A rising scheduled step revalues and a falling one doesn't. That is a
    behavior change at schedule steps too, which E76 tied to class 2's cost. It would have to be scored there as well.

## 4. Which ends deployed Loop could anticipate (replay leak check)

**What the forecast sees.**
- The Tidepool ETL (`analysis/loopeval_analysis/tidepool/etl.py`, `_overrides` and the window emitter) writes every override as
  a definite window ending at its *realized* end:
  - the final duration Loop uploads when the override ends;
  - else the next enactment, or the stub-ratio reconstruction;
  - always `indefinite: false`.
- The engine (`InputWindowBuilder`) reverts ISF, basal and CR at a definite active window's end inside the forecast horizon, so
  the replay forecast always knows when a preset will end.
- Deployed Loop knows that only for a preset started with a duration that runs to it. An indefinite preset, or one cancelled
  early, gives it no end time. For those ends, the replay hands the forecast the future: **a leak.** It reaches only the D1 arms,
  because class 1 holds each dose at its dose-time ISF, so an end ahead does not change its insulin effect.

**Split.** The export keeps only the realized end, so the class is inferred:
- **timed:** realized duration a whole multiple of 15 min (±2 s). Loop's durations step in 15 min, so these ran their chosen
  length.
- **next:** ended at the next override's start (superseded).
- **other:** cancelled early, or an indefinite preset turned off. These two can't be told apart from the export.

Across rep_v33 there are 5,876 override windows with factor < 1: 1,878 timed, 3,699 other and 299 next.

**Results.** More-sensitive ends, class-1 IOB ≥ 0.5 U at the end, ×1.00, D1 arm minus class-1 arm; `endsplit.py`. Each cell
gives stock (s1D1 − s1) and shipped (B − Bc1).

| How it ended | Events / donors (own entries) | Class-1 IOB at end | D1 extra IOB at −60 / −30 / 0 min | Δmin after − before (own / none) | Share of the summed Δmin |
|---|---|---|---|---|---|
| **timed** (deployed Loop sees this end) | 146–155 / 30–31 | 1.6–2.1 U | +0.1–0.2 / +0.2–0.4 / +0.6–1.0 | **−6.3 / −9.4** and **−7.7 / −10.4** | 20–24 % |
| **other** (early cancel or indefinite: leaked) | 471–484 / 38 | 2.2–3.5 U | +0.1–0.2 / +0.3–0.4 / +0.65–1.0 | −7.2 / −9.0 and −8.3 / −9.9 | 70–74 % |
| next (superseded) | 57–67 / 10 | 1.6–2.6 U | ≤ +0.1 / ≤ +0.2 / +0.2–0.55 | −3.7 / −5.0 and −2.8 / −5.7 | 3–6 % |

**Measured.**
- **Per event, the harm is the same size whichever way the preset ended.** Ends that ran to their set duration build the same
  last-hour IOB and lose the same 6–10 mg/dL as the rest.
- That part is real deployed behavior. D1 doses ahead of a known end in deployed Loop too, because its forecast reverts ISF at
  the end.

**Leaked.**
- About 70–74% of the summed end harm in E82b and in section 2 comes from early cancels and indefinite presets.
- In these windows the replay overstates D1's end harm against deployed Loop. There, the forecast sees no end: no build-up, only
  the revaluation when the preset stops.
- The traces show that D1's extra IOB peaks at the end and falls after it (+0.95 U at 0 min, +0.68 at +30, shipped, no entries).
  So D1 doses no extra after the end. That suggests the end-moment revaluation alone does little.
- **Hypothesis, not measured:** for early cancels and indefinite presets, deployed D1's harm is much smaller than replay shows.

**Effect on the conclusions.**
- **Section 2 and E82b:** the per-event size holds for timed presets. The total across all ends is about 3–4× what deployed Loop
  would see.
- **E82 and E83 cohort results:** the D1 arms carry this leak at ends that weren't timed. Those windows are a small share of
  time, and both cohort results were null.
- **Section 3 (asymmetric D1):**
  - Against D1, its gain at more-sensitive ends is real for timed presets, about a quarter of the ends.
  - At the other ends, deployed D1 would do less harm than replay shows, so the gain there is smaller than estimated.
  - The start-side protection is unaffected: a start is never leaked.
- **For simulator (ETL):** the leak could be closed by emitting an override as Loop saw it when it started, carrying its set
  duration (or open-ended if indefinite), plus a revision visible from the cancel or turn-off time. This is the same
  `revisionKey` / `visibleFrom` mechanism already used for edits. The Tidepool rows hold both versions: an indefinite or
  set-duration first upload, then the end-version.

Pete's decision: whether to register asymmetric D1 as a candidate. If he does, it needs the engine flag, identity checks and a run
of the same size as E83: the cohort under the per-regime guard, plus these event windows.
