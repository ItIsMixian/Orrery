# Orrery Codex Adapter

Status: `experimental` and unreleased as an Adapter distribution;
runtime-`verified` only for the exact Codex/Windows scope recorded in
`adapter-manifest.json`.

This directory is an independently packageable Codex Skill adapter. It carries
Codex discovery metadata and invocation guidance only. It does not bundle the
Orrery Core, CLI, canonical templates, Observatory, or compatibility
rules.

The coordination runtime translates the stable App Server
`thread/status/changed`, `turn/started`, and `turn/completed` notifications and
explicit Orrery lifecycle receipts into provider-neutral
`coordination-event-v1` envelopes. Initialization opts out of agent-message
deltas, turn diffs, and command/file output streams. The runtime performs no
task action, model polling, full-history read, or `turn/steer`; opaque Codex IDs
remain Local-only. `scripts/coordination_client.py` is the managed App Server
client and hook handler used by the single Orrery Console supervisor; users do
not launch it manually. Existing Codex Desktop tasks deliver lifecycle identity
through trusted project/plugin Hooks because Desktop already owns their writer.
The handler ignores Prompt, transcript paths, assistant messages, tool output and
diff bodies. App Server subscription remains available only for a session that
Orrery owns. Public Adapter release still requires separate publication authority.

## Prerequisite

Install a compatible `project-orrery-cli` distribution first. The compatible
range and command name are declared in `adapter-manifest.json`. The Phase 1 CLI
is currently source-only, so this adapter is not yet a complete public install
path.

Before routing a task, the Adapter runs `scripts/check_cli_dependency.py` with
the same Python environment that supplies `project-orrery`. Missing package
metadata, a missing entrypoint, and versions outside the declared range fail
with a nonzero exit instead of falling back to legacy copied behavior.

## Preview and install

Codex discovers user skills from `$HOME/.agents/skills`. Preview an install
from a repository checkout by passing that parent directory explicitly:

```text
python adapters/codex/scripts/install_adapter.py --destination-root <skills-directory> --dry-run
python adapters/codex/scripts/install_adapter.py --destination-root <skills-directory>
```

An existing unknown `project-orrery` directory is never overwritten. A
recognized adapter or legacy v0.2 Skill can be migrated only with `--upgrade`;
the installer first moves the complete prior directory to a timestamped backup
next to, rather than inside, the Codex discovery root.

## Preview an upgrade or uninstall

```text
python adapters/codex/scripts/install_adapter.py --destination-root <skills-directory> --upgrade --dry-run
python adapters/codex/scripts/install_adapter.py --destination-root <skills-directory> --uninstall --dry-run
```

Uninstall is recoverable: the adapter directory is moved under a timestamped
trash directory next to the discovery root rather than deleted. Keeping backup
Skills outside that root prevents duplicate discovery. The installer manages
only the Codex adapter directory. It never scaffolds or upgrades a target
project.

## Isolate a same-name legacy Skill during runtime validation

When the authentication `CODEX_HOME` also contains the published legacy
`project-orrery` Skill, a repository Adapter and that user Skill are both
discoverable. Do not copy `auth.json` into a temporary home and do not treat an
ambiguous selector as Adapter evidence. Codex supports a per-run
`skills.config` disable override. On the verified `codex-cli
0.148.0-alpha.21` Windows runtime, the effective override used the resolved
legacy `SKILL.md` file path:

```text
codex exec --ignore-user-config -c 'skills.config=[{path="C:/Users/<user>/.codex/skills/project-orrery/SKILL.md",enabled=false}]' <other-verification-options> <prompt>
```

First compare `codex debug prompt-input` with and without the override. Proceed
only when the model-visible catalog contains exactly one `project-orrery`
entry and it is this Adapter. This path detail is scoped to the verified
runtime; re-check it when Codex changes.
