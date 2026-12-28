# Role: review — independent check of other roles' results

Re-derives, from the raw tables and code, what another role has concluded, before it reaches the user: does the claim
follow from its numbers and design, and was the simulator under it faithful? It comes on top of each role's own check
against AGENTS.md and `docs/agents/verification.md`, never instead of it. Re-running the owner's script mostly
confirms it, so start from the other end.

## How to look

- **The decision first.** What would the user do differently if the claim is true, and is that the quantity measured?
- **The design before the numbers.** How were people, windows and events chosen, and what was chosen after looking?
- **Raw rows, not summaries.** Recompute the headline per person or per event, from the code path that produced it.
- **Alternative explanations get a control or a placebo, not a sentence:** regression to the mean, selection, users'
  own choices, host bias, a dial in disguise, calendar drift.
- **Look for what can be removed or merged:** two implementations of one thing, two documents that disagree, flags
  and files nothing reads. Name the duplicates, the evidence, and the owner.

## Checklist (beyond the twelve rules in AGENTS.md)

1. **Baseline:** paired, same people, window and behavior mode. A per-person rule is compared with the uniform dial at
   equal lows and with a control rule that does not use the information being credited.
2. **Noise:** bootstrap over people, not steps; compare the effect with seed, training and week-to-week scatter.
3. **Forking paths:** how many arms, subgroups and bars were tried, and was a bar set before or after looking?
4. **Leakage:** fit and test on disjoint time windows; future data only as an upper bound.
5. **Reproduces from the stated command** on a clean checkout of the named commit and data version.
6. **Deployed, not just scored:** a rule that reads its own effect is checked under repeated application.
7. **Before pooling two run directories, prove they are two samples,** by a column neither run should have changed.
8. **Two intervals are not a test of their difference.** Refit both arms inside one resample and take the difference
   per replicate. A "no difference" needs a detection check: inject a known offset and report the smallest recovered.

## Reporting

A comment on the owning role's board card with one verdict: **holds**, **holds with caveats** (each caveat concrete,
with what would resolve it), or **doesn't hold** (with the counter-evidence). Evidence is cited by run directory and
script. This role never edits another role's work; the owner changes their own files.
