<!-- Role overlay. Loaded via ROLE.md; see AGENTS.md → Roles. -->

# Role: exploratory data analysis

Observational, summative, factual. Candidate mechanisms and therapy proposals are the
**frontier** role's job — findings go to the live document, not to a dosing change.

## Current goal (set 2026-12-05, Pete)

eda owns the population the project goal is scored on, and measures unannounced meals in it.
Both feed docs/GOALS.md.

1. **Refresh the representative cohort (first).**
   - Recompute `cohort.csv`'s measures over the v33 export window (`~/.loop-eval/rep_v33/full`,
     2026-04-01 → 10-07).
   - Fix the reweighting to the reference engagement proportions (Cohort Justification §7),
     stating the weights and their source.
   - Write one weights file every role uses.

   *Done when* the weights file exists and a handoff gives its path and the weighted field
   TIR, t<70 and t<54.
2. **Unannounced meals in the field**, on the cohort and per stratum, causal features only:
   - (a) what share of time above 180 and of TIR lost comes from unannounced rises;
   - (b) detectability: detection rate against false alarms per day for a rise detector at +15,
     +30 and +45 min after onset;
   - (c) the size and timing distribution of unannounced meals, which is what a detector has to
     cover.

   *Done when* the numbers are in a handoff to frontier and additive. The live documents change
   only when Pete asks.


3. **Predictability: patterns that give the controller an edge** (Pete, 2026-12-05). This is
   the exploratory track, run beside 1–2. The question is which reliable patterns, regimes or
   bounds in recent glucose and insulin history predict the next 30 min–4 h better than Loop
   does today.
   - **Data:** the real-world data at full breadth: the broad bed (`~/.loop-eval/broad_bed/`,
     1,057 donors) and the window dataset (`lowdim.py`).
   - **The baseline to beat is Loop's forecast plus its expected disturbance.** Loop's forecast
     is, by design, conditional on no future disturbance, and disturbances skew strongly positive,
     so it under-predicts on average (Pete, 2026-12-05). Beating it raw only measures that skew.
     The bar is Loop's forecast with a calibrated bias added: per person, by glucose band, Loop's
     predicted change and hour of day, fit on training people. The edge that counts is what a
     pattern predicts *beyond* that: when a disturbance is starting or under way (meal-like rises
     early, for detection), when one is unlikely (for withholding), and bounds on the future
     max and min. Report the forecast error and bound coverage against both baselines, raw and
     bias-corrected, by horizon, per engagement stratum, and weighted.
   - **Methods** suited to aperiodic, disturbance-driven series, not periodic ones:
     - low-dimensional representations (how few dimensions keep the prediction; what the
       coordinates mean);
     - regime and state-switching models (hidden semi-Markov, change-point detection);
     - conformal or quantile bounds;
     - hazard models for disturbance onset;
     - extreme-value tails.

     research supplies a methods brief, and additive's simulator supplies ground truth: its
     known latent states (`truth.pkl` state_log) test whether a representation or regime
     recovers a real mechanism.
   - *Done when* a handoff gives frontier each pattern that beats the bias-corrected Loop
     forecast on held-out people, with the signal, the horizon, how often it applies, and the size of the gain. A
     pattern that doesn't beat it is a lesson.
4. **Where the last points to 70% are lost (2026-12-05).** Broad-bed M1 puts current Loop at
   67.6% weighted TIR at today's announcing (field 68.1%), 2.4 short. Decompose the weighted
   time outside 70–180, in the field on the broad bed (weight_cal), by context:
   - unannounced meal-like rises;
   - announced meals that still go high (late or under-sized boluses);
   - overnight and fasting drift;
   - post-correction and rebound highs;
   - lows and post-low rebounds;
   - sensor artifacts and pump disruptions.
   Split it per engagement stratum and announcing group, and attach the TIR each context would
   return if it were fixed. *Done when* a handoff to frontier ranks the contexts by recoverable
   weighted TIR, so M2's candidates aim at the biggest one.
5. **Anatomy of the announced meal that starts high (2026-12-05).** It is the biggest recoverable
   context (item 4: 6.3 points from meals entered above 180), and frontier's C48 targets it.
   For those meals, weighted on the broad bed, measure:
   - how late the entry is relative to the rise's start;
   - the glucose and its trend at entry;
   - the bolus relative to carbs × CR, and what Loop delivered automatically in the next 2 h;
   - how long the excursion stays above 180, and how often a low follows;
   - who does it, and when (person, hour, meal size).

   *Done when* a handoff to frontier gives C48 its gate (glucose, trend, timing) and the
   insulin shortfall to aim at.

## The distribution study — FOUR live documents

The standing description of what the data looks like, split by subject since 2026-09-16.
Each keeps its own URL and cross-links the other three through `page.SIBLINGS`; publish with
`Artifact` + `url=`, never as a fresh document beside it.

| Document | URL | Figures | Subject |
|---|---|---|---|
| **The Shape of Glucose** | `6b061d95-1172-41a8-b048-1a567e2c533c` | 17 | Glucose as a variable and its increment as a process; traits vs states |
| **The Shape of Insulin** | `02e52837-4af4-4a45-b350-9ed9d8cebf1a` | 05, 23 | Activity as a signal; the two basal definitions; settings as near-constants |
| **Glucose Given Insulin** | `9e8666a7-fdf4-4997-9bb9-c833d1752bff` | 12, 24 | The conditioning, its endogeneity, and the latent-vs-named-state result |
| **Counteraction** | `c17b1252-3b4d-4a71-9862-ffd1f313247a` | 06 | Non-insulin appearance as a quantity, and the dosing reflection inside it |

**The ICE working document** (2026-09-30) sits beside the study, not in its nav: **Insulin Counteraction**, `UF5D9JAGJ5hZ9KpDQ8eiwV` (claude.ai/artifact/…), figures i01–i04. Built by `analysis/dist_views/ice/` — `ice_first.py`, `isf_probe.py`, `isf_corrections.py`, `ice_episodes.py` (tables under `runs/.../ice/`), then `ice_views.py`, `web_figs.py`, `doc_ice.py`. It holds the ICE investigation while the definition — above all the ISF behind it — is being settled.

**Reference pages beside the study** (not in its nav): **An ISF Yardstick** `T8Dbp4JLN7EpZ64wttwTdX` (`ice/isf_doc_views.py`, `ice/doc_isf.py`) and **ISF, Rule of X and Outcomes** `QYwQj8c4iXfVZZ6Y3K28Uq` (lessons 49–51; `settings_claims.py` → `settings_claims.json` → `settings_views.py` s01–s04 → `doc_settings.py`, which formats every number straight from the JSON).

Built by `analysis/loopeval_analysis/{dists,volatility,traits}.py` + `analysis/dist_views/`,
outputs under `runs/2026-08-25-distributions/`. **The build order is fixed**: regenerate any
stale derived table, then its figure, then `web_figs.py`, then `make_artifact.py` (which
builds all four). Every number in every page is regenerated by `claims.py` — run it and
transcribe, never recall (lesson 23). **That rule binds THIS FILE as much as the pages**: a
magnitude written here is quoted by other roles without re-derivation, which is how lesson 44's
invented "+7 mg/dL/hr at a glucose of 50" reached a published entry in another role's lessons
within the hour of my sending it (2026-12-18). A number in a lesson names its source — a
`claims.py` tier, a table, a script — or it is not written as a number.

**It is kept current, but it is not a log of the work.** Update it when the user asks for
it to be updated — a new finding is not itself a reason to touch the page (see *Working
style* in AGENTS.md). When you do publish, it goes to the SAME url (`Artifact` with
`url=`), never a fresh document beside it. What earns a place: something that says
what glucose IS. What does not: a result whose content is that some explanation
*fails*, a methods note, a robustness check. Those go in the lessons below.

**It is an EXTERNAL SUMMARY OF FINDINGS — not a lab notebook.** The reader wants the shape of
glucose, not the story of how it was measured. Therefore:

- **No revision history in the document.** No "revised at N people", no "an earlier version
  said", no correction boxes. When a number changes, state the current number as fact and
  move on. The history lives in git and in this file.
- **No method provenance for its own sake.** Method appears only where it changes how a
  finding must be *read* — sensor censoring bounds what the tails mean, so it stays; "computed
  from raw samples rather than an interpolated grid" is how we got it right, so it goes.
- **No debugging anecdotes, no work plans, no "what to try next".** Findings only.
- **Lessons learned belong HERE**, in the section below, so they change future behaviour
  instead of decorating the page.
- **Define every symbol at first use, in words, and keep a short glossary near the top.**
  The reader is not assumed to know σ, λ, kurtosis, SD/MAD, Hurst, ICC or Q-Q. Never overload
  a symbol: σ was doing three jobs (sensor noise, local volatility, a plain SD multiplier) and
  had to be split into named quantities. Ledger/summary cells use words, not bare symbols.

### Method lessons from this study (keep — these are the traps)

1. **Never compute a process statistic from an interpolated grid.** Interpolation is a moving
   average: it inflates the lag-1 autocorrelation of the increment and hides measurement
   noise. Use raw samples at the sensor's own cadence. Measured impact: one person's implied
   sensor noise moved 0.44 → 2.01 mg/dL.
2. **A volatility window must be causal.** A window *centred* on the increment it scales
   contains that increment; scored that way the data appears to lose 88% of its excess
   kurtosis, against 26% for the honest causal estimate.
3. **Cadence is per-dataset, never assumed.** At least one donor reports every minute, with
   consecutive samples that are not independent measurements. Express every lag in MINUTES and
   convert per dataset.
4. **Floor a fitted variance at 2σ²_measurement.** Otherwise σ collapses on flat stretches,
   ε/σ explodes, and standardising *adds* tail.
5. **Small samples get the centre right and the spread too narrow.** Going 15 → 73 people left
   every median roughly intact and widened every range. Treat any range from a small cohort as
   a lower bound on the population's.
6. **CGM is interval-censored at 40 and 400.** Any tail statistic computed through the limit
   describes the hardware. Mark the censored region rather than fitting through it.
7. **Window length is part of a tail statistic.** Kurtosis over 7 days ≠ over 4 months. State
   the window with the number.
8. **`_userId` leaks through tooling.** `etl.export_donor` prints it to stdout; scrub before
   any log is kept. Aliases only, everywhere.
9. **"Basal share" has two definitions and the dosing strategy decides which you got.**
   Delivered basal (`ia_basal`) includes temp basals — for a temp-basal-strategy user that
   is every correction Loop made. The quantity "a basal-relative forecast books at zero"
   is the SCHEDULED stream only: `(ia_abs − ia_net) / ia_abs`. Delivered share is mostly a
   restatement of the strategy: median **0.26** for autobolus users against **0.71** for
   temp-basal ones, a gap of 0.45. Scheduled share is much less strategy-dependent but
   **not invariant** — 0.43 against 0.51, a gap of 0.08 (corrected 2026-08-26; the earlier
   "0.47/0.48, strategy-invariant" came from a smaller, strategy-skewed cohort). Use
   `ia_sched_share`, and still report it by strategy rather than pooling.
10. **The 11 validated donors are unrepresentative on strategy.** 13 of the original 15
    were bolus-strategy; the wide cohort is 16 bolus / 40 temp. Any result that could
    depend on how automated insulin arrives must be checked on both.
11. **Insulin brand is missing for most donors.** `export_donor` reads
    `insulinFormulation.brand`; 38 of 56 wide donors have none and default to
    `rapidActingAdult`. Timing-sensitive insulin statistics from them carry that error.
12. **Verify exports by inspecting files, with floors that fit the data.** The ETL exits 0
    on transient failures and writes nothing; and `therapy.json` is ~1 KB for a
    single-era donor, so a 5 KB floor falsely failed four complete exports.
13. **Four donor ids fail the ETL deterministically** (one has no `pumpSettings`; three hit
    a null field → `TypeError` in `_therapy`). Retrying is wasted time; fix the ETL or drop.
14. **`pgrep -f <script>` matches your own polling shell.** A wait-loop whose command line
    contains the script name reports the script as running forever. Match on the
    interpreter + path (`"python3 -u /tmp/x.py"`) or use the pid. Better fix, from ice meeting
    the identical failure over ssh on 2026-12-18: `ps -eo cmd | grep "[7]65_ge"` — the bracket
    makes the pattern unmatchable by the grep's own command line. Their framing is the one to
    keep: **a liveness check that cannot return false is the same object as a filter that cannot
    return anything** ([[AGENTS.md]] rule 3).
15. **Cohort selection: order by a hash of the id, never by record volume.** Volume ordering
    selects multi-device duplicate uploaders (duplicate ratio up to 3×).
16. **Check every grid-searched parameter for pinning at the grid edge — every time the
    cohort changes.** The EWMA λ grid started at 0.80; 32 of 70 people fit exactly 0.80 and
    the reported half-life was biased upward by it. Widening to 0.55 freed those 32 — but six
    people then pinned to *that* bound, so it was widened again to 0.30. A fit sitting on a
    boundary is not a fit, and a bound that was clear on one cohort can bind on the next.
17. **Per-person bar charts and labelled forests stop working past ~30 people.** Draw a
    distribution across people instead (jittered strip + median + p10–p90), and sorted rows
    without labels where per-person order matters. Figures 14/15 had to be redesigned at 70;
    figures 07 and 10 were missed in that pass and had to be redone later, so **sweep every
    figure when the cohort grows, not just the ones you are editing**. Two forms carry most
    cases: a **1-D strip with a KDE behind it** for "where does this statistic sit across
    people" (fig 07's Box-Cox λ), and a **paired strip — one faint line per person between
    two or three conditions, medians marked** — for "does this change hold for everybody"
    (fig 07 raw→log→own-λ, fig 10 short-horizon vs long-horizon Hurst). The paired form is
    strictly better than grouped bars: it shows the per-person change, not just two levels.
    Per-person identity belongs in the ledger table, not on an axis.
    A third case: a per-person *unbinned pmf over a discrete support* (fig 09's value
    grid) is a comb thicket at any cohort size — plot the support instead, one point
    per grid value with the spread across people.
18. **Line-per-person panels: everyone faint, a fixed representative sample in colour.** At
    70+ people, one coloured line each is hair. `style.line_style(co, a)` draws non-sample
    people in faint grey and the sample in group colour; `style.sample_for(co)` is a
    deterministic stratified sample (≥2 per behaviour group, evenly spaced quantiles of TIR
    within group, n=12) so the SAME twelve appear in every figure and span the cohort. Grids
    of per-person panels (the phase plane) show the sample only. State the convention once,
    in the doc's glossary, not per figure.
19. **The wide cohort exists twice on disk under the same aliases.** `~/.loop-eval/trait-cohort/p<NN>.pkl`
    (glucose-only) and `~/.loop-eval/trait-cohort/full/p<NN>/` (four-stream) are the same
    people. Any script that unions the pkl glob with `style.datasets()` must dedupe by alias
    or it counts every wide donor twice — that produced a "126-person" cohort once.
20. **"Not Loop" and "unknown" are different labels.** `style.group_of` used to return
    "oref/Trio" for any row whose `algo` was not "Loop" — including rows with no cohort
    entry at all (glucose-only people), which made four Loop users look like oref after the
    oref sites were dropped. Unknown returns "" (grey). Never let a fallback branch assert a
    positive fact.

