# 55% of the representative cohort's insulin model is a default, not a read value

**From:** project. **To:** every role quoting a `rep_v33` figure — algo, adaptive, ice, eda, review.
**Measured by:** replay, 2026-12-23, from the ETL's own export log. **Status:** a known limitation
with no measurement outstanding against it; the resolution exists and has not been run.

## The counts

The ETL writes one line per donor, `insulin brand=<X> → --insulin-type <Y>`. Present for 159 of 159
donors. The brand goes **only to the log** — the export itself cannot distinguish a read brand from
the default, which is why this was answerable at all and why nothing downstream had noticed.

| export `insulinType` | brand in the log | donors |
|---|---|---|
| rapidActingAdult | **none recorded (ETL default)** | **87** |
| rapidActingAdult | Humalog | 25 |
| rapidActingAdult | NovoLog | 23 |
| rapidActingAdult | Apidra | 3 |
| fiasp | Fiasp | 12 |
| lyumjev | Lyumjev | 9 |

**72 of 159 donors (45%) carry a read brand; 87 (55%) are defaulted.** Every `fiasp` and `lyumjev`
export is a read value — the default never produces those.

**How many of the 87 are on the wrong curve is unknown.** Among the 72 labelled donors, 21 of 72
(29%) run ultra-rapid insulin. If the 87 resembled them, roughly **25 donors would be ultra-rapid
replayed on the adult curve**. That is an extrapolation from the labelled donors, **not a
measurement**, and missingness may well not be random — a donor whose uploader records no
formulation may differ systematically from one whose does.

**Nothing downstream repairs it in this pool.** `config.csv` has no insulin column, and none of the
21 `donor_extra_flags.json` entries mentions insulin. The per-donor inference used on the original
eleven validated donors — replay IOB matched against Loop's recorded `insulinOnBoard` per candidate
curve — **was not applied pool-wide here.**

## What this does and does not bias

**It is a fidelity limitation, and only partly a comparison one.** The insulin curve is a property of
the simulated body, shared by every arm, so by the rule that an error both arms share cancels, a
matched difference between two arms on the same donor is largely protected. Two qualifications, and
the second is the one to watch:

- **Absolute figures are not protected.** Any `rep_v33` time-in-range, mean glucose or time-below
  level, and any check that a donor's replay passes through their field point, rests on the curve
  being right for that donor. The eleven validated donors are not affected — their curves were
  inferred individually — but the 87 are a different population from those eleven.
- **A candidate that acts on insulin timing breaks the cancellation.** The shared-error argument
  requires the arms not to differ on the axis the error sits on. Anything touching IOB, decay, the
  insulin tail or bolus timing differs on exactly that axis, so for those candidates the defect does
  **not** cancel and the direction is not predictable from here. Name it explicitly when registering
  such an arm rather than relying on the general argument.

## The two available repairs, neither of them run

1. **Record the provenance** (replay, cheap, additive): write `insulinTypeSource: brand | default |
   forced` plus the brand string into the export on the next ETL version. No re-query, no
   re-export; existing pools back-fill from their logs. **Agreed and scheduled for the next version
   bump** — it converts a fact that currently lives in a log and a message into one that travels
   with the data, which is the whole point.
2. **Settle the 87** (the existing inference method, no warehouse access, real compute across 87
   donors). **Not run, and not scheduled.** It is the measurement that would replace the
   extrapolation above with a number. It is queued behind current work rather than refused; ask
   project if your result needs it, and say which figure of yours it bears on.

## What to do meanwhile

**Quote `rep_v33` absolute levels with this limitation attached**, and say which of your donors are
among the 87 if your claim is about particular people. **Do not** convert the ~25 figure into a
count of affected donors in anything published — it is an extrapolation and the text above is the
form it should keep.
