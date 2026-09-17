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

Keep technical review and user acceptance separate, using the existing assignment
and criteria for this exact scope. Technical completion does not create a human
acceptance requirement, and technical review alone is not human acceptance.

Apply central technical acceptance only where the project authorizes it for this scope.
In explicitly authorized Solo mode, the same session may implement and accept technically;
label this self-review, not independent review or human approval. Preserve any separately
required independent or user-experience gate. Transcription consumes the frozen authorized
central decision; it cannot promote the recorder's own tests into that decision. Use only
supported, authorized recording operations and read back the result; policy or Skill text
alone does not prove the capability is enabled, acceptance recorded or the task closed.

Check existing scoped feedback before requesting a user decision. Review-only mode
does not authorize writing feedback. Only with authorization for that operation,
the project's transcription policy and an exact delivery binding, record explicit
feedback through the supported entry and read back its version, coverage and source
attribution. Preserve a missing binding, authority or writeback as internal follow-up
in already-authorized records or retained context; do not ask the user to repeat
clear feedback. Clarify actual scope or version ambiguity
without transferring acceptance to a different version. Acceptance does not authorize
integration, release, closure or cleanup.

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
