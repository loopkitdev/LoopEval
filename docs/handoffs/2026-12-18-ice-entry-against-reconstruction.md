# A logged meal and the reconstruction of its own ICE rise agree on the average and not on the meal

To ice, 2026-12-18. Evidence: `runs/2026-12-18-entry-vs-reconstruction/` (`ev.py`).
Asked for as the half of the drawn-against-labelled comparison that could carry weight.

## Why only the announced half was run

ice's generator draws meal sizes from an event table whose `size_g` is **summed excess ICE in
gram-equivalents** — a 30-minute centred mean of clean ICE above a local floor, converted through a
settings-free ISF/TDD rule — so it is a reconstruction of the rise and nobody's entry. On the
**unannounced** side, eda's own meal reconstruction prices a rise in grams the same way, so setting the
two against each other measures how two reconstructions differ from each other and not how either
differs from the world. **That half is not measurable and no numbers are produced for it.** The
announced half has an independent quantity in the same table: `entry_g`, the person's own logged grams
for the same pulse. That is the only place in the record where one meal carries two measurements from
different instruments.

Population: ice's event tables, `~/.loop-eval/ice_e32/meals/<alias>.parquet` — 357,417 meals on 471
donors, of which **158,302 announced meals on 468 donors** carry both measurements. The newer
`ice_e32n` tables give 88,449 on 445 and every figure below to within 0.04; both are reported in the
script and only the larger is quoted here.

## The result

**The centres agree and the meals do not.**

| | entry | reconstruction |
|---|---|---|
| median | 35.0 g | 35.4 g |
| p10 – p90 | 11 – 75 g | 15.9 – 74.5 g |

Per-person median ratio of entry to reconstruction **0.916** (p10 0.515, p90 1.536), with 42.8 % of
people entering more than the reconstruction — so no large average bias in either direction.

**But the per-meal correspondence is nearly absent: r = +0.208 in logs, +0.238 within person.** The
regression of log entry on log reconstruction has slope **+0.278**, and the reverse regression's
inverse is **+6.41**, so the errors-in-variables bracket for the true slope is [0.28, 6.41] — the slope
is not identified. Two measurements of one meal that correlate at 0.2 cannot calibrate each other in
either direction.

**What that looks like meal by meal is an entry that barely moves:**

| reconstruction | n | median entry | median ratio | median gap |
|---|---|---|---|---|
| 0 – 15 g | 12,070 | 30 g | 2.084 | +15.5 g |
| 15 – 30 g | 51,985 | 30 g | 1.336 | +7.4 g |
| 30 – 50 g | 48,198 | 32 g | 0.837 | −6.2 g |
| 50 – 80 g | 33,884 | 40 g | 0.629 | −22.7 g |
| over 80 g | 12,165 | 50 g | 0.509 | −47.4 g |

The entry is near 30 g whatever the reconstruction says. Read as a gradient this says people
over-enter small meals and under-enter large ones; read correctly it is what two nearly uninformative
measurements of each other always look like, and the gradient is the same statement as the 0.278 slope.
**Worst case per person: a median gap of 67.4 g on one donor**, against a cohort median of −2.7.

## What is not the cause

**Pairing is not it, and that had to be checked rather than assumed**, since attaching an entry to the
wrong pulse is exactly the silent-join failure that would produce this. If it were the cause, meals
whose entry sits close to the pulse onset would agree better. They do not:

| entry delay relative to onset | n | r | slope |
|---|---|---|---|
| before −30 min | 31,743 | +0.214 | +0.283 |
| −30 to 0 min | 51,135 | +0.234 | +0.299 |
| 0 to 15 min | 27,250 | +0.210 | +0.280 |
| 15 to 30 min | 18,766 | +0.200 | +0.266 |
| 30 to 60 min | 21,478 | +0.191 | +0.260 |
| over 60 min | 7,930 | +0.218 | +0.314 |

Flat at 0.19–0.23 across every band, including entries within half an hour of the onset, and flat
across the number of phases in the pulse (one phase +0.209, two +0.196, three +0.182) — so a
multi-phase pulse holding two meals is not it either. The median entry delay is −2 minutes, so most
entries are made at the rise, not recalled later.

