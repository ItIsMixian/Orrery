# Current Consumer Usability Audit

Date: 2026-09-04

Source baseline: `693428dec10a079d587d5a07a14601c96d8a3a9e`

Scope: maintainer-visible self-host Personal, Relation Inbox, Maintenance and Graph behavior after W8.8. This is a
dated evaluation, not an implementation plan or release claim.

## Maintainer observation

The maintainer does not accept the current system as usable. The visible evidence shows:

- Personal task rows display stale lifecycle/runtime facts, including completed or integrated work as implementing;
- Personal lists the W8.1 schema-bootstrap auxiliary and the W8.1 primary as peer tasks instead of folding auxiliary
  participation consistently with Graph;
- Relation Inbox cards expose long machine-oriented Workstream identifiers and repeated technical consequences in a
  form the maintainer considers unsuitable for ordinary human review;
- Maintenance remained in a waiting/empty presentation for approximately twenty seconds after refresh;
- Personal Mode therefore remains incomplete, and Team Mode has no maintainer acceptance basis.

## Bounded local inspection

The current Console was already healthy on loopback. Read-only requests produced:

| Surface | Result | Elapsed | Bounded observation |
|---|---:|---:|---|
| Personal tasks | HTTP/result OK | 1,704 ms | 19 rows; U2.5 and W3.1 remain active/refresh-needed, W8.4 remains active/current, and both W8.1 auxiliary and primary are peers |
| Relation proposals | HTTP/result OK | 15 ms | 18 proposals; transport is responsive but copy/information hierarchy is not maintainer-accepted |
| Maintenance status | HTTP/result OK | 1,195 ms | status ready, cache current, background refresh running, queue empty, one protected reason and one contract error |

The Maintenance measurement does not reproduce a twenty-second server delay. It establishes a discrepancy between
the page's waiting/empty state and the bounded API response; it does not prove whether the cause is refresh timing,
frontend state, cache publication or the contract error.

## Graph distinction

Graph generation 6 can refresh and project all eight W8.1-W8.8 primary identities, but consumer semantics are not
complete:

- W8.4-W8.8 have no series/task-code/order registration;
- W8 sessions retain stale lifecycle/runtime observations;
- only a small subset of intended planning dependencies is represented as relation evidence;
- current Series lines visually imply sequence and do not establish parallel eligibility;
- Graph engine/cache readiness therefore does not imply that Personal, relation UX or task coordination is usable.

## Current priority gates

Freeze the current functional/cost baseline before product changes, then:

1. reconcile Graph classification and stale lifecycle facts, and enforce a complete classification envelope or an
   explicit absence reason at Dispatch/CLI/closeout;
2. obtain maintainer acceptance of current-state presentation across Graph, Personal, Relation Inbox and Maintenance;
3. implement role-routed Agent entry and a safe current-control-baseline policy for long-lived Product/Decision and
   Execution Coordination sessions;
4. run exactly one no-helper end-to-end Worker canary through Product/Decision -> Execution Coordination -> Worker;
5. obtain maintainer acceptance of the real interaction, interruption behavior and absence of manual relay.

The broader execution/parallel Graph lens is priority follow-up after gates 1-5. It must expose machine-readable
ready/blocked/parallel-eligible/unknown facts and human views that isolate execution, succession, organization,
conflict and runtime evidence instead of drawing every relation on one canvas. It is explicitly deferred from the
first single-Worker canary.

Team Mode does not become a parallel repair stream. It remains unaccepted and must not be presented as usable until
the Personal baseline passes and a separately bounded Team acceptance is authorized.

## Claim boundary

W8.8's component tests, trusted Hook canary and Graph refresh remain valid implementation evidence. They do not prove
consumer-ready Personal, Relation Inbox, Maintenance, adaptive routing, long-lived role freshness or Team workflow.
No task, Workstream, relation/classification event, product write, remote action or cleanup was created by this audit.

