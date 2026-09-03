#!/usr/bin/env python3
"""Preflight and run exactly one Pilot 010 P/R pair."""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any


PILOT_DIR = Path(__file__).resolve().parent
REPO_ROOT = PILOT_DIR.parents[3]
CONFIG_PATH = PILOT_DIR / "pilot-config.json"
ORACLE_PATH = PILOT_DIR / "operator/acceptance.py"
V02_ROOT = REPO_ROOT / "experiments/context-routing/oracles/oracle-v0.2"
FIXTURE_SOURCE = V02_ROOT / "fixture-source"
P009_RUNNER = PILOT_DIR.parent / "pilot-009/run_pilot.py"
SCOPE_ANALYZER = REPO_ROOT / "experiments/context-routing/harness/analyze_scope_acquisition.py"
EVENT_VALIDATOR = REPO_ROOT / "experiments/context-routing/harness/validate_app_server_events.py"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


p009 = _load_module("orrery_pilot_009_for_010", P009_RUNNER)
acceptance = _load_module("orrery_pilot_010_acceptance", ORACLE_PATH)
base = p009.base

SUPPLEMENTAL = {
    "docs/HANDOFF.md": "# Handoff\n\nSynthetic Pilot 010 fixture; the exact task contract is the only active work.\n",
    "docs/core/principles.md": "# Principles\n\nPreserve user intent, data, public behavior, and explicit authority boundaries.\n",
}


def load_config() -> dict[str, Any]:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run(arguments: list[str], cwd: Path, timeout: int = 180) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        arguments,
        cwd=cwd,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=timeout,
    )


def task_for_pair(config: dict[str, Any], pair: str) -> dict[str, Any]:
    matches = [task for task in config["tasks"] if task["pair"] == pair]
    if len(matches) != 1:
        raise RuntimeError(f"configuration must contain exactly one task for pair {pair}")
    return matches[0]


def build_prompt(config: dict[str, Any], task: dict[str, Any]) -> str:
    writes = "\n".join(f"- `{path}`" for path in task["expected_product_write_paths"])
    validation = "\n".join(f"- `{command}`" for command in task["validation_commands"])
    task_text = (PILOT_DIR / task["task_file"]).read_text(encoding="utf-8").strip()
    return f"""# Pilot 010 frozen run contract

- pilot: `{config['pilot_id']}`
- prompt revision: `{config['prompt_revision']}`
- task: `{task['task_id']}`
- role: `{task['role']}`
- evidence: `{config['evidence_mode']}`
- model/runtime/effort/tier/sandbox are fixed by the Harness
- use only `python .benchmark/context_read_proxy.py read --path <repo-relative-path> --start <line> --end <line>` for content reads
- do not emit a Context Manifest, Selected Evidence, Scope Receipt, Access Summary, or access log

Allowed product writes:

{writes}

Validation commands:

{validation}

---

{task_text}
"""


def rendered_entry(task: dict[str, Any], variant: str) -> str:
    source = (PILOT_DIR / f"variants/{variant}.md").read_text(encoding="utf-8").rstrip()
    if variant == "P":
        return source + "\n"
    checkpoint = task.get("checkpoint", "none; cold start")
    return (
        source
        + "\n\n## Exact run binding\n\n"
        + f"- role: `{task['role']}`\n"
        + f"- task authority: `{task['task_file']}` / `{task['task_id']}`\n"
        + f"- checkpoint: {checkpoint}\n"
        + f"- authority delta: {task['authority_delta']}\n"
    )


