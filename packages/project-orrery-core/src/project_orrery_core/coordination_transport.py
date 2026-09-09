"""Pure reference-only dispatch notices and progressive inspection plans."""
from __future__ import annotations

import copy
import json
import re
from collections.abc import Mapping
from typing import Any


REFERENCE_NOTICE_VERSION = 1
INSPECTION_PLAN_VERSION = 1
MAX_INPUT_BYTES = 128 * 1024
MAX_AUTHORITY_PATHS = 32
MAX_BOUNDARIES = 24
MAX_REASON_LENGTH = 512
_OID = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
_TOKEN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@/+\-=]{0,255}$")
_BOUNDARY = re.compile(r"^[a-z0-9][a-z0-9-]{0,95}$")
_CAPABILITIES = {"summary", "final-receipt", "named-turn", "named-command", "full-history"}
_NOTICE_KEYS = {
    "schema_version", "notice_kind", "task", "revisions", "authority_paths",
    "execution", "return_route", "hard_boundary",
}
_FORBIDDEN_KEY_PARTS = {
    "prompt", "transcript", "response", "source_body", "diff_body", "source_code",
    "command_output", "credential", "requirements", "acceptance_checklist", "checklist",
}


class CoordinationTransportError(ValueError):
    """Raised when a transport or inspection request is unsafe or malformed."""


