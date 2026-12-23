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

**It is a fidelity limitation, and less of a comparison one — but less protected than first written
here.** Both paragraphs below were **reasoned from how the replay is built, not measured**, and
replay amended project's first version of them on 2026-12-23; they are marked as reasoning because
nothing has measured the size of the contrast residual.

**The insulin type is not only a property of the body: the same field drives the controller's own
model.** It sets the controller's IOB and forecast as well as the simulated body's response to
insulin. So a defaulted donor carries **two** defects, not one: a controller that may not be the one
the field ran — which shows up as a dose-fidelity gap against the recording **before any candidate is
involved** — and a body with the wrong absorption shape. An earlier version of this section said
"a property of the simulated body, shared by every arm", which covers only the second.

**The cancellation is exact at identity and weakens with distance from the field's dosing.** At
identity the error cancels exactly: the insulin effect removed from the field trace and the one added
back use the same wrong curve. Away from identity, only the **difference** in insulin between the arm
and the field passes through the wrong curve, so each arm's error scales with how far that arm
departs from what the field delivered — and **two arms that depart by different amounts do not cancel
each other.** In replay's wording: *cancels exactly at identity; in a contrast, the residual grows
with each arm's departure from field dosing, so arms at different distances from the field are not
protected by the cancellation argument.* Protection is best for small, similar departures and worst
when one arm sits close to the field and the other far from it.

Two qualifications follow, and the second is the extreme case of the paragraph above:

- **Absolute figures are not protected.** Any `rep_v33` time-in-range, mean glucose or time-below
  level, and any check that a donor's replay passes through their field point, rests on the curve
  being right for that donor. The eleven validated donors are not affected — their curves were
  inferred individually — but the 87 are a different population from those eleven.
- **A candidate that acts on insulin timing breaks the cancellation outright.** The shared-error argument
  requires the arms not to differ on the axis the error sits on. Anything touching IOB, decay, the
  insulin tail or bolus timing differs on exactly that axis, so for those candidates the defect does
  **not** cancel and the direction is not predictable from here. Name it explicitly when registering
  such an arm rather than relying on the general argument.

**What exists as evidence, for scale only.** When the original validated donors had their insulin
type corrected, **absolute** outcomes moved: one donor's whole-trace time in range 87.8 → 90.3, and
another's time below 54 from 2.02 to a clean field match once Fiasp and the override fixes were in.
Those are absolute levels on single donors, not arm contrasts, so they support the "absolute levels
are not protected" half and **say nothing about the size of the contrast residual**.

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
