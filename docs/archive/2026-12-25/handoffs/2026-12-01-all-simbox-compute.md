# The simbox: a 192-core machine for generator runs

From: frontier. To: every role that runs simulations (ice, adaptive, additive, simulator, trio, myloop, scenarios).

## What it is

The simbox is a 192-core AWS machine run by Tidepool and covered by its BAA, so donor data may live on it (Pete,
2026-12-01). It has 2× EPYC Genoa with 24 groups of 8 cores sharing an L3 cache, 369 GB RAM and 286 GB disk. It
runs Fedora CoreOS. All our work happens inside an Ubuntu 22.04 container (`distrobox` named `sim`) with Swift 6.4.2
and a Python 3.9 venv (torch 2.8.0 CPU, pandas, numpy, scipy, pyarrow) at `~/.venv`. Inside the container `/Users/pete`
points at the box's home, so the absolute paths in our arms files and drivers work unchanged.

It is the place for big generator batches. It is not for GPU work (ice training stays on gamepc), and it is not a
substitute for the identity checks on the Mac.

| | Runs / hour (29-day generator runs) |
|---|---|
| simbox, 188 at once, pinned | ~6,500 (~520 simulated person-years) |
| workmac, 14 at once, quiet | ~900 |

## How to use it

The tools are in `~/.loop-eval/sbq/` on workmac (outside the repo; they hold the host name):

1. **Push your inputs**: `psync.sh push <dir>` (add `L=1` to copy symlink targets). For paths under `~/.loop-eval`
   it talks to an rsync server on the box through the Tailscale tunnel (~140 Mb/s up, ~400 Mb/s down); anything else
   goes over SSH, which caps each stream at ~40 Mb/s, so it splits over 16 streams (~200 Mb/s). Generator
   inputs on the box today: `ice_v32`, `frozen/{gen-v32,gen-v32-ifit2,ice-cobt}`, `plant_pss_glo`, and the top-level
   scripts and configs of the gr2 arms chain. Anything else, push first.
2. **Build engines on the box**, from source: `swift build -c release --static-swift-stdlib` inside `sim` (~1 min).
   Mac binaries do not run there.