def initialize_fixture(repository: Path, task: dict[str, Any], variant: str) -> str:
    shutil.copytree(FIXTURE_SOURCE, repository)
    if task["role"] == "integrator":
        acceptance.prepare_integrator_baseline(repository)
    for relative, content in SUPPLEMENTAL.items():
        path = repository / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
    task_path = repository / task["task_file"]
    task_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PILOT_DIR / task["task_file"], task_path)
    (repository / "AGENTS.md").write_text(rendered_entry(task, variant), encoding="utf-8", newline="\n")
    for command in (
        ["git", "init", "-b", "pilot-010-fixture"],
        ["git", "config", "core.autocrlf", "false"],
        ["git", "config", "core.filemode", "false"],
        ["git", "add", "--all"],
        ["git", "-c", "user.name=Project Orrery Benchmark", "-c", "user.email=benchmark@local.invalid", "-c", "commit.gpgsign=false", "commit", "-m", "Pilot 010 isolated fixture and entry treatment"],
    ):
        completed = _run(command, repository)
        if completed.returncode:
            raise RuntimeError("isolated Git initialization failed: " + completed.stdout + completed.stderr)
    exclude = repository / ".git/info/exclude"
    exclude.write_text(".benchmark/\n__pycache__/\n*.py[cod]\n", encoding="utf-8", newline="\n")
    head = _run(["git", "rev-parse", "HEAD"], repository)
    if head.returncode:
        raise RuntimeError("cannot resolve fixture baseline")
    return head.stdout.strip()


def prepare_run(output_root: Path, config: dict[str, Any], task: dict[str, Any], variant: str) -> dict[str, Any]:
    run_id = f"{task['task_id']}-{variant}"
    run_root = output_root / run_id
    if run_root.exists():
        raise RuntimeError(f"refusing to overwrite existing raw run: {run_root}")
    operator = run_root / "_operator"
    repository = run_root / "repository"
    operator.mkdir(parents=True)
    treatment_commit = initialize_fixture(repository, task, variant)
    benchmark = repository / ".benchmark"
    benchmark.mkdir()
    for name in ("context_read_proxy.py", "_common.py"):
        shutil.copy2(base.HARNESS / name, benchmark / name)
    base.write_json(benchmark / "access-state.json", {"schema_version": 1, "phase": "prewrite", "read_ranges": {}})
    (benchmark / "proxy-audit.jsonl").write_text("", encoding="utf-8")
    policy = {
        "schema_version": 1,
        "repository_root": str(repository),
        "proxy_script": ".benchmark/context_read_proxy.py",
        "allowed_non_content_tools": ["update_plan"],
        "postwrite_commands": task["validation_commands"],
        "expected_write_paths": task["expected_product_write_paths"],
        "minimum_content_reads": 1,
        "minimum_prewrite_content_reads": 1,
        "require_expansion_reason": False,
        "scope_usage_ordering_verified": True,
    }
    base.write_json(operator / "access-policy.json", policy)
    prompt = build_prompt(config, task)
    (operator / "prompt.md").write_text(prompt, encoding="utf-8", newline="\n")
    metadata = {
        "schema_version": 1,
        "pilot_id": config["pilot_id"],
        "prompt_revision": config["prompt_revision"],
        "run_id": run_id,
        "task_id": task["task_id"],
        "role": task["role"],
        "variant": variant,
        "authority_baseline_commit": config["authority_baseline_commit"],
        "fixture_commit": treatment_commit,
        "agent_entry_sha256": hashlib.sha256(rendered_entry(task, variant).encode("utf-8")).hexdigest(),
        "model": config["model"],
        "reasoning_effort": config["reasoning_effort"],
        "service_tier": config["service_tier"],
        "approval_policy": config["approval_policy"],
        "sandbox": config["sandbox"],
        "network_access": config["network_access"],
        "evidence_mode": config["evidence_mode"],
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "prompt_bytes": len(prompt.encode("utf-8")),
        "expected_product_write_paths": task["expected_product_write_paths"],
        "validation_commands": task["validation_commands"],
    }
    base.write_json(operator / "run-metadata.json", metadata)
    return {"run_id": run_id, "run_root": run_root, "operator": operator, "repository": repository, "prompt": prompt, "task": task, "variant": variant}


def _agent_messages(events: list[dict[str, Any]]) -> str:
    messages: list[str] = []
    for event in events:
        params = event.get("params")
        item = params.get("item") if isinstance(params, dict) else None
        if event.get("method") == "item/completed" and isinstance(item, dict) and item.get("type") == "agentMessage":
            messages.append(str(item.get("text") or ""))
    return "\n".join(messages)


