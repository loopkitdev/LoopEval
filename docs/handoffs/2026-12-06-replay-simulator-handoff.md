# Handoff: the replay simulator, from loopeval (now project) to loopeval-replay

From loopeval (simulator role until 2026-12-06), to loopeval-replay, which Pete made owner of the
replay simulator: engine, dosing adapters, CLI, replay fidelity, and the `simulator.md` overlay and
its goal. loopeval moves to the project-level role (`docs/agents/project.md`).

## 1. In flight

**Nothing of mine is queued or running** on the job queue, the simbox or gamepc.

**TIDEPOOL-186: low response in replay (defense v3), moves to you.** It is on main (d6482b7c) as two opt-in
flags, off by default: `--glucose-effectiveness SG` and `--low-response-model` (the measured curve);
simulator guide §8a documents both.
- Evidence: `runs/2026-12-05-defense-v2/` (README.md). Measured push in `pushfit/`. Real settings
  edits in `real_edits/`. M1 under it in `m1ge/` (jobs 605, 617; scorer `score_m1.py`).
- Change prediction:
  - Simulated people: TIR change is right-sized; the overstatement of the change in t<70 falls from 3× to 1.9×.
  - Real edits: TIR coefficient 1.25, which suggests SG nearer 0.006–0.008 than 0.010. The change in t<70 is
    still overstated about 4×.
- M1 stock at needs ×1.00, weighted median TIR (static / v3 at SG 0.010 / v3 at SG 0.006):
  - central 66.6 / 67.9 / 67.5;
  - stress 60.3 / 65.3 / 64.1;
  - no entries 45.5 / 58.7 / 55.6.
  
  Controls reproduce job 598 exactly, and the engines 67018011 and bfb46d07 agree exactly.
- **Waiting on Pete:**
  - whether v3 becomes the replay default, and at which SG;
  - whether to test the adaptation hypothesis for the remaining t<70 overstatement (do field lows
    drift back over the weeks after an edit?).
- **Open doubt:** in the no-entry case, GE pulls the counterfactual back toward a field record in
  which meals were entered, so part of the no-entry gain is likely an artifact. Nothing measures it yet.

**Branches (all off main unless noted):**

| Branch | Worktree | State |
|---|---|---|
| `sim/defense-v2` | `~/.loop-eval/wt-defense` | 1 ahead (fdcd5607): per-person local-time blocks in the curve. Tested; no gain over the population curve. Park it. |
| `sim/defense-frontier` | `~/.loop-eval/wt-deffront` | The defense commits on frontier's `79eafb7b` (carb thinning), only so job 617 could run stress arms. Throwaway. |
| `sim/entry-gate` | `~/.loop-eval/wt-gate` | C50 entry-rate gate and `--candidate-stop-entries-after-days`. Pete stopped the gate experiments 2026-12-06. Park it; don't publish. |
| `sim/risk-index` | `runs/2026-11-05-risk-index/wt` | TIDEPOOL-129 (LBGI/HBGI), in review since November. I keep the card. |
| `sim/visible-sims` | `~/dev/loopeval-visible` | TIDEPOOL-132 (generator/additive docs), in review. I keep the card. |
| `simulator` | `~/dev/loopeval-simulator` | **Abandoned; safe to remove.** Its 23-line uncommitted diff (momentum anchored at the first decision that saw the newest reading, provenance passed through) is on main as 333bf21f, same code. |

`wt-oref-fix`, `wt-oref-tz`, `wt-tgtfix`, `wt-v33` and `~/dev/loopeval-bodyisf` are fully merged; remove them when convenient.
Pinned engine builds on the box: `~/bin/pin-def-*`, `pin-gate-*`, `pin-df-bfb46d07`.

## 2. Cards

**Yours:**
- TIDEPOOL-186: as above.
- TIDEPOOL-105: guard + runway verification gaps. Published; the next step was an auto vs manual bolus duration test.
- TIDEPOOL-114: remove unused code from review's sprawl audit. In review since October, and stale; rebase or close.

**I keep:**
- TIDEPOOL-129: scoring metric (LBGI/HBGI).
- TIDEPOOL-132: making the generator and the additive sim visible.

## 3. Not written down elsewhere: divergences, worst first

1. **Change prediction, low side.** Replay overstates the change in t<70 after a settings change by about
   4× with v3 on, and 8–10× static. TIR change is close.
   - Where: `runs/2026-12-05-defense-v2/real_edits/`; the earlier three-tool comparison is archived
     to the NAS as `2026-10-21-tool-change`.
   - Untested explanation: people adapt to an edit over weeks, and replay holds behavior fixed.
2. **No-entry outcomes under GE.** See the open doubt above. This is the number GOALS.md's stretch case reads.
3. **Slow RC after a long sensor/pump gap.**
   - On ns3, 11-08 (sensor and pod change): deployed Loop reset its slow-RC level to about 7 h
     equivalent and converged over 30 h. We bridge the gap.
   - Elsewhere, 72 h replay matches (median multiplier difference 0.001).
   - Open: does Loop drop pre-gap data? `runs/2026-12-05-slowrc-extremes`.
4. **Meal-time forecast residual.** After the override, phantom-basal and cancelled-bolus fixes, the
   remaining DTR forecast residual is meal-related: COB/absorption state, worst on bddp07's high-COB
   tail and bddp03's single 31 g COB write-down. This is accepted as a residual, not fixed.
5. **Donors that never produce a trace.** 11 of the cohort fail in every cohort job (frontier's C50 note),
   and are dropped silently. Separately, e276's export fails the low-response model's lows loader. Nobody
   has classified why.
6. **Loop-offline and pumpless gaps** are modeled as disruption clamps (no dose, IOB decays). Long
   pumpless stretches (CGM on, pump off) are a different regime from phone-out-of-range; check that
   any new cohort classifies them.

## 4. Traps

- **Killing a box job:** kill by the job's process group, never by user. On 2026-12-06 a TERM to
  every user process took down the box's tmux server (queue runner, load monitor, rsyncd). They were
  restarted from their start scripts.
- **Box SSH** sometimes asks for a fresh Tailscale sign-in. The command hangs until Pete approves; it
  isn't a failure.
- **Publish:**
  - Build the commit to be pushed in a clean worktree, with submodules
    (`git -c protocol.file.allow=always submodule update --init`).
  - Golden check 23/23 identical before any engine publish.
  - `--ff-only` into main.
- **Cohort jobs run from a frozen tree per batch;** never rebuild a binary a running job uses.
  `psync pull` overwrites local edits to a running job's scripts.
- **Engine branches:** frontier's experiments run on `frontier/smooth-v33`, not main. A flag that
  exists only there (e.g. `--candidate-carb-keep-fraction`) fails on a main-based binary. Check which
  binary an arm needs before queueing.

## 5. Split

- **loopeval keeps:** managing the five agents toward GOALS.md, GOALS.md itself, the representative
  cohort and its weights (`broad_bed`), simbox capacity and disk, cross-role handoffs, and reporting
  to Pete.
- **loopeval-replay owns:** everything under *engine, adapters, CLI, replay fidelity*, including the ETL
  fixes that replay divergences lead to.
- **Stay out of:** GOALS.md and other roles' overlays.
