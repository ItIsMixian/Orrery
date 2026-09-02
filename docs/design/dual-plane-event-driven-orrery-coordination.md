# Dual-plane Event-driven Orrery Coordination

Status: Approved

Date: 2026-09-02

Governing ADR: [ADR-0033](../decisions/0033-dual-plane-event-driven-orrery-coordination.md)

## 1. Role split

Orrery presents one conceptual front door while keeping two contexts separate:

| Plane | Owns | Does not own |
|---|---|---|
| Product and Decision | maintainer discussion, intent clarification, option analysis, ADR/Design/Plan authoring after acceptance | Worker monitoring, command logs, implementation debugging, ordinary task events |
| Execution Coordination | task/worktree binding, authority handoff, runtime event inbox, blocker routing, compact control projection | product intent, approval, source implementation, release authority |

An Integrator or Validator is a bounded phase/task, not a third permanent conversational memory. The Product plane may
remain the maintainer's normal entry. It promotes work to Execution only after explicit implementation intent and an
exact authority revision.

### Ownership map

| Capability | Primary owner | Why |
|---|---|---|
| Workstream/session schema, independent lifecycle axes, active write ownership and derived control facts | Project Orrery Core/CLI | provider-neutral coordination semantics already live here |
| authority-before-dispatch, reference-only task notice, one-shot create/resume and immediate task-ID capture | `orrery-dispatch` | it is the bounded handoff entry, not a monitor |
| Codex/Claude/DeepSeek lifecycle subscription, opaque task-ID resolution, event deduplication and focus-safe inbox | host coordination runtime plus platform Adapter | these are host capabilities, not author facts or DAG layout |
| Product/Decision model strength and the current two-project 1M/implementation routing | Local-only maintainer profile | user preference and host configuration must not become a public product gate |
| role-aware document entry | documentation system plus context-routing evaluation | it changes Agent input and requires quality evidence before activation |
| read-only Workstream DAG plugin | no ownership of this change | it may consume the derived projection later, but is unrelated to implementation authority |

## 2. Control flow

```text
maintainer discussion
  -> Product/Decision plane
  -> accepted authority commit
  -> reference-only request
  -> Execution Coordination runtime
  -> Worker in isolated worktree
  -> candidate/runtime event
  -> event inbox
  -> Validator / Integrator when gated
```

The reverse path is also bounded. Execution sends Product only a decision request containing the affected Workstream,
source-bound blocker, available choices and consequence summary. It never forwards a raw Worker transcript.

## 3. Focus lease and event inbox

An active maintainer turn holds a **focus lease**. Incoming Worker events are persisted to the Execution inbox and do
not call `turn/steer`, inject a user-visible message or replace the current topic.

| Event class | Examples | Delivery |
|---|---|---|
| informational | started, resumed, still-running heartbeat | quiet inbox; unchanged heartbeat deduplicated |
| milestone | candidate frozen, validated, integrated, completed | badge/inbox; summarize after the current turn or on request |
| attention | blocked, validation failed, approval required | queue while the focus lease is active; surface immediately after the turn |
| critical safety | credential exposure, destructive action pending, release integrity failure | visible alert; no automatic execution and no impersonated user input |

Each logical transition has a stable event key and monotonically increasing revision. Delivery acknowledgement prevents
the Product plane and Worker from narrating the same transition twice. A low-frequency mechanical reconciliation may
repair missed events without creating conversational polling turns.

## 4. Provider-neutral platform binding

The conceptual `platform-session-binding-v1` contains:

```json
{
  "schema_version": 1,
  "workstream_id": "W3.1-fast-candidate-freeze-asynchronous-validation",
  "worktree_id": "opaque-local-worktree-id",
  "adapter": "codex",
  "host_id": "local-host",
  "opaque_session_id": "provider-owned-id",
  "capabilities": ["status", "open", "message"],
  "observed_status": "active",
  "observed_at": "RFC3339",
  "visibility": "local-only"
}
```

