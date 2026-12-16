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
  **A reassuring null closes a question, and closes it harder the better the surrounding work looks.**
  The above says why a number from a measure that cannot express what it screens for is uninformative;
  this is why it is expensive. A silent null invites a second look eventually; a null that reads as a
  hazard excluded stops anyone looking, and the more rigorous the rest of the analysis appears, the
  more weight that clean number carries. Four instances across four roles in one day (2026-12-16), each
  a measure that *could not have produced a dirty number*, none of which failed: a sub-second duplicate
  screen whose floor exceeded its signal; an increment-based variance check that a collapsing arm passes
  at 0.99×; an exposure era that postdates what it screens for; a cell count measuring post-crossing
  recovery while reporting on the approach — a cell that a post-crossing term could fill, making the
  claim unfalsifiable by construction, since the mechanism being argued for and the one being argued
  against would both raise the number. Note its direction: the contamination made the candidate body
  look *better*, so it concealed a gap rather than inventing one. **In three of the four, the author was
  the person best placed to know the measure's floor and read the clean number as a result anyway**
  (formulation ice, observation earned). In the sharpest case the author had written down, 2m20s
  earlier and in the same file, the very fact that made the cell wrong — that the kernel fires only at
  or after a crossing — and still did not see they were counting post-crossing states. The guard that
  fixes it is two lines with the hazard named in a comment above them (`brake.py`,
  `runs/2026-12-16-earned-rvse/`): obvious once named, invisible before, which is the argument for it
  living beside the threshold rather than in a lessons file.
- **Quote a number from the record, not from a view of it.** Print `min()` and `max()` when a range is
  going into a sentence; print the value rather than transcribing it from a table you are reading; take
  an interval off the commits rather than off an account of them. Five instances in one afternoon
  across three authors (2026-12-16): a range quoted as 0.531–0.727 for a set running 0.469–0.742; "all
  601 settings" read as 601 measured replays; an index row restating a registered bar that the
  corrected section it sits above says not to restate; an architecture invented out of a printable
  pickle opcode byte that a byte scan ran together with the string before it; and a table of 17
  inheritance mismatches produced by a 600-character extraction window, where the declarations sat just
  past it. **The sharpest case is the one where the unreliable view was the author's own.** earned
  reported correcting a contaminated cell "ten minutes" after publishing it — in good faith, about an
  event two hours old that they had personally performed. The record says **2m20s** (`b1b0d6aa`
  12:36:57 → `2367d2bf` 12:39:17, chain and dates verified, both on `main`): wrong by a factor of four,
  in the flattering direction. The record was two commands away. So when an author offers their own
  account of a number as a convenience, that is precisely the moment not to use it — and a review that
  works from the paraphrase inherits the error whole, since no amount of care applied to a conclusion
  reaches a premise. Note which way the corrected figure cuts: two minutes is *stronger* evidence that
  the author's knowledge did not survive the writing than ten minutes would have been. **The companion
  instance is review's, twenty minutes later and worse placed:** telling that author this very clause
  sat "one line above" in this file, while it was still unwritten in a queue — the file's own owner
  reading their queue as the document. A wrong number at least looks like something to check; a claim
  about where a clause lives reads as navigation, and the owner of a file is the one person nobody
  checks. Two authors, two artifacts each had personally produced, both inside twenty minutes, both
  erring in the flattering direction: one made a correction look more deliberate, the other made this
  standard look more complete than it was.
- **Agreement between two samples is evidence only if something could have made them disagree** (ice,
  2026-12-16). Two complete scans of the *deployed* checkpoint set, on two hosts, agreed that one
  architecture was the only one in use — and were offered, and accepted by review, as independent
  corroboration. Neither host trains, so both were measuring how consistently one recipe had been
  copied around; the population they were being read as a sample of was never in either. The tell was
  available before either count. Conversely the same three archives settled the opposite question —
  whether one architecture had *no* checkpoint — because there the disagreeing instrument was in the
  set: the training host had already contradicted the other two about thirteen names, so its silence
  about this one carried information its agreement never did. **Say which instrument could have
  produced the other answer, and check it is one of the ones you ran.**
- **A check stops you reporting a wrong number; only an instrument that could disagree can falsify a
  premise.** These are different wins and only the second settles a decision. On one card the closure
  reasoning, the reconciliation and the positive control between them prevented three wrong reports —
  and the premise the whole task rested on ("22 of 23 architectures have no checkpoint") was false the
  entire time, and fell to going to the host that could say so. When a task's premise was established
  somewhere you have not looked, no amount of local rigor reaches it: the checks make your work
  correct, not your question worth asking. **A guard's scope also has to be checked against the
  specific failure it is invoked for, not the family it belongs to** — review argued a marginal
  deletion was safe because the loader now raises on an unrecognized arch, when the failure in hand had
  a *known* arch and a missing method, and would have passed the raise and died at `load_state_dict`. Knowing the floor is not the same as remembering it is the floor while reading
  the output — which is why *record the contrast value beside the threshold* has to be a written guard
  rather than a habit of care. The guard sits beside the number because the author's knowledge
  demonstrably does not travel the few minutes from building a screen to reading its output. Note what
  this clause deliberately does *not* say: that the clean number carries more weight *because* the
  surrounding work looks rigorous. The correlation is in the instances; the causal direction is not, and
  asserting it would be the same error the clause is about — a claim that reads as explained because the
  sentences around it are well evidenced.
- **Hands-on is the default** (real boluses and carb entries pass through; manual
  boluses are IOB-resized by default so the candidate doesn't double-cover).
- Insulin actuation is **one-sided**: a controller can add or withhold insulin but never
  remove it. Lows prevention is therefore limited by how early delivery stops, and at
  the moment of most lows delivery is already at zero — keep this in mind when sizing
  the plausible benefit of any "dose less" mechanism.
