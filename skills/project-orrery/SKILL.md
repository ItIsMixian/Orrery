---
name: project-orrery
description: Use and maintain Orrery's traceable project documentation system and local observatory; also handle explicit requests to install, migrate, audit, or upgrade them. In projects that have adopted Orrery, use it to continue design discussions and compare proposed changes with prior decisions and task scope. Do not apply the discussion workflow to unrelated projects or general conversation.
---

# Orrery

Build a living project observatory without confusing ideas, decisions, plans, implementation, and evidence.

## Select the operation

- **New repository or missing docs system:** scaffold Orrery.
- **Existing docs system:** audit local instructions and map existing files before installing anything.
- **Viewer-only refresh:** use the managed tool upgrade; do not replace authored docs.
- **Documentation maintenance:** follow the target repository's `AGENTS.md`, then update the correct authority layer.
- **Continue discussion in an Orrery-managed project:** use the decision-continuity guidance below; selecting this route does not itself require a file read.
- **Architecture explanation or migration:** read [architecture.md](references/architecture.md) and [migration-contract.md](references/migration-contract.md).

## Continue from known decisions

Use this route when the project's own instructions or established context show that it has adopted Orrery. Having this Skill installed, mentioning Orrery, or merely having ADR files does not establish adoption. Otherwise follow the project's existing conventions; do not scaffold, migrate, or search for assumed Orrery documents without a relevant request.

Before proposing a direction, compare it with the relevant decisions and scope already available in context. Reuse previously checked sources, versions and their limits; do not reread or check Git just because the user says "continue discussing". If context is missing, the proposal reaches a different scope, or there is concrete evidence of a source change, retrieve only the missing relevant sections through the project index. Existing explicit safety/currentness gates still apply to the operations they govern.

Before treating an implementation question as a new decision, compare the specific existing clauses. A bug or missing connection implementing an accepted choice, and an implementation adjustment within its approved boundaries, continue under existing authority with only necessary Design/Plan updates. A staged minimum implementation does not by itself need another ADR. Explicit path, ownership and safety gates still apply.

Unformalized discussion does not grant product-write authority.

For a change to goals, behavior, permissions or another agreed boundary, explain the prior rule, the uncovered independent change and why Design/Plan detail is insufficient before seeking the user's decision. State which document would be added or amended. Permission to implement is not implicit acceptance of an undisclosed architecture change. Formalize an explicitly accepted new decision under the project's existing rules, identify its number and change, and do not ask for the same confirmation again. If the decision difference cannot be established, do not create a new ADR; state the precise missing evidence instead. This is a semantic comparison, not a format-only check or a requirement for a new reviewer on ordinary edits.

Before discussing responsibility or acceptance, check the applicable agreement and scoped feedback already available in context. Retrieve only missing or changed relevant evidence. A missing structured record may be a recording gap, not a missing user decision; do not ask the user to repeat explicit feedback merely because it was not recorded.

## Consume the existing Meta Model before project facts

Acquire the required inventory on first use or when its version changes. Reuse the complete, unchanged inventory
when it is still available in context; after a context reset, reacquire missing guidance. Reuse is not permission
to omit governing evidence, suppress an Unknown result, or bypass a required route preflight.

Before scaffold, audit, maintenance, migration, or a claim about whether a capability/rule/decision exists, read the complete versioned [Orrery operating-rules inventory](references/orrery-operating-rules-v1.json). It is an exact Skill projection of Core-owned `orrery-operating-rules-v1`; it extends consumption of the existing Authority Meta Model and is not a target-project fact or Seed.

When the platform-neutral CLI is available, run a read-only preflight before answering existence, implementation, validation, distribution/visibility, public/default/release, novelty, or absence questions:

`project-orrery operating-rules route --target <repo> --query "<question>" --fact-scope <scope> --json`

Then read the selected target-project AGENTS index, State, governing effective ADR/Approved Design, implementation and release evidence in receipt order. Keep these four axes separate: semantic/decision existence, implementation (including validation status), distribution/consumer wiring, and public/default/release. A missing template or consumer does not prove the semantics are absent; Accepted does not prove implemented; Candidate source does not prove public release.