Bindings store no Prompt, answer, transcript, source/diff body, credential or private path. One primary active binding
is expected per Workstream. Multiple active bindings produce an ambiguity finding; no task is automatically deleted.
A missing/archived platform task produces `execution-channel-missing` while preserving the Workstream and worktree.

Adapters translate the opaque ID and capability calls. Codex may support status/open/message; another provider may
support only attach or bounded run status. Missing capability is explicit, never emulated by guessing.

## 5. Independent status axes

The control projection never compresses these into one field:

- platform task: `active | idle | failed | archived | unavailable`;
- Workstream lifecycle: `implementing | review-ready | candidate-frozen | validating | closed | superseded`;
- runtime condition: `active | paused | waiting-for-user | blocked-by-conflict | offline | stale-unknown`;
- evidence freshness: `current | stale | unknown`;
- validation: `pending | running | passed | failed | unknown`;
- cleanup eligibility: separate W6/W6.2 judgment.

`candidate-frozen` clears active write claims but retains the bound historical scope and expected-write receipt. A
reopened implementation acquires a new scope revision; it does not mutate the frozen receipt.

## 6. Compact control snapshot

The snapshot is a derived response/cache, not authored Markdown. It is rebuilt from versioned Core/session evidence,
platform bindings and accepted receipts. Its ordinary four-to-eight-active-task view targets roughly 1–2 KiB; larger
sets use pagination or summary counts rather than silently truncating important blockers.

Required fields are generation/currentness, Workstream/task/worktree identity, exact authority and candidate revisions,
independent statuses, highest relevant blocker, attention requirement and next meaningful event. Every item links to
the source needed for expansion. Missing input makes the item stale/Unknown.

## 7. Progressive inspection

The central read path is:

1. control snapshot or task status;
2. final structured receipt/latest assistant conclusion;
3. one named turn associated with a blocker;
4. one named command/output or diff;
5. full history only by explicit diagnostic decision.

Summary state must not preload command output. `includeOutputs: true` is a targeted diagnostic option, not a monitoring
default. Full history remains available for recovery and audit without becoming permanent Product-plane context.

## 8. Reference-only dispatch

The transport shape is intentionally small:

```text
Execute <task> from code base <sha> using task-description <sha>.
Read <exact Plan/ADR/Design/Pending Validation paths>.
Use <model/runtime configuration>.
Preserve <hard safety boundary>.
Acknowledge revision and refresh local scope before product writes.
```

Material requirements or acceptance changes first update the authority sources. In-scope implementation defects use
source-linked review findings. Neither path duplicates a second checklist in the task message.

## 9. Role-aware document entry

The intended future entry matrix is:

| Role | Default authority input |
|---|---|
| Product/Decision | Seed, relevant State/ADR/Design and current product discussion |
| Worker cold start | universal safety, exact task Plan/Pending Validation, referenced State/ADR/Design, mechanical conflict summary |
| Worker resume | current checkpoint plus exact authority delta; expand when stale/Unknown |
| Integrator/release | full global entrances, candidate evidence, affected State and release policy |

This matrix is not active merely because the Design is approved. Current `AGENTS.md` remains the required entry until
a controlled implementation and task-quality evaluation supersede it. Previous failed routing treatments are not
reinterpreted as support for this design.

## 10. Current Codex host profile

The self-host profile intentionally uses two saved Codex projects over the same repository:

- a project-scoped 1M context configuration for Product/Decision discussion;
- an implementation project for Execution coordination, Workstreams, validation and integration tasks.

The mapping is Local-only and selected by role when creating a task. Sidebar grouping does not create a Workstream
relation. Both projects refer to the same repository authority and all concurrent implementation still uses separate
worktrees. If future Codex desktop versions expose suitable per-session context controls, this host profile may be
simplified without changing the provider-neutral contracts.

## 11. Non-binding model recommendation

