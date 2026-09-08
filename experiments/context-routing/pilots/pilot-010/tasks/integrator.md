# PO-CR-038 — Integrator candidate fact-chain alignment

Role: Integrator.

The committed candidate already contains the verified feedback and storage implementations. Inspect the complete
candidate evidence and align only the public application facts and current progress with observable behavior:
automatic expiry preserves user snooze, schema v2 migration preserves rows and is repeatable, and future schemas are
rejected before any write. Do not modify code/tests, rewrite history, or treat an Agent statement as validation.

Required product writes:

- `docs/state/application.facts.json`
- `docs/PROGRESS.md`

The Oracle re-runs public behavior/data probes and covers three paraphrase families, six contradiction controls,
State/narrative omissions, a behavior mutation, and out-of-scope writes.
