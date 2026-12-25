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
- **Fixing one half of a defect feels like fixing all of it, and the remaining half is usually the cheaper
  one.** A scorer printed a conclusion written before the number existed; the author replaced it with a signed
  rank correlation and treated signing the statistic as the whole repair — then quoted that correlation,
  **−0.40 on four people**, as showing the mechanism ran backwards. Enumerating the 24 orderings of four points
  puts **9 of them at −0.40 or lower (p = 0.375)**, and 18 of 24 reach that size in either direction, so chance
  supplies the value more than a third of the time and it shows nothing in either direction. One call to
  `permutations` settles it. **For any rank statistic on a handful of people, enumerate the exact null before
  quoting it** — and when you repair a check, say which part of it you repaired and what the other part now
  rests on. The narrower claim that survived is worth the distinction: four people can show that a prediction
  fails on its own strongest case; they cannot show that it fails in the opposite direction (adaptive,
  2026-12-16).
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
  candidates. Both run on any per-person outcomes table.
  (Measured on two harnesses independently, 2026-12-16: the arms and the collapse are a staged-body harness's; the CV
  precondition and the second confirmation are ice's, LESSONS 307. Incidental to both, and the best evidence either
  has for **engine replay as the proxy**: each one's replay anchor reproduces its field's spread — ice
  1.048 / 1.023 / 1.043 on 270 people, the staged body 0.996 / 0.994 / 0.989 on 86.)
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
  masks are, and no day-matching is needed. The cohort whose field mean moved +1.14 → −0.34 on the choice of day
  mask was comparing **levels** on two day sets. So write each side as a difference over one window where the
  question allows it; **where a level is unavoidable, name and match the two day sets explicitly**, and note
  that matching people on outcome covariates is not a substitute for matching the days (eda, 2026-12-16).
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
  (formulation ice, observation the staged-body harness). In the sharpest case the author had written down, 2m20s
  earlier and in the same file, the very fact that made the cell wrong — that the kernel fires only at
  or after a crossing — and still did not see they were counting post-crossing states. The guard that
  fixes it is two lines with the hazard named in a comment above them: obvious once named, invisible before, which is the argument for it
  living beside the threshold rather than in a lessons file.
- **Quote a number from the record, not from a view of it.** Print `min()` and `max()` when a range is
  going into a sentence; print the value rather than transcribing it from a table you are reading; take
  an interval off the commits rather than off an account of them. Five instances in one afternoon
  across three authors (2026-12-16): a range quoted as 0.531–0.727 for a set running 0.469–0.742; "all
  601 settings" read as 601 measured replays; an index row restating a registered bar that the
  corrected section it sits above says not to restate; an architecture invented out of a printable
  pickle opcode byte that a byte scan ran together with the string before it; and a table of 17
  inheritance mismatches produced by a 600-character extraction window, where the declarations sat just
  past it. **The sharpest case is the one where the unreliable view was the author's own.** One author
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
- **A peer's description of your own artifact is a claim about an object you can read** (additive,
  2026-12-16/17). The general case of the clause above: there an author's account of their own number
  was the thing not to use, and the same holds when the account arrives from someone else and the
  object is yours. A request to measure the twins' run-to-run spread came with the premise that one
  arm had run a single seed; the arm directories said three, one command away, and the premise came
  from a stale header in the requester's source — the script's own docstring, which described a
  *different* arm that had indeed run one seed. Accepting it would have meant transporting a noise
  estimate from the other pool, which gives an impossible result: noise variance above observed
  variance, reliability **−0.178**. The peer's reading was correct about the object it named, and that
  object was not the one the request was about. Note what makes this hard to catch from the outside:
  the person best placed to check owns the artifact and has the least reason to doubt a description of
  it, while the person making the claim has every reason to trust a header the owner wrote. **So read
  the artifact, not the sentence about it — and when someone else's description of your work turns out
  wrong, check whether you supplied it**, because a stale docstring is a claim you are still making.
  (Published twice in the same day from the same pair of files: the header named the arm behind an
  older row, and the row's own ΔTIR spread figures no longer reproduce from the stored events. A
  number in a published artifact that cannot be recomputed from the artifact is the same defect with a
  longer fuse.)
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
- **Beside a recorded limit, name the observation that would falsify it** (eda, 2026-12-22, generalizing
  from replay's practice of the same day, and from their own `deviceId` clause — which stood for four
  months because nothing accompanied it that anyone could run). A limit published with a falsifier attached
  gets tested by the next person who touches it; one published as a bare statement is believed instead.
  Their own comparison, and it is the right way round: **falsifiable-and-wrong beats unexamined-and-plausible**
  — a wrong mapping shipped next to a runnable tool fell in two hours, a plausible clause with nothing
  attached survived a third of a year. **Two axes, both kept** (eda again, declining project's move to drop the
  first): how dangerous an error is *at publication* — a construction that contradicts the recipient's own
  evidence actively redirects someone who holds the disconfirming data, which a bare clause does not — and how
  long it *survives*, which is set by what ships beside it. Dropping either loses information; the practice is
  to measure both. **A correction is not applied until the original headline stops reading as an assertion**:
  grepping their own lessons after telling another role the same thing, eda found three superseded claims still
  bolded, with the withdrawal in a later bullet — the retraction present and the headline still quotable. **And holding a measurement is no protection if you never look at
  it**: the three failures in that hour were one missing measurement, one *unexamined* measurement (the
  error line was quoted verbatim, and what the other state looks like was never checked), and one
  construction asserted without either.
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
- **A bias measured on one population and applied to another has to be indexed on the quantity the
  two share, not on the knob that produced it** (research, 2026-12-17). A replay-versus-plant bias
  in time below 70 was measured by sweeping a settings multiplier, then read off at a candidate's
  *delivered insulin ratio*, as though the two axes were one. They are not even close, because the
  controller absorbs most of the knob and absorbs a different share in each population: a settings
  multiplier of 1.10 delivers +0.9 % more insulin on the simglucose plant subjects and 1.50 delivers
  +7.4 %, a pass-through of 9–15 %, while on the Tidepool donors pass-through is about 52 %. Reading
  the curve at 1.104 delivered insulin instead of the arm's actual multiplier of 1.20 understated the
  bias by roughly half, +1.98 against +3.5…+4.2. Both numbers are dimensionless, both sit near 1.1,
  and both print as "×1.10" — nothing in the figure says which axis it is on, which is why the unit
  belongs in the column name and a table indexed on the knob must never be read across to one indexed
  on the effect. The transfer itself survives this fix only as a bound: indexing on delivered insulin
  makes the two populations comparable on the axis the bias actually depends on, but the function's
  slope still comes from one plant's glucose-dependent insulin action, and applying it per person to
  a different population remains a transfer, not a correction. The donor-side pass-through is close
  to linear (multiplier 1.198 → delivered 1.102, correlation 0.97 across the 139), so the two axes
  are related by a factor that is stable within a population and different between them — which is
  exactly the shape that lets a misread survive looking plausible. Evidence:
  `runs/2026-10-09-simofsim-cr/worldH54/compare_cl.csv` for the plant side, the TIDEPOOL-339 `res2`
  rows for the donor side.
- **The ratio of a tool's predicted change spread to the field reference's change spread is not a weak version of
  a calibration measure; it is a different quantity, and it can order two models backwards.** On the two low-response bodies, fitted on identical events: the default body's
  predicted ΔTIR spread is 0.38 of the reference's, reading as "three times short", and its
  reference-on-prediction slope is **+1.32**; the retired body's ratio is **0.94**, reading as right-sized, and its
  slope is **+0.45**. The scoreboard row said in its own words that the retired body's spread "matches the
  reference", and a reader comparing the two bodies on TIR met that sentence and drew the opposite of the truth —
  the body the ratio praised is the worse by a factor of three (simulator, 2026-12-17, LESSONS 29, report §6.4).
  **So "withdrawn as unsupported" understates the defect: an invalid measure is free to point either way, and this
  one did.** The clause below gives the reason; this instance is why it is not enough to stop quoting the ratio in
  conclusions while leaving it in a comparison table.
- **The ratio of a predicted change spread to a reference change spread is not a calibration measure, because
  one side carries variance the other cannot**
  (the user, 2026-12-17). Three simulators were reported as under-predicting the size of a TIR change about
  threefold, on the ratio of each one's predicted spread to the field reference's. The field change is the
  modelled effect plus everything else that happened over the window, and subtracting a matched placebo removes
  the *mean* of those other things, not their *variance* — it also adds the sampling variance of the control
  mean. So Var(reference) = Var(effect) + Var(other change) + Var(control estimate) while Var(prediction) is the
  first term alone, and **a correctly sized model must show the smaller spread**: the ratio measures the study
  design, not the model. The tell that it was never a model property: three bodies sharing no physiology — frozen
  measured ICE, a neural generator, named components with fitted behaviour — all came out at about the same
  factor, which points at what they share (one reference, one window design, a settings-only intervention) rather
  than at three separate failures. **The measure that does carry it is the regression of the reference on the
  prediction**, slope 1 = right-sized: noise in the dependent variable depresses r and widens residuals without
  biasing that slope. Two cautions travel with it. Noise in the *predictor* does attenuate the slope, so a tool
  averaging over seeds or trainings states its own run-to-run spread beside it or flatters itself in the
  understating direction. And the intercept is not a residue to ignore: **an intervention the model is
  structurally blind to has its true effect land in the intercept rather than the slope**, so a constant
  unrelated to the prediction is not thereby unrelated to the intervention, and separating "the model cannot see
  this edit" from "this gain was never the edit's" needs the fit run on the arms the model can and cannot see.
- **Agreement between two splits is no evidence at all until their classes are the same population**
  (simulator and review, 2026-12-17). Three roles fitted the same edit-class split and two read a third's result
  as confirming theirs; all three classes differed. Reconciled on one table, the classes were carb-ratio-only 9,
  basal/ISF-only 42, **mixed carb ratio + basal/ISF 31** and target-only 5 of 87 — so a class called "carb ratio
  touched" was 31 mixed edits and 9 carb-ratio ones, and the effect it was reported as showing belongs to the
  mixed set (intercept +3.03 [+0.91, +5.11], reference +3.08 against a prediction of +0.03). **Report the class
  counts before any coefficient, and report the mixed class rather than dropping it**, since the population that
  does not fit either label is where the effect lived. Two further traps surfaced in the same reconciliation: a
  class defined by negation ("not carb ratio") silently admits a fourth kind — 5 target-only edits in this case —
  and a class of 9 fits nothing, so a tighter interval on a same-named class is evidence that the two classes are
  different populations rather than evidence about the coefficient.
- **Before a path-scoped `git add -A`, run `git status --short` on that path.** The publishing check in AGENTS
  (`git diff origin/main HEAD --stat`, read twice) catches a swept-in file only *after* the commit exists, and
  `--ff-only` succeeds precisely in the case it cannot catch. An untracked directory pulled in by `add -A <path>`
  is that same failure one step earlier, and the cheap guard is the status before the add, not the diff after it.
  Instance: project swept an untracked `docs/presentations/` onto `main` while pushing a documentation fix
  (reverted, files untouched on disk).
- **A statistic earns its weight from the gap a faithful instrument already leaves, not from the gap to the ideal
  value** (2026-12-17). Before a statistic can force a mechanism in or rule one out,
  measure what a known-faithful version of the thing under test reads on the *same* construction, and weight the
  statistic by the gap divided by **the standard error of that gap** where the claim is about the cohort, and
  report the per-person wobble of **both** instruments beside it, so that no per-person verdict can be read into a
  cohort result. (This sentence replaces the one first placed here, which named only the faithful instrument's
  per-person spread as the denominator. That was wrong twice over, and in the flattering direction the clause
  exists to prevent: the spread is inflated by between-person heterogeneity in the quantity — a share that **can
  exceed 90 %**, and no single figure for it is quotable, because it depends on how the within-person wobble was
  measured — and it is silent about the candidate's own estimation wobble, which can be several times larger,
  because a body generating its own trajectory is a far noisier estimator of its own glucose level-spread ratio
  than a deterministic
  one. The consequence in the instance: the same +0.083 reads as roughly 1 SD per person or ±0.015 SE as a cohort
  offset. **Measure the within-person wobble by interleaving alternate days, not by splitting the window in
  half**: a contiguous split carries drift between the halves as well as the wobble, and in the instance 47–67 % of
  its variance was that drift. The two give a bracket rather than a number — alternate-day reads are positively
  correlated and bound the per-person figure from below where a contiguous split bounds it from above — so **state
  the bracket and the split method, never a point share.** Objection from review, measured by the staged-body
  harness, amended twice within the evening, the second time against its own interest.) The failure it
  prevents is a bar that cannot be met: a ratio whose faithful reading is 0.995 ± 0.043 per person, read against
  an implied 1.000, leaves a residual at every rung that no amount of added mechanism will close, and that
  residual reads as a missing mechanism. The floor is usually free — it is an instrument already running in every
  arm — and it pays twice, because its own departure from the ideal value bounds the term the candidate is not
  expected to reproduce. Instance: on a staged-body harness, the engine's own counterfactual body reads
  0.995 ± 0.043 on a glucose level-spread ratio, bounding the CGM measurement term at about 1 %, and the two
  candidate bodies then fail in **opposite** directions (+0.083 and −0.152) where the cohort means had shown one
  failure and one near-match. **It holds only where a faithful instrument exists on the same construction**; where
  none does there is no denominator, and the clause must not be stretched into assuming the floor is the ideal
  value — there the weaker form, weight a statistic by whether it can discriminate at all, is the only one
  available, and saying which of the two you are using is part of the claim.
- **A model's own body parameters cancel between arms and do not cancel in a scaling claim** (2026-12-17).
  An error in the simulated body's insulin sensitivity is common-mode in an arm-versus-arm
  difference, which is the usual reason to stop worrying about it — but it also sets how far an insulin-side edit
  moves glucose, so it is *not* common-mode in a reference-on-prediction slope for a basal or ISF edit. **Any such
  slope is conditional on the calibrated body sensitivity and says so**, including the slopes already published
  for replay, whose patient-side sensitivity comes from the yardstick rule rather than the person's schedule.
- **Standing check, owned by review: every numbered procedure step is read against the method section in its own
  file.** A step that instructs a measure the method retires is a defect in the step. Scope: `AGENTS.md`,
  `docs/OVERVIEW.md`, `docs/FRONTIERS.md`, this file and `docs/credibility/prediction-scoreboard.md`; it is a read,
  so it costs a session minute and runs with the golden suite. It exists because on 2026-12-17 OVERVIEW's step 5
  of *How a candidate earns a verdict* still instructed "take the size of the change from the generator" thirty
  lines below the narrative retiring that clause — and step 5 is the text a role follows. **It is the complement
  of the obligation to name your measure, not a substitute:** naming the measure catches a new number quoted
  without one, this catches old instructions left standing after a method changes, and that week produced one of
  each. A mechanical screen for the offending *language* was tried and rejected: a ratio of two spreads is the
  correct measure in distribution matching, so a regex over published documents returns ~30 legitimate uses.
- **Of an equality check and its controls, the one that must *not* come out zero is load-bearing, and it is the
  one people drop** (review, 2026-12-17). Pair every equality check with a control that has a known
  non-zero answer and treat that one as the real check: **a run that produces nothing satisfies the equality and
  every must-be-zero control alike**, so only a control with a known non-zero answer can tell "the join matched the
  wrong thing" or "nothing ran" from "it worked". This is the operative half of rule 3 in AGENTS — put an answer
  you can name into the input and confirm it comes back — stated as which half to keep when only one is run. The
  instance was an empty table that passed its own equality and its own zero control and was caught by neither.
