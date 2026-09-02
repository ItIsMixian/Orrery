# Validation: Internal Coordination Efficiency

Status: W8.1 focused validation PASS; later coordination slices Pending

Date: 2026-09-02

Planning record: [Internal Coordination Efficiency](../implementation/plans/2026-09-02-internal-coordination-efficiency.md)

Snapshot: [Central Coordination Context and Latency Audit](../snapshots/2026-09-02-central-coordination-context-audit.md)

## Accepted documentation baseline

- The maintainer accepted separation of Product/Decision discussion from Execution coordination.
- Dispatch should end promptly, unchanged running state should stay silent and task detail should be retrieved
  progressively rather than replayed by default.
- Worker events must queue outside an active Product turn and use priority-aware delivery.
- Platform task/worktree/Workstream binding must be provider-neutral, Local-only and capability-declared.
- Candidate-frozen historical scope remains auditable while active write ownership is released.
- A compact control snapshot is derived and regenerable, not a manually maintained author truth source.
- The self-host intentionally retains separate Product/Decision and implementation Codex projects because the current
  desktop workflow applies the 1M setting at project scope. This host profile is not a public default.
- The read-only Workstream DAG plugin is unrelated to this implementation scope and receives no new authority.
- W8.1 is allocated to Project Orrery Core; ownership of later slices remains pending explicit allocation.

## Pending contract evidence

- schema/version/tamper/Unknown tests for platform binding, transition events and control snapshots;
- independent task-status and Workstream-lifecycle axes;
- duplicate-task and missing/archived-task findings without automatic mutation;
- exact source linkage and stale-generation behavior;
- ordinary four-to-eight-task snapshot near the 1–2 KiB target, with bounded pagination for larger sets;
- payload inspection proving absence of Prompt/transcript/source/diff bodies, credentials and private paths.

## Pending event and UX evidence

- no model call or conversational turn while all observed task states are unchanged;
- exactly one logical event for each state revision despite reconnect/replay;
- active Product turn remains uninterrupted when informational, milestone and attention events arrive;
- queued attention appears after the focus lease ends or when the maintainer opens the inbox;
- critical safety alert remains non-executing and does not impersonate user input;
- missed-event reconciliation repairs the projection without replaying Worker conversation history.

## Pending dispatch and inspection evidence

- generated task notices contain only identity, exact code/authority revisions, required paths, execution configuration
  and hard boundary;
- a material acceptance change without an authority amendment is refused;
- monitoring defaults to summary/status/final receipt with tool outputs excluded;
- one named failure can expand to its turn/command without loading unrelated history;
- full-history retrieval is explicit, bounded and auditable;
- dispatch/resume returns without repeated waiting unless the maintainer explicitly enables monitoring.

## Pending lifecycle and routing evidence

- Candidate freeze clears active write claims and preserves immutable historical scope;
- validation pending/passed/failed, closed and cleanup-eligible remain distinct;
- the self-host routes Product/Decision and Execution/Worker task creation to their intended saved Codex projects;
- project/sidebar membership never creates a Workstream edge;
- Codex binding evidence does not enable unsupported Claude/DeepSeek capabilities or make the DAG plugin an owner.

## Pending context evaluation

- a new Pilot ID and frozen task portfolio compare current and role-aware entrances;
- exact pre-write usage, output/task quality, safety facts and apparatus contamination are evaluated independently;
- `AGENTS.md`/template routing changes only after the treatment meets the predeclared quality gate;
- failure leaves the current mandatory entry intact and does not block the event/binding improvements.

## Current result

W8.1 focused validation is PASS for one Worktree Candidate based on exact bootstrap `cc2cc0e...`. This result does not
claim Canonical integration, runtime/Adapter behavior, event inbox, control snapshot, role-aware entrance, release or
public/default support.

## 2026-09-02 W8.1 focused evidence — PASS

- `PLATFORM_SESSION_BINDING_SCHEMA` loads the unchanged Draft 2020-12 bootstrap through the Core registry; a minimal
  fixture passes both schema and Core validation.
- Unsupported version, unknown or provider-specific top-level fields, missing identity/currentness, malformed opaque
  identifiers, undeclared capability, non-Local visibility, timezone-free time, secret-shaped values and path-shaped
  values fail closed.
- Normalization orders capabilities by the provider-neutral contract, converts equivalent timestamps to UTC `Z`,
  preserves its input and returns identical output for reordered mappings.
- Each of `active`, `idle`, `failed`, `archived` and `unavailable` leaves supplied lifecycle, runtime, freshness,
  validation and cleanup facts unchanged. Candidate-frozen input remains `historical-bound` and never infers active
  write ownership.
- Duplicate primary active bindings produce one stable `platform-session-primary-ambiguous` finding; absent,
  archived, unavailable, stale and absent-source-evidence cases produce explicit missing/status/stale/Unknown results.
  Binding and finding order, source references and the inspection hash are deterministic.
- A patched-boundary test proves the operational inspection path performs no file access/write, subprocess or network
  call and does not mutate inputs. Every report also declares zero writes, subprocesses and network operations.
- SHA-256 fixtures prove `platform-session-binding-v1.json`, `collaboration-v1.json`,
  `candidate-freeze-receipt-v1.json` and `candidate-validation-receipt-v1.json` remain byte-identical to their exact
  baselines.
- `python -m unittest tests.test_platform_session_binding`: 10/10 PASS. `git diff --check`: PASS.

No Fast, Checkpoint, Candidate, Promotion, browser/runtime, package/release or cross-provider tier ran. No task
creation/message, deletion, closure, rebind, relation decision, integration, push, `main`, release or cleanup occurred.
