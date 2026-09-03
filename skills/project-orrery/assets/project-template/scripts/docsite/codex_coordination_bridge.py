#!/usr/bin/env python3
"""Managed Local-only Codex App Server bridge for Orrery coordination."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import queue
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence


MAX_MESSAGE_BYTES = 2 * 1024 * 1024
MAX_BINDINGS = 128
RESCAN_SECONDS = 2.0
MAX_BACKOFF_SECONDS = 30.0


def _add_source_paths(project_root: Path) -> None:
    for component in ("project-orrery-core", "project-orrery-observatory", "project-orrery-cli"):
        source = project_root / "packages" / component / "src"
        if source.is_dir() and str(source) not in sys.path:
            sys.path.insert(0, str(source))


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _no_window() -> dict[str, Any]:
    if os.name != "nt":
        return {}
    return {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)}


def _git_common_dir(project_root: Path) -> Path:
    completed = subprocess.run(
        ["git", "-C", str(project_root), "rev-parse", "--path-format=absolute", "--git-common-dir"],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=10, check=False, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"},
        **_no_window(),
    )
    if completed.returncode:
        raise RuntimeError("coordination bridge requires a local Git repository")
    return Path(os.path.realpath(completed.stdout.strip()))


def _runtime_root(project_root: Path) -> Path:
    return _git_common_dir(project_root) / "orrery" / "runtime" / "codex-coordination-bridge"


def _atomic_json(path: Path, value: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(dict(value), ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8") + b"\n"
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with temporary.open("xb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _load_json(path: Path, maximum: int = MAX_MESSAGE_BYTES) -> dict[str, Any]:
    metadata = path.stat()
    if not path.is_file() or metadata.st_size > maximum:
        raise ValueError("coordination input is not a bounded regular file")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("coordination input root must be an object")
    return value


def _load_adapter_runtime(project_root: Path):
    candidates = (
        project_root / "adapters" / "codex" / "scripts" / "coordination_runtime.py",
        Path(__file__).with_name("coordination_runtime.py"),
    )
    source = next((path for path in candidates if path.is_file()), None)
    if source is None:
        raise RuntimeError("Codex coordination translator is unavailable")
    spec = importlib.util.spec_from_file_location("orrery_codex_coordination_runtime", source)
    if spec is None or spec.loader is None:
        raise RuntimeError("Codex coordination translator cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _binding_from_session(session: Mapping[str, Any]) -> dict[str, Any] | None:
    attached = session.get("platform_session")
    if not isinstance(attached, Mapping) or attached.get("adapter") not in {"codex", "project-orrery-codex"}:
        return None
    thread_id = attached.get("session_id")
    if not isinstance(thread_id, str) or not thread_id:
        return None
    runtime = str(session.get("runtime_condition", "offline"))
    observed = "active" if runtime == "active" else "failed" if runtime == "failed" else "idle"
    return {
        "binding": {
            "schema_version": 1, "contract_type": "platform-session-binding",
            "workstream_id": str(session["workstream_id"]), "worktree_id": str(session["worktree_id"]),
            "adapter": "codex", "host_id": str(session.get("host_id", "local-host")),
            "opaque_session_id": thread_id, "capabilities": ["status", "open"],
            "is_primary": True, "observed_status": observed,
            "observed_at": str(session.get("captured_at") or _timestamp()), "visibility": "local-only",
        },
        "plane": "execution",
    }


def discover_bindings(project_root: Path, runtime) -> list[dict[str, Any]]:
    common = _git_common_dir(project_root)
    candidates = [common / "orrery" / "worktree.json"]
    worktrees = common / "worktrees"
    if worktrees.is_dir():
        candidates.extend(sorted(worktrees.glob("*/orrery/worktree.json")))
    private = _runtime_root(project_root) / "bindings.json"
    items: list[dict[str, Any]] = []
    for path in candidates[:MAX_BINDINGS]:
        if not path.is_file():
            continue
        try:
            item = _binding_from_session(_load_json(path))
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        if item is not None:
            items.append(item)
    if private.is_file():
        value = _load_json(private)
        if set(value) != {"schema_version", "contract_type", "items"} or value.get("schema_version") != 1:
            raise ValueError("private coordination bindings are incompatible")
        raw_items = value.get("items")
        if not isinstance(raw_items, list) or len(raw_items) > MAX_BINDINGS:
            raise ValueError("private coordination bindings are unbounded")
        for item in raw_items:
            if not isinstance(item, Mapping) or set(item) != {"binding", "plane"}:
                raise ValueError("private coordination binding shape is invalid")
            plane = str(item["plane"])
            if plane not in {"execution", "product-decision"}:
                raise ValueError("private coordination plane is invalid")
            items.append({"binding": runtime.normalize_platform_session_binding(item["binding"]), "plane": plane})
    unique: dict[tuple[str, str], dict[str, Any]] = {}
    for item in items:
        binding = runtime.normalize_platform_session_binding(item["binding"])
        unique[(str(binding["opaque_session_id"]), str(item["plane"]))] = {
            "binding": binding, "plane": str(item["plane"]),
        }
    return [unique[key] for key in sorted(unique)]


def register_binding(project_root: Path, runtime, *, binding_path: Path, plane: str) -> dict[str, Any]:
    binding = runtime.normalize_platform_session_binding(_load_json(binding_path))
    return register_binding_value(project_root, runtime, binding=binding, plane=plane)


def register_binding_value(project_root: Path, runtime, *, binding: Mapping[str, Any], plane: str) -> dict[str, Any]:
    binding = runtime.normalize_platform_session_binding(binding)
    if plane not in {"execution", "product-decision"}:
        raise ValueError("coordination plane is invalid")
    root = _runtime_root(project_root)
    path = root / "bindings.json"
    existing = {"schema_version": 1, "contract_type": "codex-coordination-bindings-v1", "items": []}
    if path.is_file():
        existing = _load_json(path)
    items = [item for item in existing.get("items", []) if not (
        item.get("binding", {}).get("opaque_session_id") == binding["opaque_session_id"]
        and item.get("plane") == plane
    )]
    items.append({"binding": binding, "plane": plane})
    items.sort(key=lambda item: (item["plane"], item["binding"]["opaque_session_id"]))
    if len(items) > MAX_BINDINGS:
        raise ValueError("coordination binding count exceeds the bound")
    _atomic_json(path, {"schema_version": 1, "contract_type": "codex-coordination-bindings-v1", "items": items})
    return {"registered": True, "binding_count": len(items), "visibility": "local-only"}


def _auto_bind_current_worktree(project_root: Path, runtime, session_id: str) -> dict[str, Any] | None:
    completed = subprocess.run(
        ["git", "-C", str(project_root), "rev-parse", "--git-path", "orrery/worktree.json"],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=10, check=False, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"},
        **_no_window(),
    )
    if completed.returncode:
        return None
    path = Path(completed.stdout.strip())
    if not path.is_absolute():
        path = project_root / path
    try:
        session = _load_json(path.resolve())
    except (OSError, ValueError, json.JSONDecodeError):
        return None
    required = ("workstream_id", "worktree_id", "host_id", "captured_at")
    if any(not isinstance(session.get(field), str) or not session.get(field) for field in required):
        return None
    binding = {
        "schema_version": 1, "contract_type": "platform-session-binding",
        "workstream_id": session["workstream_id"], "worktree_id": session["worktree_id"],
        "adapter": "codex", "host_id": session["host_id"], "opaque_session_id": session_id,
        "capabilities": ["status", "open"], "is_primary": True,
        "observed_status": "active", "observed_at": _timestamp(), "visibility": "local-only",
    }
    register_binding_value(project_root, runtime, binding=binding, plane="execution")
    return {"binding": runtime.normalize_platform_session_binding(binding), "plane": "execution"}


class AppServer:
    def __init__(self, command: str | Sequence[str] = "codex") -> None:
        self.command = [command] if isinstance(command, str) else list(command)
        if not self.command or any(not isinstance(item, str) or not item for item in self.command):
            raise ValueError("Codex App Server command is invalid")
        self.process: subprocess.Popen[bytes] | None = None
        self.messages: queue.Queue[dict[str, Any]] = queue.Queue(maxsize=512)
        self.reader: threading.Thread | None = None
        self.next_id = 1

    def start(self, runtime) -> None:
        self.process = subprocess.Popen(
            [*self.command, "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, cwd=None, **_no_window(),
        )
        self.reader = threading.Thread(target=self._read, daemon=True, name="orrery-codex-app-server-reader")
        self.reader.start()
        self.send(runtime.initialization_request(request_id=0))
        self.wait_response(0, timeout=20)
        self.send({"method": "initialized", "params": {}})

    def _read(self) -> None:
        assert self.process is not None and self.process.stdout is not None
        for raw in self.process.stdout:
            if len(raw) > MAX_MESSAGE_BYTES:
                continue
            try:
                value = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                continue
            if isinstance(value, dict):
                try:
                    self.messages.put(value, timeout=1)
                except queue.Full:
                    return

    def send(self, value: Mapping[str, Any]) -> None:
        if self.process is None or self.process.stdin is None or self.process.poll() is not None:
            raise RuntimeError("Codex App Server is unavailable")
        payload = json.dumps(dict(value), ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n"
        self.process.stdin.write(payload)
        self.process.stdin.flush()

    def request(self, method: str, params: Mapping[str, Any]) -> int:
        request_id = self.next_id
        self.next_id += 1
        self.send({"method": method, "id": request_id, "params": dict(params)})
        return request_id

    def wait_response(self, request_id: int, *, timeout: float) -> dict[str, Any]:
        deferred: list[dict[str, Any]] = []
        deadline = time.monotonic() + timeout
        try:
            while time.monotonic() < deadline:
                value = self.messages.get(timeout=max(0.01, deadline - time.monotonic()))
                if value.get("id") == request_id:
                    if "error" in value:
                        raise RuntimeError("Codex App Server request failed")
                    return value
                deferred.append(value)
        finally:
            for value in deferred:
                self.messages.put_nowait(value)
        raise TimeoutError("Codex App Server response timed out")

    def stop(self) -> None:
        process = self.process
        if process is None:
            return
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        if process.stdin is not None:
            process.stdin.close()
        if process.stdout is not None:
            process.stdout.close()


def _append_result(project_root: Path, result: Mapping[str, Any]) -> bool:
    event = result.get("event")
    if not isinstance(event, Mapping):
        return False
    from project_orrery_core.coordination_events import append_coordination_event

    append_coordination_event(project_root, event, expected_revision=int(event["revision"]) - 1)
    return True


def _apply_focus(project_root: Path, result: Mapping[str, Any]) -> bool:
    action = result.get("focus_action")
    if not isinstance(action, Mapping):
        return False
    from project_orrery_core.coordination_events import (
        acquire_focus_lease, inspect_focus_lease, release_focus_lease,
    )

    state = inspect_focus_lease(project_root)
    if action["action"] == "acquire":
        acquire_focus_lease(
            project_root, lease_id=str(action["lease_id"]), turn_ref=str(action["turn_ref"]),
            expected_revision=int(state["revision"]), acquired_at=str(action["occurred_at"]),
        )
    else:
        release_focus_lease(
            project_root, lease_id=str(action["lease_id"]), turn_ref=str(action["turn_ref"]),
            expected_revision=int(state["revision"]),
        )
    return True


def handle_hook_event(project_root: Path, raw: Mapping[str, Any]) -> dict[str, Any]:
    """Consume only stable opaque hook identity; ignore all message/transcript fields."""
    runtime = _load_adapter_runtime(project_root)
    event_name = raw.get("hook_event_name")
    session_id = raw.get("session_id")
    turn_id = raw.get("turn_id")
    if event_name not in {"SessionStart", "SessionEnd", "UserPromptSubmit", "Stop", "Interrupt"}:
        return {"matched": False, "reason_code": "unsupported-hook", "model_calls": 0}
    if not isinstance(session_id, str) or not session_id:
        return {"matched": False, "reason_code": "missing-session-id", "model_calls": 0}
    selected = next(
        (
            item for item in discover_bindings(project_root, runtime)
            if item["binding"]["opaque_session_id"] == session_id
        ),
        None,
    )
    if selected is None and event_name == "SessionStart":
        selected = _auto_bind_current_worktree(project_root, runtime, session_id)
    if selected is None:
        return {"matched": False, "reason_code": "binding-absent", "model_calls": 0}
    if event_name in {"UserPromptSubmit", "Stop", "Interrupt"} and (
        not isinstance(turn_id, str) or not turn_id
    ):
        return {"matched": False, "reason_code": "missing-turn-id", "model_calls": 0}
    if event_name == "SessionStart":
        notification = {
            "method": "thread/status/changed",
            "params": {"threadId": session_id, "status": {"type": "active"}},
        }
    elif event_name == "SessionEnd":
        notification = {
            "method": "thread/status/changed",
            "params": {"threadId": session_id, "status": {"type": "idle"}},
        }
    elif event_name == "UserPromptSubmit":
        notification = {
            "method": "turn/started",
            "params": {"threadId": session_id, "turn": {"id": turn_id}},
        }
    else:
        notification = {
            "method": "turn/completed",
            "params": {
                "threadId": session_id,
                "turn": {"id": turn_id, "status": "interrupted" if event_name == "Interrupt" else "completed"},
            },
        }
    from project_orrery_core.coordination_events import load_coordination_inbox

    for attempt in range(2):
        tips = load_coordination_inbox(project_root)["current_events"]
        worker = runtime.CodexCoordinationRuntime(selected["binding"], plane=selected["plane"])
        worker.prime(tips)
        result = worker.consume(notification, occurred_at=_timestamp())
        try:
            event_written = _append_result(project_root, result)
            focus_written = _apply_focus(project_root, result)
            return {
                "matched": True, "event_written": event_written, "focus_written": focus_written,
                "unchanged": bool(result.get("unchanged", False)), "model_calls": 0,
                "consumed_fields": ["hook_event_name", "session_id", "turn_id"],
            }
        except Exception:
            if attempt:
                raise
    raise RuntimeError("hook event CAS retry exhausted")


def run(project_root: Path, *, once: bool = False, command: str | Sequence[str] = "codex") -> int:
    runtime = _load_adapter_runtime(project_root)
    root = _runtime_root(project_root)
    health_path = root / "health.json"
    stop = threading.Event()
    signal.signal(signal.SIGINT, lambda *_args: stop.set())
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, lambda *_args: stop.set())
    del command  # Desktop-owned tasks use trusted Hooks; App Server remains an explicit test/owned-session surface.
    try:
        while not stop.is_set():
            bindings = discover_bindings(project_root, runtime)
            from project_orrery_core.coordination_events import load_coordination_inbox

            event_count = int(load_coordination_inbox(project_root)["event_count"])
            _atomic_json(health_path, {
                "schema_version": 1, "contract_type": "codex-coordination-bridge-health-v1",
                "status": "ready", "reason_code": "hook-ready" if bindings else "no-bindings",
                "binding_count": len(bindings), "event_count": event_count,
                "model_calls": 0, "updated_at": _timestamp(),
            })
            if once:
                return 0
            stop.wait(RESCAN_SECONDS)
    finally:
        event_count = 0
        try:
            from project_orrery_core.coordination_events import load_coordination_inbox
            event_count = int(load_coordination_inbox(project_root)["event_count"])
        except Exception:
            pass
        _atomic_json(health_path, {
            "schema_version": 1, "contract_type": "codex-coordination-bridge-health-v1",
            "status": "stopped", "reason_code": "owned-runtime-stopped",
            "binding_count": 0, "event_count": event_count, "model_calls": 0, "updated_at": _timestamp(),
        })
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage the Local-only Orrery Codex coordination bridge")
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--codex-command", default=os.environ.get("ORRERY_CODEX_COMMAND", "codex"))
    parser.add_argument("--register-binding", type=Path)
    parser.add_argument("--hook-event", action="store_true")
    parser.add_argument("--plane", choices=("execution", "product-decision"), default="execution")
    arguments = parser.parse_args(argv)
    root = arguments.project_root.resolve()
    _add_source_paths(root)
    runtime = _load_adapter_runtime(root)
    if arguments.hook_event:
        raw_bytes = sys.stdin.buffer.read(MAX_MESSAGE_BYTES + 1)
        if len(raw_bytes) > MAX_MESSAGE_BYTES:
            return 2
        try:
            raw = json.loads(raw_bytes.decode("utf-8"))
            if not isinstance(raw, dict):
                return 2
            handle_hook_event(root, raw)
        except Exception:
            return 2
        print("{}")
        return 0
    if arguments.register_binding is not None:
        print(json.dumps(register_binding(root, runtime, binding_path=arguments.register_binding, plane=arguments.plane)))
        return 0
    return run(root, once=arguments.once, command=arguments.codex_command)


if __name__ == "__main__":
    raise SystemExit(main())
