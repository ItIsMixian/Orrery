# Validation: Managed Local Coordination Runtime

Status: PASS — final Candidate validated and locally integrated

Date: 2026-09-03

Governing ADR: [ADR-0035](../decisions/0035-console-managed-local-coordination-runtime.md)

Approved Design: [Console-managed Local Coordination Runtime](../design/console-managed-local-coordination-runtime.md)

Implementation Plan: [Managed Local Coordination Runtime](../implementation/plans/2026-09-03-managed-local-coordination-runtime.md)

## Baseline failure evidence

- a fresh Console process started on 2026-09-03 at 15:28 local time;
- `/api/v1/workstreams/graph` remained `refreshing / cached-stale`, with capture/refreshed timestamps from 2026-09-02,
  `provider_runs_since_start=1`, only W8.1 visible and an owned child `git.exe` still live;
- Git-private inspection found W8.1-W8.7 session registrations, proving missing nodes were stale delivery rather than
  absent registration;
- W8.3 and W8.1-INT still exposed stale active-write claims after integration/retirement;
- W8.2-INT had a current retired/released parent-bound auxiliary participation event but a session stale only from an
  advanced integration ref; the first W8.8 scope refresh incorrectly elevated it to blocking Unknown;
- after the auxiliary inspector correction, direct inspection returned `current / auxiliary-folded` with the exact
  W8.2 parent ID, but scope refresh still omitted that parent because its own paused/zero-write session was stale only
  from the same integration advance;
- after W8.3/W8.1-INT claim release and the parent correction, the only active findings were three named W8.1
  Authority L2 records; no Direct/L3/Unknown remained. The transient L3 decision was a stale W8.8 stored-observation
  artifact and is corrected only through the committed scope amendment, not a finding waiver;
- the remaining L3 expansion reason was the unnecessarily broad `skills/project-orrery/**` exclusive declaration;
  amendment 4 narrows it to two exact template runtime files before any Skill write;
- after that narrowing, `scripts/package_release.py` remained the sole `release` exclusive declaration; amendment 5
  removes it because current delivery requires parity evidence, not release machinery or publication authority;
- an isolated real provider run exceeded five minutes and was interrupted; the stack showed
  `load_legacy_session_projection → inspect_worktree_participation → inspect_worktree_status` nesting a full worktree
  scan inside every worktree, establishing a quadratic local Git inspection defect;
- installed-project bridge parity requires the exact validated Codex translator beside the managed template bridge;
  the repository adapter and template copies must remain byte-identical;
- live App Server initialization passed, but resuming bound W8.4 was rejected because Desktop already owns the writer;
  the attempted path also exposed MCP/full-history activation, so ADR-0036 switches real Desktop acceptance to
  trusted lifecycle Hooks without reading their prompt/transcript/message fields;
- the current Codex runtime only replays bounded fixtures and does not connect to App Server.

## Required automated evidence

- timeout/degraded/single-flight retry and owned-child stop;
- fresh Graph contains registered W8 primary nodes and folds auxiliary/operational sessions;
- bridge initialize/opt-out, bounded event mapping, reconnect/backoff, duplicate suppression and focus queue;
- idle/no-change causes zero model call and zero user-facing message;
- Console duplicate launch reuses one bridge; stop leaves no owned listener/process;
- source, installed-project and offline package runtime parity;
- repository links, forbidden artifacts and diff hygiene.

## Required current-host acceptance

- Console reports Observatory/Graph/Codex coordination health separately;
- fresh self-host Graph includes W8.2-W8.7 primary tasks and no auxiliary peer-node inflation;
- one real bound task status or turn transition reaches the Execution inbox without reading Prompt, transcript, diff or
  command output;
- Product focus queues ordinary events and exposes at most one bounded attention item afterward;
- no push/main/tag/Release or destructive cleanup occurs.

## Current result

- Graph PASS: generation 6, `ready / atomic-refresh-complete`, 36 nodes, primary W8.1-W8.8 visible and four historical
  INT/G1/G2 sessions folded as auxiliary only.
- Coordination/focus PASS: `ready / hook-ready`, three Local-only bindings, one W8.4 idle event, Product focus
  acquired then released, sensitive sentinels absent and `model_calls=0`.
- Focused owners PASS: 21 tests in 189.935 seconds.
- Install/package PASS: source Skill validates; fresh scaffold contains byte-equal Hook/bridge/translator/Console;
  Adapter 0.1.1 ZIP contains client and translator.
- Previous integration: exact Candidate `eee5b29df5b8f173c7072736a0a0dca2e0a0d600` fast-forwarded to the local integration
  branch with a clean identical tree. The automatic first-SessionStart binding correction now requires one final
  Candidate commit and local fast-forward; no remote publication or cleanup occurred.
- Hook trust: PASS by explicit maintainer authorization; Codex reports SessionStart/SessionEnd/UserPromptSubmit/Stop/
  Interrupt installed 1 and active 1.
- Real-turn acceptance PASS: one ordinary read-only W8.8 canary exited 0 and visibly ran SessionStart,
  UserPromptSubmit and Stop hooks. SessionStart automatically registered the existing Git-private W8.8 identity;
  the private inbox contains four bounded lifecycle events across two CAS chains, no prompt sentinel, and bridge
  `model_calls=0`. The canary model consumed 12,052 tokens; no task history or command output was loaded by Orrery.
- Final correction PASS: immutable exact `c55cd238558effbaaa816b8907098f60ddbf3e80` passed the existing
  platform-binding owner 1/1 in 5.421 seconds, affected Python compile, three-copy bridge SHA-256 parity
  `abcb33e3333c2cd0caf7e7c60988e5a0d6b24c94a1cb1811b63a4e9978753cf8`, repository gates and diff hygiene.
  The clean integration branch fast-forwarded to the same exact SHA.
