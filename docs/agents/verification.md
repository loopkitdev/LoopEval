<!-- Role overlay. Loaded via ROLE.md; see AGENTS.md → Roles. -->

# Faithful replay and verification

The shared standard every role checks its own work against before reporting it. The **review** role
(`docs/agents/review.md`) runs the same checks independently, on top of that self-check, never instead of it.
Nothing downstream of a failed identity check or an unverified replay means anything.

## Case studies — "is the simulator (and the candidate) behaving correctly?"

Plot a specific scenario — BG, insulin delivery (basal staircase + boluses,
auto vs manual), patient IOB, and algorithm state (COB, RC, momentum, forecast) — for a
window around an event, and verify the simulator and candidate are doing what they
should. See **[docs/CASE_STUDIES.md](docs/CASE_STUDIES.md)**; the renderer is
`loopeval_analysis.case_study.plot_case`.

---

## Methodology essentials

- **`simulate --candidate-counterfactual` is the primary tool** for outcome questions.
  Counterfactual physiology: `counter_BG[t+5m] = counter_BG[t] + insulin_effect(candidate
  doses) + observed_ICE(real)` — the person's non-insulin physiology (carbs, exercise,
  sensor noise) is carried into the counterfactual via ICE computed from the real trace.
  Add `--candidate-infer-sensitivity` (the fidelity model) for whole-algorithm sweeps.
  Full detail: `docs/simulator-guide/README.md`.
- **`--decision-time-replay`** replays decisions on the fixed real history without
  acting — for same-input dose comparison and single-decision anatomy (both arms see
  identical inputs; no feedback).
- **Replay-verification process (verify accurate replay in THIS order):**
  1. **Forecasts first.** Every DTR forecast must match the field's recorded `bgForecast`
     within a **few mg/dL**, ranked **worst-case (max point delta), not average**. Compare
     only IOB-aligned, same-dose-state cycles (a field record whose IOB is post-a-just-decided
     dose is not comparable to a pre-dose sim forecast). t0 agreement is meaningless (shared
     current CGM value).
  2. **The ONLY accepted uncorrectable exclusions** — a mismatch gets a pass *only when
     concretely proven* (never assumed) to be one of: **(a) cancelled/incomplete bolus**
     (field thought a bolus was in progress/complete but it failed/was cancelled →
     `requestedBolus` ≫ delivered `normal`, syncId amount ≠ delivered, transient IOB
     spike-and-revert); **(b) backfilled BG** (a reading Loop got late — undetectable
     directly, but shows as a missed loop cycle); **(c) CGM sub-second wobble** (timestamps
     stored at second precision → tiny only). Anything else is a **real discrepancy to fix**
     (decoding / settings / model), not an exclusion.
  3. **Then dosing.** Only after forecasts match, compare the dose computed from those
     forecasts: target **<= 0.05 U (bolus) or U/hr (temp basal)**, worst-case.
- **Identity checks are mandatory** after any simulator or dose-path change: identical
  baseline/candidate configs ⇒ Δdose ≈ 0 every step and counter == sanity. A failed
  identity test invalidates everything downstream.
- **Reference traces: `python scripts/golden.py check`** runs one short case per simulation mode
  (frontier counterfactual in all three manual-bolus policies, integral RC + GBAF, time-based AF, temp
  strategy, custom curve, swapped schedules, patient ISF, fixed grid, both identities, decision-time
  replay, open loop, OpenAPS and Loop-mimic candidates, external plant with and without its person acting) and
  compares every trace field with the recorded references. A change that should move nothing must
  come back all identical; a change that moves numbers on purpose names the cases it moves in its
  commit and re-records them (`record --only …`). Plant cases replay a recorded transcript and stop at
  the first request that differs from it, so the doses sent to the plant are checked too.
