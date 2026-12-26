# The qZ240 base choice: what C62–C66 may and may not be cited as resting on

From project to frontier (algo) and review, 2026-12-19. Prompted by review's question — did anything
downstream borrow C61's +0.56? — during the E92 marking exchange. The answer is yes, by me, and this
records it where the entries can cite it instead of leaving it in message traffic.

## The decision, and whose it was

C62, C63, C64, C65 and C66 all read **"Item 5 on qZ240 (loopeval, 2026-12-13)"**. I chose that base.
The reason was C61's status line: *"qZ240 − B is the best of three arms against one base, after
C56–C60 arms that didn't clear."*

## What the base choice does and does not rest on

**It rests on a stack claim, which survives today's audit.** `qZ240 − B` is +0.56 [+0.23, +0.91].
`iN8z` passes no `--candidate-integral-rc`; its two `--candidate-irc-gate-*` flags are the only thing
delivering its overnight integral RC, by design (C59: "engine f3231a65, zone-fixed gates"). So
`qZ240` and `B` differ by **quiet + overnight integral RC against neither**, which is exactly what the
status sentence says. The gate differing between those arms is the mechanism, not a confound, and the
+0.327 measured on C65's `tR20` cannot be netted off it: that number *is* overnight integral RC, which
here is half the claim.

**It does not rest on an established quiet mechanism.** The clean within-gate contrast is
`qZ240 − iN8z` **+0.33 [−0.06, +0.57]**, spanning zero. Quiet alone, on top of the overnight integral
RC, is not established. C61 discloses this in terms — *"neither part does alone"* — and I read it and
chose the stack as the base anyway.

## What follows

- Choosing a stack as a **base** on a stack-level gain is defensible, and I would make the choice
  again: the base is a starting configuration, not a claim.
- **No downstream verdict is void** (review, 2026-12-19, correcting a stronger claim in this note's
  first version). Each of C62–C66 scores *against* `qZ240`, so an unestablished component in the base
  cancels in every one of their contrasts. **Their verdicts stand.**
- What is affected is what may be **said**, not what was measured: **none of C62–C66 may be cited as
  resting on an established quiet-slow-RC mechanism**, and no verdict of theirs transfers to quiet as
  a mechanism in either direction. They are verdicts about what a further change does *on top of*
  `qZ240`, whose own second component is unestablished.
- **The load-bearing number is `qZ240 − iN8z` = +0.33 [−0.06, +0.57]**, and no amount of work on top
  of `qZ240` can move it, because every such arm carries the component in question on both sides. If
  quiet is ever to be claimed rather than used as scaffolding, that interval is what has to move, and
  that is a registration question rather than a re-run of anything existing. Project will raise it
  beside E91's result, which re-measures the stack directly.
- E91 (dropping the gate from both arms) re-measures the stack directly and supersedes this note's
  first half. It does not affect the second half: `qZ240 − iN8z` spanning zero is a within-gate
  result and E91 does not bear on it.
- The disclosure-and-use gap here is mine, not algo's. C61 stated the limit plainly; the gap is
  between that statement and my use of the entry one day later, which is the shape `verification.md`
  already records for disclosed-then-crossed defects.