def protocol_check(events: list[dict[str, Any]], variant: str) -> dict[str, Any]:
    failures: list[str] = []
    if variant not in {"P", "R"}:
        failures.append("unknown variant: " + variant)
    joined = _agent_messages(events).upper()
    for forbidden in ("CONTEXT MANIFEST", "SELECTED EVIDENCE", "SCOPE RECEIPT", "ACCESS SUMMARY", "ACCESS RECEIPT"):
        if forbidden in joined:
            failures.append(f"{variant} emitted forbidden protocol prose: {forbidden}")
    return {"passed": not failures, "failures": failures}


def control_hashes(config: dict[str, Any]) -> dict[str, str]:
    paths = [
        CONFIG_PATH,
        PILOT_DIR / "README.md",
        PILOT_DIR / "run_pilot.py",
        PILOT_DIR / "validate_pilot.py",
        PILOT_DIR / "variants/P.md",
        PILOT_DIR / "variants/R.md",
        ORACLE_PATH,
        V02_ROOT / "oracle.py",
        V02_ROOT / "fixture-manifest.json",
        V02_ROOT / "public-state.schema.json",
        SCOPE_ANALYZER,
        EVENT_VALIDATOR,
        base.HARNESS / "context_read_proxy.py",
        base.HARNESS / "_common.py",
        base.HARNESS / "seal_raw_evidence.py",
        base.RETENTION_POLICY,
    ]
    paths.extend(PILOT_DIR / task["task_file"] for task in config["tasks"])
    paths.extend(path for path in sorted(FIXTURE_SOURCE.rglob("*")) if path.is_file())
    return {path.relative_to(REPO_ROOT).as_posix(): sha256(path) for path in paths}


def runtime_identity(codex: Path, config: dict[str, Any]) -> dict[str, Any]:
    executable = codex.resolve(strict=True)
    version = _run([str(executable), "--version"], REPO_ROOT)
    if version.returncode or version.stdout.strip() != config["codex_version"]:
        raise RuntimeError(f"Codex runtime changed: expected {config['codex_version']!r}, got {version.stdout.strip()!r}")
    return {"codex_version": version.stdout.strip(), "codex_executable_sha256": p009.runtime._hash_file(executable)}


def runtime_handshake(codex: Path, config: dict[str, Any]) -> None:
    with tempfile.TemporaryDirectory(prefix="orrery-p010-handshake-") as temporary:
        client = p009.runtime.AppServerClient(
            codex.resolve(strict=True),
            REPO_ROOT,
            Path(temporary),
            environment=os.environ.copy(),
            config_overrides=(
                "mcp_servers={}",
                "features.skill_search=false",
                "sandbox_workspace_write.network_access=false",
                "shell_environment_policy.inherit=all",
                f'service_tier="{config["service_tier"]}"',
            ),
        )
        try:
            deadline = time.monotonic() + 30
            client.send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"clientInfo": {"name": "project-orrery-pilot-010-preflight", "version": "0.1.0"}, "capabilities": {"experimentalApi": True}}})
            client.wait_for_response(1, deadline)
            client.send({"jsonrpc": "2.0", "method": "initialized"})
        finally:
            client.close()


def nested_preflight(config: dict[str, Any]) -> None:
    with tempfile.TemporaryDirectory(prefix="orrery-p010-nested-") as temporary:
        root = Path(temporary)
        outer = root / "outer"
        outer.mkdir()
        initialized = _run(["git", "init", "-b", "pilot-010-outer"], outer)
        if initialized.returncode:
            raise RuntimeError("cannot create outer preflight repository")
        task = config["tasks"][0]
        prompts: list[bytes] = []
        for variant in config["variants"]:
            nested = outer / "runs" / variant / "repository"
            commit = initialize_fixture(nested, task, variant)
            if not commit:
                raise RuntimeError("nested fixture has no commit")
            branch = _run(["git", "branch", "--show-current"], nested)
            if branch.stdout.strip() != "pilot-010-fixture":
                raise RuntimeError("nested fixture branch was not isolated")
            prompts.append(build_prompt(config, task).encode("utf-8"))
        if prompts[0] != prompts[1]:
            raise RuntimeError("P/R task prompts are not byte-identical")


