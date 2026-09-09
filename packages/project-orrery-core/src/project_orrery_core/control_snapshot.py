"""Deterministic, provider-neutral compact control snapshots from supplied facts."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from typing import Any

from .coordination_events import normalize_coordination_event
from .platform_session_binding import normalize_platform_session_binding


CONTROL_SNAPSHOT_VERSION = 1
DEFAULT_PAGE_SIZE = 8
MAX_PAGE_SIZE = 32
MAX_INPUT_ITEMS = 512
MAX_INPUT_BYTES = 512 * 1024
MAX_SOURCE_REFERENCES = 4
_OID = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
_SAFE_REF = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@/=-]{0,255}$")
_FORBIDDEN_KEYS = {
    "prompt", "response", "transcript", "source_body", "diff_body", "source_code",
    "command_output", "credentials", "credential", "private_path", "agent_message",
}
_SESSION_KEYS = {
    "workstream_id", "worktree_id", "head", "scope_revision", "lifecycle_phase",
    "runtime_condition", "evidence_freshness", "validation_status", "cleanup_eligibility",
    "highest_blocker", "captured_at",
}


class ControlSnapshotError(ValueError):
    """Raised when supplied snapshot facts are unsafe, stale, or malformed."""


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _timestamp(value: Any, label: str) -> dt.datetime:
    if not isinstance(value, str) or len(value) > 64:
        raise ControlSnapshotError(f"{label} must be a bounded ISO date-time")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ControlSnapshotError(f"{label} must be an ISO date-time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ControlSnapshotError(f"{label} must include a timezone")
    return parsed.astimezone(dt.timezone.utc)


def _reject_private(value: Any, path: str = "input") -> None:
    if isinstance(value, Mapping):
        for key, item in value.items():
            lowered = str(key).lower().replace("-", "_")
            if any(token in lowered for token in _FORBIDDEN_KEYS):
                raise ControlSnapshotError(f"{path} contains forbidden payload field {key}")
            _reject_private(item, f"{path}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _reject_private(item, f"{path}[{index}]")
    elif isinstance(value, str):
        lowered = value.lower()
        normalized = lowered.replace("-", "_")
        if any(token in normalized for token in _FORBIDDEN_KEYS):
            raise ControlSnapshotError(f"{path} contains forbidden payload content")
        if lowered.startswith(("sk-", "ghp_", "github_pat_", "bearer ", "bearer-", "file://")):
            raise ControlSnapshotError(f"{path} contains credentials or a private path")
        if "\\" in value or re.match(r"^[a-z]:[/\\]", value, re.I) or value.startswith(("/", "~/")):
            raise ControlSnapshotError(f"{path} contains a private path")


def _oid(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _OID.fullmatch(value):
        raise ControlSnapshotError(f"{label} must be an exact Git object ID")
    return value


def _source_references(value: Any) -> list[str]:
    if not isinstance(value, list) or not value or len(value) > MAX_SOURCE_REFERENCES:
        raise ControlSnapshotError("source_references must be a bounded list")
    references = sorted(set(value))
    if len(references) != len(value):
        raise ControlSnapshotError("source_references must be unique")
    for reference in references:
        if not isinstance(reference, str) or not _SAFE_REF.fullmatch(reference) or ".." in reference.split("/"):
            raise ControlSnapshotError("source_references contain an unsafe reference")
    return references


def _receipt_candidate(receipt: Any, workstream_id: str, authority: str) -> tuple[str, str]:
    if receipt is None:
        return "Unknown", "Unknown"
    if not isinstance(receipt, Mapping):
        raise ControlSnapshotError("receipt must be an object")
    contract = receipt.get("contract_type")
    if contract not in {"candidate-freeze-receipt-v1", "candidate-validation-receipt-v1"}:
        raise ControlSnapshotError("receipt contract_type is unsupported")
    if receipt.get("workstream_id") != workstream_id or receipt.get("task_description_sha") != authority:
        raise ControlSnapshotError("receipt identity does not match supplied current facts")
    candidate = _oid(receipt.get("candidate_sha"), "receipt.candidate_sha")
    validation = receipt.get("validation_status", "Unknown")
    if validation not in {"pending", "validated", "validation-failed"}:
        raise ControlSnapshotError("receipt validation_status is unsupported")
    return candidate, {"validated": "passed", "validation-failed": "failed"}.get(str(validation), str(validation))


def _next_event(lifecycle: str, validation: str, event: Mapping[str, Any] | None) -> str:
    if event is not None and isinstance(event.get("facts"), Mapping) and event["facts"].get("next_event"):
        return str(event["facts"]["next_event"])
    if validation == "failed":
        return "in-scope-correction"
    if validation == "passed":
        return "integration-request"
    return {
        "implementing": "candidate-freeze", "review-ready": "candidate-freeze",
        "candidate-frozen": "immutable-focused-validation", "validating": "validation-result",
        "closed": "none", "superseded": "none",
    }.get(lifecycle, "Unknown")


def _project_item(raw: Any, as_of: dt.datetime, maximum_age_seconds: int) -> dict[str, Any]:
    if not isinstance(raw, Mapping):
        raise ControlSnapshotError("each snapshot item must be an object")
    allowed = {"authority_revision", "binding", "session", "event", "freeze_receipt", "validation_receipt",
               "source_references"}
    if set(raw) - allowed:
        raise ControlSnapshotError(f"snapshot item contains unsupported field {sorted(set(raw) - allowed)[0]}")
    authority = _oid(raw.get("authority_revision"), "authority_revision")
    session = raw.get("session")
    if not isinstance(session, Mapping) or set(session) - _SESSION_KEYS:
        raise ControlSnapshotError("session must contain only bounded current control facts")
    workstream = session.get("workstream_id")
    worktree = session.get("worktree_id")
    if not isinstance(workstream, str) or not workstream or not isinstance(worktree, str) or not worktree:
        raise ControlSnapshotError("session identity is missing")
    binding_raw = raw.get("binding")
    binding = None
    if binding_raw is not None:
        try:
            binding = normalize_platform_session_binding(binding_raw)
        except (TypeError, ValueError) as exc:
            raise ControlSnapshotError(f"binding is invalid: {exc}") from exc
        if binding["workstream_id"] != workstream or binding["worktree_id"] != worktree:
            raise ControlSnapshotError("binding and session identities do not match")
    head = _oid(session.get("head"), "session.head")
    scope_revision = session.get("scope_revision")
    if not isinstance(scope_revision, int) or isinstance(scope_revision, bool) or scope_revision < 1:
        raise ControlSnapshotError("session.scope_revision must be a positive integer")
    freshness = session.get("evidence_freshness", "Unknown")
    if freshness not in {"current", "stale", "unknown", "Unknown"}:
        raise ControlSnapshotError("session.evidence_freshness is unsupported")
    observed = _timestamp(binding["observed_at"], "binding.observed_at") if binding else None
    binding_current = bool(
        observed is not None
        and dt.timedelta(0) <= as_of - observed <= dt.timedelta(seconds=maximum_age_seconds)
    )
    evidence_current = freshness == "current"
    event = raw.get("event")
    normalized_event = None
    if event is not None:
        try:
            normalized_event = normalize_coordination_event(event)
        except (TypeError, ValueError) as exc:
            raise ControlSnapshotError(f"event is invalid: {exc}") from exc
        if normalized_event["workstream_id"] != workstream or normalized_event["worktree_id"] != worktree:
            raise ControlSnapshotError("event identity does not match binding")
    freeze_candidate, freeze_validation = _receipt_candidate(raw.get("freeze_receipt"), workstream, authority)
    validation_candidate, validation_status = _receipt_candidate(raw.get("validation_receipt"), workstream, authority)
    if validation_candidate != "Unknown" and freeze_candidate != "Unknown" and validation_candidate != freeze_candidate:
        raise ControlSnapshotError("freeze and validation receipts name different Candidates")
    candidate = validation_candidate if validation_candidate != "Unknown" else freeze_candidate
    validation = validation_status if validation_status != "Unknown" else freeze_validation
    if validation == "Unknown" and evidence_current:
        validation = str(session.get("validation_status", "Unknown"))
    lifecycle = str(session.get("lifecycle_phase", "Unknown")) if evidence_current else "Unknown"
    runtime = str(session.get("runtime_condition", "Unknown")) if evidence_current else "Unknown"
    cleanup = str(session.get("cleanup_eligibility", "Unknown")) if evidence_current else "Unknown"
    platform = str(binding["observed_status"]) if binding_current and binding else "Unknown"
    projected_freshness = "current" if binding_current and evidence_current else "Unknown"
    if not evidence_current:
        validation = "Unknown"
    blocker = None
    if binding is None:
        blocker = "execution-channel-missing"
    elif normalized_event is not None and normalized_event["attention_required"]:
        blocker = normalized_event["event_type"]
    elif session.get("highest_blocker") and evidence_current:
        blocker = str(session["highest_blocker"])
    elif platform in {"failed", "archived", "unavailable"}:
        blocker = f"platform-{platform}"
    elif runtime in {"waiting-for-user", "blocked-by-conflict"}:
        blocker = runtime
    elif validation == "failed":
        blocker = validation
    attention = blocker is not None
    references = _source_references(raw.get("source_references", []))
    return {
        "i": [workstream, binding["opaque_session_id"] if binding else "Unknown", worktree],
        "r": [authority, head, candidate, scope_revision],
        "a": [platform, lifecycle, runtime, projected_freshness, validation, cleanup],
        "b": blocker, "q": attention,
        "n": _next_event(lifecycle, validation, normalized_event) if projected_freshness == "current" else "Unknown",
        "s": references,
        "_primary_active": bool(
            binding_current and binding and binding.get("is_primary") and binding["observed_status"] in {"active", "idle"}
        ),
    }


def build_control_snapshot(payload: Mapping[str, Any], *, limit: int = DEFAULT_PAGE_SIZE,
                           cursor: str | None = None) -> dict[str, Any]:
    """Build one compact page without files, network, models, task APIs, or mutation."""
    if not isinstance(payload, Mapping) or set(payload) != {"schema_version", "as_of", "items"}:
        raise ControlSnapshotError("snapshot input shape is invalid")
    if payload["schema_version"] != 1:
        raise ControlSnapshotError("snapshot input schema_version is unsupported")
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= MAX_PAGE_SIZE:
        raise ControlSnapshotError("limit is outside the bounded range")
    if len(_canonical(payload)) > MAX_INPUT_BYTES:
        raise ControlSnapshotError("snapshot input exceeds the byte limit")
    _reject_private(payload)
    items = payload["items"]
    if not isinstance(items, list) or len(items) > MAX_INPUT_ITEMS:
        raise ControlSnapshotError("snapshot items exceed the bounded count")
    as_of = _timestamp(payload["as_of"], "as_of")
    projected = [_project_item(item, as_of, 300) for item in items]
    identities = [tuple(item["i"]) for item in projected]
    if len(set(identities)) != len(identities):
        raise ControlSnapshotError("snapshot contains duplicate task identity")
    primary_counts: dict[str, int] = {}
    for item in projected:
        if item["_primary_active"]:
            primary_counts[item["i"][0]] = primary_counts.get(item["i"][0], 0) + 1
    for item in projected:
        if primary_counts.get(item["i"][0], 0) > 1:
            item["b"] = "platform-session-primary-ambiguous"
            item["q"] = True
        del item["_primary_active"]
    projected.sort(key=lambda item: (not item["q"], *item["i"]))
    generation = hashlib.sha256(_canonical({"as_of": payload["as_of"], "items": projected})).hexdigest()
    offset = 0
    if cursor is not None:
        match = re.fullmatch(r"([0-9a-f]{16}):([0-9]+)", cursor)
        if not match or match.group(1) != generation[:16]:
            raise ControlSnapshotError("cursor does not match this generation")
        offset = int(match.group(2))
        if offset < 0 or offset >= len(projected):
            raise ControlSnapshotError("cursor offset is outside this snapshot")
    page_items = projected[offset:offset + limit]
    next_offset = offset + len(page_items)
    attention_total = sum(bool(item["q"]) for item in projected)
    attention_returned = sum(bool(item["q"]) for item in page_items)
    return {
        "v": CONTROL_SNAPSHOT_VERSION, "type": "compact-control-snapshot",
        "g": generation,
        "current": "current" if projected and all(item["a"][3] == "current" for item in projected) else "Unknown",
        "count": {
            "total": len(projected), "returned": len(page_items), "remaining": len(projected) - next_offset,
            "attention": attention_total, "attention_returned": attention_returned,
            "attention_remaining": sum(bool(item["q"]) for item in projected[next_offset:]),
        },
        "page": {"offset": offset, "limit": limit,
                 "next": f"{generation[:16]}:{next_offset}" if next_offset < len(projected) else None},
        "items": page_items,
        "writes_performed": False, "network_performed": False, "model_calls_performed": False,
        "task_actions_performed": [],
    }


def collect_planning_snapshot(project_root, *, workstream_ids):
    """Collect real shared planning sources; the supplied-facts v1 API stays pure."""
    from .execution_planning import collect_execution_planning
    return collect_execution_planning(project_root, workstream_ids=workstream_ids)


__all__ = ["CONTROL_SNAPSHOT_VERSION", "ControlSnapshotError", "build_control_snapshot", "collect_planning_snapshot"]
