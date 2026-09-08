"""Durable Local-only delivery history for existing coordination events."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import stat
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from .coordination_events import (
    CoordinationEventError,
    coordination_event_sha256,
    coordination_storage_root,
    load_coordination_inbox,
)
from .schema import _read_schema


COORDINATION_DELIVERY_SCHEMA_VERSION = 1
COORDINATION_DELIVERY_SCHEMA = _read_schema("coordination-delivery-v1.json")
MAX_DELIVERY_RECORD_BYTES = 16 * 1024
MAX_DELIVERY_RECORDS = 4096
MAX_DELIVERY_ITEMS = 1024
MAX_DELIVERY_ATTEMPTS = 16
_HASH = re.compile(r"^[0-9a-f]{64}$")
_RECORD_ID = re.compile(r"^delivery-record-[0-9a-f]{24}$")
_SAFE_KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@-]{0,255}$")
_RECORD_FILE = re.compile(r"^([0-9]{8})-(delivery-record-[0-9a-f]{24})\.json$")
_ACTIONS = {
    "queued", "attempt-started", "delivered", "failed", "delivery-unknown",
    "viewed", "superseded", "cancelled",
}
_FAILURE_CODES = {
    None, "host-unavailable", "send-failed", "outcome-unknown",
    "capability-unsupported", "cancelled",
}
_TRANSITIONS = {
    "queued": {"attempt-started", "superseded", "cancelled"},
    "attempt-started": {"delivered", "failed", "delivery-unknown"},
    "delivered": {"viewed", "superseded"},
    "failed": {"attempt-started", "superseded", "cancelled"},
    "delivery-unknown": {"delivered", "failed", "cancelled"},
    "viewed": {"superseded"},
    "superseded": {"queued"},
    "cancelled": set(),
}


class CoordinationDeliveryError(ValueError):
    """Raised when durable delivery state must fail closed."""


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _timestamp(value: str) -> str:
    if not isinstance(value, str) or len(value) > 40:
        raise CoordinationDeliveryError("recorded_at must be a bounded ISO date-time")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CoordinationDeliveryError("recorded_at must be an ISO date-time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise CoordinationDeliveryError("recorded_at must include a timezone")
    return parsed.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _opaque(value: str | None, label: str) -> None:
    if value is None:
        return
    if not isinstance(value, str) or _SAFE_KEY.fullmatch(value) is None:
        raise CoordinationDeliveryError(f"{label} must be an opaque local identifier")
    lowered = value.lower()
    if lowered.startswith(("sk-", "ghp_", "github_pat_", "bearer-")):
        raise CoordinationDeliveryError(f"{label} must not contain a credential")
    if any(token in lowered for token in ("prompt", "transcript", "source-body", "diff-body")):
        raise CoordinationDeliveryError(f"{label} must not contain private content")


def _record_payload(value: Mapping[str, Any]) -> dict[str, Any]:
    return {name: value[name] for name in COORDINATION_DELIVERY_SCHEMA["required"] if name != "record_sha256"}


def _record_id_seed(value: Mapping[str, Any]) -> dict[str, Any]:
    return {
        name: value[name]
        for name in (
            "item_key", "revision", "previous_record_sha256", "source_event_id", "source_event_revision",
            "source_event_sha256", "workstream_id", "event_key", "route_target", "action", "attempt_id",
            "receipt_ref", "failure_code", "recorded_at",
        )
    }


def coordination_delivery_sha256(value: Mapping[str, Any]) -> str:
    """Hash a delivery record without its self-hash field."""
    return hashlib.sha256(_canonical(_record_payload(value))).hexdigest()


def validate_coordination_delivery(value: Mapping[str, Any]) -> None:
    """Validate the strict resource shape and delivery lifecycle invariants."""
    if not isinstance(value, Mapping):
        raise CoordinationDeliveryError("delivery record must be an object")
    required = list(COORDINATION_DELIVERY_SCHEMA["required"])
    if set(value) != set(required):
        missing = sorted(set(required) - set(value))
        extra = sorted(set(value) - set(required))
        raise CoordinationDeliveryError(f"delivery record shape mismatch: missing={missing} extra={extra}")
    if (type(value["schema_version"]) is not int or value["schema_version"] != 1
            or value["contract_type"] != "coordination-delivery-event"):
        raise CoordinationDeliveryError("delivery record version or contract is unsupported")
    if (not isinstance(value["revision"], int) or isinstance(value["revision"], bool)
            or not 1 <= value["revision"] <= 2147483647):
        raise CoordinationDeliveryError("delivery revision must be a positive integer")
    if (not isinstance(value["source_event_revision"], int) or isinstance(value["source_event_revision"], bool)
            or not 1 <= value["source_event_revision"] <= 2147483647):
        raise CoordinationDeliveryError("source event revision must be a positive integer")
    if not isinstance(value["record_id"], str) or _RECORD_ID.fullmatch(value["record_id"]) is None:
        raise CoordinationDeliveryError("record_id is invalid")
    if not isinstance(value["source_event_id"], str) or re.fullmatch(r"coord-event-[0-9a-f]{24}", value["source_event_id"]) is None:
        raise CoordinationDeliveryError("source_event_id is invalid")
    for name in ("item_key", "workstream_id", "event_key", "route_target"):
        if not isinstance(value[name], str):
            raise CoordinationDeliveryError(f"{name} must be a string")
        _opaque(value[name], name)
    for name in ("attempt_id", "receipt_ref"):
        _opaque(value[name], name)
    if value["action"] not in _ACTIONS:
        raise CoordinationDeliveryError("delivery action is unsupported")
    if value["failure_code"] not in _FAILURE_CODES:
        raise CoordinationDeliveryError("delivery failure_code is unsupported")
    if not isinstance(value["source_event_sha256"], str) or _HASH.fullmatch(value["source_event_sha256"]) is None:
        raise CoordinationDeliveryError("source_event_sha256 is invalid")
    previous = value["previous_record_sha256"]
    if (value["revision"] == 1) != (previous is None):
        raise CoordinationDeliveryError("previous_record_sha256 does not match revision")
    if previous is not None and (not isinstance(previous, str) or _HASH.fullmatch(previous) is None):
        raise CoordinationDeliveryError("previous_record_sha256 is invalid")
    action = value["action"]
    attempt = value["attempt_id"]
    receipt = value["receipt_ref"]
    failure = value["failure_code"]
    if action in {"attempt-started", "delivered", "failed", "delivery-unknown"} and attempt is None:
        raise CoordinationDeliveryError(f"{action} requires attempt_id")
    if action == "queued" and any(item is not None for item in (attempt, receipt, failure)):
        raise CoordinationDeliveryError("queued must not contain attempt or result fields")
    if action == "attempt-started" and (receipt is not None or failure is not None):
        raise CoordinationDeliveryError("attempt-started must not contain a result")
    if action == "delivered" and (receipt is None or failure is not None):
        raise CoordinationDeliveryError("delivered requires receipt_ref and no failure")
    if action == "failed" and failure not in {"host-unavailable", "send-failed", "capability-unsupported"}:
        raise CoordinationDeliveryError("failed requires a concrete failure_code")
    if action == "delivery-unknown" and (failure != "outcome-unknown" or receipt is not None):
        raise CoordinationDeliveryError("delivery-unknown requires outcome-unknown and no receipt")
    if action == "viewed" and (receipt is None or failure is not None):
        raise CoordinationDeliveryError("viewed requires an opaque receipt and no failure")
    if action == "cancelled" and failure != "cancelled":
        raise CoordinationDeliveryError("cancelled requires the cancelled failure code")
    if action == "superseded" and any(item is not None for item in (attempt, receipt, failure)):
        raise CoordinationDeliveryError("superseded must not contain attempt or result fields")
    normalized_time = _timestamp(value["recorded_at"])
    if normalized_time != value["recorded_at"]:
        raise CoordinationDeliveryError("recorded_at must use normalized UTC seconds")
    expected_record_id = f"delivery-record-{hashlib.sha256(_canonical(_record_id_seed(value))).hexdigest()[:24]}"
    if value["record_id"] != expected_record_id:
        raise CoordinationDeliveryError("record_id does not match canonical record identity")
    if not isinstance(value["record_sha256"], str) or value["record_sha256"] != coordination_delivery_sha256(value):
        raise CoordinationDeliveryError("record_sha256 does not match canonical record bytes")
    if len(_canonical(value)) > MAX_DELIVERY_RECORD_BYTES:
        raise CoordinationDeliveryError("delivery record exceeds the byte limit")


def normalize_coordination_delivery(value: Mapping[str, Any]) -> dict[str, Any]:
    validate_coordination_delivery(value)
    return {name: value[name] for name in COORDINATION_DELIVERY_SCHEMA["required"]}


def build_coordination_delivery(
    *, item_key: str, revision: int, previous_record_sha256: str | None,
    source_event_id: str, source_event_revision: int, source_event_sha256: str,
    workstream_id: str, event_key: str, route_target: str, action: str,
    recorded_at: str, attempt_id: str | None = None, receipt_ref: str | None = None,
    failure_code: str | None = None,
) -> dict[str, Any]:
    """Build one deterministic delivery record; it does not inspect or write storage."""
    timestamp = _timestamp(recorded_at)
    seed = {
        "item_key": item_key, "revision": revision, "previous_record_sha256": previous_record_sha256,
        "source_event_id": source_event_id, "source_event_revision": source_event_revision,
        "source_event_sha256": source_event_sha256, "workstream_id": workstream_id,
        "event_key": event_key, "route_target": route_target, "action": action,
        "attempt_id": attempt_id, "receipt_ref": receipt_ref, "failure_code": failure_code,
        "recorded_at": timestamp,
    }
    record_id = f"delivery-record-{hashlib.sha256(_canonical(seed)).hexdigest()[:24]}"
    value = {
        "schema_version": 1, "contract_type": "coordination-delivery-event", "record_id": record_id,
        **seed, "record_sha256": "",
    }
    value["record_sha256"] = coordination_delivery_sha256(value)
    return normalize_coordination_delivery(value)


def _unsafe(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        return bool(getattr(path.lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))
    except OSError:
        return True


def _delivery_root(project_root: Path) -> Path:
    return coordination_storage_root(Path(project_root)) / "delivery-records-v1"


def _item_directory(item_key: str) -> str:
    return hashlib.sha256(item_key.encode("utf-8")).hexdigest()


def _delivery_files(root: Path) -> list[Path]:
    # Check ancestors before exists()/enumeration can follow a redirected directory.
    for directory in (*reversed(root.absolute().parents), root):
        if directory.is_symlink() or (os.path.lexists(directory) and (
                _unsafe(directory) or not directory.is_dir())):
            raise CoordinationDeliveryError("delivery storage directory is unsafe")
    if not root.exists():
        return []
    files: list[Path] = []
    entries = 0
    items = 0
    # Include locks and interrupted temporary writes in the enumeration budget.
    entry_limit = MAX_DELIVERY_RECORDS + 2 * MAX_DELIVERY_ITEMS + 1
    def bounded(directory: Path):
        nonlocal entries
        with os.scandir(directory) as children:
            for child in children:
                entries += 1
                if entries > entry_limit:
                    raise CoordinationDeliveryError("delivery entry count exceeds the limit")
                path = Path(child.path)
                if _unsafe(path):
                    raise CoordinationDeliveryError("delivery storage directory or entry is unsafe")
                yield path
    try:
        for directory in bounded(root):
            if not directory.is_dir() or (directory.name != ".locks" and not _HASH.fullmatch(directory.name)):
                raise CoordinationDeliveryError("delivery storage contains an invalid directory")
            if directory.name != ".locks":
                items += 1
                if items > MAX_DELIVERY_ITEMS:
                    raise CoordinationDeliveryError("delivery item count exceeds the limit")
            for path in bounded(directory):
                if not path.is_file():
                    raise CoordinationDeliveryError("delivery storage contains an invalid depth or entry")
                if directory.name == ".locks":
                    if not re.fullmatch(r"[0-9a-f]{64}\.lock", path.name):
                        raise CoordinationDeliveryError("delivery lock entry is invalid")
                elif re.fullmatch(r"\.delivery-record-[0-9a-f]{24}\.[0-9]+\.tmp", path.name):
                    continue
                elif _RECORD_FILE.fullmatch(path.name):
                    files.append(path)
                    if len(files) > MAX_DELIVERY_RECORDS:
                        raise CoordinationDeliveryError("delivery record count exceeds the limit")
                else:
                    raise CoordinationDeliveryError("delivery storage contains an invalid entry")
    except OSError as exc:
        raise CoordinationDeliveryError("cannot enumerate delivery storage") from exc
    return files


def _read_histories(root: Path) -> dict[str, list[dict[str, Any]]]:
    files = _delivery_files(root)
    histories: dict[str, list[dict[str, Any]]] = {}
    seen_ids: set[str] = set()
    for path in files:
        match = _RECORD_FILE.fullmatch(path.name)
        if not match or _unsafe(path) or not path.is_file() or path.stat().st_size > MAX_DELIVERY_RECORD_BYTES:
            raise CoordinationDeliveryError("delivery storage contains an invalid entry")
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise CoordinationDeliveryError("cannot read delivery record") from exc
        validate_coordination_delivery(value)
        record = normalize_coordination_delivery(value)
        if path.parent.name != _item_directory(record["item_key"]):
            raise CoordinationDeliveryError("delivery path does not match item_key")
        if int(match.group(1)) != record["revision"] or match.group(2) != record["record_id"]:
            raise CoordinationDeliveryError("delivery filename does not match its record")
        if record["record_id"] in seen_ids:
            raise CoordinationDeliveryError("duplicate delivery record_id")
        seen_ids.add(record["record_id"])
        histories.setdefault(record["item_key"], []).append(record)
    if len(histories) > MAX_DELIVERY_ITEMS:
        raise CoordinationDeliveryError("delivery item count exceeds the limit")
    for item_key, records in histories.items():
        records.sort(key=lambda item: item["revision"])
        previous_hash = None
        identity = None
        previous = None
        for revision, record in enumerate(records, 1):
            if record["revision"] != revision or record["previous_record_sha256"] != previous_hash:
                raise CoordinationDeliveryError("delivery item chain is invalid")
            current_identity = (record["workstream_id"], record["event_key"], record["route_target"])
            if identity is not None and current_identity != identity:
                raise CoordinationDeliveryError("delivery item changed stable routing identity")
            if previous is None and record["action"] != "queued":
                raise CoordinationDeliveryError("delivery item must begin queued")
            if previous is not None:
                _validate_transition(previous, record)
            identity = current_identity
            previous = record
            previous_hash = record["record_sha256"]
        if records and item_key != records[-1]["item_key"]:
            raise CoordinationDeliveryError("delivery item key is invalid")
        if sum(record["action"] == "attempt-started" for record in records) > MAX_DELIVERY_ATTEMPTS:
            raise CoordinationDeliveryError("delivery attempt limit exceeded in stored history")
    return histories


def _validate_transition(previous: Mapping[str, Any], current: Mapping[str, Any]) -> None:
    if current["action"] not in _TRANSITIONS[previous["action"]]:
        raise CoordinationDeliveryError(f"invalid delivery transition {previous['action']} -> {current['action']}")
    prior_source = previous["source_event_revision"]
    current_source = current["source_event_revision"]
    if current_source < prior_source:
        raise CoordinationDeliveryError("delivery source event revision moved backward")
    if current_source > prior_source:
        if previous["action"] != "superseded" or current["action"] != "queued":
            raise CoordinationDeliveryError("a new source event version must follow superseded with queued")
    elif (current["source_event_id"], current["source_event_sha256"]) != (
        previous["source_event_id"], previous["source_event_sha256"]
    ):
        raise CoordinationDeliveryError("delivery source identity changed without a new event revision")
    if previous["action"] == "attempt-started" and current["attempt_id"] != previous["attempt_id"]:
        raise CoordinationDeliveryError("attempt result does not match the started attempt")
    if previous["action"] == "delivery-unknown" and current["attempt_id"] != previous["attempt_id"]:
        raise CoordinationDeliveryError("unknown outcome must be resolved before another attempt")
    if current["action"] == "attempt-started" and previous.get("attempt_id") == current["attempt_id"]:
        raise CoordinationDeliveryError("retry requires a new attempt_id")
    if current["action"] == "viewed" and current["attempt_id"] != previous["attempt_id"]:
        raise CoordinationDeliveryError("viewed must refer to the delivered attempt")


def _event_index(project_root: Path) -> dict[str, dict[str, Any]]:
    try:
        inbox = load_coordination_inbox(project_root)
    except CoordinationEventError as exc:
        raise CoordinationDeliveryError(str(exc)) from exc
    return {event["event_id"]: event for history in inbox["histories"] for event in history["events"]}


def _validate_source(project_root: Path, record: Mapping[str, Any]) -> None:
    _validate_source_against_index(_event_index(project_root), record)


def _validate_source_against_index(events: Mapping[str, Mapping[str, Any]], record: Mapping[str, Any]) -> None:
    event = events.get(record["source_event_id"])
    if event is None:
        raise CoordinationDeliveryError("source coordination event does not exist in the inbox")
    expected = (
        event["revision"], coordination_event_sha256(event), event["workstream_id"], event["event_key"],
    )
    actual = (
        record["source_event_revision"], record["source_event_sha256"],
        record["workstream_id"], record["event_key"],
    )
    if actual != expected:
        raise CoordinationDeliveryError("source coordination event identity or hash does not match the inbox")


def load_coordination_deliveries(project_root: Path) -> dict[str, Any]:
    """Read all bounded histories without creating storage or contacting a host."""
    histories = _read_histories(_delivery_root(Path(project_root)))
    events = _event_index(Path(project_root))
    for records in histories.values():
        for record in records:
            _validate_source_against_index(events, record)
    current = [records[-1] for _, records in sorted(histories.items()) if records]
    return {
        "schema_version": 1, "contract_type": "coordination-delivery-inspection",
        "histories": [{"item_key": key, "records": records} for key, records in sorted(histories.items())],
        "current_records": current,
        "pending_records": [record for record in current if record["action"] not in {"viewed", "cancelled", "superseded"}],
        "item_count": len(histories), "record_count": sum(len(records) for records in histories.values()),
        "storage": "git-common-private-append-only", "acceptance_written": False,
        "writes_performed": False, "network_performed": False, "model_calls_performed": False,
    }


def append_coordination_delivery(
    project_root: Path, record: Mapping[str, Any], *, expected_revision: int, apply: bool = True,
) -> dict[str, Any]:
    """Append one record under per-item CAS; exact replay is idempotent."""
    value = normalize_coordination_delivery(record)
    root = _delivery_root(Path(project_root))
    histories = _read_histories(root)
    current = histories.get(value["item_key"], [])
    target_revision = value["revision"]
    if target_revision <= len(current):
        existing = current[target_revision - 1]
        if existing["record_sha256"] == value["record_sha256"]:
            return {"record": existing, "deduplicated": True, "writes_performed": False,
                    "network_performed": False, "acceptance_written": False}
        raise CoordinationDeliveryError("delivery revision already contains a different record")
    if len(current) != expected_revision or target_revision != expected_revision + 1:
        raise CoordinationDeliveryError("delivery CAS revision mismatch")
    expected_previous = current[-1]["record_sha256"] if current else None
    if value["previous_record_sha256"] != expected_previous:
        raise CoordinationDeliveryError("delivery CAS prior-record hash mismatch")
    if current:
        if (value["workstream_id"], value["event_key"], value["route_target"]) != (
            current[-1]["workstream_id"], current[-1]["event_key"], current[-1]["route_target"]
        ):
            raise CoordinationDeliveryError("delivery item is bound to another routing identity")
        _validate_transition(current[-1], value)
        if value["action"] == "attempt-started" and sum(
            record["action"] == "attempt-started" for record in current
        ) >= MAX_DELIVERY_ATTEMPTS:
            raise CoordinationDeliveryError("delivery attempt limit reached")
    elif value["action"] != "queued":
        raise CoordinationDeliveryError("delivery item must begin queued")
    _validate_source(Path(project_root), value)
    if not apply:
        return {"record": value, "deduplicated": False, "writes_performed": False,
                "network_performed": False, "acceptance_written": False}
    item_root = root / _item_directory(value["item_key"])
    lock_root = root / ".locks"
    for directory in (root.parent, root, lock_root, item_root):
        if directory.exists() and (_unsafe(directory) or not directory.is_dir()):
            raise CoordinationDeliveryError("delivery write target is unsafe")
        directory.mkdir(parents=True, exist_ok=True)
    lock_path = lock_root / f"{_item_directory(value['item_key'])}.lock"
    try:
        lock_fd = os.open(lock_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    except OSError as exc:
        raise CoordinationDeliveryError("delivery item is locked by another writer") from exc
    destination = item_root / f"{target_revision:08d}-{value['record_id']}.json"
    temporary = item_root / f".{value['record_id']}.{os.getpid()}.tmp"
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    try:
        latest = _read_histories(root).get(value["item_key"], [])
        if len(latest) != expected_revision:
            raise CoordinationDeliveryError("delivery CAS revision changed before append")
        _validate_source(Path(project_root), value)
        if destination.exists():
            raise CoordinationDeliveryError("delivery destination already exists")
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
        try:
            os.write(fd, payload)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(temporary, destination)
    except OSError as exc:
        raise CoordinationDeliveryError(f"cannot append delivery record: {exc}") from exc
    finally:
        try:
            temporary.unlink()
        except OSError:
            pass
        os.close(lock_fd)
        try:
            lock_path.unlink()
        except OSError:
            pass
    return {
        "record": value, "deduplicated": False,
        "storage_ref": f"git-private:coordination-delivery:{value['record_id']}",
        "writes_performed": True, "network_performed": False, "acceptance_written": False,
    }


def queue_coordination_delivery(
    project_root: Path, *, item_key: str, source_event_id: str, route_target: str,
    expected_revision: int, recorded_at: str, apply: bool = True,
) -> dict[str, Any]:
    """Queue an existing event, superseding an older version without deleting history."""
    events = _event_index(Path(project_root))
    event = events.get(source_event_id)
    if event is None:
        raise CoordinationDeliveryError("source coordination event does not exist in the inbox")
    histories = _read_histories(_delivery_root(Path(project_root)))
    current = histories.get(item_key, [])
    if len(current) != expected_revision:
        raise CoordinationDeliveryError("delivery queue CAS revision mismatch")
    if not current:
        queued = build_coordination_delivery(
            item_key=item_key, revision=1, previous_record_sha256=None,
            source_event_id=event["event_id"], source_event_revision=event["revision"],
            source_event_sha256=coordination_event_sha256(event), workstream_id=event["workstream_id"],
            event_key=event["event_key"], route_target=route_target, action="queued", recorded_at=recorded_at,
        )
        result = append_coordination_delivery(project_root, queued, expected_revision=0, apply=apply)
        return {"records": [result], "deduplicated": result["deduplicated"],
                "writes_performed": result["writes_performed"], "network_performed": False,
                "acceptance_written": False}
    latest = current[-1]
    if (latest["workstream_id"], latest["event_key"], latest["route_target"]) != (
        event["workstream_id"], event["event_key"], route_target,
    ):
        raise CoordinationDeliveryError("delivery item is bound to another routing identity")
    source_hash = coordination_event_sha256(event)
    if (latest["source_event_id"], latest["source_event_revision"], latest["source_event_sha256"]) == (
        event["event_id"], event["revision"], source_hash,
    ):
        return {"records": [], "current_record": latest, "deduplicated": True,
                "writes_performed": False, "network_performed": False, "acceptance_written": False}
    if event["revision"] <= latest["source_event_revision"]:
        raise CoordinationDeliveryError("queued source event is not a newer item version")
    results = []
    cursor = latest
    cursor_revision = expected_revision
    if latest["action"] != "superseded":
        superseded = _next_record(cursor, action="superseded", recorded_at=recorded_at)
        if apply:
            results.append(append_coordination_delivery(
                project_root, superseded, expected_revision=cursor_revision, apply=True,
            ))
        else:
            _validate_transition(cursor, superseded)
            results.append({"record": superseded, "deduplicated": False, "writes_performed": False})
        cursor = superseded
        cursor_revision += 1
    queued = build_coordination_delivery(
        item_key=item_key, revision=cursor_revision + 1, previous_record_sha256=cursor["record_sha256"],
        source_event_id=event["event_id"], source_event_revision=event["revision"],
        source_event_sha256=source_hash, workstream_id=event["workstream_id"], event_key=event["event_key"],
        route_target=route_target, action="queued", recorded_at=recorded_at,
    )
    if apply:
        results.append(append_coordination_delivery(
            project_root, queued, expected_revision=cursor_revision, apply=True,
        ))
    else:
        _validate_source(Path(project_root), queued)
        _validate_transition(cursor, queued)
        results.append({"record": queued, "deduplicated": False, "writes_performed": False})
    return {"records": results, "deduplicated": False, "writes_performed": apply,
            "network_performed": False, "acceptance_written": False}


def _next_record(current: Mapping[str, Any], *, action: str, recorded_at: str,
                 attempt_id: str | None = None, receipt_ref: str | None = None,
                 failure_code: str | None = None) -> dict[str, Any]:
    return build_coordination_delivery(
        item_key=current["item_key"], revision=current["revision"] + 1,
        previous_record_sha256=current["record_sha256"], source_event_id=current["source_event_id"],
        source_event_revision=current["source_event_revision"], source_event_sha256=current["source_event_sha256"],
        workstream_id=current["workstream_id"], event_key=current["event_key"],
        route_target=current["route_target"], action=action, recorded_at=recorded_at,
        attempt_id=attempt_id, receipt_ref=receipt_ref, failure_code=failure_code,
    )


def execute_fixture_delivery_attempt(
    project_root: Path, *, item_key: str, expected_revision: int, attempt_id: str,
    recorded_at: str, completed_at: str,
    sender: Callable[[Mapping[str, Any]], Mapping[str, Any]], apply: bool = True,
) -> dict[str, Any]:
    """Run an explicitly supplied adapter; production host selection is intentionally absent."""
    if getattr(sender, "orrery_fixture_sender", False) is not True:
        raise CoordinationDeliveryError("delivery sender is not an explicitly marked fixture")
    histories = _read_histories(_delivery_root(Path(project_root)))
    current = histories.get(item_key, [])
    if len(current) != expected_revision or not current:
        raise CoordinationDeliveryError("delivery attempt CAS revision mismatch")
    latest = current[-1]
    if latest["action"] == "delivery-unknown":
        raise CoordinationDeliveryError("unknown delivery outcome must be resolved before retry")
    if latest["action"] not in {"queued", "failed"}:
        raise CoordinationDeliveryError("delivery item is not eligible for an attempt")
    started = _next_record(latest, action="attempt-started", recorded_at=recorded_at, attempt_id=attempt_id)
    start_result = append_coordination_delivery(
        project_root, started, expected_revision=expected_revision, apply=apply,
    )
    if not apply:
        return {"attempt": start_result, "result": None, "sender_called": False,
                "writes_performed": False, "network_performed": False, "acceptance_written": False}
    request = {
        "source_event_id": latest["source_event_id"], "source_event_revision": latest["source_event_revision"],
        "source_event_sha256": latest["source_event_sha256"], "workstream_id": latest["workstream_id"],
        "event_key": latest["event_key"], "route_target": latest["route_target"], "attempt_id": attempt_id,
    }
    try:
        result = sender(request)
    except Exception:  # Adapter details and exception bodies are deliberately not persisted.
        result = {"outcome": "unknown"}
    if not isinstance(result, Mapping):
        result = {"outcome": "unknown"}
    outcome = result.get("outcome")
    receipt_ref = result.get("receipt_ref")
    failure_code = result.get("failure_code")
    if outcome == "delivered" and isinstance(receipt_ref, str):
        completed = _next_record(
            started, action="delivered", recorded_at=completed_at, attempt_id=attempt_id,
            receipt_ref=receipt_ref,
        )
    elif outcome == "failed" and failure_code in {"host-unavailable", "send-failed", "capability-unsupported"}:
        completed = _next_record(
            started, action="failed", recorded_at=completed_at, attempt_id=attempt_id,
            failure_code=str(failure_code),
        )
    else:
        completed = _next_record(
            started, action="delivery-unknown", recorded_at=completed_at, attempt_id=attempt_id,
            failure_code="outcome-unknown",
        )
    result_record = append_coordination_delivery(
        project_root, completed, expected_revision=expected_revision + 1, apply=True,
    )
    return {
        "attempt": start_result, "result": result_record, "sender_called": True,
        "writes_performed": True, "network_performed": False, "acceptance_written": False,
    }


def mark_interrupted_attempt_unknown(
    project_root: Path, *, item_key: str, expected_revision: int, recorded_at: str,
) -> dict[str, Any]:
    """Persist uncertainty after recovery without sending or retrying."""
    histories = _read_histories(_delivery_root(Path(project_root)))
    current = histories.get(item_key, [])
    if len(current) != expected_revision or not current or current[-1]["action"] != "attempt-started":
        raise CoordinationDeliveryError("no interrupted attempt exists at the expected revision")
    latest = current[-1]
    record = _next_record(
        latest, action="delivery-unknown", recorded_at=recorded_at,
        attempt_id=latest["attempt_id"], failure_code="outcome-unknown",
    )
    return append_coordination_delivery(project_root, record, expected_revision=expected_revision)


__all__ = [
    "COORDINATION_DELIVERY_SCHEMA", "COORDINATION_DELIVERY_SCHEMA_VERSION", "MAX_DELIVERY_ATTEMPTS",
    "CoordinationDeliveryError", "append_coordination_delivery", "build_coordination_delivery",
    "coordination_delivery_sha256", "execute_fixture_delivery_attempt",
    "load_coordination_deliveries", "mark_interrupted_attempt_unknown", "queue_coordination_delivery",
    "normalize_coordination_delivery", "validate_coordination_delivery",
]