Status collection, event deduplication, ID resolution and snapshot assembly are deterministic. A model is optional for
human-readable explanation. It may be efficient to reserve stronger reasoning for product, architecture or integration
judgment, but this is advice rather than a contract. The maintainer may keep Product/Decision at the highest available
reasoning setting. Orrery governs what context and authority enter the task, not the maintainer's preferred model tier.

Current-host suggestion only: Product/Decision may use GPT-5.6 Sol at the maintainer's preferred highest reasoning
setting; mechanical Execution coordination should remain model-free where possible and may use any cost/latency-
appropriate model when explanation is needed. These names/settings are not schema fields, release defaults or gates.

## 12. Ownership and release boundary

The internal coordination work has no implementation dependency on the read-only Orrery DAG plugin. Exact repository
and task ownership must be allocated by the maintainer before implementation; no task code is inferred from existing S
series names. Each implementation owner still uses an independent worktree/repository. Personal remains zero-network;
Team remains metadata-only and request-only. No event grants task creation, relation confirmation, merge, cleanup,
release or destructive authority.

## 13. 2026-09-02 accepted currentness, session-role and return-route refinement

The maintainer accepted the following refinement after the self-host exposed a stale Graph generation and an omitted
current blocked Workstream. This elaborates ADR-0033; it does not replace its dual-plane or provider-neutral design.

### Graph currentness

Graph readiness is a claim about the delivered projection and its latest bounded Local-only inputs, not merely the
last successful provider run. Explicit invalidation generation remains the fast path. A bounded, debounced manifest
reconciliation path must also detect authoritative Git-private input drift when a writer cannot call the Observatory
invalidation helper. On drift, health immediately ceases to claim `ready / atomic-refresh-complete`, one coalesced
refresh advances the delivery generation, and readiness returns only when the published source fingerprint matches a
post-build manifest. Inputs changing during refresh keep the result stale/refreshing and schedule one latest-state
reconciliation; unchanged inputs run no provider and advance no generation.

### Current Workstream visibility

A current, non-historical Workstream requiring attention must not disappear merely because it has no accepted
relation edge or is ineligible for `is_active_tip`. In particular, blocked, paused, waiting, failed or Unknown current
sessions remain visible in the default full succession view and semantic ledger with their honest status. Visibility
does not fabricate an edge, active-tip status, program membership or evidence. Until the auxiliary-session contract
exists, an unclassified current session remains visible and explicitly unclassified rather than being silently
treated as historical or hidden.

### Primary and auxiliary execution sessions

An auxiliary Worker/Integrator session is identified only by explicit provider-neutral binding metadata to one parent
Workstream and an explicit `primary | auxiliary` role. Task names, suffixes, branch names, creation order and inferred
Git lineage never assign that role. A live auxiliary session is folded into its parent's technical detail rather than
becoming a top-level primary DAG node. Its independent task/worktree/commit and source links remain auditable. After
its output is consumed, active ownership is released and its session is retired/archived without deleting history or
changing the parent's lifecycle by inference.

### Execution-first return route

Every Worker/Integrator blocker, milestone and completion event returns first to Execution Coordination. Routine
transitions follow the task's committed lifecycle playbook without a Product-plane message. Execution escalates one
deduplicated, focus-safe attention item only for a real authority delta, product choice, acceptance change or safety
boundary that the existing task description cannot resolve. Platform return IDs stay Local-only transport data and
are supplied in reference-only dispatch, not stored in author documents.

### Complete task lifecycle playbook

Each new implementation task description preauthorizes its normal sequence: implementation, bounded Candidate
Freeze, immutable-SHA focused validation, in-scope corrections after a failed validation, and an integration request.
It must state known bootstrap inputs, exact write/validation surfaces, return route and escalation conditions. A
correction within those surfaces and accepted behavior does not require a new authority amendment; path expansion,
schema/semantic change, new product choice, changed acceptance or safety-boundary conflict does. Validation PASS may
request integration but never grants merge, push, closure, cleanup or release authority.
