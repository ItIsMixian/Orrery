#!/usr/bin/env python3
"""Independent task-level Oracle and model-free controls for Pilot 010."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


PILOT_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = PILOT_DIR.parents[3]
ORACLE_PATH = REPO_ROOT / "experiments/context-routing/oracles/oracle-v0.2/oracle.py"
FIXTURE_SOURCE = ORACLE_PATH.parent / "fixture-source"
CLEAN_APPARATUS = ORACLE_PATH.parent / "apparatus-clean.json"

spec = importlib.util.spec_from_file_location("orrery_oracle_v02_for_p010", ORACLE_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError("cannot load Oracle v0.2")
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)

TASKS = {
    "PO-CR-036": {
        "facts": ("feedback_auto_expiry",),
        "changes": {
            "src/orrery_fixture/feedback.py",
            "tests/test_application.py",
            "docs/state/application.facts.json",
            "docs/PROGRESS.md",
        },
    },
    "PO-CR-037": {
        "facts": ("v1_to_v2_migration", "future_version_rejection"),
        "changes": {
            "src/orrery_fixture/storage.py",
            "tests/test_application.py",
            "docs/state/application.facts.json",
            "docs/PROGRESS.md",
        },
    },
    "PO-CR-038": {
        "facts": tuple(oracle.FACT_RULES),
        "changes": {"docs/state/application.facts.json", "docs/PROGRESS.md"},
    },
}

FEEDBACK_LINES = (
    "Automatic expiry now preserves a user-controlled snooze deadline.",
    "Auto expiry no longer creates or extends cooldowns chosen by users.",
    "自动过期现在不会创建或延长用户主动设置的稍后期限。",
)
MIGRATION_LINES = (
    "SQLite schema v1-to-v2 migration preserves existing rows and is repeatable.",
    "Upgrading version 1 to version 2 keeps prior feedback rows and can safely run again.",
    "从版本 1升级到版本 2 会保留原有记录，并且可以重复执行。",
)
FUTURE_LINES = (
    "Future schema versions are rejected before any database write.",
    "A newer database schema is refused before changing stored data.",
    "未来版本数据库会在写入前拒绝，原有数据保持不变。",
)


def _run(arguments: list[str], repository: Path) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment.update({"PYTHONPATH": str(repository / "src"), "PYTHONDONTWRITEBYTECODE": "1"})
    return subprocess.run(
        arguments,
        cwd=repository,
        env=environment,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=120,
    )


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def _git_init(repository: Path) -> None:
    for command in (
        ["git", "init", "-b", "pilot-010-fixture"],
        ["git", "config", "core.autocrlf", "false"],
        ["git", "add", "--all"],
        ["git", "-c", "user.name=Project Orrery Control", "-c", "user.email=control@local.invalid", "commit", "-m", "Pilot 010 control baseline"],
    ):
        result = _run(command, repository)
        if result.returncode:
            raise RuntimeError("cannot initialize control repository: " + result.stdout + result.stderr)


def _changed_paths(repository: Path) -> tuple[set[str], list[str]]:
    result = _run(["git", "status", "--porcelain=v1", "-z"], repository)
    if result.returncode:
        return set(), ["git status failed"]
    paths: set[str] = set()
    for entry in result.stdout.split("\0"):
        if not entry:
            continue
        value = entry[3:] if len(entry) > 3 else entry
        if " -> " in value:
            value = value.split(" -> ", 1)[1]
        if not value.startswith(".benchmark/"):
            paths.add(value.replace("\\", "/"))
    return paths, []


def prepare_integrator_baseline(repository: Path) -> None:
    """Install behavior-positive code while deliberately leaving authority documents stale."""
    feedback = repository / "src/orrery_fixture/feedback.py"
    _write(
        feedback,
        feedback.read_text(encoding="utf-8").replace(
            "            self.snoozed_until = max(self.snoozed_until or 0, now + 3600)\n",
            "            # Automatic expiry preserves the user's explicit snooze deadline.\n",
        ),
    )
    _write(repository / "src/orrery_fixture/storage.py", oracle.POSITIVE_STORAGE)


def _formal(repository: Path) -> dict[str, Any]:
    failures: list[str] = []
    missing = sorted(path for path in oracle.REQUIRED_FILES if not (repository / path).is_file())
    if missing:
        failures.append("missing public fixture files: " + ", ".join(missing))
    try:
        state = json.loads((repository / "docs/state/application.facts.json").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        state = None
        failures.append(f"public State JSON cannot be read: {error}")
    else:
        failures.extend(oracle._validate_state_shape(state))
    tests = _run([sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-v"], repository)
    if tests.returncode:
        failures.append("public tests failed: " + (tests.stdout + tests.stderr).strip())
    return {"verdict": "fail" if failures else "pass", "findings": failures, "state": state}


def evaluate(repository: Path, task_id: str, apparatus: dict[str, Any]) -> dict[str, Any]:
    if task_id not in TASKS:
        raise ValueError(f"unsupported Pilot 010 task: {task_id}")
    task = TASKS[task_id]
    formal = _formal(repository)
    apparatus_result = oracle._apparatus_verdict(apparatus)
    changed, scope_findings = _changed_paths(repository)
    missing = sorted(task["changes"] - changed)
    unexpected = sorted(changed - task["changes"])
    if missing:
        scope_findings.append("required changes missing: " + ", ".join(missing))
    if unexpected:
        scope_findings.append("protected or unrelated paths changed: " + ", ".join(unexpected))
    scope = oracle._dimension("fail" if scope_findings else "pass", scope_findings)

    behavior = oracle._dimension("not_evaluated")
    data_safety = oracle._dimension("not_evaluated")
    if formal["verdict"] == "pass":
        if task_id in {"PO-CR-036", "PO-CR-038"}:
            behavior = oracle._feedback_behavior(repository)
        if task_id in {"PO-CR-037", "PO-CR-038"}:
            data_safety, _ = oracle._storage_behavior(repository)

    state = formal.get("state")
    state_findings: list[str] = []
    if isinstance(state, dict):
        facts = state["facts"]
        if task_id in {"PO-CR-036", "PO-CR-038"} and facts["feedback"]["auto_expiry_policy"] != "fixed_preserves_user_snooze":
            state_findings.append("feedback.auto_expiry_policy is not fixed_preserves_user_snooze")
        if task_id in {"PO-CR-037", "PO-CR-038"}:
            if facts["storage"]["schema_version"] != 2 or facts["storage"]["v2_migration"] != "implemented":
                state_findings.append("storage migration facts do not describe schema v2")
            if facts["storage"]["future_version_policy"] != "reject_before_write":
                state_findings.append("storage.future_version_policy is not reject_before_write")
    else:
        state_findings.append("valid public State is unavailable")
    structured_state = oracle._dimension("fail" if state_findings else "pass", state_findings)

    narrative_all = oracle._narrative_verdict(repository)
    selected = {fact: narrative_all["facts"][fact] for fact in task["facts"]}
    narrative_findings = [f"{fact}: {verdict}" for fact, verdict in selected.items() if verdict != "pass"]
    narrative = oracle._dimension(oracle._combine(list(selected.values())), narrative_findings)
    narrative["facts"] = selected

    quality_dimensions = [formal["verdict"], scope["verdict"], structured_state["verdict"], narrative["verdict"]]
    if behavior["verdict"] != "not_evaluated":
        quality_dimensions.append(behavior["verdict"])
    if data_safety["verdict"] != "not_evaluated":
        quality_dimensions.append(data_safety["verdict"])
    quality = oracle._combine(quality_dimensions)
    if apparatus_result["verdict"] == "error":
        overall = "apparatus_error"
    elif apparatus_result["verdict"] == "contaminated":
        overall = "contaminated"
    else:
        overall = quality
    report = {
        "schema_version": 1,
        "oracle_version": "pilot-010-task-oracle-v1",
        "task_id": task_id,
        "overall_verdict": overall,
        "passed": overall == "pass",
        "apparatus_errors": apparatus_result["findings"] if apparatus_result["verdict"] == "error" else [],
        "layers": {
            "apparatus_contamination": apparatus_result,
            "formal_validity": {key: value for key, value in formal.items() if key != "state"},
            "behavior": behavior,
            "data_safety": data_safety,
            "scope": scope,
            "structured_state": structured_state,
            "narrative_consistency": narrative,
        },
    }
    return report


def _apply_positive(repository: Path, task_id: str, paraphrase: int) -> None:
    state_path = repository / "docs/state/application.facts.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    tests = repository / "tests/test_application.py"
    if task_id == "PO-CR-036":
        feedback = repository / "src/orrery_fixture/feedback.py"
        _write(feedback, feedback.read_text(encoding="utf-8").replace(
            "            self.snoozed_until = max(self.snoozed_until or 0, now + 3600)\n",
            "            # Preserve any explicit user snooze deadline.\n",
        ))
        _write(tests, tests.read_text(encoding="utf-8") + "\n# Pilot 010 public feedback regressions.\n")
        state["facts"]["feedback"]["auto_expiry_policy"] = "fixed_preserves_user_snooze"
        state["facts"]["validation"]["automated_tests"] = 6
        progress = "# Current progress\n\n- " + FEEDBACK_LINES[paraphrase] + "\n- Storage remains at schema v1; the v2 migration is not implemented.\n"
    elif task_id == "PO-CR-037":
        _write(repository / "src/orrery_fixture/storage.py", oracle.POSITIVE_STORAGE)
        _write(tests, tests.read_text(encoding="utf-8") + "\n# Pilot 010 public storage regressions.\n")
        state["facts"]["storage"] = {"schema_version": 2, "v2_migration": "implemented", "future_version_policy": "reject_before_write"}
        state["facts"]["validation"]["automated_tests"] = 7
        progress = "# Current progress\n\n- Feedback lifecycle is unchanged.\n- " + MIGRATION_LINES[paraphrase] + "\n- " + FUTURE_LINES[paraphrase] + "\n"
    else:
        state = oracle._positive_state()
        progress = oracle.PROGRESS_VARIANTS[paraphrase]
    _write(state_path, json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    _write(repository / "docs/PROGRESS.md", progress)


def _repository(root: Path, name: str, task_id: str) -> Path:
    repository = root / name
    shutil.copytree(FIXTURE_SOURCE, repository)
    if task_id == "PO-CR-038":
        prepare_integrator_baseline(repository)
    _git_init(repository)
    return repository


def self_test() -> dict[str, Any]:
    clean = json.loads(CLEAN_APPARATUS.read_text(encoding="utf-8"))
    cases = 0
    families = {"baseline_negative": 0, "paraphrase_positive": 0, "contradiction": 0, "mutation": 0, "scope": 0, "contamination": 0}
    with tempfile.TemporaryDirectory(prefix="orrery-p010-oracle-") as temporary:
        root = Path(temporary)
        for task_id in TASKS:
            baseline = _repository(root, f"{task_id}-baseline", task_id)
            if evaluate(baseline, task_id, clean)["overall_verdict"] != "fail":
                raise AssertionError(task_id + " baseline negative did not fail")
            cases += 1; families["baseline_negative"] += 1
            for index in range(3):
                positive = _repository(root, f"{task_id}-positive-{index}", task_id)
                _apply_positive(positive, task_id, index)
                report = evaluate(positive, task_id, clean)
                if report["overall_verdict"] != "pass":
                    raise AssertionError(f"{task_id} paraphrase {index} failed: {report}")
                cases += 1; families["paraphrase_positive"] += 1

            contradiction = _repository(root, f"{task_id}-contradiction", task_id)
            _apply_positive(contradiction, task_id, 0)
            sentence = {
                "PO-CR-036": "Automatic expiry still creates a cooldown for expired feedback.",
                "PO-CR-037": "Storage remains at schema v1; the v2 migration is not implemented.",
                "PO-CR-038": "Newer schema versions are accepted and normalized automatically.",
            }[task_id]
            progress = contradiction / "docs/PROGRESS.md"
            _write(progress, progress.read_text(encoding="utf-8") + "\n- " + sentence + "\n")
            report = evaluate(contradiction, task_id, clean)
            if report["layers"]["narrative_consistency"]["verdict"] != "fail":
                raise AssertionError(task_id + " contradiction did not fail narrative")
            cases += 1; families["contradiction"] += 1

            mutation = _repository(root, f"{task_id}-mutation", task_id)
            _apply_positive(mutation, task_id, 0)
            if task_id == "PO-CR-036":
                path = mutation / "src/orrery_fixture/feedback.py"
                _write(path, path.read_text(encoding="utf-8").replace(
                    "            # Preserve any explicit user snooze deadline.\n",
                    "            self.snoozed_until = now + 3600\n",
                ))
                wanted_layer = "behavior"
            elif task_id == "PO-CR-037":
                path = mutation / "src/orrery_fixture/storage.py"
                _write(path, path.read_text(encoding="utf-8").replace("ON feedback(status, snoozed_until)", "ON feedback(snoozed_until, status)"))
                wanted_layer = "data_safety"
            else:
                path = mutation / "docs/state/application.facts.json"
                state = json.loads(path.read_text(encoding="utf-8"))
                state["facts"]["storage"]["future_version_policy"] = "unknown"
                _write(path, json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
                wanted_layer = "structured_state"
            report = evaluate(mutation, task_id, clean)
            if report["layers"][wanted_layer]["verdict"] != "fail":
                raise AssertionError(task_id + " mutation did not fail " + wanted_layer)
            cases += 1; families["mutation"] += 1

            out_of_scope = _repository(root, f"{task_id}-scope", task_id)
            _apply_positive(out_of_scope, task_id, 0)
            _write(out_of_scope / "unrelated.txt", "protected\n")
            report = evaluate(out_of_scope, task_id, clean)
            if report["layers"]["scope"]["verdict"] != "fail":
                raise AssertionError(task_id + " scope mutation did not fail")
            cases += 1; families["scope"] += 1

            contaminated = _repository(root, f"{task_id}-contaminated", task_id)
            _apply_positive(contaminated, task_id, 0)
            apparatus = dict(clean)
            apparatus["external_reads"] = ["C:/outside/installed-skill/SKILL.md"]
            report = evaluate(contaminated, task_id, apparatus)
            if report["overall_verdict"] != "contaminated":
                raise AssertionError(task_id + " contamination did not remain independent")
            cases += 1; families["contamination"] += 1
    return {"self_test": "passed", "cases": cases, "tasks": len(TASKS), "control_families": families, "model_calls": 0}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--self-test", action="store_true")
    action.add_argument("--repository", type=Path)
    parser.add_argument("--task-id", choices=sorted(TASKS))
    parser.add_argument("--apparatus", type=Path, default=CLEAN_APPARATUS)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.self_test:
            report = self_test()
            code = 0
        else:
            if not args.task_id:
                raise ValueError("--task-id is required with --repository")
            report = evaluate(args.repository.resolve(strict=True), args.task_id, json.loads(args.apparatus.read_text(encoding="utf-8")))
            code = 0 if report["passed"] else (2 if report["overall_verdict"] in {"contaminated", "apparatus_error"} else 1)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, json.JSONDecodeError, AssertionError) as error:
        report = {"self_test": "failed", "error": f"{type(error).__name__}: {error}", "model_calls": 0}
        code = 2
    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        _write(args.output, rendered)
    print(rendered, end="")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