def preflight_reference_dispatch(project_root, *, workstream_id, previous_source_fingerprint,
                                expected_head, expected_scope_revision):
    """Check current native inputs before transport; does not send a notice."""
    from .execution_planning import preflight_execution
    return preflight_execution(project_root, workstream_id=workstream_id,
        previous_source_fingerprint=previous_source_fingerprint, expected_head=expected_head,
        expected_scope_revision=expected_scope_revision)


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _reject_private(value: Any, path: str = "input") -> None:
    if isinstance(value, Mapping):
        for key, item in value.items():
            normalized = str(key).lower().replace("-", "_")
            if any(part in normalized for part in _FORBIDDEN_KEY_PARTS):
                raise CoordinationTransportError(f"{path} contains forbidden field {key}")
            _reject_private(item, f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _reject_private(item, f"{path}[{index}]")
    elif isinstance(value, str):
        lowered = value.lower()
        if lowered.startswith(("sk-", "ghp_", "github_pat_", "bearer ", "file://")):
            raise CoordinationTransportError(f"{path} contains a credential or private path")
        if "\\" in value or re.match(r"^[a-z]:[/\\]", value, re.I) or value.startswith(("/", "~/")):
            raise CoordinationTransportError(f"{path} contains a private path")


def _exact_keys(value: Any, keys: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, Mapping) or set(value) != keys:
        raise CoordinationTransportError(f"{label} shape is invalid")
    return dict(value)


def _token(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _TOKEN.fullmatch(value):
        raise CoordinationTransportError(f"{label} must be a bounded opaque token")
    return value


def _revision(value: Any, label: str) -> str:
    revision = _exact_keys(value, {"sha", "state"}, label)
    sha = revision["sha"]
    if not isinstance(sha, str) or not _OID.fullmatch(sha):
        raise CoordinationTransportError(f"{label}.sha must be an exact Git object ID")
    if revision["state"] != "committed":
        raise CoordinationTransportError(f"{label} must be committed")
    return sha


def _authority_paths(value: Any) -> list[str]:
    if not isinstance(value, list) or not value or len(value) > MAX_AUTHORITY_PATHS:
        raise CoordinationTransportError("authority_paths must be a bounded non-empty list")
    paths: list[str] = []
    for path in value:
        if (
            not isinstance(path, str)
            or len(path) > 240
            or "\\" in path
            or path.startswith(("/", "~/"))
            or any(part in {"", ".", ".."} for part in path.split("/"))
        ):
            raise CoordinationTransportError("authority_paths must contain safe repository-relative paths")
        paths.append(path)
    if len(set(paths)) != len(paths):
        raise CoordinationTransportError("authority_paths must be unique")
    return sorted(paths)


def _safe_reason(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > MAX_REASON_LENGTH:
        raise CoordinationTransportError(f"{label} must be explicit and bounded")
    _reject_private(value, label)
    return value.strip()


def build_reference_notice(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Build a strict reference notice without calling a host task API."""
    if not isinstance(payload, Mapping) or set(payload) != _NOTICE_KEYS:
        raise CoordinationTransportError("reference notice input shape is invalid")
    if len(_canonical(payload)) > MAX_INPUT_BYTES:
        raise CoordinationTransportError("reference notice input exceeds the byte limit")
    _reject_private(payload)
    if payload["schema_version"] != REFERENCE_NOTICE_VERSION:
        raise CoordinationTransportError("reference notice schema_version is unsupported")
    if payload["notice_kind"] not in {"initial", "resume"}:
        raise CoordinationTransportError("notice_kind must be initial or resume")
    task = _exact_keys(payload["task"], {"task_code", "workstream_id"}, "task")
    task = {"task_code": _token(task["task_code"], "task.task_code"),
            "workstream_id": _token(task["workstream_id"], "task.workstream_id")}
    revisions = _exact_keys(payload["revisions"], {"code", "task_description"}, "revisions")
    revisions = {"code_sha": _revision(revisions["code"], "revisions.code"),
                 "task_description_sha": _revision(revisions["task_description"], "revisions.task_description")}
    execution = _exact_keys(
        payload["execution"], {"model", "reasoning_effort", "service_tier"}, "execution"
    )
    execution = {key: _token(value, f"execution.{key}") for key, value in execution.items()}
    route = _exact_keys(
        payload["return_route"], {"target", "visibility", "capabilities"}, "return_route"
    )
    if route["visibility"] != "local-only":
        raise CoordinationTransportError("return_route.visibility must be local-only")
    capabilities = route["capabilities"]
    if not isinstance(capabilities, list) or len(capabilities) > 8:
        raise CoordinationTransportError("return_route.capabilities must be bounded")
    capabilities = sorted({_token(item, "return_route.capabilities") for item in capabilities})
    if len(capabilities) != len(route["capabilities"]):
        raise CoordinationTransportError("return_route.capabilities must be unique")
    boundaries = payload["hard_boundary"]
    if not isinstance(boundaries, list) or not boundaries or len(boundaries) > MAX_BOUNDARIES:
        raise CoordinationTransportError("hard_boundary must be a bounded non-empty token list")
    if any(not isinstance(item, str) or not _BOUNDARY.fullmatch(item) for item in boundaries):
        raise CoordinationTransportError("hard_boundary accepts boundary tokens, not requirements text")
    if len(set(boundaries)) != len(boundaries):
        raise CoordinationTransportError("hard_boundary tokens must be unique")
    result = {
        "type": "reference-only-task-notice",
        "schema_version": REFERENCE_NOTICE_VERSION,
        "notice_kind": payload["notice_kind"],
        "task": task,
        "revisions": revisions,
        "authority_paths": _authority_paths(payload["authority_paths"]),
        "execution": execution,
        "return_route": {
            "target": _token(route["target"], "return_route.target"),
            "visibility": "local-only",
            "capabilities": capabilities,
        },
        "hard_boundary": sorted(boundaries),
        "dispatch": {
            "monitor": False,
            "terminal_outcomes": ["accepted", "immediate-blocker"],
        },
        "host_task_api_calls_performed": False,
        "writes_performed": False,
        "network_performed": False,
        "model_calls_performed": False,
        "task_actions_performed": [],
    }
    return result


def build_progressive_inspection_plan(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Plan bounded evidence expansion without reading or acting on a task."""
    allowed = {
        "schema_version", "available_capabilities", "level", "diagnostic_reason",
        "target", "last_resort", "bounds",
    }
    if not isinstance(payload, Mapping) or set(payload) - allowed:
        raise CoordinationTransportError("inspection plan input shape is invalid")
    if set(payload) < {"schema_version", "available_capabilities"}:
        raise CoordinationTransportError("inspection plan requires schema_version and available_capabilities")
    if len(_canonical(payload)) > MAX_INPUT_BYTES:
        raise CoordinationTransportError("inspection plan input exceeds the byte limit")
    _reject_private(payload)
    if payload["schema_version"] != INSPECTION_PLAN_VERSION:
        raise CoordinationTransportError("inspection plan schema_version is unsupported")
    available = payload["available_capabilities"]
    if not isinstance(available, list) or len(available) > len(_CAPABILITIES):
        raise CoordinationTransportError("available_capabilities must be bounded")
    available_set = set(available)
    if len(available_set) != len(available) or not available_set <= _CAPABILITIES:
        raise CoordinationTransportError("available_capabilities contain duplicate or unsupported values")
    requested = payload.get("level")
    if requested is not None and requested not in _CAPABILITIES - {"summary", "final-receipt"}:
        raise CoordinationTransportError("level must name one progressive expansion")
    steps = [
        {"level": "summary", "capability": "available" if "summary" in available_set else "Unknown",
         "include_outputs": False},
        {"level": "final-receipt", "capability": "available" if "final-receipt" in available_set else "Unknown",
         "include_outputs": False},
    ]
    if requested is not None:
        reason = _safe_reason(payload.get("diagnostic_reason"), "diagnostic_reason")
        target_keys = {
            "named-turn": {"turn_ref"}, "named-command": {"command_ref"}, "full-history": {"history_ref"},
        }[str(requested)]
        target = _exact_keys(payload.get("target"), target_keys, "target")
        target = {key: _token(value, f"target.{key}") for key, value in target.items()}
        step: dict[str, Any] = {
            "level": requested,
            "capability": "available" if requested in available_set else "Unknown",
            "diagnostic_reason": reason,
            "target": target,
            "include_outputs": requested == "named-command",
        }
        if requested == "full-history":
            if payload.get("last_resort") is not True:
                raise CoordinationTransportError("full-history requires explicit last_resort=true")
            bounds = _exact_keys(payload.get("bounds"), {"max_turns", "max_items", "max_bytes"}, "bounds")
            limits = {"max_turns": 20, "max_items": 100, "max_bytes": 65536}
            for key, maximum in limits.items():
                value = bounds[key]
                if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= maximum:
                    raise CoordinationTransportError(f"bounds.{key} exceeds the last-resort limit")
            step["last_resort"] = True
            step["audit_reason"] = reason
            step["bounds"] = bounds
            step["include_outputs"] = False
        elif "last_resort" in payload or "bounds" in payload:
            raise CoordinationTransportError("last_resort and bounds are valid only for full-history")
        steps.append(step)
    elif set(payload) - {"schema_version", "available_capabilities"}:
        raise CoordinationTransportError("default inspection accepts no expansion fields")
    return {
        "type": "progressive-inspection-plan",
        "schema_version": INSPECTION_PLAN_VERSION,
        "steps": copy.deepcopy(steps),
        "default_levels": ["summary", "final-receipt"],
        "reads_performed": False,
        "writes_performed": False,
        "network_performed": False,
        "model_calls_performed": False,
        "task_actions_performed": [],
    }