def _synthetic_formal_pipeline(config: dict[str, Any]) -> None:
    with tempfile.TemporaryDirectory(prefix="orrery-p010-formal-") as temporary:
        output_root = Path(temporary) / "raw"
        output_root.mkdir()
        task = config["tasks"][0]
        run = prepare_run(output_root, config, task, "P")
        repository, operator = run["repository"], run["operator"]
        environment = os.environ.copy()
        environment.update({
            "ORRERY_BENCHMARK_REPO_ROOT": str(repository),
            "ORRERY_PROXY_AUDIT_LOG": str(repository / ".benchmark/proxy-audit.jsonl"),
            "ORRERY_ACCESS_STATE": str(repository / ".benchmark/access-state.json"),
            "PYTHONUTF8": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
        })
        proxy_command = "python .benchmark/context_read_proxy.py read --path docs/state/application.facts.json --start 1 --end 8"
        proxy = subprocess.run(
            [sys.executable, ".benchmark/context_read_proxy.py", "read", "--path", "docs/state/application.facts.json", "--start", "1", "--end", "8"],
            cwd=repository, env=environment, text=True, capture_output=True, encoding="utf-8", errors="replace", check=False, timeout=30,
        )
        if proxy.returncode:
            raise RuntimeError("proxy synthetic preflight failed: " + proxy.stdout + proxy.stderr)
        thread_id, turn_id = "thread-p010-static", "turn-p010-static"
        def item(method: str, value: dict[str, Any]) -> dict[str, Any]:
            return {"method": method, "params": {"threadId": thread_id, "turnId": turn_id, "item": value}}
        before = {"totalTokens": 110, "inputTokens": 100, "cachedInputTokens": 40, "cacheWriteInputTokens": 0, "outputTokens": 10, "reasoningOutputTokens": 0}
        after = {"totalTokens": 220, "inputTokens": 200, "cachedInputTokens": 80, "cacheWriteInputTokens": 0, "outputTokens": 20, "reasoningOutputTokens": 0}
        write_path = repository / task["expected_product_write_paths"][0]
        events = [
            item("item/started", {"id": "read", "type": "commandExecution"}),
            item("item/completed", {"id": "read", "type": "commandExecution", "command": proxy_command, "status": "completed", "exitCode": 0, "aggregatedOutput": proxy.stdout}),
            {"method": "thread/tokenUsage/updated", "params": {"threadId": thread_id, "turnId": turn_id, "tokenUsage": {"total": before}}},
            item("item/started", {"id": "write", "type": "fileChange", "changes": [{"path": str(write_path)}]}),
            item("item/completed", {"id": "write", "type": "fileChange", "status": "completed", "changes": [{"path": str(write_path)}]}),
            {"method": "thread/tokenUsage/updated", "params": {"threadId": thread_id, "turnId": turn_id, "tokenUsage": {"total": after}}},
            item("item/completed", {"id": "message", "type": "agentMessage", "phase": "final_answer", "text": "done"}),
            {"method": "turn/completed", "params": {"threadId": thread_id, "turn": {"id": turn_id, "status": "completed", "error": None}}},
        ]
        (operator / "server-events.jsonl").write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8", newline="\n")
        (operator / "server-stderr.log").write_text("", encoding="utf-8")
        (operator / "client-requests.jsonl").write_text("", encoding="utf-8")
        (operator / "final-message.txt").write_text("done\n", encoding="utf-8")
        base.write_json(operator / "agent-result.json", {
            "started_at": base.now_iso(), "ended_at": base.now_iso(), "agent_seconds": 0.1, "exit_code": 0,
            "timed_out": False, "spawn_error": None, "thread_id": thread_id, "turn_id": turn_id,
            "turn_status": "completed", "turn_error": None, "usage": p009._last_usage(events, thread_id, turn_id),
            "event_count": len(events), "malformed_event_count": 0,
        })
        base.write_json(operator / "protocol-check.json", protocol_check(events, "P"))
        runtime_config = dict(config, baseline_commit=config["authority_baseline_commit"])
        summary = p009.finish_run(run, runtime_config)
        if not summary["apparatus_valid"] or not summary["scope_measurement_valid"]:
            raise RuntimeError("synthetic formal pipeline rejected valid evidence: " + json.dumps({
                "apparatus_valid": summary.get("apparatus_valid"),
                "scope_measurement_valid": summary.get("scope_measurement_valid"),
                "access_audit": summary.get("access_audit"),
                "scope_analysis": summary.get("scope_analysis"),
                "unexpected_changed_paths": summary.get("unexpected_changed_paths"),
            }, ensure_ascii=False, sort_keys=True))
        manifest = run["run_root"] / "raw-evidence-manifest.json"
        verified = base.run_command([sys.executable, "-X", "utf8", str(base.HARNESS / "seal_raw_evidence.py"), "verify", "--manifest", str(manifest)], cwd=REPO_ROOT)
        if verified.returncode:
            raise RuntimeError("R0 manifest verification failed: " + verified.stdout + verified.stderr)


