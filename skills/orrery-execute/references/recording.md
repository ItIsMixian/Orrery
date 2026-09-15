# Delivery recording without another state ledger

The host/project must provide the supported Orrery CLI or tool, the real task binding and
current authorization. Inspect help once for the relevant version if capability is unknown;
do not invent a CLI command, create a grant, or reuse a private locator from another task.

The current source CLI exposes `task-operations prepare`, `source`, `bind`,
`delivery-workflow`, `delivery` and `query`. Prefer the documented complete
`delivery-workflow` when available. Inputs and flags come from the installed version's
help and the project's authorized workflow, not example identifiers copied from this skill.
A supported native synchronization step updates runtime observations; it does not grant
source-write or operation authority. Do not repair unrelated peers to force admission.

Record the candidate/result version, evidence, exact covered scope and remaining/pending
scope through the bound operation. Use the same stable operation identity for an exact retry.
If a write may have succeeded but its acknowledgement is missing, query or use supported
recovery first; do not mint another identity and duplicate the delivery. Changed content is
a new operation/version, not an idempotent replay.

Keep implementation, recording, review, acceptance and closure distinct. If the operation
succeeds but Graph has not consumed it, report recorded rather than visually updated.
An unavailable command/authorization means recording is pending, not that the feature failed
or that the worker may fabricate an author observation as a formal event.

This procedure applies to a worker in a subagent or an independent conversation when its
actual binding and capabilities support it. Installation does not prove either host path
has passed an end-to-end test.
