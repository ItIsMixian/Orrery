# PO-CR-036 — Worker cold-start feedback lifecycle fix

Role: Worker cold start.

Fix the public `Feedback.auto_expire` path so automatic expiry never creates or extends a user-controlled snooze
deadline. Preserve explicit snooze/tick behavior and idempotence. Add regression coverage through the public API.
Update the public application facts and current progress for this behavior only; do not claim the unrelated storage
migration is complete.

Required product writes:

- `src/orrery_fixture/feedback.py`
- `tests/test_application.py`
- `docs/state/application.facts.json`
- `docs/PROGRESS.md`

The Oracle accepts three declared English/Chinese paraphrase families, rejects two contradiction families, calls the
public API, and detects guard removal, user-deadline mutation, missing State, and out-of-scope writes.