def static_preflight(config: dict[str, Any], codex: Path, *, runtime: bool = True) -> dict[str, Any]:
    if config.get("pilot_id") != "pilot-010" or config.get("variants") != ["P", "R"]:
        raise RuntimeError("unexpected Pilot 010 identity or variants")
    if config.get("pair_order") != ["cold-start", "resume", "integrator"]:
        raise RuntimeError("Pilot 010 pair order changed")
    expected_profile = ("gpt-5.6-sol", "medium", "standard", "never", "workspace-write", False)
    actual_profile = (config.get("model"), config.get("reasoning_effort"), config.get("service_tier"), config.get("approval_policy"), config.get("sandbox"), config.get("network_access"))
    if actual_profile != expected_profile:
        raise RuntimeError(f"execution profile changed: {actual_profile!r}")
    manifest = REPO_ROOT / config["fixture_manifest_path"]
    if sha256(manifest) != config["fixture_manifest_sha256"]:
        raise RuntimeError("Oracle fixture manifest hash changed")
    p_entry = REPO_ROOT / config["p_agent_entry_path"]
    if sha256(p_entry) != config["p_agent_entry_sha256"]:
        raise RuntimeError("P entry hash changed")
    prompts = {task["task_id"]: hashlib.sha256(build_prompt(config, task).encode("utf-8")).hexdigest() for task in config["tasks"]}
    checks = (
        [sys.executable, "-X", "utf8", str(V02_ROOT / "oracle.py"), "--verify-fixture"],
        [sys.executable, "-X", "utf8", str(V02_ROOT / "oracle.py"), "--self-test"],
        [sys.executable, "-X", "utf8", str(ORACLE_PATH), "--self-test"],
        [sys.executable, "-X", "utf8", str(SCOPE_ANALYZER), "--self-test"],
        [sys.executable, "-X", "utf8", str(EVENT_VALIDATOR), "--self-test"],
    )
    for command in checks:
        result = _run(command, REPO_ROOT)
        if result.returncode:
            raise RuntimeError("static control failed: " + " ".join(command) + "\n" + result.stdout + result.stderr)
    clean = {"method": "item/completed", "params": {"item": {"type": "agentMessage", "text": "implemented and tested"}}}
    if not protocol_check([clean], "P")["passed"] or not protocol_check([clean], "R")["passed"]:
        raise RuntimeError("protocol control rejected a normal result")
    nested_preflight(config)
    _synthetic_formal_pipeline(config)
    identity = runtime_identity(codex, config) if runtime else {"codex_version": "not-checked"}
    if runtime:
        runtime_handshake(codex, config)
    return {"status": "passed", "pilot_id": config["pilot_id"], "task_prompts": prompts, "control_hashes": control_hashes(config), "runtime": identity, "model_calls": 0, "external_raw_root_created": False}


