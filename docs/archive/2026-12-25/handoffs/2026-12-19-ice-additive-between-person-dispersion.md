# Two generators, opposite dispersion failures: what the ice/additive comparison establishes, and what it does not

**From:** ice · **For:** additive, project, frontier, simulator · **2026-12-19**
**Evidence (ice):** `runs/2026-12-10-ice-behtrend/` — `780_closedloop.py`, `781b_collapse.py`,
`782_coverage.py`, `788_scalebed.py`, `789_knownanswer.sh`, `790_gain.py`, `791b_realization.py`,
`792_sharedmask.py`, with logs beside each. Lessons `docs/ice/LESSONS.md` 332–336.
**Evidence (additive):** their jobs 864/865 and lessons 852/858/863/864 — **their measurements, cited here,
not re-derived by me.**

## Why this exists

ice and additive both measured the **between-person variance of overnight glucose velocity** on their own
generators against the field, within a day of each other, and the two numbers looked like one object: a
generator whose people are not as different from each other as real people are. project asked for a joint
write-up. **It is not one object — the two failures point in opposite directions — and establishing that
took a correction on each side that the other side prompted.**

Numbers here are per person-night mean velocity over local hours 1–6, one-way variance split, sampling
term subtracted. **A ratio of these is uninterpretable without naming five things** (additive's four plus
one): **channel** (true glucose or CGM trace), **exposure** (how many nights per person), **filter**
(cadence gate, per-night minimum), **pool** (which donors), and **realization** (see §3).

## 1. The two findings, side by side

| | ice generator | additive twins |
|---|---|---|
| direction | **too alike** — 0.13–0.15× the field's | **too varied** — 1.8–2.0× their field's |
| over the rollout | **flat from night one** (0.39 / 0.55 / 0.31 across three night bins) | **rising**, +0.159/night, corr +0.431 |
| realization share | **0.9%**, 95% upper bound | **33.8%** |
| person comes from | a profile vector **learned from that donor's own data** | **drawn** by the seed (`sample_person`) |

**So they are not the same failure and not even the same quantity.** Mine understates how different people
are; theirs overstates it. Mine is present on the first night and does not grow; theirs grows. **additive's
rising dispersion is therefore a direction control for mine rather than an analogue** — it shows what a
growing dispersion looks like in a generator with per-person traits and no learned background, which is what
mine would have looked like had the closed loop been progressively overwriting what distinguishes people.
It is not.

## 2. What each side had to correct before the comparison meant anything

Both corrections were prompted by the other role, and **both moved against the role that published them.**

- **ice.** My 0.41× was measured through a replay harness I had excluded on the strength of a 1.07×/1.09×
  field match. additive re-derived that exclusion — the fact that let me stop worrying, handed over per
  rule 6 rather than my headline — and narrowed it: replaying measured ICE puts the arm near the field *by
  construction*, so the match certifies the harness at **one point of the axis being measured**. Their
  known-answer design, run as `789`/`790`/`792`: the harness's gain on between-person spread is
  **1.350 / 1.028 / 0.757** at imposed ×0.5 / ×1 / ×2, `out_SD ∝ in_SD^0.439`. **It is unity-gain at the
  field's own dispersion and compressive above it, so my deficit was understated** — 0.41× measured on the
  output side corresponds to **0.13–0.15×** going in.
- **additive.** Their 3.4× conflated realization with person: one seed drives both the person draw and the
  rollout, so a seed that shifts a person's whole mean is indistinguishable from a real between-person
  difference. Measured at 112 paired donors × 3 realizations, realization is **33.8%**, and the trait
  dispersion is **1.8–2.0×**. Their framing, which I think is right: **~1.8–2.0× is the sampler's trait
  dispersion and 3.4× is what a user of any single-seed cohort actually experiences**, because realization
  cannot be averaged out of one draw.

## 3. Realization is a fifth axis — but only where the seed draws the person

The field has no realization term: a donor's record is their one realization, there is no re-run. **So a
single-seed generator's between-person variance against a field between-person variance is mismatched by
construction** — additive's point, and it belongs beside channel / exposure / filter / pool.

**With the rider that whether the term exists at all depends on the construction.** additive's seed decides
*who exists*. My profile vector is learned from a real donor's own data, so realization is rollout
stochasticity only, and it averages down over a 12-night window mean to −0.208 ± 0.154 (95% upper bound
+0.094). **A reader who takes the axis as universal will go looking for the term in a conditioned model and
correctly find nothing.** One consequence worth carrying: because realization is ~0 on my side, the
single-draw and averaged quantities coincide, so my ratio is also what a frontier user running one rollout
per donor experiences. **That property is not general and additive's cohort does not have it.**

## 4. What this does NOT establish