For “跨项目通用原则／元规则／通用原则／运行契约／可移植规则” and equivalent English or indirect questions, the minimum governing evidence starts with Authority Meta Model State and ADR-0009, adding ADR-0011/0012 when version compatibility or document governance matters. The correct baseline is that the Meta Model already exists; portable delivery/consumer wiring may still be missing or scoped. Do not describe it as a newly discovered layer.

`SKILL.md` is an advisory bootstrap surface. Without a verified host pre-model hook it cannot mechanically force receipt consumption. Never claim stronger enforcement merely because this Skill or an Adapter is installed.

## Check the release channel

For an installed target, tell the user that the Skill is checking the stable release manifest, then run the cached checker before maintenance, migration, or viewer upgrades unless the user requested an offline-only workflow:

`python <skill>/scripts/check_project_orrery_update.py --target <repo>`

Use `--offline` when network access is unavailable or undesired. The checker is read-only, uses a 24-hour cache by default, and must not block ordinary documentation work merely because the release service is unavailable.

- `up_to_date`: continue with the installed Skill.
- `update_available_compatible`: show the tagged release and explain that updating the Skill is separate from upgrading the target viewer. Do not install either silently.
- `update_available_migration_required`: stop automatic upgrading and read the tagged migration notes against the target's manifest and authored documents.
- `installed_newer`: preserve the installed version and do not downgrade unless the user explicitly requests it.
- `current_incompatible`: do not mutate the target; obtain a compatible Skill or write an explicit migration plan.
- `unknown`: report that compatibility could not be verified, then continue only with work that does not depend on a new release.

Treat `release-manifest.json` as the machine-readable release contract. The distributed Skill version, installed target toolchain version, project-manifest format, and document schema are separate dimensions. Semantic Versioning communicates release intent; direct compatibility is decided by the manifest's declared ranges.

To update the installed Skill, fetch the exact tagged release into a temporary location, verify the packaged SHA-256 checksum when using a release archive, validate the new Skill, compare any local modifications, and back up the current Skill directory. Replace it only after user confirmation. A repository Skill installer may refuse to overwrite an existing destination; never delete the old Skill first or update from a moving `main` branch.

<!-- orrery:workflow-navigation:v1 -->
## Task workflows

For an adopted Orrery project, select only the workflow needed by the authorized request:

- [orrery-orchestrate](../orrery-orchestrate/SKILL.md): arrange approved work, reuse executors and follow up on results.
- [orrery-execute](../orrery-execute/SKILL.md): implement or resume scoped work, self-check and record delivery.
- [orrery-review](../orrery-review/SKILL.md): review a candidate; integrate only with explicit authority.

Scaffolding requires an explicit setup request; missing docs alone is not a trigger.
Continue design discussions here. Do not load all workflows, create a conversation, or grant
execution just by choosing a Skill. Use [task-scope.md](references/task-scope.md) when scope
or adjacent responsibilities are missing or disputed. Missing companion skills are a local
installation/capability gap, not permission to skip the project's rules.
<!-- /orrery:workflow-navigation:v1 -->

## Scaffold safely

1. After consuming the operating-rules inventory and any required route receipt, inspect the repository root, `AGENTS.md`, existing docs directories, and worktree status.
2. Identify the documentation authority root. In monorepos or two-root projects, do not move implementation merely to fit the template.
3. Treat the repository's existing `AGENTS.md` and progress source as authoritative throughout migration. Copying Orrery files is not formal adoption.
4. Preview the operation:

   `python <skill>/scripts/install_project_orrery.py --target <repo> --title "<project>" --dry-run`

5. Review every `SKIP`, `UPGRADE`, and mixed-toolchain warning. Default scaffolding creates missing files only.
6. Install:

   `python <skill>/scripts/install_project_orrery.py --target <repo> --title "<project>"`

7. For an existing repository, inventory its ADR numbering and document roles, then write a project-specific adoption ADR. The generated adoption proposal is not accepted and uses no real ADR number.
8. Update the real `AGENTS.md`, `PROGRESS`, and State Docs. Only then may the project call the authority chain integrated.
9. Customize generated placeholders from real repository evidence. Never claim an implementation exists because the scaffold mentions it.
10. First run dependency-free structure validation:

   `python <skill>/scripts/validate_installation.py --target <repo>`

11. Install viewer dependencies only when the user wants to run the site:

   `python -m pip install -r <repo>/scripts/docsite/requirements.txt`