- **External plants: reconcile what the plant received.** After a change to the dose path
  with `--external-plant`, the insulin the plant reports receiving must equal the candidate's
  delivery stream over the same window (and plant boluses must equal the trace's `plantBolusU`).
  Identity can't see this: Loop's IOB counts a dose the body never got, and every step still
  looks self-consistent (8e86860 sent no plant bolus to the plant at all).
- **A variance-suppressing mechanism is checked on the LEVEL distribution — SD and IQR in mg/dL — and the
  increment check that everyone reaches for first will pass.** A body can suppress multi-hour excursion amplitude
  while leaving five-minute noise exactly alone, so a 30-minute-increment SD ratio of **0.99x** and a steep-fall
  share of **0.98x** are two clean numbers about a body whose level distribution has lost a quarter of its width.
  The instance: a staged body reads **TIR 72.64 against engine replay's 72.61 at its own x1.00**, an apparently
  perfect match, and at matched mean glucose sits **+4.3 TIR above the body it is trying to model** — better than
  the thing it models — on level SD **0.835x**, CV **0.797x**, IQR **0.745x**, p5 **106.6 against the field's 85.3**.
  **Report SD and IQR in mg/dL.**
  **CV carries a precondition and it is not optional: it divides out the quantity under repair, so on a body with a
  level fault it is partly a measure of the fault.** One arm reads CV **1.034** — essentially the field's — purely
  because SD *and* mean are both low (45.29 over 132.1 against 49.06 over 145.8), while its SD ratio is **0.925**:
  eleven points of ratio apart on the same arm. **Use CV only on a level-matched body**, and where the body is
  level-matched by construction CV and SD agree, which is exactly what makes CV look universal and is how this one
  hides.
- **Compare bodies at matched mean glucose, by interpolating each one's own needs dial — never at a shared nominal
  setting.** A mechanism that shifts the operating level otherwise takes credit or blame for the shift: read at its
  own x1.00 one brake looks like a lows-only fix with TIR almost still (69.32 -> 69.76), and at matched level it
  closes **77%** of the TIR gap. Same construction as `frontier.lift` against the dial, applied to bodies instead of
  candidates. `matched.py` and `lvl.py` in `runs/2026-12-16-earned-rvse/` do both on any per-person outcomes table.
  (Measured on two harnesses independently, 2026-12-16: the arms and the collapse are earned's, LESSONS 24; the CV
  precondition and the second confirmation are ice's, LESSONS 307. Incidental to both, and the best evidence either
  has for **engine replay as the proxy**: each one's replay anchor reproduces its field's spread — ice
  1.048 / 1.023 / 1.043 on 270 people, earned 0.996 / 0.994 / 0.989 on 86.)
- **Deployment-faithful config per dataset**: match the deployed insulin model, RC mode
  (`--integral-rc` for IRC eras), Loop-main emulation flags
  (`--no-mid-absorption-isf --no-gradual-transitions-gate`), overrides
  (`--apply-overrides`), and edited-carb reconstruction (`--carb-revisions-json`) —
  otherwise replay differences get misattributed to the candidate.
- **Disruption handling**: clamp delivery during pump outages (`--outages-csv`), skip
  cycles on stale CGM (`--cgm-stale-guard-min 5`), and score with the disruption
  *interval* excluded (`loopeval_analysis.scoring.score_counterfactual`, `post_hours=0`).
- **One scoring exclusion, and only one** (project, 2026-12-15): the **outage interval**,
  `post_hours=0`, **empty CGM-gap list**, the reading before a gap **kept**. A gap holds no
  samples, so excluding it changes nothing on a sample metric, and dropping the valid reading
  that brackets it has no principled stopping point. One shared function computes it; a stats
  file records the policy and its mask file with a hash, so a convention cannot travel
  unrecorded. Two conventions in circulation is what forced a baseline rebuild (lesson 8).
  Measured, so the cost of the old one is known: also excluding the pre-gap reading moves a
  paired lift by −0.0003 TIR with no donor changing sign, so stored stats scored that way are
  readable **for deltas** — they just cannot be mixed with freshly scored ones in one table.
  Excluding a *recovery window after* a gap is a different proposition: 60 min moves absolute
  TIR by +0.44 and flips 7 donors in 250, so it is adopted only as a fidelity exclusion with
  evidence that post-gap replay is measurably less faithful, never on the argument that the
  controller was flying blind (`runs/2026-12-15-review-rescore304/gappolicy.py`).
- **A received-time gate belongs to decisions, not to outcome measures — and the day-selection question is a
  separate one from the gate.** A replay admits a glucose sample at `t` only if the controller had *received* it
  by then; that is a causality requirement on what the controller could act on. **An outcome measure asks what
  the person's glucose did, and that is true whatever time the uploader synced** — a reading that backfilled
  overnight is still a reading of a real low — so a field-side outcome window is correctly defined on **sensor
  time over the calendar**, with coverage entering as a rate denominator and never as day selection (additive's
  formulation, 2026-12-16). Two consequences follow, and they pull in opposite directions, which is why both
  have to be said: **do not apply the gate to the field side**, and **do still check that the two sides of a
  replay-versus-field comparison describe the same hours**, because where an arm cannot step, its predicted
  change covers a *selected* subset of the window — on one measured cohort the choice of day mask moved a field
  mean ΔTIR from +1.14 to −0.34. The cheap bound on how much the selection costs is to recompute the field side
  under the gate and compare: on 127 scored events the field ΔTIR moved a mean of **−0.052** with a worst event
  of 3.21, negligible against that pool's −2.7 prediction bias. **One event is the instructive case rather than
  the exception**: a pre-window whose live share is **0.000** — every reading arriving more than 15 min late —
  has no baseline at all under a gate, which argues for the clock-defined construction rather than against it.
  **Where the selection risk lives is structural, and it is worth knowing which kind of tool you hold: a replay
  arm can fail to step and then predict over whatever survived; a forward simulator has no such failure mode,
  because it generates the window rather than reproducing it** — measured on 60 runs of one forward arm as
  20,156–20,161 samples each at 1-minute resolution over a 14-day window, finite count equal to total in every
  run, no run with a gap (the 5-sample spread is an edge effect at the window end). **That is not the forward
  tool being better**: it buys the property by giving up the field's own trajectory, which is the frozen-behavior
  trade in the other direction. **The check is three lines — sample count per run, finite count, and whether they
  differ** (additive, 2026-12-16).
- **A correct mask on the time axis says nothing about the window list underneath it, and the two failures look
  identical in the output — both simply make an arm's mean quieter.** Checking a shared-mask construction for
  the hazard "a field-derived mask admits hours the arm could not step, so its episodes are absent rather than
  short" found the mask sound — it is applied as a per-arm **row filter**, so an instant the arm never produced
  is never scored and cannot read as quiet, with arm-kept / field-clean coverage exactly 1.000 on 344 of 350
  windows — and found the real exposure one axis over. **Six of 350 windows carried a field value and no arm
  value**, because the field row is appended before the arm loop while an arm under a minimum step count returns
  nothing, so the two sides averaged over **different window lists**; and one arm file was a **zero-column
  parquet** behind 221 hours of field-clean time, swallowed by a bare `except Exception: continue` that printed
  nothing. **So: reconcile the window list as well as the time axis, and print it** — `DROPPED <arm>: n of N
  windows produced no scored row while the field kept theirs`, with the ids, plus any unreadable file by
  exception type. Whoever copies a mask construction copies the reconciliation print with it (ice, 2026-12-16).
  **Two conditions on that print, from the author who built it.** Record what was *asked for* **at ask time**,
  never by reading the output directory afterwards — a `want` derived from what was produced makes the print
  reconcile only with itself. And treat reconciliation as **necessary, not sufficient**: the same author's count
  balanced as `1,556 = 0 + 0 + 1,556 + 0` while being entirely wrong about what those rows were.
- **The construction that makes a day mask irrelevant: make each side a difference over one window.** Where both
  sides of a comparison are *differences* — a reference as post-window minus pre-window, a prediction as one
  window replayed twice — any mask is common-mode **within each side separately**, whatever the two sides'
  masks are, and no day-matching is needed. The +1.14 → −0.34 instance that motivates the matching rule came
  from comparing **levels** on two day sets. So prefer the difference form; **where a level is unavoidable, name
  and match the two day sets explicitly**, and note that matching on outcome covariates is not a substitute for
  matching the days (eda, 2026-12-16).
- **Inside one mask, the two sides can still be different quantities — per slot against per row.** The same check
  found the field side deduped to 5-minute slots while the arm side was not: **94 of 343 windows carried more
  than one arm row per slot, up to 1.795×**, with the minutes computed as `kept_rows × 5` on the assumption that
  every kept row is five minutes. **Priced rather than assumed small**, which is the part to copy: deduping moved
  the anchor's t<70 by **+0.0027** and its headline from +0.332 to +0.335. The figure stood, and it is worth
  knowing it stood by 0.003 rather than by argument.
- **An upload-visibility share is not a count of lost steps.** The two gates are nested, not two settings of one
  threshold: a cycle is dropped first on reading-**timestamp** proximity, which never consults the received
  time, and visibility binds afterwards on the already-filtered slice. So an arm's lost steps are the **union**
  of both causes while a visibility share measures only the upload one, and the two agreeing on a given donor is
  a property of that donor — on a backfilled night the timestamps are regular, a stale-reading guard passes, and
  visibility is what stops the step. **Quote them separately or not at all** (replay and trio, 2026-12-16).
- **Stamp the mask into every stats record you write, and build the two together.**
  `scoring.build_exclusion(index, outages_csv, cgm_gaps, post_hours)` returns `(mask, record)`:
  `mask_policy` (derived from the arguments actually used, so passing gaps yields `custom` and
  cannot claim otherwise), `mask_post_hours`, `mask_cgm_gaps`, the pool-relative `mask_outages`
  path with its `mask_outages_sha256`, and the counts `mask_outages_n` / `mask_cgm_gaps_n` /
  `mask_excluded` / `mask_steps`. Prefer it to `exclusion_mask` plus `mask_policy()`: those are two
  statements of one fact, and a record that *declares* a policy instead of *observing* the mask
  beside it is worse than no record, because the next reader trusts it. A mask that excluded
  nothing then says so numerically rather than by absence, which is the lesson-7 trap written into
  the record. A stored stat whose record does not say what it masked cannot be compared with a
  fresh one — the stamp, not the directory name, is what makes a baseline reusable.
- **A rule added to shared scoring code does not reach the jobs until the frozen copy is re-made.**
  Replays import the tree `LOOPEVAL_ANALYSIS` points at — a frozen copy of `analysis/`, named for the
  commit it was taken from — not the checkout: same file names, different contents, and the jobs
  always take the frozen one. (Which tree a given machine defaults to belongs in `PRIVATE.md` or a
  dated run note, not here.)
  So a policy added to `main` is inert there until someone re-freezes, and a stamp added without
  testing against the frozen path fails every queued job on its first replay. This is the
  split-rule failure AGENTS.md warns about in another guise — the rule on `main`, the code the run
  actually executes somewhere else. Test a shared-scoring change against the frozen tree, and have
  any fallback derive its record the same way rather than assert a policy string.
- **Re-scoring from stored glucose arrays: two traps, each silent.** Both have produced
  confident wrong numbers, in opposite directions.
  **(a) A missing mask file reads as "no outages".** `read_outages_csv` returns `[]` for a
  path that does not exist, so a scorer that takes its data dir from the job commands scores
  every replay *unmasked* when those paths don't resolve (stored commands carry absolute paths
  from the machine that wrote them): one donor read 7,119 points instead of 1,411, worth +27 TIR, and turned a
  clean identity check into 296 donors "differing". Resolve the pool per donor and make an absent
  mask a hard error, never a default. A bed can span several pools: scoring only the first leaves
  most donors silently unscored.
  **(b) Mask timestamps are sub-second; don't truncate them.** Disruption windows carry
  fractional seconds and their ends often land on a CGM sample time, so flooring to whole
  seconds widens each window and drops boundary samples (one donor: 59 of 6,192 kept, 0.15 TIR).
  Compare at full precision.
  The check that needs neither: **bitwise equality of the stored glucose arrays** implies equal
  TIR, t<70 and t<54 under *any* mask, so an identity gate should be proven there first.
- **Absence must not read as a clean result.** The general form of the trap above, and the one to
  look for in any check you write: a missing outage file reads as "no outages"; a `pkill` / `pgrep`
  pattern that matches nothing reports "none running"; a record that names a policy it never derived
  reads as a verified policy; a filter that greps only for the success marker stays silent through a
  crash. **A check that cannot fail is worse than no check, because it gets quoted.** Make the empty
  case loud — a hard error, a null digest, an explicit count of what was excluded — so "nothing was
  there" is written down rather than inferred from silence. The same goes for a pre-registered
  threshold: an unreachable one (an `n` floor no band can meet) passes as a null without ever having
  been tested, so check that each bar is attainable on the data before the data arrives.
- **Hands-on is the default** (real boluses and carb entries pass through; manual
  boluses are IOB-resized by default so the candidate doesn't double-cover).
- Insulin actuation is **one-sided**: a controller can add or withhold insulin but never
  remove it. Lows prevention is therefore limited by how early delivery stops, and at
  the moment of most lows delivery is already at zero — keep this in mind when sizing
  the plausible benefit of any "dose less" mechanism.
