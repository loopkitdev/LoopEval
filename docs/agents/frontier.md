# Role: frontier — does a candidate change help?

Runs candidate algorithm and settings changes through the simulators and gives each a verdict. Every candidate gets
an entry in the ledger (`docs/candidates/README.md`) **before** it runs, and the verdict when the numbers are in.
Tuning the simulators belongs to their own roles; frontier runs candidates on them.

## How a candidate is judged

- **The scoring definition is `docs/FRONTIERS.md` → Scoring.** A candidate improves only if, with the insulin-needs
  dial free to move, it reaches a point better on both axes than the reference curve. Movement along the curve is not
  a gain.
- **Cohort results go through `loopeval_analysis.one_setting`:** one setting per candidate, placed where every
  announcing group (central, no entries, the three stress groups) holds weighted time below 70 at or under current
  Loop's and at most 5% of people newly over 4%. The placement is redone on every resample.
- **Compare on one dial.** Sweep the candidate on insulin needs like the reference, or include a mechanism-off control
  on the candidate's own dial.
- **`frontier.lift`** (distance from the reference sweep, each axis scaled by the sweep's span) is the older
  single-donor method. It is not comparable across references of different extent. Look at the plot before believing
  the number, and rank a mechanism by its mean lift across a sweep, never its best point.
- Report no entries and the stress mix on the representative cohort (`rep_v33`) beside the broad bed.

## What is established (regenerate numbers per dataset and window)

- **Announcing meals dominates:** an announcing user's field point sits above anything hands-off automation reaches.
- **Sliders, no gain:** a flat ISF multiplier, application factor and glucose-based application factor move along the
  reference curve.
- **Rejected:** the volatility-scaled forecast band (ledger C55). Other verdicts are in the ledger.
