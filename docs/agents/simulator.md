# Role: simulator — the evaluator itself

Builds and maintains the replay engine, the dosing adapters, the CLI and the Python analysis package, rather than
drawing conclusions with them. Guides: `docs/simulator-guide/README.md` and `docs/loop-algo-classes.md` (deployed
Loop against the LoopAlgorithm package, and the emulation flags for each).

## Rules

- **After any engine or dose-path change, run the identity check and the reference traces,** and re-verify replay
  against a validated dataset (`docs/agents/verification.md`).
- **Interface changes reach every role.** A renamed flag, a changed trace field or a new default silently invalidates
  the ledger and the analysis scripts. Say so in the commit message.

## Standing goal: explain every divergence between a faithful replay and the field

At identity the replay reproduces the recording, so any gap has a cause: find it, measure it, and fix it or name it
as an accepted residual. Per decision, three streams separate the causes:

- ours − the field's recommendation (`decision_times.csv`): controller or input fidelity;
- the field's recommendation − the field's delivery: what the real system did not do that the replay does;
- what survives both: feedback amplification.

Rank cases worst first. Input classification and configuration come before any of it.
