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