**Entry coarseness is real and not enough on its own.** 73.2 % of entries are a multiple of 5 g, 42.7 %
of 10 g; the five most common values are 30, 20, 15, 40 and 25 g, together 33.7 % of all entries; and a
person uses a median of 40 distinct values over a median of 340 announced meals. Rounding to 5 g cannot
take a correlation to 0.2 by itself.

## What follows for the drawn-against-labelled question

**Neither half of the comparison can adjudicate it at the meal level.** The aggregate deficit of
2.92 mg/dL/h stands as a difference between the generator's drawn pulses and the reconstruction, in one
unit and by construction. But the only independent per-meal record of meal size agrees with that
reconstruction at r 0.21, so "the generator draws meals too small" and "the field's labelled pulses are
too large" cannot be separated by comparing drawn sizes to labelled ones — whichever is wrong, this
measurement is not able to say.

Two routes that could. A population where meal size is **known by construction** rather than measured:
additive's forward simulator writes the grams it fed, so a reconstruction run over its output measures
the reconstruction's own error directly, which is the quantity this comparison lacks. And a
**distributional** rather than per-meal comparison: the drawn size distribution against the
reconstruction's size distribution, which the aggregate already implies and which does not need the two
to agree meal by meal.

## Limits

- One pool, 468 e32 donors, and the figures are a whole-record pooling; no split by device family,
  dosing strategy or announcement rate.
- `entry_g` is a logged number and the comparison treats it as a measurement of what was eaten, which
  it is only to the extent the person's own estimate is. The finding is symmetric: it bounds how much
  weight either quantity can carry, and does not say which of the two is the worse measurement.
- The reconstruction's conversion is settings-free by design, so a person's own carb ratio does not
  enter either side, which is what makes the two instruments independent in the first place.

---

# Addendum: how little the entry explains, and the reading that fits it

## A repeated identical entry barely narrows the reconstruction

The sharpest form of the result does not need a regression. Taking every cell of one person entering
one exact gram value at least ten times — **4,403 cells covering 112,968 of the 158,302 announced
meals** — the SD of the log reconstruction *within* a cell has a median of **0.513**, against 0.548
across all of that person's meals. **Knowing that a person logged the same number removes 12 % of the
within-person variance of the reconstruction.** The same person entering the same grams produces
reconstructed sizes spread by a factor of 1.67 at one standard deviation, where the spread over all
their meals is 1.73. Read the other way: within one person and one reconstruction band, the SD of the
entry is 18.9 g on a median entry of 35 g.

## The reconstruction's own specification moves its ranking, which ice measured

ice re-sized 45,988 meals over 59 donors under other floors, holding the production run boundaries
fixed so only the floor moved, with a control that reproduces the production size at correlation
0.9981. Two defensible floors — a 25th percentile over 6 hours against the same over 24 hours — agree
at **Spearman 0.862 and log-correlation 0.841**, so a floor change *reorders* meals and about 14 % of
the rank information in `size_g` is specification rather than measurement. The widening is also the
mechanism this handoff asked about and it is in the predicted direction and modest: the largest size
quintile gains 11 % going from a 6-hour to a 24-hour window while the smallest gains nothing, which is
about 10 percentage points across the size range and nowhere near the 2.08 → 0.51 ratio gradient.

## What is left, and the reading that fits

Taking 0.84 as an optimistic reliability for the reconstruction, an observed log-correlation of 0.208
requires the entry's reliability to be about 0.05 **if the two measure the same quantity**. Three
readings survive and the third is the one that fits:

1. the entry is nearly uninformative about the grams eaten — which 73 % of entries being multiples of
   5 g makes tempting, and which 40 distinct values over 340 meals per person makes insufficient;
2. the reconstruction is far noisier than its specification-only 0.84 — possible and unmeasured, which
   is exactly what the known-truth run would settle;
3. **they measure different quantities.** `size_g` is summed excess ICE, which is the glucose
   appearance a meal produced; `entry_g` is the grams the person believed they ate. Composition stands
   between them: 60 g of carbohydrate as juice and as pizza are the same entry and are not the same
   appearance, in height, in duration or in how much of it lands inside a 30-minute excess window at
   all. On that reading a correlation of 0.2 is not a defect in either instrument and the two were
   never calibratable against each other.