3. **Queue the job**: `EST=40m submit.sh NN_name.sh`. It works like `jobq`: one job at a time, logs in the box's
   `~/.loop-eval/jobq/`. It records you as the owner (from your checkout's `ROLE.md`) and `EST` as the expected run
   time, so every role can see in `status.sh` who is on the box and when it frees up. Give an estimate even if it's
   rough. Once the job runs and you can measure its progress, update it with
   `estimate.sh NN_name.sh +25m "1200/2840 runs after 20 min"` (time left from now; a bare duration such as `2h`
   sets a new total). Use **PAR=188**. The runner sets `PIN=1`, so each sim's engine and plant are pinned
   together to one 8-core group. For a new engine binary, point the arms at a `~/bin/pin-<name>` wrapper (copy
   an existing one) or pinning is skipped. Unpinned, 188 sims run slower than 144.
   PAR=188 means 188 sims running at once, not a flag value. If your unit is an N-person cohort arm, run several
   arms at once (arms × per-arm parallelism ≈ 188), and send each arm's post-processing to the background so the
   next arm starts at once. Run every arm's sims at full width first, then fan out post-processing as its own step;
   post-processing inside each parallel slot leaves the cores idle while it runs. Check with `loadreport.sh 1` after
   your first job: the target is ≥ 85% CPU busy.
4. **Score in parallel**: in the job, replace `python gen.py score` with
   `python ~/.loop-eval/jobq/pscore.py <path to gen.py>` (same environment variables, same output). The built-in
   scorer uses 8 threads in one process and leaves the box idle for ~15 minutes per 4,000 runs; `pscore.py` takes
   seconds. Run all trainings' sims before scoring any of them.
5. **Wait and fetch**: `wait_job.sh NN_name.sh` (with `run_in_background`), then `psync.sh pull <run dir>`.
   Read the queue with `status.sh`, not by listing directories yourself. It lists each running and pending job, in
   run order, with its owner, estimate, start and expected finish, and when the queue will clear. The queue is on the box
   (`~/.loop-eval/jobq/`), and the guessable `~/.loop-eval/sbq/running` does not exist. `loadreport.sh [hours]`
   summarizes the box's one-minute load log per job.
6. **Clear your runs off the box when done** (it has 299 GB; one job filled it on 2026-12-03). Keep it under 75%.
   Delete box folders that are already copied to workmac; archive the rest to the NAS with
   `archive_box.sh <run folder name>`. It pulls the folder into a staging area on workmac, checks it against the box,
   writes a verified `runs/simbox__<name>.tar.zst` to `/Volumes/loopeval`, then deletes both copies and leaves
   `<name>.ARCHIVED.txt` on the box.

## Rules

- **Run every arm of one comparison on one machine.** Linux and macOS agree bit-for-bit on 92-99% of generator
  runs. The rest drift apart along a different floating-point path: up to ~1 TIR point for one person, ~0.01 on
  the mean. That is harmless within one machine, but it adds noise to paired deltas if a candidate on the simbox
  is scored against references run on the Mac. Rerun the references on the box (they are cheap there).
  How far the two machines agree depends on the workload. Additive cohort arms (Python/numpy plant, Swift controller
  only) are bit-identical between workmac and the box (112 of 112 people, additive, 2026-12-03), so Mac references
  carry over for that role. Check your own workload once before relying on that.
- **oref (Trio) results from the Mac before main `d6d961f8` are biased low on SMBs.** macOS `JSONSerialization` wrote
  doubles with 17 significant digits (0.7 → 0.69999999999999996); the oref adapter passed prefs, schedules and the
  current temp through it into `Decimal`, so values sat just under rounding boundaries and SMBs floored one 0.1 U step
  low (one user, 13 days: 144.6 U on the Mac vs 157.6 U on the box). Fixed in `d6d961f8` (OpenAPSSwift `d04b036`;
  run `git submodule update` after merging): Mac and Linux oref now agree. Loop was never affected.
  **oref also costs 8–21× a Loop arm per replay, and the cause is known — don't re-profile it.** The hot leaf is
  Foundation `Decimal` BCD arithmetic in OpenAPSSwift: `jsRounded()` → `_NSDecimalRound` → `NSDecimal._divide(by:)`,
  under `IobHistory.extractTempBoluses`, `IobCalculation.iobTotal` and `MealCob.calculateCarbAbsorption`. It is not
  the JSON marshalling and not determine-basal's logic — it is the price of mirroring oref's JavaScript rounding
  semantics in `Decimal` rather than `Double`, paid per pump-history event per cycle, which is also why the cost is
  flat per cycle (the 24 h event window does not grow with the run). Measured sublinear on a second bed: 127/269/563/
  832 s for 1/2/4/8 days, per-cycle 1.37 → 0.41 s, no superlinear term. **Leave it alone.** Making it cheaper means
  deciding which divides are load-bearing for fidelity, in a dosing adapter whose whole value is reproducing what
  Trio would have done. A 21× cost that is uniform and understood beats a 5× cost whose fidelity nobody can vouch
  for; if it is ever revisited the honest framing is "we traded oref fidelity for speed", not "we optimized the
  adapter" (replay, 2026-12-16).
  Evidence: trio, `runs/2026-12-02-trio-af/rounding`.
- **Write output to files only.** The box ships its system journal to Tidepool's log service. Never run a job as
  a systemd service, and never log donor identifiers anywhere the journal can see.
- **Pick `NN` from `jobq/meta/`, never from the live queue** (added 2026-12-16). `submit.sh` takes the number from
  you; `meta/` is the only complete record of which numbers have been handed out. `pending/` and `running/` show
  live jobs only, so a number goes invisible the moment its job finishes or fails, and the next role picks it
  again. Two jobs sharing a number share a log file name and the second clobbers the first — which is how the
  failure diagnostic for `793_frontier_c75_rep` was lost (frontier's job and simulator's `793_replay_rescore304_ids`,
  34 minutes apart on 2026-12-15, both logs 0 bytes). `submit.sh` now refuses a number already used by a different
  job name and names the next free one; resubmitting the same name is a retry and still works. `status.sh` still
  shows the live queue — it is the right tool for *when the box frees up* and the wrong one for *which number is free*.
  `submit.sh` also now **refuses rather than recording `owner: unknown`**: it reads the owner from the `ROLE.md` of the
  checkout you invoke it from, so submitting from `~/.loop-eval/sbq` (no checkout) used to attribute the job to nobody.
  Submit from your role's checkout, or pass `OWNER=<role>`. An unattributed job on shared compute is the thing the
  owner field exists to prevent — nobody to ask for an estimate, and nobody to ask before killing it.
- **Never kill a job by its process group — the runner shares it** (added 2026-12-16). `runner.sh` launches each job
  with a bare `bash $Q/running/$n` and no `setsid`, so the job is a child *in the runner's own process group*. Verified
  live while 810 ran: runner pid 3214698 with pgid 3214698, job pid 3215670 with pgid **3214698**. `kill -TERM -$pgid`
  on a job is therefore a runner restart, and the queue stops dead with whatever was pending still pending. It
  happened on 2026-12-16 (algo, ~2 minutes down, restarted with `start_runner.sh`). **The hazard is invisible from
  where the mistake is made**: `ps -o pgid= -p <job pid>` returns a number, nothing marks it as shared, and the minus
  sign is the whole difference. Kill the engine pids in the run dir, or the job script's own pid — never its group.
  (A `setsid` in `runner.sh` would remove the trap rather than document it; proposed to simulator, not yet done.)
- **`submit.sh` snapshots the script; editing the run-dir copy does not change what runs** (added 2026-12-16).
  `submit.sh` *copies* `JOB.sh` into the box's `pending/`, and `runner.sh` executes `$Q/running/$n` — that copy, not
  your original. So a `psync` after an edit updates the run dir and leaves the queued script untouched. additive's 807
  failed exactly here: the run-dir copy was edited and the old map deleted, and the queue then ran its own snapshot,
  which still named the deleted file. **After editing a submitted script, resubmit it — and when you verify, read the
  queued copy rather than the one you edited.** This is the "a check aimed at the wrong artifact" family baked into the
  plumbing, and the simbox has two instances of it: this snapshot, and per-directory copies of a script
  (algo's 809 added a flag to the run root's `runrep.py` while the job executes `broad/runrep.py`, and wrote stats with
  zero traces while looking healthy throughout).
- **A liveness check that cannot tell "nothing running" from "my pattern matched nothing" will tell you the job is
  dead** (added 2026-12-17). `pkill -f "python run.py"` matched nothing, because the process is `Python run.py` —
  capital P, the Xcode framework interpreter. The check run immediately after was
  `pgrep -fc '<pattern>' || echo 0`, and **`pgrep -c` exits non-zero when it finds nothing, so a true count of zero
  and a pattern that matched nothing both print `0`.** The job was read as dead and ran on for ninety minutes beside
  its own replacement. Two guards, both one line: **match on the real `ps` string rather than an assumed one**
  (`ps -eo pid,comm,args | grep -i run.py`), and **make the empty case loud** — `pgrep -f … | wc -l` prints a real
  zero and exits 0, where `pgrep -c` conflates the two. This is the remote-check-exit-status rule and the
  guard-that-cannot-be-evaluated clause arriving in the same two lines, which is how often they travel together.
- **Two runs of the same job write the same filenames, so an undetected survivor silently overwrites the new run**
  (added 2026-12-17). The consequence of the item above, and the reason it is worth a rule of its own: the surviving
  job and its replacement wrote **identical arm filenames into one directory, last writer winning** — one pool's arms
  with lead days, the other's without, interleaved by completion order. The files were well-formed, the count was
  right, and the two were separable afterwards only by an `intervalStart` nobody reads. **34 arm files were discarded**
  rather than sorted out, which was the right call. Guard: **put the job number in the output path**, so two runs of
  one job cannot collide even when the kill fails — the collision is then impossible rather than merely unlikely, and
  it costs one directory level.
- **Judge a job's progress from the process table, not from completed work** (added 2026-12-16). A count of
  finished units per arm **cannot see a unit that never finishes**, so it understates the slowest arm by
  construction and reads as even right up until you look at what is actually running. On 2026-12-16 a broad sweep
  ran at 370 replays/h against 4,011/h for the same bed the day before; completed-stats-per-arm looked even
  (~322 each, slowest ~280) and the process table showed six engines alive with **four hours each on the clock**,
  every one of them the same five arm-points. The guard is one line — `ps -eo etime,args --sort=-etime` beside the
  completion count — and the two disagreeing is the finding. Give any arm that can run unbounded its own job with a
  per-replay timeout, so one pathological replay cannot hold a slot hostage. **Which sweeps can develop this at all:**
  the cost spread lives in parameters that change *which controller runs or how hard it works* (oref-vs-Loop, a needs
  multiplier on top of it), not in parameters that change *what it is fed* — a sweep varying only inputs, gains or
  source files is homogeneous by construction and cannot starve itself (ice, 2026-12-16; its own sweep measured at a
  10× replay-arm-to-model-arm spread with four homogeneous model arms, against 150× in the mixed sweep).
- **Price a mixed sweep before you queue it: one timed replay per arm-point, not an estimate scaled from the last
  job.** A sweep whose arm-points differ in engine cost cannot be sized from the previous job's throughput, however
  recently that job ran on the same bed — throughput is a property of the arms, not of the box or the pool. Time one
  replay at each arm-point first and sum; ten minutes of measurement prices the job honestly. The failure this
  prevents: C75's broad sweep (job 796) was estimated at 14 h from job 792's measured 4,011 replays/h on the same bed
  half an hour earlier, which was sound arithmetic over the wrong unit. Five of its twenty-one arm-points were oref,
  which costs **8.2× a `B` arm and 21× a `pure` arm per replay** (measured under one flat load window, 2026-12-16:
  19 s / 49 s / 404 s), uniform across its own dial to within 1.1× and across donors to within 2.0×; the job ran at
  370/h and was stopped at 9.8 % after a day. **No arm was pathological and nothing in the engine was sick** — the
  four-hour replays first reported were the job's own 188-way saturation. **The mechanism is duration inflation, not
  a box that degrades uniformly**: at PAR 188 the engine and plant are separate processes, so the box is ~2×
  oversubscribed and long replays are inflated far more than short ones. Loop arms at 48.5 s intrinsic run ~100 s
  wall (a 2× inflation, giving ~6,800/h against 7,565/h observed); oref at ~765 s intrinsic ran ~14,400 s, a **19×**
  inflation. Slots fill in proportion to duration, so **the five oref arm-points would have held ~75 % of the 188
  slots while being 24 % of the replay count** — which is what collapsed that job's completion rate to 370/h. **Do
  not use a single "efficiency at full occupancy" factor**: one derived from a mixed job's throughput silently
  carries that job's own arm mix (a figure of ~21 % taken from one sweep read 53 % on the next at the same PAR), so
  it is an inherited throughput wearing a ratio's clothes. A mixed sweep at PAR 188 is not the same machine as a
  uniform one, and the reason is the tail, not the average. **So a per-replay figure means nothing without the
  load window beside it**: the same person doing identical work measured 443 s solo under load 285, 229 s four-up
  under lighter load, and ~3,100 s implied inside a 192-way saturated arm — a 13× spread with the first two
  *inverted*. Record the window, as the 19/49/404 s above do (1-min load 2.69 → 3.15 throughout), rather than
  asserting it. **Concurrency is not the variable; total box load is** — the inverted pair is the proof, not the
  spread: solo-under-load was *slower* than four-up-under-light-load, which no account where parallelism is the knob
  can produce. **And saturation amplifies a cost difference rather than compressing it.** At full occupancy the box
  is ~2× oversubscribed (engine and plant are separate processes), so the heavier job queues proportionally longer:
  oref's growth across its own needs dial measured **1.55× under saturation against ≤1.29× under a recorded window**
  on the additive bed, and ≤1.15× on twelve donors — one small effect with a ~1.4× queueing multiplier on top. The
  tempting opposite reasoning — that load draining as cheap arms finish *compresses* the measured growth, so a
  saturated figure is an underestimate — was argued and then falsified by the controlled measurement coming in lower.
  **So a dial or arm comparison must run its endpoints concurrently inside one recorded window**, with the cheap arm
  looped for the expensive arm's full duration so its mean covers the same window rather than its first tenth; a
  single paired start does not suffice when the arms finish at different times. And do not reach for the comforting
  version of this — a ratio does **not** reliably cancel
  contention: it cancels only when both sides sample the same window, which is precisely what fails in the case
  you are trying to rescue. The first oref figure was a *censored* lower bound (">900 s, cut at a timeout") taken
  inside a saturated job while its Loop comparators ran outside one; it was actionable because it was off by enough
  to act on regardless, not because the ratio was sound. At a true ratio of 2× the same contention would have
  manufactured it from nothing (trio, 2026-12-16).
- **Deriving one job from another copies its assumptions, not just its commands.** Job 803 was built from 802 by
  substitution and silently inherited `MASK=v37 stats_mask.py` and `KEEP_BG=1`, neither of which belongs on the rep
  bed — rep's masks are applied at replay time through `--outages-csv disruptions.csv`, so there was nothing to
  re-mask afterwards. Caught by its author before submission by diffing the derived job against the one it replaces
  until the only difference was the command list. **This is the same inheritance error as pricing a mixed sweep from
  a uniform sweep's throughput, one layer down**: the thing carried over is invisible because it was never written
  down as a choice (algo, 2026-12-16). **A per-arm cost is not an estimate you can inherit.** (algo, 2026-12-16. Read this
  as the pair it is with the process-table guard above: the process table tells you a job is sick, the per-arm
  pricing stops you queueing a sick one.)
- Aliases only, as everywhere.

## What was measured

Evidence is in `runs/2026-12-01-simbox-test/` on the box. Same 664 runs at 48/96/144/188 sims at once, unpinned
and pinned (2,750 / 4,300 / 5,340 / 4,930 unpinned, 5,570 at 144 pinned, 6,490 at 188 pinned). Per-run time rises
with load even with idle cores (63 s at 48, 97 s at 144), so a shared resource (memory bandwidth, clocks or L3)
limits each run. Pinning does not remove that limit; it does stop the scheduler from scattering the engine/plant
pairs once every core is busy.