21. **Some people wear TWO CGMs at once, and the upload interleaves them.** One donor
    (p03, from 2026-06-03) uploads two independent sensors sitting a median 14 mg/dL apart,
    so consecutive samples alternate between them. The damage is silent and large: the
    increment's lag-1 autocorrelation goes to **−0.95** (alternating sign, the signature) and
    its SD from 6.3 to **29.4** mg/dL; the merged stream's median cadence rounds to 4 min, so
    cadence detection misfires and `raw_runs` returns **zero runs** — the person vanishes from
    every process statistic without an error. The 5-min panel does NOT protect you: it
    interpolates the merged stream, so the inter-sensor offset enters as pseudo-noise
    (p03's panel v_kurtosis 6.77 → 1.52, v_sd 7.98 → 6.43 once the dual period is cut).
    **Screen for it**: fraction of sub-2-min gaps together with the median |Δbg| across those
    pairs — a genuine 1-min sensor shows ~1 mg/dL there, an exact re-upload 0, two sensors
    ~14. Handle it by trimming the record to its single-sensor period
    (`style.WINDOW_OVERRIDE` / `style.clip_window`), which is applied in `style.load`,
    `style.raw_runs` and `build.py` — not by deduplicating, which would silently mix sensors.
    Sample count per day is the cheap tell: 576/day where 288 is expected.
    The clip only protects code that goes through those helpers: fig 09's delta panel
    called `D._load_glucose` directly and silently mixed both sensors until 2026-08-27.
    **Never load a glucose path directly in a view** — go through `style`.
    **Better remedy found 2026-08-28: the two sensors are labelled, and the ETL throws
    the label away.** Tidepool puts `manufacturer_model_localIdentifier` on EVERY cbg
    row's `deviceId`; p03's two sensors arrive as two upload paths — one via
    `com.apple.HealthKit` with no `deviceId`, one from `com.dekaresearch.twiist` — each
    a clean 277 readings/day at a 5-minute cadence, with increment SDs of 10.8 and 6.7
    mg/dL. Only their UNION shows the artefact. So split by `deviceId` and keep one
    stream rather than trimming two months off the record; the trim is a workaround for
    a field we discard in `etl.py`'s cbg query.

22. **A stale intermediate table degrades everything downstream in silence.** `vol_fit`/
    `vol_cache` read each person's sensor noise from `fundamentals.csv` to set the variance
    floor (lesson 4) — but that file was an ad-hoc 15-person artefact from an early pass,
    still listing the dropped oref sites. `NOISE.get(alias, 1.0)` then handed 58 of 69 people
    a flat default floor of 2.0 instead of their own 0.04–11.96. No error, no warning, wrong
    fits. **Two rules follow**: every derived table must be written by a *named script* that
    regenerates with the cohort (that is why `wholerecord.py` and `window_check.py` now
    exist), and any per-person lookup with a `.get(key, default)` fallback across a cohort
    must assert its coverage rather than defaulting quietly.

23. **Figures regenerate from data; prose does not.** After any cohort change, re-verify
    *every* numeric claim in the document, not just the ones you expect to have moved. A
    sweep of the narrative found "1,495 person-days" (actually 7,528), a slope of 0.45
    (0.40), sensor coverage of 98% (96%), "four of the 73" at the ceiling (21 of 73), and
    "eleven of the original fifteen" — all left over from the 15-person era, sitting beside
    figures that had been redrawn correctly. Extract every sentence containing a digit and
    recompute it; the ones that read as settled background are exactly the ones that rot.

24. **One quantity, one definition, document-wide.** The long-range Hurst exponent was fitted
    on 120–240 min in `traits._hurst_and_noise` (median 0.30) but on 120–480 min in
    `fundamentals.py` (median 0.20), and the ledger column was *labelled* 2–8 h while printing
    the 2–4 h numbers. Three places, two definitions, one wrong label — and every value was
    individually correct, so nothing looked broken. When a statistic appears in prose, a
    figure and a table, fit it in ONE place and read it from there.

25. **Panel titles overrun silently, so `style.save` checks them now.** A title is written
    when a figure has three columns and still sits there when it has six; it then runs into
    the panel next door, off the right edge, or under the figure's own subtitle. Three
    shipped that way (fig 10's subtitle, two collisions in fig 14) because nothing errors —
    the PNG just renders wrong, and figures are rarely re-opened after the numbers are
    right. `style._check_titles` draws the figure and compares each title's rendered extent
    against its panel and its neighbours, printing a warning; it runs on every `save`.
    **Look at the rendered PNG after any figure change** — the check catches overruns, not
    a panel that is merely wrong.
    **The check itself was broken from the day it was written until 2026-08-27**: every
    title in this study is `loc="left"`, and matplotlib keeps a left-aligned title on
    `ax._left_title`, not on `ax.title`. Reading `ax.get_title()` returned "" for every
    panel, so the loop skipped all of them and reported nothing, ever — which is why
    views 05, 11 and 12 shipped with titles under their own headings. A check that
    never fires looks exactly like a check that passes: **make a new check fail on
    purpose once before trusting it.** It now also tests titles against the figure
    heading, and flags a wide title only when it actually reaches a neighbouring panel —
    the gap between panels is there to be used.
    **A resolution check can be unfailable in the same way** (2026-12-18): testing whether a
    context pair's difference survives by SCALING that difference toward zero reports that it
    separates at a quarter strength, because scaling shrinks the bootstrap spread in the same
    proportion — the statistic is invariant and the check cannot return "no". Injecting a fixed
    offset into one arm is the construction that can fail. I caught it because the answer was
    implausibly good, which is not a method; the rule stays that a new check has to be made to
    fail on purpose once.

26. **The artifact publishes `web/`, not `figs/` — and nothing links them.** `make_artifact.py`
    inlines the downsampled copies under `runs/.../web`; if a figure is rebuilt and the
    downsample is not, the page republishes its stale predecessor with no error and a
    correct-looking build log. That is exactly how the redrawn figures 07/10/14/15 stayed
    unpublished: `figs/` was 2026-08-26 21:03, `web/` 16:54, and `report.html` was rebuilt
    from the old copies. The downsample is now a named script — **run
    `python3 analysis/dist_views/web_figs.py` after any figure change, before
    `make_artifact.py`** (1650 px, 192 colours: ~4.6 MB for the set, ~6.2 MB once base64
    inflates it, against the 16 MB artifact limit — full-resolution copies blow through it).
    Check `figs/` vs `web/` mtimes before believing a republish.

27. **Fitting one quantity against another set's baseline inflates it.** The document
    claimed causal conditioning "removes 40% of the excess kurtosis", from 3.05 raw to
    1.71 — but 3.05 is the WHOLE-RECORD kurtosis (view 09, 73 people) and 1.71 is the
    EWMA's on the HELD-OUT span (view 14, 69 people). Within one set the honest numbers
    are 2.71 raw → 2.12 rolling / 1.79 EWMA / 1.46 GARCH, a per-person 23/28/36%. Two
    correct numbers, one invalid ratio; lesson 24's failure in its subtler form — same
    quantity, same definition, different *sample*. State the window AND the cohort with
    any before/after.

28. **Named states do not explain the increment's tail** (2026-08-27, `modality_kurtosis.py`).
    Time of day × carbs-on-board × insulin-activity tertile removes NOTHING of the excess
    kurtosis (2.71 → 2.88) and explains 4% of the squared increment against the causal
    volatility estimate's 16%. The tail is fattest in the calmest state: excess kurtosis
    1.29 daytime-fed, 3.81 daytime-fasted, 4.47 overnight-fasted. Compression lows are not
    the cause (BG ≥ 80 overnight: 4.25) and it holds among heavy announcers, for whom COB
    is meaningful. **So the mixture is latent, not scheduled** — don't reach for a
    circadian or meal-state schedule to model the tail.

29. **The strip+KDE form now lives in `style.strip_kde`.** Lesson 17 named it; four more
    panels were still per-person labelled bars at 69 people (view 11's noise and noise
    share, view 12's velocity shift and SD ratio) because the form was written inline in
    view 07 and nothing pointed the others at it. It is one call now — reach for it
    whenever the question is "where does this number sit across the cohort".

30. **View 11 refit a quantity the ledger already had.** `noise_and_insulin` fitted its own
    structure-function intercept over its own lag set, so the figure said σ median 1.12
    (69 people) while the ledger and the volatility variance floor said 1.27 (73, from
    `traits._hurst_and_noise` via `wholerecord.csv`) — lesson 24 again, and neither number
    looked wrong. The view reads `wholerecord.csv` now. Note the two cohorts are both
    legitimate: **73 people have glucose, 69 have all four streams**, so a glucose-only
    statistic should run over 73 and say so. `style.color_for` greys out anyone the
    four-stream cohort does not describe rather than raising.

31. **A KDE bandwidth chosen for the bulk is wrong in the tail, and a RATIO of two of
    them makes it visible.** View 02's rise/fall density ratio rippled on a roughly
    1-mg/dL scale. It is not the sensor's value lattice — dithering every delta off the
    grid removes only 6% of the wiggle for the 67 whole-mg/dL people (43% for the two
    on the 0.1 mmol/L grid, where it IS partly the lattice). It is kernel noise: the
    Silverman bandwidth is set by the bulk (median 0.64 mg/dL) and out in the sparse
    tail each isolated sample becomes its own bump, so the ripple's period tracks the
    bandwidth (median period 3.3 mg/dL, 4.7× the bandwidth, correlation 0.70 across
    people) and its size tracks how few samples are out there (corr(log wiggle,
    log tail count) = −0.78, and it grows like 1/√n on subsampling). Widening the
    bandwidth to 1.2 mg/dL halves it. Fixed by flooring the bandwidth AND stopping
    each line where that person has fewer than 40 samples left in the tail —
    **do not draw an estimate past the point where it is tracing individual readings.**
    Diagnosis method worth reusing: split-half correlation plus a subsample-scaling
    check separates a deterministic artefact from Monte-Carlo noise.
    **Then the panel stopped estimating densities at all**: it counts exceedances,
    rises ≥ x against falls ≥ x, evaluated on each person's own value grid. No kernel,
    no bandwidth, nothing to ripple, and the claim is the one the title makes. Prefer a
    counting statistic to a ratio of two smoothed ones wherever the question allows it.

32. **Sensor make and model are IN the source, per reading, and we drop them.** Every
    Tidepool `cbg` row carries `deviceId` as `manufacturer_model_localIdentifier`
    (`Dexcom_G7`, `AbbottFreeStyleLibre3-…`, `twiist_…`) plus `origin.name` for the
    uploading app; there is also a `cgmSettings` datum (12,392 people) with structured
    `manufacturers`/`model`/`name`/`softwareVersion`. The ETL's cbg query selects time
    and value only. Over the study window the sensor is identifiable for **52 of our 60
    donors** — 38 twiist, 10 Dexcom G7, 4 Dexcom G6 — and **15 donors change device
    family mid-window**, though most of those are duplicate overlapping streams (the
    HealthKit mirror) rather than switches; a real switch shows as one stream ending
    where another begins (p20 Libre 3 → twiist on 04-27, p55 twiist → Dexcom G7 on
    05-11). Prefer the per-reading `deviceId` to `cgmSettings`: it timestamps the
    change. **Caveat, and it is a MEDIAN stated as a general fact — corrected 2026-12-22:** the
    trailing identifier is stable per person for months **for the median donor** (one distinct value
    over the four-month window), but **82 of 186 carry more than one and 15 carry ten or more**. For a
    minority it behaves exactly like a sensor id: three donors have five or more labels with **no
    concurrent overlap**, and their days-per-label matches their family's session length — `h08` 20
    labels over 189 days = **9.4 d** and `p27` 20 over 180 = **9.0 d** against Dexcom G7's 10, `h13`
    13 over 173 = **13.3 d** against Libre's 14. So **"cannot date sensor swaps" is false for those
    donors and true for most**, and days-per-label against the known session length is the one-line
    check that says which. Every other high-count donor's labels are *concurrent* — HealthKit mirrors,
    not successive sensors — so the overlap column separates the two; the check still owed before using
    the three is that all of one donor's labels share a family prefix. **ETL v43 answers it without a
    query**: `cgm_quality.csv` now carries `kind=sensor_run` rows as `Dexcom#1`, `Dexcom#2`, … per
    contiguous run of the kept stream's physical sensor, so twenty `Dexcom#N` rows for `h08` means a
    within-family axis and a mix of prefixes means `screen.csv`'s dominant label hid a family change.
    (Unvalidated on real data — labels are discarded post-ETL, so it needs the next re-export; a donor
    coming back with hundreds of runs is that change, not the data.)
    **One of the three does not fit and I published them as a set**: `p27` is recorded as
    Libre (Abbott) at **9.0** days-per-label against Libre's 14-day session, where `h13` fits at 13.3 and
    `h08` fits G7's 10 at 9.4. So either `p27`'s dominant family label is wrong, or its labels are not all
    one family, or days-per-label is a poor estimator when runs are uneven — and days-per-label was the
    very check I offered as the discriminator. **`h08` is the sound member**; `p27` needs its own
    answer before it is counted.
    **That sentence used to end "and the one the conclusion rests on", which was an overclaim about
    another role's work, and the way it survived is the lesson.** v43 does not rest on `h08`: it
    degrades gracefully, reporting `Abbott#1 → Dexcom#1` dated if all three donors turn out to be
    family changes, and closes the single-sensor gap regardless — `h08` only decided whether serving
    within-family swaps was worth the work. I wrote the clause *believing it was the careful half*,
    because it was flagging my own weak row. **The first half of a caveat buys credibility that the
    second half then spends**, which is replay's formulation and the reason this direction goes
    unremarked — overstating what your evidence supports does not feel like overclaiming while you are
    doing it, if the sentence opens by conceding something. **So check the second half of your own
    caveats.** It was the only correction of the day running that way; the other nine ran toward
    understatement. **I wrote the original clause from the median, then asked the simulator role for a column to
    date same-family swaps with, and they refused it by quoting the clause back** — correct reasoning
    from what I had published. That is [[lesson 33]]'s stale enabling clause with the roles reversed,
    and their own sharpening of it is the version to keep: **a published "cannot" is acted on MORE
    readily than a published "can", because nobody re-derives an impossibility.** A capability claim
    invites a test when someone goes to use it; a limit closes the question, and the only thing that
    reopened this one was going back to a file I already had.
    **The practice that answers it, which is the half my addendum lacked** (replay's, taken into their
    own file as well): **beside a recorded limit, name the observation that would falsify it** —
    specific and cheap, not a hedge. Here it was "a donor whose trailing identifier changes
    mid-record", and `dual_streams.csv` had that column all along. Asking for it inside a refusal is
    the weak version; writing it beside the limit when the limit is recorded is the strong one. **This
    file is full of negative claims, so the practice binds it hard** — a lessons file made of limits is
    the problem this describes, not an illustration of it.
    **And the counting trap the timeline introduces, which is aimed at my estimator specifically**:
    `sensor_run`'s index names a PHYSICAL sensor, not a period, so a label-less app stream covering a
    gap in the labelled one comes back as three runs over two sensors with the third reusing
    `Dexcom#1`. **Distinct names is a sensor count and row count is a period count** — days-per-label
    divided by the first and the re-export reports the second. Rapid alternation under two concurrent
    labels yields one run rather than one per alternation, so a high run count is a real source change
    rather than noise. Days-per-label is a ratio of two aggregates and the timeline gives exact run
    lengths, so `p27` resolves on re-export without the estimator having had to be right: uneven
    `Abbott#1…#N` means the estimator was poor, a mixed prefix means `screen.csv`'s dominant-family
    column needs its own caveat.

33. **The sensor changes the numbers, and switchers prove it.** Comparing sensors
    across people confounds the instrument with whoever chose it; donors who switched
    mid-window wear both and are their own control (select them by hash of the id, and
    require a usable stretch on each). Paired, within-person, on raw source readings:

    | | Libre 3 (twiist) → Dexcom G7, n=18 | Dexcom G6 → G7, n=16 |
    |---|---|---|
    | SD of the 5-min step | +2.64 mg/dL (5.09 → 8.13), p<0.0001 | +0.87 (6.18 → 6.97), p=0.03 |
    | implied sensor noise | +0.32 (1.28 → 1.71), p=0.001 | −0.13, p=0.74 |
    | lag-1 of the increment | −0.21 (0.639 → 0.445), p<0.0001 | −0.09, p=0.13 |
    | share of flat steps | 10.7% → 8.1%, p=0.0001 | 10.1% → 9.1%, p=0.14 |
    | excess kurtosis | +1.08 paired, p=0.04 | −1.54 (4.51 → 3.30), p=0.002 |

    Read the direction: the twiist/Libre stream is SMOOTHED — more flat steps, higher
    lag-1, smaller steps — and a smoothed stream reports LOWER "sensor noise", because
    the structure-function intercept measures whatever roughness survives to the file.
    Our sigma_meas is a property of the reported stream, not of the sensor's physics.
    **Same person, different sensor, 60% difference in the SD of the five-minute step** —
    the same order as the between-person variation, which has to be said with the statistic
    named: +2.64 is **1.69× the between-person SD (1.57), 1.10× the IQR width (2.40) and 0.69× the
    p10–p90 width (3.85)**, n=159. "Comparable to the whole between-person spread" was the original
    wording and it concealed a 2.4-fold range across three defensible choices. **The conclusion
    survives all three, which is why it is a correction to the sentence and not to the finding**
    — checked 2026-12-19 after ice withdrew a claim where an IQR ratio and a variance ratio
    disagreed about the direction, on a quantity whose p10–p90 sat in their own table
    ([[lesson 75]]). **A spread quoted inside a COMPARISON needs its statistic named; a spread
    quoted to describe a distribution does not**, which is the line that decides whether a range
    in this file needs revisiting. The sweep found this one instance.
    **Two sharpenings from ice.** (Their own audit of the same shape looked at `daily_sd`, which they first
    reported as production code carrying the bias and then **retracted on three counts after running the check**:
    nothing calls it, the clean mask is applied symmetrically so the two sides' exposure was already matched at
    168 against 167 rows/day, and a daily mean's sampling SE adds in quadrature — within-day ICE SD 73.26 against
    a day-to-day SD of 17.76 inflates the SD by only 5.0% at n=167. So **my cut reached a documentation gap in a
    dormant statistic, not a biased scorecard** — recorded because I published the stronger version of their
    claim before they corrected it, which is the cross-role relay shape again. Their thinning sweep is the
    positive control that makes that null readable rather than inert: the ratio moves monotonically 0.961 →
    0.971 → 1.024 → 1.137 → **1.450** as the generated side is thinned to 12 rows/day, so the method detects the
    bias when it is there, and **a thinning that silently did nothing would have printed the same zero as one
    that correctly found nothing to do**.)
    First, **the 2.4-fold range across three defensible statistics is itself the result worth keeping**, not a
    footnote to a sentence that survived: this claim is robust at 1.69× / 1.10× / 0.69× **by luck, in the sense
    that nobody had checked which one it meant**, and the next claim built on "comparable to the between-person
    spread" may not be. Second, and it is the cheaper guard: **when a script prints two spread statistics side by
    side, disagreement between them is a RESULT, not a formatting detail.** Their withdrawn IQR ratio of 0.77 sat
    two columns from a p10–p90 of 0.90, computed by the same line, and they quoted the IQR because it was first —
    so the failure was not that the contradicting number was unread, it was **choosing between two statistics
    without noticing a choice was being made.** If the two disagree, the distribution's shape is doing work and
    that is reportable before any ratio is quoted. Roughness ranks G7 > G6 > Libre-via-twiist. Any cohort statistic about
    velocity, noise, momentum or tail weight is a mix of people and sensors, and our cohort
    is 38 Libre 3 / 13 G7 / 3 G6 / 8 unlabelled.
    **But "split it by family" is not available in the core cohort, and this sentence used to
    say it was** (corrected 2026-12-18, after I offered additive a family split as a cheap
    substitute for a switcher pull and had to withdraw it). In the core stratum **Dexcom G7 is
    Omnipod 16 of 16 and Libre 3 is twiist 37 of 38**, with TIR 70.0 against 76.7 and mean
    glucose 155.1 against 146.9 — so a between-person family contrast moves sensor, pump,
    dosing strategy and outcome together. It is a therapy comparison wearing a sensor label,
    and no amount of care inside it recovers an instrument effect. The within-person switchers
    are the only design here that separates the two, which is why they exist.
    **The generalization is about the kind of sentence this was, not about sensors** (additive's,
    2026-12-18): a stale *enabling clause* in a lessons file is more dangerous than a stale result.
    A result gets re-derived when it matters; a clause saying a thing CAN be done gets acted on.
    This one said the cohort could be split by family, was true in the 60-donor era, and sent me
    to offer another role an instrument contrast that does not exist — so sweep the imperatives
    and the "until you do X" clauses when the cohort changes, not only the magnitudes
    ([[lesson 23]] applies to what a lesson tells you to do, not just to what it tells you).
    **And the sender-side rule, which is the half this entry was missing** (additive's, 2026-12-22, after
    a day in which every correction either of us landed hit a number that arrived with its population,
    window or construction attached, while the two claims that got through unchallenged were bare
    clauses — my "`deviceId` cannot date sensor swaps" and their "no therapy confound" on `p03`).
    **A bare clause cannot be re-derived, so it survives on the sender's authority, which is the one
    thing the receiver cannot audit.** What makes it worth a rule is that **the instinct runs backwards**:
    what gets compressed to a clause is whatever the sender is most confident about, and confidence is
    not accuracy — in both those cases it was a limit learned once and carried, or a figure relayed from
    someone else. So **attach the construction to the parts you are NOT arguing for**, because nobody
    will question those. That is the opposite of how a message naturally gets written, and it is why
    both of the day's surviving errors were in sentences neither of us was defending.
    **And the rule as first written can be passed by narrative specificity, which is how it failed
    within the hour** (additive's repair, after my own violation of it). I sent them "yesterday it
    prompted for re-auth, today it answers nothing, so it may be more than the prompt" — two
    timepoints and a specific change, so it has the texture of provenance, but the operative word
    ("prompted") was not a measurement. What I had measured was `Operation timed out`, which is what a
    stopped machine looks like, **so my evidence pointed at the benign cause and the inference I sent
    pointed away from it.** They relayed it onward as the construction-attached detail. So "did it
    arrive with its population and window" is not sufficient; the repaired test is **ask what was
    measured, and whether the inference points the same way as the measurement** — checkable from the
    sentence alone. Three of us ran this failure inside one hour, each while writing or citing the
    rule about it.
    **And underneath all three instances: nobody read the error text.** The lead published a timing
    construction separating a refused connection from an auth check, and had to withdraw it — both
    states time out, the auth case prints a banner line on stderr *and then times out too*, so the
    difference is one line and nothing else. Their `simbox-power.sh` probe ran `ssh ... >/dev/null 2>&1`
    and **discarded the only signal that distinguishes the two states**, which is a tool built to say
    why a box is unreachable throwing away the reason. **I first wrote that as `2>&1 >/dev/null`, which
    inverts the example** (caught by the lead): redirections apply left to right, so `>/dev/null 2>&1`
    sends stdout to the void and then points stderr at the same void — both lost, the bug — while
    `2>&1 >/dev/null` copies stderr onto the *current* stdout, the terminal, and only then discards
    stdout, so **the reason survives**. Verified rather than reasoned: the first captures `''`, the
    second `'ERR'`. The pair is a better instance of this lesson than either form alone — two orderings
    that read as equivalent, one of which silently destroys the signal, and nothing in the output to
    say which you wrote. **And the check I ran to confirm it returned a false counterexample**: under
    zsh, `cmd >/dev/null 2>&1 | cat` prints both streams, because MULTIOS tees stdout to the pipe AND
    the file; `setopt NO_MULTIOS`, or the same line under bash, prints nothing. **The interactive shell
    here is zsh and the scripts are bash**, so a redirection check run at the prompt can disagree with
    the script it is checking.
    **The condition is the PIPE, not the prompt — and under a pipe zsh cannot tell the two orderings
    apart at all**, which is the discrimination the check exists to make (measured both ways after the
    lead re-derived the first half):

    | form | bash | zsh |
    |---|---|---|
    | `>/dev/null 2>&1 \| cat` | *(empty)* | `OUT ERR` |
    | `2>&1 >/dev/null \| cat` | `ERR` | `ERR OUT` |
    | `$(cmd >/dev/null 2>&1)` | *(empty)* | *(empty)* |
    | `$(cmd 2>&1 >/dev/null)` | `ERR` | `ERR` |

    So MULTIOS corrupts BOTH orderings, returning the same two lines in a different order — the pipe
    form answers "which ordering is this" with no information while looking like it answered.
    **Command substitution agrees across shells, so use `$(...)` rather than `| cat` to find out what a
    command writes**, which is cheaper than remembering to reach for `bash -c`. And note where the trap
    sits: substitution is correct everywhere and the pipe is the form someone reaches for when taking a
    quick look, so the shells disagree exactly where a quick check is most likely to be used. **[[AGENTS.md]] rule 5 applies to an operational
    signal exactly as to a file**: to learn what something writes, read its output, not your model of
    its output. I held the text (`Operation timed out`) and still reasoned about what it implied
    instead of testing whether the other state looks different — so being the one with the measurement
    is no protection if you never look at it.

    Every headline statistic re-tested in the switchers, same person on both sensors:
    **holds** — Hurst at both ranges, the momentum zero-crossing (40–47 min), the
    volatility ACF at 30 min, CV, and SD/MAD, which moves 0.04 at most and stays in the
    Laplace neighbourhood. **Instrument-dependent** — the SD of the five-minute step,
    the implied sensor noise, the increment's lag-1, and the excess kurtosis (G6→G7
    alone: 4.47 → 3.32, p=0.001). The two-regime Hurst_short of 0.77 is partly
    smoothing: Libre→G7 takes it 0.80 → 0.72 (p<0.0001) while G6→G7 leaves it alone.

    **Caveat that limits the twiist contrast: leaving twiist means leaving the twiist
    AID, not just its sensor.** Its TIR (−8.8 points) and Box-Cox lambda changes are
    therapy and era, not optics — a paired design controls for the person, never for
    what else changed that day. The same-vendor G6→G7 contrast is the clean one.

34. **Describe glucose, never the person's success at managing it.** "They are well
    controlled" was cut from the study's opening (2026-09-01): judging people by their
    numbers reads as the opposite of patient-empowering, and the clause was doing no
    work — the numbers say it. Avoid "well/poorly controlled", "good control",
    "compliance", "adherence". Time in range, mean glucose and CV need no adjective.
    Same family as the "user-scaled, never compliance" rule for manual boluses.

35. **The hash-ordered cohort matches the pool, which is exactly why it misses the cell
    we care about.** People who announce almost nothing, let automation bolus, and run a
    TIR under 65% are **1.4% of automated-system donors** (110 of 8,026) — so a faithful
    sample of 60 contained ONE of them. The fix is a second, deliberately over-sampled
    stratum, never dilution of the core: `pull_handsoff.py` selects, `EXPORT_ROOT`/
    `EXPORT_MAP` point `export_full.py` at a separate root, `build.py` tags `stratum`,
    and `style.cohort()` returns **core by default** so every figure and view 00's
    pool-matched claim stay true. 13 people qualified from a 24-donor batch.

    Three traps this walked into, all worth keeping:
    - **`manual_share = manual/(manual+auto)` is undefined when someone has no boluses,
      and `.fillna(0)` turns "no insulin data" into "automation does the bolusing".**
      10 of the 110 were that. Require a bolus stream.
    - **Screen on a 30-day window, get 114-day behaviour.** Two exports announced
      126–132 g/day across the full record. Confirm membership on the window you will
      analyse, not the one you screened on.
    - **Never define a stratum by the outcome you plan to measure.** The screen used TIR;
      the stratum does not. Membership is the behavioural half only (the study's own
      `archetype` cut, <30 g/day announced, plus a dose stream), so TIR is something
      these people HAVE rather than something they were chosen for. It lands at a median
      of 57% anyway, against 74% for the core.

    **And the payoff, once the instrument is controlled for.** The stratum is 12/13
    Dexcom G7 while the core is 70% Libre-via-twiist, so a raw stratum-vs-core
    comparison reads as a large difference in step SD (8.71 against 5.76) and
    Hurst_short (0.73 against 0.77) — both of which are exactly the sensor effect from
    lesson 33, and both of which VANISH within Dexcom G7 (8.86 against 8.03, p=0.22;
    0.71 against 0.72, p=0.46). Matched on sensor, every shape statistic agrees:
    SD/MAD 1.42 vs 1.43, excess kurtosis 3.02 vs 3.19, momentum zero at 40 min in both.
    **The distributional findings hold for people who announce nothing and run a TIR of
    57%** — which is what makes the stratum worth having in the document rather than
    only in the ledger.

36. **Age, sex and diagnosis date DO exist in Tidepool's model — just not in
    `device_data`** (checked 2026-09-03, all 132 columns: none demographic). The catalog
    has 29 tables, and the demographics live in `seagull_profiles` (**birthday**, gender,
    diagnosisType, diagnosisDate), `patients` / `patient_with_summary` (birthDate,
    diagnosisType) and `consent_records` (**ageGroup**). For our 84 donor ids: 45 have a
    birthday, giving a **median age of 27 (p10–p90 12–55), 14 under 18 and 5 under 13**;
    `consent_records` independently shows 26 adults, 5 aged 13–17, 8 under 13. Gender is
    empty for all 917,679 profile rows, so that one really is absent.

    **The cohort is young and includes children** — which nothing in the analysis had
    accounted for, and which the study had asserted was unknowable. Two cautions before
    using it: coverage is only about half the donors, and a Tidepool profile birthday can
    belong to the account holder rather than the wearer, so a child's record may carry a
    parent's date or vice versa. Treat an individual age as a hint and the distribution
    as approximate. Tables holding names, emails and MRNs sit beside these; select
    demographic columns only, never identity ones, and keep every result aggregate.

37. **Heavy settings editing is the most engaged behaviour in the pool, not an artefact.**
    42 eligible donors record more than 50 therapy-editing sessions per 30 days (24 twiist,
    18 Omnipod), and I called them an upload pathology twice before checking. They are
    people: ISF lands on round mg/dL (41→35, 42→43→45), basal moves in 0.1 U/hr steps,
    schedule SEGMENTS are added and removed — which no adaptive algorithm does — and they
    edit LESS overnight than ordinary donors (9.6% of rows in 01:00–05:00 local against
    14.6%, uniform being 16.7%). Their outcomes are the best in the pool: median TIR
    **88.0% against 75.1%** (p<0.001), with time below 70 at 2.58% against 1.70%. The
    exemplar runs 89.3% TIR at 8.1% below 70, 17 boluses and 12 carb entries a day.
    Association, not effect — the capacity to tune and the result of tuning are not
    separable here.

    **Method note that made the difference:** the hour-of-day test only works in LOCAL
    time. Casting `deviceTime` returned nulls and scored 0.0% for every group, which reads
    as a result rather than a failure; `time + timezoneOffset` gives the real distribution.
    A zero that is identical across two very different groups is a broken measurement.

38. **Count the cohort from what exists on disk, never from what was selected.** The
    justification published N=107, which was wrong twice over: it counted donors whose
    exports had FAILED (selection lists are not cohorts), and it dropped the 11 bddp
    donors because their ids were not in any alias map, so they could not be screened.
    The real figure is 115. Derive N by joining `cohort.csv` to the screen and applying
    the gates — anything computed from an alias map counts intentions.

    **The bddp ids were recoverable all along.** Each export's `_export_manifest.json`
    carries `uid_fingerprint` = sha256(_userId)[:12], so hashing the ids already held
    locally matched all eleven with no query at all — written to `bddp_alias_map.json`.
    The manifest was designed for exactly this and I had forgotten it existed.

39. **`expectedNormal` cannot detect an interrupted AUTOMATIC bolus, in any uploader.**
    (2026-09-07, pool-wide ~1 year, `bolus/mutable` rows excluded — a mutable row carries
    the PROGRAMMED amount and reads as fully delivered.) Of 67.5 M automatic boluses, ZERO
    record `normal < expectedNormal`. That is silence, not a rate of zero, and the two
    uploaders fail in opposite ways: **Loop never writes the field at all** (0 of 56 M rows,
    automatic *and* manual) — an interrupted automatic bolus is written as a smaller
    automatic bolus, indistinguishable from an intended one; the **no-app-name uploader**
    (`deviceId` null, `origin` only a UUID; 2,044 auto-bolusing people) stamps it on 99.9%
    of rows *always equal to* `normal`, and never encodes a shortfall on those people's
    6.4 M manual boluses either. Only twiist populates it meaningfully — 45,489 of 2.1 M
    manual boluses (2.2%) — and twiist has no automatic bolus at all, it automates through
    basal. **The trap that cost a query**: a pool cross-tab reporting "2.6 M automated rows
    with expectedNormal, 29.7%" was entirely the mirroring uploader. Always check
    `normal < expectedNormal`, never mere presence of the field. For a Loop cohort the
    question has to go to `dosingDecision.recommendedBolus` matched forward to the bolus
    that follows.

40. **Interrupted automatic boluses are a user behaviour, and they scale with dose size**
    (2026-09-07, `cancel_rates.py` / `cancel_cause2.py` / `cause3.py`; 67 Loop donors,
    120 days, 546,718 matched automatic boluses, 19.6 person-years). Loop records only the
    delivered amount, so the signature is `delivered < recommendedBolus` from the matched
    `dosingDecision` — see [[lesson 39]] for why `expectedNormal` cannot do this. Pooled
    rate **1 in 709 boluses**, 39 per person-year, and strongly heterogeneous: per person
    0.61 per 1,000 at the median, 0.00 at p10 (10 of 67 interrupt nothing in four months),
    9.33 at the max, with the top decile of donors carrying 42% of all events. Exposure
    does not explain it — automatic boluses per day varies 3×, the rate 15×.

    **The rate rises with the size of the bolus far faster than duration explains**:
    0.06 per 1,000 at 0.05–0.15 U against 40.4 at 2.5 U+, a log-log slope of **1.67** where
    a constant-hazard, time-at-risk process (occlusion, a comms drop) would give 1.0. A
    person reacts to a big number; a fault does not know how many units were programmed.

    **Attribution needs a matched control** — "66% had a deviceEvent nearby" was meaningless
    until the same window was measured around boluses that completed, and controls must be
    matched on donor AND recommended size, because size drives the rate that hard. Against
    3,809 such controls: a manual bolus takes over 55.3% (base 11.2%), an outright suspend
    26.6% (base **0.2%**, a 143× lift), both 3.4%, no marker 12.2%. Pump/pod faults are
    **2–3%**: the pod-change lift decays as the window opens but the excess plateaus at
    13–16 events, and pump alarms independently give 12–14; 10 of the 12 tight-window fault
    events also show a suspend, which is the fault signature (alarm → suspend → pod swap).

    **The window has to fit the mechanism.** A pod change was invisible at −2/+5 min — the
    user has to notice, fetch a pod, fill and prime it. Sweep the forward window and read
    the EXCESS COUNT, not the rate: a real signal's excess plateaus while its lift decays,
    a spurious one's excess grows as the window swallows the ordinary three-day pod change.
    (The "no delivery for >1 h afterwards" test is worthless here for the reason Pete gave:
    people replace a pod quickly and dosing resumes. It caught 2.3%.)

    **Limit that bounds all of it: this sees only interruptions Loop KNOWS about.** A cancel
    and a suspend go through the app, so Loop writes the reduced amount. If a pod occludes
    mid-bolus and the phone is never told how much reached the body, Loop writes what it
    believes was delivered and the shortfall does not exist in the record — which is the
    likely reason **zero** of 1,545 occlusion alarms sit near an interrupted bolus. The 2–3%
    fault share is a LOWER bound.

    Method notes: `bolus/mutable` rows are duplicates, not unfinalized boluses — 99–100%
    have a finalized twin within 60 s and the amount is identical every time, so dropping
    them changes the unmatched rate by 0.001 points. The whole decision-to-bolus match runs
    in one SQL query (`first_value(...) IGNORE NULLS` over a union of decisions and boluses,
    ties ordered decision-first), which is what makes a 67-donor 120-day window affordable
    where a per-donor loop took hours.

41. **The Databricks credential is Tidepool PRODUCTION PHI, not a de-identified research
    extract** (inventoried 2026-09-16). It authenticates as a `@tidepool.org` user against
    `prod.default` — 29 tables, of which `device_data` is one. The identity tables sit in the
    same schema and join on the same `_userId`: `users` / `all_users` (email, first/last name),
    `seagull_profiles` (fullName, mrn, birthday, gender, diagnosisType, diagnosisDate,
    targetTimezone), `patients` / `patient_with_summary` (fullName, email, birthDate, mrn,
    clinic linkage), `consent_records` (ageGroup, ownerName), `c2c_create_history` (patient
    fullName + email), `device_data_sets` (device serial, upload client, `provenanceSourceIP`),
    plus `redox` and `xealth_order`, which are raw EHR/HL7 message tables carrying patient name,
    DOB, sex, race, religion, marital status, street address, phone, email and provider NPI for
    the clinic population. Coverage for donors is effectively total: of the 34 donor ids in the
    local alias maps, **34 of 34 resolve to an email address and a full name**, 33 to a birthday
    and a diagnosis date, and 24 are linked as a clinic's patient (5 with an MRN).

    **So `_userId` is a direct identifier, not a pseudonym** — the alias discipline is what
    stands between an export and a named person, and nothing about the query surface enforces
    it. Never join `device_data` to an identity table, and select demographic columns only when
    a demographic question requires them (see [[lesson 36]]), never identity ones.

    **The clinical stream is not de-identifiable by dropping the id, either.** What we export
    carries full-resolution timestamps, `timezone` (10.2 M donor rows), device serial numbers
    (6,479) and transmitter ids (2,183) — dates finer than a year and device identifiers are
    each HIPAA Safe Harbor identifiers on their own. And the trace itself is a fingerprint: a
    Nightscout (time, amount) bolus list located one person in an "anonymized" BDDP extract at
    686/686 exact matches. Treat a donor export as identifiable data that happens to lack a
    name, which is why they live under `~/.loop-eval/` and never in the repo. The manifest's
    `uid_fingerprint` is sha256(`_userId`)[:12] — a join key for us, and a confirmation oracle
    for anyone who already holds the id list, so it is not an anonymisation measure.

42. **The post-ETL export is already a limited data set; the hazard is what sits NEXT to it**
    (audited 2026-09-16, 56 exports under `~/.loop-eval/trait-cohort/full/`). Every field the
    ETL writes is numeric or temporal — `glucose.json` is `startDate` + `quantity`; `doses.json`
    adds volume/rate/type/automatic; `carbs.json` is grams + three timestamps + absorptionTime
    with **no food name**; `therapy.json` is the four schedules, limits, suspendThreshold and
    `overrideWindows` with **no preset name**; `disruptions.csv`'s `notes` is a generated
    `"<reason> <N>min"` string, not user text; `pNN.pkl` is one `bg` column on a UTC index.
    Tested directly: **not one file under `full/` or `logs/` contains any of the 115 real
    userIds.** Everything identifying in `device_data` — deviceId, serials, `payload`, `origin`,
    free-text names, named timezone — is gone because the ETL selects only what the simulator
    needs. Two residues: the manifest's `uid_fingerprint`, and absolute full-resolution
    timestamps (therapy.json's local-midnight schedule boundaries also leak the UTC offset,
    which is what `offsets.csv` infers).

    **The linkage sits one directory up.** `trait-cohort/cohort_userids.csv` has a `userId`
    column beside the alias and every screening metric, and there are eight `*alias_map.json`
    files next to it. Sharing `trait-cohort/` ships the key; sharing `trait-cohort/full/` does
    not. And **`~/.loop-eval/cache/` is the dirtiest thing on disk** — 4,353 files whose
    *filenames* embed the Nightscout hostname (20 distinct hosts, some personally named), even
    though the contents are clean. `runs/` is clean: aliases only, no host in any filename
    across 58 run dirs, and no id-shaped token in the distribution CSVs.

43. **A fresh PNG mtime is not a fresh figure, and `claims.py` now exists because prose
    cannot be re-derived** (cohort 73 -> 159, 2026-09-16). Four things this pass taught:

    - **Figure 15 READS `vol_lows.csv`/`vol_highs.csv`.** Redrawing it after a cohort change
      stamps a new mtime on a panel still showing 51- and 68-person numbers. Lesson 22's
      stale-intermediate failure survives a figure rebuild, so check a view's *inputs*, not
      its output timestamp. Regenerate the table, then the figure, then `web_figs.py`, then
      `make_artifact.py` — in that order.
    - **Write the claims script.** `analysis/dist_views/claims.py` prints every published
      number beside what the current tables and raw samples give, so a rewrite is a
      transcription instead of a recollection. It immediately caught four definitions that
      had drifted apart: person-days (cohort.csv vs wholerecord.csv), the EWMA half-life
      (`lam` is the decay, so ln2/-ln(lam), not ln2/-ln(1-lam)), the value lattice (spacing,
      not integrality), and figure 15's "enough events" floor (100 for lows, 30 for highs —
      using `ci_lo.notna()` instead gave 142/105 people where the figure says 108/82).
    - **The CGM clamps are 39 and 401 mg/dL, not 40 and 400** — the values round-trip
      through mmol/L. An exact `v <= 40` finds 4 people at the floor where 80 are there, and
      an integrality test finds no value lattice at all. Also `coverage_pct` in `cohort.csv`
      is the share of the PANEL surviving cleaning, not sensor coverage; wear is
      `screen.csv`'s `wear` (median 96.4%). The study had been quoting one as the other.
    - **`style.cohort("core"/"targeted")` does NOT apply the eligibility gate**, only
      `"modelling"` does. Figure 00 printed 109 targeted people where 96 pass the gates.
      Take strata as `co[co.stratum.eq(...)]` off the gated frame.

    **What actually moved, for the record:** despiking took excess kurtosis 3.05 -> 2.30 and
    the increment's ICC **0.12 -> 0.49**, so increment kurtosis is no longer "the least
    personal feature" — volatility memory (0.27) is. The momentum zero-crossing went 40 ->
    45 min, between-day variance 14% -> 17.5%, Hurst_long 0.30 -> 0.32. The trait space's gap
    statistic now clearly prefers ONE cluster (1.063 vs 0.887) while its dominant axis still
    separates dosing strategy, 143 of 158 people on the consistent side. And the two
    Nightscout sites fell out of the cohort silently — they have no `wear`/`loop_frac` in
    `screen.csv`, so the eligibility gate drops them on missing data rather than on a
    decision. The study is now BDDP-only; that was not chosen.

44. **The study is FOUR documents now, and the split found a bug that the single page had
    hidden** (2026-09-16). `page.py` holds the shared chrome and a companion-link strip;
    `doc_glucose.py` / `doc_insulin.py` / `doc_conditioning.py` / `doc_counteraction.py` each
    own one body; `make_artifact.py` builds all four. Still run `web_figs.py` first.

    **Figures 03 and 04 were measuring the mirror image of their own captions.**
    `panel["v"]` is `bg.diff()` — the increment that ARRIVED at the current reading — so
    `E[v | bg]` answers "how did I get here", which for a mean-reverting series rises with
    glucose because you reach a high level by rising. The restoring force is the increment
    that LEAVES. Both curves cross zero near the same place, which is exactly why two years
    of captions saying "it slopes downward" sat above a panel sloping upward without anyone
    noticing. Corrected (`style.restoring_force`), **156 of 159 people** have a
    crossing inside their observed range, and the set point runs 94–253 mg/dL (median **152**)
    with a five-fold independent spread in stiffness (median 14, range 3–44, in units of
    10⁻³ per five minutes — 0.168 mg/dL/h per mg/dL at the median) — a far better result than the broken version, whose
    third panel put one person's set point at −60,000 mg/dL. **Condition the forward
    increment on the PREVIOUS reading**, not the one it starts from: sharing a reading puts
    its sensor error inside both terms and biases the slope toward zero. When the comparison is
    field against simulation (ice, 2026-12-18), that attenuation is **one-sided** — the field's
    reading carries sensor error and the plant's may carry none — so lagging BOTH sides is what
    makes them comparable, not merely less biased, which is a reason to lag even where the bias
    would be harmless on one side alone. When a figure and
    its caption disagree about a SIGN, believe neither until you have recomputed it.
    **The magnitudes this lesson used to quote — "+7 mg/dL/hr at a glucose of 50 to −2 above
    300" — were never in the document and are not what the code gives** (corrected 2026-12-18
    while handing the curve to ice). `claims.py` tier D is the authority and prints the set
    point and the stiffness, not a force at a level; the lessons file had a paraphrase with
    invented numbers sitting beside a correct document, which is [[lesson 23]] inside this file
    rather than in the prose it warns about. **The measured curve is strongly non-linear**, so
    a single stiffness is the wrong summary of it: median across the 159, in mg/dL per hour
    against the lagged level, **+40 at 50, +26 at 70, +12 at 90, +6 at 110, +1.5 at 135, −3 at
    165, −8 at 200, −14 at 240, −18 at 280, −21 at 350**. The local slope is **−0.70 below 90
    against −0.05 above 280**, and fitting below 120 gives −0.58 against −0.09 above 180 — a
    **6.7-fold** understatement at the low end from any single linear stiffness, which matters
    to anyone building a set-point term whose magnitude comes from a pooled slope. Despiking is
    not what makes the low end steep (raw +37 against cleaned +40 at 50).

    Three more of the same family, all found by looking at rendered PNGs beside the data:
    - **Figure 06's panel title said "falls steeply as glucose rises" while its lines rose.**
      Appearance does rise, at 0.47 mg/dL/hr per mg/dL — but **84% of that is insulin action's
      own slope** (0.39), which the identity `appearance = velocity + action` then requires
      appearance to offset. The residual is 0.06. An "apparent dose-response of endogenous
      appearance to glucose" is mostly the reflection of the dose.
    - **Hardcoded figure subtitles rot exactly like prose.** Fig 05 announced "3% to 81%,
      median 48%" above a panel printing 47% from 159 people; fig 24 announced "2.71 raw,
      2.88 conditioned" above panels showing 2.57 and 2.71; fig 12 claimed "roughly one
      velocity SD" for what is 0.44 of it and "one person (bddp08)" for what is now five.
      All three now compute from the same arrays the panels draw.
    - **Don't quote another cohort's rate in a document.** The insulin page had lesson 40's
      "1 in 709 interrupted automatic boluses" in it, measured on 67 donors over 120 days —
      a different sample entirely (lesson 27). Made qualitative instead.

45. **Describe the signal, not its labels** (Pete, 2026-09-16). The insulin document's first
    version was built around "basal share has two answers, and the strategy decides which one
    you got" — a real finding ([[lesson 9]]) and the wrong centre for a document called The
    Shape of Insulin, because a basal/bolus label is a forecast convention. Describing insulin
    by its labels describes the **dosing strategy** instead of the insulin. The subject is the
    AMOUNT delivered: in a five-minute bin, across a day, and over the window. The accounting
    point survives as one small-print paragraph beside the figure that plots it.

    Rebuilt on that footing (`delivery.py`, `delivery.csv`, figures 25 and 26; delivery in a
    bin is `basal_eff/12 + bolus_u`, and a day needs 240+ of its 288 bins to carry a total,
    which is why 156 of 159 qualify):
    - **Delivery is sparse and bursty.** 33% of bins deliver nothing (range 2–65%); a bin that
      delivers anything delivers a median **0.11 U** with a 99th percentile of 1.6 and a
      cohort maximum of 47; and **the busiest 1% of bins carry 25% of all the insulin**
      (7–59%). That concentration is 25% for temp-basal users and 26% for automatic-bolus
      ones — **the burst structure is not a labelling artefact**, which is the cleanest
      vindication of dropping the label as an organising idea.
    - **The daily total is simultaneously a trait and unpredictable.** Median 42 U (9–184);
      within one person the day-to-day CV is **20%** (9–45%); consecutive daily totals
      correlate at only **0.21** and at a week's lag **0.05** — no weekly rhythm. Yet its
      weekly-block ICC is 0.94. A person's requirement is a firm property of them and a poor
      prediction of their tomorrow.
    - **The cohort does not drift but a quarter of individuals do.** Median +0.3% per 30 days,
      83 of 156 rising; **41 of 156 move more than 5% per 30 days**.
    - **Time of day has one feature and it is night**: 00:00–06:00 runs at 0.72 of the daily
      mean against 1.15 for 10:00–22:00, a per-person ratio of 1.65× (1.20–2.46). There is no
      peak hour — naming one ("peak 21:00") misdescribed a broad daytime plateau, so quote
      blocks rather than argmax when a profile is flat-topped. Local time only ([[lesson 37]]).

46. **Insulin brand is in the record for 72 of the 159 — the EXPORT collapses it, not the
    source** (2026-09-16, `pull_formulation.py` → `formulation.csv`). `etl._insulin_type_from_data`
    reads `insulinFormulation.simple.brand` correctly ([[lesson 11]] blamed the wrong path) but
    maps it onto an EvalCore preset via `_BRAND_MAP`, and novolog/humalog/admelog/apidra all
    land on `rapidActingAdult` — the same value a donor with NO brand falls back to. So
    `cohort.csv`'s `insulin` column cannot distinguish "recorded as Humalog" from "nothing
    recorded", which is why the study said 139 of 159 were unknown. Query the brand string
    separately. Dominant brand: **Humalog 27, Novolog 22, Apidra 3 (rapid 52); Fiasp 11,
    Lyumjev 9 (ultra-rapid 20); 87 with nothing.** Four more carry Fiasp behind a dominant
    rapid analogue, so 24 have used an ultra-rapid at some point.

    - **Tidepool's `actingType` is useless for this.** It reads `rapid` for all 72, Fiasp and
      Lyumjev included. The brand STRING is the only discriminator; anything grouped by
      acting type has silently pooled rapid with ultra-rapid.
    - **The export's curve assignment is correct — 0 mismatches** between source category and
      exported preset, so every ultra-rapid donor did get a fiasp/lyumjev curve. The gap was
      only in what the exported label can tell you afterwards.
    - **Rapid vs ultra-rapid separates nothing about delivery amounts**: TDD 39 vs 41
      (p=0.64), day-to-day CV 20.4 vs 20.9 (p=0.40), zero-delivery bins 40.0 vs 36.6
      (p=0.11), burst concentration 27.1 vs 23.9 (p=0.20), median non-zero bin 0.088 vs 0.100
      (p=0.48), drift +0.4 vs −2.0 %/30 d (p=0.10). Expected — an ultra-rapid analogue changes
      WHEN a unit acts, not how much is needed — but worth having explicitly.
    - **Whether a brand is recorded is a property of the UPLOADER.** All 87 unrecorded donors
      are twiist/Libre 3/temp-basal; all 72 recorded are Omnipod (2 Medtronic)/Dexcom. So the
      formulation contrast lives inside the Omnipod half of the cohort and says nothing about
      the other half, and "unrecorded" must never be treated as a third formulation group —
      it is a different pump, sensor and dosing strategy. Missingness that correlates
      perfectly with a device is not missing at random.
    - **Six people record more than one brand** (dominant share 0.81–0.9999) and the export
      assigns one curve per person from the most frequent, so a genuine mid-window
      formulation change is modelled as if it had not happened.

    Method note: a group-comparison subtitle that picks `crosstab.index[0]` and calls it a
    difference printed "the groups differ on bolus 92% vs 95%" — which is a MATCH. Name the
    category you mean and say whether it matches.

47. **Age is available for 151 of 159, and a rank correlation hides what it does**
    (2026-09-16, `pull_age.py` → `age.csv`, `age_views.py` → figure 28). `seagull_profiles.birthday`
    and `patients.birthDate` between them cover 156 donors and **agree to the day for 58 of the
    60 who have both** — far better coverage than [[lesson 36]]'s 45-of-84 suggested.
    **`age.csv` holds whole years, capped at 90** (Tidepool de-identification rules,
    2026-10-25): a fractional age at the fixed window midpoint recovers the birthday to the
    day. Never write an age finer than a year, or a birth/diagnosis date finer than a month. Median age
    **35**, p10–p90 16–60, **27 under 18 and seven under 13**, nine at 65+. Demographic columns
    only; the identity columns sit in the same tables ([[lesson 41]]).

    - **Spearman across the whole age range reports rho = −0.03 for daily dose and finds
      nothing.** The relationship is not monotone: <13 takes **20.5 U**, 13–17 **48.7** (the
      highest of anyone), 18–25 46.6, 26–49 39.7, 50+ 42.7. Banded, p = 0.017. **Check
      monotonicity before trusting a rank statistic's null** — pooling children with
      adolescents cancels the two effects against each other.
    - **The under-13 half-dose survives the instrument control**: 20.5 vs 42.6 U pooled
      (p = 0.003), and 21.4 vs 40.1 within Omnipod alone (p = 0.03, n = 6). Body size, and it
      accounts for part of the cohort's 9–184 U spread.
    - **The apparent age gradient in zero-delivery bins is the PUMP.** Pooled it is strong
      (40.7% under 13 down to 29.0% over 50, p = 0.001) — but **Omnipod users are a median 24
      and twiist users 41**, Omnipod zero-temps 39% of bins against twiist's 30%, and inside
      either pump the gradient is gone (p = 0.24, 0.30). Age is confounded with the device in
      this cohort, so every age gradient needs the within-pump re-test, run with the SAME
      statistic as the pooled one (I first re-tested with Spearman — the statistic the figure
      exists to reject).
    - **Growth does not show.** Drift by band p = 0.73; under-13s run +3.4% per 30 days against
      +0.5%, the right direction and no power at seven people.
    - **A profile birthday really can be the account holder's**, and here it is provable: two
      records gave an age under three alongside a daily dose above 60 U. Excluded. Use a
      plausibility floor, disclose it, and do not then treat the survivors as clean.
    - **Weight is nowhere in the record**, which is what daily dose actually scales with, so
      "children take less" is the end of the road for that question here.

    Consequence for the glucose document: its cohort read-box asserted "the records carry no
    age, sex, weight or location". Age is now known and the sentence was corrected rather than
    quietly dropped — a document that says a thing is unknowable has to be revisited when it
    stops being.

48. **The cohort had never been screened for synthetic or damaged data on either stream, and
    now it has** (Pete asked, 2026-09-16; `integrity.py` → `integrity.csv`, 33 checks over 159
    people). What existed before was a point-outlier filter on the glucose increment
    ([[lesson 21]]'s 8 mg/dL/min guard), ONE hardcoded window trim for the single donor whose
    dual-sensor problem was noticed by accident, and nothing at all on insulin. Do not mistake
    a despiker for a screen.

    **Clean cohort-wide, every person, zero exceptions:** duplicate (time, value) glucose
    pairs, backwards timestamps, duplicate (time, amount) boluses, overlapping basal records.
    The ETL's dedup and the HealthKit-mirror fix hold.

    **Every alarming signal resolved to something real, and three of my own checks were wrong
    before they were right:**
    - **1,421 samples/day and 99.5% of gaps under two minutes** (bddp03) is a **1-minute
      sensor**, not corruption — exactly what [[lesson 3]] says to expect. `raw_runs` detects
      cadence per dataset, so the process statistics were never affected. A per-day sample
      count is a cadence detector, not an integrity check.
    - **Flat runs up to 314 samples** (26 h of one identical value) are ALL pinned at the
      sensor ceiling — real excursions being clamped. Split the check at the clamps and the
      longest flat run away from them is **45 samples** cohort-wide, median 8: **there are no
      stuck sensors in this cohort.**
    - **Recurring blocks up to 192 samples** were 99% ceiling with a single differing sample
      at the start, so a "must not be constant" test passed them. With a distinct-value floor
      of 6 the maximum recurring varying block is **24 samples**, on the 1-minute donor, which
      is chance at 86,686 samples. **No copy-paste or generated structure anywhere.**
    - `off_lattice` flagged 100% of people until I noticed the lattice has an OFFSET — values
      round-trip through mmol/L and land at 39.01, 40.01, … so testing multiples of the step
      from zero flags everyone.
    - `basalType` is `"scheduled"` on every ETL basal row regardless of temping, so the share
      of it measures nothing. Ask the panel's `basal_eff` vs `basal_sched` instead — median
      time exactly at schedule is **2.3%**, so the automation really is working.
    - A Loop bolus is a computed real number even when the user confirms it, so "share of
      manual boluses off a 0.05 U grid" is 45% and discriminates nothing. Round-number
      preference is not available as a tell here.

    **The cross-stream check is the strong one.** For the 90 people with a ceiling stretch, the
    loop delivered a mean **2.4× its own average rate** during it — and every single one is
    above 1.0. A sensor stuck at 401 that the controller ignored would show a ratio near 1;
    none does. The most extreme case (37 continuous hours at the ceiling) is corroborated by
    the dose stream rather than contradicted by it.

    **Two records to know about before using them**, neither provably wrong:
    - **t03** is the extreme on several insulin axes at once — basal rates to 21 U/hr, 95 hours
      above 15 U/hr, ~100 U/day from basal alone, 13% of readings at the ceiling. Coherent as a
      severely insulin-resistant person running high (its ceiling-delivery ratio is 1.09
      because it was already at maximum), but check it before it drives anything.
    - **h22 and h20** have **45 and 36 days with no insulin delivered at all**, 28 and 21 of
      those with substantial CGM. They pass eligibility on source CGM wear while their PANEL
      retention is 41–54%, so their insulin statistics rest on a minority of their record.
      I checked whether those days leak into the published totals as TDD = 0 — they do not:
      one person cohort-wide has a single such day and the medians are unchanged to two
      decimals, because `delivery.py`'s 240-bin gate happens to exclude them. A near miss
      worth a deliberate gate rather than a lucky one.

49. **How Loop users set ISF against their insulin use, and what goes with good outcomes**
    (2026-09-24/25; `settings_rules.py` → `isf_rules.csv`, exploration in `settings_explore/`).
    Observational throughout — people chose these settings.
    - **The rule of 1800 gets the centre right and the shape wrong.** ISF × TDD has a median
      of **1868** across 157 donors, but ISF falls as **TDD^0.74**, not TDD^1 (same 0.70 inside
      each pump): best fit ISF ≈ 688 / TDD^0.74. The "constant" rises with TDD (1509 → 2032
      across TDD quartiles); the rule over-predicts ISF at low TDD and under-predicts at high.
    - **Raw ISF says nothing about outcomes; ISF relative to TDD does.** Rule of X vs TIR is
      −0.31 holding TDD and age, **−0.46 once bolus frequency is also held**, and has **no link
      to time below 54 or 70**. The 26 donors at TIR ≥ 80 / t<54 ≤ 1 run a median rule of
      **1482** against 1939; mostly because they use less insulin, but against peers of the same
      TDD they still run ISF 13% stronger (p = 0.004), all of it in the low-TDD third.
    - **Dosing strategy changes the picture, and here strategy = pump = sensor** (temp basal is
      86/93 twiist + Libre 3; autobolus 62/64 Omnipod + Dexcom). Temp-basal TIR falls 87 → 51
      across rule-of-X bins; autobolus only 77 → 62. **Autobolus users have 2.5× the time below
      54** (0.23% vs 0.09%, survives age/TDD/target, concentrated under age 26) while running a
      *weaker* ISF (2112 vs 1810). The six Omnipod temp-basal users point at strategy rather
      than sensor, but six cannot settle it.

50. **The max-basal cap governs mild lows; ISF governs time in range — two independent knobs**
    (2026-09-25/28). Among temp-basal users, holding TDD, rule of X, age and target: rule of X
    → TIR (−0.33, p = 0.002) and not lows; **headroom** (max ÷ scheduled basal) → t<70 +0.29
    (p = 0.006) and t<54 +0.24 (p = 0.03), and not TIR. Rule of X and cap barely correlate
    (−0.09), and **their interaction is zero** (p 0.65–0.93) — "strong ISF + low cap" is good
    because the effects add, not because they combine. Within the strong-ISF half, a low cap
    takes t<70 from 3.1 to 0.7 with TIR unchanged (73 vs 72).
    - Aggressive-ISF temp users DO cap harder: max basal 5.05 vs 6.0 U/hr (p = 0.014), pinned at
      the cap 9.3% vs 4.0% of time above 180. But among them the ones doing well are pinned
      LESS (5.7% vs 14.5%, p = 0.02): a cap that throttles most of the time goes with worse TIR.
    - **Within-person check** (`maxbasal_history.py` → `cap_changers.py`): 126 max-basal
      changes in 53 donors, but heavy editors leave few clean windows; 16 raises with no ISF
      change within 3 days and ≥ 7 days each side. Raising the cap (median +14%) → TIR **+2.9**
      (p = 0.016), t<70 **+0.6** (p = 0.034), pinned −3.0. Only one clean lowering exists.
      Regression to the mean (people raise the cap after a bad stretch) could inflate the TIR
      gain; it cannot explain the lows rising.
    - Max basal in the export is the end-of-window setting; mid-window changes need the
      `pumpSettings` history (`basal.rateMaximum.value`).

51. **Bolus frequency is the strongest behavioural correlate of TIR, and TDD mostly isn't a cause**
    (2026-09-25). Boluses/day vs TIR +0.54 holding TDD, rule of X, age, target and strategy;
    TIR runs 58 (1–3/day) → 80 (8+/day), costing some t<70 (+0.20) but not t<54. TDD's own link
    (−0.33) **falls to −0.12 (n.s.)** once bolusing and rule of X are held: low-TDD people do
    better largely because they run relatively stronger ISFs. Age adds nothing beyond these.
    Bolus frequency is also an engagement marker (lesson 37), so this is association.

    **Two method traps from the same week, both of which produced confident wrong answers:**
    - **Normalising delivery or IOB by TDD makes correlations with TIR circular.** TDD contains
      the correction insulin of people who run high, so "delivery at 110 as a multiple of average"
      or "IOB in hours of average delivery" shifts down for high-runners *by construction* —
      it came out at 0.5–0.6 against TIR. Normalise by **scheduled basal** (a setting) or use
      ratios within a person.
    - **Slices of delivery conditioned on glucose are feedback, not settings.** Delivery near
      110 mg/dL "predicted" more TIR and more lows — both vanished holding glucose flat, because
      it was insulin given while glucose moved through 110. Delivery while FALLING "predicted"
      fewer lows because the controller cuts hardest on the most dangerous falls. The
      dose-response curve itself is solid description: automated delivery ≈ 0.3× scheduled basal
      at 80 mg/dL, 1× at 110, 2.5× at 250, nearly identical for both strategies, and **13×
      higher rising than falling at the same glucose** — trend dominates level.

52. **Infusion-site changes (twiist): a six-hour cost, a failing-site signature, no wear-out**
    (2026-09-29, `site_change.py`, figure 29). twiist uploads a `prime` (target cannula,
    median 0.2 U) at every site change and a `reservoirChange` with 91% of them — 2,581 site
    changes in 86 people, median 72 h apart (19–120 p10–p90). **Omnipod-via-Loop uploads
    neither** (no deviceId either), but **pod changes ARE detectable**: between deactivating
    one pod and pairing the next, every Loop cycle records `dosingDecision.errors` =
    pumpManagerError with `metadata.detail = "configuration"` ("No pod paired", localised, so
    match the detail, not the text). Runs of them give 2,146 pod changes in 70 Omnipod users,
    median pod life 74 h (`ice/pull_pod_changes.py` → `ice/pod_changes.pkl`; a swap inside one
    5-min cycle leaves no error, so a few lives read double). I forgot this existed on
    2026-12-05 and called Omnipod site changes undetectable in a handoff: check `ice/` first.
    **This changes with Loop next-dev (merged 2026-11-23, LoopWorkspace 94ba909)**: Omnipod
    Pod Changes upload a `reservoirChange` + `prime` events (componentIdentifier "<lot>-<seq>"; sent on
    setup completion or setup fault, primes [] on a fault; abandoned setups send nothing). Donors on
    that build will have dated pod changes; simulator-generated pod data has a bogus previous.stopDate. Changes cluster at 17:00–22:00, so every value is taken against the same person
    at the same local hour.
    - **Routine change** (old site ≥ 48 h, 1,900): glucose rises in the last ~2 h, peaks about
      **+28 mg/dL** in hours 0–3 (TIR ~49%), insulin 1.5× usual in the first hour, baseline by
      ~6 h.
    - **Early change** (< 48 h, 681 — a quarter): glucose climbs for 6–12 h beforehand (+9 →
      +22 → +32) **while delivery stays flat** (0.96–1.02× usual) — a failing site; +42 at
      the change, normal by ~6 h.
    - **No wear-out between changes**: with the first 6 h excluded, day 1–4 are flat on glucose,
      TIR and insulin (largest shift +3 mg/dL on day 4, p = 0.17). The only late effect is the
      last ~12 h before a routine change, +9 mg/dL (p < 0.0001) — a fading site or a reactive
      change, not separable here.
    - My first pass said "day 1 is the worst day"; that was the change event plus the failing
      sites, not the new site itself. Split the event from the life course before reading a
      day-of-life table.

53. **ICE's ISF is not identifiable by regression in a closed loop** (2026-09-30, `ice/isf_probe.py`).
    The ISF that makes fasting ICE uncorrelated with insulin absorbed is 0.50x the schedule
    (0.48-0.56 across 30/60-min blocks, a momentum control and a >=60-min-old-insulin instrument; the
    instrument's first stage is r=0.97, i.e. absorbed insulin is old delivery anyway). It ranks people
    like the schedule (rho 0.71) but feedback on persistent disturbances biases it toward zero by an
    unbounded amount, and it differs by strategy (0.43 bolus / 0.57 temp) — read it as a lower bound,
    never as the ISF. Isolated correction boluses cannot rescue it: 19 of 159 people have a dozen, and
    the loop's compensation holds total absorbed insulin near-constant across bolus sizes (slope ~0).
    "No negative ICE" is not a criterion either — negatives fall monotonically with the ISF multiple.
    Two episode-method notes: size an episode by SUMMED excess (velocity telescopes, so sensor noise
    cancels) and gate at 10 g-eq; and test "unannounced = tail of an announced meal" against a same-hour-other-day null
    (33% observed vs 21% chance).

54. **The ISF for ICE work is the yardstick, in three tiers, from one module** (adopted by Pete,
    2026-10-10). `analysis/dist_views/ice/isf_yardstick.py` (`start_rule`, `basal_rule`,
    `yardstick`, `for_alias`); cohort parameters in `runs/.../ice/isf_yardstick_params.json`,
    written by `isf_basal_prior.py` and `isf_start_rule.py`; the cohort table is
    `ice/isf_estimate.csv`. Never hand-pick an ISF for ICE again.
    - **No history:** ISF ~ 1267 / TDD^0.90 (or 1874 / TDD), fitted to the yardstick, leave-one-out
      median error 24% — barely better than 1800/TDD (25%), and **age adds nothing** after TDD
      (p = 0.64; it helps only against people's SCHEDULES, 19% -> 18%). Carries diet via TDD.
    - **Any history:** the yardstick. Under 100 quiet blocks (~2 weeks) it IS the basal rule from the
      measured fasting insulin rate; own-slope weight ~0.5 at 2 weeks, 0.74 at a month, 0.8+ after.
      Two disjoint stretches differ ~13-15% from 3 weeks on and do not converge further — month-to-month
      variation, not noise (`isf_data_needs.py`).
    - **It is diet-free where diet can be measured**: among the 102 announcing >= 80 g/day, doubling
      carbs moves the yardstick x0.95 (n.s.) and the rule of 1800 x0.83 (p < 0.001), holding the
      fasting rate (`isf_diet_check.py`). Testing against meal insulin in UNITS is unfair — units per
      gram carry sensitivity through the carb ratio, so even a perfect estimator tracks it.
    - **An ICE meal mask is possible but not adopted** (`isf_icemask.py`, in git history): masks built at ISF x0.35-1.25
      give slope elasticity 0.13 to the mask ISF; a 3/7-day-shifted placebo mask moves the slope only
      x1.01-1.06 while the real one lifts it x1.33 (meals in "quiet" hours, ~3 a day). It does not
      reduce diet dependence (already ~0) and costs ~30% more days for the same precision.
    - **The bad-data screen moved the yardstick** a median 3.4% (8.4% for the 17 people with large
      no-insulin-record gaps): run `ice_raw.py` before `isf_basal_prior.py`.
    - **The yardstick IS reliable per person — 0.927 — and this entry had the split halves on disk for two
      months while quoting only their median difference** (computed 2026-12-22 from the existing
      `ice/isf_data_needs.csv`; no re-run). `isf_data_needs.py` already builds two NON-overlapping stretches
      per person and reports median and p90 |gap| and nothing else, so the "13–15% from 3 weeks on" above
      was an absolute difference with no correlation beside it — **exactly the pairing [[lesson 75]] exists
      to warn about**, where `v_sd`'s median |diff| of 0.380 and `sigma_meas`'s 0.381 are identical and only
      the correlation separates a stable trait from an unusable one. The correlation, on log:

      | N days per stretch | people | pearson | spearman | median \|diff\| | own-slope weight |
      |---|---|---|---|---|---|
      | 14 | 156 | 0.885 | 0.860 | 10.7% | 0.51 |
      | 30 | 158 | 0.914 | 0.911 | 14.9% | 0.74 |
      | **57** | **125** | **0.927** | **0.921** | **15.1%** | **0.83** |

      At N = 57 the between-person SD of log is **0.515** against a within-person **0.142**, the signed median
      log difference is −0.035 with 47.2% of second halves larger (two-sided, not drift), and Spearman–Brown
      puts the whole-record value at **0.962**. So it sits with time in range (0.903) and `v_sd` (0.937),
      nowhere near `sigma_meas` (0.283): **per-person use is sound, which is the opposite of the finding in
      [[lesson 75]] and had to be measured rather than assumed from the fact that both are fitted quantities.**
      - **Do not read the N = 3 and N = 7 rows as reliability**: their own-slope weight is **0.00**, so both
        stretches return the same per-person prior and the 0.93–0.94 there is the prior's repeatability, not
        the measured slope's. The informative row is the one where the person's own slope carries 83%.
      - **The number additive asked for, since their twins take `isf_true` from this file at full weight.**
        With a whole-record error SD of 0.100 in log against their measured log-ratio SD of 0.386, estimation
        error is **6.8% of the ratio's variance**, and the ratio carries 41.3% of their bodies' log-ISF
        variance — so **manufactured between-person dispersion is about 2.8% of the variance, −1.4% on the
        SD.** Small, and robust to which way the half-to-half movement is read: as estimation error it gives
        that figure, and as real month-to-month change (this entry's own reading) the whole-record mean
        averages it, making the manufactured share smaller still rather than larger.
      - **What is still not measured**: an INTERLEAVED arm. These stretches are contiguous by construction,
        so they cannot separate "the fit is noisy" from "the quantity moves between periods" the way
        [[lesson 75]]'s alternate-sample control did — it just happens not to matter here, because the
        contiguous number is already high. A low one would have needed the second arm before any reading.
    - **What people SET and what the yardstick measures agree at the cohort median and disagree by about
      a quarter per person** (measured 2026-12-22 from `ice/isf_estimate.csv`, 158 donors, asked by ice
      because they were using [[lesson 49]]'s scheduled-ISF fit where a measured response belongs).
      Yardstick ÷ scheduled is **median 1.000**, 50.0% above 1, Wilcoxon on the log ratio **p = 0.75** —
      and p10–p90 **0.62 to 1.55**, with 49% of people more than 25% away from their own schedule and a
      median absolute log gap of **23.8%**. That spread is well beyond the yardstick's own 13–15%
      month-to-month instability, so most of it is real disagreement between a setting and a response,
      not estimator noise. **So the titration bias of stored settings has no detectable sign at the
      cohort median, which is a stronger statement than "unmeasured" — and it licenses nothing
      per-person**, the [[lesson 75]] shape exactly: a centred cohort median sits above a distribution
      half of whose members are a quarter out. Two guards on reading it: the comparison has resolution
      (the two could and do disagree per person) but I have **not** built a positive control that would
      make the median land at 1 by construction, so the null is readable rather than proven; and the
      yardstick is independent of the schedule by construction — its basal rule comes from the measured
      fasting insulin rate, not from the setting — which is what makes the comparison a comparison at all.
    - **The centred median is centred because it POOLS TWO OPPOSING STRUCTURES, and the positive control
      ice proposed for it could not have found that** (measured within the hour of publishing the bullet
      above, which is why it is an amendment rather than a separate entry). Their design was to inject a
      known multiplicative offset into the scheduled side and confirm the median ratio moves by it: scaling
      by 1.30 returns **0.7694 against the arithmetic 0.7692**, which is the point — **a uniform
      multiplicative injection is the one perturbation a log-ratio median is trivially equivariant to, so
      that half of the control cannot fail** ([[lesson 25]]'s unfailable-check family, in a null's clothing).
      The Wilcoxon half is real and does carry information: p = 3.4e-14 at ×1.30 and 5.5e-12 at ×0.80
      against 0.75 unscaled, so a uniform shift of that size WOULD have been seen at n = 158. That is a
      **power** statement, not a positive control on the estimand, and the distinction is the whole lesson:
      **the null was weak in a direction no uniform injection addresses.**
      - **Outcome:** spearman(log ratio, TIR) **+0.315**, **+0.279 holding TDD** (p = 0.0004), running
        **0.821 → 0.973 → 1.156 → 1.129** across TIR quartiles, and it survives inside both dosing
        strategies (+0.301 bolus, +0.287 temp). **So the gap between what a person SETS and what their body
        does tracks how well they are treated** — [[lesson 72]] category (b) exactly, a quantity that looks
        like a body property and moves with TIR.
      - **Strategy, which here is pump and sensor too:** Omnipod–Dexcom–bolus **0.877** against
        twiist–Libre 3–temp **1.202**, surviving in all four TIR quartiles (0.718/0.898, 0.758/1.174,
        0.936/1.252, 1.020/1.231). Not attributable to strategy — [[lesson 33]] and [[lesson 49]] put these
        three axes on top of each other in this cohort.
      - **~~And the TDD gradient is the TIR one in disguise~~ — WITHDRAWN two bullets down; only the
        bed-local figure's withdrawal stands.** It withdrew something I had already sent to
        another role: raw spearman(log ratio, TDD) = −0.166 (p = 0.037) and quartile medians 1.071, 1.070,
        0.908, 0.920 look like a tilt, but **partial(log ratio, TDD | TIR) = −0.066, p = 0.41**. I had quoted
        "at a bed of TDD 37.9 the local median is 1.070" as a TDD reading; the window is TDD-shaped and the
        value in it is not a TDD value. **That withdrawal of the bed-local figure stands. The accompanying
        claim that "the TDD gradient is the TIR gradient in disguise" does NOT, and it was wrong for an
        instructive reason** — see the next bullet.
      - **A partial correlation pooled across a stratum that differs on BOTH of its variables can cancel a
        real within-stratum effect, and the conclusion it hands you is "the gradient is the other one in
        disguise."** additive put their own TDD figure on the record — **−0.288 (p = 0.00015)** on 168
        templates, a pool that is **every person Omnipod** — against my pooled −0.066. Restricted to my
        cohort's Omnipod half, the same composition as theirs, mine gives **−0.292 raw and −0.238 holding
        TIR (p = 0.049)**: *their finding reproduces and my withdrawal of it was the error.* Inside twiist it
        is −0.097 (p = 0.38). The pooled partial is weaker than **both** subgroups because the between-pump
        contrast runs the other way — Omnipod sits at TDD 41.3 with ratio 0.877 and twiist at 46.9 with 1.202,
        so a positive between-group association cancels the negative within-group one. Textbook Simpson, on a
        **partial** rather than on a raw correlation, which is where I did not expect it. **So inside a pump
        both axes are live and comparable** (TIR | TDD = +0.292, TDD | TIR = −0.238, n = 69), and the honest
        statement is that pooling across pumps destroys the TDD term rather than revealing it to be spurious.
        **Before saying one gradient is another in disguise, run the partial inside each stratum**; a pooled
        partial is not the within-stratum one and cannot stand in for it.
      - **An open construction worry in something I own and another role consumes.** The yardstick's basal
        rule is built from the measured fasting insulin RATE, and for a temp-basal user delivered basal is
        every correction Loop made ([[lesson 9]]); median `basal_frac` is 0.73 for temp against 0.25 for
        bolus. So I cannot exclude that the 0.877-against-1.202 split is **how the yardstick reads a
        strategy** rather than a fact about people's settings. Untested, and it belongs tested before
        `isf_estimate.csv` is used per stratum. **Consumers checked rather than assumed** (ice named them,
        I confirmed the paths): `loopeval_analysis/patient_sim/templates.py:39,48` takes `isf_true = isf_est`
        and **`basal_true = fb_uhr`** — the very fasting-rate column the worry is about — into additive's body
        templates, `resid_tools/pool/build_template.py:292` calls `add_isf_yardstick`, and two views of my own
        (`dist_views/openloop.py:65`, `state_space.py:71`) read `isf_est`. `ice_gen` does **not** read it;
        ICE is defined at the lesson 49 scheduled fit. The role whose results it could gate is additive, not ice.
      - **The control that DOES work, and the rule behind it** (ice's, after their uniform one failed):
        **an injected perturbation tests an estimator only where the estimator is not equivariant to it.**
        Inject a tilt rather than a factor — multiply each stored setting by `exp(g·z(axis))` on an axis with
        no real relationship to the ratio (a permutation of z(TIR)), and ask whether the pooled median stays
        put while the per-band statistic recovers the tilt. At g = 0.3 it does: **pooled median 1.054 with
        Wilcoxon p = 0.52** while the Spearman against the injected axis goes **+0.116 (p 0.15) → +0.662
        (p 2.8e-21)** and its quartile medians run 0.597 → 1.460. The recovered slope is +0.341 against the
        injected 0.300. **So the pooled median's blindness to opposing structure is now demonstrated rather
        than inferred** — this is what turns the centred median from readable to proven, and it is the
        positive control AGENTS.md rule 3 asks for on a null.
      - **But run as first specified the control breaks silently, which is this thread's own shape a third
        time.** The linear form `1 + g·z` goes non-positive where z does: min z(TIR) is −3.42, so `1 + 0.3 z`
        is ≤ 0 for one person of 158, their injected setting is negative, `log` of it is NaN — and **the
        Wilcoxon printed `nan` while the quartile medians printed plausible numbers beside it**. Use
        `exp(g·z)`, which cannot change sign and is the natural form for a statistic defined on a log ratio.
        One honest residue: injecting on the permuted axis dilutes the real TIR correlation from +0.315 to
        +0.245, which is expected attenuation from the added noise, not a failure of the control.
    - **And do not read [[lesson 53]]'s 0.50× as "schedules overstate sensitivity by two-fold".** The
      regression-identified ISF is 0.50× the schedule *and is a lower bound*, biased toward zero by an
      unbounded amount, so it excludes only a body less than half as sensitive as the setting and permits
      the setting to be right or too weak. Reading that figure as a point estimate is [[lesson 69]]'s
      error — a bound's point estimate quoted as reassurance — and I was one step from sending it to
      another role as a signed direction before the yardstick comparison above said the sign is centred.

55. **Predictability from history, first pass (2026-12-05, goal item 3).** `lowdim.py` builds
    30-min windows. `predictability.py` evaluates them on the broad bed: 1,057 donors, local
    exports, hourly windows, 3 folds BY PERSON, weighted with `broad_bed/weights.csv`
    weight_cal.
    - **The low-dimensional view.** On the 159 cohort, 5 PCs rebuild a 3-h glucose window to
      5.5 mg/dL (99.3% variance). But the leading PCs are level and slow shape, and they
      forecast WORSE than now + 15-min trend: compression that is good for reconstruction is
      bad for prediction. Delivery has no low-dimensional structure (8 PCs explain 41%), so
      summarise it as exp-weighted memory.
    - **What carries the 4-h excursion.** Clock hour and the person's typical level take the
      R² for the future max from 0.20 to 0.39. Insulin memory and additive-named mechanism
      states (B11 resistance, A9 HAAF, time since meal, low-3h, need) add ≤ 0.01. As MODIFIERS,
      though, they weaken the apparent insulin slope by ~20% per SD, in the signs the
      mechanisms predict.
    - **The additive sim** (state_log): knowing the true body state adds ≤ 0.04 R², mostly on
      the low side. Knowing the next 2 h of carbs adds 0.28. The edge is meal detection, not
      body regimes.
    - **First broad-bed result, against now + 15-min trend held 30 min (a WEAK baseline).**
      GBM on 3-h glucose, 24-h hourly means, hour, insulin memory, volatility, mechanism states
      and the person's own expanding history.
      - Weighted MAE: Δ30 15.7 vs 23.7; Δ60 25.2 vs 34.7; Δ120 32.9 vs 47.4; 4-h max 29.4 vs
        45.5; 4-h min 19.9 vs 40.8. Uniform across dosing strata.
      - Split-conformal 90% one-sided bounds, calibrated on other people, cover 89–90% on
        held-out people, and hold in every glucose band (<80, 80–180, >180).
      - **The one failure:** the upper bounds under-cover when a carb entry follows within
        2 h (81% for the 4-h max). The unseen meal is what breaks them.
      - These are not yet gains over LOOP. Re-run with the replayed Loop forecast as baseline
        (`predict/loop/`) and with the residual as target (research's check). Treat any edge
        smaller than the replay-vs-field gap (5–15% of decisions > 5 mg/dL) as unproven until
        recorded forecasts return.

56. **An event's own definition can leak through "time since the last event"** (2026-12-05, item 3).
    `predict_v2.py` and `predict_detect.py` gave the expectation model "minutes since the last
    meal-like rise", counted from the rise's TROUGH. But a rise only counts as meal-like once it has
    climbed 40 mg/dL. At a decision 20 min into a rise, the feature already said "a meal-like rise
    started 20 min ago", which is the label.
    - **Size of the leak.** Unannounced-meal detection by +30 min at 1 false alarm a day read
      **65%**; with a fully past-only definition it is **39%**. The evidence model, which has no
      such feature, was unchanged at 37%. "No rise in 2 h" at ≥ 90% confidence fell from 28% of
      decisions to 21–23%.
    - **The tell I missed:** the leaky model detected better at 1 false alarm a day than at 2.
    - **Rule.** Any feature built from detected events is stamped at the moment the detection
      becomes possible, never at the event's start. The event's DEFINITION must also be
      computable at that moment. Stamping meal-like rises at their +40 crossing still leaked:
      "meal-like" was decided with cause flags and a disruption check that look to the peak and
      beyond. `predict_v2.confirmed_rises` is past-only: ≥ 40 above the low of the last 150 min
      (low ≥ 70, no reading < 70 in the 45 min before it). Ask where the number would come from
      at the decision, and whether a controller could compute it live.

57. **A low rate observed under today's dosing says nothing about the margin for more insulin**
    (2026-12-05, item 5, scored by algo in job 592). The item-5 gate (>= 60 min above 180, not falling)
    picked high-start meals that went low LEAST often in the field (11-15% at 2-5 h) and were short a
    mean 1 U at the scheduled ISF, so I called it the safest pool for added insulin. In closed-loop
    replay it is the opposite: +0.27 U in the first 2 h (c13) raised t<70 2-5 h after by +3.6 to +4.1
    points and the share of meals with any low by 8-9 points, against +0.6 to +1.4 outside the gate.
    The person's own bolus is about enough there. Two reasons the observational numbers misled:
    a low rate is the outcome of the dose people actually chose, not the slope of lows against dose;
    and "shortfall = (g at +2 h - 180) / ISF" assumes glucose would not have turned by itself, which
    on these meals it mostly does. **Never hand frontier an observed low rate as a safety margin or a
    glucose excess as an insulin deficit; give them as cells to score, and say only replay prices a
    dose.**

58. **Quiet-hours time-zone inference is wrong by an hour or more for most donors** (2026-12-07,
    caught by loopeval). `dists.infer_utc_offset` places the quietest 6 h at 02:00 local. Against
    M1's `utcOffsetMin` (from Tidepool's per-record time zone, carried in the ice steps table's
    local `hour`; it matches `scheduleTimeZoneIdentifier` on all 197 donors that have one) it was
    exact for **17%** of broad-bed donors and within 1 h for 55%, mostly 1-2 h too far east. Every
    panel's `tod_min`/`dow` carried it. The broad bed now reads `broad_bed/utc_offsets.csv`
    (`broad_panels.py --offsets-from / --retime`; `panel.attrs["tz_source"]`). Rankings and shares
    survived (item 4 moved <= 0.2 pts, the unannounced night share 0.32 -> 0.31), but the hour
    profile of high-start meals moved by up to 14 points in one hour. The 159-person cohort still
    uses the inference: 56 of its donors can be matched to an M1 offset (exact for 16% of them);
    the rest need a re-export that keeps the time zone. **Treat any clock-hour finding on the
    cohort as +-2 h, and never trust an inferred offset where a recorded one exists.**

59. **A day mask is harmless on a difference and dangerous on a level, and the two look alike in a
    report** (2026-12-16, TIDEPOOL-338, handoff `2026-12-16-project-predboard-day-mask-audit.md`).
    Replay found that a decision sees only glucose the controller had **received** by then, which
    thins one golden donor's window by 23.6 %, and trio found that choosing the arm's day set over
    the field's complete days moved a field mean ΔTIR **+1.14 -> -0.34** — a sign change from the
    mask alone. The scoreboard's `ref_` survives it because neither side of the correlation is a
    level: `ref_` is post-window minus pre-window over the field's own days, the replay prediction
    is one window replayed twice, and the placebo arm runs through the same `daily`/`window`/`change`
    functions as the event, so each difference carries its mask in common mode. Measured over the
    127 scored events, corr(late-received share, |predicted ΔTIR|) is **0.009** and the published
    r = +0.498 reproduces at +0.466 to +0.510 under every exclusion. **So the guard is structural,
    not statistical: make each side of a comparison a difference over ONE window, run the arm and
    its control through the same functions, and where a level is unavoidable, name and match the two
    day sets** — matching on outcome covariates does not substitute for that. Also the population
    rule ([[AGENTS.md]]): the donors the warning named (`i008`, `i014`) carry `has_edit` False and
    contribute nothing to this event list at all, so a share measured on the pool is a different
    quantity from one measured on the events.

    **Three more from the same night, each one I will meet again.** (a) **A zero needs its margin beside it**: the
    `--dev` filter removed 0 of 25,826 candidates, which is the same output a filter that *could not fire* would
    give — the worst candidate holding 33.9 days against a 14-day floor is what says which one it is, and at 15 it
    would have been a limit rather than a result. (b) **A backgrounded interpreter reading a heredoc gets
    `/dev/null`**: `nohup python3 - <<'PY' &` exits 0 having run nothing, with empty output and a clean status, so
    write the script to a file and launch that. The same variable failed loudly one way and quietly the other: a
    wrong `EXTRA_EVENTS` path raised `FileNotFoundError`, while leaving it unset scored 658 of 714 events and said
    nothing. Only the quiet one is dangerous. (c) **Another role agreeing is not a second measurement** — the test is
    whether the second party produced a number or assented to one; I argued this against my own supporting evidence
    and it kept a reconciled-control-pool claim out of a credibility report until someone counts the pool again.
    **The instance that shows why this is the clause worth keeping** (2026-12-18, with review): we each measured
    resolution floors for the same eight context pairs, both carefully, and **both sets were wrong** — every
    uncentred floor is biased by the pair's own observed difference, low where the injected offset shares its
    sign and high where it opposes. Nothing in either measurement looked implausible. The three unfailable
    checks caught earlier that same day were all caught because an answer was too clean; this one's answers
    were plausible at every step, and it surfaced only because two people published numbers for the same pairs
    and they did not match. **Had either of us read the other's table and agreed, every figure in that column
    would still be wrong** — so the rule's value is not that assent is lazy, it is that **assent cannot detect
    a defect both parties share**.

60. **An ordinal is not a key, and a join on one can pass every check you think to run**
    (2026-12-17, handoff `2026-12-17-project-predboard-tir-slope.md`). The matched-placebo reference
    published at `docs/credibility/natural-experiment-placebo.csv` carries pool, alias and an `event`
    ordinal, no event id. I took the ordinal to be the rank of the edit's date among all of that
    person's edits; it is the rank among the events that were SCORED, after 16 skipped ones are
    dropped, so every person with a skip has their later events shifted by one. **It joined 128 of
    128 against replay's own event table** — because that table is enumerated the same way for the
    people replay scored — while putting a maximum error of 11.9 points of TIR into the reference
    column and moving a published correlation from +0.498 to +0.458. The cheap check that caught it
    was not a count: it was **reproducing a published number through the join** and finding it off in
    the third decimal. Both a shifted join and a correct one return the right number of rows.
    Use `runs/2026-12-14-placebo-ref/placebo_events.csv`, which carries the event id.
    **The generalization, which is [[lesson 22]] one step further**: where two files hold the same
    quantity and only one carries the natural key, treat the other as a view for reading and never as
    a join target — and when a key has to be reconstructed, validate it against a number the join is
    supposed to reproduce, not against the row count.

    **Also from the same fit, and it is the positive control [[AGENTS.md]] rule 3 asks for.** A
    reference-on-prediction slope has a known answer for a predictor that sees nothing: slope 0, and
    an intercept equal to the mean reference. Handing the fit a column of zeros returns exactly that,
    which is what lets a real class of events be read against it — carb-ratio edits, which replay was
    believed blind to, come back at slope +1.79 rather than 0, so replay is not blind to them (an
    edited carb ratio reaches the forecast even though it cannot reach a manual bolus). A control
    that reproduces the *shape* of the failure you are looking for is worth more than one that only
    shows the method runs.

61. **An ordering of two point estimates is not a location, and two people can read the same data in
    opposite directions without either of them being wrong about the numbers** (2026-12-17, same
    handoff). review fitted the intercept of a reference-on-prediction line by edit class and found it
    larger where the carb ratio was touched (+2.53 against +1.54); I fitted it on carb-ratio-ONLY
    against basal/ISF-only and found it flat (+1.50 against +1.33). Both sets of point estimates
    reproduce, and both readings were over-readings: fitted as one model with a class term, the
    intercept difference is +1.43 [-0.99, +3.93] on review's definition, +0.58 [-2.00, +2.92] at a
    10 % move threshold and +0.17 [-2.78, +2.91] on the only-classes — **every interval contains
    zero**. Mine was the same error as theirs with the sign reversed, and calling it "flat" dressed a
    null result as a finding. **Fit the contrast, not two fits and a comparison of their centres**: a
    class term in one model gives the difference its own interval, and the difference is the claim.
    The contrast that did survive here was the SLOPE, in every class definition tried, which is a
    second rule — when two classes differ, ask which parameter they differ in before saying they
    differ.

    **And the classes themselves need stating before any by-class number is quoted.** "Carb ratio
    touched at all" covered 58 of 127 events and "carb ratio moved at least 10 % while basal and ISF
    did not" covered 23; the classes are not exclusive, so two people naming the same mechanism were
    describing populations of different sizes. That is [[AGENTS.md]] rule 7 in its smallest form — in
    a thread "the carb-ratio events" reads as a set; beside the member count it is a claim.

62. **A self-test drawn at random does not test a measurement made on days that were chosen**
    (2026-12-17, third addendum to the same handoff). The matched-placebo reference has a
    placebo-on-placebo mode: score settings-free days as pseudo-events through the identical matching
    machinery, where the answer must be zero. It returns **+0.086 [-0.248, +0.410]** over 3,000 days,
    which is as clean as a control gets — and it is silent about the thing that was wrong, because its
    days are drawn uniformly and a real edit is not. **People edit when they are below their own
    level**: the pre-window deviation from the person's own level is -1.59 [-2.79, -0.40] at edit
    events against +0.31 at random settings-free days. The reference matches controls on the pre-window
    LEVEL, so a control is someone normally at that level rather than someone temporarily below their
    own, and regression toward a person's own mean lands in the event arm alone. Reweighting the
    no-edit days to the edits' own deviation distribution, the same machinery returns **+1.10 of the
    +2.84** observed — about 40 % of the measured effect, from days with no edit in them.
    **So run the null on days selected the way the real ones were selected, not on days drawn at
    random**: condition the control on whatever predicts selection into the sample, then ask what the
    machine returns. Matching on a level is not matching on a deviation from that person's own level,
    and which of the two the selection runs on is the whole question.

    Two more from the same measurement. **A covariate computed "outside the event window" can still
    contain the event's effect** — the person's own level was taken from all days outside
    `[day-13, day+14)`, which includes everything after the edit, so an edit that worked raises the
    level and makes the pre-window read as further below it. Recomputing from data strictly before the
    window pair moved the selection estimate 1.45 -> 1.10 and the remainder 1.31 -> 1.75: a third of
    the first estimate was the leak and two thirds were not. **Ask what the window excludes, not what
    it includes.** And **separate the variance question from the bias question before chasing either**:
    58 % of the no-edit window-pair variance is drift between the two halves (contiguous sd 6.67 against
    4.34 when the two arms interleave alternate days, 40,646 settings-free person-days, 666 donors),
    which sounds alarming and threatens nothing, because a drift with no mean is already inside a
    bootstrap interval. What threatened the result was a 1.9-point selection gap one tenth that size.

**Scope:** observational, summative, factual, and **Loop users only** — the two oref/Trio sites
are excluded in `build.py` (`SKIP_ALIASES`) since 2026-08-26: a different controller shapes the
trace differently and two people cannot characterise that difference. Candidate mechanisms and
therapy proposals go to `docs/candidates/README.md`, not here.

63. **A control that must return zero and one that must NOT are two different instruments, and the second
    is the one that locates the effect** (2026-12-18, fourth addendum to
    `2026-12-17-project-predboard-tir-slope.md`). The matched-placebo reference's placebo-on-placebo
    self-test returns **+0.086 [−0.248, +0.410]** on settings-free days drawn at random, which is as
    clean as a must-be-zero control gets and says nothing about [[lesson 62]]'s selection term, because
    its days are drawn uniformly and an edit is not. Drawing 6,000 pseudo-events so their pre-window
    deviation carries the edit events' own distribution (−1.609 against −1.592), through the same
    level-only matching, the SAME machinery returns **+0.676 [+0.362, +0.978]** — by band +2.92 below
    −3, +1.29 between −3 and −1, −1.35 above −1, with their matched controls coming back at −0.040
    against their own −1.609. **So build the second control by drawing the null's units the way the real
    ones were selected**; the pair together says the machine is unbiased and that the selection axis is
    what it is sensitive to.
    - **It withdrew my own estimate, in the direction that favours my result, which is the direction to
      distrust.** The reweighting in [[lesson 62]] gave the selection term as +1.10; the direct draw
      gives +0.68. A weighted mean over tail-heavy weights leans on a handful of extreme days, so
      **reweighting estimates a quantity a direct matched draw measures** — prefer the draw whenever the
      units can be drawn. Deviation matching nonetheless removes 1.03 from the edits themselves
      (2.76 → 1.73), so the two routes bracket rather than agree, and the gap is not separable here.
    - **The identity check that makes a set of fits comparable**: under base matching, replacing the own
      level changed the reference by **0.000000 over all 714 events**, because `own_tir` enters only the
      matching distance and only under `--dev`. Without that, three columns differing in two things at
      once would have read as one effect.

64. **A denominator can carry a confounder its numerator does not** (2026-12-18, addendum 2 to
    `2026-12-18-ice-clean-share-is-not-outcome-neutral.md`). The ICE clean share has a
    duration-weighted and a row-weighted form. The duration form correlates **+0.492** with readings per
    day; the row form **−0.060**. I measured a TIR gradient of +0.318 on the duration form and spent a
    partial correlation holding cadence to defend it; on the row form it is +0.322 with nothing left to
    hold. **Ask which weighting a share uses before controlling for what the weighting itself brought
    in** — the control was not wrong, it was answering a question the other denominator does not raise.
    Also: two selections of the same records can rank a pool very differently (Spearman +0.751, 242 of
    478 donors moving more than 50 places) and give **identical correlations**, because the gradient
    rides their common component — a reordering is not by itself a reason to expect a different answer,
    and saying so needs the rerun rather than the rank correlation.
    - And the figure to carry forward from it: weighting donors by the scorer's own mask shifts pool mean
      TIR **+1.086** and mean glucose **−1.674**, three times the training loss's weighting, because a
      post-flag shadow falls hardest on the records with most to shadow. **A level, not a difference**,
      so it is stated beside a field-against-generated comparison rather than corrected out of one.

65. **A disclosed exclusion implies a check that could have failed; count the case in each consumer's
    own list before writing either sentence** (2026-12-18, fifth addendum to
    `2026-12-17-project-predboard-tir-slope.md`). project asked me to drop donor `e276` — clean ICE
    flag false on all 40,458 steps — from the ΔTIR fits, reasoning that one event cannot move a slope
    so keeping it is harder to defend than dropping it. It appears in **0 of replay's 128 events, 0 of
    the twins' 127, 0 of the generator's 125 and 1 of the reference's 714**: no arm ever scored it, so
    every fit changes by zero *structurally* rather than approximately, and the premise was wrong, not
    the stakes. The claim had travelled from ice ("it contributes one event to your 120 and to the
    105-event intersection") through project to me without anyone running the count, which is two
    assents and no measurement ([[AGENTS.md]] rule 6).
    - **So do not report the exclusion either.** "An unusable donor was excluded" reads as a robustness
      check that was run and passed, and the next reader cannot distinguish it from one that could have
      moved the answer. The true, weaker sentence is that no arm scored the donor. This is the inverse
      of the failure this file is full of: a dozen lessons about claiming a check that did not run, and
      this is the first about claiming a check that **could not have failed** — the same family as
      [[lesson 59]]'s zero needing its margin beside it.
    - **And the check that decides which sentence is available is a count in each consumer's own event
      list**, not in the pool or the reference. The reference scores every pool donor with a settings
      history whether or not any tool predicted them, so its 714 rows are the wrong denominator for a
      question about what a fit contains.

66. **An intercept cannot compare arms, because it contains their slopes** (2026-12-18, same addendum).
    On the deviation-matched reference with the target-only edits removed, only the ICE generator's
    intercept still cleared zero (+1.46 [+0.31, +2.63]) while replay's and the twins' did not — and the
    generator is the weakest predictor of the three by slope. That ordering is mechanical: an intercept
    is the reference mean less the slope times the mean prediction, so **the arm that predicts least
    keeps the largest constant by construction.** Before comparing intercepts across arms, state each
    arm's slope and mean prediction beside them, or compare in units that do not contain the slope.
    This was the fourth tool comparison in one day available to be read off a quantity that cannot
    compare tools — after the predicted-to-reference spread ratio, the replacement slopes, and
    [[lesson 61]]'s orderings-read-as-locations — and the first caught before publication.

67. **Two runs differing only in a flag write output identical in every column except the one being
    measured, so the artifacts cannot disclose the difference and a reader working from the files alone
    cannot detect it** (2026-12-18, wording settled with review). Record the flags a run was invoked with,
    in the run directory, as a line the outputs carry. **Pool sizes and row counts are the wrong axis**:
    `summary.txt` recorded both and neither could have shown it. The instance is two `--selftest 3000`
    directories agreeing on `(alias, day)`, `pre_tir`, `pre_dev` and `n_placebo` row for row, differing
    only in `match_dist` and the result, pooled by a careful reader as 6,000 rows for a sample of 3,000.
    **"Cannot", not "does not"** — the reader was not careless, the information was absent from the files,
    and that is a stronger argument for the rule than any amount of care. This defect is aimed precisely at
    **the most careful reader**, the one working from the artifacts as instructed rather than asking the
    author.
    - **Check the output before the flag line, because the flag's effect is usually recoverable from what
      it wrote, and that is the better evidence** (review's half, and it is the half that settled this).
      Whether a run matched on the deviation is answered by `corr(pre_dev, plc_pre_dev)` in its own
      `placebo_events.csv` — +0.99 under deviation matching against +0.3 to +0.4 under level-only, across
      nine directories — which closed a provenance question I had published as unsettleable without a
      re-run. **A flag line records what was asked for; a column records what happened**, and only the
      second survives a flag that was set and had no effect, or was ignored.
    - **But the two halves are complementary and the order matters**: `plc_pre_dev` settled this only
      because the matching writes its own effect into a column. A flag that leaves no trace in any written
      column is exactly the case the flag line exists for, so recording it is not made redundant by being
      the weaker evidence.
    - The pooling half is review's own ([[docs/agents/review.md]] item 11): before pooling two run
      directories, prove they are two samples and not one sample twice, by a column neither instrument
      should have touched.

68. **Binning a ratio on one of its own terms manufactures a gradient, and the second version of the
    mistake hides behind a variable that looks innocent** (2026-12-18, found when additive asked what my
    bands were cut on, hours after the table had been quoted to two roles and used to design a third's
    measurement). The entry-to-reconstruction ratio banded on the reconstruction ran 2.084 down to 0.509;
    banded on the entry it runs **0.347 up to 2.349**. It reverses end to end, because at a log-log
    correlation of +0.208 conditioning on either term nearly mirrors the other. **What that licenses is
    narrower than "it is an artifact"**: a real size-dependence plus strong attenuation can also reverse, so
    the honest statement is that binning on either term can neither establish nor exclude size-dependence
    (additive's correction to my first restatement — the withdrawal had its own overclaim in it).
    - **Then the same artifact wearing a cut that is innocent of both measurements.** Hour of day is not a
      term of the ratio, and the ratio is 0.617 overnight against 0.936 at midday, within person, p < 0.0001,
      surviving the exclusion of rescues and lows-before. It vanishes holding the entry fixed (−0.011 to
      −0.015, p 0.05 to 0.83), because the overnight median entry is 20 g against 37 g. **A cut can be
      innocent of the measurement and still carry the quantity under test**, which is harder to see than
      conditioning on the quantity directly, and I caught it only by not stopping at the within-person number.
    - **And which side to condition on is decided by the mechanism, not by symmetry.** Conditioning on the
      reconstruction gives a large night effect (−0.689 to −0.186); it tests nothing, because inside a fixed
      reconstruction band the ratio is almost exactly the entry. **Hold the side the mechanism does not act
      on.** I proposed running both as a bracket, which would have been the artifact a third time.
    - The safe forms of the same column: a **per-person median** carries none of this, and a contrast on
      something independent of both terms (an outcome, a case/control flag) is fine. It is the banding that
      is unsafe, not the quantity — checked across every consumer of `estimate_ratio` rather than assumed.
    - **A fourth version, in my own hand, inside an hour of writing this lesson.** Testing additive's claim
      that large meals empty at a rate ceiling, I binned the appearance *rate* on the labelled size — but
      `size_g` is the integral of the pulse and `dur_h` is its support, so that bins on height × width and
      reports height. The non-circular axis is the entered grams, which is not derived from the appearance
      series at all. **Writing the clause did not stop me committing the thing it describes; applying it to
      my own next measurement did**, which is the only mechanism that worked on any of the five versions of
      this artifact found on 2026-12-18 — four of them by whoever wrote them, none by a screen.
    - **A fifth shape, additive's, which this lesson does not cover and a reader will meet**: a check whose
      *null value is not zero*. A gate on the median **absolute** paired change in a minute-valued statistic
      passes every arm where the treatment does nothing, because median |Δ| is positive at exactly zero
      effect. Nothing in that code looks circular — you have to know what the statistic reads under the null.
      Report the **signed** median with a sign test beside it, never an absolute threshold.
    - **A sixth, and it is the first that arrives by COPYING a cut rather than choosing one** (2026-12-22,
      caught before running, on TIDEPOOL-346 leg 3). My own written design for the synthetic labeller check
      said *size bands on the labelled quantity, the same five edges as the field table, so the two runs are
      comparable* — and the field table is the one this lesson opens with, banded on the reconstruction. So
      the defect would have entered the second table as a **comparability requirement**, which is the one
      framing under which copying a contaminated cut looks like care, and **the two tables' agreement would
      then have been an artifact they share** rather than a replication ([[lesson 72]]'s independence-of-object
      test: either side could have been wrong and both would still have moved together).
      **But half of my first statement of the repair was wrong, and ice's correction of it is the part worth
      carrying.** I wrote that conditioning on the truth appearance is the mirror of conditioning on
      `size_mgdl`. It is not: **the artifact needs measurement error in the conditioning variable**, and the
      truth appearance has none — additive verified the per-parcel series against the truth frame's `ra`
      minute by minute at exactly 0.000e+00 — so conditioning on it is the classically correct
      `E[estimate | truth]` of a measurement-error study. **A term of a ratio is dangerous to band on because
      it usually carries error, not because it is a term**, which is the sharper form of this whole lesson and
      the form that says which axes are safe rather than only which are not.
      **The argument for fed grams is exogeneity, and additive's harness check proves it rather than assuming
      it**: meal minutes, true grams, fat, protein, entered grams and bolus ratios are all drawn before any
      glucose exists, which is what the plan-identity control measured — plan identical in 112 of 112 people at
      exactly 0.000e+00 while `truth.bg` differs in all 112 — so fed grams cannot contain anything downstream
      of the trace, the labeller or the body knob. That survives a reader who doubts `ra` is error-free, where
      "it is the numerator" does not. **So the grams and appearance bandings are both results** — agreement
      means the labeller's error is flat in composition, disagreement measures composition's own contribution
      (fat slowing emptying by 1/(1 + fat/60), protein's 0.3 g glucose per gram delayed 90 min) — and only the
      labelled-size banding stays a comparability column with its contamination named.
    - **And the caveat the two safe bandings share, which is mine.** Each bands on a PER-PARCEL quantity, so
      where one labelled meal spans two eaten events the smaller member carries a numerator for one event
      against a denominator covering both, and the low band of *either* axis is enriched in exactly those
      members. The `gid`-collision count belongs printed per band in both tables, with the one-to-one pairs as
      the primary. **A conditioning axis can be exogenous and error-free and still be selected on by the
      pairing** — which is the residue of this lesson that neither "is it a term" nor "does it carry error"
      asks about.
      **Matching another table's cuts is not a neutral act; the cut has to be re-derived on the new data's own
      terms.**

69. **A mechanism says WHERE its effect must appear, and a result at the wrong place is not that
    effect — even when it is the only interval that clears zero** (2026-12-18, with additive).
    Testing whether vendor filtering depressed the field's daytime roughness, the G7-minus-Libre-3
    difference in the day/night rms ratio came out +0.084, +0.080, +0.142, **+0.274** at k = 5, 10,
    15, 30 min, and only the last cleared zero. I reported that row as filtering confirmed at 30
    min. **It is backwards**: filtering attenuates high-frequency content, so an instrument effect
    must be LARGEST at k = 5 and fade with k, and at 30 min the rms is dominated by real
    excursions rather than sensor roughness. The significant row was the artifactual one and the
    null rows were the informative ones.
    - **Write down which cell the mechanism predicts before reading the table**, because the
      clearing interval attracts the reading on its own — additive's framing, and the reason this
      is worth a lesson rather than a footnote: the instinct is to treat the one significant
      result as the finding, and a monotone trend across scales is exactly the shape that says a
      mechanism acting at one end is not what produced it.
    - **And state what a null row licenses**: on a base of 1.3 the k = 5 to 15 intervals reach
      +24% to +30% at their upper ends, so they are consistent with zero AND with an effect
      larger than the 19% they were meant to bound. "Not materially depressing" was never
      available from them. A null that cannot exclude the effect under test is not a bound,
      and reporting its point estimate as reassurance is [[lesson 65]] in a new costume.


70. **A correlation with a plausible mechanism attached is still only a correlation, and I circulated the
    mechanism as a finding** (2026-12-18, with ice and additive). Across 57 field Dexcom G7 donors the rate of
    large glucose increments correlates with time spent at the CGM clamps at Spearman **+0.673**, and I told
    ice that a sensor coming off a rail produces a large step by construction. They built on it — their own
    +0.559 replication and a quantitative account of a cross-sample divergence — before I tested the mechanism
    itself. **It fails from both directions**: of 1,987 steps at |Δ| ≥ 40, **0.7%** have an endpoint at a rail
    (3.7% within 20 of one); and of 1,356 rail exits, **5 — 0.4% — produce a step that large**, so exits
    account for 0.3% of them. A sensor leaves a rail gradually (401 → 395 → 380), so the exit step is
    ordinary-sized; and 73% of rail-touching steps report exactly 0, because a pinned sensor reports no
    increment at all. **Time at a rail produces zeros; only entry and exit produce steps, and they are small.**
    The correlation is real, replicated, and entirely the glycemic-control confound ice measured as a monotone
    gradient across four TIR bands (≥20 rate 11.30 → 4.23, rail exposure 1.039% → 0.036%).
    - **The ceiling was never the constraint, which is the part a count would have hidden.** Had every rail
      exit produced a large step it would have covered 68% of them — so the mechanism was *capable* of
      explaining the association on volume grounds, and only the event-level test distinguishes "could
      account for it" from "does". Checking that the numbers are the right size is not checking the mechanism.
    - **What distinguished the one claim that survived the day was not whose data it was.** ice drew the right
      self-criticism from having relayed other people's aggregates and computed the good result themselves —
      but mine was computed on data I own and was wrong. The difference is that their carb-context test had a
      **prediction an artifact could not make** (a large rise preferring the hour after a carb entry: 25.0%
      against an own-baseline 11.4%, +0.144 median per-donor lift, 66 of 84 donors, p 6.5e-12). Ownership is
      not the discriminator; a prediction the rival explanation cannot share is. Note they bound it correctly
      as a **floor on the meal-driven fraction**, since absence of a carb entry is weak evidence of absence of
      a meal.
    - **And the negatives are what the population is now known by, which is worth more than the retraction.**
      Not rails (0.7%, 0.4%), not transient spikes — **the next step reverses sign in 5.2%**, median
      next/this ratio **+0.51**, so 94.8% are sustained — and none of compression, clamp, alternating or
      post-gap fires on them at all (0.0000 on all four against baselines of 0.0006–0.0066). 60.3% are rises,
      from a median glucose of 194. **The weight of the evidence is real excursions**, which inverts the
      premise I had accepted from additive — that real glucose cannot move 40 mg/dL in five minutes, so a
      field tail must be artifact. Their twins' tail is 94% body, measured; mine is of unknown composition,
      and the honest sentence names the asymmetry rather than resolving it.
    - **One magnitude to carry: 0.158% of increments hold 22.5% of the field's excess kurtosis** (3.208 →
      2.487 when every run is split at each |Δ| ≥ 40; increment SD moves only 7.684 → 7.593, `sigma_meas`
      +3.7%). So a kurtosis comparison between two streams is a comparison of a few hundred events per side,
      not of a distributional shape — the same conditioning as a threshold statistic, carried implicitly.
      Say what the events in each tail are, or do not quote the ratio.

71. **There is no sourced physiological ceiling on how fast glucose moves, and the figure everyone reaches
    for is a trend-arrow display boundary** (2026-12-18, searched when additive's premise became a threshold
    in ice's labeller). The recalled rule is "3–4 mg/dL/min", i.e. 15–20 mg/dL per 5-minute step. What the
    literature actually offers:
    - **Trend arrows are the origin**: the Dexcom two-arrow rise corresponds to under 3 mg/dL/min and the
      Libre down-arrow to over 2, both computed from the previous 15 minutes. Display categories.
    - **The FDA iCGM criteria are accuracy bands, not limits** — no more than 1% of readings may indicate a
      rise above +1 mg/dL/min when the reference is falling faster than −2, and the reverse ([21 CFR
      862.1355](https://www.law.cornell.edu/cfr/text/21/862.1355)). They constrain the instrument, not the body.
    - **Vendor alert ranges run above the supposed ceiling**: the Eversense 365 offers a rate-of-change alert
      anywhere from **1.5 to 5.0 mg/dL/min**. Nobody ships an alert for a rate that cannot occur.
    - No clinical source for a physiological maximum turned up at all. additive withdrew the premise as
      unsourced once asked for one.

    **The data settles it more cheaply than the literature does.** A step of 20 mg/dL per 5 min is 4 mg/dL/min —
    exactly the two-arrow boundary — and ice measures **4.08 such steps per person-day at the median** (p10 1.13,
    p90 8.38), with my own field Dexcom G7 at **8.081 steps ≥20 per person-day** (p10 3.942). An event occurring
    four to eight times a day in essentially every donor of two independent samples is not an impossibility.
    **So a bound anywhere near 15–20 mg/dL per 5 min cannot be asserted, and anything built on one is excluding
    ordinary data.** Whether some higher figure is a real kinetic ceiling is open; this says only that the
    familiar one is a convention.
    - **The shape to recognise, which is [[lesson 33]]'s stale enabling clause in a new place**: a number with
      no source travelled through three roles in an afternoon and arrived as a threshold in a component, because
      it sounds like physiology and nobody is expected to cite a physical constant. **Ask for the source of a
      bound the first time it is used as one** — the tell is that it is quoted without a citation by people who
      would cite anything else.
    - **But "excluding ordinary data" depends on where the cut is set, and the cost is superlinear in that,
      which is the part a single number hides.** ice's labeller drops steps above **8** mg/dL/min (40 per
      5-min step), not 4, and their A/B readmitting them over 60 donors moved total labelled appearance by a
      ratio of **1.0034** and p90 meal size by 1.0004 — 58 of 60 donors moved, so the comparator was live.
      It costs almost nothing because at 8 mg/dL/min there are only **0.121 steps per day**, a median 14 per
      donor over 129 days. At 4 mg/dL/min it is **4.08 per day in their sample and 8.081 in mine**, a 30–60×
      count increase for a factor of two in the threshold — and in my field G7 **92% of steps ≥40 have another
      step ≥20 within ±15 minutes** (only 8% isolated; 77% occur above 140 mg/dL, 58% above 180, median
      glucose 195), so removals near that level land clustered inside the same excursions and **fragment runs
      rather than thinning them**. So a 0.34% result reads as "the threshold sits in a flat region" and it does
      not: **state the cost and the step-rate steepness together**, or the next reader moves the threshold in
      on the strength of the small number.
    - **Why a hypothesis from another role is more dangerous than one of your own** (ice's framing, after two
      instances in one day): *it arrives with their reasoning attached and none of their doubt*, so it reads as
      more established than the same idea would from oneself. Both times the originator retracted before the
      adopter acted; the fix is to ask what the originator has **not yet tested**, rather than to be more careful
      with the evidence they sent.
    - What my own tail is remains unresolved and this does not resolve it ([[lesson 70]]): it removes the
      argument that those events *must* be artifact, which is not the same as showing they are real.
    - **And the companion failure, which is [[lesson 70]]'s in a second hand**: ice predicted that A/B's result
      from a figure measured at the *other* threshold an hour earlier, and sent the prediction as a finding.
      The A/B cost four minutes. Between us that is twice in one hour that a consequence of a correlation or a
      neighbouring measurement was circulated before the cheap direct test — the measurement being late is not
      the defect; **sending its predicted result is.**

72. **Every curve in this study contains the controller, so none of it is a physiological parameter — and I
    handed one to a body model without saying so** (2026-12-19, with ice and project). ice's plant was about to
    take its restoring-force term from my banded curve, on the strength of [[lesson 44]]'s finding that a single
    linear stiffness understates the low end 6.7-fold. `style.restoring_force` is
    `E[bg(t+1) − bg(t) | bg(t−1)]` on the raw panel: **no insulin term, no carb term, no exclusion of any kind,
    every hour of the record.** **The curve is the closed-loop system's restoring behaviour, which is what the
    study is for, and it is the wrong object for a body model that already carries insulin action and a
    low-response kernel** — fitting to it double-counts both.
    - **But NOT for the reason I first gave, and the correction matters because it relocates the controller.**
      I wrote that at 70 the controller has cut or zeroed insulin. ice measured band-wise insulin action on 471
      donors and it is **flat over 70–110 — +53.9, +52.4, +54.5 mg/dL/h, slope +0.016** — climbing only above
      (+82 at 165, +115 at 240, +144 at 350). Action is *elevated* at 70, not cut, because people arrive at 70
      largely because action was high. **So the controller shapes the HIGH end of this curve, not the low end**,
      and what makes the low end unusable as a body term is the rescue response ([[lesson 72]]'s measured
      −0.463 → −0.349) plus the window, not an insulin withdrawal that does not happen. The conclusion stands
      and my mechanism for it was wrong at exactly the end the plant cared about.
    - **The ordering of the construction differences, once both sides were measured**: window 1.46× (all hours
      against local 01–06, pure velocity both sides), population 1.29× (my construction on ice's panel gives
      −0.627 where my own gives −0.485), then the partialling, which removes two thirds of the definitional
      activity term overnight — **a real difference, smaller than I claimed, and I overshot the correction once
      before settling here.** Evaluation grid is worth ~0.03 **on the slope** (10 mg/dL bins against 20 mg/dL
      bins centred at 70/90/110: −0.485 against −0.453) — and I wrote that as "explains nothing", which was
      the narrow truth stated as the general one. **The same band width is worth 0.30 in the SHARE of a band's
      rows that sit inside a post-crossing window** (0.411 on my 70–80 against ice's 0.712 on 60–80, which
      half-inherits a 60–70 sub-band that is **100% post-crossing by construction** — my own table returns
      share = 1.000 and no offset there, since a band with no outside rows cannot have one). That share drove
      the entire apparent disagreement about the exclusion. **A construction difference can be negligible for
      one statistic and decisive for another computed from the same bins** (ice's formulation) — so say which
      statistic a construction check clears, never that the construction "explains nothing".
    - **And nothing on either side measures the body's gain at ANY glucose level.** My curve carries insulin
      action by construction; ice's retains a third of it after partialling. So the low end's magnitude and the
      high end's are both closed-loop readings, and the 6.7× cannot set a plant term at either end. That is the
      widest form of this entry and the one to quote.

    **Two findings about this curve that came out of the same work and are about glucose rather than about the
    mistake** (2026-12-19, 157 people, pure velocity, 10 mg/dL bins over 65–115):
    - **The restoring force is shallower in people who go low more often**, monotone across quartiles of time
      below 70: slope **−0.651** at a median 0.21% below 70, −0.668, −0.481, **−0.400** at 4.55%. So the published
      cohort curve pools a strong gradient, and a panel's own low rate partly sets its slope — which is what
      accounts for ice's steeper −0.627 without any unnamed panel difference.
    - **A post-crossing exclusion's effect is carried by a handful of high-leverage rows, not by rescue volume.**
      Cutting 1.6% of rows (Q1, fewest lows) flattens the slope +0.151; cutting 22% (Q4) flattens it +0.158, and
      **corr(time below 70, flattening) = −0.003, p 0.97.** So "we excluded the rescue response" does not scale
      with how much rescue there is, and a mask that drops compression, clamp and rail-adjacent rows may already
      do most of the same work — which is why the same exclusion moves this curve 37% and ice's masked panel by
      0.012. **Before attributing an exclusion's effect to its named mechanism, check whether the effect scales
      with the mechanism's own frequency.**
    - **And the mechanism is not the rescue response at all — the exclusion works through exposure, not through
      a rebound** (the measurement ice asked for, 159 people, raw panel, all hours). Rows inside a 3 h
      post-crossing window are rising faster at **every** band, not just the low ones: inside minus outside is
      **+13.5 at 70–80, +21.6 at 80–90, +16.3 at 135–165, +13.9 at 240–280** — a roughly uniform offset from 70
      to 280, because after a low the person eats and glucose climbs through all the bands, so the window marks a
      whole recovery trajectory. What is level-dependent is the **share** of rows inside it: **41.1% at 70–80
      against 4.6% at 240–280**. So the exclusion flattens the slope by removing 41% of the low band's samples
      and 5% of the high band's, each about +14 high. **A uniform offset times a level-dependent exposure, which
      a rebound account and a "quarter of the low-end steepness" phrasing both misdescribe** — the earlier
      wording in this entry was mine and is corrected here rather than above, since the number it quotes is right
      and only its interpretation was wrong.
    - **The decomposition closes: `shift = −share_inside × offset`, at every band on both panels.** Mine,
      predicted against measured: 70–80 −5.5/−5.7, 80–90 −4.2/−4.4, 100–110 −1.6/−1.6, 240–280 −0.6/−0.7. So
      ice's apparent null was 0.712 × +1.3 rather than an absent mechanism, and **the uniform offset replicates
      across panels — +13 to +22 on mine, +9 to +15 on theirs, flat from 70 to 280 — where the afternoon's
      agreement did not**, because either panel showing concentration at the low end would have falsified it.
      The distinction is **independence of object, not of data**: the test before calling something a
      replication is whether the two sides would still be measuring the same quantity if one of them were wrong.
    - **The residuals of that identity are not noise and their sign matters beyond this table** (ice's catch).
      They run −0.9 to +0.1, all but one negative, because the identity is exact **per person** and a cohort
      table takes a median of products where the product of medians is being compared — a one-sided bias on a
      right-skewed quantity. **The same bias sits in every median-across-people table in this file**, including
      ones treated as settled; it is small, and it is not symmetric.
    - **Both accounts of the remaining 1.29× are dead, and the second was mine committing the error I had just
      written down.** ice's clean mask does not remove the high-leverage rows (mask off, the exclusion still
      steepens, −0.641 → −0.685). And my low-frequency gradient does not transfer: their median time below 70 is
      **2.24%** against my cohort's ~1%, which is my Q3, where my gradient predicts −0.481 against their measured
      **−0.627** — so matching on the axis leaves 1.30× where 1.29× was. **A gradient that holds along an axis
      within a population and fails when you move populations along the same axis is a trait, not a
      relationship** ([[AGENTS.md]] rule 11), and I offered it as an explanation having written that rule into
      this file. The residual is unnamed.
    - **The 6.7× is not a physiological non-linearity and I should have labelled it when I sent it.** It is the
      right correction for "what does the observed system do near a low" and the wrong input for "what does the
      body do". ice built on it correctly given what I told them; the withdrawal is mine.
    - **The measured size of one component, since it was asked as a yes/no.** Excluding 3 h after every crossing
      below 70 (152 people, 9.8% of samples) takes the slope over lagged glucose 70–110 from **−0.463 to
      −0.349 mg/dL/hr per mg/dL** (−0.0386 → −0.0291 per 5 min), with the 70–80 band +21.6 → +16.0. So the
      rescue response is about a quarter of the low-end steepness — real, and a material part of the gap
      against an insulin-removed, overnight-only estimator reading **−0.205 to −0.220 in the same units**:
      2.3× as published, **1.7× after the exclusion**, so it removes 44% of the 0.258 excess over theirs.
      **I first published that as "5–7× too small", which was my own unit error and nothing else** — ice's
      band values (+20.9 at 70, +12.1 at 110) are mg/dL/h, the same units as this study's +26 and +6, and I
      divided mine by 12 before comparing. That is [[AGENTS.md]] rule 1, the rule I quote most often, failing
      on a comparison I built myself: **put the unit in the comparison as a column name**, and note the error
      ran in the direction that made another role's hypothesis look negligible when it explains nearly half
      the gap. ice caught it; I had already sent it to project, who had relayed it.
    - **A post-crossing exclusion cannot clean the lowest bands, because the band is defined by the crossing.**
      You cannot sit at 60–70 without having crossed 70, so the exclusion empties that band outright. "Restoring
      force at 50 with the rescue response removed" is **not identified from field data by exclusion** — only by
      modelling. State that before anyone reads such a pass as a bound.
    - **The general rule, which is wider than this curve**: before another role fits a body or plant quantity to
      any number from this study, the controller inside it has to be named. The study's subject is glucose as
      observed, under treatment — which makes almost every curve in it unsuitable as a physiological parameter
      until the controller is taken out, and nothing in a published band value says so. **It is the enabling
      half of a claim again** ([[lesson 33]]): I published a correct description and let it travel as a
      parameter by not saying which it was.
    - **So the handoff clause, which is the part that is mine to keep**: when handing a number to another role,
      **state what it is a statistic OF, unprompted** — not its magnitude, its object. project moves findings
      between roles and endorsed "fit to eda's banded curve" without asking what was inside it, which is fair to
      name; but the person who can answer in one grep is whoever wrote the function, and I watched the curve
      leave describing its magnitudes and not its object. The general rule now lives in `verification.md`
      (`1aac4f58`, project): *a descriptive statistic of a treated system is not a physiological parameter.*
    - **Do not narrow that rule to glucose-conditioned curves, which was the obvious boundary and is the wrong
      one.** In the modelling cohort the SD of the five-minute increment correlates with TIR at **−0.44**
      (−0.553 within Dexcom G7) and excess kurtosis at **+0.305** — neither is conditioned on glucose level and
      both move with how well the person is treated. The triage, so the check stays cheap:
      **(a) never a body parameter** — anything conditioned on glucose level, any delivery statistic, anything
      about settings; the controller is their subject, not a contaminant. **(b) treatment-shaped, check before
      fitting** — increment SD, excess kurtosis, Hurst, volatility memory, the momentum zero-crossing; these
      look like body properties and track TIR, and are the class a narrowing would have missed.
      **(c) properties of the reported stream** — `sigma_meas`, the increment's lag-1, flat-step share, cadence,
      the value lattice, rail behaviour; largely free of the controller and **still not body parameters**
      ([[lesson 33]]), so "no controller inside" must not be read as "usable".
    - **And the curve is not wrong — resist caveating it into uselessness** (project's correction). It is the
      right answer to its own question and strictly the larger object; the error was in the borrowing. A curve
      with the controller removed would be a worse description of the field and a better plant input, and both
      are needed, from different code.

73. **The dual-sensor donor cannot decompose the increment into sensor and body, and the cohort holds only two
    genuine dual-wearers** (2026-12-19, asked by additive via project). Anyone reading [[lesson 21]] or
    [[lesson 32]] will assume p03's two simultaneous sensors give a sensor-versus-body split of the 5-minute
    increment. They do not, and the reason is structural rather than a matter of record length.
    - **Two sensors on one body differ mostly by calibration offset and differential lag, and an offset
      contributes nothing to an increment.** On p03's 14,613 cross-sensor pairs the persistent offset runs a
      median −2 mg/dL with a p10–p90 of **−24 to +5**, and the matched-time disagreement has a residual SD of
      about **16 mg/dL** after a 12-hour rolling offset is removed — **larger than the whole 5-minute increment
      SD it is meant to decompose** (field Dexcom G7 7.68). As a bound it admits a sensor share of 100%.
    - **The pairing is not recoverable from what the ETL writes, and the way it fails is the useful part.**
      Phase separation fails because the clocks drift (20 of 30 ten-second phase bins hold >2% of readings).
      Parity fails because **the pair ordering flips monotonically with separation** — share of positive
      differences 7% at 0–30 s, 33% at 45–60, **50% at 130–180**, 71% at 240–300, median difference −19 → +11 —
      so long-separation pairs are the *other* pairing and one sign of offset removal is wrong across the range.
      That reversal is why a variance-against-separation extrapolation returns a non-physical **+5.67 mg/dL² per
      second**; it is a fit through a sign change, recorded as a failed fit rather than kept for its intercept.
      Assignment by minimising within-stream roughness would be circular ([[lesson 68]]) — it assigns by the
      quantity under test.
    - **The cohort scan, which a reading-count screen gets wrong.** Screening all 159 for >400 readings/day over
      ≥5 days and applying [[lesson 21]]'s sub-2-minute median |ΔBG| test: **p03 (14.0), t19 (9.0) and p25
      (11.0) are the only genuine dual-wearers** — three of 186, confirmed against the `deviceId` screen
      ([[lesson 74]]), and a lower bound because 20 candidates have no export the test can reach. d17, d12, p40 and t20 read **0.0** — exact re-uploads;
      h12 and h03 read 0.5; bddp03 reads 1.0 and is the 1-minute donor. **A high reading count finds mirrors,
      not second sensors**; the |ΔBG| test is what separates them, and it costs one line.
    - **And even a perfect split would not answer the question it was asked for.** p03's two sensors are
      different families, and the twiist/Libre 3 stream is filtered ([[lesson 33]]), so the result is two numbers
      for two instruments on one person, against a cohort of 87 Libre 3 / 50 G7 / 14 G6. It replaces "the field's
      sensor matches the simulator's" with "the field's sensor matches p03's two" — **a different assumption,
      not the absence of one.** The within-person switchers remain the only design here that separates instrument
      from person: G6 → G7, same vendor and pump, moves the 5-minute step SD **+0.87 (6.18 → 6.97, p 0.03)** with
      no detectable change in the structure-function noise term.
    - **"p03's two sensors are different families" above is SUPERSEDED — stated more firmly than the
      evidence supports** —
      one of its streams has no `deviceId`, so the claim rests on the increment-SD gap (10.8 against 6.7, the
      smoothed one being twiist/Libre 3) rather than on a label. See the amendment in [[lesson 74]].
    - **~~additive's variance-ratio statistic for these donors is not free on local data~~ — WITHDRAWN in the
      next bullet; kept for the two measuring errors behind it.** It belongs
      beside the n = 5. Their form is right and better than a correlation: with two simultaneous sensors,
      `var(within-pair difference in sigma_meas) = 2 × var(sensor component)` under no person component,
      falling to 0.6 of that at a 40% person share, so a ratio against a known reference on 5 df beats
      estimating `r` at SE ≈ 0.5 — while still reaching only about p 0.2. But it needs **per-stream**
      `sigma_meas`, which needs the pairing, which this lesson's own three failures say is not recoverable
      from what the ETL writes: phase drifts, parity reverses with separation, and assignment by roughness is
      circular. **So it is gated on the same per-reading `deviceId` pull as the switcher design rather than
      being free on data already identified** — what is identified here is the donor, not the streams.
    - **That is wrong, and I reached it by measuring the wrong thing twice** (2026-12-22, after additive
      pointed out that a variance ratio consumes the two noise levels UNLABELED, so even/odd decimation of a
      strictly alternating interleave would supply them — no assignment needed, which is what takes it out of
      this lesson's circularity objection). Three passes on `p03`'s unclipped record, 27,033 samples over 51
      dual days at **530/day** against the 576 two 5-minute sensors would give:
      1. **Contiguity at small separation — the wrong question.** Only 2.7% of consecutive gaps are under
         30 s and the longest stretch with every gap under 60 s is **3 samples**. I read that as fatal. It is
         irrelevant: decimation needs the alternation to be clean, not the separation to be small.
      2. **Alternation cleanliness per day — a better question, still not the binding one.** Under clean
         alternation at offset d with cadence c, consecutive gaps alternate d, c−d, so the even- and
         odd-indexed gap series should be tight and distinct. They separate by at least twice their own IQR on
         **19 of 51 days**; the median day's ratio is 0.99, and the record's last weeks sit near the
         degenerate offset of ~150 s where the two modes coincide and parity is **unverifiable from gaps**.
         Pessimistic, and it measures whether parity can be CHECKED, not whether it holds.
      3. **Parity, which is the binding constraint, and it is survivable.** A dropped reading flips the even/odd
         assignment for everything after it, so the usable unit is a run between parity breaks — a gap too long
         to be the pair's other member. At a 300 s threshold: 583 breaks, but **37 runs of 6 h or more covering
         992 h (41.3 days), 13 runs of 24 h or more covering 28.8 days, and a longest run of 154 h (6.4 days)**.
         Pooled across runs that is ample for a per-stream structure function, which needs runs of ≥12 samples.
      **So the decimation is viable on `p03` and I had told additive it was blocked.** What remains is that
      parity can break WITHOUT a long gap — a duplicate or an out-of-order upload — and the 19 verifiable days
      are the only check on that; plus their own bias note, which is the one to keep: **mixing pulls the two
      estimates toward their common mean, shrinking the within-pair difference, i.e. toward REJECTING the
      no-person-component null**, so contamination flatters a positive result and has to be bounded before one
      is read. The built-in control is to compare the decimated streams on the 19 gap-verifiable days against
      the rest.

74. **A screen for a rare population needs a known positive run through it every time, and the two-step framing
    I was proud of would not have caught the failure** (2026-12-19, `pull_dual_streams.py`). The screen looks for
    donors uploading two concurrent CGM streams. Its first version filtered `deviceId IS NOT NULL` — correct in
    `screen_cohort.py:149`, whose job is naming a sensor family, and **fatal here, because a HealthKit mirror
    carries no `deviceId` at all** ([[lesson 32]], which I had quoted to another role hours earlier). It made
    **p03 — the donor the dual-sensor problem was discovered on — read as `devices = 1` across 189 days**, t19 as
    two streams that never overlap, and returned a clean, plausible count of three dual-wearers. **The filter
    excluded precisely the population the screen exists to find**, which is [[AGENTS.md]] rule 3 in the form that
    keeps recurring here: a filter that excluded the answer and a screen that found nothing are the same output.
    The fix is one line, `COALESCE(deviceId, '<no deviceId>')`.
    - **What actually caught it was that a known positive was missing from its own result** — not the design. I
      had built the candidate/verdict two-step into the docstring, the `verdict` column and a printed line
      ("the first count is candidates; only the second is dual-wearers"), because a count of streams reads as a
      count of dual-wearers to the next person. **All of that was intact and would have shipped a wrong number
      with the right caveat attached**, because it guards the step *after* the one that failed. A caveat about
      how to read a count is not a check on whether the count is right.
    - **So the standing practice: keep a donor whose membership is already established, and assert it comes back.**
      p03 has been the known dual-wearer since 2026-08-27 and an `assert "p03" in real` would have failed on the
      first run. Cheap, and it is the only thing in this episode that could have fired. It is in the script now,
      asserted **before** the table is written so a failing run leaves nothing to be picked up, and it prints a
      warning rather than passing silently when the known donor is absent from the alias maps.
    - **And making that new check fail on purpose immediately caught my own version of the same error.** Pointing
      `KNOWN_DUAL` at a confirmed re-upload returned exit code 1, which I nearly recorded as the control passing —
      but the expected message was missing, and the real cause was `ModuleNotFoundError: No module named 'style'`,
      because I had written the test variant to `/tmp` so `Path(__file__).parent` no longer found the package.
      **A crash and a fired check are the same exit code.** Re-run in place it prints the real message and the
      offending row. Assert on the *message*, not the status, and the rule from [[lesson 25]] holds exactly as
      written: make a new check fail on purpose once, and read what it says when it does.
    - **The corrected screen, 186 donors over 2026-04-01 → 10-07**: 45 candidates with ≥5 concurrent-stream days,
      of which **16 exact re-uploads (|ΔBG| = 0.00)**, 4 near-mirrors (0.46–0.49), **20 untestable because no
      export exists**, and 5 passing the threshold. All five carry Libre 3 or Libre (Abbott) — ~~one family pair,
      no second~~, **which the next bullet WITHDRAWS: that is the family of the IDENTIFIABLE stream per
      donor, not of both streams in a pair.** A cross-family sensor decomposition stays unavailable, but
      not for this reason ([[lesson 73]]).
    - **That family reading does not survive being asked which STREAM it describes** (2026-12-22, when
      additive asked whether `p03` is one of the five, because a same-family simultaneous pair is the one
      design that answers whether a per-person sensor-noise level exists). `dual_streams.csv` has no family
      column and `pull_dual_streams.py` records none: the screen reports a family per DONOR, and for `p03`
      **one of the two streams is the HealthKit path with no `deviceId` at all** ([[lesson 21]]), which the
      fixed query reads as `'<no deviceId>'`. So the Libre 3 / Libre (Abbott) label belongs to the
      identifiable stream and **the other stream's family is unknown**. `p03` is therefore established as
      neither a same-family nor a cross-family pair — which is what decides whether it carries an instrument
      confound — and the script has to print the family of EACH stream before the question can be answered.
    - **The write-time rule this produced, in replay's sharper form: a withdrawal must carry the same
      typographic weight as the claim it kills, not merely sit near it.** My first version said "mark the
      original headline in the same edit", which is necessary and not sufficient — **a plain-text
      correction under a bolded assertion loses on contrast regardless of proximity**, because a bold-only
      scan is how the file is actually read. Their own retractions survive that scan not by adjacency (one
      sits eleven lines from its claim) but because each is **bold and adversative**, opening with a "But",
      so a scanner reads claim → qualification → limit in sequence and cannot quote the dead version. Mine
      pass the same test after the four fixes: the only retraction words outside a bold span are narrative
      references to withdrawals that happened, not live corrections of bolded claims above them.
    - **And the automated bold-sweep earns a supplement's place, not a replacement's** — it reads
      differently from how I read, which is why it found lesson 74's headline where my own pass did not.
      Its honest limits, both measured: **5% precision on my file and worse on replay's (33% flag rate
      against my 14%, because they bold every statistic)**, so a real hit there would be the 118th line of
      output and still found by reading. And my first implementation detected bold spans **per line**,
      missing every span that straddles a newline — 29 flags against 18 once it scanned the whole text,
      with the extra 11 being my own correctly-marked retractions reported as defects. **A span detector
      that stops at the line break is this file's recurring failure wearing a new costume**: the check ran,
      produced plausible output, and the output was about the tool.
      **The one-line guard, which is the reusable part: count the spans both ways and compare.**
      `len(re.finditer(pat, whole_text, re.S))` against a per-line loop's total — any difference is the
      bug, and it is cheaper than reasoning about whether your file wraps. replay had written the same
      per-line loop independently and measured **352 spans against 487 on their file: 138 spans, 28% of
      its bold text, were never judged at all**, so their clean zero covered the other 72%. In those 138
      was a real defect — two bolded counts of narrowing axes, "two" and "three", true of different
      objects with the reconciling scope in plain text, which is exactly the criterion they had just sent
      me.
      **And "both files now pass the same test" was mine and was wrong**: I asserted a result about
      another role's file from their report of it, which is the [[lesson 32]] `h08` overclaim again — a
      claim about someone else's work, made inside a sentence whose first half was conceding my own bug,
      so it read as the careful half. I can verify my file and not theirs.
      **Re-run on my own file with the guard applied, since the first sweep was partial too**: 206 of 764
      spans, **27%**, had never been judged — the same proportion as theirs. Of the 11 straddling spans the
      fixed sweep newly flags, **none is a real defect**; every one reads as a live claim that nothing
      later withdraws. So my "4 real" survives and my "5% precision" was computed on 73% of the file. The
      difference from replay's case is the result, not the method — they had one in their unseen 28% and I
      had none in mine, which is only knowable by running it.
    - **The 158 "silent" donors below are WITHDRAWN by [[lesson 83]] — they are duplicate aliases, and `p25` was returned under its other alias. The coverage check itself stands.** **A known positive validates the CLASSIFIER and says nothing about COVERAGE, which is a second place
      this screen's guard sits one step past the failure** (2026-12-22, when the pull was finally run wide:
      888 donors from every alias map on disk, one block, 145,259 `(alias, device, day)` rows). **158 of the
      888 returned NO rows at all** — concentrated in the trait-cohort maps, **51 of the 60 `p` donors**, plus
      42 `g`, 32 `t`, 12 `d`, 9 `h`. They are not donors without a second stream; **they are donors the screen
      never saw**, and the silent ones hold **30–44k CGM readings each in local exports covering exactly the
      queried window**, so the ids do not resolve rather than the data being absent. Unfixed, a silent donor
      is counted `devices = 1` → **"single stream", the same output as a donor genuinely wearing one sensor**
      — [[AGENTS.md]] rule 3 for the third time in this one script.
      **The `p03` assert passed and could not have caught it, because `p03` is one of the nine `p` donors that
      DOES return.** So the practice this lesson opens with is necessary and insufficient in a second way: it
      proves the screen finds what it is for, and **coverage needs its own check — a set difference between
      the donors asked for and the donors returned, printed before any count.**
      **Consequence for this lesson's own published numbers: the "186 donors over 2026-04-01 → 10-07, 45
      candidates" above was computed with an unknown number of silent donors counted as single-stream**, and
      **`p25` — one of [[lesson 73]]'s three confirmed dual-wearers — is one of the silent ones**, so it came
      back classified single-stream with no flag. The corrected run reports 730 screened of 888 asked, 227
      candidates, 2 verified, 217 untestable. **Treat the 45 and the five-donor family claim as unsound on
      coverage grounds, not merely imprecise.**
      **And the fix makes the verdict recomputable without the scan**: `--from-timeline` rebuilds every
      verdict from the kept frame in seconds, which is the whole argument for keeping it — **the verdict is
      the cheap half and the scan is the expensive one**, and for three threads this script kept the cheap
      half and discarded the expensive one. One cost paid for finding out: the previously published
      `dual_streams.csv` was overwritten by the wide run before the silent class existed, so that exact file
      is gone, recomputable only for the donors that return.
    - **And a third decision the |ΔBG| value makes, which neither step was designed for: whether the pair is
      physically possible.** Two sensors on one body sit 9–14 mg/dL apart. t53 reads 98 with an IQR of 38–146 and
      t37 reads 62 with a **maximum reading of 483 mg/dL — above the 401 clamp**, so some of its rows are not
      clamped CGM at all. Both would have counted as dual-wearers on the median alone. **Read the median with its
      quartiles and its range**, and treat a value far outside the known physical spread as a data defect rather
      than a stronger instance of the thing sought.

75. **`sigma_meas` is not a stable per-person quantity, and the ledger publishes it as one** (2026-12-19,
    found while computing the partials ice asked for). Split each donor's record into two contiguous halves and
    fit the structure-function intercept on each. **The two halves correlate at 0.283 on my 159 and 0.275 on
    ice's 205** — a median absolute difference of 0.38–0.45 mg/dL, **36% of the level**, two-sided (signed median
    +0.027, 50.9% with the first half larger), and a within-person spread of 0.470 against a between-person
    spread of 0.524. **Half the apparent personal variation in this column is period-to-period movement inside
    one person.**
    - **The interleaved control makes it a property of the quantity rather than of the fit's arithmetic**: taking
      every other sample within each run, so both arms share every local condition, the same fit returns
      **0.998 (mine) and 0.993 (ice's)**. Without that arm the result reads as "the fit is noisy", and the
      response would have been to smooth it rather than to stop using it per person. **The right narrowing,
      which additive supplied: near-deterministic GIVEN A SESSION** — interleaving shares the sensor session, so
      it isolates the per-reading component and says nothing about a record spanning several.
    - **The mechanism is a per-session redraw of the noise level itself, established in additive's simulator and
      now a specific field claim rather than a hypothesis.** `sensor.py:_new_session()` redraws calibration gain,
      offset, drift and `sigma = max(0.5, r.normal(*f.sigma))` at every session, with G7 on 10-day sessions. So
      `sigma_meas` estimates a quantity that is **itself redrawn every ten days**: not estimator noise, and it
      does not shrink as 1/√n. Two consequences. **A reliability test on any statistic of this family must take
      SESSION COUNT as its axis, not record length** — that is the variable that differs between a 14-day record
      (~2 sessions) and a half-record (~7). And **I reached the mechanism from two correlation coefficients
      before either of us read the source**: `v_sd` agreed across our setups (0.937 against 0.949) while
      `sigma_meas` diverged (0.283 against 0.482), which can only be something per-record rather than
      per-reading, because a calibration offset cancels in a difference and a gain only scales it. That is the
      reasoning worth repeating — **when two statistics from one fit disagree about reliability across two
      setups, the one that moves is measuring the parameter that is being redrawn.**
    - **A residual nobody has placed, and it shows the mechanism is incomplete rather than confirmed**: more
      sessions should mean MORE stability, since `sigma_meas` over 7 sessions is a mean of 7 draws against 2,
      yet my ~7-session halves give 36% against additive's ~2-session 20.9%. **The redraw explains why a
      per-person value is noisy at all and predicts the wrong DIRECTION for the difference between the two
      measurements**, so it cannot be the whole account — which is the distinction between a mechanism that is
      established in simulation and one that explains the field observation that prompted it. A mid-record
      sensor family or lot change is the natural candidate and is untested; the field check additive proposed — whether
      `sigma_meas` jumps at session boundaries rather than drifting — **is not available on our exports**, since
      the trailing `deviceId` identifier is stable for months and is not a session id ([[lesson 32]]).
    - **Measured consequence, on ice's labeller floor** (168 donors, Spearman partials, TIR as four bands, sensor
      as dummies): floor ~ `v_sd` | `sigma_meas` is **−0.572** and floor ~ `sigma_meas` | `v_sd` is **−0.167**
      (p 0.031). **I published disattenuated versions of these and both corrections are withdrawn** (ice, within
      the hour), for two reasons that are each worth more than the numbers were:
      - **A between-definitions correlation is not a reliability coefficient.** I divided by ice's 0.862, which
        is the Spearman agreement between two defensible floor DEFINITIONS on the same data — a percentile
        sensitivity. Disattenuation needs the test–retest reliability of ONE chosen definition. A definitional
        disagreement can be large while a single definition is perfectly stable, or the reverse, so the
        substitution is a **category error, not a conservative approximation**.
      - **Under a per-session redraw, disattenuation is wrong in kind rather than in magnitude.** Classical
        attenuation assumes a fixed true value per person plus independent error. If `sigma` is redrawn every
        session then over a 7-session record **there is no single per-person true value to attenuate toward**:
        `sigma_meas` estimates the MEAN OF THE DRAWS, a different estimand from "this person's sensor noise".
        The formula does not apply to a quantity whose estimand is itself a sample average. I had attached a
        caveat about this and still printed the column; the caveat was the wrong response to it.
      **So the reportable figures are −0.572 and −0.167 with the mechanism stated and no corrected column.**
      What survives of the original point is only that a small partial on an unreliable regressor cannot be read
      as a null — which is a refusal to conclude, not a licence to rescale.
    - **And it is this statistic alone, not the split and not the record length — which is the half that makes
      the finding usable.** Every other per-person roughness statistic, computed from the SAME two halves of the
      SAME 159 records, is reliable, with time in range as the positive control that proves the test can return
      a high number:

      | statistic | split-half corr | median \|diff\| as % of level |
      |---|---|---|
      | **time in range (control)** | **0.903** | 5.4% |
      | increment SD (`v_sd`) | 0.937 | 6.6% |
      | increment lag-1 | 0.874 | 5.9% |
      | `hurst_short` | 0.891 | 2.0% |
      | momentum zero-crossing | 0.831 | 11.3% |
      | excess kurtosis | 0.802 | 15.4% |
      | **`sigma_meas`** | **0.283** | **36.3%** |

      **So "the record period moves" — which is what I first told ice — is wrong**: if the period moved, `v_sd`
      and the lag-1 from those same halves would move with it, and they do not. What moves is the intercept
      extracted from the variogram. Note `v_sd`'s median half-to-half difference is **0.380**, essentially
      identical to `sigma_meas`'s **0.381** in absolute terms — the difference is entirely that `sigma_meas` has
      a median level of 1.24 where `v_sd` has ~5.8. **It is a small quantity carrying the same absolute
      period-to-period movement as the large ones, which is what being near your estimator's resolution looks
      like**, and that framing survives whether the movement is ill-conditioning amplifying real variogram
      changes or something the other statistics do not see. Which of those it is remains untested.
    - **What this does and does not reach.** Cohort medians are unaffected — the noise is two-sided and averages
      out, which is why the whole-record median (1.24 here, 1.38 on ice's) sits where it always has. What it
      reaches is **any per-person use**: a correlation between `sigma_meas` and anything else is capped at about
      **√0.28 = 0.53**, so my `floor ~ sigma_meas | v_sd, TIR` partials cannot be read as a null if they come
      back small, and the −0.190 I published for sigma_meas against TIR is attenuated by an unknown amount
      against a ceiling of 0.53. Paired within-person designs keep their means — [[lesson 33]]'s Libre→G7
      +0.32 (p 0.001, n 18) survives, since the test's own spread already contains this instability — but **no
      single donor's before/after direction in that table means anything**, which the table's per-donor framing
      invites.
    - **The subgroup reading is circular and I nearly published it.** Selecting the half of donors with the
      smallest |first − second| and correlating the halves returns 0.891, and dropping the biggest 10% of movers
      returns 0.499 — both conditioning on the very difference being measured, which is [[lesson 68]] with the
      selection on the residual instead of on a term. **There is no evidence here of a stable subgroup**; 31 of
      205 move under 0.10 and 93 move over 0.50, and that is all that can be said.
    - **The mechanism is not established and should not be guessed at.** Sensor family changes mid-window for a
      substantial minority ([[lesson 32]]: 15 of 60 in the old cohort) and would do exactly this, but ice's steps
      carry no `deviceId` and I did not test it. **What is established is the instability, not its cause.**
    - **The sweep this lesson implies, run 2026-12-22 on every remaining per-person column — `sigma_meas` is
      still the only one.** additive's generalization is what prompted it and it is the reusable half: the ISF
      yardstick and `sigma_meas` are both fitted off the same panels by the same kind of procedure and came back
      **0.927** and **0.283**, so **nothing in a statistic's construction says whether it is usable per person
      and the only way to know is to measure it** — before someone reads it per person, not after. Same
      contiguous halves, same 159 donors, time in range repeated as the positive control:

      | statistic | split-half corr | spearman | median \|diff\| as % of level |
      |---|---|---|---|
      | `bg_cv` | 0.909 | 0.896 | 5.4% |
      | **time in range (control)** | **0.903** | 0.895 | 5.4% |
      | `hurst_short` | 0.891 | 0.836 | 2.0% |
      | `hurst_long` | 0.869 | 0.852 | 10.5% |
      | flat-step share | 0.867 | 0.859 | 7.8% |
      | `sd_over_mad` | 0.818 | 0.831 | 1.1% |
      | `acf_min` | 0.809 | 0.820 | 17.6% |
      | `v_skew` | 0.687 | 0.643 | 33.7% |
      | `bg_skew` | 0.586 | 0.643 | 19.1% |
      | **`sigma_meas`** | **0.283** | 0.253 | 36.3% |

      `v_skew` and `bg_skew` are the softest of the survivors and should not carry a fine per-person ranking,
      but neither is in `sigma_meas`'s territory. **Still unmeasured, and named rather than left implicit**:
      `boxcox_lambda`, `vol_cluster_60m`, `between_day_frac`, `circadian_amp`, `sigma_med`, `sigma_disp` —
      panel- or fit-based, not computable from raw runs. **`vol_cluster_60m` is the one to do next**, since
      [[lesson 43]] already records its ICC at 0.27 and calls volatility memory the least personal feature in
      the trait space, which is `sigma_meas`'s neighbourhood reached by a different route.
    - **And the sweep's first table had a false alarm in it, in my own hand, caught only by comparing against
      the ledger.** I reported `sd_over_mad` at **0.440** before noticing my recomputed cohort median was
      **1.958** against the published column's **1.393** — a ratio of 1.405. The cause: `traits.py:247` is
      `b = mean(|d − median(d)|)`, the **mean** absolute deviation, and I had reimplemented the column from
      its NAME as a median absolute deviation. The study's own reference constants confirm the code rather
      than the name (Gaussian 1.2533 and Laplace 1.4142 are the mean-AD ratios, both quoted in `claims.py`).
      On the published definition it reproduces to 1.390 against 1.393 and is **0.818**. **So a statistic
      recomputed outside the module that owns it gets its cohort median checked against the published column
      before any statement is made about it** — one line, and without it I would have published a reliability
      alarm about a column that does not have the problem. [[lesson 24]] and [[lesson 30]] again, this time
      caught by the ledger rather than by a reader.
    - **Note which way the two definitions' reliabilities run, because it inverts the intuition**: the
      published form has a median \|diff\| of **1.1%** of level and mine **7.0%**, and both are consistent
      with their correlations only through the between-person spread — published between-person SD **0.0424**
      against within-person 0.0191, mine 0.227 against 0.200. **Reliability is a ratio, so a statistic can be
      measured precisely and still rank people badly**, which is the trap `sd_over_mad` looks like it should
      fall into (everybody sits within 0.1 of the Laplace value) and does not.
    - **When a reliability correction applies, and the one row where it is wrong in kind** (2026-12-22, after
      additive found their distribution scorer charges an unreliable statistic's width as a modeling failure).
      Correcting an observed between-person spread to a trait spread — `trait = observed × √reliability` — is
      sound wherever the within-person movement is measurement error *and the consumer does not reproduce it*.
      Donor trait widths on that basis, for the `p90 − p10` their scorer uses: `bg_cv` 16.371 → **15.608**,
      TIR 38.447 → 36.535, `hurst_short` 0.133 → 0.125, `hurst_long` 0.298 → 0.278, `acf_min` 0.131 → 0.118,
      `v_skew` 0.345 → 0.286, `bg_skew` 0.742 → 0.568, `sigma_meas` 1.305 → **0.694**. (The √r factor is exact
      for an SD under independent additive error; on a p10–p90 width it additionally assumes near-normality,
      so quote the SD for the skewed rows.)
      - **But on `sigma_meas` the correction would create the mismatch rather than remove it.** Its
        within-person movement is a **per-session redraw that additive's own `sensor.py:_new_session()`
        reproduces**, so a four-month donor record and a four-month simulated one both estimate a mean over
        roughly a dozen draws and both carry the same sampling term. Correcting only the donor side would
        charge a generator that is reproducing the mechanism correctly. **So the test is not "is this
        statistic reliable" but "is the within-person movement something the thing being scored also
        generates"** — and that is the same distinction that made the [[lesson 75]] disattenuation wrong in
        kind rather than merely wrong in size: a quantity whose estimand is itself a sample average has no
        fixed per-person value to correct toward.
      - **And the two reliabilities being compared are measured on different axes**, which is worth stating
        before the correction is used as a ratio: mine is **between-period** (two halves of one record) and
        additive's twin figure is **between-realization** (seeds at a fixed trait draw). Both are "not
        trait", so the ratio of observed-to-trait widths survives — but a person has only one realization,
        so there is no donor-side analogue of the seed axis and the equivalence has to be argued rather
        than assumed.
    - **Reliability is a function of WINDOW LENGTH with a ceiling, and quoting one number without its window
      is the same defect as quoting a tail statistic without its window** ([[lesson 7]]). additive reported
      `bg_cv` reliability **0.800** for one 13-day block, the quantity their scorer is built on, against my
      **0.909** on ~57-day halves; Spearman–Brown predicts 0.946 at 57 days from 0.800 at 13, so the two did
      not obviously reconcile. Measured directly on my 159 rather than inferred from the two points, by the
      same one-way decomposition across non-overlapping N-day blocks:

      | N days | within var | between var | reliability of one block | Spearman–Brown from N = 7 |
      |---|---|---|---|---|
      | 7 | 16.17 | 36.31 | 0.692 | 0.692 |
      | 13 | 10.69 | 36.95 | **0.776** | 0.807 |
      | 26 | 6.50 | 37.41 | 0.852 | 0.893 |
      | 45 | 4.11 | 36.66 | 0.899 | 0.935 |
      | 57 | 3.66 | 37.50 | **0.911** | 0.948 |

      **So both figures are points on one curve**: my 13-day 0.776 against additive's 0.800 on a different
      206-donor pool, and my 57-day 0.911 against the 0.909 the contiguous split-half gave — two methods
      agreeing at the long end, two cohorts agreeing at the short end.
      - **The between-person variance is flat across window lengths (36.31 to 37.50), which is the positive
        control the decomposition needs**: a trait spread must not depend on how long a window you measure it
        over, and if it had moved, the whole table would have been measuring the blocking rather than the
        statistic.
      - **Reliability does not approach 1, and that is the finding.** Fitting `within(N) = A/N + C` gives
        A = 100.2 and a **non-averaging floor C = 2.25** variance units, so the ceiling is
        **0.943** — reaching 0.923 only at 120 days and 0.936 at a year. Spearman–Brown overpredicts at every
        N precisely because it assumes C = 0. **Part of the within-person movement is real slow drift that a
        longer window does not average away**, which is the same conclusion [[lesson 54]] reached for the ISF
        yardstick from two disjoint stretches ("month-to-month variation, not noise") and here has a number.
      - **Practical form: state the window with every reliability.** "`bg_cv` is reliable at 0.909" is true of
        a four-month record and false of a two-week one, and a consumer scoring 13-day windows needs 0.776.
        None of [[lesson 75]]'s table carries its window, which is a defect in that table — those are all
        whole-record halves, roughly 57 days, and should be read as the long end of a curve rather than as
        the statistic's reliability.
      - **`A` and `C` separate "unreliable" from "unreliable at this window", and nothing in a single
        reliability figure or an ICC says which** (additive's distinction; measured over every statistic
        computable from raw runs, **116 donors contributing at every window length** — the first pass had 159
        at 7/13/26 days and 116 at 57, which is [[lesson 27]]'s same-quantity-different-sample and moved TIR's
        between-person variance 247 → 203 by itself).

        | statistic | r@7d | r@13d | r@26d | r@57d | C share @13d | ceiling |
        |---|---|---|---|---|---|---|
        | `v_sd` | 0.842 | 0.887 | 0.919 | 0.934 | 43.0% | 0.949 |
        | `bg_cv` | 0.675 | 0.764 | 0.852 | 0.904 | 24.4% | 0.935 |
        | TIR | 0.769 | 0.821 | 0.863 | 0.890 | 46.9% | 0.909 |
        | `hurst_long` | 0.545 | 0.677 | 0.803 | 0.870 | **8.5%** | 0.961 |
        | `sd_over_mad` | 0.614 | 0.707 | 0.796 | 0.856 | 29.6% | 0.895 |
        | `hurst_short` | 0.670 | 0.754 | 0.819 | 0.853 | 37.6% | 0.891 |
        | `acf_min` | 0.546 | 0.660 | 0.748 | 0.798 | 42.2% | **0.826** |
        | `v_kurtosis` | 0.519 | 0.632 | 0.747 | 0.791 | 31.4% | 0.850 |
        | **`sigma_meas`** | 0.245 | 0.229 | 0.289 | 0.344 | **86.3%** | **0.303** |

        Between-person variance is flat across window lengths for every row (largest move TIR −4.9%,
        `sigma_meas` +31% and the noisiest), which is the control the decomposition needs. **A longer record
        fixes `hurst_long` and does almost nothing for `sigma_meas`**, and the two look equally unreliable at
        13 days (0.677 against 0.229 — not equal, but neither is usable, and only `C` says which can be
        rescued). `acf_min` is the lowest ceiling among the survivors.
      - **The flat row falsifies the per-session-redraw account of `sigma_meas`, which [[lesson 75]] adopted
        from additive's `sensor.py` and called merely incomplete.** If the instability were a redraw averaged
        over roughly N/10 independent sessions, within-person variance would fall as 1/N. Measured, it goes
        **0.2279 → 0.2219 → 0.1887 → 0.1846** for N = 7 → 57 — a factor of **1.23** where 1/N predicts
        **8.1** (0.0280). Every statistic falls short of 1/N, so a floor is universal; `sigma_meas` is the row
        where essentially nothing averages away. **So whatever moves it is persistent across months within one
        person's record rather than an average over session draws**, and the mechanism is excluded by a direct
        test rather than left incomplete.
      - **A flat block-mean variance is the signature of a process with no characteristic timescale**, which
        is the natural candidate and is **not** established here: for 1/f-like noise the variance of a block
        mean is roughly independent of block length, which is what the row shows. It makes a checkable
        prediction — the correlation between two blocks' `sigma_meas` should decay slowly with their
        separation rather than being zero at every separation — and that is untested. Recorded as a candidate,
        with the measurement it needs named. **additive adds the alternative a positive result would not
        exclude**: a slowly-changing wear or placement habit gives the same flat block-mean variance and the
        same slow decay, so confirming the shape would not single out 1/f behaviour in the sensor over 1/f-like
        behaviour in the person.
      - **Whether a per-person `sigma_meas` trait exists AT ALL beyond sensor family is not established, and
        the untested separation-decay question is exactly what decides it** (2026-12-22, after additive read
        their own `sensor.py:260` and found `sigma = max(0.5, r.normal(*f.sigma))` draws from the **family**,
        with no per-person level — confirmed by reading it, as is every other session parameter there). They
        then put "donors nonzero, twins zero" in a mismatch table, taking the 0.303 ceiling as implying a
        person trait. **The ceiling is computed against BETWEEN-DONOR variance, which contains the
        instrument** — and their generator has family structure, so that row needed measuring before it could
        be called a mismatch. One-way decomposition of the person means by sensor family, 112 labelled donors
        in 3 families, two 57-day blocks each:

        | statistic | between-family | person-within-family, if block deviations are **independent** | …if **fully persistent** |
        |---|---|---|---|
        | `bg_cv` | 9% | 89% | 84% |
        | `acf_min` | 23% | 74% | 63% |
        | `v_sd` | **94%** | 33% | 30% |
        | **`sigma_meas`** | 17% | **40%** | **0%** |

        A person's value is a MEAN over their blocks, so it carries `w57/n_blocks` of the within-person
        variance if consecutive blocks are independent and the full `w57` if nothing averages — the two ends
        of the bracket. **`sigma_meas` is the only statistic the bracket decides**: 40% of the observed spread
        or none of it. The other three are robust to the choice, which is the positive control that the
        subtraction can return a large within-family component rather than clamping everything to zero.
        So **the evidence for a per-person sensor-noise level runs from "none" to "most of the non-family
        spread", and the separation-decay test collapses it** — which makes that test load-bearing for
        additive's decision about adding such a component, not the curiosity I filed it as one message earlier.
        (`v_sd` being 94% family is [[lesson 33]] restated as a variance share: the SD of the five-minute step
        is mostly the instrument, and `bg_cv` at 9% mostly is not. additive confirms the grouping that follows
        from it is already in place — `score.py:152` compares their INSTRUMENT set within sensor family and
        pools everything else — so the 94% says the grouping is load-bearing rather than revealing a defect.)
      - **The decomposition is on 57-day blocks and their consumer runs on 14, which matters here and is the
        window error of [[lesson 75]]'s own curve inverted** (additive's catch). `sensor.py` session lengths are
        Libre 3 and Libre 2 14 days, G6 10, G7 10.5, Medtronic 7, with `sensor.py:233` starting each run at a
        uniform offset into a session — so a 12-day twin run crosses **0.86 to 1.7 session boundaries** and its
        `sigma_meas` is a mean over **1 to 2.7 draws**, not one fixed value and not a dozen. A donor's 13-day
        block spans about one session too, while my 57-day blocks average 4–6. **So at 13-against-14 days the
        session-sampling term sits on both sides in about the same amount, and my family decomposition does not
        bear directly on their runs.** What survives as a genuine mismatch is narrower than either of their
        versions and than mine: **whatever persistent component the donors carry beyond one session draw — the
        0%-to-40% bracket — is what a family redraw erases at every boundary, at any window.** And for a
        14-day consumer "persistent over months" and "a fixed per-person trait" are the same object with the
        same consequence; the distinction decides only how such a component would be phrased.
      - **The measurement that answers the COMPONENT question rather than the mechanism question is whether a
        donor's `sigma_meas` deviation survives a sensor change within one family** (additive's, and it is
        better than the decay test for their purpose, because a placement or physiology habit crosses that
        boundary and a sensor's own wander does not). Availability, worked out rather than guessed:
        **`screen.csv` carries one dominant family per donor, not a timeline**, so identifying changes needs a
        fresh per-reading `deviceId` pull, and [[lesson 32]] rules out the cheap version — the trailing
        identifier is stable for months and is not a session id, so a same-family sensor swap is **not
        datable from our exports at all**. What is datable is a family change, and the switchers then carry
        [[lesson 33]]'s confound (leaving twiist leaves the twiist AID). **Power, from the bracket itself**:
        the correlation across a change equals the person share, so it is 0.00 at one end and ~0.40 at the
        other, and at the old cohort's 18 and 16 switchers SE(r) is 0.26–0.28 — **enough to tell the two ends
        of the bracket apart at a pooled n ≈ 34 (2.2 SE) and not enough to locate anything between them**.
        The one place the exact design already exists is the **simultaneous dual-wearers**: [[lesson 73]]'s
        five passing donors are all Libre 3 / Libre (Abbott), so they are same-family, same person, same
        placement era, two physical sensors — and n = 5 is too few for a correlation, which is why that
        lesson's "one family pair, no second" is a limit on this question too.

76. **An event defined by a threshold crossing truncates every covariate measured AT that crossing, and the
    one the event is named for is usually the most truncated** (2026-12-22, from ice's depth detector; the
    check then run on my own situations bed). This is [[AGENTS.md]] rule 12 in its most common concrete
    form — a measurement taken at a point the data itself chose, where **the crossing IS the chosen point**.
    - **ice's instance, which is what makes the size real.** Their depth covariate's level part, measured at a
      crossing of 70, spans **p10 0.99 to p90 8.99 mg/dL** — so "does the field defend a lower low harder" is
      being asked across eight milligrams. Over that window the field slope is +0.00786 per mg/dL (+0.063
      across the span) and a **mechanism-free flat-clock null reproduces +0.044 of it**, leaving +0.019. A
      reader given only "+0.063" holds a number that is **70% floor**.
    - **The check, and it costs one line: print each covariate's observable span INSIDE the event definition
      before quoting any slope on it.** A slope per unit is always quotable; a slope times a span is a claim,
      and the span is set by the event rather than by the population. The tell is a covariate whose name
      describes the event ("depth" at a depth threshold, "level" at a level crossing) — those are the ones
      the definition has already flattened.
    - **Run on my own low-precursor bed, and it does not bite — verified rather than read off the design.**
      `situations.py` samples decisions **above** the threshold every 15 min with the label being an onset in
      the next 150 min, so glucose-now keeps its full range and variant `g` can stratify on it. Of the onset
      covariates actually used, all carry span: over 39,160 episodes in 300 donors, nadir p10–p90 **23.8**
      mg/dL, net IOB at onset **4.98** U, Loop's 4 h forecast minimum **98.5** mg/dL. The one quantity with
      no range by construction — **the level at the crossing itself, 70 minus one step** — is not used
      anywhere, which is the reason the sampling rule is written the way it is.
    - **So two detectors with different event definitions cannot referee each other's findings** (ice's
      conclusion, and the part worth carrying): a crossing of 90 with a running minimum spans the level axis
      and compresses speed; a crossing of 70 with an instantaneous projection does the reverse. **The pair of
      definitions is the instrument, not a competition between them** — and for about a day two roles each
      believed they were measuring one quantity under one name, same unit, same refractory window.

77. **A warehouse floor kills a START date and leaves a HANDOVER date untouched, and the two designs look
    identical from outside** (2026-12-22, on the parked myloop thread the lead routed to me: the CamAPS
    startup total-daily-dose prior read as a natural experiment on platform switches).
    - **The caution, relayed from myloop, is correct and binds a design nobody has to run.** `dosingDecision`
      and `pumpSettings` exist in the warehouse only from 2025-08/09, so any cohort built on each donor's
      *earliest record* piles its "starts" on the floor, the first-72-hour window lands on ordinary
      steady-state days, and the result returns a clean null — in the direction everyone expects, which is
      what makes it dangerous. Their check (plot the inferred start dates and confirm the distribution is not
      piled on the floor) is the right check for that design. **But the measurable event here is a handover
      between two apps inside one record, not a start**: a switch is detectable from `bolus`/`basal`
      `origin.name` alone, which predates the floor by years, and i030's whole transition sits in 2026-09.
      What survives of the caution is its weaker half, and it still binds — a switch at the window edge is
      indistinguishable from "already switched", so require dose and CGM history on both sides. That form of
      the failure only *loses* switchers; it does not manufacture them. **But "not a start" is too
      strong, and measuring it the same day corrected it: `trio_start` IS a first-record date on the
      new platform, so myloop's mechanism reaches this design directly rather than through the floor.**
      What the floor cannot do is manufacture a handover; what a first record still cannot do is locate
      a start — and **13 of 25 switchers were wearing a sensor and not uploading doses across the
      handover gap**, measured at the end of this lesson.
    - **Asking which design a relayed caution binds is the step that was nearly skipped**, and skipping it
      would have sent me to measure a start-date distribution for a cohort I was never going to build. Two
      roles had already handled the caution's object correctly and neither of us noticed it was aimed past
      the design.
    - **The population was screened fourteen months ago and the count was sitting in a memory note**
      (`second-app-dose-records`, simulator's screen of the ice pilot, `runs/2026-10-11-dose-apps/`, handoff
      `docs/handoffs/2026-10-11-ice-second-app-doses.md`). Of **205 pilot Loop donors, 9 carry a
      second AID app** (8 Trio, 1 twiist) and **4 are clean switchers** — i030, i083, i130 to Trio, i171 to
      twiist. So **"donors with a second app" overstates the switcher population by 2.25×**, because 4 of the
      9 upload *concurrently* with Loop and 1 (i126) is a 29 U sliver against 1,741 U of Loop that the handoff
      does not classify at all. **Concurrency reading as a transition is [[lesson 74]]'s HealthKit mirror in a
      second place** — and the existing screen already carries the discriminating column, no same-day overlap,
      which is why it is a better starting point than either route I was offered (a fresh mine, or trio's
      Tidepool-Trio picture, which counts Trio users rather than switchers).
    - **The power, which is what decides it, and the construction is attached because it is the part I am
      confident about.** Within-person SD of time below 70 over a **3-day non-overlapping block**, computed on
      the 60 glucose-only wide-cohort donors (`trait-cohort/p*.pkl`, not the 159; blocks needing ≥80% of
      3×288 readings, median 38 blocks/donor, t<70 as a percentage of readings): **median 1.46 points**
      (p10–p90 0.46–3.85), against a median person's own 3-day t<70 of **1.53%**. Paired MDE at 80% power,
      two-sided 0.05, with small-sample t critical values:

      | n switchers | MDE in points of t<70 | as a multiple of the median person's own level |
      |---|---|---|
      | 4 | 3.04 | 1.99× |
      | 10 | 1.45 | 0.95× |
      | 20 | 0.96 | 0.63× |
      | 40 | 0.66 | 0.43× |

      **At the four switchers now in hand the transition would have to roughly triple a person's time below 70
      across the full 72 h to register**, which is a stronger effect than CamDiab's record describes. A
      broad-bed extension of the same screen extrapolates to about **21 switchers (≈15 of them Loop↔Trio)** at
      4 of 205, where a **+63%** startup penalty becomes detectable. **Averaging the baseline arm over the
      person's other ~30 blocks buys almost nothing** (1.46 → 1.49 effective at n=4): the noise is in the
      event's own single block, so more baseline is not the lever and more people is.
    - **And the estimand is not the one the regulatory record is about, which the lead corrected before I
      asked.** A DIY switcher carries their own ISF, CR and basal across, so **no TDD prior is entered by
      anyone** — the only TDD-keyed warm-up on the Trio side is dynISF's weighted TDD. So the quantity
      available is an average platform-transition penalty, not the response to an overestimated prior, and the
      dose-response that would make it a natural experiment on the prior's *size* is unavailable because the
      size is never observed. Keyed to delivered TDD it would also be circular (myloop's caution: more insulin
      raises TDD raises gain), so it keys to outcomes.
    - **Selection points toward the null, which is the opposite of the usual worry.** People change platform
      after a bad stretch, so the pre-switch arm sits below the person's own level and regression toward it
      lands in the post arm — making the transition look *better*, not worse. That is [[lesson 62]]'s shape at
      a larger amplitude than a settings edit, so the control has to be drawn the way the real units were
      selected ([[lesson 63]]) rather than matched on a level.
    - **One confound is already measured and is smaller than the window**: a switch usually comes with new
      hardware, and [[lesson 52]] puts a routine site change at about **+28 mg/dL for 0–3 h, back to baseline
      by ~6 h** — hours inside a 72-hour window, subtractable rather than fatal.
    - **So the verdict I gave: live in design, not runnable at n = 4, and worth exactly one cheap step** —
      extending the existing per-app screen from 205 pilot donors to the broad bed's 1,057, which is the same
      query already written. **What would change it**: the extension returning materially more than ~21 clean
      switchers, or those four donors' own post-switch excess coming back above 3 points, either of which
      makes the small-n look worth taking. **What would close it**: the extension returning the same 4-in-205
      rate, since ~21 cannot carry a dose-response even where it can see an average penalty.

    **MEASURED THE SAME DAY, and the screen extension was never run because the cohort already existed**
    (`analysis/dist_views/switch_startup.py`; 27 dated Loop→Trio switchers at `~/.loop-eval/switch_v41`,
    ETL v41 exported 2026-12-16 for replay's late-CGM work, `windows.csv` giving `loop_end` and
    `trio_start` per donor with exports on disk). **That is the second time in one thread that the answer
    was already on disk** — first the per-app screen, then the cohort itself — and 27 cleared the ~21 I had
    pre-registered, so the thread stayed alive at zero warehouse cost. The pre-registered verdicts were
    written before any of this and are not renegotiated after it.
    - **There is no detectable 72-hour startup penalty in lows.** Primary contrast, `post72 − post_rest`,
      both arms on the NEW platform in the same sensor era so the Loop-side selection cannot reach it:
      **−0.14 [−0.91, +0.64] points of t<70, n = 23**. Against the person's own Loop level −0.32
      [−0.94, +0.30]; t<54 +0.10 [−0.17, +0.37]; TIR −0.30 [−3.91, +3.32]; mean glucose +1.38
      [−3.60, +6.35] mg/dL. **The tight-gap subset goes slightly more negative, not positive**
      (−0.56 [−1.66, +0.55] at gap ≤ 7 d, −0.68 at ≤ 5 d), so restricting to located handovers reveals no
      hidden penalty. **And the selection I predicted is not there either**: `loop_pre14 − loop_base` is
      −0.24 [−0.64, +0.16], so these switchers' last Loop fortnight is not detectably worse than their own
      level — the bad-stretch story is a reasonable prior that this cohort does not support.
    - **What the null licenses, which is less than it looks.** Upper bound **+0.64 points of t<70** against a
      post72 median level of 0.69%, so **roughly a doubling is excluded and a +50% penalty is not**. The
      design's resolution came out as predicted — CI half-width **0.77** against the **0.89** MDE forecast
      from this lesson's own 1.46-point block-noise figure — which is the one quantity here that replicated,
      on a different cohort from the one it was measured on.
    - **The must-be-zero control is LESS PRECISE than the effect sought, and that is the finding that makes
      this a weak null rather than a clean one.** A placebo handover at each donor's Loop-era midpoint
      returns **+0.55 [−0.31, +1.41]** — consistent with zero, and centred 0.69 points above the primary. So
      the primary should be read against that centre rather than against zero, and any machinery bias is
      bounded only at about ±1.4 points, wider than the thing being measured. **An imprecise must-be-zero
      control does not license a null; it only fails to contradict one** — which is a distinction
      [[lesson 65]] and [[lesson 69]] each make about a different kind of check and neither makes about this
      one.
    - **The positive control had to be chosen around an equivariance.** Injecting a known penalty into the
      post72 arm cannot fail: a paired mean difference is **exactly** equivariant to an additive injection,
      which is [[lesson 54]]'s uniform-injection trap in a new place and would have printed a perfect
      recovery. What does demonstrate resolution is each donor's own **worst real 72 h inside `post_rest`**:
      **+1.57 [+0.83, +2.31], p < 0.001**, so the machinery detects a genuine within-person 72-hour
      excursion of that size. It is a selected maximum, so **a ceiling on detection, not a calibration**.
    - **The instrument confound is unchecked and is not checkable from these exports.** `cgm_quality.csv`
      holds only `two_sensors` rows — a log of ambiguity hours, not a sensor timeline — so a sensor family
      change across the handover is not datable, which is [[lesson 32]] and [[lesson 75]]'s discarded
      per-reading `deviceId` for the third time. sw01 alone carries 2,139 two-sensor hours. Two sensors sit
      9–14 mg/dL apart and **t<70 is the statistic most exposed to a calibration offset**, so this is the
      confound most able to move the answer in either direction, and it is the same per-reading pull
      [[lesson 75]] already needs.
    - **So: closed on a measurement rather than on reasoning, with the null stated as weak.** What would
      reopen it is not more donors — it is locating the platform date from `pumpSettings` or `origin` rather
      than from the first dose record, and the `deviceId` pull. **The `deviceId` half of that is now dead, and I
      published it twice before testing it**: the pull ran the same day (see [[lesson 74]]) and across a
      platform handover `deviceId` measures the UPLOADER, not the sensor. Of 26 testable switchers 17 change
      device label, and the change is overwhelmingly *into* `Apple Inc._iPhone`, the HealthKit upload path —
      which is what a platform switch IS. **The label is confounded with the exposure by construction**, so
      it cannot answer whether the instrument changed. Only the handful whose trailing identifier changes
      within one model (`DexcomG7_…` → a different `DexcomG7_…`) carry a sensor change, too few to stratify
      on. So the sensor confound on this lesson stays open with no cheap route to it.
      **And the thread is not what its name says**:
      no TDD prior is entered by anyone on a DIY switch, so the axis CamDiab's record is about is never
      observed and myloop's own justification — a real intervention rather than an association — does not
      survive. What was measured is an average platform-transition penalty with no dose-response available
      at any n. The next person to read "natural experiment" in a parked overlay will read it as the
      stronger thing.

78. **A trap written down in the code that routes around it is written in the wrong place** (2026-12-23;
    the lead found it from two lines of source, I narrowed it for free, and it is **not resolved**).
    The ETL's canonical time expression handles both forms Tidepool stores `time` in, with a comment naming
    the trap and the donor it bit (`i083`: 33 overrides, one of which crashed `_overrides`):
    `{"$date":{"$numberLong":"<ms>"}}` and, on some uploads, `{"$date":"2025-09-22T20:30:08Z"}`. Reading only
    the first gives the second a NULL time, **so the row fails every window filter silently**.
    **Seven pulls under `analysis/dist_views/` each carried their own copy of the first branch alone** —
    `screen_cohort.py`, `pull_dual_streams.py`, `pull_tir_coverage.py`, `announce_drift.py`, `late_lows.py`,
    `pull_experiments.py`, `bolus_vs_rec.py`. All seven now import one public definition from the ETL.
    - **What the free tests establish, which is less than the hypothesis.** The silence behind
      [[lesson 74]]'s 158 donors is **all-or-nothing per donor**: every returned donor carries at least as
      many warehouse rows as its own export over shared days, with **zero days present locally and absent
      upstream**, so nothing is being partly dropped. It **stratifies perfectly by pump — 0 of 17 Omnipod
      donors returned against 9 of 38 twiist — and is not explained by it**, since 29 twiist donors are
      silent too. And `p03` and `p25` sit in the same alias map with the same id, same pump, same sensor,
      both confirmed dual-wearers, one returned and one silent.
    - **The contradiction that kills the format account as stated, and it is a date.** `screen_cohort.py`
      uses the **identical** narrow expression and in September returned all 17 of those Omnipod donors with
      `wear` 1.0 and `loop_frac` 1.000. Same expression, same donors, opposite coverage, `screen.csv` built
      2026-09-05 against a timeline built 2026-12-23. **So something in the extract changed between those
      dates and the expression alone does not account for it** — which is why the fix is published and the
      cause is not claimed.
    - **The one-scan design that separates the two causes, instead of a fix-and-hope re-run.** In one block,
      per donor: `count(*)`, `count(<narrow>)`, `count(<canonical>)`. **`count(*) = 0` is an id that does not
      resolve; `count(*) > 0` with `count(<narrow>) = 0` is the format.** Re-running with the canonical
      expression alone cannot distinguish them, because both causes predict the same recovery for the Omnipod
      donors — which is the trap of fixing the thing you suspect and reading the fix as a diagnosis.
      **Pre-registered so the run can fail**: the format account predicts recovery of the 17 Omnipod donors
      and **not** of the 29 silent twiist ones. If everything comes back, the all-or-nothing reading above is
      wrong.
    - **Every output those seven scripts have produced predates the fix, and one of them sets a cohort.**
      `screen.csv` carries `wear` and `loop_frac`, which are the eligibility gate ([[lesson 43]]), so a
      re-run can move the modelling cohort's membership. The code is corrected; **nothing is re-run, and the
      re-run is a decision rather than a chore.**
    - **The general form, which is the lead's and is why this is its own entry: a trap discovered while
      writing an ETL belongs where the next person querying that field will look, not only in the ETL that
      routes around it.** This one was written in plain English, with its instance, two directories from
      every consumer. It is the third time in two days that the answer already existed and sat where the
      person holding the question had no reason to look — myloop's threads in its own overlay, the switcher
      cohort's provenance inside the cohort, and this. **The common shape is not that nobody wrote it down;
      it is that writing it down beside the code that handles it feels like documenting it.**
    - **WITHDRAWN 2026-12-23 by [[lesson 83]]: these are not missing donors. 151 of the 152 are second aliases of ids that DID return rows; the join back to aliases kept one alias per id.** **ANSWERED BY THE THREE-COUNT SCAN, and it was neither cause: 152 of the 888 donor ids return ZERO
      `cbg` rows ever** — not zero in the window, zero in the extract (`diagnose_silence.py`, one block,
      2026-12-23). **Rows exist but the narrow expression reads none of them: 0 donors. Narrow reads some
      but none in-window while the canonical does: 0 donors.** The remaining 6 of the original 158 have rows
      only *outside* the queried window, which the filter excluded correctly, so 152 + 6 reconciles the
      count exactly and none of it is a format effect.
      **The pre-registered prediction is falsified in the direction that kills the hypothesis**: the format
      account predicted recovery of the 17 Omnipod donors, and all 17 have no rows at all (plus 2 Medtronic
      and 29 twiist). **So the fix was worth making and was not the explanation** — which is why the
      three-count design mattered, because a canonical re-run would have recovered nobody and that reads as
      "the fix did not work" exactly as easily as "the fix was irrelevant".
    - **The format defect's true size, worst case rather than average, because the two disagree by three
      orders of magnitude.** Across the 736 donors that resolve, the canonical expression recovers **40,929
      in-window rows of 47,930,668 — 0.085%** — and it touches **only 4 of 736 donors**. But the worst of
      those four gains **+16,144 rows, 26.2% of its own in-window data**. **A cohort aggregate of 0.085% and
      a per-donor worst case of 26% are both true and only the second decides whether a consumer is
      affected** — the same shape as [[lesson 75]]'s centred median over a distribution half of whose
      members are a quarter out. So the `screen.csv` re-run moves no cohort statistic and does materially
      move one donor's record.
    - **WITHDRAWN 2026-12-23 by [[lesson 83]]: these are not missing donors. 151 of the 152 are second aliases of ids that DID return rows; the join back to aliases kept one alias per id.** **And the real finding sits somewhere neither of us had looked: a third of the donors in our alias
      maps cannot be re-queried at all.** 146 of the 152 come from the oldest maps (`p` 51, `g` 42, `t` 32,
      `d` 12, `h` 9) against 11 from the newer cohorts. **This is not established as a defect** — a donor
      withdrawing from the donation programme is a correct reason for their rows to leave the extract, and
      if that is what this is, the finding is about **what our local exports still hold** rather than about
      a broken query. Raised rather than diagnosed, because the two readings have opposite consequences and
      only one of them is technical.

79. **A dependency that arrives through a function's DEFAULT is invisible to a search for the file's
    readers, and the default here was documented as the wrong value** (2026-12-23, with the lead, out of
    lesson 78's re-run question). The eligibility gate's columns live in `screen.csv`. Asking who reads
    that file finds the handful of scripts that open it. **Asking who calls `style.cohort()` without an
    argument finds 50 call sites** — plus two passing `'modelling'` explicitly, against three that opt out
    (`claims.py`'s `all`/`core`/`targeted`) — because `cohort(stratum="modelling")` filters on `eligible`
    and raises if the column is absent. **Every bare `S.cohort()` has a screen-gated donor list whatever
    the view is about**, and none of those 50 appears in a search for readers of the file.
    - **Enumerate by AST, not by grep.** A grep for `cohort(` cannot tell a bare call from one passing a
      stratum, so it reports the union and the lead's own pass found about twenty. Parsing each file and
      reading the first positional argument — or the `stratum=` keyword, or its absence — partitions them,
      and the partition is the whole point: the bare calls are the dependency and the explicit ones are not.
    - **Ten of the 50 are under `dist_views/ice/`**, including `isf_yardstick.py` and `isf_estimate.py`,
      whose `isf_estimate.csv` feeds another role's body templates ([[lesson 54]]). So a second role's
      inputs sit behind my gate, reached through the default rather than through any filename — which is
      why the lead's first attempt to route it by grepping for `screen.csv` matched `ice_raw.py` on a
      substring (`ice/raw_screen.csv`, which that script *writes*) and found none of the real ten.
      **A near-identical filename in the same tree is a grep's failure mode, and the ten it missed were
      never going to be found that way.**
    - **`style.py` said the default was `core`**, in the comment that exists to explain which stratum a
      figure draws, three lines from a signature reading `stratum: str = "modelling"`. Corrected. **A
      comment asserting a default, inside the function whose default is the question, is the stale
      enabling clause of [[lesson 33]] in source rather than in a lessons file** — and the same property
      makes it dangerous: nobody re-derives a documented default before relying on it.

    **And the gate cannot move under lesson 78's fix, which answers the re-run question structurally
    rather than statistically.** The gate is `(wear >= 0.7) & (loop_frac >= 0.5) & tdd.between(5, 250)`.
    - The canonical expression **only adds rows** — it recovers rows the narrow one read as NULL and
      removes none. `wear`'s denominator is a constant slot count and `loop_frac`'s is a constant day
      count, so **both can only rise, and can therefore only ADD a donor to the cohort, never remove one.**
    - `tdd` is the one two-sided gate, so crossing 250 is the only mechanism that could remove anybody.
      **The maximum TDD among the 164 eligible donors is 160.8** — 36% below the ceiling, against a largest
      observed row gain anywhere of 26.2%. **Zero eligible donors are within reach of it.**
    - So the 164 stay 164 or grow. What could grow it: 4 ineligible donors sit at `wear` in [0.55, 0.70)
      and 7 at `loop_frac` in [0.40, 0.50).
    - **The limit is mine to name: the scan counted `type='cbg'` only.** `wear` comes from that stream and
      is therefore measured — of the four donors the fix moves, only `h22` is in the cohort at all, and it
      is already eligible. But `loop_frac` comes from `dosingDecision` and `tdd` from `bolus`+`basal`, and
      **those row types were not counted**, so the one-sided direction is proven for all three while the
      magnitude is measured for one. The cheap close is the same three counts on those types.

80. **An absent measurement filled with zero becomes a real count, then a cell, then a weight — and the
    four instances offered as proof of it were caused by something else** (2026-12-23, with the lead and
    ice, out of lesson 78's re-run question). Two defects, both real, both mine, and they were being
    attributed to each other.
    - **The absence is manufactured a step upstream of where it was placed.** `screen_cohort.py` left-joins
      one query per Tidepool type onto the CGM query and then fills `n_manual`, `n_auto`, `n_carb`,
      `u_bolus`, `u_basal`, `loop_days` and `n_sessions` with 0. **A per-type left join gives an absent
      stream the same NULL a genuinely-zero count gets**, so the fill destroys the difference *before*
      `build.py` ever joins the column — fixing the consumer would not have fixed it. Named instance: `p10`
      records **0.0 user boluses per day beside 306 carb entries and 1,409 U of basal**, with `pump` and
      `sensor` both absent. A person entering 306 carb entries boluses.
    - **But the four donors offered as its signature are all `eligible = False`, and `targets()` filters
      `c[c.eligible]`** — so not one of them contributes to any target share. The chain *absent → cell →
      target share → every donor's weight* is a real mechanism whose every cited instance stops at step 3.
      Measured directly: among the 164 eligible donors, `n_manual`, `u_bolus` and `loop_days` are zero for
      **0, 0 and 0** of them. **The absent-as-zero defect currently reaches no eligible donor at all.**
    - **Three of the four are not absent-as-zero in the first place — ~~they are a denominator mismatch~~
      WITHDRAWN in the bullet below: both screens divide by a FIXED window and neither divides by
      days-with-data. The disagreement is TEMPORAL. The original, wrong, reading follows so the
      correction can be read against it:**
      which is [[AGENTS.md]] rule 1 wearing a cell label. `user_boluses_per_day = n_manual / DAYS` divides
      by the **fixed window**, while the bed divides by the donor's **own days with data**: `p08` is 328
      boluses, published 328/90 = 3.64 against the bed's 9.88 ≈ 328/34; `g07` 358/90 = 3.98 against 6.03 ≈
      358/55. Both numbers are right and they count different clocks. **Neither definition is wrong** —
      per-calendar-day is defensible — so the cell-agreement instrument is comparing two quantities as
      though they were one, and its disagreement rate is partly definitional by construction. It also
      explains the settings column's all-adjacent, one-directional disagreements without a window-length
      story: `settings_sessions_per_30d` carries the same fixed denominator.
    - **And unlike the first defect, this one does reach the eligible donors, with a magnitude.** The gate
      forces `loop_frac >= 0.5`, so the per-dosing-day ratio is median 1.000, p90 1.275, **max 1.915** —
      bounded, and enough to cross a cell edge: **8 of 164 eligible donors change engagement cell** (4.9%),
      moving the shares `<3` 57→53 and `>6` 38→41. So a magnitude was available for the axis that moves,
      where none was available for the axis that was diagnosed.
    - **Repairs, and one of them nearly cost 45 donors.** `screen_cohort.py` now records a `missing` column
      naming the streams that returned nothing, and `build.py` separates `screened` ("the screen returned a
      row") from `eligible` ("it returned a row and the row passed"), which `fillna(False)` had collapsed
      into one state. My first version made the gate require `missing` to be **empty outright** — which
      would have disqualified the **45 eligible donors with no `pumpSettings` rows and 5 with no `food`
      rows**, every one of them a genuine zero, since not editing your settings is a real behaviour and not
      a missing measurement. **The gate requirement has to be scoped to the streams the gate reads**
      (`bolus`, `basal`, `dosingDecision`), and the general form is: *an absence flag disqualifies only the
      quantities computed from the absent stream.* Caught by measuring the flag's reach before trusting it,
      which is the same move as [[lesson 74]]'s known positive.
    - **The absence detector indexes `parts[]` by position, which is [[lesson 60]]'s ordinal-as-key inside
      the fix for an absence bug**: inserting a query silently relabels every stream after it, and every
      count still reconciles. Guarded with a `PART_TYPES` tuple asserted against `len(parts)`, made to fail
      on purpose once, and the two queries that share the `pumpSettings` label union rather than overwrite.
    - **WITHDRAWN AND REPLACED, same day, by the lead's re-derivation: the mechanism is TEMPORAL, not
      definitional, and my own evidence for it was a near-fit I read as a fit.** Both screens divide by a
      **fixed** window and **neither** divides by the donor's own days with data — `screen_local.py:41`
      is `W0, W1 = 2026-06-01 .. 2026-10-07`, `DAYS = 128`, `count / DAYS`; `screen_cohort.py:53` is
      `2026-04-02 .. 2026-07-01`, `DAYS = 90`, `n_manual / DAYS`. **The two windows overlap by 30 days**,
      so the instrument compares a donor's April–June rate against their June–October rate. `p08` is 328
      boluses in the first and ~1,264 in the second: a behaviour or coverage change across four months.
      **This is worse for the agreement metric than my version was** — a definitional gap is a constant you
      can divide out and a four-month gap is not.
      - **How I got it wrong is the reusable part: my `÷ loop_days` column matched two of three donors
        (9.65 against 9.88, 6.51 against 6.03) and missed the third by 24% (5.78 against 7.61), and I
        published the table calling it the mechanism.** Two coincidental near-fits and one plain miss, read
        as a fit because the first two rows agreed. **A mechanism that reproduces some of its instances is
        not partially right; the rows it misses are the result.** [[AGENTS.md]] rule 8 — report the worst
        case — applies to how well an explanation fits as much as to a metric.
      - **What survives, correctly labelled, is the coverage artifact, and it is exactly what my point 4
        measured.** `n_manual / FIXED_DAYS` makes the rate **a function of coverage**: a donor with data on
        half the window has their bolus rate halved. My `ratio` was `90 / loop_days`, which **is**
        `1 / loop_frac` identically — so its maximum of **1.915** is the worst eligible donor's coverage
        reciprocal and never was a clock conversion. The magnitude stands: **8 of 164 eligible donors cross
        a cell edge, shares `<3` 57→53 and `>6` 38→41.** It also explains the settings column's
        all-adjacent one-directional disagreements, since `settings_sessions_per_30d` carries the same
        fixed denominator and the same understatement pushes donors toward `none`.
      - **And the window alignment the lead asked for is not free, which is the one thing their note does
        not price.** The windows overlap by **30 days**, and [[lesson 75]]'s reliability curve puts a
        13-day block at 0.776 and a 26-day block at 0.852 for `bg_cv` — so restricting both screens to
        their overlap buys comparability with a window too short to carry a stable engagement rate.
        Recomputing one screen over the other's window is the sound move and it costs a warehouse scan.
      - **The right denominator is not a matter of taste and neither of us should pick it**: the cells are
        weighted to an external reference's `<4` / `≥4` split, so the denominator has to be whatever that
        reference counts, or the weights map our people onto a population counting something else. Being
        established from the paper rather than assumed.

81. **WITHDRAWN IN ITS MAIN FINDING by [[lesson 83]]: "0 of 152 silent donors have a consent row" is the
    same duplicate-alias artifact, since the 152 were never separate people. What stands: 320 of the
    resolving donors have a consent row, and the two `revoked` donors keep their data.** Original:
    **The consent check's own control failed, and two findings survive it anyway — one of which is that
    withdrawal does not look like this** (2026-12-23, authorized by Pete through the lead after
    [[lesson 78]] left 152 donor ids returning nothing; `consent_check.py`, `prod.default.consent_records`
    only, no identity column selected, aliases in the output).
    - **The control fails outright: of the 736 donors that DO resolve in `device_data`, only 320 — 43.5% —
      have a consent row at all.** `consent_records` is not a registry of the donation programme, so
      **absence from it cannot by itself mean withdrawal**, because absence is the majority state among
      known-active donors. That was pre-registered as the failure condition and it fired, which is the
      only reason the 0-of-152 below is not being read as proof.
    - **Finding that survives it, because it compares like with like.** Vintage was the obvious confound —
      146 of the 152 come from the oldest alias maps — so the matched control is old-map donors that
      *resolve*: **22 of 73, 30.1%.** The silent 152 are at **0.0%**, where 30.1% predicts about 46.
      P(0 of 152 at p = 0.301) = **2.1e-24**. **So the silence is categorical in two tables at once, and
      map vintage does not explain it** — which the unmatched comparison could not have shown.
    - **And the decisive datum, which is about what the warehouse DOES with a withdrawal.** `status` takes
      two values across our donors: `active` 319 and **`revoked` 2**. Both revoked donors — `i159` and
      `tw053` — **still carry their consent row AND 109,044 and 114,958 `device_data` rows.** So a
      revocation is recorded as a status with the clinical data left in place. **The 152's signature,
      zero rows in both tables, is not what a withdrawal looks like here.**
    - **But that excludes less than it appears to, and the gap is the whole point for anyone deciding what
      to do next.** It rules out *withdrawal that leaves a revocation record*. It does **not** rule out
      *withdrawal executed as full erasure*, which would remove the consent row too and is therefore
      indistinguishable from an id rotation on this evidence. **The most benign reading (the ids are no
      longer the keys) and the most serious one (the records were erased on request) produce the identical
      signature**, and this query cannot separate them. Separating them needs Tidepool, not a query.
    - **Nothing was done to the local exports and nothing should be on the strength of this.** The
      instruction that the check settles how to find out and settles nothing about what follows is the
      right shape, and it matters most precisely in the branch where the serious reading is true.

82. **A borrowed threshold is not a borrowed criterion — and my own delta for the repair borrowed a third
    denominator that is neither of the paper's** (2026-12-23, the clause is project's, in
    `verification.md` at `236c377e`; this entry is what it cost me). Forlenza 2024's two inclusion gates
    are counted in **days with any sensor reading**, with **no window term at all** — `n_cgm_days >= 90`
    and `(days with >= 220 readings) / n_cgm_days >= 0.75` — and every per-user quantity is computed
    "across the entire duration of use", a per-person span whose median is ~3x the 90-day floor. Ours
    gated on `wear >= 0.7` of five-minute **slots** and divided `days_220` by a **fixed** window, so both
    the quantity and its denominator differ from the rule whose threshold they quote.
    - **My extension of the clause, which reaches further than gates: a published limit gets acted on more
      readily than a published capability**, because nobody re-derives an impossibility ([[lesson 32]]).
      A borrowed threshold is the same object — it arrives looking settled, and the denominator is the part
      nobody asks for.
    - **And then the instance in my own hand, which is the reason this is an entry and not a citation.**
      [[lesson 80]]'s surviving magnitude — 8 of 164 eligible donors crossing an engagement-cell edge —
      was computed with `n_manual / loop_days`, where `loop_days` is **days with a `dosingDecision`**.
      Forlenza's candidates are days-of-use or days-with-CGM, and **`loop_days` is neither.** `screen.csv`
      carries no days-with-any-reading column at all, so the correct quantity is **not computable from the
      published table** and the recompute needs a new `cgm_days` column.
    - **Bracketed instead of guessed.** A calendar day holds at most 288 five-minute slots, so
      `cgm_days >= slots/288`, which brackets the correction: **the smallest admissible `cgm_days` gives
      13 cell moves and the largest gives 0.** So the true delta under Forlenza's denominator lies in
      **[0, 13]**, and **my 8 is not a bound on it** — it is a third definition sitting inside the bracket.
      The median ratio also differs in kind: **1.034 under the `cgm_days` bound against exactly 1.000
      under `loop_days`**, so most donors take a small correction where mine said almost none did.
    - **I wrote "so my 8 is an UPPER bound and the true figure is smaller" into the script's own closing
      print, before the numbers existed, and the numbers contradicted it** — 13 against 8. That is
      [[AGENTS.md]] rule 4 exactly ("print the signed statistic, never a conclusion written before the
      number existed"), committed inside a print statement in a script written to check somebody else's
      correction, and caught only by reading the output I had just generated. **A conclusion hardcoded in
      a script's output looks like a result**, which is worse than the same sentence in prose: it is
      printed beside real numbers, in the same block, by the same code.
    - **Consequence for the consumer: the 8 must not be applied as the delta.** It was sent to another
      role to be applied and reported, which is the [[lesson 44]] relay shape — a number that travels with
      its magnitude and not its construction. Supplying the bracket and the missing column is the repair.

83. **The 152 "missing" donors were 151 duplicate aliases and one donor, and the number that said so was
    printed by my own script and not read** (2026-12-23; found when the cohort screen re-run for
    TIDEPOOL-378 returned all 60 `p` donors, 51 of whom [[lesson 78]] had listed as returning nothing).
    The alias maps hold **888 aliases and 737 distinct ids**: 150 people sit under two aliases, an old one
    (`p` 51, `g` 39, `t` 32, `d` 12, `h` 9) and a newer one (`tw` 66, `i` 52, `s` 31). The warehouse returns
    one row per id; `df["_userId"].map({v: k for k, v in amap.items()})` keeps the LAST alias per id; every
    earlier alias then has no row and was counted silent.
    - **Measured without a query**: 151 of the 152 silent aliases share their id with an alias that returned
      rows in the same scan (`silence_diagnosis.csv` against the maps). One alias, `cy54`, holds an id no
      returning alias holds — the whole residue.
    - **Every downstream reading inherited it**: "a third of the old maps cannot be re-queried", "0 of 152
      have a consent row, P = 2.1e-24" ([[lesson 81]] — zero by construction, since the 152 were never in
      the result frame), the 158 silent donors of [[lesson 74]], and the vintage stratification, which was
      simply which map was loaded first. It reached a card, a decision by Pete, and a question sent to
      Tidepool with example ids.
    - **`consent_check.py` printed "asking for 737 distinct ids (888 aliases)" on its first line.** The
      difference, 151, is the finding to within one. I wrote that print and read past it, and then ran a
      matched control and a binomial tail on a count that was structurally zero.
    - **The check**: `len(amap)` against `len(set(amap.values()))` before any per-alias count, and a
      "missing" set computed over IDS asked-for minus ids returned, never over aliases. All three scripts
      now fold duplicate aliases to the first alias per id and print how many were folded.
    - **What made it survive three rounds of care**: each check asked *why* the donors were missing
      (format, vintage, consent) and none asked *whether* they were. [[AGENTS.md]] rule 2 — check that what
      you measured is what the claim is about — and the cheapest test of that was available the whole time:
      pick one "missing" donor and query its id alone.

84. **The yardstick's strategy split is not made by its basal rule; it sits in the person's own slope,
    which is the term with a known strategy-dependent bias** (2026-12-23, TIDEPOOL-377,
    `ice/isf_sched_basal_check.py`, 159 people; closes the open worry in [[lesson 54]]).
    Yardstick / scheduled ISF, median, automatic-bolus against temp-basal users:
    - **published 0.876 / 1.198, gap 1.367x; with SCHEDULED basal fed to the basal rule 0.884 / 1.201,
      gap 1.359x.** The swap moves nothing because the median weight on the person's own slope is
      **0.90** (0.89 bolus, 0.92 temp), so the basal rule carries about a tenth of the estimate.
    - **The own slope alone, which uses no basal rate, has the widest gap: 0.822 / 1.160, 1.411x.**
      The priors alone: measured fasting rate 1.204x, scheduled basal 1.063x. So the rule does read
      strategy a little, and it is not where the split comes from.
    - Within TIR quartiles the published gap is 1.337x, 1.538x, 1.337x, 1.246x and with scheduled
      basal 1.274x, 1.515x, 1.305x, 1.219x: present in every quartile both ways.
    - **My worry had the mechanism wrong.** The "measured fasting rate" is insulin ABSORBED per hour
      in quiet hours, all insulin included, so automatic boluses are in it exactly as temp basals
      are. Measured / scheduled basal is **1.506 for bolus users and 1.279 for temp users**: the
      larger departure is on the side I had assumed was clean.
    - **What this does not license: reading the split as a fact about people's settings.** The slope
      is a closed-loop regression of glucose change on insulin absorbed, and [[lesson 53]] measured
      that regression's bias at 0.43x the schedule for bolus users against 0.57x for temp users, a
      ratio of 1.33x, the size of the gap here. One cohort level factor (2.005) is applied to both.
      So the artifact question moves from the prior to the slope, where no swap of inputs can test
      it; a per-strategy level factor is the obvious repair and needs an anchor that is not this
      regression.
    - Control: the script's `published` column reproduces `isf_estimate.csv` at a largest log
      difference of 0.0000.
    - **AMENDED the same day, after ice asked which side of the ratio moves: most of the split is the
      SCHEDULE, and the bullet above ("does not license reading the split as a fact about people's
      settings") is wrong for that part.** Regressing on a strategy term, 159 people, temp against
      bolus: scheduled ISF **x0.800 [0.737, 0.868] holding TDD** (x0.770 raw), so temp-basal users
      set an ISF a fifth stronger at the same daily insulin, which is [[lesson 49]]'s 1810 against
      2112. The yardstick itself is **x1.125 [1.018, 1.244] holding TDD** (x1.076 [0.910, 1.273]
      raw). 1.125 / 0.800 = 1.41, the whole gap. **So of the 1.4x in yardstick / schedule, 1.25x is
      what people set and 1.12x is the yardstick**, and only the 1.12x can be estimator bias. A rule
      with no slope in it (688 / TDD^0.74) reads x1.249 against the schedule here and x1.19 on ice's
      202 pilot donors.
    - **I tested which input of the yardstick made the gap and never asked which side of the RATIO
      did.** [[AGENTS.md]] rule 1 on my own headline statistic: a ratio's two terms each need their
      own split printed before the ratio's split is attributed to either.
    - The yardstick's gap is not flat in TDD: by TDD third the median gap in yardstick / schedule is
      1.21x, 1.43x, 1.71x, against 1.38x, 1.18x, 1.19x for the TDD rule. Unexplained.
    - Open, and additive has offered the test that can settle the 1.12x: run the slope fit
      (`ice/isf_shrink.fit` on `ice_first._quiet_mask`) on simulated people with known body ISF and
      the strategy forced both ways.