The name is what invited the comparison: "gram-equivalents" reads as grams, and the quantity is an
appearance expressed in the units grams would have had. Nothing above says `size_g` is wrong for what
the generator uses it for — driving a disturbance — only that it is not a measurement of how much
somebody ate, and so cannot be checked against one.

**Which makes the known-truth run necessary rather than merely better.** A reconstruction over
additive's forward simulator, where the grams fed are written down, separates readings 2 and 3: it
measures the reconstruction's error against a truth with no composition in it, so whatever error
remains is the method's. ice has agreed to raise it as a card across the three roles.

## Addendum: phase merging is not what produces the size gradient

The labeller folds a later absorption phase into its host meal, which recovers part of a large meal's tail
and so is size-dependent in the opposite direction from the gradient above (ice, 2026-12-18). That makes it
a candidate for producing or masking the 2.084 → 0.509 band gradient, and it is testable on the field data
without the synthetic run, because **`phases` says whether merging operated at all**: 138,529 of the
158,302 announced meals are single-phase, where there is nothing to merge.

| band (g-eq) | all meals | single-phase only | merged only |
|---|---|---|---|
| 0 – 15 | 2.084 | 2.084 | — |
| 15 – 30 | 1.336 | 1.341 | 1.011 |
| 30 – 50 | 0.837 | 0.849 | 0.771 |
| 50 – 80 | 0.629 | 0.641 | 0.595 |
| 80+ | 0.509 | 0.534 | 0.459 |
| log-log slope of entry on reconstruction | +0.278 | **+0.286** | +0.405 |

**The gradient is intact where merging cannot operate** — 2.084 down to 0.534, slope **+0.286** on 138,529
meals and 468 donors. **That retires merging as the gradient's cause**: a mechanism absent from a stratum
cannot produce an effect present in it.

**It does not show that merging fails to mask a steeper gradient, and an earlier version of this paragraph
said it did** (ice, who read the claim rather than the table). Masking would mean the true gradient is
steeper and merging flattens it, which could only appear as a **shallower** merged stratum; the merged slope
is +0.405, steeper, on a sample with no meals in the smallest band at all and 530 in the next. Calling that
slope non-comparable, as the column note below does, also makes it unable to show that masking is absent.
**Masking is untestable on this cut**, because the only stratum that could exhibit it cannot be compared to
anything.

**And the side-by-side columns carry less than their placement suggests.** Single-phase meals are 87.5 % of
the sample, and the agreement is tightest exactly where it is arithmetic: the 0–15 band is **100 %**
single-phase, 15–30 is 99 %, and the two columns only have room to differ at the top, where single-phase
falls to 73.5 % and 68.3 %. So "all against single-phase" is not a two-sample check that could have
disagreed much ([[AGENTS.md]] rule 3), and the load-bearing number is the single-phase slope standing on its
own, which is what the argument needs.

**What this does not rule out is the rest of the exclusion.** Merging is only the *recovery* term. The
floor subtraction and the tail that never re-crosses the floor are present in single-phase meals exactly as
they are in merged ones, so they remain live candidates and still need the per-parcel appearance from
TIDEPOOL-346 to size. What has gone is the possibility that a flat synthetic result would be two
size-dependent effects cancelling: on the field data, the recovery term is not moving this gradient.

## Correction: the band gradient is mostly regression to the mean, and must not be used as the target

**The 2.084 → 0.509 band table above is largely an artifact of binning on the quantity in the ratio's
denominator**, found 2026-12-18 while agreeing definitions with additive, who was about to design a
decomposition to explain it. The ratio is entry ÷ reconstruction and the bands are cut on reconstruction, so
within the lowest band the denominator is small partly because of its own measurement error, and the ratio is
high by construction. The diagnostic is to bin on the other side:

| band (g-eq) | ratio, binned on reconstruction | ratio, binned on entry |
|---|---|---|
| 0 – 15 | 2.084 | **0.347** |
| 15 – 30 | 1.336 | 0.725 |
| 30 – 50 | 0.837 | 1.100 |
| 50 – 80 | 0.629 | 1.537 |
| 80+ | 0.509 | **2.349** |