12. Then validate the static build:

   `python <skill>/scripts/validate_installation.py --target <repo> --build`

## Upgrade viewer tooling

Run the installer with `--upgrade-tools`. It may replace only the viewer paths on Orrery's upgrade whitelist under `scripts/docsite/` and the two managed Windows launchers; it backs up differing copies under `.project-orrery-backup/<timestamp>/` first. A matching path does not prove Orrery originally created the file, so review the dry run and backup location. Older root launchers are preserved until an exact-hash managed migration explicitly owns their removal.

Never bulk-overwrite `AGENTS.md` or authored files under `docs/`. Migrate those semantically, one authority layer at a time.

After installing a compatible tagged Skill, preview the target-toolchain update separately:

`python <new-skill>/scripts/install_project_orrery.py --target <repo> --upgrade-tools --dry-run`

Review the version dimensions in `.project-orrery.json` and every backup path before removing `--dry-run`. A current Skill does not imply that the target viewer or document schema has already been upgraded.

## Maintain the authority chain

- Put immutable product constraints in Seed principles.
- Record durable choices and reasons in a new ADR. Amend or supersede earlier ADRs instead of rewriting history.
- Expand accepted choices in Approved Design.
- Map effective ADRs, approved design, implementation targets, validation, and State Doc updates in an Implementation Plan.
- Treat code, assets, configuration, data, and external state as the implementation truth.
- Describe only current behavior in State Docs, including divergence and known gaps.
- Record reproducible evidence under Validation.
- Use Snapshots only for dated evaluation.
- Keep research and examples in Library until a decision promotes them.

After implementation or validation, update `PROGRESS`, append `DEVLOG`, update affected State Docs, and refresh `HANDOFF` when the stopping point or risks changed.

## Run the observatory

- Windows normal: `<repo>/Start Orrery.vbs`
- Windows diagnostics: `<repo>/Start Orrery Console.bat`
- Cross-platform diagnostics: `python -X utf8 <repo>/scripts/docsite/serve_orrery.py --console`
- Static build only: `python -X utf8 <repo>/scripts/docsite/build_docsite.py`

The AI and radar features are optional. In the dynamic local observatory, open Ask Docs and use its settings button to configure OpenAI, DeepSeek, a loopback Broker, or another OpenAI-compatible provider. Provider keys are bound to the selected Provider and explicit Base URL in separate OS credential slots; the panel saves only non-secret settings, an enabled flag, and a binding fingerprint in the gitignored project-root `ai-config.json`. Saving enables the validated configuration without a separate connection-test call; normal dashboard generation may then begin. Testing a connection is optional and may incur a small provider charge. `python scripts/docsite/set_key.py --provider ... --base-url ...` remains the terminal fallback.

Standard keyring mode prevents plaintext project storage but does not isolate a key from other processes running as the same OS user. When that boundary matters, configure and run `scripts/docsite/llm_broker.py` under a separate OS identity, then select Local Broker in the panel and use its client token. The Broker is deterministic code, not an Agent; it pins the upstream endpoint, refuses redirects, allowlists models, caches identical non-stream requests, coalesces concurrent duplicates, and enforces daily request/token budgets. Running it as the same user provides routing and cost controls only, not Provider-key isolation. The static `docs/_site/index.html` reader is read-only and cannot configure credentials.

Never package API keys, `ai-config.json`, keyring contents, `.doccache.json`, `.port`, or generated `docs/_site/` into the skill or a public repository.

## Verify installation and viewer changes

Apply the installation/build checklist below to scaffold, installation, migration or viewer changes that need it.
For an ordinary author-document edit, use the task's relevant document review requirements; do not automatically
install dependencies, build the site, contact a provider, or rerun an unchanged suite. Explicit project gates and
the user's current verification instructions still apply. State what was and was not verified.

1. Run dependency-free validation, then `validate_installation.py --build` after installing requirements.
2. Use `--require-integrated` only after the target project has accepted an adoption ADR and updated its real entrances.
3. Confirm the generated site contains ADR, State, Library, and supporting document sections.
4. Confirm existing authored files were not silently overwritten.
5. Report scaffold status and authority-integration status separately, followed by created, skipped, upgraded, backed-up, and still-placeholder content.