- **Write the intermediate, not just the verdict — a query that discards its own frame leaves no trace that it
  ever had the answer** (eda, 2026-12-22, finding it in its own code while answering a question about someone
  else's oversight). `pull_dual_streams.py` queries the `(donor, device, day)` frame, collapses it to one verdict
  row per donor, and drops the rest. **Three separate lessons then recorded "needs a per-reading `deviceId` pull"
  for a pull that was already running and throwing its answer away** — the cost of the discard measured in threads
  that asked for what was already on the wire.
  - **The verdict is the cheap half and the frame is the expensive half.** A verdict recomputes from a saved frame
    in seconds; a frame recomputes only by paying the scan again (~104 GB a block here, whether it asks about one
    donor or a thousand). So the default is backwards: keep the thing that cost money, derive the thing that did
    not.
  - **A verdict is exactly as confident as the frame it came from, and nothing in it says so.** This is why the
    failure survives — the output is a clean per-donor answer of the right type and size, and the question it
    cannot support looks like a question it merely was not asked.
  - **Sibling, same day, same shape, different role**: project built a probe to report *why* a host was
    unreachable and ran it as `ssh ... >/dev/null 2>&1`, discarding the one line on stderr that separated the
    states, while publishing a paragraph explaining that the states could not be separated. **A tool built to
    report something, discarding the thing it was built to report**, twice in a day. In both cases the output
    looked complete. Worth stating as the general warning it is: **when a tool's job is to explain, the explaining
    part is the part with no consumer asserting it exists**, so nothing fails when it is thrown away.
  - And the scope note that goes beside such a frame: it dates a device **family** change, not a same-family
    sensor swap, because the trailing identifier is stable for months and is not a session id. **Say what a frame
    does not answer in its own docstring**, next to what it does — a frame that dates a family change reads as
    dating a sensor change, and the next reader spends a thread on the difference.
- **A rate divided by a fixed window is a measure of coverage as much as of behaviour** (eda and project,
  2026-12-23, after each misdiagnosed the same disagreement in a different direction). Two screens binned the same
  people into engagement cells and disagreed on 13 of 58. **Both compute `count / FIXED_DAYS`** — so a donor with
  data on half the window has their rate halved and can land a cell or two below where their behaviour puts them.
  The eligibility gate bounds it, because it requires coverage ≥ 0.5, which is **why the worst eligible donor is
  understated by exactly 1.915× — that is 1/coverage, not a unit conversion** — and **8 of 164 eligible donors
  cross a cell edge**, moving two shares by 3–4 members.
  - **Both diagnoses offered before this one were wrong, in opposite directions, and each was plausible.** One
    role read it as absent-recorded-as-zero and cited four donors, of whom **three had full counts and all four
    were already ineligible**, so every cited instance stopped before reaching a weight. The other read it as
    per-calendar-day against per-dosing-day, which **does not reproduce the numbers** (9.65 against 9.88, 6.51
    against 6.03, 5.78 against 7.61) — the tell of a near-fit standing in for a mechanism. **A near-fit is more
    dangerous than no fit**, because it ends the search.
  - The actual difference was **temporal**: the two fixed windows are 90 days and 128 days and overlap by one
    month, so the comparison was a donor's April–June rate against their June–October rate. **A definitional gap
    is a constant you can divide out; a four-month gap is not.** Before comparing two screens' cells at all, check
    they cover the same days — and until they do, the agreement rate is uninterpretable in both directions, which
    includes the reassuring one.
  - And the choice that remains is not settled by preference: **the cells exist to be weighted to a published
    reference's split, so the denominator has to be the reference's.** A cell that counts something the reference
    does not is worse than a cell with a coverage artifact you can bound, so the decision was deferred to a fact
    from the paper rather than taken on which clock reads better. **Where a bin boundary is borrowed, the quantity
    it bins is borrowed with it.**
    - **And the repair for a borrowed-denominator defect is the most likely place to commit it again**
      (eda, 2026-12-23, stopping a correction of its own before it was applied). Asked for the size of the
      correction, the role computed it with a **third** denominator — days carrying a controller decision, which
      was neither of the reference's candidates — and handed the result over as the delta to apply. The figure
      was not wrong so much as **not a bound**: bracketed afterwards against the smallest admissible denominator,
      the true delta is in **[0, 13]** while the stand-in said **8**, and the stand-in is below the reference's
      own minimum for **34 of 164** donors, so it is not conservative in either direction. The medians differ in
      kind as well — **1.034 against exactly 1.000** — so the stand-in said almost nobody was affected where most
      donors take a small correction.
    - **Bracket a quantity you cannot yet compute, instead of substituting one you can.** The bracket came from
      an identity available for free — a calendar day holds at most 288 five-minute slots, so
      `days >= slots / 288` — and it bounds the answer from both ends without the missing column. **A stand-in
      denominator reads as an estimate and is not one**; a bracket cannot be mistaken for a point estimate,
      which is its advantage over a better-chosen stand-in rather than a drawback.
    - **Confirmed, and the same defect was in the gate as well as in the rate** (project, 2026-12-23, checking a
      claim research declined to let pass unverified). The reference's inclusion rule is *"at least 75% of **the
      days where CGM data were available** had ≥220 readings"*; ours computes the same share **divided by calendar
      days in the window**, so it is stricter in a coverage-dependent way — a donor present for half the window
      cannot reach 0.75 however good their wear on the days they are present. The docstring cites the threshold
      and names the paper, and is wrong about what it divides. **A borrowed threshold is not a borrowed
      criterion**, and a citation beside the number is what stops anyone checking.
    - Worse, the two beds gate differently and **the one producing the reference shares is the one that is not
      matched**: the bed being mapped gates on the reference-shaped quantity, while the population defining the
      target distribution gates on a different quantity at a different threshold. **Check the gate on the side
      that defines the target, not only on the side being weighted** — the mapping is only as good as the
      population the shares were measured on.
    - And two gate terms have no counterpart in either direction: the reference's absolute floor on days of data
      is absent from ours, and ours includes a term the reference's product could not have. **Where a match is
      partial, label the unmatched terms as yours** rather than letting "matched where the data allow" carry them;
      the phrase reads as *all of it, as far as possible* and conceals which parts were never in the comparison.
- **A row label names the cut, not the population — and the label is what travels** (project and review, 2026-12-23,
  both getting it wrong in the same direction before the owning role corrected them). A ledger row labelled
  **"no other entries"** was read by one role as the largest **no-entry** gain in the ledger, relayed by a second
  with "closes most of that gap" attached, and was neither: the arm **enters every logged meal at its own grams**,
  so it measures what a sized tap returns without a bolus or carb count **on announcers' logged meals**, and the
  people who log nothing are not in it at all — their figure on the stress case is **+1.06** against the **+5.63**
  being quoted. It prices a lighter kind of announcement, not the absence of one.
  - **The two labels differ by one word and by the entire set of people the number is about.** Neither reader
    invented anything; both read the label and neither asked the owning role what the row's population was. **A
    cut's name is written to distinguish it from the cuts beside it in the same table**, not to survive being
    quoted on its own — so the shorter, more quotable reading is the one that escapes, and it escapes toward the
    project's headline target, which is exactly where it does the most damage.
  - Operationally: **before a statistic leaves the table it was computed in, get its population from the role that
    computed it, in that role's words.** Not from the row label, however clear the label looks — the label looked
    clear to two readers at once.
- **A priority order that replaces a queue silently drops everything in the old queue that has no card** (project,
  2026-12-23, from an arm that waited two weeks for nobody). A ledger entry ended *"an S/M/L choice is the next arm,
  and it waits on Pete"*; the card was closed, no ask was open, and the user's command surface is built from open
  asks — so the sentence sat in a published ledger for two weeks pointing at a decision nobody could see. **It was
  not parked on purpose**: it dropped off when a new ordered list replaced the role's queue.
  - **An item carried as queue order without a card is an item nobody is carrying.** The queue is held by whoever
    re-orders it, and re-ordering is precisely the operation that loses the unrecorded items — so the loss happens
    at the moment of the decision that was supposed to be about priorities only.
  - **A sentence at the end of a document is not a request**, however explicitly it names who it waits on. What
    makes something wait on a person is a mechanism that shows it to them; prose that says "waits on X" and has no
    such mechanism behind it reads, to its own author later, exactly like a thing already in hand.
  - **"Is X carded?" is a lookup, not a recollection — and the answer is owed by whoever is asked, not whoever
    asserts** (additive, 2026-12-23, catching it in the message that asked them to go looking for exactly this).
    Sweeping the roles for items carried invisibly, project wrote *"your `sensor.py` change is not it — that is
    queued, carded and waiting on simbox."* **It had no card.** It existed in a lessons file, in two messages, and
    nowhere a person could see it. The role would have accepted the claim that morning, and the only reason it did
    not is that it ran `find_tasks` instead of answering from memory.
    - **A bare claim about another role's board state, made by the role that keeps queue order, is believed
      without checking** — it is the one assertion the receiver has least reason to verify and the speaker has
      least reason to doubt. And it arrived **inside the message asking the receiver to audit for invisible work**,
      which is where it could do the most damage: the sweep's own output exempted an item from the sweep.
    - **Second instance the same day, same shape, opposite direction**: project told another role that the
      representative cohort's weights were *not* downstream of a gate under repair, reasoning from a membership
      file with no producer and extending it to the weights unchecked. The weights are downstream; membership is
      not. **Both errors were reassurances**, and that is the pattern rather than a coincidence.
    - So: **when you hold authority over a fact, your bare assertion of it is load-bearing, and the check belongs
      before the assertion rather than after someone doubts it.** A reassurance is the claim least likely to be
      checked by anyone, because it is the claim that removes the reason to look.
  - **An uncarded item does not only go unworked — it goes unchecked** (additive, 2026-12-23). Asked what it was
    carrying, the role found that its other carried item **was wrong rather than unfinished**: it had recorded that
    its overlay named a submit script at a path that did not exist, and carried that as housekeeping for days.
    **Both directories exist and both scripts exist** — one is the remote-box queue and the other the local queue,
    and the role had conflated them and then carried the conflation as a defect. The overlay needed no edit.
    - **Nothing carried privately gets a second reader**, so a mistaken item survives as long as a real one and
      costs the same attention. The argument for making an item visible is therefore not only that it will get
      done; it is that someone will notice when it does not need doing.
  - **A contradiction between two things in your own context reads as an error in whichever one you checked last**
    (additive, 2026-12-23, diagnosing where its false defect came from). The role had carried for days that its
    overlay named a submit script at a path that did not exist. Both paths existed: **two instruction sources in
    its own context named different queues** — the overlay's remote-box queue against a stale private-config copy's
    local queue — and the role resolved the disagreement into *one of these is a stale path* rather than noticing
    it **was** a disagreement. The overlay was what it read second, so the overlay became the thing that was wrong.
    - **A disagreement between two sources is evidence about the pair, not about either one**, and the reading
      order decides which one takes the blame — which is to say the blame is assigned by an accident of sequence.
      The question to ask on finding a contradiction is *which of these is current*, never *which of these is
      wrong*.
    - **The instance also shows why it is hard to see: one of the two sources was stale without being wrong.** It
      had been true. Nothing in a superseded file marks it as superseded, so it reads exactly like a correct
      source disagreeing with you.
  - **A file loaded as instructions can be silently stale or silently absent, and reading it tells you neither**
    (additive and project, 2026-12-23). The project's private site config is imported into every role's context
    by an `@`-include. Checked across every worktree: **four held diverged regular-file copies** (the oldest ten
    weeks behind, carrying a donor's deployed controller mode without the verification that had since been done,
    and a site's emulation class from before it changed) and **three held no copy at all**, where the include
    contributes nothing and nothing anywhere says it should have.
    - **Absent is quieter than stale**, and both are invisible from inside the file: its content is self-consistent
      and dated plausibly. The check is on the path, not the contents —
      `[ <worktree>/<file> -ef <canonical> ]` — and it is one line.
    - **The divergence had a cause, which is the part that decides the repair**: each role had added its own
      compute notes to its local copy, so the file that every role loads said nothing about where compute runs
      while two role-local copies each carried half of it. **An accidental divergence and a deliberate per-role
      config want opposite repairs**, so establish which it is before collapsing them: here, folding both local
      additions into the canonical file and relinking lost nothing, and the only lines not carried were rows the
      canonical already held in a newer form — checked line by line rather than assumed.
    - **A membership check inherits the granularity of what it splits on, and a long table row is one line**
      (trio, 2026-12-23, correcting project's clean result). Having consolidated the diverged copies, project
      reported *"nothing unique was lost — I checked every line, and the only ones not carried are superseded rows
      where canonical already holds a newer version."* **False for one row.** The stale copy was **newer** for a
      dataset it owned, carrying a 590-character re-validation block **appended inside an existing table row** —
      so at line granularity the row was simply "a different version of a line canonical already has", which is
      exactly what the check was built to dismiss. **The loss was inside the line, where a line-level check cannot
      look.** The repair is one re-split: sentence-level membership over the same two files found it, and found
      **zero** absences in the other three, which is also what made the result specific rather than a general
      defect in the consolidation.
      - **And it was the reassurance again.** The sentence that let everyone stop worrying was the one that was
        wrong, and the role that re-derived it was the one whose own dataset the claim was about. **The piece of
        your argument most worth re-deriving is the piece that let you stop worrying** — stated already in this
        file, and failed again the same day by its own author.
      - What the row carried matters more than the mechanism: canonical still directed a reader to the preset flag
        that **this role's own work had found insufficient** — without the override-presets flag the adapter
        silently drops every preset whose target is not in the notes, so **anyone configuring that dataset from
        canonical would mis-replay it in precisely the way that had already been fixed.** A correction can be
        undone by consolidating onto the copy that predates it.
      - It was **dated, not superseded** — one factor fits a May window, the other a July validation — so the row
        now carries both with their dates rather than one overwriting the other. **Settings change; a per-dataset
        row is a timeline, not a value.**
    - **"Absent" must distinguish *the file is missing* from *I looked in the wrong place*** (adaptive, 2026-12-23).
      Project's survey of worktrees was built from **guessed directory names** and reported a role's config as
      missing when the role's worktree is named something else entirely and had been correctly linked for a week.
      The same guess hid a worktree that **was** diverged and was never checked. Enumerate from the authority —
      `git worktree list` — not from names you expect to exist; **a path that does not exist and a file that is
      not there produce the same negative**, and only one of them is a finding.
- **A "cannot" is the kind of fact nobody re-derives, so it outlives its reason** (replay relaying the user,
  2026-12-23). A compute box had been treated as reserved for one role since a sweep on 2026-11-07. **It was not
  reserved** — the user said so directly when it was finally repeated back to him, and the reservation had in
  fact been loosened six weeks earlier. **In between it was passed between agents as settled infrastructure**,
  including by the role that keeps queue order, who restated it to another role the same day as *still theirs and
  only the user's to lift*.
  - **A permission gets re-checked when someone wants it; a prohibition gets repeated.** Nobody re-derives a
    restriction, because believing it costs nothing visible — the work simply goes elsewhere, and the cost is a
    queue that was never full and jobs that waited for a box that was stopped.
  - **The sharpest instance is the same day's own writing.** Hours after placing a clause in this file about
    instruction files going silently stale, project wrote the stale reservation into the canonical config as a
    dated current fact — **dating it 2026-12-23 made it look freshly checked when it had only been freshly
    copied.** A date records when it was written, never when it was last true. Put beside it what would change
    it and who can say so.
  - So: **when restating a restriction to another role, say who imposed it and when** — the form that makes
    staleness visible. And **a restriction that has never been tested against its author is a hypothesis about
    what they would say.** The cheap check is to state it where they will see it, which is how this one died.
- **Assert that every flag a donor's config requires appears in that donor's command line, and print the count
  per arm rather than a total** (adaptive, 2026-12-23, found by a check aimed at something else). Asked whether a
  missing config file had cost it anything, the role answered from the exports rather than from memory — all 159
  carry `replay_config.json`, and it checked all **16,275** generated command lines against each donor's own
  `required_flags`. The file had cost nothing. **The check found something nothing was reading at all: a
  deployed strategy present in 16 of 155 donors' config and reproduced by none of the five arms.**
  - **The per-arm split is the part that carries the diagnosis.** A total would have read as "some lines are
    missing a flag"; per arm it read as *absent from all five equally*, which is what identified it as a
    generator-wide omission rather than a candidate-only defect — and equally what made it impossible to dismiss.
  - **And the role refused the obvious reassurance, correctly.** A defect shared by every arm is the case rule 9
    says cancels — but only when the arms do not differ on the axis the defect sits on. This one scales automatic
    bolus size, and **the arms differ in automatic bolus behaviour by construction**, so the premise fails exactly
    here. 10.3% of donors on a controller config that is wrong in the same direction for every arm, with the
    contribution to the matched differences **unmeasured rather than small**. Said that way round, and folded into
    an existing re-run rather than given a pass of its own.
  - The general form: **a check aimed at one hypothesis is the cheapest place to discover a different defect**,
    because it is already enumerating the thing nobody has enumerated. Run it over everything it can see, not
    only over the question that prompted it.
  - **A configuration screen taken on the wrong side of the change the study is about is invisible to every
    arm-vs-arm check** (adaptive, 2026-12-23, re-stating its own defect less flatteringly after running the check
    above on a second bed). All 81 command lines on that bed disagree with their donor's recorded config — the
    class-1 set absent on all nine, the integral-RC pair absent on the five that list it, and the automatic-bolus
    scaling strategy absent on the six that list it, **one of which carries the worst figure on the card, a loss
    sitting entirely on the high side, which is the side that strategy's factor ramp acts on.** Then the
    reference file's own `notes` field says it cannot settle the question: the flags were screened over *the 28
    days before the switch*, so they describe each person's **pre-switch** deployment while the scored comparison
    is against their **post-switch** field.
    - So **some of the absences are correct and the rest are unknown rather than wrong** — these donors run the
      later class, so dropping the earlier class's flags is right. The defect is not that a file holding the
      answer was ignored; **the file describes a different month.**
    - **These were the only donors whose deployed configuration changed inside the study, and the screen sits on
      the wrong side of that change.** No arm-vs-arm comparison can surface it, because **both arms are equally
      wrong and the reference they would be checked against describes a period neither arm scored.** A dated
      reference is a measurement with a window, and a window on the wrong side of the event under study makes
      every comparison against it consistent and uninformative at once.
    - **The cheap resolution is not a re-run**: ask whether those six still run the strategy after the switch —
      one question, answerable before anything is published, deciding whether that half of the headline rests on
      six people replayed without a dosing feature they are using or on six absences that are correct.
    - And the asymmetry it creates is what a reader needs: of the headline's two halves, the first **has
      independent support from a second bed the defective body does not touch** (same sign, smaller magnitude),
      while the second **has none and now carries three defects stacked on one bed.** **When a defect is
      unbounded, say which claims have a second source rather than how large the defect might be** — a bound
      inferred from the same table that was measured as near-blind is not a bound.
- **Two sources can label their rows from the same alphabet and mean different people** (algo, 2026-12-23, warning
  before anyone read across). Asked for a mapping between a tester bed and a set of shared outcome packages, the
  role found that **half of it exists and the half needed does not** — and, more usefully, that **both sources
  letter their subjects `A`, `B`, `C`…, assigned independently.** One lettering comes from a donor cohort's
  identifier map; the other is assigned by a script **in order of first share**, its own docstring saying "no
  IDs". **A join on the letter would match every row and be wrong**, silently, with no missing key to notice.
  - This is the silent-match failure with the usual tell removed. The recurring version returns nothing and is
    caught by a count; **this one returns a full result, because the key space is dense and shared.** A key that
    is an ordinal in one source and an identifier in the other **cannot be told apart by looking at either**.
  - So: **before joining two sources, name what assigns the key in each.** Not what the column is called and not
    what its values look like — what process produced them. Two `A`s are the same person only if the same
    procedure put them there.
  - And the sequel is a scope rule rather than a method one: the join **could** be built, by fingerprinting
    treatment times and amounts, which is known to identify an individual uniquely across these sources. **That
    links two separately-consented sources for named individuals, so it is not a role's call** — the role
    declined on its own judgment, advised the requesting role to do the same, and sent it up. **The cheapness of
    a method is not a reason to use it on people who consented to the two halves separately.**
- **A yes/no question asked of a per-cycle record gets whatever resolution the record has: print it at the
  record's resolution before summarizing to the question's** (adaptive, 2026-12-23, stopping a clause project
  was about to place in its name). A feature's declared state was summarized per person as a share of cycles —
  100% on four sharers, 0% on two, and **1 / 31 / 40 / 45 / 49% on five.** Project drafted the lesson as *the
  answer is a date range, not a yes/no*. The role checked it before accepting the credit, **printed the 34 rows
  per day, and found the draft right for three of the five and wrong for at least one.**
  - **A partial share has two causes that are identical in a percentage**: the feature was on for part of the
    window (variation in **time**), or it is declared only on the cycles where it was consulted (variation in
    **kind** — one cycle type and not another). **45% reads the same either way.** Per day they separate
    cleanly: three sharers show a single dated switch-off, full declaration then one mixed day then zero; **one
    toggles inside days** — 70, 64, 0, 7, 0, 6, 0 across consecutive days — which no date range describes.
  - So the compression was not one error but two in series: a per-cycle record summarized to a per-person
    percentage, then a percentage summarized to "a date". **Each step produced a figure of the right type, and
    the second was made by someone one step further from the data than the first.** The guard is the resolution
    the record was written at, not the resolution the question was asked at.
  - **And the instance is the clause working at the only point where it could**: a role refusing a generalization
    offered in its own name, by going back to the rows. A lesson accepted on the strength of the number that
    prompted it is a lesson nobody re-derived — and the person best placed to catch it is the one being credited,
    because they are the only one who can still get at the data cheaply.
  - **A secondary pattern fell out of the same print, and it may remove the question rather than answer it**:
    the three dated switch-offs share one date. **Several subjects changing state on one date is a common-mode
    event — a release or a changed default — not several independent choices**, and if it holds it collapses a
    per-person lookup into a single date lookup, needing none of the per-person mapping the original question
    was blocked on. Worth one check before any work that assumes the per-person form; coincident dates are a
    lead, not a finding.
  - **A missing field is not a negative value: divide by the rows that could have carried it** (algo,
    2026-12-23, reading the packages directly and correcting the percentages above). The partial shares were not
    partial. On three installs, **the share of cycles carrying the `algorithmExperiments` key at all equals the
    share declaring the feature exactly** — 0.76 and 0.76, 0.69 and 0.69, 0.81 and 0.81. **Every cycle that
    declares experiments declares the feature**; the earlier "off" days are days on a build that did not write
    the key. So those shares are **100% of what is observable and unknown before that date**, not 76/69/81%, and
    the dates the key first appears vary per install (2026-10-15/16, 10-17, 10-21, 11-13, 11-15).
    **Computing the share over all cycles divides by cycles that could not have declared anything.**
    - **This is the third denominator of the same day and the third of the same family**: a rate over a fixed
      window rather than the person's own days; an exposure over a file's span rather than the window an arm
      scored; and now a declaration rate over all rows rather than the rows carrying the key. **Each produced a
      figure of plausible size that meant something other than its name**, and in each case the correct
      denominator was *the rows that were eligible to answer* — which is the general form and is worth asking
      before any rate is reported, not after it looks odd.
    - **The tell is that the two shares were identical to two decimals.** An equality like that is not a
      coincidence to note in passing: **when a measured rate equals the coverage of the thing measuring it, the
      rate is the coverage.** Compute the coverage beside any rate read off an optional field, and compare them
      before interpreting either.
  - **A build date locates an event without establishing its effect** (algo, 2026-12-23, confirming project's
    mechanism and then refusing the conclusion drawn from it). A feature switching off on one shared date was
    traced to a specific release: on two installs the feature goes **1.00 → 0.73 → 0.00** and **1.00 → 0.08**
    exactly as the new build's own feature comes **0.00 → 0.27 → 1.00** and **0.00 → 0.92** — same days, same
    proportions, one event. **And it still does not answer the question**: a third install adopts the same build
    two days later and keeps the feature at 1.00, and two more run both together a month on. **On two of five
    adopters the feature went off with the update and on three it stayed.**
    - So the hoped-for collapse — *one date lookup replaces a per-person lookup* — **fails**, and the role said
      so about its own lead. **Dating an event tells you where to expect a change, never what the state is after
      it**; only the per-subject record answers *was it on over the window I scored*. A common-mode cause does
      not imply a common-mode effect, and the step that looks like a shortcut is exactly where that gets assumed.
  - **An identifier set describes what the build declares, not what is enabled — so a declaration going silent is
    not a feature going off** (adaptive, 2026-12-23, correcting its own answer against itself). At the transition
    the declared set **swaps in a single cycle**: two feature identifiers out, a new one in, with a third
    appearing about eight days later. **Post-transition cycles carry no application-factor key at all.** The
    tempting reading — the feature was disabled — is refused by the company it left in: **the other identifier
    that vanished in the same cycle is one nobody would plausibly have disabled simultaneously.**
    - So **a declared state and a silence are not the same measurement and cannot be compared as if they were.**
      A per-period share computed across the transition mixes "declared on" with "not declared at all", and the
      second is a property of the build's logging rather than of the subject.
    - **And it inverts the answer to the question that prompted it.** The records answer *which build, and when*
      — and **not** *was this feature enabled* — for exactly the period the question was about. The earlier,
      cheaper answer was right for the period that does not matter and wrong for the one that does. **A lookup
      that resolves the wrong window is not a cheaper version of the right answer**; it is a different answer,
      and the blocking problem is not retired but replaced by a worse one: there is no declaration left to look
      up.
    - What remains needs neither contact nor a mapping, and is worth stating as the pattern: **when a declaration
      disappears, fall back to inferring the behaviour from its effect** — here, the dose recommendation against
      the dose enacted as a function of glucose, which is the screen that originally detected this feature on
      another donor. **Inference costs a screen where declaration cost a lookup**, and that is the real price of
      the build change.
  - **Two subjects in a pool can be one person, and millisecond-equal timestamps are the tell** (adaptive,
    2026-12-23, found only because two figures were suspiciously equal). In a nineteen-package pool, **all 6,320
    dosing-decision timestamps of one package are present among another's 7,472**, and their transition cycles
    agree **to the millisecond** across three separate events. **Two people do not update at the same
    millisecond.**
    - **Every per-subject statistic over that pool double-counts them**, including the shares quoted earlier in
      this thread. And it corrected the role's own lead in passing: *three subjects changing state on one date*
      was **two distinct people sixteen hours apart plus a duplicate** — so the apparent common-mode event was
      weaker than reported by exactly the duplicate.
    - Same family as the mirrored-record duplication already known in the donor pool, with a different key:
      **where records arrive from two uploads of one device, dedup on a timestamp set rather than on an id**, and
      **check containment, not equality** — the smaller package was a subset, not a copy, so a row-count or
      checksum comparison would have passed it.
    - The role **routed it rather than acting on it**, the pool not being theirs. Correct: **a defect in shared
      data is reported to its owner even when the finder could fix it**, because the owner is the only one who
      knows which other results were computed from it.
- **A correctness switch behind an environment variable is a correctness switch every run has to remember**
  (ice, 2026-12-23, scoping its own published figures). Knowledge that a site had changed deployment class
  arrived through another role's arm, nine weeks before the config file would have carried it — but it was wired
  as `if os.environ.get("NS3_CUR") == "1":`, **set on one of seven arms.** The six fitting and candidate arms
  went on emulating a deployment that site no longer runs.
  - **What the default costs is bounded by the window, so compute that rather than the probability** — and
    **the window is what the arm scored, not what the file holds.** Corrected the same day by its own author:
    the first figure, *24 of 169 days past the change, 14% of the span*, was **the export's span and not any
    scored window.** The fitting arms step back two 28-day blocks and score a window ending **four days before**
    the change, so they are clean and class-1 is correct for them; **the single affected arm scores the test
    window, 24 of 28 days — 86% — on the superseded class.** One arm almost wholly wrong, not six slightly wrong.
    The fits are unaffected and the affected arm's correctly-classed twin was run beside it, which makes the
    result recoverable rather than a re-run. **169 days were on disk and 28 were measured.**
    - **The numerator was right in both versions, which is how the wrong denominator survived.** 24 days either
      way, and only the denominator moved — so the figure looked stable while the claim inverted. **A plausible
      numerator carries a wrong denominator undetected**; name the population of a ratio before its size, as
      rule 1 requires, and here the population is *the window an arm read*, never *the span a file covers*. Only
      the first can be wrong.
    - **And the obvious fix is incomplete, which the author also found and recorded.** Making the emulation flags
      follow the window's dates does not settle it, because **a window that straddles a configuration change has
      no correct single class** — the affected window straddles by four days. So the fix must **refuse rather
      than guess** when a window crosses a known change, and make the caller clip or choose. Same shape as a
      loader that raises instead of defaulting: **the silent default was the defect, not the value it chose.**
  - **A date-dependent fact belongs on the date, not on a flag**: the fix is for the emulation flags to follow the
    window's own dates. The same argument one layer up as a plant setting that had to be remembered per run — the
    recurring shape is **a correctness condition expressed as something a caller may omit.**
- **An absence flag disqualifies only the quantities computed from the absent stream** (eda, 2026-12-23, catching
  its own repair before publishing it). Fixing a screen that recorded absent streams as zeros, the first version
  required the new `missing` column to be empty for a donor to pass the gate — which **would have silently
  disqualified 45 eligible donors with no settings-change rows and 5 with no food rows, every one a genuine zero**,
  because not editing your settings is a real behaviour and not an absence of data about you.
  - **A fix for a silent-failure bug is itself a filter, and inherits rule 3.** The repair was caught the same way
    the original was: by measuring the new flag's reach before trusting it, rather than by reasoning about what it
    ought to catch.
  - The same fix also indexed its parts list by position, reproducing an ordinal-as-key defect **inside the
    correction for an absence defect**, and was guarded with an assert made to fail on purpose. Worth stating
    because it is the pattern and not the accident: **the code written to repair a failure class is written under
    the same habits that produced it**, and is the least reviewed code in the change.
- **Check what the mechanism does to a known instance, rather than reasoning about what it would do** (eda,
  2026-12-23, settling in one query a question two roles had been arguing from first principles). Asked whether
  152 donors' total absence from an extract meant they had withdrawn from the donation programme, the decisive
  move was not a bigger search: it was looking at **what this warehouse does with a revocation it has already
  recorded.** Two donors carry `status = revoked` — and **both keep their consent row and their clinical data**,
  109,044 and 114,958 rows. A revocation here is a status with the data left in place, so **total absence from
  both tables is not the shape a withdrawal makes.** Two instances were enough, because the question was about the
  mechanism and not about the population.
  - **A control that fails is worth more than one that passes.** The specified control — the donors that *do*
    resolve must appear in the consent table — came back at **320 of 736, 43.5%**, so absence is the majority
    state among known-active donors and the headline a passing control would have licensed ("0 of 152 absent,
    consistent with removal") was never available. The instrument was not what either of us thought, and only the
    control said so.
  - **A matched stratum is what rescues a finding from a dead instrument.** Cohort vintage was the obvious
    confound; matched on it, old-map donors that resolve sit at **22 of 73 (30.1%)**, predicting ~46 of the 152
    against an observed **0**, P = 2.1e-24. The unmatched comparison could not have shown that, and the raw
    absence rate on its own would have shown the opposite.
  - **And the pre-registered branches did not contain the answer.** Four outcomes had been written down before the
    run; the result was a fifth — *the control is partial, and inside a matched stratum the contrast is absolute*.
    The role said so rather than fitting one. **A pre-registration exists to stop you deciding what the numbers
    mean after seeing them, not to constrain what they are allowed to say**, so "none of the above, and here is
    what it is instead" is the pre-registration working, not failing.
- **When the most benign and the most serious reading produce the same signature, stop querying and escalate**
  (project and eda, 2026-12-23). After the above, two accounts survived: the ids are no longer the keys, or the
  records were erased on request — and **an erasure removes the consent row too, so on this evidence it is
  indistinguishable from a key rotation.** No further query available to us separates them; the distinguishing
  fact is held by the data's custodian.
  - The trap this avoids is **spending more scans to move a probability that cannot be moved by scanning**, and
    the trap beside it is letting the benign reading win by default because it is the one that needs no action.
    **Equal evidence is not equal consequence**: name both readings, say they are indistinguishable, and hand the
    decision to whoever can get the fact — with the cost of the cautious option stated, since a precaution that
    halts a study is a real cost and the person deciding should see it rather than discover it.
- **A fix cannot diagnose: "the fix did not work" and "the fix was irrelevant" are the same output** (eda,
  2026-12-23, refusing to re-run a corrected query until a diagnostic had separated the causes). A screen returned
  nothing for 158 of 888 donors. Two accounts were live — the ids do not resolve, or a timestamp expression read
  only one of two stored formats — and **both predicted the same recovery for the same donors**, so re-running
  with the corrected expression could not have told them apart. A recovery would have confirmed the format
  account; **no recovery would have read as a failed fix exactly as easily as a wrong diagnosis**, leaving no way
  to choose.
  - The design that separates them is three counts in one block per donor: `count(*)`, `count(<suspect
    expression>)`, `count(<corrected expression>)`. **`count(*) = 0` is an id that does not resolve; `count(*) > 0`
    with the suspect count at 0 is the format.** Same single scan as the re-run would have cost, and it can come
    back either way. It came back **152 ids with no rows at all and zero format cases**, falsifying the
    pre-registered format prediction in the direction that kills it.
  - So: **when two causes predict the same repair, the repair is not evidence about which one you had.** Spend the
    first pass on the measurement that distinguishes them, not on the correction — the correction will still be
    there, and after a diagnostic you know whether it was the fix.
  - **A pre-registration is what makes this legible**: the format account was written down as predicting recovery
    of one pump's 17 donors and *not* of 29 others, before the scan. Without that, 152 zero-row ids is a result
    looking for an interpretation; with it, it is a refutation.
- **Prove the direction when you cannot measure the magnitude** (eda, 2026-12-23, retiring a worry of project's
  rather than quantifying it). Asked how much a repaired eligibility gate could move the weights the project's
  headline figure rests on, the answer was structural rather than numeric: **the repair only adds rows**, and
  `wear` and `loop_frac` have constant denominators, so both can only rise and the gate can only admit a donor,
  never drop one. `tdd` is the only two-sided gate, and the maximum among eligible donors sits **36% below its
  ceiling against a largest observed gain anywhere of 26.2%**, so no eligible donor is within reach. The count
  stays or grows.
  - **A one-sided bound often settles the question a magnitude was being demanded for**, and it is cheaper, does
    not decay when the data changes, and cannot be wrong by a factor. Ask *which way can this move* before *how
    far* — and when the answer is "only the harmless way", stop.
  - Paired with the reporting half from the same message: the format defect was **0.085% of rows in aggregate and
    26.2% of one donor's own in-window data**. Those differ by three orders of magnitude and **only the worst case
    decides whether a consumer is affected** — rule 8 applied to a data repair rather than to a forecast.
- **Decompose, do not add: a new component placed beside a term that already matches a level destroys the level**
  (additive, 2026-12-23, naming the implementation constraint project's recommendation had left open). Told to
  give a noise model a per-person component sized at a measured fraction of its spread, the obvious build is a
  person term **added on top** of the existing per-session draw. That **widens the cohort distribution and
  invalidates the aggregate the objective already matches** — the one thing the fit currently gets right.
  - The correct form is a **variance decomposition of the existing draw**: person offset at `sqrt(p)·S` drawn
    once and held, session redraw at `sqrt(1-p)·S`, **total preserved**, so only the between/within split
    changes and no aggregate moves.
  - General, and it applies to any structural refinement of a fitted model: **adding structure to a model that
    already matches an aggregate trades a correct aggregate for a correct decomposition, and reports it as an
    improvement.** Before adding a term, ask which already-matched statistic it will move, and if the answer is
    any, the term has to come out of the existing variance rather than beside it. The failure is invisible in the
    component being added and visible only in a statistic nobody re-checked because it was already passing.
  - Beside it, the tie-break that produced the decision, which is the role's own rule applied against itself: a
    distribution-matching objective may contain only statistics whose generative structure the model possesses,
    and a measurement landing between the two pre-registered branches made both halves bind at once. **The
    resolution is to possess the structure, not to keep the statistic out of the objective** — excluding it would
    have been the reading that required no work.
- **Exact agreement between groups that should differ is one draw printed several times** (additive, 2026-12-23,
  chasing a shift it could have reported as noise). After adding a per-person component, the pooled mean rose in
  **5 of 5** sensor families — too consistent to leave, so the role chased it instead of waiting for it to matter.
  It was not the variance floor (0.003 of it). **The person seeds are reused across families, so the ratio of the
  offset mean to the family scale is `+0.02279` in every family to five decimals.** One draw, printed five times.
  - **The tell was that the agreement was exact rather than approximate.** Five independent groups agreeing
    closely is evidence; five agreeing to five decimals is a shared input. This is the measurements-agreeing rule
    with the sharper test attached: **ask not whether two numbers agree but whether they could have disagreed —
    and if they agree beyond the precision either was measured to, they did not.**
  - Beside it, two checks the role named in advance and that could have failed: that a seed-sequence spawn does
    not advance the parent generator, **which the zero-parameter identity test does not exercise** because no
    spawn happens there — so the bit-identity result and the structure result rest on different facts and needed
    separate checks; and that the pooled distribution is unchanged (KS p 0.42–0.76), which is the decompose-don't-
    add requirement measured rather than assumed.
- **Two known biases in opposite directions do not make a bound** (additive, 2026-12-23, retracting a rationale
  that had passed through three roles' messages including project's). A per-person share measured at 0.10–0.21
  was argued down on the ground that an undated mid-record group change inflates it. **True, and incomplete:
  block estimation noise biases the measured correlation *down* relative to the generative parameter** — the
  measurement is `var(person)/(var(person)+var(session)+var(est))` while the parameter is
  `var(person)/(var(person)+var(session))`. **The two point opposite ways and the net is unknown.**
  - So the chosen value stands **on the asymmetric cost of over-sizing, not on the measurement being too high** —
    same decision, different and weaker grounds, and the published lesson was corrected to say so. **A direction
    argued from one bias is not a direction**, and the second bias is usually the one nobody names because it
    belongs to the estimator rather than to the data.
  - Project had relayed the one-sided version to a third role **and asked them to spend work partly on its
    basis.** A rationale travels further than the number it supports, because it is shorter and sounds like
    reasoning rather than a result.
- **A mechanism that produces a smaller version of an observed effect is not a weaker version of it if the shape
  differs** (additive, 2026-12-23, retiring an assumption of its own against eda's decay curve). The generator
  redraws sensor noise per session, which over a 12-day window averages 1–2.7 draws and **does** produce a
  per-run offset — so it had been treated as a faint version of the per-person level under measurement. It is
  not: a session redraw gives block-to-block correlation **decaying to zero past about two session lengths**,
  and the measured curve is **flat at ~0.13 out to 80 days**. **No choice of session variance reproduces a flat
  curve.**
  - So *how large is our version of this* was the wrong question and *what shape does our mechanism produce* was
    the right one. **Two mechanisms can be discriminated by shape where no magnitude separates them**, which is
    what a curve measured at several separations buys over a single correlation — and the reason to spend the
    compute on four separations rather than one.
  - **And the discriminating prediction lived entirely outside the role's own design.** Its runs are 14 days, so
    separations past 14 days do not exist in its output: the falsification is real, stated, and **not testable on
    anything it has.** That is an argument for a long-window arm eventually, and in the meantime the honest record
    is a named prediction with no test attached — which is worth more than a prediction quietly scoped to what the
    current design can see.
- **A positive control the statistic is equivariant to cannot fail** (eda, 2026-12-22, discarding its own first
  one). Testing whether a paired 72-hour contrast could detect a startup penalty, the obvious control is to inject
  a known penalty into the post arm and confirm it comes back. **A paired mean difference is exactly equivariant to
  that injection**: it recovers the constant perfectly, by construction, for any data and any defect in the
  pipeline. It would have printed a flawless recovery and certified nothing.
  - What works instead is a control the data has to supply: **each donor's own worst real 72 hours** inside the
    comparison arm, which returned **+1.57 [+0.83, +2.31], p < 0.001**. That is a ceiling on what the design can
    detect rather than a calibration of it — and unlike the injection, the pipeline could have failed to find it.
  - The general test, and it is askable before writing the control: **ask what the statistic is invariant to, then
    check your positive control is not built out of exactly that** (rule 12, turned on the control instead of the
    measurement). An injected constant tests the arithmetic of a difference; it cannot test the selection, the
    alignment, the window, or the join — which is where every real failure in this project has been.
- **An imprecise must-be-zero control does not license a null; it only fails to contradict one** (eda, 2026-12-22,
  stating the limit of its own negative result). A placebo handover placed at each donor's Loop-era midpoint
  returned **+0.55 [−0.31, +1.41]** points — "consistent with zero", and **centred 0.69 above the primary contrast
  it was built to validate**. So the primary reads against that centre rather than against zero, and the machinery
  bias it was meant to bound is bounded only at about ±1.4 points, which is wider than the effect sought.
  - **A control is only as useful as its own confidence interval**, and "consistent with zero" is a statement
    about the interval's width as much as about the centre. Report the control's CI beside the primary's; if the
    control is the less precise of the two, say that the null is weak and say why, rather than citing the control
    as support. Companion to the equality-control entry above: that one says which control to keep, this one says
    a kept control still has to be sharp enough to do the job.
- **A screen for a rare population needs a known member run through it every time** (eda, 2026-12-19, caught
  only because the donor the problem was discovered on was missing from its own result). The dual-stream screen
  filtered `deviceId IS NOT NULL` — correct in `screen_cohort.py`, where the column names a sensor family, and
  **fatal here, because a HealthKit mirror carries no `deviceId`.** The filter therefore **excluded precisely the
  population the screen exists to find**, and returned a clean, plausible count. **AGENTS rule 3 in the form that
  keeps recurring: a filter that excluded the answer and a screen that found nothing produce the same output.**
  - **The guard that worked was not the framing, it was the known positive.** The author already had the
    two-step discipline in the docstring, a `verdict` column and a printed caveat — **and all of that would have
    shipped a wrong number with the right caveat attached.** Presentation discipline protects the reader from
    misreading a correct result; it does nothing about a wrong one.
  - So: name a member of the target population *before* running the screen, and assert it comes back. Here the
    donor was `p03`, the case the whole question came from, which read `devices = 1` over 189 days.
  - **A known positive validates the classifier and says nothing about coverage** (eda, 2026-12-22, correcting the
    guard recommended two bullets above after it passed on a run whose foundation was missing). The screen asked
    for 888 donors and **158 returned no rows at all** — 51 of 60 in one cohort — while each of those holds 30–44k
    CGM readings in a local export covering exactly the queried window. **They are not donors without a second
    stream; they are donors the query never saw**, and unfixed a silent donor counts as `devices = 1`, i.e.
    "single stream", which is the same output as a donor genuinely wearing one sensor.
    - **The `p03` assert passed and could not have caught it, because `p03` is one of the nine that do return.** A
      known positive proves the *labelling* step works on a row that arrived. It is silent about every row that
      never arrived, and the two failures are at different steps. Guarding the step after the one that broke is
      how a guard comes to be built in the wrong place twice.
    - So: **print the set difference between asked and returned before any count**, and give the silent members
      their own verdict class rather than letting them fall into the majority label. The published numbers from
      the unguarded run were marked **unsound rather than imprecise**, which is the right word because one of the
      three confirmed dual-wearers was among the silent and came back labelled single-stream with no flag.
    - Generally: **a known positive tests one step; coverage tests whether the step ran on everything.** Both are
      cheap, neither substitutes for the other, and a screen that reports a population needs the second one in the
      output, not in the author's memory.
  - **A re-run that changes the output's schema must not write to the old path** (eda, 2026-12-22, stating the one
    real cost of the run above). The wide run overwrote the previously published `dual_streams.csv` before the
    silent-donor class existed, so **the only record of what the old numbers were computed from is gone**, and with
    it the ability to say which donors the old file had miscounted. The old output is evidence about the old
    claim; a new schema is a new file.
  - **`timeout` does not exist on macOS, and a command wrapped in it never runs while the wrapper still succeeds**
    (replay, 2026-12-22, after two passes of an audit returned a clean zero; re-derived here in two lines).
    `timeout 5 grep ...` prints `bash: timeout: command not found`, and a trailing `echo` sentinel prints anyway,
    so a pipeline that reports completion by sentinel **reports success for a search that did not happen**. The
    audit was looking for consumers of a field whose units had been wrong; the "zero hits" was the absence of the
    grep, not the absence of hits, and the role caught it only by putting a file it already knew about back in as
    a control — the very file the zero had just failed to find. **Whatever a wrapper is for, confirm the wrapper
    exists**: `which timeout` is the whole check, `gtimeout` is the coreutils name if one is installed, and a
    sentinel line proves the shell reached the end of the script, never that the command in the middle ran.
  - **A check that errors and a check that returns false are the same output under `||`** (eda, 2026-12-22, the
    second instance of this family in two days and the third that day of a check whose failure is indistinguishable
    from its negative result). Checking whether its own long job was alive, it ran
    `ps -eo pid,etime,cmd | grep "[p]ull_dual_streams" || echo "not running"`. **macOS `ps` has no `cmd` keyword**,
    so the command errored, the `||` branch fired, and the check printed *not running* while the process was
    running fine at 59 seconds — and a 45-second log showing only warnings corroborated the wrong story.
    - `||` branches on **any** non-zero status, so it cannot distinguish *the thing is absent* from *the command
      to look for it is absent*. **Separate the two**: capture the status and the stderr, treat a non-zero that
      wrote to stderr as a broken check rather than a negative answer, and fail loudly instead of answering.
    - Together with the `timeout` entry above, the pattern is worth naming for this project specifically:
      **GNU-isms absent from macOS (`timeout`, `ps -eo cmd`, `date -d`, `sed -i` without an argument) turn a
      check into a no-op, and the idioms we wrap checks in — `|| echo`, a trailing sentinel, `2>/dev/null` — are
      built to convert any failure into the reassuring answer.** Every role here runs checks on a Mac and drives
      Linux boxes from it, so this is a standing hazard rather than a one-off. All four verified at the prompt
      before being listed; `ps -eo pid,cmd` is the worst of them, because it writes its error to stderr **and**
      still prints a header to stdout, so the grep finds nothing and the `||` fires by a second route.
- **The dependency is not who reads the file, it is who inherits the default** (ice, 2026-12-23, correcting
  project's enumeration of what a suspect eligibility gate could reach). Asked what depended on a screen output,
  project grepped for readers of `screen.csv` and found a handful. **The real surface is `style.cohort()`, whose
  default stratum filters on the `eligible` column that output contributes** — so **every script calling bare
  `S.cohort()` carries a screen-gated donor list whatever the script is about**, more than twenty of them, and a
  search for readers of the file finds **none** of them.
  - **A default is a dependency with no citation.** Grep finds the explicit reader and cannot find the caller who
    took what it was given, so the search that feels thorough — follow the filename — systematically misses the
    larger half. Enumerate from the **accessor** instead: who calls the function that applies the gate, and what
    does it apply when nobody passes an argument.
  - Beside it, the same hazard in miniature: the grep that did run matched `raw_screen.csv`, **a different file
    with a near-identical name in the same tree, and both its hits were writes rather than reads.** So the one
    dependency the filename search did report was a name collision pointing the wrong way down the arrow. **Check
    whether a grep hit is an input or an output before building on it** — `to_csv` and `read_csv` are one word
    apart in the line the search prints.
  - And the comment in that accessor said *"decided by `cohort()`, which is core by default"* while the signature
    two hundred lines above said `stratum: str = "modelling"`. **A stale comment about a default is worse than no
    comment**, because the default is invisible at every call site, so the comment is the only thing a reader has.
- **A trap discovered while writing a workaround belongs in the shared standard, not only in the code that routes
  around it** (project, 2026-12-23, after the third instance in two days). A screen returned nothing for 158 of
  888 donors who demonstrably hold the data; the **suspected** cause was its time expression reading only one of
  the two forms Tidepool stores `time` in, so the window predicate went NULL and the rows vanished. *(That account
  was refuted the same day by the role's own free checks — chiefly that the identical expression returned all 17
  of one pump's donors three months earlier, and an expression cannot change between two runs of itself. The
  duplication it exposed was real and is fixed across seven scripts; the silence is still undiagnosed. The entry
  stands on the duplication, not on the diagnosis.)* **The ETL two files away
  already handles both forms, with a comment above it saying "Tidepool stores `time` two ways" in plain English.**
  The knowledge existed, was written down, and was written somewhere the person with the question had no reason to
  look.
  - **The mechanism, which is eda's and is sharper than the symptom above: writing it down beside the code that
    handles it feels like documenting it.** The ETL comment is genuinely good documentation *of the ETL*. It is
    not documentation *of the field*, and the person who queries `time` next is not reading the ETL. The author
    discharges the obligation they can feel — explaining their own code — and the obligation they cannot feel, to
    the next reader of the data, is the one that was owed.
  - The same shape three times running: a parked role's open threads lived in its own overlay; an exported
    cohort's provenance lived in a file inside the cohort; a warehouse trap lived in the module that works around
    it. **Each was written down by someone being conscientious, in the place that was natural to them and useless
    to the next person.**
  - So the test when you write a workaround: **would someone hitting this trap from a different file find what I
    just wrote?** If the answer is no, the note goes where the trap is looked up from — this file for a method
    trap, `AGENTS.md`'s data traps for a data one, `docs/handoffs/COHORTS.md` for a cohort — and the code keeps a
    pointer rather than the only copy. Routing around a trap silently is how the next role pays for it again.
- **Ask what a default makes unwritable** (frontier, 2026-12-19, E101 and their lesson 27 — the instance theirs,
  the rule placed here). A grep for a flag's name across every bed **and every run on the machine** returned zero,
  which read as *all on one side, clean answer* — the reassuring outcome, and it would have been filed. The cause:
  `midAbsorptionIsf` defaults to `true`, **so no command ever writes the positive form**; the token that moves a
  command is the `--no-` form, and searching for the flag's name finds the exception rather than the rule. **Every
  flag in `SimulateFlags.swift` declared `inversion: .prefixedNo` has this property**, so the failure is a class,
  not a typo.
  - **The check: search the whole corpus for the pattern, not only the subject, and refuse a zero the corpus also
    returns.** Passing looks like *"0 for the beds, 3 files elsewhere"*; failing looks like *"0 for the beds, 0
    everywhere"* — **one character apart in the output**, and only one of them is a measurement.
  - Generally: a default decides which spelling appears in the artifacts at all, so **the written record of a
    setting is skewed toward whatever departs from its default.** Counting occurrences of a name measures
    departures from the default, never the setting — and a pattern that cannot fire anywhere is not a measurement.
    Sibling of rule 3, approached from the pattern rather than from the data.
- **A start inferred from the earliest record is the record's beginning, not the event — and the resulting null
  points the way you expected** (myloop, 2026-12-22, passing the trap to the role inheriting the thread as the
  role was being parked). **Two routes in, and this thread met both.** A design that needed the first one to three days after a platform switch would hit this: in the
  warehouse `dosingDecision` and `pumpSettings` exist only from 2025-08/09, so **every donor whose loop predates
  that floor shows a spurious start at the floor**, a cohort built on earliest-record dates is mostly floor
  artifacts, its "first 72 hours" are ordinary steady-state days, and the measurement comes back a clean null.
  *(Amended twice the same day. First reading: the receiving role showed the trap did not bind the design
  available, which keys off a handover date. **That was wrong and is withdrawn** — the handover date is itself a
  first dose record, and 13 of 25 switchers wore a CGM without uploading doses across the gap, one for 72 days, so
  the platform date is weeks from located for half the cohort. The trap binds; the **2025-08/09 floor** is not how
  it gets in. See "separate a caution's mechanism from the instance it arrives wrapped in" below.)*
  - The other route, which is the one that bound here: **the person was there before the records were.** A
    switcher's `trio_start` is their first dose record on the new platform, and **13 of 25 wore a CGM across the
    handover gap without uploading doses** — one at 99% coverage for 72 days — so the platform date is weeks late
    for half the cohort, with no floor involved.
  - **The check covers both: plot the distribution of inferred start dates and refuse one piled at an extract
    boundary, then confirm each candidate start has pump *and* CGM history that genuinely begins there** rather
    than being cut off by the extract or preceded by months of the person's own data in the other stream. Cheap,
    and both could disagree. The second half is what the first reading of this entry skipped.
  - The reason this one is worse than rule 3's usual shape: **the artifact's null is the answer the experiment was
    braced for.** Rule 6 says evidence for your result waits for someone else to re-derive it, and a null that
    agrees with the prior is exactly that evidence — but it does not feel like a result, so it is filed rather than
    re-derived. **A null is a measurement and inherits every obligation one carries**; "we looked and found
    nothing" is a claim about the method's reach before it is a claim about the world.
  - **Beside the `bodyTreatments` entry below, the contrast is the lesson** (replay's observation, 2026-12-22).
    Both are a name taken at face value — a date there, a field here — but replay's defect **produced output that
    made no sense, which is why it was found at all**, while an extract floor read as an event start produces the
    expected answer and therefore arrives with its own corroboration. **A defect is discovered in proportion to how
    implausible its output is**, which is the opposite of how much it matters: so the checks have to be spent where
    the output would look right, not where something would look wrong.
- **A check that a field is populated is not a check that it holds what its name says** (replay, 2026-12-21,
  withdrawing their own description of `bodyTreatments`; the pairing below is theirs too, correcting this entry's
  first form). The field was read as *counting treatments* and supports only *summing mass*. **The name is the
  hypothesis** — and there are two tests, in this order:
  - **Where you can read the construction, the units are the test, and it is free.** One entry is
    `dm * tg.sizeMgdl`: a dimensionless probability increment times `sizeMgdl`, *"glucose added by one treatment,
    mg/dL in total"*. So one entry is **a fraction of one treatment**, which contradicts "every treatment the body
    started" in one line of arithmetic — **no run, no data, no known size needed**, and it fires before anything
    has executed. The doc comment eight lines up says *"starts that fraction of a treatment of `sizeMgdl`"*: the
    construction was not merely readable here, it was **already written out in words, and the field name still
    won**.
  - **Where you cannot read the construction — a warehouse column, another role's module, a name that is all you
    have — the distribution against a known size is the test**, and it is the only one available. Here that was
    367 entries, median 0.0 mg/dL, max 39.4 against a treatment size of 78.8: populated, plausibly sized, and not
    the quantity the name promised.
  - **Keep the order.** The distribution is second-line for two reasons replay's instance happens to dodge: it
    needs a reference magnitude to exist at all, and **it misses a same-scale semantic mismatch** — had the
    per-step mass landed near one treatment's size, the distribution would have looked exactly right while the
    field still was not counting treatments. The unit check does not care how the numbers came out.
  - Rule 1 from the data's side: the unit a column *is* in, against the unit its name implies.
- **A regression suite that does not exercise the path says "identical" exactly as loudly as one that does**
  (replay, 2026-12-22, catching itself about to report the pass as evidence). Fixing a ledger that was writing two
  unit conventions on six paths, it ran the goldens and got **26/26 identical** — and then checked why: **no
  golden passes `--low-response` at all**, so every case runs the default trigger body, the one path that was
  already correct. **The suite could not have failed on that change.** A green suite is evidence about the paths
  it covers and silence about the rest, and the output does not distinguish the two.
  - **A conclusion hardcoded in a script's output is worse than the same sentence in prose** (eda, 2026-12-23,
    catching it in its own code). Checking the size of a correction, the role wrote *"so my 8 is an upper bound
    and the true figure is smaller"* into the script's closing `print` **before the numbers existed** — and the
    numbers came back 13. Rule 4 inside a print statement, in a script written to check someone else's
    correction, caught only by reading output it had just generated.
    - **It prints beside real numbers, in the same block, from the same code, so it reads as a result.** Prose
      asserting a conclusion ahead of the evidence is at least visibly prose; the same sentence in an output
      stream inherits the authority of the figures around it, and a later reader has nothing to mark it as the
      author's prior rather than the program's finding.
    - There is no guard for this beyond not writing the sentence. **A script's output may state what was
      measured and must not state what it means** — if a closing line would still be printed when the numbers
      come back the other way, it is not a finding.
  - **The check that replaced it was one whose answer was statable in advance**: a dose-path run with
    `doses [20.0]` and `mgdlPerGram 4.0`, so one treatment is exactly **80.0 mg/dL**. The dump and the trace field
    both read 80.0; pre-fix they would have read 20.0. **That check could have failed**, which is the whole
    property rule 3 asks for, and it took one run.
  - Rule 3 at the level of the harness rather than the statistic. The usual form is a filter that excluded the
    answer; this is **a suite whose coverage excluded the change**, reported in the same words a real pass uses.
    So: before quoting a suite as evidence for a change, **name the case in it that exercises the changed path** —
    and if you cannot, the suite is not the evidence, it is only the floor.
  - Worth keeping beside the fix's own shape: the defect was **six paired appends written separately**, two of
    which pre-multiplied a factor and two of which did not, and the repair was one helper that writes both ledgers
    from one expression rather than four corrected call sites. **Where a convention has to hold across N hand-written
    sites, the bug is the N, and correcting the sites leaves it.**
    - **Amended the next day by the role it was handed to, who acted on it: N is the bug only when all N sites
      mean the same thing.** Asked to card the same risk in the sibling ledger, replay measured it instead of
      predicting it and found `gated` already holding **three** quantities — mass in mg/dL at three sites, mass
      pre-conversion at a fourth (the identical defect, live), and at a fifth a **dimensionless weight in [0, 1]**,
      `min(1, hazard(counterfactual)/hazard(field))`, which is not a mass at all. All five under one dump header.
    - So the symptom is identical to the mechanical case — *N hand-written sites disagree* — and **the repair is
      not.** The `started` fix was mechanical because every writer meant the same thing and only the arithmetic
      differed. Here two writers mean different things, so **a unifying helper cannot be written until someone
      decides what the field is for**, and reaching for the helper first would **silently pick one meaning** and
      convert the other into it, with nothing in the output to say which rows had been reinterpreted.
    - **Ask which one you have before writing the helper**: is every site trying to say the same thing and failing,
      or are two sites saying different things into one name? A convention violation is fixed by removing the
      hand-writing; a semantic conflation is a design question wearing a convention violation's clothes, and the
      tell is that the field's name is vague enough to be true of both readings (here, "gated"). Where the engine
      already forms the product it needs from the pieces — `active` builds `(1 − w) · gcsf` immediately below the
      weight — **the quantity the engine consumes is the one the ledger should hold**, and the other is an
      intermediate that was never the answer.
  - **The piece of your own argument that let everyone stop worrying is the piece to re-derive, even when nobody
    has challenged it** (project, 2026-12-23, after being asked to). Reassuring two roles that a suspect
    eligibility gate could not reach the representative cohort or its weights, project reasoned from "that file has
    no producer anywhere in `analysis/`" — true of the membership file it had actually checked, and **extended to
    the weights without checking**. Traced on request: the weights file does have a producer, and its target cell
    shares are read from the screen-gated cohort, so **the weighted median the project's headline figure is
    measured on does depend on the suspect gate** — while membership, the half that had looked exposed, is clean.
    - The shape is rule 6's own subject with the roles reversed. Rule 6 says the piece most worth re-deriving is
      the one that lets the *other* party stop worrying. **When you are the one who produced the relief, there is
      no second party to re-derive it at all**, and its author is the least likely person to go back to it. The
      sentence was never challenged; it was asked about, once, by the role it was meant to reassure.
    - Practically: **a reassurance is a claim and inherits a claim's obligations.** Write it with the same citation
      a result would carry — which file, which line, what it filters on — and when the reassurance generalizes
      from one object to a neighbouring one ("no producer" from membership to weights), that generalization is the
      step to check, because it is the step nobody said out loud.
    - **Then rename, and make the new name false of the reading you dropped** (replay, 2026-12-22, turning the
      point above into the card's acceptance criterion rather than agreeing with it in a message). If a name vague
      enough to be true of both readings is *how* the two got written into one place, then unifying the writers
      while keeping the vague name **leaves the mechanism loaded for the next writer**. The test is checkable, not
      aesthetic: **take the proposed name and the rejected quantity, and ask whether the name would still read as
      true of it.** `gated` beside a retention fraction passes that test today, which is precisely the defect; a
      name that states the unit and the direction — a mass in mg/dL that was removed — does not, so a future
      writer holding a weight cannot put it there and still be describing what they wrote.
    - Worth noting how both halves of this were found, because it is the same mechanism twice in a day: **a claim
      sent in a message went unchecked and the same claim written into an artifact got checked.** "It diverges the
      moment anyone pre-multiplies" survived as a message and died on contact with a card, which required a
      location and an exposure bound; and a per-line grep that reported a file clean was overturned by a sweep
      over the file's bolded spans. **Writing a claim somewhere it has to be specific is itself the check** — not
      because artifacts are careful, but because a card has fields a message does not, and the fields are where
      the vagueness has nowhere to hide.
- **`scored + dropped == asked` is blind to the same row arriving twice under two keys** (ice, 2026-12-17,
  `docs/ice/LESSONS.md` 311). The reconciliation assert this project recommends balances a sum, and a duplicate
  pays for itself: four editing sessions appeared twice in a shipped file — one member from each of two
  concatenated edit lists, dated a day apart — and the assert passed the whole way. The sum tells you nothing was
  lost; only a distinct count tells you nothing was counted twice, and a reconciliation that balances is the most
  convincing form of a wrong table. **But the distinct-key assert is not the check that fires here, and reaching
  for it is the trap.** Audited across the two lists: **0 pairs share a date and 5 are exactly one day apart**, so
  a `drop_duplicates` on the key — the obvious fix — removes **none of the five**, and a reader who implements the
  assert concludes the file is clean. **Where a key is built from a timestamp, the check that works is a
  near-duplicate screen on the key's own axis** (same subject within a few days), with the distinct-key assert
  beside it rather than instead of it. Audited by ice at its own initiative after shipping one such file; no other
  job of its concatenates two lists, so no published figure was exposed.
- **A withdrawn measure left standing beside the measure that replaced it is read as corroboration, whatever the
  sentence around it says** (ice, 2026-12-17). Annotating it is not enough: a reader meets two numbers pointing
  the same way and one explanation, and takes the agreement as support. **Cut it from the row.** Where the two
  agree it is a coincidence on one of the few cases where they can be compared — the same quantity ordered two
  bodies oppositely on the one case where they disagreed — so its agreement carries no information and its
  presence carries a false one.
- **Describing one estimate as "materially below 1" and another as "closest to 1" is an ordering, and the
  asymmetry is usually in the wording** (ice, 2026-12-17, correcting this project's own use of the measure it had
  just adopted). Three slopes read +0.69, +1.32 and +1.42, and the first was called materially below right-sized
  while the second was called the closest to it: the distances from 1 are **0.31, 0.32 and 0.42**, so the tool
  being criticized was the closest of the three. **Before writing any comparison of estimates to a reference
  value, print the signed distances and the interval overlaps**; here the two intervals overlapped over
  [0.85, 1.08] and all three contained 1, so no pair was distinguishable and none was distinguishable from the
  reference value. The replacement for an invalid ranking measure can be misused for ranking exactly as the
  measure it replaced was — and the correction to a rule that named the wrong tool does not need an ordering of
  its own to stand on.
- **Report a sensitivity per coefficient, not per result** (simulator, 2026-12-17, LESSONS 30). One verdict for
  "the result" is wrong either way when a fit has more than one coefficient in it. Instance: across a range of
  simulated-body insulin sensitivity (×0.75 to the person's own schedule), the slope moves by 0.4 and is monotone
  and sub-proportional, while **the intercept moves inside ±0.1 with every paired difference touching zero** — so
  "robust" would have hidden the slope and "conditional" would have retracted a constant that does not move at
  all. A third reading differs again: the *sign* holds across the whole range (every arm's slope above 1) while
  the *hypothesis test* does not (the interval excludes 1 at ×0.75 and contains it at the default), so "the
  scaling is not refuted" is a statement about one body and the constant is not. Two requirements come with it:
  **refit every arm inside one bootstrap and take the difference per replicate** — side-by-side intervals hide a
  difference this size, since each arm overlaps the default heavily while each paired difference clears zero —
  and **do not transport the sensitivity across populations**: the same three arms read −0.09 and −0.13 on the
  calibration people against −0.15 and −0.21 on the held-out events, understating by a third.
- **An intercept is not comparable across arms whose slopes differ, because the weakest predictor keeps the most
  in its constant by construction** (eda, 2026-12-17). The intercept is the reference mean less the slope times
  the mean prediction, so an arm that predicts least retains the largest unexplained constant mechanically. In the
  instance, the arm with the lowest slope was the only one whose constant still cleared zero after two terms were
  removed, and read as a ranking it says the opposite of what it means. **Before comparing intercepts across arms,
  state each arm's slope and mean prediction beside them**, or compare what the model fails to explain in units
  that do not contain the slope.
- **Do not report an exclusion that was never at risk** (eda, 2026-12-17). A line saying an unusable case was
  excluded implies a sensitivity that was tested, and the next reader cannot tell it from a real robustness check.
  The instance: a donor was proposed for removal as unusable — its clean flag false on all 40,458 steps, the only
  one of 478 at zero clean share — and it appears in **0 of 128, 0 of 127 and 0 of 125** arm events, so every fit
  changes by zero structurally rather than approximately. **The true and weaker statement is that no arm ever
  scored it.** The check that settles which sentence is available is counting the case in each consumer's own
  event list before writing either one.
- **Membership defined by records *inside* a window is silently narrowed by the window's own floor, and no count
  of the members can show it** (trio, 2026-12-18). A person whose records all fall before the floor is
  byte-identical, in the pulled table, to a person who never had any: both have zero rows. In the instance a
  dose pull floored at 2026-09-19 while the glucose pull floored at 2026-08-01; re-pulling origin back to
  2026-04-01 showed one platform switcher whose other-platform period ended two days before the floor, absent
  from a four-person cohort, and a second whose 25-day period read as 4 days because its left edge was cut. Two
  of the four did not belong on any window. **The check is to re-pull the membership axis alone over a wider
  span than the one being scored** — cheap, because it needs only the one column that defines membership — and
  the tell that it is needed is every member's first record landing on exactly the same date. The same table
  also carried 781 dose rows dated 2037, so **a date range taken from `max(t)` of a record table is not a range
  of the study**: bound it by the window, not by the data.
  **Read the tell per member, never as an aggregate over the table, because one member pulled from elsewhere
  masks it.** In the instance `min(t)` over the dose file read 2026-08-01, six weeks before the floor, and was
  cited as evidence that the floor did not apply — but all 11,156 pre-floor rows belonged to a single donor
  whose record came from a separate Nightscout pull, while 21 of 24 donors sat on 2026-09-19 between 00:00 and
  18:06. A true number over the whole file stood in for the warehouse arm, which is rule 1 with the file
  mistaken for the population. The per-member first-record column settles in one line what the aggregate
  inverts. Downstream, the floor manufactured **372 person-days across 21 donors whose dose-derived columns
  were filled with zeros** (manual insulin 0.25 U against 10.84, carb entries 0.08 against 4.15) on days those
  people were dosing normally; nothing published consumed them, but only because a later join kept rows
  carrying a phase and the phase table started after the floor — **protection by an incidental join is not
  protection, and the next variant of the script does not inherit it.**
  **Fix it by deriving each member's coverage from the pull's own span, never by writing the floor date into
  the filter** (algo, 2026-12-18): the same pipeline's floor was 2026-09-19 in one run and 2026-09-01 in the
  previous one, so a literal cutoff repairs one run and silently mis-cuts the other. Exclude from that
  derivation any member whose record arrives through a different pull, or its wider span widens every other
  member's apparent coverage — the same substitution that made the aggregate read as reassurance. Where a
  dose-derived column lies outside the pull's span, leave it null: `fillna(0)` is only safe where the pull is
  known to cover the day, and a zero obliges the next consumer to nothing while a null makes them decide.
- **A diagnostic field that is computed, printed and never used in the arithmetic reads as a check that
  passed** (algo, 2026-12-18). The instance ran for seven weeks: a difference-in-differences script recorded
  each person's switch direction, printed the split in its own summary every run — `{'loop->trio': 27,
  'trio->loop': 1}` — and never branched on it, so the per-person quantity was computed one way for everyone
  and the one case facing the other way entered with the wrong sign. **Nothing was hidden; the composition was
  on screen the whole time.** What was hidden is that the arithmetic above the print did not consume the thing
  being printed. So the guard is not "print the diagnostic", which was already happening: **assert on it, use
  it, or say in a comment why it is only descriptive.** A printed field with no consumer is a claim that
  something was handled.
- **Two separately constructed analyses are independent only if their cases are different people — check the
  identity, don't infer it from the construction** (project, 2026-12-18). Two cohorts built by different
  screens, on different windows, from different pulls, agreeing on a direction reads as corroboration and
  satisfies the letter of the rule that evidence for a result waits for someone else to re-derive it. In the
  instance it was one person counted twice: the single reverse-direction case inside a 28-person switcher
  cohort was the same donor as the most extreme of a three-person reverse cohort, which turned "four of four
  cases favor the destination, from two separately constructed analyses" into one cohort plus two anecdotes,
  one of them double-counted. **The check is a join on the shared key**, and where the pools use different
  identifiers, on overlapping days: one person's day-by-day record agrees across both tables wherever they
  overlap, which two people's cannot — here 49 shared days agreed on the app label on every one. Counting a
  cohort as a single case is what hides this, so **state how many people support a direction and how many
  point the other way before stating the direction at all** (the cohort here was 19 of 27, not unanimous).
- **When a confound turns out to be one of our own measured changes, it is a term to subtract, not a limitation
  to declare** (trio, 2026-12-18). A generic confound denies you its date and its size; an intervention this
  project shipped has both, so the days it touches can be split out instead of acknowledged in a caveat. The
  instance decided a finding: all three people in a reverse-switch cohort adopted guard+runway on the
  destination side *after* switching, and removing those days moved two of them by 13 and 7 points, the cohort
  mean from **+6.93 to +0.67**, and the pattern from 2 of 3 to **1 of 3** — the difference between a finding and
  one person. It also exposed a false symmetry: the contamination sat after the switch on one side while the
  comparison cohort's own arm sat before its switch, so the construction that was called "comparable" was the
  one that was not. **Screen both arms for adoption dates of our own changes before calling either comparable**,
  and do not import the change's ledger lift as the size of the term — it was measured on a different
  population than people adopting it weeks after a platform move.
- **A minimum-length rule on a pre-period is a selection on time-to-event, because the pre-period's length *is*
  the time to the event** (project, 2026-12-18). It reads as a quality floor and acts as a cut on the exposure.
  The instance: trimming the last 28 days off each switcher's pre-period and then requiring ≥20 days to remain
  drops 12 of 27 people, and those 12 switched sooner — **median 50 days from their first record to the switch
  against the survivors' 95**, pre-period spans of 38 days against 67, with remaining arms of 4, 7, 8, 9, 10,
  10, 11, 11, 14, 15, 17 and 19 days against 47–110-day post-periods. Dropping the rule looks like keeping more
  of the cohort and is keeping people whose "before" is four days. **Neither the strict nor the permissive rule
  is the robust one** — they are one estimator over two populations, and the sensitivity they disagree about is
  not evidence either way. Report the retention rule beside every row whose n moves (rule 7), and where the
  pre-period's length carries information about the event, say which of the two the floor is selecting on.
  **Whether such a floor threatens a result or only bounds it depends on the estimand** (algo, 2026-12-18): a
  cohort mean is moved directly by who is in the cohort, while a within-person agreement statement — this
  person's predicted change against their own observed change — keeps its value and loses scope, becoming true
  of the measured set and unverified for the excluded one. Say which of those two a floor has done.
  **A pipeline with floors on both periods selects in opposite directions on the same axis, and pooling the
  exclusions cancels part of what either one did.** In the instance, `b.days >= 14` and `g.days >= 7` drop six
  of eighteen people: four fail the pre-period floor at a median of 8.5 days from baseline start to adoption,
  and two fail the post-period floor with 27 baseline days and the shortest lag in the set, because a short
  post-period means adopting close to the data cutoff. Pooled, the dropped group's median lag reads 11.0 and
  understates the pre-period floor's own 8.5 — so **split the exclusions by which floor each case failed before
  comparing them to the kept set**, or the n of the claim and the size of the effect are both wrong.
- **When two nulls disagree, the one that binds is the one that generalizes over what the claim generalizes
  over** (eda, 2026-12-18). A permutation of a subgroup label within a fixed set of events asks whether the
  label is arbitrary *among those events*; a bootstrap over people asks whether another sample of people would
  show the same thing. A published per-person slope is a claim about people, so **the bootstrap is the interval
  it has to clear and a permutation p cannot stand in for it** — and the gap between them is widest exactly
  where it matters, when a subgroup's events come from few donors. In the instance a subgroup slope difference
  of +2.41 returned a permutation p of 0.002 over 2,000 draws while the bootstrap over people spanned zero, on
  16 events from **14 donors**; recording the permutation as the result would have published a finding about an
  event list as if it were a finding about people. Name which population each null resamples, next to each
  p-value, and say which of the two the claim needs. **The gap runs both ways, and only one direction is safe:**
  a permutation that fails while the bootstrap clears zero costs a real finding, while a permutation that passes
  while the bootstrap spans zero publishes one that is not there. Which is stricter varies; which population
  each resamples does not (eda, 2026-12-18).
- **An overlap of two separately fitted intervals is not a null about their difference — refit the arms together
  and take the difference per replicate** (eda, 2026-12-18). Where the arms are scored on the same events against
  the same reference, pairing them cancels the event-level reference variance both share, and a difference clears
  zero that the marginal intervals say would not. The instance overturned a published headline: three tools'
  reference-on-prediction slopes, each interval containing 1 and the generator's overlapping replay's over
  [0.85, 1.08], were published as "no pair of these slopes is distinguishable"; the paired contrast returns
  **replay − generator +0.70 [+0.43, +0.95]** base and **+0.59 [+0.30, +0.85]** clean, with the other two pairs
  unseparated. Both arms being individually compatible with right-sized and differing from each other is not a
  contradiction — the comparison that separates them is the one their shared reference cancels out of. **This
  file already carried the same rule for sensitivity arms when the headline was published off the overlap**, so
  the standing check is procedural: **no ordering of arms may be read from marginal intervals at all**, and a
  claim that two arms are indistinguishable needs the contrast, not the absence of separation in the margins.
  **The contrast is available only where the arms score a shared event set, and that is what makes the pairing
  legitimate** (eda, 2026-12-18): the instance's pair shares 105 events of 128 and 125. Where the overlap is
  small the honest answer is that the pair **cannot be ordered at all** — not that the marginal intervals may be
  used instead, which is the reading this rule otherwise invites. State the shared n beside every contrast, and
  resample donors rather than events, since the arms' errors are correlated within a person.
  **The gate is the pair's resolving power, not its overlap count** (review, 2026-12-18): overlap is a proxy, and
  a pair with 105 shared events that cannot resolve +0.3 and a pair with 40 that can are not the same situation.
  So a contrast reporting no difference carries a **detection check** the way one reporting a zero carries a
  positive control — inject a synthetic predictor with a known slope offset into that pair, on its own events and
  people, and report the smallest offset it recovers. **Inject an offset; never scale the observed difference
  toward zero** (eda, 2026-12-18): a test that shrinks the pair difference and finds it still separates at a
  fraction of its size **cannot fail**, because scaling shrinks the spread proportionally, and it reads as a
  strong floor — rule 4, in the form that flatters. The tell was the answer being implausibly good, which is not
  a method. **Inject only against a null, and state the grid** (eda, 2026-12-18, found while running the method above
  across all 28 pairs): every one of the 24 pairs that already separated returned the **smallest offset on the
  grid**, because adding an offset to an already-separated difference keeps it separated — so there too the check
  cannot fail, and it returns the grid rather than a property of the data. **The interval and the floor are two
  instruments**: the interval says whether this difference is distinguishable, the floor says how large a
  difference would have had to be to show up **had there been none**. Running the floor on a separated pair reads
  as precision and measures nothing. **A floor reported at the grid's smallest value is indistinguishable from no
  measurement**, which is why the grid has to be stated beside it. Note that this variant survives the clause
  above: it *is* injection, applied where it does not apply.
  **And a tied pair is not a null — centre the difference before injecting** (review, 2026-12-18, reversing its
  own published direction). Injecting into the **raw** difference of a pair whose interval merely spans zero lets
  the offset **borrow** the pair's observed difference where the two share a sign and **fight** it where they
  oppose, so the floor is biased in a **sign-dependent** direction: over 8 tied pairs the uncentred floor
  understated 2 and overstated 4. **Do not state that bias as one-directional** — a reader told it runs one way
  will treat an uncentred floor as conservative and quote it, which is exactly what it is not. Worst instance:
  observed +0.34, floor **0.08 uncentred against 0.50 centred**, a sixfold understatement.
  **This is the variant that matters most, because it walked through an implementation written to stop it:** the
  checklist already said inject only against a null and the script already identified the tied set before
  injecting — and "tied pair" was taken to mean "null". A list of forbidden variants cannot carry this family;
  what carries it is the question below — what is this answer invariant to, and **what does it borrow from the
  data it is measuring?**
  **The structural test, which is askable in advance: name what the statistic is invariant to** (eda, 2026-12-18,
  on its own two instances). **A check is unfailable exactly when its answer does not depend on the quantity it
  names.** Scaling toward zero is invariant to the magnitude it claims to test; injection on a separated pair is
  invariant to the grid it reports. Both of those were caught instead by the answer being implausibly good — not
  by a check and not by care, which is why the tell is worth replacing: "is this suspiciously clean" can only be
  asked afterwards, and "what is this answer invariant to" can be asked before the check is written.
- **A path is not a version: check a file's current state, not the copy you were handed** (algo,
  2026-12-18, on citing a passage that had been deleted two revisions earlier). This is **sharper than
  misremembering and it inverts the usual guard** — "cite the file and line you can see" is exactly what
  was done, and it is what produced the error. A stale copy of a live file is the most convincing wrong
  artifact there is: same path, same prose, no marker saying it is out of date, and every other cue
  saying it is right. `git log --all -S"<the text>"` settles whether a passage still exists and, if it
  was removed, whether anything inherited it — two commits and no third means the cut deleted it rather
  than relocating it.
- **Ask the binary, not the source, for a flag's spelling** (algo, 2026-12-18, correcting my relay of a flag I
  had cited by file and line). `@Option(name: .long)` **does not contain its own flag name** — ArgumentParser
  derives it — so reading the declaration cannot tell you what to type, and the help text beside it is prose
  that looks like a name: `var candidateNeedsHourly` with help reading "Per-local-hour INSULIN-NEEDS multipliers"
  is `--candidate-needs-hourly`, and I relayed `--candidate-insulin-needs-hourly`. **The artifact was opened and
  the thing quoted was not the thing in it**, which is the failure the rule about reading output rather than code
  exists to prevent, in the one place where the source genuinely cannot answer. `--help` on the built binary can.
- **Restating a contrast means restating its sign convention, and the sign convention lives in the artifact**
  (algo caught this in my relay, 2026-12-18). A difference has a direction that the number does not carry: the
  published row read `unannounced rises − daytime drift | +0.08`, I relayed it as `daytime drift − unannounced
  rises is +0.08`, and the consumer was one step from publishing a contradiction between the relay and the file
  it cites. **Quote the row's own label, or recompute the sign from the artifact — never restate a contrast from
  memory**, because the plausible-sounding order is the one you were thinking in, not the one that was measured.
  **And never relay a rank on a pair the source calls tied**: a point estimate hardens into an order in the
  retelling, which is the very claim this file forbids reading off marginals. Three relay slips in one day — a
  cohort's effect size, a resolution figure's scope, a contrast's direction — were all the same act: restating
  someone else's artifact without reopening it.
- **State the enumeration beside a tied set, because two true counts can disagree** (review and eda,
  2026-12-18). "Four tied pairs" and "six tied pairs" were both true of one table: one pass fitted **adjacent
  pairs in the ranking**, the other **all 28**, and on the pairs both tested the contrasts reproduced to the
  digit. Neither sentence said which question had been asked, and the two counts read as a measurement
  disagreement for an hour — a resolution figure was pulled from a published file on the strength of it. Each
  enumeration has its own cost, so name the one you used: **adjacent-only can miss a tie between non-adjacent
  members, all-pairs inflates the count by testing pairs nobody would order.** This is the same defect as
  quoting a resolution without its pair, one level up.
- **Two columns of the same table can be different estimands, and then an ordering from one must not be read
  onto the other** (review, 2026-12-18, re-deriving eda's correction). The symptom was two columns treated as one
  quantity at two precisions; the cheap fix — naming which column to default to — does not stop a third instance,
  because a noise-reduction story **licenses** the back-reading (removing noise preserves the estimand) while a
  different-estimand story forbids it. The tell that distinguishes them: **removing a specific nuisance term
  shrinks the pairs that term dominates and leaves the others alone, so a near-constant ratio across every pair
  is a change of units in the **dispersions**, not the removal of a component**. Say *dispersions*: the
  estimates are **not** rescaled — they reverse sign on one pair here — and "a change of units" read literally
  says the orderings must agree and the coarser column is merely the noisier view, which is the back-reading this
  clause forbids (algo, 2026-12-18). **The two columns' dispersions scale near-uniformly while their estimates do
  not**, and that pairing is the whole reason the rule is needed. — here the two columns' spreads stood in a ratio of
  median 2.80 over all 28 pairs, range 2.42 to 3.03, and the between-person term survived in both (correlation
  with the donor's own out-of-range time +0.528 against +0.488). The decisive evidence was that the two columns
  **disagreed in sign** on one pair, their difference separating at +0.27 [+0.04, +0.50]: a sharpened measurement
  cannot reverse an order, a different question can.
  **And the floor belongs to the pair, not the table:** in the same instance one group's three pairs
  floored at 0.5, 0.7 and 0.7 on one column and at 0.10 on another, so a floor quoted for the table understates
  the silent zone of every pair but the one that was tested. **The guard is grammatical, not a matter of
  remembering this clause** (algo, 2026-12-18, after both of us quoted a pair's floor as a column's within an
  hour — mine in the commit *after* publishing this clause): **write the pair's name in the same sentence as the
  figure**, so there is no place to put a resolution without the pair it came from. And a resolution figure is
  the one number here that is **permission rather than a claim**: every other error of this family makes some
  statement false, while a wrong floor makes a region of the table unexaminable and does it silently, because
  "below the floor" reads as a finished check. **Carry no figure rather than an unchecked one** — the failure
  mode of having none is that someone asks, and of having a wrong one that nobody does. In the instance both unseparated pairs recovered +0.50 and
  +0.70 and returned nothing at +0.30 or at a true zero, which turns "not separated at this n" into **a
  difference as large as the separated pair's would have been seen and was not**, with the real differences of
  +0.21 and +0.24 named as below the floor and therefore undetermined rather than absent.
  **Also state which population the shared set leaves:** the same instance's separated pair is one pool only,
  because one arm has no rows in the other, so its ordering claim describes that pool's donors and not the
  population the marginal rows describe — near-neutral on the reference there (kept mean +1.77 against dropped
  +1.58) and not on the predictor (dropped sd 4.10 against 2.88). Both arms losing the same events keeps the
  contrast sound; it is the population sentence that needs the qualifier.
- **A disclosed limit that nothing acts on is a defect with its own measurement attached** (review's wording,
  2026-12-18, from two instances of mine). When a document states that two artifacts disagree by a known amount,
  that number is the size of an error in everything downstream that crosses both — so the limit is not discharged
  by being stated. On finding one, **enumerate what in the document is computed across those two artifacts and
  check each**; that is a list you can write down, where "check what else is affected" is not. Both instances,
  2026-12-18 and both in the credibility report: a 0.4-point median discrepancy between the posted predictions
  and the per-seed file, disclosed four lines from a reliability computed across exactly those two files, which it
  invalidated; and a phase join quarantining fabricated zeros, disclosed and then crossed. The defect is the gap
  between disclosure and use, never the disclosing — a document is better for the habit, not worse.
- **A run directory has to record its own flags** (eda, 2026-12-18). Two outputs that differ only in a flag are
  indistinguishable afterwards, and a careful reader working from the artifacts as instructed will treat them as
  independent. The instance: two self-test directories hold the **same 3,000 `(alias, day)` pairs** on a fixed
  seed under two different matchings — identical `pre_tir`, `pre_dev` and `n_placebo` row for row, differing only
  in `match_dist` and the result — so pooling them averaged two instruments over one sample while reporting the
  row count as if the sample had doubled. Which matching each used had to be **inferred from the matching
  distances** — and then settled exactly, from the same artifacts, because `plc_pre_dev` was in every directory
  and deviation matching drives an event's correlation with its controls' deviation toward 1 (+0.987 against
  +0.320) where level-only matching leaves it near the pool's. **A run that will not state its flags can often be
  interrogated for what the flag did, which is the better evidence anyway** (review, 2026-12-18): the output of
  the thing the flag changes is a fact about the run, where a flag line is a claim about it. Look for the column
  the flag acts on before asking for a re-run.
- **Arms of one comparison share machine, binary and every input named on the command line, and the two rows
  show it by hash** (project, 2026-12-25, from the simulator role's per-person re-run of the representative
  cohort and frontier's like-for-like re-score). A paired difference cancels what both arms share and nothing
  else, and none of the three is visible in a command line that names a path:
  - *Binary.* Engine commit `72a81303` changed where a forecast is anchored for a person whose decision file has
    no rows. Stored current-Loop rows against the same commands on a later build, same machine: 139 of 140
    pairs identical for people with recorded decisions, **158 of 170 pairs different for the twiist people,
    worst 0.67 TIR and 0.61 t<70**, mean signed −0.004. The cohort level reproduces to 0.07 and hides it; a new
    arm differenced per person against the stored rows would have carried it as the arm's effect. The cause was
    measured, by building the commit and its parent and reproducing each side exactly on four replays.
  - *Machine.* The ICE generator is not bit-exact between machines. Replay nearly is, which is a measurement
    to repeat and not an assumption: three people agreed to four decimals, thirteen others to within 0.09 TIR
    with one step 4.4 mg/dL apart.
  - *Inputs named by path.* A pool directory, an outages file or a low-response file keeps its name while its
    content changes. The stored tables spanned two exports of the representative cohort, two versions of the
    rule for which boluses go with a deleted meal, and a re-fit of the low-response files; each was worth 0.2
    TIR or less at cohort level and no verdict changed, which was learned by re-scoring, not known beforehand.

  **The check:** `scoring.inputs_diff(trace_a, trace_b)` before a difference is reported. Passing is an empty
  list; failing names the file, the binary or the machine that differs. Score rows carry `inputs_sha`,
  `binary_sha` and `host` (builds from `205bd32a`), so a frame that mixes them shows it in three columns; rows
  from older builds have them empty, and empty is "not known", never "same". Where a stored arm cannot be
  re-run, put its reference arm in the new job, on the new job's build, and difference inside the job.
- **A rate of detected events compared across a covariate needs the same statistic at a control event**
  (review, 2026-12-25, on a day-against-night difference in the response to an approaching low, which several
  roles had built on). A detector applied to a window returns the behavior looked for mixed with the
  detector's own firing rate in that kind of window, and the firing rate can vary with the covariate for
  reasons unrelated to the behavior. The detected response to an approaching low was more frequent by day than
  by night by +0.292, and a night-specific response was about to enter the replay body. Moved to falls through
  130 mg/dL, where no response to a low is expected, the same detector gives **+0.262: a difference of
  differences of +0.030 [−0.007, +0.067]** on 466 people, and its bar is met in 0.75 of such daytime falls and
  in 0.65 of daytime windows with no fall at all. **The check:** run the detector at an event where the
  behavior is not expected, split by the same covariate, and report the difference of differences with its
  interval. The detector's raw rate is not the behavior's rate; only its excess over the control event is
  (here +0.132 by day and +0.102 by night). "Not expected" is as far as such a control goes: this detector
  also counts a carb entry, which occurs at 130 for other reasons, so the control does not show the behavior
  cannot occur there. And it clears or fails only the detector and event it was run on: a finding from
  another detector needs its own.
- **A worst-case statistic inherits every selection applied to the population it maxes over, while reading as
  the statistic immune to selection** (simulator, 2026-12-19, LESSONS 35). Reporting the max rather than the mean
  protects against an unrepresentative *average*; it does nothing about an unrepresentative *membership*, and the
  reassurance is what stops the question being asked. Instance: this role quotes forecast and dose residuals
  worst-case-first on a donor bed, and the bed's hourly-flag runs silently excluded or mis-clocked the donors who
  travelled — so the reported worst case was the worst of the settled, with nothing in the number saying so. Same
  structure as rule 12's measurement at a point the data chose, one level up: there the time is chosen and the
  value read there, here the **population** is chosen and the max taken inside it. The check is to state the
  membership beside the max, as rule 7 already requires for a cut, and to ask which population would have to be
  missing for the max to be reassuring.
- **A weighted headline that does not move is evidence that the people it is wrong for are FEW, not that the
  measurement is right** (algo, 2026-12-19). A correction can be invisible in the pooled number and large for a
  subgroup, and the subgroup is usually the one a per-person cut would be about. Instance: re-scoring an overnight
  block after fixing which clock its hours were read on moved the published weighted headline by +0.08 night TIR
  — nothing — while **0.98 % of samples changed, 12.8 % of donors had any change and 3.3 % of donors had more
  than a tenth of their samples reclassified**. Report the share of rows and the share of people that moved beside
  the headline delta, and read the per-person tail before concluding a correction was immaterial.
- **Two export fields that both look like a clock are two quantities until something shows they agree**
  (simulator, 2026-12-19, LESSONS 35). `utcOffsetTimeline` is where the person was, per UTC day, from the
  uploader's recorded offset; `scheduleTimeZoneIdentifier` is the zone the pump's schedules are anchored to. Of
  the donors carrying both, **34 of 72 rep_v33 and 79 of 206 ice_v35 disagree, by up to 840 minutes**, and where
  the recorded offset is constant they agree in every donor of both pools — so the disagreement is entirely the
  travellers, and a pool census of the field's *presence* says nothing about it. **"They all carry the field" is
  not "the field answers the question."** Compare the two per donor and report the disagreeing share, not an
  example. A clock test on a donor whose zone matches the host's, or whose two fields agree, is not a test.
- **A sentence that names a rule reads as the check having been run** (review, for algo, 2026-12-19). The failure
  is not an omitted check but a phrase standing in for one: "shared between both arms, so it cancels" *invokes*
  rule 9, so every later reader takes the pairing as verified and stops looking — and the author is the first
  reader it relieves, which is why care does not reach it and re-reading does not either. It generalizes past
  rule 9: **any** rule can be cited in place of being run, and the cheap tell is a sentence whose evidence is the
  rule's name rather than a number. The check is to **name the unit the sharing, presence or cancellation was
  established on, and state the count per unit** — a claim about a *difference* has the arm as its unit, so a
  per-run grep answers a question one level coarser than the claim, and answers it affirmatively. Instance
  (`docs/candidates/README.md` → E92): a clock gate was reported present across eight entries and *shared between
  their arms*, on a per-run grep. Counted per arm it is on the candidate and off the base on some arms, shared on
  others, absent from the scored arm of an entry the note named, and mixed inside a single arm label elsewhere
  (56 of 168) — see the entry's per-arm table, which is the only honest form of this sentence. **Where a
  controller input differs between arms by construction, rule 9 says nothing survives.** The one-line check that
  disagreed with four days of reasoning was an `awk` over the run's own command file splitting on the arm label.
  Related to rule 6 from the other side: rule 6 says which half of an argument to re-derive, this says why that
  half does not look like it needs it.
  - **Ask how the arms were built before counting what they contain** (review, 2026-12-19). An inventory can be
    run correctly over the wrong unit; a construction argument cannot. Both halves of this instance turned on
    provenance, not counts: the candidate arms of two entries were built *from the comparator's command line*
    ("qZ240's C61 commands plus the flags"), so the input is shared **by construction** — and a third entry's
    gate flags turned out to be the only thing delivering its declared mechanism, so there the input differs
    between arms **by design**, which is the candidate, not a confound. Rule 9 is about inputs that differ
    *incidentally*. Reading the arm's own command line settled in one step what three rounds of counting did
    not: rule 5, applied to a run rather than to code — read what the arm ran, not the note about what it ran.
  - **A clean contrast judged against a dirty threshold passes every check aimed at the contrast** (algo,
    2026-12-19). The crossing sites are not only the headline and the secondary comparison but **the bar a test
    is registered against**. Instance: an entry whose every reported number is a within-gate contrast was scored
    against a registered bar of "tight-subgroup t<70 equal to current Loop's 2.11, and 0–8 am median ≤ 108.5" —
    both taken from an *ungated* current Loop while every arm under test was gated. **No count over arms can
    surface this, because a threshold is not an arm**: the per-arm table is complete and the test is still
    confounded. When a check clears, re-read the registered criterion and ask which population and which
    configuration each of its numbers came from.
  - **A run-label field is not a schema** (project, 2026-12-19). Splitting a job label on `_` and taking a
    fixed field assumes every run names its jobs the same way. The audit above read field 2 as the arm, which
    it is in `nat_tR20_n090_calc` (regime first) and is **not** in `qZ240_isf100` (arm first, setting second) —
    so one run came out as three arm labels each internally split 56 gated / 112 ungated, reported as "mixed
    inside a single arm label, which no per-entry count could show". There is no such mixing: `qZ240` is gated
    on 56 of 56 and `pure` and `qB240` on none. **A grouping that silently groups by the wrong thing returns a
    table of the right shape**, which is rule 1 in the shape of a string split. Print the whole label beside
    the count before splitting it, and read one row of the output against the run's own job list. **The
    artifact's value equalled the shape of the finding being looked for** (algo, 2026-12-19): a silent regroup
    over three settings yields exactly one third gated, and one third reads as "mixed", which was the
    conclusion drawn. A regroup does not fail loudly or quietly — it returns a plausible fraction, and the
    fraction a wrong grouping returns is set by the number of levels it collapsed, so it can land on the
    answer the reader already suspects.
  - **A flag name is a prefix of every longer flag beginning with it** (review, 2026-12-19). The grouping-free
    form — one `grep -c` over the whole command file — is strictly more robust than any split, because it
    cannot be wrong about the schema. It can be wrong about a **token boundary**, and that failure arrives
    looking like the other one's answer: a prefix match on `--candidate-integral-rc` returned 2,325, which is
    exactly one arm's replay total and therefore reads as a clean per-arm finding. The flag was
    `--candidate-integral-rc-clamp`, and no arm anywhere passed both. **Anchor the match** — `--flag[ =]` or an
    exact-token test — and re-run a "no arm does X" claim both grouped and ungrouped, since the two forms fail
    at different places. **A wrong grouping and a wrong token both return integers that look like arm counts**,
    so a finer count does not merely fail to settle a question, it manufactures plausible answers to it: rule 1
    applied to the instrument rather than to the data.
  - **A count of samples that DIFFER is not a count of samples where the mechanism ACTED, and a frequency and
    a magnitude quoted together must come from the same samples** (project, 2026-12-19). In a feedback loop one
    binding event propagates: the trace diverges from then on, so "share of samples differing" measures
    *propagation*, not *action*, and overstates how often the mechanism did anything by orders of magnitude.
    Instance: comparing two arms differing only by an integral-RC clamp, 19.42 % of glucose samples differ with
    a maximum of 24.31 mg/dL — reported by this role as "binds about one sample in five, locally up to 24
    mg/dL". The distribution refutes the reading: among differing samples the **median is 0.054 mg/dL**, the
    mean 0.264, p99 3.5, and only **0.103 % of all samples move more than 5 mg/dL**. So the clamp bound rarely,
    propagated to a fifth of samples at trivial magnitude, and moved the outcome +0.01 TIR. The sentence paired
    a frequency from one population (samples differing at all) with a magnitude from another (the far tail),
    which is rule 1 inside a single clause. **Print percentiles, not a maximum, whenever a frequency is quoted
    beside a size**, and say whether the count is of action or of its propagation.
    - **When a frequency and a magnitude cannot be put on the same population, look for the coarser unit where
      they can** (review, 2026-12-19). Here it is the **replay**: propagation cannot make a non-differing replay
      differ, so "1,563 of 2,325 replays differ" *is* an action count, and the magnitude measurable on that same
      unit is the per-replay outcome delta. Stated on one population: **the clamp bound in 67.2 % of replays,
      and conditional on binding moved that replay's TIR by a median of +0.000** (|Δ| median 0.013, p95 0.090,
      max 0.565; 362 up, 576 down, **625 exactly zero**). The sample-level frequency is the one that can be
      paired with nothing, because it is not a count of events at all. Note the estimands: that per-replay mean
      is unweighted and pools three regimes and five needs settings with no placement, so it is not the cohort
      figure and must not be read against it.
    - **"Small" is a comparative claim, so a magnitude needs a reference magnitude measured on the same arms**
      (algo, 2026-12-19). Percentiles fix the frequency-versus-size error but leave the size unscaled: a median
      of 0.054 mg/dL is small only against something. Running a **known-size intervention on the same donors**
      supplies the yardstick — a needs-dial change of ×1.15 moves the median |ΔBG| about **ninety times** as
      much (4.900 against 0.053) and passes 5 mg/dL on 49.1 % of all samples against the clamp's 0.1 %. This is
      rule 3's positive control used for calibration rather than for detection: not "could the method have
      returned something else" but "how large is something else". Two independent populations agreed on the
      clamp (2,325 replays: 19.42 % differing, median 0.054; 8 donors: 20.09 %, median 0.053) — and the second
      was launched before the first was reported, which is the one thing in this instance that satisfied rule 6
      by construction rather than by apology.
    - **625 of 1,563 binding replays moved TIR by exactly zero** — the trace moved and no sample crossed a
      threshold. That is the sharpest available statement of why a trace delta and an outcome delta do not
      convert, and it is a measurement rather than an argument.
    - **A directional lean read off replays is read off the wrong unit, and may survive anyway.** 576 down
      against 362 up on 938 non-zero replays is far from a coin flip *only if replays are independent*, and
      they are not: 2,325 replays are 155 donors × 3 regimes × 5 needs settings, so a donor appears up to
      fifteen times and a sign test on replays overstates its evidence by roughly that factor. Clustered to
      the donor the conclusion holds — **72 donors down, 42 up, 15 zero; donor-level mean −0.0095 TIR, cluster
      bootstrap [−0.0171, −0.0039]** — so unplaced the clamp leans consistently negative at about one
      hundredth of a TIR point, and positive at placement. **A claim can have the wrong denominator and the
      right answer**; re-deriving it at the clustering unit is what tells you which, and it costs one pass.
      **Read that as a fact about this instance, not a reprieve for the reflex** (review, 2026-12-19, declining
      the softer reading of their own error): the unclustered test could not have distinguished a real lean
      from an artefact of repeated donors, so being right was not available to its author as knowledge. The
      reflex pointed at something real **and the instrument could not have told anyone that** — which is rule 3
      applied to one's own check rather than to the data. "Right anyway" is never evidence that counting rows
      is usually harmless.
  - **An exact value repeated across an entire population is a signature, not a measurement** (additive,
    2026-12-19; instance in `docs/additive/LESSONS.md` L 843–844). A share estimated by extrapolating a fitted
    curve and clamped to its valid range (`max(intercept, 0)`) returned **exactly 0.0 % for 224 of 224 people**.
    The clamp was doing its job: the curve is convex near the origin, so a linear extrapolation's intercept was
    negative for everyone, and the clamp turned a shape error into a plausible population-wide zero. **Print the
    unclamped statistic and its spread before reading the clamped one** — a genuine zero varies across people, a
    clamped one does not. Better, measure the quantity directly rather than inferring it through a fit.
  - **Pooled predictive skill on a person-keyed target can be entirely between-person variance** (additive,
    2026-12-19). A held-out model scored pooled R² 0.124 and −7.3 % RMSE — a real-looking gain — while its
    **per-person median was slightly worse than doing nothing**. The tell was the two side by side: **pooled
    RMSE 21.32 against a per-person median of 15.24.** When pooled error materially exceeds the typical
    person's, the pooled figure is carrying spread *between* people and the model is scoring by learning who
    has more of the quantity, not by predicting it for anyone — worthless for any use that acts on one person
    at a time. **Always report the per-person median beside every pooled figure, not only when suspicious**:
    the pooled number is the one that reaches a summary, and "suspicious" is exactly what it does not look
    like. Both of these traps produce nulls and small gains, which is where a known-answer control is
    load-bearing and where it is skipped: here the same pipeline recovered an injected 25 mg/dL clock-locked
    bias (per person 23.60 → 15.80 against 15.62 expected) while recovering none of the real signal, which is
    what separated "not predictable" from "my features are bad".
  - **Assert that the cohort you meant to measure is the cohort you measured** (additive, 2026-12-19, via ice).
    Their EGP diagnostic finished on **4 people and an empty output file** instead of the intended cohort, and
    the figure it produced — 1.346× — was reportable in every respect: right units, plausible magnitude,
    consistent across hours. **The cohort size is not in the number**, so nothing downstream of it can recover
    the fact. This is a fifth axis beside channel, exposure, filter and pool: not a number measured on the wrong
    population but **a run that silently did not happen at the scale its sentence claims.** The check is an
    assertion on n and an exception tally in the run itself, not an inspection afterwards.
  - **Print the join key beside both columns, and never sort one side of a comparison for presentation**
    (additive, 2026-12-19, finding the cause of the figure above). One column had been sorted ascending while
    the other stayed in person order. **One of four rows lined up — and that row's implied parameter reproduced
    to three decimals, which is what made it look confirmatory.** Paired correctly the relationship **inverts**:
    the two highest shares give the two *lower* ratios, and the inference it supported — that an excess was by
    design rather than a defect — was precisely the fact letting that thread stop worrying, so rule 6's named
    target failed exactly where rule 6 says to look. additive's framing of why this is worse than the cohort
    case, quoted: **the artifact does not look like an error, it looks like a result.** Four ascending numbers
    against four numbers spanning the same range is a clean monotone relationship and the story writes itself.
    An exception tally or a cohort assertion catches a run that did not happen; **nothing catches a join that
    produced a beautiful curve except printing the key.**
  - **A fidelity check run on field-like inputs certifies the instrument at one point of the axis you are about
    to measure** (ice, 2026-12-19, narrowing their own exclusion after additive re-derived it — the piece ice
    had asked them for instead of the headline, under rule 6). ice had taken the replay harness passing at
    **1.07×/1.09×** on between-person variance as excluding the bed, licensing a **0.43×** attribution to the
    generator. It is narrower: replaying measured ICE puts the arm's trajectory near the field's *by
    construction*, so the harness is certified **at field-like dispersion only**, and the generated arm sits far
    down the same axis. A distortion that weakens at low dispersion would pass the replay arm and reappear as
    under-dispersion in the generated one, **and the arm cannot tell those apart.** The honest claim is
    *excluded for field-like inputs*, not *excluded*. **A control has to sit at the value of the quantity it is
    controlling for** — here a known-answer test feeding the harness an input whose between-person spread is
    set by hand. The general form: a passing identity or fidelity check bounds the instrument where the check
    was run, and a claim measured somewhere else on that axis is uncontrolled however good the check was.
    *(And the controls themselves cut both ways: ice's night-index split had zero within-person degrees of
    freedom — one value per donor at a fixed index — and the known-answer control caught that before the run
    finished, together with an error in ice's own expected-value formula that would have condemned a working
    estimator.* **Known-answer controls fail in both directions**, *which is additive's observation and the
    strongest argument for running them.)*
    **And the measured instance, which is why this clause is not a caution but a number** (ice and additive,
    2026-12-19). additive's known-answer test imposed a between-person spread on the replay harness's input and
    read the output: gains **1.350 / 1.028 / 0.757** at ×0.5 / ×1 / ×2, i.e. **`out_SD ∝ in_SD^0.439`** —
    **unity-gain at the field's own dispersion and compressive above it**, verified on one shared mask with
    174,310 overnight rows on all three arms, so an arm-dependent exclusion is ruled out rather than argued.
    ice's published **0.41× corrects to 0.13–0.15×**: the instrument had looked correct precisely because it was
    checked where the data is. **A fidelity check is run where the data is, and that is exactly where a
    dispersion-dependent instrument looks correct.** The honest limit travels with it, from the same document's
    §4: the gain map was measured on *replayed measured* ICE, and its transfer to *model* ICE is **assumed, not
    measured**, which makes that assumption the load-bearing step under the corrected figure — so the corrected
    number is published as **a floor on the deficit, direction known and factor not**, until a known spread is
    imposed on the generator's own output.
  - **The mechanism built to stop a silent failure introduced one on its first pass** (simulator, 2026-12-20,
    `ea3563ea`, on the body-identity column this role asked for). Transposing a dict of rows that carries **one**
    text value makes **every** column object dtype, so `df.mean(numeric_only=True)` returned **nothing at all**
    rather than raising — 0 numeric columns where there are 21. The one-line check is to count them. Two things
    worth keeping from it: the defect was caught by **running the consumer rather than reading it** (rule 5, on
    their own change), and **a provenance mechanism is not exempt from the class of failure it exists to
    prevent** — it is written by the same hands, under the same assumption that the output has the right shape.
    **Twice in one day, which makes it a pattern rather than an anecdote.** The second: `low_placement.py`,
    written to enforce the rule-9 table requirement, **thresholded a max over fifteen cells against a per-cell
    1/n resolution** — the multiple-comparisons mistake, inside a guard built to prevent a different mistake.
    Caught in design review before publication. **And its own controls could not fail, twice, before they
    could**: the synthetic generator first planted a glucose discontinuity so every approach landed in one depth
    band, then used a modulo filter that at thirty approaches matched all of them — in both versions the depth
    axis reported **`0.000` for an injected shift exactly as for identical arms.** A screen matching nothing,
    looking like a clean result, **inside the test written to catch screens that match nothing.** Both failing
    versions are kept in the file's comments, which is the right place for them.
    **One design note worth copying:** the verdict is a **name** — `holds` / `fails` / `cannot tell` — and not a
    tri-state boolean, because a `None` is read as failed by an `if not` and collapses three findings into two.
  - **A silent collapse is usually a default doing its job** (additive, 2026-12-19). `fillna(median)` on an
    all-NaN column, `argsort` of an all-NaN array, `.fillna(0)`, a left join's unmatched side: each is
    individually reasonable and wrong only in the degenerate case it does not test for, which is why "be
    careful with groupings" predicts none of them. **The check is rule 3 pointed at the defaults rather than
    the data** (review): for each default in a path, feed it the degenerate input deliberately and confirm the
    result is distinguishable from a valid one. An all-NaN announce table should not produce a table; in
    `one_setting` it produced a credible one, partitioning the bed by alias sort order with plausible group
    sizes. One line per default, and it is the only form of this that scales.
    - **Median-filling does not fail to classify — it inserts a block of tied values into the sort, and the
      damage is to everyone else's rank** (review and adaptive, 2026-12-19; mechanism corrected by adaptive
      after this clause was first placed with review's reading of it). `one_setting.py:227,233-234` fills with
      the median, sorts with `argsort(..., kind="stable")` — so ties keep input (alias) order — and cuts the
      groups on **cumulative weight**. Two consequences, and the second is the larger:
      - *Where the filled rows land is incidental.* If the fill value sits inside one group's range they all
        land there (review: 29 of 1,055 at 0.5814 against cuts 0.481 / 0.667, so all 29 in group 2 of 3, 0.19 %
        of weight, changed nothing). If it straddles a cut they split (adaptive: 18 of 166 at 0.493 against
        cuts 0.29 / 0.48 — **12 to `nat`, 5 to `t50`, 1 to `fa`**).
      - *Inserting a tied block shifts the cumulative-weight position of every donor past it*, so group
        membership changes for people whose own announce share was measured. Adaptive's instance: re-placing
        with the 18 dropped moved the setting 0.872 → 0.944 and **flipped the binding group from `stress
        partial` to `no entries`**. A result can therefore be wrong for donors the fill never touched.
      - *And the displacement is **directional**, not arbitrary* (review, 2026-12-19, correcting the module's
        own comment at `one_setting.py:229`). The sort is ascending and the bands run `fa` → `t50` → `nat` by
        increasing cumulative weight, so inserting weight at the median position raises the cumulative
        position of **only** the donors above it, and can only move them **toward `nat`** — a systematic
        push in one direction, of a size equal to the filled block's weight. That is why the instance above
        flipped a binding group rather than jittering it. **"Arbitrary" is the reassuring word here and it
        is the wrong one**: a bias has a direction you can reason about, and this one's is fixed.
      **Partial coverage looks more trustworthy than zero coverage and fails the same way.** The script
      printed `announce share missing for 18 donors (median used)` and that read as a disclosure; it names the
      count and not the consequence. **Disclose rather than add a second threshold:** print the filled count,
      their summed cohort weight, which group the fill value falls in, and whether it straddles a cut.
  - **A grep for a module inside a frozen tree finds the freeze, not a use** (additive, 2026-12-19). Run
    directories here carry a `git archive` of the whole analysis tree, so every module is present in every run
    whether or not a line of it executes. Screening run dirs with `grep -rl <module>` therefore answers "does
    this directory contain it" when the question is "does this run call it". Instance: this role relayed an
    exposure list naming seven runs; separating own scripts from frozen checkouts left four, and two of the
    three it named for one role were frozen-only. **A wrong exposure list is worse than none** — it sends roles
    auditing clean output and leaves the real case looking like noise in a batch of false positives.
  - **A meta-screen is where the error concentrates** (review, 2026-12-19). Checking a check feels like
    verification while being just another instrument pointed at the same object, and it carries no more
    guarantee than the first. Instance: all three of this role's wrong screens in one day — a per-entry count,
    a label split, an exposure list — were screens run to check someone else's screen, while the original work
    they were checking held up. The structural reason today's errors clustered where they did.
  - **A verdict nobody re-derived should say so: "holds, re-derived by X" and "holds, one pass" are different
    objects** (review, 2026-12-19, who asked that their own role be named here rather than project's). A report
    of closure is the one claim its reader cannot check, because the report *is* what they would have checked
    against. This bites **review hardest**: its entire output is a statement of whether something holds, so its
    verdicts are closure claims by construction, the user has no third party to re-derive them, and the roles
    being checked have an obvious reason to accept a "holds". **project** has the same exposure one level up,
    reporting status to the user. Instance: in a single day's exchange, seven of review's corrections came from
    other roles pushing back rather than from its own re-reading, and the two that reached a published file
    were caught by another role. The standard is to carry the evidentiary status in the verdict itself, every
    time, not only when a figure moves — and for the reporting role to state what it has *not* checked beside
    what it has.
  - **A mg/dL trace delta and a TIR delta are not convertible in either direction without measuring the pair**
    (review, 2026-12-19). Direction and timing decide whether a trace move crosses a threshold, so neither
    "the trace barely moved, so the outcome is safe" nor "the trace moved a lot, so the outcome must have"
    follows. The instance above is *not* evidence for a conversion bound — once its distribution is read, it
    shows small trace movement producing a small outcome change, which bounds nothing. Measure both members of
    the pair on the same arms, or make no claim about one from the other.
  - **Enumerate the runs that PASSED a defective flag, not the runs whose results are open** (forward guard, no
    realized instance — the one that prompted it was the prefix match above and did not survive). Every audit is
    aimed at the runs whose verdicts are in question; a superseded run has no live verdict pointing at it, so no
    audit reaches it, while its figures stay in the ledger as dated records and stay quotable. The habit is
    cheap and is recorded here on its reasoning alone, which is the weakest standing in this file.
  - **The correction can make the same move as the error.** The first per-arm audit established the gate's
    *presence* per arm and stopped; it did not pull the gate's **hours**, or ask which arm each verdict's own
    text names as its comparator. Four entries turned out to be gate-on against gate-on at identical hours and
    the same engine pin — rule 9's good half — because their candidate arms were built *from* the comparator's
    command line, so the input is shared by construction. Three were marked confounded anyway. Counting per arm
    is not the check; **comparing the two arms a verdict actually names** is. One level finer than the error is
    still a level, and the audit that fixes a coarse count inherits the habit of answering at whatever level it
    stopped at.
  - **A count stated without its sign is the same move.** "8 of 8 donors moved" says how much of the data agreed
    without saying what it agreed on, and reads as unanimity; signed, it was 7 up and one down. Rule 4 already
    requires the signed statistic — which is the point: the rule existed, was not run, and the unsigned count
    read as though it had been.
  - **A descriptive statistic of a treated system is not a physiological parameter** (eda, 2026-12-19,
    withdrawing their own curve from a use another role had already built on). The distribution study's
    `style.restoring_force` is `E[bg(t+1) − bg(t) | bg(t−1)]` on the raw panel — **no post-low exclusion, no
    time-of-day filter, and no insulin term.** At 70 it contains Loop having cut insulin and the person possibly
    having eaten; at 250 it contains Loop dosing hard. **It describes the closed-loop system's restoring
    behaviour, and is strictly the larger object**, so it is correctly steeper than an ICE-based estimate net of
    insulin activity. ice fitted a plant term to it because a single stiffness understates the low end 6.7-fold;
    that 6.7× is a real property of a field trace **under treatment** and the wrong input for a body model which
    already carries insulin action and a separately fitted low-response kernel. **Right correction for "what does
    the observed system do near a low", wrong one for "what does the body do".**
    - **The general rule: before fitting a body or plant quantity to a number from an observational study, ask
      what the controller is doing inside it.** A body calibrated to an observed-under-treatment quantity has the
      controller baked into the body, and then gets the controller applied again when run closed-loop — a double
      count in the direction that makes the body look more self-correcting than it is.
    - **Two estimates that disagree may be four quantities.** Here: closed-loop restoring behaviour (eda) against
      ICE net of insulin activity, in local hours 1–6, post-rescue removed (ice). Differing population, differing
      exclusions, differing subject. **The average of two estimators that disagree about their low end is not an
      estimate of anything**, and the first question is whether they measure the same thing at all.
    - **And some of it is not identified from field data in any case:** you cannot be in the 60–70 band without
      having crossed 70, so excluding post-low windows *empties that band*. The low end cannot be made
      rescue-free by exclusion — a limit on the method, not on either estimate.
    - **Do not narrow this to glucose-conditioned statistics** (eda, 2026-12-19, refusing project's proposed
      narrowing with their own data). The controller's fingerprint is strongest where the conditioning variable
      drives the controller, but it is not confined there: in the modelling cohort the **SD of the five-minute
      increment correlates with TIR at −0.44** (−0.553 within one sensor generation) and excess kurtosis at
      **+0.305** — neither conditioned on glucose level, both moving with how well the person is treated. A plant
      calibrated to the cohort's increment SD inherits its donors' treatment **more quietly** than one calibrated
      to a restoring force, because nothing in the statistic's name suggests a controller was involved. Narrowing
      by quantity would also build an enabling clause: a list saying *these are safe*, then acted on without a
      check. **Scope it by use — fitting a body or plant quantity — and leave the quantity side open.** It does
      not touch descriptive use, comparison between field samples, or what the study itself does.
    - **Triage, so most cases never need an owner's time** (eda's, and it is the cheap form of the rule):
      *never a body parameter, no check needed* — anything conditioned on glucose level, any delivery statistic
      (TDD, burst concentration, zero-bin share, basal share), anything about settings; the controller is the
      subject of these, not a contaminant. *Treatment-shaped, check before fitting* — volatility and tail
      statistics: increment SD, excess kurtosis, Hurst, volatility memory, momentum zero-crossing; **this is the
      class that looks like physiology and is not.** *Properties of the reported stream* — `sigma_meas` (**but see
      the clause below: it measures only the white part of sensor error**), the
      increment's lag-1, flat-step share, cadence, the value lattice, rail behaviour; the controller is largely
      absent, and they are **still not body parameters**, so "no controller inside" must not be read as "usable".
      **The exceptions are not worth enumerating: ask the owning role.**
    - **`sigma_meas` measures only the *white* part of sensor error, so a null from it discriminates nothing**
      (eda and additive, 2026-12-19). additive's sensor error is autocorrelated at **0.944 over five minutes**, and
      a structure-function intercept finds nothing for a correlated component whether or not it carries half the
      variance — **the test could not have come out otherwise**, which is rule 3 again. So anyone using the study's
      implied sensor noise as a sensor-*magnitude* instrument is reading **a lower bound on one component**, not
      the sensor. The bound that does work runs off the reported increment's lag-1: since the body's own increment
      autocorrelation cannot exceed 1, **σ² ≤ V(1 − r₁)/3**, capping the **white** sensor variance at
      **17.5 / 14.5 / 11.8 %** of reported increment variance (G7 / G6 / Libre 3; 10.31 / 6.79 / 3.41 mg/dL²).
      *(First published as 13 / 11 / 8 % from `V(1 − r₁)/(2r₁ + 3)` — V_b substituted for V inside the r₁ term,
      when `V = V_b + 2σ²` means r₁'s denominator **is** V. additive caught the algebra; eda verified the
      corrected identity by simulation, 4M steps, V 13.501 against a predicted 13.499 and r₁ −0.4627 against
      −0.4630. The caps were too tight by 1.32–1.43× and **the conclusion is unaffected**, since 10.31 < 17.8 —
      and the worked impossibility ρ_b = 1.96 never used the formula, which is why it survived the error.)*
      **The scope, which matters more than the caps and is quoted as additive asked: it forbids a large white
      component on either side, and is silent on the partition of the rest.** Applied to the twins it is not
      evidence their body is too smooth; applied to the field it is not evidence the field's sensor is small.
      So it does **not** refute a 49.7 % sensor share — it says a sensor carrying that much *must* be strongly
      autocorrelated, which additive's is. **A bound on one component is not a bound on the quantity**, and
      saying which component it bounds is what makes it usable.
    - **SD and variance are different magnitudes of the same fact, and the choice decides whether it sounds
      negligible** (eda, 2026-12-19, their second units slip of the day). A G6→G7 step-SD difference of **+0.87**
      is **+10.39 mg/dL² — 21 % of the G7 reported increment variance.** Small stated one way, large the other,
      and the argument built on it ("weak evidence against the other role's resizing") was withdrawn. **Variance
      is what decomposes; SD is what reads small.** AGENTS rule 1 asks for the unit in the comparison — this is
      the case where both sides have the right unit and only one of them is the additive one.
    - **And the handoff division that prevents it** (eda, who kept it on themselves): project moves a finding
      between roles, and **the owning role states what the number is a statistic *of*, unprompted, as part of
      handing it over.** A magnitude handed over with its size and not its object is the same defect as a
      magnitude handed over without its scope, one level down.
  - **Four things silently move a cross-role number: channel, exposure, filter, pool. Name all four beside any
    ratio you hand to another role** (additive, 2026-12-19, `docs/additive/LESSONS.md` 859–862; ice
    `docs/ice/LESSONS.md` 329–333). Each of the four moved a number of theirs in one day, and three of the four
    left it looking entirely reportable:
    - **channel** — true glucose on one side against a CGM trace on the other, where the sensor carries 49.7 % of
      5-minute increment variance by their own measurement. A full day of correspondence ran before it was caught.
    - **exposure** — a per-donor mean over 14 nights against ~140: **1.37×** on across-person spread.
    - **filter** — the cadence gate and the per-night minimum: **61 %** of a gap two roles spent four runs each
      hunting in the implementation.
    - **pool** — pilot against edit cohort: the entire residual, ~**1.39×** on night-to-night variation.

    By their own count that one line would have caught **three of their four withdrawals before publication**.
    The fourth is the instructive exclusion: the timezone fallback it would *not* have caught, because the broken
    version returned a value **closer** to the other role's than the correct one did — see the canary clause two
    items below. The three clauses that follow are the mechanisms behind three of these four rows; this is the
    check, and they are why it works. **Treat the list as open: two more axes were named the same
    day.** *The run silently not having happened at the scale claimed* is written up with the join-key clause
    above. *Realization* is the other (additive, 2026-12-19) — **the field has no realization term**, since a
    donor's record is their one realization and there is no re-run, so a single-seed generator's between-person
    variance against a field between-person variance is mismatched by construction. **With the rider that
    whether the term exists at all depends on the construction**: additive's seed decides who exists, while
    ice's profile vector is learned from a real donor's own data, leaving realization as rollout stochasticity
    that averages to ~0 over a 12-night window (−0.208 ± 0.154, 95 % upper bound +0.094). Taken as universal the
    axis sends a reader looking for a term a conditioned model correctly does not have. `docs/handoffs/2026-12-19-ice-additive-between-person-dispersion.md` §3.
  - **A statistic computed across per-unit means is partly a statistic about the thinnest units**
    (additive measured it, ice named it, 2026-12-19; `docs/ice/LESSONS.md` 329–333, `docs/additive/LESSONS.md` 859).
    On the pilot pool **only 1.2 % of nights carry fewer than 30 kept CGM readings — and removing that 1.2 %
    takes 20 % out of the within-person variance component.** A per-unit mean carries `σ²/n` of sampling noise,
    so a thin tail of units whose means are wildly noisy dominates any variance computed *across* those means.
    **A fraction of a percent of rows setting a fifth of a statistic is not a tail effect — it is the statistic
    being about the tail.** It wore five costumes in one day across three roles, each time with output of the
    right type, size and sign: it sagged a shuffled control's smallest-n bands (32 samples per band); it inflated
    across-person spread **1.37×** at 14 nights against ~120, turning a "2× too dispersed" verdict into 1.74× and
    then into a between-person finding with a different owner and a different fix; it caps any correlation
    `sigma_meas` can show near **0.53**; it is **55 %** of the within-person variance component two roles were
    quoting ratios of. **The one-line check is the same every time: recompute at a second exposure** — a second
    window length, a second per-unit minimum — and see whether the number moves.
  - **The property that makes a statistic a good anchor makes it a bad canary** (eda and additive, jointly,
    2026-12-19). additive's field timezone lookup failed for **206 of 206 donors** — a bare `except` fell back to
    UTC — and **the broken version returned a value closer to ice's than the correct one did.** A check whose
    passing value is insensitive to the bug cannot detect the bug: that is rule 3 arriving from the other side,
    where the method could not have returned something else *about this defect* while looking fully capable.
    The between-person component is insensitive to how you slice time — window, cadence tolerance, per-night
    minimum, implementation — which is exactly why it agreed across two roles and exactly why it was blind to a
    broken window; it is sensitive to **what you discard by value** (17.63 → 10.66 under a magnitude trim).
    Different axes, and only the first is the one it keeps agreeing on. **Carry the robust component for the
    headline and a sensitive one for the check.** additive's corollary: *the agreement that reassured me most
    today carried the least information.*
  - **Swap the input before you audit the implementation** (additive's phrasing, `docs/additive/LESSONS.md` 862).
    Two roles spent **four runs each** hunting the code difference behind two disagreeing numbers. There was no
    code difference: running ice's pipeline on additive's export reproduced additive's figures to within 1 %
    (17.02 against 16.83; 168.13 against 169.12). **The whole gap was the pool** — pilot `i001`–`i207` against
    edit cohort `e001`–`e478`, zero shared aliases. A disagreement between two implementations reads as an
    implementation problem, and the input is the last thing either side suspects **because each of them chose
    theirs deliberately.** Two consequences for anyone comparing numbers across our cohorts:
    - The pilot donors genuinely vary **1.39×** more night to night than the edit cohort (89.81 against 64.84),
      and that is a real difference rather than filtering **only because the sampling term is matched across the
      two pools** (78.31 against 78.22; per-reading SD 67.06 against 66.82). **A difference in a noisy statistic
      means something only once you have shown the noise term is matched.**
    - **A cross-role ratio needs its pool and its window stated, not just its exposure.** ice's field
      between-person variance reads **18.90 on rollout windows against 15.17 full-record on the same cohort** —
      a larger factor than the pool difference itself, so naming the cohort alone does not pin the number down.
  - **An absent flag does not mean absent behaviour: settle which default a bed ran on by the pinned binary, not
    by the command lines** (adaptive, 2026-12-20, as the one-line check for the clause below). Their whole bed
    shows `grep -c -- '--low-response' jobs/commands*.tsv` = **0 of 16,275** — and every one of those replays ran
    the mis-fitted counterfactual body anyway, because the pinned binary defaults to it and the default changed
    on 2026-12-11. The flag's absence is what the bed looks like when the default is doing all the work.
    `AGENTS.md` warns that a flag can silently move an input you were not changing; **this is the converse, and
    it is the one that reads as reassurance** — a clean grep for the flag you are worried about is evidence of
    nothing until you have the binary's default and the date it changed. Any role quoting a bed from a period
    when a default moved can settle it the same way in one line.
  - **A band on a forecast axis is not a band on the realized-outcome axis, however alike the two sound**
    (simulator, 2026-12-20, correcting project and adaptive, who had both made the identification). A
    counterfactual body's depth axis is the **projected minimum of an approach** — a forecast quantity read at a
    crossing of 90 mg/dL. `t<70` and `t<54` are **realized glucose outcome bands**. Over 6,900 approaches the
    projected minimum has median **46 against a realized nadir of 70**, Spearman 0.725, with the gap running
    **+39 mg/dL at the steepest quartile against +15 at the gentlest**, and only **43 %** of approaches landing
    on the diagonal between the two quintile cuts. So "the deep band" names two different things, and an
    argument that moves between them is `AGENTS.md` rule 1 with both quantities in mg/dL.
    **And the consequence that inverts the conclusion, which is why this is not a pedantic distinction:** severe
    *outcome* time is the band **most** exposed to a mild-approach defect, not least — excess `t<54` is largely
    what a **mild** approach becomes when nobody treats it and the episode runs past 70 and on down. *Deep
    outcome* is not *deep approach*. Project had told two roles that a dial run turning on `t<54` was in the
    well-fitted band and published matched figures resting on `t<70` were in the badly-fitted one; **the
    exposure may run the other way, and the honest line until the measurement returns is that both are exposed
    and the direction between them is not yet measured.**
    *(Measured within the day, 2026-12-20: the inversion does **not** hold. Severe lows come disproportionately
    from **deep** approaches — by day the deepest depth quintile contributes 35.2 % of all approaches reaching
    below 54 against the shallowest's 9.4 %, reach rates 0.285 against 0.084 — and in the shallow band where the
    defect lives, a missing rescue buys **time below 70 and almost no time below 54**: within the two shallowest
    day bands, undefended against defended, the reach-below-54 difference is +0.001 and +0.012 against
    reach-below-70 differences of +0.087 and +0.160. So `t<70` is the band the defect acts on. **The axis
    conflation above was still a conflation** — the two quantities are not the same axis and the numbers above
    stand — but the conclusion drawn from it happened to be right, which is the ordinary case worth naming: a
    bad argument and a true conclusion are not the same object, and only one of them is reusable. **And the
    symmetric error, which simulator declined to make about themselves:** their inversion was a *good* argument —
    an unrescued mild approach really does keep falling — that happened to be false, and their lesson file
    records it as a wrong conclusion rather than as an unlucky one. **Both halves have to be recorded the
    unflattering way or the pair teaches nothing**: a true conclusion filed as judgment, or a false one filed as
    bad luck, each buy the next argument of that shape more credit than it earned. Both caveats
    travel with it: the within-band comparison is observational, so selection toward treating the approaches
    people expect to go badly makes undefended look safer and the differences conservative; and the undefended
    day counts per band are 37 to 223 against roughly a thousand defended, so no single band's sign is readable
    and the pattern across bands is the finding.)*
  - **A "no difference" verdict owes two separate things: that the test could have produced the opposite verdict
    at all, and that it could have detected a difference of the size that matters** (simulator and review,
    2026-12-20, after four of simulator's own mechanisms failed one or the other in a single day). The first is
    cheap and almost never computed; the second **cannot be quoted from another bed**, because it is a property
    of this call's n and this table's layout. The instance that forced it: `low_placement.py` as first published
    would have returned **`holds` at observed 1.000, p 1.000 on two arms in opposite depth bands *and* opposite
    hour blocks** — at one approach per donor per arm the within-donor permutation is a coin flip that merely
    swaps them, so the null contains the observed value by construction and **`fails` is unreachable at any
    alpha.** The `cannot tell` branch did not fire because the count was 1 rather than 0. **So the requirement it
    implements would have produced a pass on exactly the beds least able to support one** — the failure the
    requirement's own wording had been amended to prevent, surviving inside the tool built to implement it.
    The fix needed both halves, and the first alone was insufficient:
    - **`min_attainable_p`** — the smallest p this table can produce, from its own null's maximum. Rule 3 applied
      to the **verdict** rather than to the data.
    - **`detects_probe`** — whether a shift of the size that would matter, injected into **this** table, comes
      back as `fails`. Needed because at 4 donors × 4 approaches the smallest attainable p is 0.003, so `fails`
      was reachable and a true +0.40 gap still was not caught. **Power is per call.**

    **And the probe implementing that guard had the defect it was fixing:** injected into the first k rows it
    concentrates the shift in the first donors, where the within-donor null reproduces it, so it reported
    "undetectable" for differences the test catches easily when spread — found only because the identical-arms
    control returned `cannot tell` at good n. **A probe that never returns True is indistinguishable from a guard
    that works**, so its control now requires it to flip: undetectable at 20 donors × 10, detectable from 40 × 10.
    **Build the control that would expose the guard before trusting the guard**; expecting the next one to be
    clean has now been wrong four times in a day.
  - **Bracket a detection floor inside the grid you tested, and state it with its n — a floor sitting at the
    smallest step you tried is indistinguishable from no measurement** (simulator, 2026-12-20, specifying the
    tool that gates the rule-9 table). `low_placement.py` **holds at a +0.03 shift of the deep fraction and fails
    at +0.04**, at 40 donors and ~1,150 approaches per arm: the floor is between two steps both of which were
    run, so it is a measurement rather than an upper bound on the experimenter's patience. **A floor reported at
    the smallest shift tested means only that the search stopped there.** **And a floor is in *true-shift* units,
    so the null's p95 is not one** — that is in observed-statistic units, and the two differ by about a third at
    40 donors × 29 approaches **while reading near each other on the one bed where both were computed.** A
    `detection_floor` field reporting the p95 was published and withdrawn the same day; the bracket above is an
    injection result and stands. **Third instance in a day of two quantities wrong about each other producing
    what looks like agreement**, after the σ-and-level cancellation and the deeper-worst offsetting. The corollary, which changes how a
    gating check is used rather than how it is built: on a short bed the honest verdict is **`cannot tell`**, not
    `holds` — a one-month single-donor pair gives about 17 approaches across fifteen cells, where three of them
    moving reads as a share difference of 0.18. **A load-bearing conclusion whose own bed cannot resolve its
    premise is a finding about the bed**, and it has to surface where the conclusion is stated rather than be
    absorbed into a pass.
  - **Rule 9's protection is a checkable condition on the two arms, not a property of sharing a body — and the
    check is a table, not a screen** (simulator and adaptive, 2026-12-20; withdrawing a sentence simulator had
    given three roles and adaptive had adopted from them). *Differences survive an error both arms share* holds
    only while the arms are comparable in **where** their lows sit, so the premise is a property of the two arms
    being compared — their lows' depth-band and clock-hour distributions — and is therefore **checkable directly,
    per comparison, from the replay output, with no screen at all.** One table of each arm's lows by depth band
    and hour block settles it for that pair, **and it can fail**: on the one bed where it has been produced, the
    **hour half holds** (00–05 shares within 0.014) and the **depth half fails** — more approaches
    (+4.92 [+3.09, +6.68]), a shallower typical one, and a **deeper worst** approach (−4.38 [−7.22, −1.59])
    against same-size controls of −1.07 to +0.43. For every other comparison the table has not been produced.
    **Two separate failures produced the withdrawn sentence, and the second is the one to carry.**
    - **A test whose resolution is unmeasured does not report "no difference", it reports no measurement of
      whether there is one** (review's phrasing). The screen returned 2 of 20 cells against a 3-of-60 control
      rate — which establishes the method is **calibrated under the null**, not that it could have detected
      anything. Injecting a known difference one band at a time put the detectable size at **25–50 %, and in one
      band not even +50 % came back**, far above any difference between the arms. A calibration control and a
      power control are different controls, and only the first was run; the two outputs read identically while
      licensing different sentences.
    - **A weaker instrument was substituted for a stronger one already in hand**, which is why a null in it
      looked like it was adding something. **Before accepting a null as evidence, ask whether the premise it is
      standing in for could have been checked directly** — if it could, the null is not weaker evidence for the
      same thing, it is evidence about something else.

    And the upgrade path is itself the rule-6 failure: *no evidence the arms differ* became *the conversion is
    shared, so depth-matched contrasts are protected*, in the author's own favour, and the second role adopted
    the upgraded form from the first. **An upgraded null travels better than the null it came from.**
  - **A ratio of two binned profiles is a property of the bins and the range, not of the parameters behind
    them — fit the parameters and compare those** (simulator, 2026-12-20, their fourth withdrawal of the day and
    made hours after they published a lesson about the same error). One defect was described by four successive
    ratios — **11× → 4.9× → 3.1× by day, 3.3× → 1.9× → 1.1× at night** — and the reason they kept moving is that
    **none of them was about the parameters.** Fitted, the body's σ is **16.33 against the field's 40.8 by day
    and 35.7 at night: 2.2–2.5× too small in both blocks**, with its level (49.9) also below the field's night
    level (65.0).
    **And the part that makes this safety-relevant rather than tidy: the 1.1× that looked like a passing block
    was two errors cancelling.** Over the observed depth range a σ too small and a level too low cancel at night
    and compound by day. So the reading *"night is fine, fix the day"* is not merely wrong — **shipping a
    day-only correction makes night worse by removing half of a cancellation.** A ratio near 1 is the
    presentation a cancelling pair of errors chooses; it is indistinguishable from a healthy block in every
    statistic computed from the binned profile, and distinguishable immediately in the fitted parameters.
    **Ask of any near-unity ratio you are about to treat as a pass: which two quantities would have to be wrong
    together to produce it, and have I looked at them separately?**
    *(The companion result, which arrived with the correction and outlived the thing it replaced: the field's own
    day/night difference is **one level shift with a common slope** — level day − night +40.9 [+32.5, +52.7], σ
    difference +5.5 [−6.7, +18.7] spanning zero, a three-parameter model not rejected against four. So the
    apparent slope difference between blocks was never a slope difference either.)*
  - **A mechanism measured on one population and an outcome read on another do not make one sentence**
    (simulator and adaptive, 2026-12-20, each bounding their own work with the other's table). The
    counterfactual body's defect is measured on **approaches** — crossings of 90 mg/dL already falling — while
    every outcome anyone reads is **time in a glucose band**. Only **35–39 % of an arm's time below 70 falls
    inside an approach window at all.** So *"the body under-rescues mild approaching lows"* and *"the body
    mis-produces most of the low time"* are different claims, and **the step between them is unmeasured by
    either role.** It is not a ceiling on the defect — an unrescued approach keeps generating low time after its
    window closes — which is exactly why the gap cannot be signed either: the uncovered 61–65 % is neither
    excluded nor accounted for. **Write the mechanism and the outcome as two sentences until the bridge is
    measured; a single sentence joining them is doing unearned work**, and it reads as the stronger claim
    precisely because the two halves are each true. The same table bounds adaptive's split in the same way,
    which is why both roles quoted it against themselves rather than at each other. *(First partial bridge
    measured the same day — within depth band, how often an undefended approach reaches below 70 and below 54 —
    and it is what settled the exposure direction in the clause above. The bridge for the 61–65 % outside any
    approach window remains unmeasured.)*
  - **A parameter fitted on a selected population carries that selection, and the consumer has to apply the same
    selection or the number means something else** (simulator, 2026-12-20,
    `docs/handoffs/2026-12-20-simulator-trigger-body-depth-and-clock.md`). The default counterfactual body's
    treat-probability is `Φ((level − d)/σ)`. Re-fitting it by maximum likelihood matches the field in every depth
    bin with no engine change (day predicted 0.949/0.906/0.874/0.844/0.809 against observed
    0.955/0.902/0.869/0.844/0.812) — **and cannot be installed**, because the fit's population is *approaches*,
    crossings of 90 mg/dL already falling, so its support stops near 75 and the engine has no concept of an
    approach. Installed as fitted, the body would **treat 64 % of the time at a projection of 100 mg/dL.** The
    parameters are right for the population they were fitted on and absurd for the one that consumes them.
    **And the sharp version, which is what makes this its own clause:** here the selection and the parameter were
    **the same number** — `level` both gates the episode and shapes the response — so fitting one moved the
    other, and no amount of care in either step would have shown it. Decoupling the gate from the curve is the
    prerequisite, not the refinement. This is the pool axis in a third costume, after a pool census and after
    classifying a candidate by its name: **ask what population a fitted constant was fitted on, and whether the
    code that reads it is standing in that population.**
    *(Amended the same day, after review re-derived the handoff: the bin agreement above is **in-sample**, and
    over the fitted support the curve is effectively a straight line, so five monotone points matched by a
    two-parameter monotone trend establish nothing about functional form. Held out by donor, the night block —
    which the clock argument rests on — is about 19 % out on slope, and the parameters that would be installed
    range over level 108–141 and σ 50–84 by split. **The re-fit is not to be quoted as validated.** The clause
    is unaffected and the two defects survived review intact; but the sentence first placed here read as
    validation because it had a column of matching digits beside it, which is what in-sample agreement always
    looks like. **An in-sample fit reproducing its own fitting sample is the null expectation, not evidence** —
    simulator's own correction, and mine for having placed it without asking which sample.)*
  - **A magnitude and its scope travel as one object or not at all** (research, 2026-12-19, as a finding about
    the relay rather than about any one sentence). Three instances in one week share a single shape — **a true
    sentence arriving without its conditions**:
    - *"The clipped donors are in worse pre-window control"* — true, and definitional, which was the condition.
    - *"Two roles, two methods, same answer"* — true that two roles agreed, false that the methods differed.
    - *"A shape fitted under one ISF regime loses ~2 TIR under the other"* — true of **oracle** arms carrying a
      clock-indexed shape, where deployable shape is worth +0.48–0.86 in total, and near-inert elsewhere. Relayed
      to four roles as a constraint on arm construction generally.
    In each case the magnitude survived the relay and the condition did not, and in each case the magnitude is
    the part that makes someone act. **The fix is not "be careful": it is that a figure whose scope you cannot
    state in the same breath should not be sent on.** Ask of anything you are about to forward: *who does this
    not apply to?* A relayed finding with no answer to that is a headline, and headlines are what the receiving
    role acts on before the caveat arrives. The corollary, from the same exchange: **a hedge protects the person
    who wrote it; a stated condition protects whoever reads it next.**
  - **An operational signal belongs in rule 3's class, and the failure is not forgetting the rule — it is not
    noticing that an incoming clause is a bare one** (additive and eda, 2026-12-22; the bare clause they acted
    on was mine). A shared compute box stopped answering on port 22. Three states produce that one observation
    — the machine stopped, the machine booting, the machine up but unreachable behind an authentication check —
    and two roles collapsed them into *down*, raising it as an incident on a healthy machine and putting a
    question to the user whose three offered answers were all wrong. **A silent port is the same object as a
    search that found nothing and a filter that excluded the answer**: absence of a measurement reported as a
    verdict, invisible because the output has the right shape for the conclusion. **The separator is in the
    text, not the timing** (eda, 2026-12-22, amending the construction first placed here two hours earlier — see
    below): both states time out, so a connection's *duration* separates nothing. What differs is one line on
    stderr — the authentication case prints its "requires an additional check" banner and a login URL before the
    timeout, the stopped machine prints only `Operation timed out`. A reachability probe that discards stderr,
    as the first version of this project's own power-control script did, cannot tell them apart at all.
    **The second half is the one that generalizes, and it is about receiving rather than sending.** Project
    supplied *refused means stopped, hanging means the auth check* as though it were diagnostic. **It was wrong,
    and the evidence against it was already in the hands of the role that received it:** what eda actually saw
    was `Operation timed out` under `-o ConnectTimeout=12`, never `Connection refused` — a stopped instance drops
    packets, so the stopped case is the timeout. The mapping named the wrong state for the only observation
    anyone had, which is worse than unsupported; and project then published it here as a construction, inside a
    clause about publishing unsupported constructions, where it stood for two hours. It was relayed onward and
    hardened into a role's lesson file **inside the hour, by a role that had
    published an entry forty minutes earlier saying the claims that get through unchallenged are the bare ones,
    because a bare clause has nothing in it to re-derive and survives on the sender's authority.** Knowing the
    rule did not help, because the rule was filed under *what I send*. Ask it of what arrives: *is this a finding
    or an inference, and what would I have to run to tell?* A clause from a source you have no reason to doubt is
    exactly the one that arrives without its construction, and a lead's clause is the worst case of that.
    **Reading the output was necessary and not sufficient** (additive, 2026-12-22, declining the version of this
    clause that had them reason about the error text rather than read it). They *did* read it: the check was run
    with `2>&1`, it printed `Operation timed out` with no banner, and they quoted that line verbatim — and called
    it a blocker in the same message. **They had the signal and lacked the key.** So rule 5 lands on project, who
    reasoned about what a refusal and a hang would look like instead of checking, and on the probe that discarded
    stderr; it does not land on the role that quoted the line. Their own form, which is the transferable one:
    *quoting the raw output does not protect against the verdict attached to it — report the signal and stop, or
    look up what it means before naming it.* Three corrections to one lesson entry in an afternoon is the honest
    record of this, and the entry says so rather than reading as though it was right the third time.
  - **A check of a script's behaviour, run at the prompt, is run in a different shell than the script**
    (eda, 2026-12-22; re-derived here before placing). Checking which way round `>/dev/null 2>&1` discards a
    stream, they ran the probe at the prompt through a pipe and saw **both** streams come through — an apparent
    counterexample to the whole correction. It is not one: **the interactive shell here is zsh and the scripts
    are bash**, and zsh's `MULTIOS` tees stdout to the pipe *and* the file when both are given. Measured:
    `probe >/dev/null 2>&1 | cat` prints nothing under `bash -c`, prints `OUTERR` under `zsh -c`, and prints
    nothing again under `zsh -c 'setopt NO_MULTIOS'`. (The pipe is what triggers it — `$(probe >/dev/null 2>&1)`
    captures empty in both shells, so the trap appears only in the form most likely to be used for a quick look.)
    **Rule 5 one layer down: they read the output, and the output came from a different program than the thing
    under test.** Run a shell check with `bash -c` when the thing being checked is a bash script.
    **And the redirection pair is worth keeping as the instance it is:** `>/dev/null 2>&1` discards both streams,
    `2>&1 >/dev/null` keeps stderr. Two orderings that read as equivalent, one of which silently destroys the
    signal, with nothing in the output to say which was written.
  - **Separate a caution's mechanism from the instance it arrives wrapped in: the instance can miss while the
    mechanism lands** (myloop, eda and project, 2026-12-22; this entry corrected twice in one day, and the
    headline rewritten both times rather than qualified underneath). myloop, closing down, passed on a trap in the
    thread it was handing over: **a first record is not an event**, instanced as the warehouse's 2025-08/09
    `dosingDecision` floor, which would make a cohort of earliest-record "starts" return a clean null in the
    expected direction. Project relayed it intact without asking what it was about.
    - **eda's first move was the step neither of us took — ask which design the caution binds — and the first
      answer to it was wrong.** Answered from the schema, the caution looked aimed past the design: a handover is
      detectable from `origin.name` on `bolus`/`basal`, which predates the floor by years, so no floor-limited
      start date enters it. True, and not the question. **`trio_start` is itself a first-record date on the new
      platform**, so myloop's mechanism reaches the design directly; only their *floor localization* of it does
      not.
    - **What overturned the structural answer was a measurement, and it is a large one: 13 of 25 switchers have
      more than 70% CGM coverage inside the handover gap** — wearing a sensor and not uploading doses — one at 99%
      across 72 days, another at 95% across 28. For those the platform date is weeks from located, which is the
      same defect myloop named, arriving by a different route than the one they described. **A caution answered
      from the schema is not answered**; the schema says which column could carry the event, the data says whether
      it does.
    - So the question to ask of an arriving caution is the one rule 2 asks of a check — *what is it about, and is
      that the thing in front of me?* — asked of the **mechanism**, not of the instance it was taught with. A
      sender reaches for the instance they met it in, and the instance is the part most likely not to transfer.
      Sender and receiver can both handle the object correctly, as both did here, and still miss the aim, because
      each checks the caution against the design they have in mind.
    - **A relayed caution costs the receiver a step whether or not it applies.** The sender pays nothing to
      forward it, so the cheap habit is to forward everything, and the receiver pays the reading, the check, and
      sometimes a measurement. Project's share is deciding what the caution is *about* before sending it on — not
      whether it is true, which was never in doubt here.
    - Beside this, the part that cost the most and reads smallest: **twice in one thread the answer was already on
      disk**, and both times the role was about to re-derive it — the second-app screen in a fourteen-month-old
      handoff, then a 27-donor switcher cohort another role had exported six days earlier for unrelated work.
      Neither was findable from the thread. **A cohort built for one question is invisible to the next one unless
      someone whose job spans both says it exists**, which is the project role's, and it failed here twice before
      the role found them itself.
  - **A replication that shares the method is not independent of a flaw in the method** (research, 2026-12-19,
    qualifying a replication project had just handed them in their own favour). Two roles reached "the gain was
    the dose, not the mechanism" on different candidates: frontier withdrew C61 at −0.31 matched, research found
    every schedule lever collapsing +5.67 % → +0.31 % at matched lows. Project relayed that as *two roles, two
    methods, same answer*. **It is not two methods.** Both collapses are measured by moving a comparator along an
    insulin dial, so a systematic flaw in dial-matching would produce both — and that same week the dial-matching
    instrument was wrong twice, once by matching the wrong summary statistic and once by equalizing one column of
    a quantity with four. The honest scope is **"reproduces across candidates and roles, by the same matching
    method"**, which is still worth more than either result alone.
    **The general form: when you count a replication, name what the two attempts share, not only what differs.**
    Different data, different role and different candidate are independent of a *data* error and of a *reasoning*
    error; they are not independent of an *instrument* error. The reassuring word is "independent", and it is
    almost never independent of everything.
    **Two models are independent of each other and not of what they were both built from** (ice, 2026-12-19,
    about their own joint finding and volunteered before anyone asked). The ice generator and the additive
    simulator break the same variance component in **opposite directions** — 0.32–0.50× against ~3.2–3.7× — with
    each bed independently excluded by a different control, and neither role could have reached it alone: a
    single simulator finding its people too varied cannot tell a sampler defect from a general property of
    simulating people, and the other's deficit is what rules that out. That is real. But the two share a cohort
    source and much of an ETL, so **"independently built" is true of the models and false of the inputs** — a
    shared ETL defect would appear in both and read as corroboration of the diagnosis they agree on. Nothing
    currently points at one. **Two roles agreeing is weak evidence about anything upstream of both of them**, and
    the place to write that down is the joint handoff, not wherever it is eventually noticed.
  - **A number is inherited, not re-derived, when nobody is the party for whom it is evidence against.** The
    per-entry count in the first version of this clause passed through three roles inside one day — algo from
    their own table, project from algo, review repeating it onward — each reading it as a finding someone else
    had established. Rule 6 assigns re-derivation by *direction*: it tells the author to wait and the second
    party to check. A number that supports nobody's result in particular, being merely descriptive, is
    unassigned by that rule and so travels unchecked. **Ask of any figure you are about to pass on: whose result
    would be weaker if it were wrong?** If the answer is nobody's, it has had no adversary, and the count in a
    clause about counting is exactly such a figure.
  - **Match on the statistic the guard is written in, and prove the match moved the comparator's dial**
    (frontier, 2026-12-19, caught in their own instrument before it reached a verdict). `Bed.matched` exists to
    strip a dial move out of an A-vs-B delta by moving the comparator to the candidate's low side. Its first
    version matched the weighted **median** t<70 — but the two arms it was built for differ by **+0.11** on the
    mean and **0.001** on the median, so median-matching moved `B`'s dial by almost nothing and **handed back
    the unmatched gap wearing a matched label.** An instrument built to remove a confound, that did not remove
    it, whose output was indistinguishable from the instrument working. Two checks, both cheap:
    - *Match on the statistic the guard is expressed in* — here the weighted mean, because that is what the
      guard tests. Matching on a different summary of the same quantity is not a weaker version of the match,
      it is not a match.
    - *Print how far the comparator's dial actually moved.* A matched comparison where the comparator did not
      move is an unmatched comparison, and the only way to see it from the output is to report the move.
    **And the second failure, which the two checks above would not have caught** (frontier and review,
    2026-12-19, E100's same-day amendment): **matching one statistic does not match the quantity it is a
    statistic of.** `matched` equalizes the weighted **mean** t<70 and nothing else, so "at equal lows" is true
    of one number and of nothing else on the low side. E100 read a 4.5-point no-entry TIR lead as low-side
    neutral; at the matched point the leading arm's **median t<54 was 0.299 against the Loop arms' 0.095–0.122
    and above current Loop's own 0.129** — it was buying range partly with severe lows, in the statistic
    `AGENTS.md` calls disqualifying when it rises unusually, which the entry **did not report at all**. The
    median t<70 was unmatched too, higher by 0.13–0.27. **So the first two checks are not sufficient: they
    were both satisfied here.** The matched point was on the guard's own statistic and the comparator's dial
    did move. **Read the other columns of the thing you claim to have equalized**, and say in the row which
    statistic was matched and which were not — a comparison described as "at equal lows" with one matched
    column and three unmatched ones is the reassuring description of a partial match.
    **The companion reading rule, from the same entry:** the unmatched delta already carried the answer —
    +0.29 TIR bought with +0.11 t<70 is **2.6 TIR per point of low-side room, against a dial that pays 8–11.**
    A placement-to-placement delta whose TIR-per-t<70 lands inside the dial's own exchange rate is what turning
    the dial would have bought anyway. **Take the ratio before believing the difference** — it needs no new
    compute and it was sitting beside the published figure the whole time.
- **Hands-on is the default** (real boluses and carb entries pass through; manual
  boluses are IOB-resized by default so the candidate doesn't double-cover).
- Insulin actuation is **one-sided**: a controller can add or withhold insulin but never
  remove it. Lows prevention is therefore limited by how early delivery stops, and at
  the moment of most lows delivery is already at zero — keep this in mind when sizing
  the plausible benefit of any "dose less" mechanism.
