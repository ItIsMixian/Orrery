# Worktree Participation and Auxiliary Session Lifecycle

Status: Proposed pending formal ADR allocation

Date: 2026-09-02

Decision proposal: [PO-DEC-W8-3](../decisions/proposals/PO-DEC-W8-3-worktree-participation-contract.md)

## 1. Separate identities

The model keeps four identities independent:

| Identity | Purpose |
|---|---|
| Workstream | durable product objective and DAG node |
| execution task/session | platform conversation or agent run |
| worktree | Git checkout and write-isolation surface |
| participation event | explicit Local-only statement of how a worktree participates now |

A Workstream may have multiple execution sessions and worktrees. A worktree can also host an operational role without
being a Workstream. None of these mappings is inferred from names or layout.

## 2. Event contract

`worktree-participation-event-v1` is an append-only event with:

- `participation_id`, `event_id`, monotonically increasing `revision`, `previous_event_sha256` and `recorded_at`;
- exact `worktree_id`, `head_oid`, nullable branch and `dirty_fingerprint`;
- `participant_kind: workstream | operational`;
- for `workstream`: exact `workstream_id`, `workstream_role: primary | auxiliary`, and `parent_workstream_id` required
  exactly for auxiliary;
- for `operational`: `operational_role: product-decision | execution-coordination | integration`, with no Workstream
  or parent identity;
- declared capabilities including `conflict-participation`, `auxiliary-parentage` and `claim-release`;
- independent `participation_state: active | consumed | retired` and `claim_state: active | released`;
- `visibility: git-private-local-only`, `writes_author_documents: false`, `network_performed: false`.

Unknown fields, unsupported version/capability, cross-field mismatch, invalid hash chain or non-current Git identity
fails closed.

## 3. Conflict participation

The scope scanner evaluates participation before creating `local-worktree-session-unavailable`:

1. no valid current event: keep the existing blocking Unknown;
2. current operational + released claims + clean matching identity: known non-Workstream participant, omit the unknown
   product-peer finding while retaining source-linked diagnostic visibility;
3. current operational but dirty, active-claim or identity drift: blocking Unknown safety participant;
4. primary Workstream: require the normal Workstream session and scope;
5. auxiliary Workstream active: require its normal scope and include real active claims;
6. auxiliary consumed/retired: require released claims, empty active expected writes and non-active runtime before the
   event is accepted.

Participation never acknowledges an existing finding, grants local work, or rewrites another session.

## 4. Projection and Graph

Core projection exposes primary Workstream nodes plus bounded `auxiliary_sessions` summaries. A current auxiliary is
source-linked under exactly one parent and omitted from the top-level node set. Operational roles are coordination
diagnostics, not DAG nodes. Stale declaration/parent evidence produces Unknown and prevents folding.

This grouping is presentational ownership, not `derived_from`, `depends_on`, series or program membership. The Graph
consumer validates the projection and creates no execution capability.

## 5. Lifecycle

An auxiliary follows:

```text
active claims -> output consumed by parent -> claims released -> consumed -> retired/archive eligible
```

Conversation archive is reversible and separate from Git worktree/branch cleanup. Retirement does not imply parent
validation, integration or closure. A reopened auxiliary requires a new event revision and fresh scope authority.

Operational declarations are current only at their bound HEAD/dirty fingerprint. Product/Decision authority writing
or any other drift makes the previous released declaration stale, restoring Unknown until an explicit refresh.

## 6. CLI and storage

The platform-neutral Core owns validation, CAS append, current projection and conflict participation. The CLI exposes
bounded `declare`, `transition` and `inspect` operations over the Git-common-private store. Host adapters may supply
opaque platform binding evidence but cannot invent participation.

No command automatically creates/archives a task, removes a worktree, edits author documents, confirms a relation or
performs network access.

## 7. Migration and self-host use

Existing no-session worktrees remain Unknown until explicitly declared. After W8.3 exact-SHA validation, the
maintainer may declare the clean Product/Decision and Execution Coordination worktrees operational/released and the
consumed W8.2-INT worktree auxiliary/released/retired. W8.2 then refreshes rather than waiving the old Unknowns.

No bulk inference or automatic migration is permitted.

