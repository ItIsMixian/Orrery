---
name: orrery-review
description: Review candidate work against its Orrery scope and evidence, and integrate it only when explicitly authorized. Use for candidate review or integration; review alone does not authorize fixes, merging, or release.
---

# Orrery Review

Receive a candidate without confusing review, integration and human acceptance.

## Select the requested mode

Follow the adopted project's authority entry. Establish exact candidate, covered scope,
acceptance criteria, applicable evidence and requested action. Reuse current known context.

- Review only is the default for a review request. Give findings and a technical conclusion;
  do not edit product code, merge, dispatch fixes or publish just because review passed.
- Review and integrate requires explicit integration authorization as well as the necessary
  review gates. Evidence may be reused only when it demonstrably applies to this candidate.
- Integrate an already reviewed candidate still checks evidence applicability and performs
  the target's required integration checks; do not rerun a full review mechanically.

A user's scoped feedback may be recorded only through the project's authorized feedback
policy and exact delivery binding. Technical review alone is not human acceptance.
An ambiguous "okay" does not approve another version, integration or release.

## Review the outcome

Check behavior against the committed scope, inspect relevant changes and use existing
evidence before adding tests. Separate tool evidence, worker self-report and unresolved
coverage. State the affected version/scope and actionable findings, not an unbounded log dump.

Self-checks do not become independent review when the same agent changes Skill. Follow any
required independent reviewer or human gate. Read
[task-scope.md](../project-orrery/references/task-scope.md) for disputed responsibility.
In review-only mode, report implementation defects and the appropriate original owner
without activating that worker. Route rework only when the existing coordination request
authorizes it; only explicitly assigned integration work belongs to the integrator.

For authorized integration, read [integration.md](references/integration.md).
After the requested result, return its compact reference so the existing orchestrate flow
can check successors. Do not invent another permanent reviewer/coordinator conversation.