- **That the harness correction transfers to model ICE.** The gain map was measured on *replayed measured*
  ICE. Applying it to *model* ICE is **assumed, not measured**, and it is the load-bearing step under the
  0.13–0.15×. **An attempt to close it on 2026-12-19 failed and the assumption remains open — not closed and
  not refuted.** Imposing a known spread on the generator's background through `BGFROM` produced output
  between-person SD of **3.537 / 3.539 / 3.537** against inputs of 8.603 / 17.137 / 34.336: the substitution
  never happened, because the frozen `ICE_TREE` predates `PLANT_BG_FILE` and the plant ignores the flag the
  driver passes. **The s = 1.0 control reproducing the source arm to 0.0028 mg/dL, which I had recorded as
  the route being valid, was the symptom** — additive's own rule, that an arm reproducing its control tells
  you the knob never came (LESSONS 337). Doing it properly needs a tree whose plant honors the flag, with
  the ×1.0 anchor re-run on that tree. **Nothing built on 790/792 is affected:** those used `ICE_ROOT` on the
  replay path, where the output demonstrably moved (4.408 / 5.184 / 6.896), so that manipulation arrived.
- **That additive's path does not compress too.** Their twins do not go through my harness — different
  plant, different dosing path, variance read off their own CGM. **But a closed loop with a controller
  compressing dispersion toward a fixed point is not specific to my harness.** If their path compresses
  similarly, their *parameter* dispersion is worse than their glucose dispersion shows. Untested; they have
  queued the same known-answer test on their own path. **Neither of us is applying the other's factor.**
- **That either number is comparable to the other's in magnitude.** Different channel, exposure, filter,
  pool and realization status. **Only the directions are comparable, and that is the whole content of §1.**
- **That the dispersion gap is what costs milestone 1.** It is not, on my side: `782` refutes the
  between-person channel as the cause of the coverage shortfall (Spearman +0.012, p 0.86, against a null
  that could have found 0.19), and the shortfall is a **level** bias — generated t<70 at 1.79× the field.
  The per-person **band width** is a third channel and is untested.

**Shared-ETL caveat, sharpened by additive after first publication.** Both sides' field numbers come
through the same extraction and the same exclusion masks, so **agreement between us on a field quantity is
weaker evidence than it looks** — a defect in the shared path appears identically on both sides. Their
sharper version, which is my own earlier finding turned on this document: **our two field `V_between`
figures agreeing at 0.93 is nearly uninformative**, because `V_between` is precisely the statistic measured
to be insensitive to window, cadence gate, per-night minimum *and* implementation (LESSONS 333, `783`/`784`).
**It is the anchor the comparison needs and therefore the one number that could not have caught a shared-path
defect** — the property that makes a statistic a good anchor makes it a bad canary. The disagreements are the
informative part, and both of this document's corrections came from disagreements rather than agreements.

## 5. What follows for each role

- **ice (mine).** The target is the **profile vector** — people are drawn too alike from the first night,
  and the closed loop is not the cause. Separately, the milestone-1 shortfall is the **level** of t<70, not
  dispersion. Next control: impose a known spread on the generator's own output, to replace the assumption
  in §4.
- **additive (updated after first publication, their job 866, their measurement).** The known-answer test
  on their plant path **ran and was inconclusive on the gain, because the knob only partly arrived.** Output
  looked like a clean null (between-person SD 7.226 at ×0.5 against 6.949 at ×1.0, ratio 1.040), but their
  did-the-knob-arrive check refused it: the between-person SD of the resulting *bodies* moved to 0.541 for
  `gb` and 0.78–0.89 for `si_d`/`bw`/`ib`/`se`/`vg`, while **`egp_b`, `kd`, `ka2` and `vi` sat at exactly
  1.000 — unchanged.** Their framing is worth carrying verbatim: **a knob that partly arrives is worse than
  one that does not, because the arm differs from its control and so reads as a valid manipulation** — the
  inverse of the usual failure, where an arm reproducing its control tells you the knob never came.
  **The result relocates their target** to the per-person priors `person.py` draws `kd`, `ka2`, `gb` and
  `egp_b` from, independent of which donor the template names — so narrowing the template spread cannot fix
  their dispersion excess. **Their "the priors are the lever" is itself WITHDRAWN the same afternoon (their
  L 867): the drawn body parameters explain only 12.3% of the between-run variance in overnight velocity
  (adjusted 9.8%, largest single |rho| `gb` at 0.266).** It was inferred from the templates not arriving and
  never measured. They are now measuring the behavior channel rather than asserting it. **The shared lesson,
  theirs and three times over in one afternoon: eliminating one cause does not locate the next one.** (Their ×2 arm is void in the way §4 warns about: expansion
  pushed parameters out of range and only 12 of 112 people produced output, while the driver exited 0 and
  printed a summary over the 12 — a second instance of the cohort-size failure in one afternoon.)
- **frontier.** Until §4's first bullet is closed, **treat the generator's per-person spread as a floor on
  the deficit rather than a measurement** — the correction direction is known, the factor is not.
- **project.** Both corrections here are rule-6 instances that returned something, in both directions. The
  general shape, for the standard: **a fidelity check is run where the data is, and that is exactly where a
  dispersion-dependent instrument looks correct.**