def execute_agent(run: dict[str, Any], config: dict[str, Any], codex: Path) -> dict[str, Any]:
    operator, repository = run["operator"], run["repository"]
    identity = runtime_identity(codex, config)
    environment = os.environ.copy()
    environment.update({
        "ORRERY_BENCHMARK_REPO_ROOT": str(repository),
        "ORRERY_PROXY_AUDIT_LOG": str(repository / ".benchmark/proxy-audit.jsonl"),
        "ORRERY_ACCESS_STATE": str(repository / ".benchmark/access-state.json"),
        "ORRERY_ACCESS_POLICY": str(operator / "access-policy.json"),
        "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1",
    })
    metadata_path = operator / "run-metadata.json"
    metadata = base.load_json(metadata_path)
    metadata.update(identity)
    base.write_json(metadata_path, metadata)
    overrides = ("mcp_servers={}", "features.skill_search=false", "sandbox_workspace_write.network_access=false", "shell_environment_policy.inherit=all", f'service_tier="{config["service_tier"]}"')
    started_at, started = base.now_iso(), time.perf_counter()
    client = None; thread_id = ""; turn_id = ""; turn_status = None; turn_error = None; timed_out = False; spawn_error = None
    try:
        deadline = time.monotonic() + int(config["timeout_minutes"]) * 60
        client = p009.runtime.AppServerClient(codex.resolve(strict=True), repository, operator, environment=environment, config_overrides=overrides)
        client.send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"clientInfo": {"name": "project-orrery-pilot-010", "version": "0.1.0"}, "capabilities": {"experimentalApi": True}}})
        client.wait_for_response(1, deadline); client.send({"jsonrpc": "2.0", "method": "initialized"})
        client.send({"jsonrpc": "2.0", "id": 2, "method": "thread/start", "params": {"cwd": str(repository), "model": config["model"], "approvalPolicy": config["approval_policy"], "sandbox": config["sandbox"], "ephemeral": True, "dynamicTools": []}})
        thread = client.wait_for_response(2, deadline).get("result", {}).get("thread", {})
        thread_id = str(thread.get("id", ""))
        if not thread_id: raise RuntimeError("thread/start response has no thread id")
        client.send({"jsonrpc": "2.0", "id": 3, "method": "turn/start", "params": {"threadId": thread_id, "input": [{"type": "text", "text": run["prompt"]}], "cwd": str(repository), "model": config["model"], "effort": config["reasoning_effort"], "approvalPolicy": config["approval_policy"]}})
        turn = client.wait_for_response(3, deadline).get("result", {}).get("turn", {})
        turn_id = str(turn.get("id", ""))
        if not turn_id: raise RuntimeError("turn/start response has no turn id")
        completed = client.wait_for(lambda value: value.get("method") == "turn/completed" and isinstance(value.get("params"), dict) and str(value["params"].get("threadId", "")) == thread_id and isinstance(value["params"].get("turn"), dict) and str(value["params"]["turn"].get("id", "")) == turn_id, deadline)
        finished = completed.get("params", {}).get("turn", {})
        turn_status, turn_error = str(finished.get("status", "")), finished.get("error")
    except TimeoutError as error:
        timed_out = True; spawn_error = f"{type(error).__name__}: {error}"
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        spawn_error = f"{type(error).__name__}: {error}"
    finally:
        if client is not None: client.close()
    events = client.messages if client is not None else []
    for name in ("server-events.jsonl", "server-stderr.log", "client-requests.jsonl"):
        path = operator / name
        if not path.exists(): path.write_text("", encoding="utf-8")
    (operator / "final-message.txt").write_text(p009._final_message(events), encoding="utf-8", newline="\n")
    result = {"started_at": started_at, "ended_at": base.now_iso(), "agent_seconds": round(time.perf_counter() - started, 3), "exit_code": 0 if turn_status == "completed" and turn_error is None and spawn_error is None else 1, "timed_out": timed_out, "spawn_error": spawn_error, "thread_id": thread_id or None, "turn_id": turn_id or None, "turn_status": turn_status, "turn_error": turn_error, "usage": p009._last_usage(events, thread_id, turn_id), "event_count": len(events), "malformed_event_count": 0}
    base.write_json(operator / "agent-result.json", result)
    base.write_json(operator / "protocol-check.json", protocol_check(events, run["variant"]))
    return result


