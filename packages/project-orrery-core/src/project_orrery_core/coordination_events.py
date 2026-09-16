"""Provider-neutral, Local-only event inbox and focus-safe delivery semantics."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import stat
import subprocess
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from .schema import COORDINATION_EVENT_SCHEMA
from .subprocess_policy import no_window_options


COORDINATION_EVENT_SCHEMA_VERSION = 1
MAX_EVENT_BYTES = 64 * 1024
MAX_EVENTS = 4096
MAX_DELIVERY_ACKS = 4096
_HASH = re.compile(r"^[0-9a-f]{64}$")
_EVENT_ID = re.compile(r"^coord-event-[0-9a-f]{24}$")
_SAFE_KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@-]{0,255}$")
_EVENT_FILE = re.compile(r"^([0-9]{8})-(coord-event-[0-9a-f]{24})\.json$")
_DELIVERY_BY_EVENT = {
    "platform-started": "informational",
    "platform-resumed": "informational",
    "platform-idle": "informational",
    "platform-failed": "attention",
    "platform-archived": "attention",
    "candidate-frozen": "milestone",
    "validation-passed": "milestone",
    "validation-failed": "attention",
    "workstream-blocked": "attention",
    "integration-requested": "milestone",
    "integrated": "milestone",
    "completed": "milestone",
    "safety-critical": "critical",
}
_FORBIDDEN_PAYLOAD_WORDS = (
    "prompt", "response", "transcript", "agent-message", "agent_message",
    "turn-diff", "turn_diff", "source-body", "source_body", "diff-body", "diff_body",
    "credential", "authorization: bearer", "api-key", "api_key", "secret-key",
)


class CoordinationEventError(ValueError):
    """Raised when a coordination event or Local-only state must fail closed."""


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _timestamp(value: str | None, label: str = "occurred_at") -> str:
    candidate = value or dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    if not isinstance(candidate, str) or len(candidate) > 64:
        raise CoordinationEventError(f"{label} must be bounded")
    try:
        parsed = dt.datetime.fromisoformat(candidate.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CoordinationEventError(f"{label} must be an ISO date-time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise CoordinationEventError(f"{label} must include a timezone")
    return parsed.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _schema_type_matches(value: Any, expected: str) -> bool:
    return {
        "object": isinstance(value, Mapping), "array": isinstance(value, list),
        "string": isinstance(value, str), "boolean": isinstance(value, bool),
        "integer": isinstance(value, int) and not isinstance(value, bool), "null": value is None,
    }.get(expected, False)


def _validate_schema_value(value: Any, schema: Mapping[str, Any], path: str) -> None:
    if "oneOf" in schema:
        matches = 0
        for choice in schema["oneOf"]:
            try:
                _validate_schema_value(value, choice, path)
            except CoordinationEventError:
                continue
            matches += 1
        if matches != 1:
            raise CoordinationEventError(f"{path} does not match exactly one allowed shape")
        return
    if "const" in schema and (value != schema["const"] or type(value) is not type(schema["const"])):
        raise CoordinationEventError(f"{path} must equal {schema['const']!r}")
    if isinstance(schema.get("enum"), list) and value not in schema["enum"]:
        raise CoordinationEventError(f"{path} is not an allowed value")
    expected = schema.get("type")
    if isinstance(expected, str) and not _schema_type_matches(value, expected):
        raise CoordinationEventError(f"{path} must be {expected}")
    if isinstance(value, Mapping):
        properties = schema.get("properties", {})
        for name in schema.get("required", []):
            if name not in value:
                raise CoordinationEventError(f"{path} is missing required field {name}")
        if schema.get("additionalProperties") is False:
            unknown = sorted(set(value) - set(properties))
            if unknown:
                raise CoordinationEventError(f"{path} contains forbidden field {unknown[0]}")
        for name, item in value.items():
            child = properties.get(name)
            if isinstance(child, Mapping):
                _validate_schema_value(item, child, f"{path}.{name}")
    if isinstance(value, list):
        if isinstance(schema.get("minItems"), int) and len(value) < schema["minItems"]:
            raise CoordinationEventError(f"{path} has too few items")
        if isinstance(schema.get("maxItems"), int) and len(value) > schema["maxItems"]:
            raise CoordinationEventError(f"{path} has too many items")
        if schema.get("uniqueItems") and len({_canonical(item) for item in value}) != len(value):
            raise CoordinationEventError(f"{path} must contain unique items")
        child = schema.get("items")
        if isinstance(child, Mapping):
            for index, item in enumerate(value):
                _validate_schema_value(item, child, f"{path}[{index}]")
    if isinstance(value, str):
        if isinstance(schema.get("pattern"), str) and re.fullmatch(schema["pattern"], value) is None:
            raise CoordinationEventError(f"{path} does not match the required pattern")
        if schema.get("format") == "date-time":
            _timestamp(value, path)


def _reject_sensitive_text(value: str, label: str, *, allow_relative_path: bool = False) -> None:
    lowered = value.lower()
    if any(word in lowered for word in _FORBIDDEN_PAYLOAD_WORDS):
        raise CoordinationEventError(f"{label} contains forbidden private content")
    if lowered.startswith(("sk-", "ghp_", "github_pat_", "bearer-", "file://")):
        raise CoordinationEventError(f"{label} contains a secret or private path")
    if "\\" in value or re.match(r"^[a-z]:", value, re.I) or value.startswith(("/", "~")):
        raise CoordinationEventError(f"{label} contains a private path")
    if allow_relative_path and ".." in value.split("/"):
        raise CoordinationEventError(f"{label} escapes the project-relative namespace")


def validate_coordination_event(value: Mapping[str, Any]) -> None:
    """Validate the strict v1 schema plus routing, delivery, and privacy invariants."""
    if not isinstance(value, Mapping):
        raise CoordinationEventError("coordination event must be an object")
    _validate_schema_value(value, COORDINATION_EVENT_SCHEMA, "event")
    event_type = str(value["event_type"])
    delivery = str(value["delivery_class"])
    if _DELIVERY_BY_EVENT[event_type] != delivery:
        raise CoordinationEventError("delivery_class does not match event_type")
    attention = delivery in {"attention", "critical"}
    if value["attention_required"] is not attention:
        raise CoordinationEventError("attention_required does not match delivery_class")
    route = value["route"]
    escalates = value["escalation_reason"] != "none"
    if route["product_escalation"] is not escalates:
        raise CoordinationEventError("product_escalation does not match escalation_reason")
    if escalates and delivery not in {"attention", "critical"}:
        raise CoordinationEventError("Product escalation requires an attention or critical event")
    if event_type == "safety-critical" and value["escalation_reason"] != "safety-boundary":
        raise CoordinationEventError("safety-critical requires safety-boundary escalation")
    if event_type != "safety-critical" and delivery == "critical":
        raise CoordinationEventError("only safety-critical may use critical delivery")
    for field in ("event_key", "workstream_id", "worktree_id"):
        _reject_sensitive_text(str(value[field]), f"event.{field}")
    for index, reference in enumerate(value["source_references"]):
        _reject_sensitive_text(str(reference), f"event.source_references[{index}]", allow_relative_path=True)
    encoded = _canonical(value)
    if len(encoded) > MAX_EVENT_BYTES:
        raise CoordinationEventError("coordination event exceeds size limit")


def normalize_coordination_event(value: Mapping[str, Any]) -> dict[str, Any]:
    """Return deterministic schema order without mutating the input."""
    validate_coordination_event(value)
    normalized = dict(value)
    normalized["occurred_at"] = _timestamp(str(value["occurred_at"]))
    normalized["source_references"] = sorted(set(str(item) for item in value["source_references"]))
    facts = value["facts"]
    normalized["facts"] = {
        name: facts[name]
        for name in COORDINATION_EVENT_SCHEMA["properties"]["facts"]["properties"]
        if name in facts
    }
    normalized["route"] = {
        name: value["route"][name]
        for name in COORDINATION_EVENT_SCHEMA["properties"]["route"]["required"]
    }
    return {name: normalized[name] for name in COORDINATION_EVENT_SCHEMA["required"]}


def coordination_event_sha256(value: Mapping[str, Any]) -> str:
    return hashlib.sha256(_canonical(normalize_coordination_event(value))).hexdigest()


def build_coordination_event(
    *, event_key: str, revision: int, previous_event_sha256: str | None,
    workstream_id: str, worktree_id: str, binding_ref: str, event_type: str,
    occurred_at: str, source_references: Sequence[str], facts: Mapping[str, Any] | None = None,
    escalation_reason: str = "none",
) -> dict[str, Any]:
    """Build one deterministic Execution-first event revision."""
    if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
        raise CoordinationEventError("revision must be a positive integer")
    if (revision == 1) != (previous_event_sha256 is None):
        raise CoordinationEventError("previous_event_sha256 does not match revision")
    if previous_event_sha256 is not None and not _HASH.fullmatch(previous_event_sha256):
        raise CoordinationEventError("previous_event_sha256 is invalid")
    if event_type not in _DELIVERY_BY_EVENT:
        raise CoordinationEventError("event_type is unsupported")
    timestamp = _timestamp(occurred_at)
    delivery = _DELIVERY_BY_EVENT[event_type]
    seed = [event_key, revision, previous_event_sha256, workstream_id, worktree_id, binding_ref,
            event_type, timestamp, sorted(set(source_references)), dict(facts or {}), escalation_reason]
    event_id = f"coord-event-{hashlib.sha256(_canonical(seed)).hexdigest()[:24]}"
    value = {
        "schema_version": 1, "contract_type": "coordination-event", "event_id": event_id,
        "event_key": event_key, "revision": revision, "previous_event_sha256": previous_event_sha256,
        "workstream_id": workstream_id, "worktree_id": worktree_id, "binding_ref": binding_ref,
        "event_type": event_type, "delivery_class": delivery,
        "attention_required": delivery in {"attention", "critical"},
        "escalation_reason": escalation_reason, "occurred_at": timestamp,
        "source_references": list(source_references), "facts": dict(facts or {}),
        "route": {"first_target": "execution-coordination", "product_escalation": escalation_reason != "none",
                  "model_call_required": False, "turn_steer_allowed": False},
        "visibility": "git-private-local-only",
    }
    return normalize_coordination_event(value)


def coordination_storage_root(project_root: Path) -> Path:
    root = Path(project_root).resolve()
    completed = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--git-common-dir"], stdin=subprocess.DEVNULL,
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"}, **no_window_options(),
    )
    if completed.returncode:
        raise CoordinationEventError("coordination storage requires a local Git repository")
    common = Path(completed.stdout.strip())
    if not common.is_absolute():
        common = root / common
    return Path(os.path.realpath(common)) / "orrery" / "coordination-events-v1"


def _unsafe(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        return bool(getattr(path.lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))
    except OSError:
        return True


def _key_directory(event_key: str) -> str:
    return hashlib.sha256(event_key.encode("utf-8")).hexdigest()


def _read_histories(root: Path) -> dict[str, list[dict[str, Any]]]:
    if not root.exists():
        return {}
    if _unsafe(root) or not root.is_dir():
        raise CoordinationEventError("coordination storage root is unsafe")
    files = sorted((root / "events").rglob("*.json")) if (root / "events").exists() else []
    if len(files) > MAX_EVENTS:
        raise CoordinationEventError("coordination event count exceeds limit")
    histories: dict[str, list[dict[str, Any]]] = {}
    seen_ids: set[str] = set()
    for path in files:
        match = _EVENT_FILE.fullmatch(path.name)
        if not match or _unsafe(path) or not path.is_file() or path.stat().st_size > MAX_EVENT_BYTES:
            raise CoordinationEventError("coordination storage contains an invalid entry")
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise CoordinationEventError("cannot read coordination event") from exc
        validate_coordination_event(value)
        event = normalize_coordination_event(value)
        if path.parent.name != _key_directory(str(event["event_key"])):
            raise CoordinationEventError("coordination event path does not match event_key")
        if int(match.group(1)) != event["revision"] or match.group(2) != event["event_id"]:
            raise CoordinationEventError("coordination event filename does not match its envelope")
        if event["event_id"] in seen_ids:
            raise CoordinationEventError("duplicate coordination event_id")
        seen_ids.add(str(event["event_id"]))
        histories.setdefault(str(event["event_key"]), []).append(event)
    for key, events in histories.items():
        events.sort(key=lambda item: int(item["revision"]))
        previous = None
        identity = None
        for revision, event in enumerate(events, 1):
            if event["revision"] != revision or event["previous_event_sha256"] != previous:
                raise CoordinationEventError("coordination event chain is invalid")
            current_identity = (event["workstream_id"], event["worktree_id"], event["binding_ref"])
            if identity is not None and identity != current_identity:
                raise CoordinationEventError("coordination event chain changed binding identity")
            identity = current_identity
            previous = coordination_event_sha256(event)
        if events and key != events[-1]["event_key"]:
            raise CoordinationEventError("coordination event key is invalid")
    return histories


def load_coordination_inbox(project_root: Path) -> dict[str, Any]:
    """Inspect all bounded append-only chains without creating storage."""
    histories = _read_histories(coordination_storage_root(Path(project_root)))
    return {
        "schema_version": 1, "contract_type": "coordination-inbox-inspection",
        "histories": [{"event_key": key, "events": events} for key, events in sorted(histories.items())],
        "current_events": [events[-1] for _, events in sorted(histories.items()) if events],
        "event_count": sum(len(events) for events in histories.values()), "chain_count": len(histories),
        "storage": "git-common-private-append-only", "writes_performed": False,
        "network_performed": False, "model_calls_performed": False,
    }


def append_coordination_event(
    project_root: Path, event: Mapping[str, Any], *, expected_revision: int, apply: bool = True,
) -> dict[str, Any]:
    """Append with per-chain CAS; exact logical replays are idempotent."""
    value = normalize_coordination_event(event)
    root = coordination_storage_root(Path(project_root))
    histories = _read_histories(root)
    current = histories.get(str(value["event_key"]), [])
    target_revision = int(value["revision"])
    if target_revision <= len(current):
        existing = current[target_revision - 1]
        if coordination_event_sha256(existing) == coordination_event_sha256(value):
            return {"event": existing, "event_sha256": coordination_event_sha256(existing),
                    "deduplicated": True, "delivery_created": False, "writes_performed": False,
                    "network_performed": False, "model_calls_performed": False}
        raise CoordinationEventError("coordination revision already contains a different event")
    if len(current) != expected_revision or target_revision != expected_revision + 1:
        raise CoordinationEventError("coordination CAS revision mismatch")
    expected_previous = coordination_event_sha256(current[-1]) if current else None
    if value["previous_event_sha256"] != expected_previous:
        raise CoordinationEventError("coordination CAS prior-event hash mismatch")
    if current and (value["workstream_id"], value["worktree_id"], value["binding_ref"]) != (
        current[-1]["workstream_id"], current[-1]["worktree_id"], current[-1]["binding_ref"]
    ):
        raise CoordinationEventError("coordination chain is bound to another identity")
    if not apply:
        return {"event": value, "event_sha256": coordination_event_sha256(value), "deduplicated": False,
                "delivery_created": True, "writes_performed": False, "network_performed": False,
                "model_calls_performed": False}
    event_root = root / "events"
    target = event_root / _key_directory(str(value["event_key"]))
    lock_root = root / ".locks"
    for directory in (root.parent, root, event_root, lock_root, target):
        if directory.exists() and (_unsafe(directory) or not directory.is_dir()):
            raise CoordinationEventError("coordination write target is unsafe")
        directory.mkdir(parents=True, exist_ok=True)
    lock_path = lock_root / f"{_key_directory(str(value['event_key']))}.lock"
    try:
        lock_fd = os.open(lock_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    except OSError as exc:
        raise CoordinationEventError("coordination chain is locked by another writer") from exc
    destination = target / f"{target_revision:08d}-{value['event_id']}.json"
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    try:
        latest = _read_histories(root).get(str(value["event_key"]), [])
        if len(latest) != expected_revision:
            raise CoordinationEventError("coordination CAS revision changed before append")
        fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
        try:
            os.write(fd, payload)
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError as exc:
        raise CoordinationEventError(f"cannot append coordination event: {exc}") from exc
    finally:
        os.close(lock_fd)
        try:
            lock_path.unlink()
        except OSError:
            pass
    return {"event": value, "event_sha256": coordination_event_sha256(value), "deduplicated": False,
            "delivery_created": True, "storage_ref": f"git-private:coordination-event:{value['event_id']}",
            "writes_performed": True, "network_performed": False, "model_calls_performed": False}


def _delivery_state_path(root: Path) -> Path:
    return root / "delivery-state.json"


def _read_delivery_state(root: Path) -> dict[str, Any]:
    path = _delivery_state_path(root)
    if not path.exists():
        return {"schema_version": 1, "revision": 0, "focus_lease": None, "acknowledged_event_ids": []}
    if _unsafe(path) or not path.is_file() or path.stat().st_size > MAX_EVENT_BYTES:
        raise CoordinationEventError("delivery state is unsafe or oversized")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CoordinationEventError("cannot read delivery state") from exc
    if set(value) != {"schema_version", "revision", "focus_lease", "acknowledged_event_ids"}:
        raise CoordinationEventError("delivery state shape is invalid")
    if value["schema_version"] != 1 or not isinstance(value["revision"], int) or value["revision"] < 0:
        raise CoordinationEventError("delivery state revision is invalid")
    if not isinstance(value["acknowledged_event_ids"], list) or len(value["acknowledged_event_ids"]) > MAX_DELIVERY_ACKS:
        raise CoordinationEventError("delivery acknowledgements are invalid")
    if any(not isinstance(item, str) or not _EVENT_ID.fullmatch(item) for item in value["acknowledged_event_ids"]):
        raise CoordinationEventError("delivery acknowledgement ID is invalid")
    lease = value["focus_lease"]
    if lease is not None:
        if not isinstance(lease, Mapping) or set(lease) != {"lease_id", "turn_ref", "acquired_at"}:
            raise CoordinationEventError("focus lease shape is invalid")
        for field in ("lease_id", "turn_ref"):
            if not isinstance(lease[field], str) or not _SAFE_KEY.fullmatch(lease[field]):
                raise CoordinationEventError(f"focus lease {field} is invalid")
            _reject_sensitive_text(lease[field], f"focus lease {field}")
        _timestamp(lease["acquired_at"], "focus lease acquired_at")
    return value


def inspect_focus_lease(project_root: Path) -> dict[str, Any]:
    state = _read_delivery_state(coordination_storage_root(Path(project_root)))
    return {**state, "contract_type": "coordination-delivery-state", "active": state["focus_lease"] is not None,
            "writes_performed": False, "network_performed": False, "model_calls_performed": False}


def _write_delivery_state(root: Path, state: Mapping[str, Any], expected_revision: int) -> None:
    root.mkdir(parents=True, exist_ok=True)
    lock = root / ".delivery-state.lock"
    try:
        lock_fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    except OSError as exc:
        raise CoordinationEventError("delivery state is locked by another writer") from exc
    temporary = root / f".delivery-state.{os.getpid()}.tmp"
    try:
        if _read_delivery_state(root)["revision"] != expected_revision:
            raise CoordinationEventError("delivery state CAS revision mismatch")
        payload = json.dumps(dict(state), ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
        try:
            os.write(fd, payload)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(temporary, _delivery_state_path(root))
    finally:
        try:
            temporary.unlink()
        except OSError:
            pass
        os.close(lock_fd)
        try:
            lock.unlink()
        except OSError:
            pass


def acquire_focus_lease(project_root: Path, *, lease_id: str, turn_ref: str, expected_revision: int,
                        acquired_at: str, apply: bool = True) -> dict[str, Any]:
    root = coordination_storage_root(Path(project_root))
    state = _read_delivery_state(root)
    if state["revision"] != expected_revision:
        raise CoordinationEventError("delivery state CAS revision mismatch")
    lease = {"lease_id": lease_id, "turn_ref": turn_ref, "acquired_at": _timestamp(acquired_at, "acquired_at")}
    for field in ("lease_id", "turn_ref"):
        if not _SAFE_KEY.fullmatch(str(lease[field])):
            raise CoordinationEventError(f"{field} is invalid")
        _reject_sensitive_text(str(lease[field]), field)
    if state["focus_lease"] == lease:
        return {"state": state, "deduplicated": True, "writes_performed": False, "model_calls_performed": False}
    if state["focus_lease"] is not None:
        raise CoordinationEventError("another focus lease is active")
    updated = {**state, "revision": expected_revision + 1, "focus_lease": lease}
    if apply:
        _write_delivery_state(root, updated, expected_revision)
    return {"state": updated, "deduplicated": False, "writes_performed": apply,
            "network_performed": False, "model_calls_performed": False}


def release_focus_lease(project_root: Path, *, lease_id: str, turn_ref: str, expected_revision: int,
                        apply: bool = True) -> dict[str, Any]:
    root = coordination_storage_root(Path(project_root))
    state = _read_delivery_state(root)
    if state["revision"] != expected_revision:
        raise CoordinationEventError("delivery state CAS revision mismatch")
    active = state["focus_lease"]
    if active is None:
        return {"state": state, "deduplicated": True, "writes_performed": False, "model_calls_performed": False}
    if active["lease_id"] != lease_id or active["turn_ref"] != turn_ref:
        raise CoordinationEventError("turn/completed does not match the active focus lease")
    updated = {**state, "revision": expected_revision + 1, "focus_lease": None}
    if apply:
        _write_delivery_state(root, updated, expected_revision)
    return {"state": updated, "deduplicated": False, "writes_performed": apply,
            "network_performed": False, "model_calls_performed": False}


def acknowledge_coordination_delivery(project_root: Path, *, event_id: str, expected_revision: int,
                                      apply: bool = True) -> dict[str, Any]:
    if not _EVENT_ID.fullmatch(event_id):
        raise CoordinationEventError("event_id is invalid")
    root = coordination_storage_root(Path(project_root))
    histories = _read_histories(root)
    if not any(event["event_id"] == event_id for events in histories.values() for event in events):
        raise CoordinationEventError("delivery acknowledgement event does not exist in the inbox")
    state = _read_delivery_state(root)
    if state["revision"] != expected_revision:
        raise CoordinationEventError("delivery state CAS revision mismatch")
    if event_id in state["acknowledged_event_ids"]:
        return {"state": state, "deduplicated": True, "writes_performed": False, "model_calls_performed": False}
    acknowledgements = [*state["acknowledged_event_ids"], event_id]
    if len(acknowledgements) > MAX_DELIVERY_ACKS:
        raise CoordinationEventError("delivery acknowledgement limit reached")
    updated = {**state, "revision": expected_revision + 1, "acknowledged_event_ids": acknowledgements}
    if apply:
        _write_delivery_state(root, updated, expected_revision)
    return {"state": updated, "deduplicated": False, "writes_performed": apply,
            "network_performed": False, "model_calls_performed": False}


def plan_coordination_delivery(events: Iterable[Mapping[str, Any]], *, focus_active: bool,
                               acknowledged_event_ids: Iterable[str] = ()) -> dict[str, Any]:
    """Plan focus-safe delivery without files, network, model calls, or host actions."""
    acknowledged = set(acknowledged_event_ids)
    deliveries = []
    for raw in events:
        event = normalize_coordination_event(raw)
        if event["event_id"] in acknowledged:
            continue
        delivery = event["delivery_class"]
        if delivery == "critical":
            disposition = "visible-alert"
        elif focus_active:
            disposition = "queued-until-focus-release"
        elif delivery == "attention":
            disposition = "surface-attention"
        elif delivery == "milestone":
            disposition = "badge-inbox"
        else:
            disposition = "quiet-inbox"
        deliveries.append({
            "event_id": event["event_id"], "event_key": event["event_key"],
            "delivery_class": delivery, "disposition": disposition,
            "first_target": "execution-coordination", "product_attention": event["route"]["product_escalation"],
            "user_input": False, "turn_steer": False, "execution_authority": False,
            "model_call_required": False,
        })
    return {"schema_version": 1, "contract_type": "coordination-delivery-plan",
            "focus_active": bool(focus_active), "deliveries": deliveries,
            "writes_performed": False, "network_performed": False, "model_calls_performed": False}


def reconcile_coordination_transition(previous: Mapping[str, Any] | None, current: Mapping[str, Any]) -> dict[str, Any] | None:
    """Return ``None`` for unchanged state; otherwise return the normalized next event."""
    candidate = normalize_coordination_event(current)
    if previous is None:
        return candidate
    prior = normalize_coordination_event(previous)
    comparable = ("event_key", "workstream_id", "worktree_id", "binding_ref", "event_type", "delivery_class",
                  "attention_required", "escalation_reason", "source_references", "facts", "route", "visibility")
    if all(prior[name] == candidate[name] for name in comparable):
        return None
    if candidate["revision"] != prior["revision"] + 1 or candidate["previous_event_sha256"] != coordination_event_sha256(prior):
        raise CoordinationEventError("reconciled transition is not the next chain revision")
    return candidate


def plan_execution_lifecycle(event: Mapping[str, Any]) -> dict[str, Any]:
    """Project the complete preauthorized playbook without granting any gated action."""
    value = normalize_coordination_event(event)
    from .verified_delivery_inbox import is_package_query_event
    package_query = is_package_query_event(value)
    next_by_type = {
        "platform-started": "continue-implementation", "platform-resumed": "continue-implementation",
        "platform-idle": "await-meaningful-transition", "candidate-frozen": "immutable-focused-validation",
        "validation-failed": "in-scope-correction", "validation-passed": "request-integration",
        "workstream-blocked": "resolve-or-escalate-authorized-boundary",
        "integration-requested": "await-integrator-decision", "integrated": "await-separate-closure-authority",
        "completed": "await-separate-closure-authority", "platform-failed": "inspect-bounded-receipt",
        "platform-archived": "execution-channel-missing", "safety-critical": "stop-for-safety-boundary",
    }
    return {
        "schema_version": 1, "contract_type": "execution-first-lifecycle-playbook",
        "return_to": "execution-coordination",
        "normal_sequence": (["await-delivery-inspection"] if package_query else
                            ["implementation", "candidate-freeze", "immutable-focused-validation",
                             "in-scope-correction", "integration-request"]),
        "next_action": "await-delivery-inspection" if package_query else next_by_type[value["event_type"]],
        **({"source_verification": "not-performed-by-projection"} if package_query else {}),
        "product_attention": value["route"]["product_escalation"],
        "product_escalation_reason": value["escalation_reason"],
        "grants": {"merge": False, "push": False, "closure": False, "cleanup": False, "release": False},
        "turn_steer": False, "user_input": False, "writes_performed": False,
        "network_performed": False, "model_calls_performed": False,
    }


__all__ = [
    "COORDINATION_EVENT_SCHEMA_VERSION", "CoordinationEventError", "acknowledge_coordination_delivery",
    "acquire_focus_lease", "append_coordination_event", "build_coordination_event",
    "coordination_event_sha256", "coordination_storage_root", "inspect_focus_lease",
    "load_coordination_inbox", "normalize_coordination_event", "plan_coordination_delivery",
    "plan_execution_lifecycle", "reconcile_coordination_transition", "release_focus_lease",
    "validate_coordination_event",
]
