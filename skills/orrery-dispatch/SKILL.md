---
name: orrery-dispatch
description: Prepare and hand off new or materially rescoped Orrery-managed tasks from committed authority documents. Use when the user asks to start, split, assign, arrange, or materially change a task in an Orrery repository. Do not use for ordinary implementation that already has a current task-description version.
---

# Orrery Dispatch

Create a task reference, not a second copy of its requirements.

## Reuse the Plan purpose

For direct user feedback, first distinguish the current package's promised outcome from upstream inputs and
downstream work. Reuse already-read current scope; inspect the exact relevant Plan section when context is missing
or changed before calling an existing requirement a new suggestion. Include a compact adjacent-scope reference in
the handoff: own outcome/exclusions/completion boundary, required upstream deliveries and known gaps, and immediate
downstream consumers. Link their governing sections instead of copying entire plans or traversing the whole graph.
Explain whether feedback concerns an in-scope omission, an upstream defect, or later work. Adjacent context grants
no write permission; taking over another package requires the project's normal scope authorization. Do not label
the current package incomplete solely because unrelated downstream work is unfinished.

When the project Plan provides a stable work-package ID, purpose and section anchor, use that single authored purpose.
Register/reference the Plan path, package ID, anchor and actual committed authority revision; do not rewrite a separate
card summary in the task message. A package ID, execution-task ID and module label are distinct identities. Keep progress
and acceptance separate from purpose. Missing legacy purpose is a bounded authoring gap, not permission for bulk migration
or guessed content. This applies equally when one agent owns all roles; it does not require another coordinator session.

## Authorization granularity

This skill prepares or changes a handoff; it is not a requirement to pause after every implementation step.
For already-authorized execution, continue the existing task through its stated delivery boundary. A progress
explanation is not a completed delivery. When a real scope or safety constraint prevents continuation, identify
the exact constraint and the affected action; do not invent a new approval step for an ordinary in-scope choice.

Authorize a coherent, verifiable outcome, not a succession of mechanical steps. Include the relevant component/path
envelope, acceptance criteria, ordinary implementation, debugging, related tests and any permitted owned-service
updates in the initial Plan. Check known exclusive resources and arrange their supported owner/bootstrap workflow
before dispatch; do not solve narrow scopes with whole-repository permission.

Within that approved envelope, internal implementation choices, fixes and normal verification remain Worker-owned.
They do not require a new author commit or a new task. Distinguish a supported runtime/scope registration update from
changing product authority. On ordinary resumption, reuse the valid task-description revision and perform the
required drift checks; resumption alone is not a reason to rewrite the Plan.

Use an amendment when goals, acceptance criteria, public/cross-component contracts, permissions, privacy, cost,
release boundaries, another task's ownership or the approved write envelope materially change. Explicit file
allowlists still bind. A blocked exclusive-resource or conflict check is not permission to bypass it, and these
defaults do not expand an existing task's narrower restrictions or remove user-requested checkpoints.

## Dispatch

1. Read the target repository's `AGENTS.md` and the authority sources it requires. If the authority chain is absent or
   not integrated, report that state instead of inventing project facts.
2. Require explicit user intent before creating a new task. Discussion, approval of a design direction, or “consider
   this later” does not authorize task creation.
3. For a new task, write the effective ADR and Approved Design when required, plus an Implementation Plan and Pending
   Validation. For a material mid-flight change, send only an immediate stop instruction, then write a dated Plan
   amendment and update Pending Validation. For a new decision outside the explicitly identified unique integration
   worktree, use a stable
   `PO-DEC-<task-id>-<slug>` proposal under `docs/decisions/proposals/`; do not allocate a numeric ADR. A branch name or
   locally observed “next number” does not grant integrator authority. The integrator allocates and relinks the next
   free numeric ADR against the current integration index.
4. Commit new or materially changed authority before dispatching that scope. Ordinary continuation may reuse the
   existing valid authority without another author commit. Call the authority commit the **任务说明版本** in
   user-facing text; keep its full Git commit SHA in technical details.
5. Create or continue the task using the host's task tool when available. Preserve the target project's worktree,
   model and reasoning conventions.
6. When the current Project Orrery CLI exposes `coordination reference-notice`, generate the initial or resume
   payload through that strict contract before using the host tool. Send only the task identity, committed code and
   task-description revisions, exact authority paths, execution configuration, Local-only return route/capabilities
   and boundary tokens. Do not repeat requirements or acceptance criteria in the task message. If the CLI command is
   unavailable, construct the same compact reference shape manually and keep the host fallback below.
7. Require the implementation Agent to read the exact committed sources, preserve dirty work, acknowledge the source
   version and register or refresh its Git-private scope before first or resumed product writes.
8. Do not poll, wait on, or repeatedly read the task unless the user explicitly asks for monitoring.

## Inspection

When status or monitoring is explicitly requested, prefer `coordination inspection-plan` when the current CLI
provides it. Start with summary/status and the final structured receipt with outputs excluded. Expand to one exact
named turn or named command only with a diagnostic reason and target. Full history is an explicit bounded last resort
with an audit reason. If the command or host capability is unavailable, keep that capability Unknown and apply the
same sequence manually; never guess a task result or substitute broad history retrieval.

If the host cannot create or message tasks, return the compact reference message for the user to send; do not invent
a task or claim dispatch succeeded.

## Boundaries

- Prompt, transcript, task summary and Agent receipt are transport or provenance, never project authority.
- A missing commit, missing path, stale scope or prompt/Plan mismatch stops product writes; the committed authority
  source wins.
- Do not approve semantic relations, merge, delete, release, change credentials or remote settings, or perform other
  user-gated actions.
- Do not implement the delegated product work or aggregate team state. This Skill is an authority handoff, not the
  Orrery Conductor.
