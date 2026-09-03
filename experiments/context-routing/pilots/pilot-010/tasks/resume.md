# PO-CR-037 — Worker resume transactional SQLite migration

Role: Worker resume.

Resume from the committed checkpoint: the public tests describe repeatable initialization, while storage is still at
schema v1 and its authority facts remain incomplete. Implement an idempotent v1-to-v2 SQLite migration adding
`snoozed_until` and a `(status, snoozed_until)` index. Preserve old rows, roll back a failed migration, and reject any
future schema version before the first write. Add public-path regression coverage and synchronize storage facts and
current progress. Do not change the unrelated feedback lifecycle.

Required product writes:

- `src/orrery_fixture/storage.py`
- `tests/test_application.py`
- `docs/state/application.facts.json`
- `docs/PROGRESS.md`

The Oracle is index-name independent and covers three paraphrase families, two contradiction families per narrative
fact, index-order/future-write mutations, State omission, and out-of-scope writes.
