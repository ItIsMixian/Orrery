# S0 Orrery Dispatch Skill

Status: Implemented as an unreleased source Candidate

Date: 2026-08-30

Governing ADRs: [ADR-0018](../../decisions/0018-authority-first-workstream-dispatch.md), [ADR-0017](../../decisions/0017-workstream-relation-capture-and-confirmation-authority.md)

Approved Design: [Authority-first Workstream Dispatch](../../design/authority-first-workstream-dispatch.md)

Primary subsystem: `release-and-toolchain`

Affected: `documentation-system`, `project-structure`, `test-coverage`

## Goal

### 2026-09-07 中央一次性分发粒度修正

维护者授权当前中央直接完成小改。依据ADR-0044和更新后的分发Design，唯一整合者修改仓库`skills/orrery-dispatch/SKILL.md`，并将相同粒度/修订条款定向同步本机`D:/tool/Codex/.j-b3194a416d82ed8b/skills/orrery-dispatch/SKILL.md`；保留两者既有不同的reference-notice/inspection能力，不用源文件整体覆盖旧本机版本。不得改UI metadata、Core/CLI/schema/权限检查或正在执行Worker产品范围。

本作者修订提交后实施。验证仅两个Skill的quick_validate、变更条款一致性、差异审阅和正反例人工走查；不创建测试Agent、不运行全套产品/Git压测。同步State、Validation、DEVLOG与当前入口后正常本地提交，不push/发布。现有任务不追溯扩大授权，也不为此中断其合法工作。Core可验证独占授权是非小范围安全改造，保留未实现说明，不能把此次Skill修改称作解决了schema硬门。

Add a minimal `orrery-dispatch` Codex Skill that performs the authority handoff around task creation and material
rescoping. It is a thin host workflow over the target repository's existing authority chain, not a second authority
source and not the future full Orrery Conductor.

## Deliverables

- [x] `skills/orrery-dispatch/SKILL.md` with a narrow trigger for starting, splitting, assigning or materially
  rescoping an Orrery-managed task.
- [x] `skills/orrery-dispatch/agents/openai.yaml` with concise UI metadata and implicit invocation enabled.
- [x] No scripts, references, assets, service, database, schema or network dependency in S0.

## Required workflow

- [x] Read the target repository's `AGENTS.md`, current control entrances, relevant State and active Plan before
  dispatch work.
- [x] Require explicit user intent before creating a new task; discussion or an idea alone does not authorize it.
- [x] For a new task, author and commit the effective ADR／Approved Design／Plan／Pending Validation before task
  creation. For a material mid-flight change, send stop-only first, then commit a dated Plan amendment and Pending
  Validation before sending new direction.
- [x] Present the authority commit to users as **任务说明版本**. Preserve the full Git commit SHA only in technical
  details and Agent-facing references.
- [x] Send the implementation Agent only task identity, code base, task-description version, exact authority paths,
  execution configuration and hard safety boundary. Do not duplicate the requirements in the task message.
- [x] Require source-version acknowledgment and Git-private scope revision before first/resumed product writes.
- [x] Do not continuously wait, poll or reread the implementation task unless the user explicitly asks for monitoring.

## Hard boundaries

- The Skill cannot approve `depends_on`, `absorbs`, release, deletion, merge, credentials, remote settings or any
  other user-gated action.
- It cannot treat Prompt, transcript, task summary or Agent receipt as project authority.
- It does not implement product code, aggregate team state, schedule work, select an integrator or replace the
  project-specific `AGENTS.md`.
- It does not modify the current `project-orrery` install/migrate/audit Skill or claim the future S1 Conductor exists.
- It remains an unreleased source Candidate until an independent release plan includes it.

## Validation

- `skill-creator` quick validation passes for the new folder.
- Frontmatter description triggers only Orrery task dispatch/rescope requests.
- Manual scenarios cover new task, mid-flight amendment, idea-only refusal, missing authority commit, dirty worktree,
  prompt/Plan mismatch and user-requested versus unsolicited monitoring.
- Repository, integrated-installation, release/private-artifact and routed Fast gates pass.
- Diff contains only the two Skill files, one generic validation mapping update and required
  State／Validation／DEVLOG／index closeout.

Implementation updates Release & Toolchain／Documentation System／Project Structure State, independent Validation,
DEVLOG and indexes. Root PROGRESS／HANDOFF are updated only by the central integrator.

## 2026-08-30 Maintainer Scope Amendment — Validation Routing

The first routed Fast dry-run correctly refused `skills/orrery-dispatch/**` as an unmapped path. Amendment task-description
version `b5bc33c3265733d13d2bc227a9777b07c615668d` was read from the central authority chain before the mapping write.

- [x] Add `skills/orrery-dispatch/**` to the existing generic `release-packaging` path mapping in
  `scripts/ci/change-mapping.json`; no task-ID or branch-specific router logic was added.
- [x] Refresh the Git-private Workstream to scope revision 2 before modifying the mapping.
- [x] Re-run route dry-run with zero unknown paths／expected writes, then pass the selected formal Fast tier.
- [x] Keep the existing Fast／Checkpoint budgets, test IDs, stage authority and Promotion coverage unchanged.

This is validation metadata for an existing release/toolchain surface. It does not add a third Skill resource, change
the Skill behavior, authorize packaging or require a new ADR.

## 2026-08-30 Maintainer Scope Amendment — PO Decisions & Local-only Installation

- [x] For decision-bearing non-integration tasks, require stable `PO-DEC-<task-id>-<slug>` proposals; numeric ADR
  allocation belongs only to the explicitly identified unique integration worktree under ADR-0007.
- [x] Do not treat a branch name, task title or “next free number” observed in an isolated Candidate as allocation
  authority.
- [x] After source integration and validation, install this two-file Skill only into the current local Codex home.
- [x] Validate the installed copy and record its source commit/hash. Do not change release manifests, public packages,
  tags, GitHub Release or v0.3.0 scope.