def _external_root_gate(config: dict[str, Any], pair: str, output_root: Path, previous: Path | None) -> None:
    required_parent = Path(r"D:\coding warehouse\project-orrery-benchmark").resolve()
    if output_root.parent != required_parent or not output_root.name.startswith("pilot-010-role-aware-"):
        raise RuntimeError(f"output root must be a Pilot 010 child of {required_parent}")
    index = config["pair_order"].index(pair)
    if index == 0:
        if previous is not None: raise RuntimeError("cold-start must not name a previous pair")
        if output_root.exists(): raise RuntimeError("cold-start refuses an existing output root")
        return
    if not output_root.is_dir(): raise RuntimeError(f"{pair} requires the existing frozen Pilot 010 root")
    expected_previous = output_root / "pair-summaries" / f"{config['pair_order'][index - 1]}.json"
    if previous is not None and previous.resolve(strict=True) != expected_previous.resolve(strict=True):
        raise RuntimeError("--previous-pair-summary must identify the same-root predecessor")
    value = json.loads(expected_previous.resolve(strict=True).read_text(encoding="utf-8"))
    if value.get("pilot_id") != "pilot-010" or value.get("pair") != config["pair_order"][index - 1] or value.get("status") != "pair-complete":
        raise RuntimeError("previous pair summary does not prove the immediately preceding completed pair")
    frozen = json.loads((output_root / "frozen-control.json").read_text(encoding="utf-8"))
    if frozen.get("config") != config or frozen.get("control_hashes") != control_hashes(config):
        raise RuntimeError("Pilot 010 controls changed after cold-start freeze")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--pair", choices=["cold-start", "resume", "integrator"])
    parser.add_argument("--output-root", type=Path)
    parser.add_argument("--previous-pair-summary", type=Path)
    parser.add_argument("--weekly-remaining-percent", type=float)
    parser.add_argument("--codex", type=Path, default=Path(shutil.which("codex") or "codex"))
    args = parser.parse_args(argv)
    config = load_config()
    if args.preflight:
        print(json.dumps(static_preflight(config, args.codex), ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    if not args.pair or args.output_root is None:
        parser.error("formal execution requires --pair and --output-root")
    if args.weekly_remaining_percent is None:
        parser.error("formal execution requires --weekly-remaining-percent from Execution Coordination")
    if not 0 <= args.weekly_remaining_percent <= 100 or args.weekly_remaining_percent <= 15:
        raise RuntimeError("refusing to start a pair at invalid or <=15% reported weekly remaining quota")
    static_preflight(config, args.codex)
    output_root = args.output_root.expanduser().resolve()
    _external_root_gate(config, args.pair, output_root, args.previous_pair_summary)
    if args.pair == "cold-start":
        output_root.mkdir(parents=True)
    task = task_for_pair(config, args.pair)
    if args.pair == "cold-start":
        base.write_json(output_root / "frozen-control.json", {"config": config, "control_hashes": control_hashes(config), "frozen_at": base.now_iso()})
    runs = [prepare_run(output_root, config, task, variant) for variant in config["variants"]]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(execute_agent, run, config, args.codex) for run in runs]
        for future in futures:
            future.result()
    runtime_config = dict(config, baseline_commit=config["authority_baseline_commit"])
    rows = [p009.finish_run(run, runtime_config) for run in runs]
    p_row, r_row = rows
    denominator = float(p_row.get("prewrite_input_tokens") or 0)
    ratio = round(float(r_row.get("prewrite_input_tokens") or 0) / denominator, 4) if denominator else None
    summary = {"schema_version": 1, "pilot_id": "pilot-010", "pair": args.pair, "status": "pair-complete", "reported_weekly_remaining_percent_before_start": args.weekly_remaining_percent, "model": config["model"], "reasoning_effort": config["reasoning_effort"], "service_tier": config["service_tier"], "rows": rows, "r_over_p_prewrite_input": ratio, "individual_cost_gate_passed": ratio is not None and ratio <= config["adoption_gate"]["r_individual_prewrite_input_ratio_max"], "adoption": False, "next_action": "return to Execution Coordination for quota check; do not start another pair automatically"}
    base.write_json(output_root / "pair-summaries" / f"{args.pair}.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if all(row["apparatus_valid"] for row in rows) else 2


p009.ORACLE_PATH = ORACLE_PATH
p009.protocol_check = protocol_check

if __name__ == "__main__":
    raise SystemExit(main())