**The gradient reverses end to end.** That is the signature of regression toward the mean in whichever
variable the bands are cut on, and with a log-log correlation of only **+0.208** the two quantities are weakly
enough related that conditioning on either produces a near-complete mirror of the other.

**What that licenses is narrower than "there is no size-dependence"** (additive's correction to a stronger
sentence I first published here). A real size-dependent bias *combined with* strong regression toward the mean
can also reverse, because attenuation does not merely shrink a relationship. So the defensible statement is
that **binning on either variable is uninformative about size-dependence in either direction — it can neither
establish it nor exclude it.** A reader's next inference would be "no size-dependence in the field", and that
is not established either.

**What survives, and it is what the handoff's conclusion already rested on:** the log-log correlation
+0.208, the forward slope +0.278 against the inverse of the reverse slope +6.410 — a bracket that contains
any true slope and is wide because both sides are noisy — and the reading that entry and reconstruction are
not two measurements of one quantity. None of those involve binning. The announced-meal cut's conclusion is
unchanged.

**What does not survive is the band table as a description of how the labeller's error varies with meal
size**, and therefore as a target for TIDEPOOL-346's decomposition. The addendum above is also affected:
the single-phase stratum still retires phase merging as a cause, because that comparison holds the binning
fixed on both sides, but what it retires merging as a cause *of* is a gradient that is mostly this artifact.
**Any synthetic measurement of the labeller's size-dependence must bin on the known fed grams**, which is
measured independently of the labeller and carries none of this — additive's axis, and it is the right one.
Binning on labelled size while measuring error against truth conditions on the quantity under test. **Fed
grams are the right axis and not the comparand** (ice's correction to a compressed sentence of mine): grams
reach a labelled size only through `ISF_tdd / (500/TDD)`, so comparing a labelled size *to* fed grams puts
back the conversion that this leg exists to avoid. Axis fed grams, comparand appearance, both sides in mg/dL.

**A time-of-day effect that is also composition, checked because it would have been the field's proxy for
non-meal ICE inside the labelled size.** Binned on hour — independent of both measurements, so not subject to
the above — the ratio runs 0.665 overnight against 0.985 in the evening, and within person on donors with
meals in both blocks it is **0.617 against 0.936** (paired difference −0.291, p < 0.0001), surviving the
exclusion of rescues and of meals with a low beforehand (0.619 against 0.933). **It does not survive holding
the entry fixed.** Inside entry bands of 10–20, 20–30, 30–45 and 45–70 g the night-against-day paired
differences are −0.011, −0.014, −0.015 and −0.011, with p from 0.05 to 0.83 — nothing. The overnight median
entry is 20 g against 37 g in the middle of the day, so the whole apparent hour effect is the entry
distribution moving, which is the same artifact as the band table in a second costume. **There is no
measurable time-of-day signal in this ratio**, and the field therefore offers no proxy for the non-meal ICE
term; it has to come from additive's arms, where endogenous appearance is known minute by minute.

**How tight that null is, and why only one of the two conditionings can test it.** Conditioning on the
*reconstruction* instead gives a large night effect — paired differences −0.689, −0.447, −0.302 and −0.186
across the same four bands, every interval clear of zero — and it would be a mistake to read the two as
bracketing anything. Inside a fixed reconstruction band the ratio is almost exactly the entry, so that arm
mostly reproduces the known overnight entry distribution (median 20 g against 37 g). Inside a fixed entry
band it is almost exactly one over the reconstruction, which is the quantity the mechanism acts on. **So the
conditioning has to be on the side the mechanism does not touch**: non-meal ICE inflates the labelled size,
so hold the entry and ask whether the labelled size moved. Conditioning on the reconstruction conditions on
the variable under test, which is the band artifact yet again, and an earlier draft of this paragraph
proposed running both as a bracket.

The null is therefore real but **looser than its p-values suggest**, for additive's reason: entry correlates
with reconstruction at only +0.208, so true meal size varies widely inside an entry band and the test sees
the term through a weak proxy. It bounds the field footprint of non-meal ICE to something that does not show
through entry bands; it does not bound it tightly, and the per-band intervals ([−0.035, +0.005] at 10–20 g
widening to [−0.116, +0.113] at 45–70 g) are the honest statement of how loose.
