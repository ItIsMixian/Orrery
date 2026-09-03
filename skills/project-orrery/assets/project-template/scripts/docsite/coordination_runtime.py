"""Bounded Codex App Server notification translator for Orrery coordination.

This module never invokes a Codex task API.  It selects stable notification
fields and emits provider-neutral Core events or focus-lease actions for a
caller-owned Local-only store.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from typing import Any

from project_orrery_core.coordination_events import (
    CoordinationEventError,
    build_coordination_event,
    coordination_event_sha256,
    normalize_coordination_event,
)
from project_orrery_core.platform_session_binding import normalize_platform_session_binding


SUPPORTED_NOTIFICATION_METHODS = (
    "thread/status/changed", "turn/started", "turn/completed", "orrery/lifecycle/receipt",
)
OPT_OUT_NOTIFICATION_METHODS = (
    "item/agentMessage/delta", "turn/diff/updated", "item/commandExecution/outputDelta",
    "item/fileChange/outputDelta", "item/mcpToolCall/progress", "rawResponseItem/completed",
)
_LIFECYCLE_TYPES = {
    "candidate-frozen", "validation-passed", "validation-failed", "workstream-blocked",
    "integration-requested", "integrated", "completed", "safety-critical",
}
_SENSITIVE_KEYS = {
    "prompt", "response", "transcript", "history", "items", "agentmessage", "agent_message",
    "diff", "patch", "source", "sourcebody", "source_body", "credential", "token", "authorization",
}


class CodexCoordinationRuntimeError(ValueError):
    """Raised when a notification crosses the bounded Adapter contract."""


def initialization_request(*, request_id: int = 0, version: str = "0.1.1") -> dict[str, Any]:
    """Return stable initialization with unnecessary payload streams disabled."""
    return {
        "jsonrpc": "2.0", "id": request_id, "method": "initialize",
        "params": {
            "clientInfo": {"name": "project-orrery-codex", "title": "Orrery Coordination", "version": version},
            "capabilities": {
                "experimentalApi": False,
                "optOutNotificationMethods": list(OPT_OUT_NOTIFICATION_METHODS),
            },
        },
    }


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _binding_ref(binding: Mapping[str, Any]) -> str:
    return hashlib.sha256(_canonical(normalize_platform_session_binding(binding))).hexdigest()


def _safe_digest(value: str, prefix: str) -> str:
    return f"{prefix}-{hashlib.sha256(value.encode('utf-8')).hexdigest()[:24]}"


def _reject_sensitive_shape(value: Any, path: str = "notification") -> None:
    if isinstance(value, Mapping):
        for key, item in value.items():
            compact = str(key).replace("-", "").lower()
            if compact in _SENSITIVE_KEYS:
                raise CodexCoordinationRuntimeError(f"{path} contains forbidden payload field {key}")
            _reject_sensitive_shape(item, f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _reject_sensitive_shape(item, f"{path}[{index}]")
    elif isinstance(value, str):
        lowered = value.lower()
        if lowered.startswith(("sk-", "ghp_", "github_pat_", "bearer-", "file://")):
            raise CodexCoordinationRuntimeError(f"{path} contains forbidden private content")
        if "\\" in value or (len(value) > 2 and value[1:3] in {":/", ":\\"}):
            raise CodexCoordinationRuntimeError(f"{path} contains a private path")


def _status_name(params: Mapping[str, Any]) -> str:
    status = params.get("status")
    if isinstance(status, Mapping):
        status = status.get("type")
    if not isinstance(status, str):
        raise CodexCoordinationRuntimeError("status notification lacks a bounded status value")
    return status.replace("_", "-").lower()


def _thread_id(params: Mapping[str, Any]) -> str:
    value = params.get("threadId", params.get("thread_id"))
    if not isinstance(value, str) or not value:
        raise CodexCoordinationRuntimeError("notification lacks thread identity")
    return value


def _turn_id(params: Mapping[str, Any]) -> str:
    turn = params.get("turn")
    value = turn.get("id") if isinstance(turn, Mapping) else params.get("turnId", params.get("turn_id"))
    if not isinstance(value, str) or not value:
        raise CodexCoordinationRuntimeError("turn notification lacks turn identity")
    return value


def _turn_status(params: Mapping[str, Any]) -> str:
    turn = params.get("turn")
    value = turn.get("status") if isinstance(turn, Mapping) else params.get("status")
    return str(value or "completed").replace("_", "-").lower()


class CodexCoordinationRuntime:
    """In-memory transition deduplicator around the provider-neutral Core envelope."""

    def __init__(self, binding: Mapping[str, Any], *, plane: str = "execution") -> None:
        self.binding = normalize_platform_session_binding(binding)
        if self.binding["adapter"] != "codex":
            raise CodexCoordinationRuntimeError("Codex runtime requires a codex binding")
        if plane not in {"execution", "product-decision"}:
            raise CodexCoordinationRuntimeError("plane is unsupported")
        self.plane = plane
        self._events: dict[str, dict[str, Any]] = {}

    def prime(self, events: Sequence[Mapping[str, Any]]) -> None:
        """Prime current chain tips after reconnect without loading turn/item history."""
        for raw in events:
            event = normalize_coordination_event(raw)
            if event["binding_ref"] != _binding_ref(self.binding):
                continue
            current = self._events.get(str(event["event_key"]))
            if current is None or int(event["revision"]) > int(current["revision"]):
                self._events[str(event["event_key"])] = event

    def consume(self, notification: Mapping[str, Any], *, occurred_at: str) -> dict[str, Any]:
        if not isinstance(notification, Mapping):
            raise CodexCoordinationRuntimeError("notification must be an object")
        method = notification.get("method")
        if not isinstance(method, str):
            raise CodexCoordinationRuntimeError("notification method is required")
        if method not in SUPPORTED_NOTIFICATION_METHODS:
            return {"supported": False, "event": None, "focus_action": None,
                    "writes_performed": False, "network_performed": False,
                    "model_calls_performed": False, "task_actions_performed": []}
        params = notification.get("params", {})
        if not isinstance(params, Mapping):
            raise CodexCoordinationRuntimeError("notification params must be an object")
        _reject_sensitive_shape(params)
        if method != "orrery/lifecycle/receipt":
            thread_id = _thread_id(params)
            if thread_id != self.binding["opaque_session_id"]:
                raise CodexCoordinationRuntimeError("notification thread does not match the Local-only binding")
        if method in {"turn/started", "turn/completed"} and self.plane == "product-decision":
            turn_id = _turn_id(params)
            lease_id = _safe_digest(str(self.binding["opaque_session_id"]), "focus")
            turn_ref = _safe_digest(turn_id, "turn")
            return {"supported": True, "event": None,
                    "focus_action": {"action": "acquire" if method == "turn/started" else "release",
                                     "lease_id": lease_id, "turn_ref": turn_ref, "occurred_at": occurred_at},
                    "writes_performed": False, "network_performed": False,
                    "model_calls_performed": False, "task_actions_performed": []}

        event_type: str
        facts: dict[str, Any]
        escalation = "none"
        source_references: list[str]
        if method == "thread/status/changed":
            status = _status_name(params)
            mapped = {
                "active": ("platform-resumed", "active"), "running": ("platform-resumed", "active"),
                "idle": ("platform-idle", "idle"), "not-loaded": ("platform-idle", "idle"),
                "failed": ("platform-failed", "failed"), "system-error": ("platform-failed", "failed"),
                "archived": ("platform-archived", "archived"),
            }.get(status)
            if mapped is None:
                raise CodexCoordinationRuntimeError("thread status is unsupported")
            event_type, platform_status = mapped
            facts = {"platform_status": platform_status}
            source_references = ["app-server:thread-status-changed"]
            key = f"platform-status:{self.binding['workstream_id']}"
        elif method in {"turn/started", "turn/completed"}:
            _turn_id(params)  # Identity is checked but never enters the event.
            status = "started" if method == "turn/started" else _turn_status(params)
            if method == "turn/started":
                event_type, platform_status = "platform-started", "active"
            elif status in {"failed", "interrupted", "cancelled", "canceled"}:
                event_type, platform_status = "platform-failed", "failed"
            else:
                event_type, platform_status = "platform-idle", "idle"
            facts = {"platform_status": platform_status}
            source_references = [
                "app-server:turn-started" if method == "turn/started" else "app-server:turn-completed"
            ]
            key = f"platform-turn:{self.binding['workstream_id']}"
        else:
            event_type = str(params.get("event_type", ""))
            if event_type not in _LIFECYCLE_TYPES:
                raise CodexCoordinationRuntimeError("lifecycle receipt event_type is unsupported")
            raw_facts = params.get("facts", {})
            raw_sources = params.get("source_references", [])
            escalation = str(params.get("escalation_reason", "none"))
            if not isinstance(raw_facts, Mapping) or not isinstance(raw_sources, list) or not raw_sources:
                raise CodexCoordinationRuntimeError("lifecycle receipt is incomplete")
            facts = dict(raw_facts)
            source_references = [str(item) for item in raw_sources]
            key = f"lifecycle:{self.binding['workstream_id']}"

        previous = self._events.get(key)
        next_revision = int(previous["revision"]) + 1 if previous else 1
        previous_hash = coordination_event_sha256(previous) if previous else None
        event = build_coordination_event(
            event_key=key, revision=next_revision, previous_event_sha256=previous_hash,
            workstream_id=str(self.binding["workstream_id"]), worktree_id=str(self.binding["worktree_id"]),
            binding_ref=_binding_ref(self.binding), event_type=event_type, occurred_at=occurred_at,
            source_references=source_references, facts=facts, escalation_reason=escalation,
        )
        if previous is not None:
            stable_fields = ("event_type", "delivery_class", "attention_required", "escalation_reason",
                             "source_references", "facts", "route")
            if all(previous[field] == event[field] for field in stable_fields):
                return {"supported": True, "event": None, "focus_action": None, "unchanged": True,
                        "writes_performed": False, "network_performed": False,
                        "model_calls_performed": False, "task_actions_performed": []}
        self._events[key] = event
        return {"supported": True, "event": event, "focus_action": None, "unchanged": False,
                "writes_performed": False, "network_performed": False,
                "model_calls_performed": False, "task_actions_performed": []}


def replay_fixture(binding: Mapping[str, Any], notifications: Sequence[Mapping[str, Any]], *,
                   plane: str = "execution") -> dict[str, Any]:
    """Replay bounded fixtures only; no App Server connection or task action occurs."""
    runtime = CodexCoordinationRuntime(binding, plane=plane)
    results = []
    for item in notifications:
        notification = item.get("notification") if isinstance(item, Mapping) else None
        occurred_at = item.get("occurred_at") if isinstance(item, Mapping) else None
        if not isinstance(notification, Mapping) or not isinstance(occurred_at, str):
            raise CodexCoordinationRuntimeError("fixture entry is malformed")
        results.append(runtime.consume(notification, occurred_at=occurred_at))
    return {"results": results, "writes_performed": False, "network_performed": False,
            "model_calls_performed": False, "task_actions_performed": []}


__all__ = [
    "CodexCoordinationRuntime", "CodexCoordinationRuntimeError", "OPT_OUT_NOTIFICATION_METHODS",
    "SUPPORTED_NOTIFICATION_METHODS", "initialization_request", "replay_fixture",
]
