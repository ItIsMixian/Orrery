"""Strict, append-only, Git-common-private Workstream history.

An earlier W7.4 draft wrote every retired archive as a closed summary.  Those
bytes remain untouched under ``records/``.  Corrected records follow the
integrator-owned strict schema and are appended under ``strict-records/``.
Only the strict projection is exposed to consumers.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Mapping, Sequence

from .subprocess_policy import no_window_options


HISTORY_SCHEMA_VERSION = 1
HISTORY_CONTRACT = "workstream-history-summary"
MAX_RECORD_BYTES = 256 * 1024
MAX_RECORDS = 2048
_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_OID = re.compile(r"^[0-9a-f]{40}$")
_HASH = re.compile(r"^[0-9a-f]{64}$")
_BRANCH = re.compile(r"^refs/heads/[A-Za-z0-9._/-]+$")
_STRICT_RECORD_FILE = re.compile(r"^([1-9][0-9]{0,8})-([0-9a-f]{64})\.json$")
_LIFECYCLES = {"created", "investigating", "implementing", "validating", "review-ready", "integrated", "closed"}
_RUNTIMES = {"active", "waiting-for-user", "paused", "blocked-by-conflict", "failed", "offline", "stale-unknown"}
_CLOSURE_REASONS = {"integrated", "abandoned", "superseded", "duplicate"}
_LINEAGE_STATUSES = {"current", "legacy-unknown", "parent-unverified-unknown"}
_FORBIDDEN_KEYS = {
    "answer", "command", "credential", "diff", "diff_body", "password", "path",
    "prompt", "secret", "shell", "source", "source_body", "token", "transcript",
}


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def _identifier(value: Any, label: str, *, nullable: bool = False) -> str | None:
    if nullable and value is None:
        return None
    if not isinstance(value, str) or not _SAFE_ID.fullmatch(value):
        raise ValueError(f"{label} must be a filesystem-safe identifier")
    return value


def _timestamp(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value or len(value) > 64:
        raise ValueError(f"{label} must be a bounded timestamp")
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"{label} must include a timezone")
    return value


def _safe_ref(value: Any, label: str) -> str:
    if (
        not isinstance(value, str) or not value or len(value) > 400
        or any(character in value for character in "\r\n\0")
        or value.startswith(("/", "\\", "~")) or re.match(r"^[A-Za-z]:", value)
    ):
        raise ValueError(f"{label} must be a bounded relative or opaque reference")
    normalized = value.replace("\\", "/")
    if "://" in normalized or any(part in {"", ".", ".."} for part in normalized.split("/")):
        raise ValueError(f"{label} escapes the safe evidence boundary")
    return normalized


def _unsafe(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        return bool(getattr(path.lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))
    except OSError:
        return True


def history_storage_root(project_root: Path) -> Path:
    root = Path(project_root).resolve()
    completed = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--git-common-dir"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"},
        **no_window_options(),
    )
    if completed.returncode:
        raise ValueError("Workstream history requires a local Git repository")
    common = Path(completed.stdout.strip())
    if not common.is_absolute():
        common = root / common
    return Path(os.path.realpath(common)) / "orrery" / "workstream-history-index-v1"


def _validate_storage_boundary(root: Path) -> None:
    common = root.parent.parent
    if root != common / "orrery" / "workstream-history-index-v1":
        raise ValueError("Workstream history escaped the Git common private boundary")
    for path in (common / "orrery", root):
        if os.path.lexists(path) and (not path.is_dir() or _unsafe(path)):
            raise ValueError("Workstream history ancestors must be real directories")


def _reject_forbidden_fields(value: Any) -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            lowered = str(key).lower()
            if lowered in _FORBIDDEN_KEYS or (lowered.endswith("_path") and lowered != "program_path") or lowered.endswith("_body"):
                raise ValueError(f"Workstream history forbids field {key}")
            _reject_forbidden_fields(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            _reject_forbidden_fields(child)


def _strict_schema() -> tuple[dict[str, Any], str]:
    path = Path(__file__).with_name("schema") / "workstream-history-index-v1.json"
    raw = path.read_bytes()
    value = json.loads(raw.decode("utf-8"))
    required = {
        "schema_version", "contract_type", "workstream_id", "display", "classification",
        "historical_state", "git", "lineage", "references", "visibility", "revision",
    }
    if (
        not isinstance(value, dict) or set(value.get("required", [])) != required
        or value.get("additionalProperties") is not False
        or value.get("properties", {}).get("contract_type", {}).get("const") != HISTORY_CONTRACT
    ):
        raise ValueError("integrator-owned Workstream history schema is not the strict v1 contract")
    return value, hashlib.sha256(raw).hexdigest()


def _bounded_text(value: Any, label: str, *, nullable: bool = False, maximum: int = 200) -> str | None:
    if nullable and value is None:
        return None
    if not isinstance(value, str) or not value or len(value) > maximum or any(c in value for c in "\r\n\0"):
        raise ValueError(f"{label} must be bounded single-line text")
    return value


def validate_history_record(value: Mapping[str, Any]) -> None:
    """Validate one record against the strict central schema shape."""
    schema, _schema_hash = _strict_schema()
    if set(value) != set(schema["required"]) or value.get("schema_version") != 1 or value.get("contract_type") != HISTORY_CONTRACT:
        raise ValueError("Workstream history fields do not match the strict schema v1")
    _reject_forbidden_fields(value)
    _identifier(value.get("workstream_id"), "history workstream_id")
    revision = value.get("revision")
    if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
        raise ValueError("history revision must be a positive integer")

    display = value.get("display")
    if not isinstance(display, Mapping) or set(display) != {"task_code", "label"}:
        raise ValueError("history display identity is invalid")
    _bounded_text(display.get("task_code"), "history task_code", nullable=True, maximum=64)
    _bounded_text(display.get("label"), "history label")

    classification = value.get("classification")
    if not isinstance(classification, Mapping) or set(classification) != {"primary_subsystem_id", "program_path", "series_id", "series_order"}:
        raise ValueError("history classification is invalid")
    _identifier(classification.get("primary_subsystem_id"), "history primary subsystem", nullable=True)
    program_path = classification.get("program_path")
    if (
        not isinstance(program_path, list) or len(program_path) > 2 or len(program_path) != len(set(program_path))
        or any(_identifier(item, "history program path") != item for item in program_path)
    ):
        raise ValueError("history program path is invalid")
    _identifier(classification.get("series_id"), "history series_id", nullable=True)
    order = classification.get("series_order")
    if order is not None and (not isinstance(order, int) or isinstance(order, bool) or order < 0):
        raise ValueError("history series_order must be a non-negative integer or null")

    historical = value.get("historical_state")
    if not isinstance(historical, Mapping) or set(historical) != {"record_kind", "observed_lifecycle_phase", "runtime_condition", "closure_reason", "captured_at"}:
        raise ValueError("history state is invalid")
    lifecycle, runtime, reason = historical.get("observed_lifecycle_phase"), historical.get("runtime_condition"), historical.get("closure_reason")
    if lifecycle not in _LIFECYCLES or runtime not in _RUNTIMES:
        raise ValueError("history lifecycle/runtime is invalid")
    if lifecycle == "closed":
        if historical.get("record_kind") != "closed-workstream" or reason not in _CLOSURE_REASONS:
            raise ValueError("closed history requires closed-workstream kind and verified reason")
    elif historical.get("record_kind") != "retired-session" or reason is not None:
        raise ValueError("non-closed history must remain a retired-session without closure reason")
    _timestamp(historical.get("captured_at"), "history captured_at")

    git_identity = value.get("git")
    if not isinstance(git_identity, Mapping) or set(git_identity) != {"final_head_oid", "branch_ref"}:
        raise ValueError("history Git identity is invalid")
    if not _OID.fullmatch(str(git_identity.get("final_head_oid"))) or not _BRANCH.fullmatch(str(git_identity.get("branch_ref"))):
        raise ValueError("history Git identity is invalid")

    lineage = value.get("lineage")
    if lineage is not None:
        if not isinstance(lineage, Mapping) or set(lineage) != {"status", "base_workstream_id", "task_base_oid", "validated_head"} or lineage.get("status") not in _LINEAGE_STATUSES:
            raise ValueError("history lineage is invalid")
        base, task_base, validated_head = lineage.get("base_workstream_id"), lineage.get("task_base_oid"), lineage.get("validated_head")
        _identifier(base, "history lineage base", nullable=True)
        for candidate, label in ((task_base, "task base"), (validated_head, "validated head")):
            if candidate is not None and not _OID.fullmatch(str(candidate)):
                raise ValueError(f"history lineage {label} is invalid")
        if lineage.get("status") == "current" and (base is None or not _OID.fullmatch(str(task_base)) or not _OID.fullmatch(str(validated_head))):
            raise ValueError("current history lineage requires exact identities and OIDs")

    references = value.get("references")
    if not isinstance(references, Mapping) or set(references) != {"validation_refs", "relation_ids", "source_evidence_ids"}:
        raise ValueError("history references are invalid")
    for key in references:
        items = references[key]
        if not isinstance(items, list) or len(items) > 128 or items != sorted(set(items)):
            raise ValueError("history reference lists must be bounded, sorted and unique")
        for item in items:
            _safe_ref(item, f"history {key}")
    if value.get("visibility") != "git-private-local-only":
        raise ValueError("history visibility is invalid")


def _legacy_draft_inventory(root: Path) -> dict[str, Any]:
    """Hash rejected draft bytes without accepting them as strict records."""
    records_root = root / "records"
    files = sorted(records_root.glob("*/*.json")) if records_root.exists() else []
    digest = hashlib.sha256()
    for path in files:
        if _unsafe(path) or not path.is_file() or path.stat().st_size > MAX_RECORD_BYTES:
            raise ValueError("legacy Workstream history draft contains an unsafe record")
        relative, payload = path.relative_to(root).as_posix().encode("utf-8"), path.read_bytes()
        digest.update(len(relative).to_bytes(4, "big")); digest.update(relative)
        digest.update(len(payload).to_bytes(8, "big")); digest.update(payload)
    return {
        "record_count": len(files), "aggregate_sha256": digest.hexdigest(),
        "storage_ref": "git-common:orrery/workstream-history-index-v1/records", "accepted_as_strict": False,
    }


def _read_history(root: Path) -> dict[str, list[dict[str, Any]]]:
    _validate_storage_boundary(root)
    strict_root = root / "strict-records"
    if not strict_root.exists():
        return {}
    if _unsafe(strict_root) or not strict_root.is_dir():
        raise ValueError("strict Workstream history root must be a real directory")
    files = sorted(strict_root.glob("*/*.json"))
    if len(files) > MAX_RECORDS:
        raise ValueError("Workstream history record count exceeds limit")
    result: dict[str, list[dict[str, Any]]] = {}
    for path in files:
        match = _STRICT_RECORD_FILE.fullmatch(path.name)
        if not match or _unsafe(path) or not path.is_file() or path.stat().st_size > MAX_RECORD_BYTES:
            raise ValueError("Workstream history contains an unsafe strict record")
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise ValueError("Workstream history record root must be an object")
        validate_history_record(value)
        identifier = str(value["workstream_id"])
        if path.parent.name != identifier or int(match.group(1)) != int(value["revision"]) or match.group(2) != _digest(value):
            raise ValueError("strict Workstream history filename binding is invalid")
        result.setdefault(identifier, []).append(value)
    for values in result.values():
        values.sort(key=lambda item: int(item["revision"]))
        if [item["revision"] for item in values] != list(range(1, len(values) + 1)):
            raise ValueError("Workstream history revision chain is invalid")
    return result


def inspect_workstream_history(project_root: Path) -> dict[str, Any]:
    root = history_storage_root(project_root)
    histories = _read_history(root)
    records = [dict(values[-1]) for _, values in sorted(histories.items())]
    _schema, schema_hash = _strict_schema()
    kinds = Counter(item["historical_state"]["record_kind"] for item in records)
    lifecycles = Counter(item["historical_state"]["observed_lifecycle_phase"] for item in records)
    legacy = _legacy_draft_inventory(root) if root.exists() else {
        "record_count": 0, "aggregate_sha256": hashlib.sha256().hexdigest(),
        "storage_ref": "git-common:orrery/workstream-history-index-v1/records", "accepted_as_strict": False,
    }
    return {
        "schema_version": 1, "contract_type": "workstream-history-index-inspection",
        "status": "ready" if histories else "unavailable", "records": records,
        "counts": {
            "records": len(records), "revisions": sum(len(values) for values in histories.values()),
            "closed_workstreams": kinds["closed-workstream"], "retired_sessions": kinds["retired-session"],
            "observed_lifecycle": dict(sorted(lifecycles.items())),
        },
        "schema_ref": "project_orrery_core/schema/workstream-history-index-v1.json", "schema_sha256": schema_hash,
        "legacy_draft": legacy, "storage": "git-common-private-append-only-strict",
        "storage_ref": "git-common:orrery/workstream-history-index-v1/strict-records",
        "read_only": True, "writes_performed": False, "network_performed": False, "execution_capability": False,
    }


def _accepted_classification(project_root: Path, workstream_id: str, session: Mapping[str, Any], context: Mapping[str, Any] | None = None) -> dict[str, Any]:
    if context is None:
        from .workstream_program_hierarchy import inspect_program_hierarchy
        from .workstream_relation_capture import inspect_task_series
        memberships = {str(item["workstream_id"]): item for item in inspect_program_hierarchy(project_root)["memberships"]}
        series_items = {str(item["workstream_id"]): item for item in inspect_task_series(project_root)["items"]}
    else:
        memberships, series_items = context["memberships"], context["series"]
    membership, series = memberships.get(workstream_id), series_items.get(workstream_id)
    primary = session.get("primary_subsystem_id")
    if not isinstance(primary, str) or not _SAFE_ID.fullmatch(primary):
        primary = None
    return {
        "primary_subsystem_id": primary,
        "program_path": list(membership["group_path"]) if membership else [],
        "series_id": str(series["series_id"]) if series else None,
        "series_order": int(series["series_order"]) if series else None,
    }


def _legacy_archive_envelope(project_root: Path, *, archive_date: str, entry_name: str, session: Mapping[str, Any]) -> dict[str, str]:
    try:
        dt.date.fromisoformat(archive_date)
    except ValueError as exc:
        raise ValueError("legacy archive date is invalid") from exc
    branch_ref = session.get("branch")
    if not isinstance(branch_ref, str) or not _BRANCH.fullmatch(branch_ref):
        raise ValueError("legacy archive branch ref is invalid")
    entry_slug, separator, head_prefix = entry_name.rpartition("-")
    expected_slugs = {branch_ref.removeprefix("refs/heads/").replace("/", "-"), branch_ref.removeprefix("refs/heads/").replace("/", "_")}
    if not separator or entry_slug not in expected_slugs or not (8 <= len(head_prefix) <= 40):
        raise ValueError("legacy archive entry does not bind its branch identity")
    completed = subprocess.run(
        ["git", "-C", str(project_root), "rev-parse", "--verify", f"{head_prefix}^{{commit}}"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"}, **no_window_options(),
    )
    final_head = completed.stdout.strip().lower()
    if completed.returncode or not _OID.fullmatch(final_head) or not final_head.startswith(head_prefix.lower()):
        raise ValueError("legacy archive retirement HEAD is not an exact local commit")
    return {"branch_ref": branch_ref, "final_head_oid": final_head, "archive_day": f"{archive_date}T00:00:00Z"}


def _captured_at(session: Mapping[str, Any], archive_day: str) -> str:
    transition = session.get("last_transition")
    candidate = transition.get("occurred_at") if isinstance(transition, Mapping) else None
    try:
        return _timestamp(candidate, "history captured_at")
    except (TypeError, ValueError):
        return archive_day


def _lineage_summary(session: Mapping[str, Any]) -> dict[str, Any] | None:
    lineage = session.get("lineage")
    if not isinstance(lineage, Mapping):
        return None
    if lineage.get("status") not in _LINEAGE_STATUSES:
        raise ValueError("legacy archive lineage status is invalid")
    return {key: lineage.get(key) for key in ("status", "base_workstream_id", "task_base_oid", "validated_head")}


def _summary_from_archive(project_root: Path, parsed: Mapping[str, Any], *, archive_date: str, entry_name: str, migration_context: Mapping[str, Any], revision: int) -> dict[str, Any]:
    session, workstream_id = parsed["session"], str(parsed["workstream_id"])
    _identifier(workstream_id, "legacy archive workstream_id")
    envelope = _legacy_archive_envelope(project_root, archive_date=archive_date, entry_name=entry_name, session=session)
    lifecycle, runtime, reason = session.get("lifecycle_phase"), session.get("runtime_condition"), session.get("closure_reason")
    if lifecycle not in _LIFECYCLES or runtime not in _RUNTIMES:
        raise ValueError("legacy archive lifecycle/runtime is outside strict schema")
    if lifecycle == "closed" and reason not in _CLOSURE_REASONS:
        raise ValueError("closed legacy archive lacks a valid closure reason")
    if lifecycle != "closed":
        reason = None
    classification = _accepted_classification(project_root, workstream_id, session, migration_context)
    series_item = migration_context["series"].get(workstream_id)
    validation_refs = sorted({
        str(item).replace("\\", "/") for item in session.get("governing_docs", [])
        if isinstance(item, str) and item.replace("\\", "/").startswith("docs/validation/")
    })
    archive_evidence_hash = _digest({"archive_date": archive_date, "entry_name": entry_name, "session_semantic_hash": parsed["semantic_hash"]})
    record = {
        "schema_version": 1, "contract_type": HISTORY_CONTRACT, "workstream_id": workstream_id,
        "display": {"task_code": str(series_item["task_code"]) if series_item else None, "label": workstream_id},
        "classification": classification,
        "historical_state": {
            "record_kind": "closed-workstream" if lifecycle == "closed" else "retired-session",
            "observed_lifecycle_phase": lifecycle, "runtime_condition": runtime, "closure_reason": reason,
            "captured_at": _captured_at(session, envelope["archive_day"]),
        },
        "git": {"final_head_oid": envelope["final_head_oid"], "branch_ref": envelope["branch_ref"]},
        "lineage": _lineage_summary(session),
        "references": {
            "validation_refs": validation_refs,
            "relation_ids": list(migration_context["relation_ids"].get(workstream_id, [])),
            "source_evidence_ids": [f"retired-session-archive:sha256:{archive_evidence_hash}"],
        },
        "visibility": "git-private-local-only", "revision": revision,
    }
    validate_history_record(record)
    return record


def _migration_context(project_root: Path) -> dict[str, Any]:
    from .workstream_program_hierarchy import inspect_program_hierarchy
    from .workstream_relation_capture import inspect_task_series
    from .workstream_relations import load_relation_history
    relation_ids: dict[str, set[str]] = {}
    for item in load_relation_history(project_root)["current_records"]:
        for endpoint in (item["source_workstream_id"], item["target_workstream_id"]):
            relation_ids.setdefault(str(endpoint), set()).add(str(item["relation_id"]))
    return {
        "relation_ids": {key: sorted(value) for key, value in relation_ids.items()},
        "memberships": {str(item["workstream_id"]): item for item in inspect_program_hierarchy(project_root)["memberships"]},
        "series": {str(item["workstream_id"]): item for item in inspect_task_series(project_root)["items"]},
    }


def preview_legacy_history_migration(project_root: Path) -> dict[str, Any]:
    """Recompute a zero-write strict repair preview from preserved archives."""
    from . import workstream_relations as relations
    root, storage = Path(project_root).resolve(), history_storage_root(project_root)
    existing, context = _read_history(storage), _migration_context(root)
    candidates: list[dict[str, Any]] = []
    excluded: list[dict[str, str]] = []
    accounted: list[dict[str, str]] = []
    seen: set[str] = set()
    lifecycle_counts: Counter[str] = Counter(); kind_counts: Counter[str] = Counter()
    inventory_records = valid_records = 0
    for archive_date, entry_name, _path, content in relations._archive_session_files(root):
        inventory_records += 1; workstream_id = "unknown"
        try:
            session = relations._decode_archive_session(content)
            workstream_id = str(session.get("workstream_id", "unknown")); prior = existing.get(workstream_id, [])
            record = _summary_from_archive(
                root, {"workstream_id": workstream_id, "session": session, "semantic_hash": _digest(session)},
                archive_date=archive_date, entry_name=entry_name, migration_context=context, revision=len(prior) + 1,
            )
        except ValueError as exc:
            excluded.append({"archive_ref": f"retired-session:{archive_date}:{hashlib.sha256(entry_name.encode()).hexdigest()[:16]}", "workstream_id": workstream_id, "reason_code": str(exc)})
            continue
        valid_records += 1
        if workstream_id in seen:
            excluded.append({"archive_ref": f"retired-session:{archive_date}:{hashlib.sha256(entry_name.encode()).hexdigest()[:16]}", "workstream_id": workstream_id, "reason_code": "duplicate-workstream-identity"})
            continue
        seen.add(workstream_id)
        lifecycle_counts[record["historical_state"]["observed_lifecycle_phase"]] += 1
        kind_counts[record["historical_state"]["record_kind"]] += 1
        if prior and {k: v for k, v in prior[-1].items() if k != "revision"} == {k: v for k, v in record.items() if k != "revision"}:
            accounted.append({"workstream_id": workstream_id, "reason_code": "strict-record-current"}); continue
        candidates.append(record)
    candidates.sort(key=lambda item: (item["historical_state"]["captured_at"], item["workstream_id"]))
    excluded.sort(key=lambda item: (item["workstream_id"], item["archive_ref"], item["reason_code"])); accounted.sort(key=lambda item: item["workstream_id"])
    _schema, schema_hash = _strict_schema()
    legacy = _legacy_draft_inventory(storage) if storage.exists() else {"record_count": 0, "aggregate_sha256": hashlib.sha256().hexdigest(), "storage_ref": "git-common:orrery/workstream-history-index-v1/records", "accepted_as_strict": False}
    return {
        "schema_version": 1, "contract_type": "workstream-history-strict-repair-preview", "schema_sha256": schema_hash,
        "candidates": candidates, "excluded_records": excluded, "accounted_records": accounted, "legacy_draft": legacy,
        "counts": {
            "archive_records": inventory_records, "valid_archive_records": valid_records, "unique_archive_workstreams": len(seen),
            "already_strict": len(accounted), "candidates": len(candidates), "excluded": len(excluded),
            "record_kind": dict(sorted(kind_counts.items())), "observed_lifecycle": dict(sorted(lifecycle_counts.items())),
        },
        "read_only": True, "writes_performed": False, "network_performed": False,
        "archives_changed": False, "relations_changed": False, "legacy_draft_changed": False,
    }


def _ensure_real_directory(path: Path) -> None:
    if path.exists() and (_unsafe(path) or not path.is_dir()):
        raise ValueError("Workstream history write target is unsafe")
    path.mkdir(parents=True, exist_ok=True)


def _exclusive_write(path: Path, payload: bytes) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
    try:
        os.write(descriptor, payload); os.fsync(descriptor)
    finally:
        os.close(descriptor)


def apply_legacy_history_migration(project_root: Path, *, expected_preview_hash: str) -> dict[str, Any]:
    """Append one hash-bound strict repair without touching draft/archive bytes."""
    root = Path(project_root).resolve(); preview = preview_legacy_history_migration(root); preview_hash = _digest(preview)
    if expected_preview_hash != preview_hash:
        raise ValueError("Workstream history strict repair preview hash drifted")
    storage = history_storage_root(root); _validate_storage_boundary(storage)
    legacy_before = _legacy_draft_inventory(storage) if storage.exists() else preview["legacy_draft"]
    strict_root = storage / "strict-records"
    for ancestor in (storage.parent, storage, strict_root):
        _ensure_real_directory(ancestor)
    written: list[dict[str, str]] = []
    for record in preview["candidates"]:
        destination_dir = strict_root / record["workstream_id"]; _ensure_real_directory(destination_dir)
        record_hash = _digest(record); destination = destination_dir / f"{record['revision']}-{record_hash}.json"
        payload = json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        if len(payload) > MAX_RECORD_BYTES:
            raise ValueError("Workstream history record exceeds size limit")
        _exclusive_write(destination, payload)
        written.append({"workstream_id": record["workstream_id"], "record_sha256": record_hash, "storage_ref": f"strict-records/{record['workstream_id']}/{destination.name}"})
    legacy_after = _legacy_draft_inventory(storage)
    if legacy_after != legacy_before:
        raise ValueError("legacy Workstream history draft bytes changed during strict repair")
    inspection = inspect_workstream_history(root)
    receipt = {
        "schema_version": 1, "contract_type": "workstream-history-strict-repair-receipt",
        "preview_hash": preview_hash, "schema_sha256": preview["schema_sha256"], "written_records": written,
        "legacy_draft_before": legacy_before, "legacy_draft_after": legacy_after,
        "history_snapshot_ready": preview["counts"]["excluded"] == 0 and inspection["counts"]["records"] >= preview["counts"]["unique_archive_workstreams"],
        "classification_counts": {"record_kind": preview["counts"]["record_kind"], "observed_lifecycle": preview["counts"]["observed_lifecycle"]},
        "rollback": {
            "strategy": "remove-only-repair-created-strict-records-after-hash-verification",
            "created_storage_refs": [item["storage_ref"] for item in written], "legacy_draft_remains_preserved": True,
        },
        "archives_changed": False, "relations_changed": False, "legacy_draft_changed": False,
        "writes_performed": bool(written), "inspection_hash": _digest(inspection),
        "recorded_at": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    receipts = storage / "repair-receipts"; _ensure_real_directory(receipts)
    _exclusive_write(receipts / f"strict-schema-{preview_hash}.json", json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n")
    return receipt


def build_verified_closure_snapshot(
    project_root: Path, *, session: Mapping[str, Any], source_evidence_id: str,
    source_evidence_hash: str, closed_at: str, validation_refs: Sequence[str] = (), relation_ids: Sequence[str] = (),
) -> dict[str, Any]:
    """Build, but do not write, the strict result required before cleanup."""
    if (
        session.get("lifecycle_phase") != "closed" or session.get("runtime_condition") != "offline"
        or session.get("evidence_freshness") != "current" or session.get("closure_reason") not in _CLOSURE_REASONS
    ):
        raise ValueError("history snapshot requires verified closed/offline/current session evidence")
    if not _HASH.fullmatch(str(source_evidence_hash)):
        raise ValueError("history source evidence hash is invalid")
    workstream_id = str(_identifier(session.get("workstream_id"), "history workstream_id"))
    record = {
        "schema_version": 1, "contract_type": HISTORY_CONTRACT, "workstream_id": workstream_id,
        "display": {"task_code": None, "label": workstream_id},
        "classification": _accepted_classification(Path(project_root), workstream_id, session),
        "historical_state": {
            "record_kind": "closed-workstream", "observed_lifecycle_phase": "closed", "runtime_condition": "offline",
            "closure_reason": session["closure_reason"], "captured_at": _timestamp(closed_at, "history closed_at"),
        },
        "git": {"final_head_oid": session["head"], "branch_ref": session["branch"]},
        "lineage": _lineage_summary(session) if isinstance(session.get("lineage"), Mapping) else None,
        "references": {
            "validation_refs": sorted({_safe_ref(item, "validation ref") for item in validation_refs}),
            "relation_ids": sorted({_safe_ref(item, "relation id") for item in relation_ids}),
            "source_evidence_ids": [_safe_ref(source_evidence_id, "source evidence id")],
        },
        "visibility": "git-private-local-only", "revision": 1,
    }
    validate_history_record(record)
    return {"schema_version": 1, "contract_type": "workstream-history-snapshot-readiness", "history_snapshot_ready": True, "record": record, "record_hash": _digest(record), "read_only": True, "writes_performed": False}


def preservation_storage_root(project_root: Path) -> Path:
    """Independent private namespace; never reuse a legacy archive directory."""
    root = history_storage_root(project_root).with_name("workstream-preservation-v1")
    for path in (root.parent, root):
        if os.path.lexists(path) and (not path.is_dir() or _unsafe(path)):
            raise ValueError("unsafe preservation storage")
    return root


def validate_preservation_event(event: Mapping[str, Any]) -> None:
    schema = json.loads((Path(__file__).with_name("schema") / "workstream-preservation-v1.json").read_text(encoding="utf-8"))
    _preservation_shape(event, schema, schema)
    _identity_privacy(event)
    if len(_canonical(event)) > MAX_RECORD_BYTES:
        raise ValueError("preservation size limit")
    if event["event_sha256"] != _digest({k: v for k, v in event.items() if k != "event_sha256"}):
        raise ValueError("preservation hash mismatch")
    if event["operation_key"] != _digest({"workstream_id": event["workstream_id"], "binding": event["binding"]}):
        raise ValueError("preservation operation binding mismatch")
    snapshot = event["snapshot"]
    required_phase = {"integration": "integrated", "closed-transition": "closed"}.get(event["binding"]["trigger"])
    if required_phase is not None and snapshot["lifecycle_phase"] != required_phase:
        raise ValueError("preservation trigger lifecycle mismatch")
    if snapshot["lifecycle_phase"] == "closed" and snapshot["closure_reason"] not in _CLOSURE_REASONS:
        raise ValueError("preservation closed reason missing")
    for reference in snapshot["validation_refs"]:
        _safe_ref(reference, "preservation validation ref")
    seen = set()
    for edge in snapshot["mechanical_lineage"]:
        if event["workstream_id"] not in (edge["source_workstream_id"], edge["target_workstream_id"]):
            raise ValueError("preservation unrelated lineage")
        own_head = edge["source_head_oid"] if event["workstream_id"] == edge["source_workstream_id"] else edge["target_head_oid"]
        if own_head != event["binding"]["head_oid"]:
            raise ValueError("preservation lineage source version mismatch")
        if edge["source_workstream_id"] == edge["target_workstream_id"]:
            raise ValueError("preservation self lineage")
        for reference in edge["source_refs"]:
            _safe_ref(reference, "preservation lineage ref")
        body = {k: v for k, v in edge.items() if k != "evidence_sha256"}
        if edge["evidence_sha256"] != _digest(body):
            raise ValueError("preservation lineage hash mismatch")
        if edge["status"] == "verified" and (not all(edge[k] for k in ("task_base_oid", "source_head_oid", "target_head_oid"))
                or edge["target_head_oid"] != edge["task_base_oid"]):
            raise ValueError("preservation verified lineage lacks exact versions")
        key = (edge["source_workstream_id"], edge["target_workstream_id"])
        if key in seen:
            raise ValueError("ambiguous preservation lineage")
        seen.add(key)
    _preservation_acyclic(seen)
    native_refs = [(r["relation_id"], r["revision"]) for r in snapshot["native_relation_refs"]]
    if len(set(native_refs)) != len(native_refs):
        raise ValueError("ambiguous preservation native references")


def _preservation_acyclic(edges: Any) -> None:
    parents = {}
    for source, target in edges:
        parents.setdefault(source, set()).add(target)
    visiting, visited = set(), set()
    def visit(node: str) -> None:
        if node in visiting:
            raise ValueError("preservation lineage cycle")
        if node in visited:
            return
        visiting.add(node)
        for parent in parents.get(node, ()):
            visit(parent)
        visiting.remove(node)
        visited.add(node)
    for node in parents:
        visit(node)


def _preservation_shape(value: Any, rule: Mapping[str, Any], schema: Mapping[str, Any]) -> None:
    # The new schema uses anyOf. Do not change the old identity contract checker.
    if "$ref" in rule:
        return _preservation_shape(value, schema["$defs"][rule["$ref"].split("/")[-1]], schema)
    if "anyOf" in rule:
        for choice in rule["anyOf"]:
            try:
                _preservation_shape(value, choice, schema)
                return
            except ValueError:
                pass
        raise ValueError("preservation union mismatch")
    shallow = {k: v for k, v in rule.items() if k not in {"properties", "items"}}
    if rule.get("type") == "object":
        shallow["properties"] = {k: {} for k in rule.get("properties", {})}
    _identity_schema_check(value, shallow, schema)
    if isinstance(value, dict):
        for key, child in rule.get("properties", {}).items():
            if key in value:
                _preservation_shape(value[key], child, schema)
    if isinstance(value, list):
        for item in value:
            _preservation_shape(item, rule.get("items", {}), schema)


def _preservation_directory(project_root: Path, workstream_id: str) -> Path:
    # Hash IDs so schema-valid ':' and reserved device names never become paths.
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:@-]{0,127}", workstream_id):
        raise ValueError("invalid preservation identity")
    directory = preservation_storage_root(project_root) / _digest(workstream_id)
    if os.path.lexists(directory) and (not directory.is_dir() or _unsafe(directory)):
        raise ValueError("unsafe preservation identity directory")
    return directory


def _read_preservation(directory: Path, workstream_id: str | None = None) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    operations: dict[str, dict[str, Any]] = {}
    operation_ids: dict[tuple[str, str], str] = {}
    if not directory.exists():
        return events
    if _unsafe(directory) or not directory.is_dir():
        raise ValueError("unsafe preservation directory")
    files = []
    for count, path in enumerate(directory.iterdir(), 1):
        if count > MAX_RECORDS * 2 or _unsafe(path) or not path.is_file():
            raise ValueError("unsafe preservation entry")
        if path.name == ".writer.lock" or (path.name.startswith(".pending-") and path.suffix == ".tmp"):
            continue
        match = _STRICT_RECORD_FILE.fullmatch(path.name)
        if not match:
            raise ValueError("unexpected preservation entry")
        files.append((int(match[1]), match[2], path))
    for revision, digest, path in sorted(files):
        if len(events) >= MAX_RECORDS or path.stat().st_size > MAX_RECORD_BYTES:
            raise ValueError("preservation limit")
        with path.open("rb") as stream:
            raw = stream.read(MAX_RECORD_BYTES + 1)
        if len(raw) > MAX_RECORD_BYTES:
            raise ValueError("preservation size limit")
        event = json.loads(raw, object_pairs_hook=_identity_object)
        validate_preservation_event(event)
        workstream_id = workstream_id or event["workstream_id"]
        if (event["workstream_id"] != workstream_id or directory.name != _digest(workstream_id)
                or revision != len(events) + 1 or event["revision"] != revision
                or event["event_sha256"] != digest
                or event["previous_event_sha256"] != (events[-1]["event_sha256"] if events else None)):
            raise ValueError("broken preservation chain")
        old = operations.get(event["operation_key"])
        identity = (event["binding"]["trigger"], event["binding"]["operation_id"])
        if identity in operation_ids and operation_ids[identity] != event["operation_key"]:
            raise ValueError("ambiguous preservation operation")
        operation_ids[identity] = event["operation_key"]
        if old is None:
            if event["phase"] != "prepared":
                raise ValueError("preservation missing prepare")
        elif (old["phase"] == "committed" or event["phase"] not in {"committed", "failed"}
              or any(event[k] != old[k] for k in ("binding", "snapshot", "recorded_at"))):
            raise ValueError("invalid preservation phase transition")
        operations[event["operation_key"]] = event
        events.append(event)
    return events


def find_preservation(project_root: Path, workstream_id: str, trigger: str, operation_id: str) -> dict[str, Any] | None:
    matches = [e for e in _read_preservation(_preservation_directory(project_root, workstream_id), workstream_id)
               if e["binding"]["trigger"] == trigger and e["binding"]["operation_id"] == operation_id]
    if len({e["operation_key"] for e in matches}) > 1:
        raise ValueError("ambiguous preservation operation")
    return matches[-1] if matches else None


def _append_preservation(project_root: Path, event: Mapping[str, Any], *, expected_revision: int,
                         expected_previous: str | None) -> dict[str, Any]:
    directory = _preservation_directory(project_root, str(event["workstream_id"]))
    for path in (directory.parent.parent, directory.parent, directory):
        if os.path.lexists(path) and (not path.is_dir() or _unsafe(path)):
            raise ValueError("unsafe preservation storage")
        path.mkdir(exist_ok=True)
    lock = directory / ".writer.lock"
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError("preservation writer locked") from exc
    temporary = None
    try:
        current = _read_preservation(directory, str(event["workstream_id"]))
        for old in current:
            if old["operation_key"] == event["operation_key"] and old["phase"] == event["phase"]:
                if any(old[k] != event[k] for k in ("binding", "snapshot", "recorded_at")):
                    raise ValueError("preservation idempotency conflict")
                return old
        if len(current) != expected_revision or (current[-1]["event_sha256"] if current else None) != expected_previous:
            raise ValueError("preservation CAS conflict")
        if len(current) >= MAX_RECORDS:
            raise ValueError("preservation event count limit")
        material = {**event, "revision": expected_revision + 1, "previous_event_sha256": expected_previous}
        material["event_sha256"] = _digest({k: v for k, v in material.items() if k != "event_sha256"})
        validate_preservation_event(material)
        if any(e["binding"]["trigger"] == material["binding"]["trigger"]
               and e["binding"]["operation_id"] == material["binding"]["operation_id"]
               and e["operation_key"] != material["operation_key"] for e in current):
            raise ValueError("preservation operation binding conflict")
        old = next((e for e in reversed(current) if e["operation_key"] == material["operation_key"]), None)
        latest = {e["operation_key"]: e for e in current}
        if material["phase"] == "prepared" and any(e["phase"] != "committed" for e in latest.values()):
            raise ValueError("preservation pending operation requires recovery")
        if ((old is None and material["phase"] != "prepared") or
                (old and (old["phase"] == "committed" or material["phase"] not in {"committed", "failed"}
                 or any(old[k] != material[k] for k in ("binding", "snapshot", "recorded_at"))))):
            raise ValueError("invalid preservation phase transition")
        fd, name = tempfile.mkstemp(prefix=".pending-", suffix=".tmp", dir=directory)
        temporary = Path(name)
        with os.fdopen(fd, "wb") as stream:
            stream.write(_canonical(material)); stream.flush(); os.fsync(stream.fileno())
        os.link(temporary, directory / f"{material['revision']}-{material['event_sha256']}.json")
        return material
    finally:
        try:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        finally:
            os.close(descriptor)
            lock.unlink()


def inspect_preservations(project_root: Path) -> dict[str, Any]:
    """Strict committed evidence only; no Git re-verification of removed trees."""
    from .workstream_relations import load_relation_history
    root = preservation_storage_root(project_root)
    records = []
    if root.exists():
        for count, directory in enumerate(sorted(root.iterdir()), 1):
            if count > MAX_RECORDS or not _HASH.fullmatch(directory.name):
                raise ValueError("invalid preservation inventory")
            events = _read_preservation(directory)
            latest = {}
            for event in events:
                latest[event["operation_key"]] = event
            records.extend(event for event in latest.values() if event["phase"] == "committed")
    native = load_relation_history(project_root)
    native_events = {(e["relation_id"], e["revision"]): e for h in native["histories"] for e in h["events"]}
    for event in records:
        for ref in event["snapshot"]["native_relation_refs"]:
            target = native_events.get((ref["relation_id"], ref["revision"]))
            if target is None or _digest(target) != ref["event_sha256"]:
                raise ValueError("preservation native exact reference unavailable")
    return {"records": records, "writes_performed": False, "execution_capability": False}


def _preservation_metadata(project_root: Path, entries: Sequence[Mapping[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """One bounded local metadata pass, not a status/provider scan per peer.

    Git's common worktrees/<id>/gitdir backlinks locate private sessions without
    running rev-parse/status in every checkout. These bytes route inspection;
    only the selected endpoints' actual inspection can establish evidence.
    """
    if len(entries) > MAX_RECORDS:
        raise ValueError("preservation metadata entry limit")
    common = history_storage_root(project_root).parent.parent
    def path_key(path: Path) -> str:
        return os.path.normcase(os.path.realpath(path))
    registered = {path_key(Path(str(e["worktree"]))): Path(str(e["worktree"])) for e in entries}
    candidates = []
    # The primary checkout has no common/worktrees backlink.
    for path in registered.values():
        if path_key(path / ".git") == path_key(common):
            candidates.append((path, common))
    directory = common / "worktrees"
    if directory.exists():
        if _unsafe(directory) or not directory.is_dir():
            raise ValueError("unsafe preservation metadata directory")
        for count, admin in enumerate(directory.iterdir(), 1):
            if count > MAX_RECORDS:
                raise ValueError("preservation metadata entry limit")
            backlink = admin / "gitdir"
            try:
                if _unsafe(admin) or not admin.is_dir() or _unsafe(backlink) or not backlink.is_file():
                    continue
                with backlink.open("rb") as stream:
                    raw = stream.read(4097)
                if len(raw) > 4096:
                    continue
                gitfile = Path(raw.decode("utf-8").strip())
                if not gitfile.is_absolute():
                    gitfile = admin / gitfile
                path = registered.get(path_key(gitfile.parent))
                if path is not None and gitfile.name == ".git":
                    candidates.append((path, admin))
            except (OSError, UnicodeError, ValueError):
                continue  # An unreadable unrelated peer is not a global veto.
    index: dict[str, list[dict[str, Any]]] = {}
    for path, admin in candidates:
        session_path = admin / "orrery" / "worktree.json"
        try:
            if not path.is_dir() or _unsafe(session_path.parent) or _unsafe(session_path) or not session_path.is_file():
                continue
            with session_path.open("rb") as stream:
                raw = stream.read(MAX_RECORD_BYTES + 1)
            if len(raw) > MAX_RECORD_BYTES:
                continue
            value = json.loads(raw, object_pairs_hook=_identity_object)
            if not isinstance(value, dict) or not isinstance(value.get("workstream_id"), str):
                continue
            lineage = value.get("lineage")
            routing = {"workstream_id": value["workstream_id"], "head": value.get("head"), "branch": value.get("branch"),
                       "lineage": {"base_workstream_id": lineage.get("base_workstream_id") if isinstance(lineage, Mapping) else None}}
            index.setdefault(value["workstream_id"], []).append({"path": path, "record": routing, "session_sha256": _digest(value)})
        except (OSError, UnicodeError, ValueError, RecursionError):
            continue
    return index


def _preservation_endpoints(project_root: Path, workstream_id: str) -> dict[str, list[dict[str, Any]]]:
    from .collaboration import _worktree_records, inspect_worktree_status
    entries = _worktree_records(project_root)
    index = _preservation_metadata(project_root, entries)
    def parent(record: Mapping[str, Any]) -> str | None:
        lineage = record.get("lineage")
        value = lineage.get("base_workstream_id") if isinstance(lineage, Mapping) else None
        return value if isinstance(value, str) and value else None
    own = index.get(workstream_id, [])
    if len(own) != 1 or os.path.normcase(os.path.realpath(own[0]["path"])) != os.path.normcase(os.path.realpath(project_root)):
        raise ValueError("ambiguous or unavailable preservation source identity")
    selected = {workstream_id}
    if parent(own[0]["record"]):
        selected.add(parent(own[0]["record"]))
    selected.update(identifier for identifier, records in index.items()
                    if any(parent(item["record"]) == workstream_id for item in records))
    if len(selected) > 65:  # At most 64 preserved incident lineages plus self.
        raise ValueError("preservation related endpoint limit")
    # Walk only selected endpoints' parent chains in the lightweight index.
    # Ancestors can expose a relevant cycle, but do not trigger expensive status
    # checks unless they are an actual endpoint of this preservation operation.
    checked = set()
    for identifier in selected:
        chain = set()
        while identifier is not None and identifier not in checked:
            if identifier in chain:
                raise ValueError("preservation related lineage cycle")
            chain.add(identifier)
            records = index.get(identifier, [])
            if len(records) > 1:
                raise ValueError("ambiguous preservation related identity")
            identifier = parent(records[0]["record"]) if records else None
        checked.update(chain)
    live = {}
    for identifier in sorted(selected):
        records = index.get(identifier, [])
        if not records:
            continue  # Missing parent stays Unknown or uses exact retained evidence.
        metadata = records[0]
        status = inspect_worktree_status(metadata["path"], worktree_records=entries)
        actual = status["session"].get("record")
        if (_digest(actual) != metadata["session_sha256"] or status["identity"]["head"] != actual.get("head")
                or status["identity"]["branch"] != actual.get("branch")):
            raise ValueError("preservation related endpoint version drift")
        live[identifier] = [status]
    return live


def _preservation_snapshot(project_root: Path, session: Mapping[str, Any],
                           validation_refs: Sequence[str]) -> dict[str, Any]:
    from .worktree_participation import integration_stale_parent_session_is_current
    from .workstream_relations import load_relation_history, project_legacy_session_relation
    workstream_id = str(session["workstream_id"])
    live = _preservation_endpoints(project_root, workstream_id)
    def state(status: Mapping[str, Any]) -> str:
        if integration_stale_parent_session_is_current(identity=status["identity"], session=status["session"]["record"],
                session_state=status["session"]["state"]):
            return "current"
        return str(status["session"]["state"])
    lineage = {}
    for source_id, statuses in live.items():
        if len(statuses) != 1:
            continue
        status = statuses[0]; source = status["session"]["record"]
        declaration = source.get("lineage")
        if not isinstance(declaration, Mapping) or not declaration.get("base_workstream_id"):
            continue
        parent_id = str(declaration["base_workstream_id"])
        if workstream_id not in (source_id, parent_id) or source_id == parent_id:
            continue
        parents = live.get(parent_id, [])
        parent_status = parents[0] if len(parents) == 1 else None
        projection = project_legacy_session_relation(source, session_state=state(status),
            parent_session=parent_status["session"]["record"] if parent_status else None,
            parent_state=state(parent_status) if parent_status else "unknown", project_root=project_root)
        evidence = projection["evidence"]
        edge = {"source_workstream_id": source_id, "target_workstream_id": parent_id,
                "task_base_oid": evidence.get("task_base_oid"), "source_head_oid": evidence.get("source_head_oid"),
                "target_head_oid": parent_status["session"]["record"]["head"] if parent_status else None,
                "status": "verified" if declaration.get("status") == "current" and evidence["status"] == "confirmed" else "unknown",
                "source_refs": ["session-sha256:" + _digest(source)] +
                    (["session-sha256:" + _digest(parent_status["session"]["record"])] if parent_status else [])}
        edge["evidence_sha256"] = _digest(edge)
        lineage[(source_id, parent_id)] = edge
    # Once a parent is gone, preserve prior exact verification, never infer it.
    retained_validation_refs = set(validation_refs)
    for event in inspect_preservations(project_root)["records"]:
        if event["workstream_id"] == workstream_id and event["binding"]["head_oid"] == session["head"]:
            retained_validation_refs.update(event["snapshot"]["validation_refs"])
        for edge in event["snapshot"]["mechanical_lineage"]:
            endpoint_oid = edge["source_head_oid"] if edge["source_workstream_id"] == workstream_id else edge["target_head_oid"]
            if workstream_id not in (edge["source_workstream_id"], edge["target_workstream_id"]) or endpoint_oid != session["head"]:
                continue
            key = (edge["source_workstream_id"], edge["target_workstream_id"])
            current = lineage.get(key)
            if edge["status"] == "verified" and (current is None or
                    (current["source_head_oid"] == edge["source_head_oid"]
                     and current["task_base_oid"] == edge["task_base_oid"]
                     and not live.get(edge["target_workstream_id"]))):
                lineage[key] = edge
    native = load_relation_history(project_root)
    refs = [{"relation_id": event["relation_id"], "revision": event["revision"], "event_sha256": _digest(event)}
            for history in native["histories"] for event in history["events"]
            if workstream_id in (event["source_workstream_id"], event["target_workstream_id"])]
    # The older identity namespace supports fewer ID characters than the new
    # hashed namespace. Its absence must not rename an otherwise valid identity.
    identity = inspect_workstream_identity(project_root, workstream_id) if _SAFE_ID.fullmatch(workstream_id) else {"status": "unavailable", "events": []}
    if identity["status"] == "degraded":
        raise ValueError("preservation identity evidence degraded")
    label = identity["events"][0]["payload"]["label"] if identity["events"] else workstream_id
    from .workstream_relation_capture import inspect_task_series
    series = [s for s in inspect_task_series(project_root)["items"] if s["workstream_id"] == workstream_id]
    task_code = series[0].get("task_code") if len(series) == 1 else None
    return {"lifecycle_phase": session["lifecycle_phase"], "runtime_condition": session["runtime_condition"],
            "closure_reason": session.get("closure_reason"), "task_code": task_code, "label": label,
            "primary_subsystem_id": session.get("primary_subsystem_id"), "branch_ref": session["branch"],
            "validation_refs": sorted(retained_validation_refs), "mechanical_lineage": list(lineage.values()),
            "native_relation_refs": refs}


def prepare_preservation(project_root: Path, *, before: Mapping[str, Any], after: Mapping[str, Any],
                         trigger: str, operation_id: str, operation_evidence: Mapping[str, Any],
                         recorded_at: str, validation_refs: Sequence[str] = ()) -> dict[str, Any]:
    """Called only after the owning action's gates; never accepts a claimed snapshot."""
    from .collaboration import inspect_worktree_status, validate_collaboration_contract
    validate_collaboration_contract(after)
    status = inspect_worktree_status(project_root)
    if status["session"].get("record") != before or status["identity"]["head"] != before["head"]:
        raise ValueError("preservation source version drift")
    if before["workstream_id"] != after["workstream_id"] or before["head"] != after["head"]:
        raise ValueError("preservation identity changed")
    binding = {"trigger": trigger, "operation_id": operation_id, "operation_evidence_sha256": _digest(operation_evidence),
               "session_sha256": _digest(after), "head_oid": after["head"]}
    old = find_preservation(project_root, str(after["workstream_id"]), trigger, operation_id)
    if old:
        if old["binding"] != binding or old["recorded_at"] != recorded_at:
            raise ValueError("preservation idempotency conflict")
        return old
    event = {"schema_version": 1, "contract_type": "workstream-preservation-event", "workstream_id": after["workstream_id"],
             "binding": binding, "phase": "prepared", "recorded_at": recorded_at,
             "snapshot": _preservation_snapshot(project_root, after, validation_refs)}
    event["operation_key"] = _digest({"workstream_id": event["workstream_id"], "binding": binding})
    events = _read_preservation(_preservation_directory(project_root, str(after["workstream_id"])))
    return _append_preservation(project_root, event, expected_revision=len(events),
                                expected_previous=events[-1]["event_sha256"] if events else None)


def commit_preservation(project_root: Path, prepared: Mapping[str, Any]) -> dict[str, Any]:
    from .collaboration import inspect_worktree_status
    current = inspect_worktree_status(project_root)
    if (current["identity"]["head"] != prepared["binding"]["head_oid"] or
            _digest(current["session"].get("record")) != prepared["binding"]["session_sha256"]):
        raise ValueError("preservation action not complete or source drifted")
    events = _read_preservation(_preservation_directory(project_root, str(prepared["workstream_id"])))
    # Revalidate native exact references before reporting persistence success.
    from .workstream_relations import load_relation_history
    native = {(e["relation_id"], e["revision"]): e for h in load_relation_history(project_root)["histories"] for e in h["events"]}
    for ref in prepared["snapshot"]["native_relation_refs"]:
        if _digest(native.get((ref["relation_id"], ref["revision"]))) != ref["event_sha256"]:
            raise ValueError("preservation native exact reference unavailable")
    committed = _append_preservation(project_root, {**prepared, "phase": "committed"}, expected_revision=len(events),
                                    expected_previous=events[-1]["event_sha256"] if events else None)
    verified = find_preservation(project_root, str(prepared["workstream_id"]),
                                 str(prepared["binding"]["trigger"]), str(prepared["binding"]["operation_id"]))
    if verified != committed or verified["phase"] != "committed":
        raise ValueError("preservation commit readback failed")
    return {"status": "committed", "history_snapshot_ready": True, "event": committed,
            "writes_performed": prepared["phase"] != "committed"}


def preservation_result(project_root: Path, prepared: Mapping[str, Any]) -> dict[str, Any]:
    """The original action may already be durable. Never conceal that partial state."""
    try:
        return commit_preservation(project_root, prepared)
    except (OSError, ValueError) as error:
        return {"status": "partial", "history_snapshot_ready": False, "reason": "history-not-ready",
                "error_type": type(error).__name__, "operation_key": prepared["operation_key"], "writes_performed": True}


def history_nodes(project_root: Path) -> list[dict[str, Any]]:
    """Project strict records into read-only Graph nodes without changing state axes."""
    nodes: list[dict[str, Any]] = []
    for record in inspect_workstream_history(project_root)["records"]:
        historical, references = record["historical_state"], record["references"]
        source_ref = references["source_evidence_ids"][0] if references["source_evidence_ids"] else "history-index:strict"
        nodes.append({
            "workstream_id": record["workstream_id"], "session_state": "current",
            "lifecycle_phase": historical["observed_lifecycle_phase"], "runtime_condition": historical["runtime_condition"],
            "evidence_freshness": "current", "head_oid": record["git"]["final_head_oid"], "scope_status": "current",
            "closure_reason": historical["closure_reason"] if historical["record_kind"] == "closed-workstream" else None,
            "primary_subsystem_id": record["classification"]["primary_subsystem_id"] or "unknown",
            "affected_subsystem_ids": [], "visibility": "git-private-local-only", "observability": "workstream-history-index",
            "source_links": [{"kind": "workstream-session", "ref": source_ref}], "origin": "workstream-history-index",
            "history_closed_at": historical["captured_at"], "history_relation_count": len(references["relation_ids"]),
            "history_record_kind": historical["record_kind"],
            "history_observed_lifecycle_phase": historical["observed_lifecycle_phase"],
            "history_observed_runtime_condition": historical["runtime_condition"],
        })
    return nodes


def _identity_schema_check(value: Any, rule: Mapping[str, Any], schema: Mapping[str, Any]) -> None:
    """Evaluate the strict bootstrap's local schema vocabulary without dependencies."""
    if "$ref" in rule:
        _identity_schema_check(value, schema["$defs"][rule["$ref"].split("/")[-1]], schema)
    if "const" in rule and (value != rule["const"] or type(value) is not type(rule["const"])):
        raise ValueError("identity schema const mismatch")
    if "enum" in rule and not any(type(value) is type(item) and value == item for item in rule["enum"]):
        raise ValueError("identity schema enum mismatch")
    kind = rule.get("type")
    types = {"object": dict, "array": list, "string": str, "integer": int, "null": type(None)}
    if kind and type(value) is not types[kind]:
        raise ValueError("identity schema type mismatch")
    if isinstance(value, dict):
        if not set(rule.get("required", [])).issubset(value):
            raise ValueError("identity schema required field missing")
        properties = rule.get("properties", {})
        if rule.get("additionalProperties") is False and set(value) - set(properties):
            raise ValueError("identity schema unknown field")
        for key, child in properties.items():
            if key in value:
                _identity_schema_check(value[key], child, schema)
    if isinstance(value, str):
        if not rule.get("minLength", 0) <= len(value) <= rule.get("maxLength", MAX_RECORD_BYTES):
            raise ValueError("identity schema text length")
        if "pattern" in rule and re.fullmatch(rule["pattern"], value) is None:
            raise ValueError("identity schema text pattern")
        if rule.get("format") == "date-time":
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})", value):
                raise ValueError("identity timestamp format")
            _timestamp(value.upper(), "identity timestamp")
    if type(value) is int and not rule.get("minimum", value) <= value <= rule.get("maximum", value):
        raise ValueError("identity schema integer bounds")
    if isinstance(value, list):
        if not rule.get("minItems", 0) <= len(value) <= rule.get("maxItems", MAX_RECORDS):
            raise ValueError("identity schema array bounds")
        if rule.get("uniqueItems") and len({_canonical(item) for item in value}) != len(value):
            raise ValueError("identity schema duplicate items")
        for item in value:
            _identity_schema_check(item, rule.get("items", {}), schema)
    for child in rule.get("allOf", []):
        _identity_schema_check(value, child, schema)
    if "oneOf" in rule:
        matches = 0
        for child in rule["oneOf"]:
            try:
                _identity_schema_check(value, child, schema)
                matches += 1
            except ValueError:
                pass
        if matches != 1:
            raise ValueError("identity schema union mismatch")
    if "if" in rule:
        try:
            _identity_schema_check(value, rule["if"], schema)
            branch = "then"
        except ValueError:
            branch = "else"
        _identity_schema_check(value, rule.get(branch, {}), schema)


def _identity_privacy(value: Any) -> None:
    _reject_forbidden_fields(value)
    if isinstance(value, dict):
        for child in value.values():
            _identity_privacy(child)
    elif isinstance(value, list):
        for child in value:
            _identity_privacy(child)
    elif isinstance(value, str):
        # No freeform body fields exist. Reject recognizable credentials and
        # absolute paths even when smuggled into the bounded display label.
        if re.search(r"(?:[A-Za-z]:[/\\]|\\\\|(?:^|\s)[/~]|-----BEGIN |\bBearer\s|\bsk-[A-Za-z0-9_-]{8,}|\b(?:password|api[_-]?key|secret|token)\s*[=:])", value, re.I):
            raise ValueError("identity value violates privacy boundary")


def validate_identity_event(event: Mapping[str, Any]) -> None:
    """Validate shape, privacy and deterministic event ID; no evidence promotion."""
    schema = json.loads((Path(__file__).with_name("schema") / "workstream-history-index-v2.json").read_text(encoding="utf-8"))
    _identity_schema_check(event, schema, schema)
    _identity_privacy(event)
    if len(_canonical(event)) > MAX_RECORD_BYTES:
        raise ValueError("identity event size limit")
    body = {key: value for key, value in event.items() if key != "event_id"}
    if event["event_id"] != "identity-event-" + _digest(body)[:24]:
        raise ValueError("identity event ID mismatch")


def _identity_directory(project_root: Path, workstream_id: str) -> Path:
    _identifier(workstream_id, "workstream_id")
    root = history_storage_root(project_root)
    _validate_storage_boundary(root)
    directory = root / "identity-events" / workstream_id
    for path in (directory.parent, directory):
        if os.path.lexists(path) and (not path.is_dir() or _unsafe(path)):
            raise ValueError("unsafe identity directory")
    return directory


def _identity_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def _inspect_identity_directory(directory: Path, workstream_id: str) -> dict[str, Any]:
    events: list[dict[str, Any]] = []
    diagnostics: list[str] = []
    previous = None
    keys: set[str] = set()
    if directory.exists():
        files = []
        for entry_count, path in enumerate(directory.iterdir(), 1):
            if entry_count > MAX_RECORDS * 2:
                diagnostics.append("directory-entry-limit")
                break
            if path.name == ".writer.lock" and path.is_file() and not _unsafe(path):
                continue  # Writer metadata is not a committed event.
            if path.name.startswith(".pending-") and path.name.endswith(".tmp"):
                continue  # Unpublished bytes are never events.
            match = _STRICT_RECORD_FILE.fullmatch(path.name)
            if not match:
                diagnostics.append("unexpected-event-entry")
                continue
            files.append((int(match[1]), match[2], path))
            if len(files) > MAX_RECORDS:
                diagnostics.append("event-count-limit")
                break
        for revision, digest, path in sorted(files):
            try:
                if _unsafe(path) or not path.is_file() or path.stat().st_size > MAX_RECORD_BYTES:
                    raise ValueError("unsafe-event-file")
                with path.open("rb") as stream:
                    raw = stream.read(MAX_RECORD_BYTES + 1)
                if len(raw) > MAX_RECORD_BYTES:
                    raise ValueError("event-size-limit")
                event = json.loads(raw, object_pairs_hook=_identity_object)
                validate_identity_event(event)
                if (event["workstream_id"] != workstream_id or revision != len(events) + 1
                        or event["revision"] != revision or event["previous_event_sha256"] != previous
                        or _digest(event) != digest or event["idempotency_key"] in keys):
                    raise ValueError("broken-event-chain")
                events.append(event)
                keys.add(event["idempotency_key"])
                previous = digest
            except (ValueError, OSError, TypeError, RecursionError):
                diagnostics.append("invalid-event-chain")
                break
    return {
        "workstream_id": workstream_id, "status": "degraded" if diagnostics else "ready" if events else "unavailable",
        "registered_v2": bool(events) and not diagnostics, "events": events,
        "revision": len(events), "last_event_sha256": previous, "diagnostics": diagnostics,
        "evidence_status": "unknown", "evidence_verified": False, "execution_capability": False,
        "read_only": True, "writes_performed": False, "network_performed": False,
    }


def inspect_workstream_identity(project_root: Path, workstream_id: str) -> dict[str, Any]:
    """Read a v2 chain, returning only a diagnostic prefix if integrity fails."""
    try:
        directory = _identity_directory(project_root, workstream_id)
        return _inspect_identity_directory(directory, workstream_id)
    except (OSError, ValueError):
        _identifier(workstream_id, "workstream_id")
        return {"workstream_id": workstream_id, "status": "degraded", "registered_v2": False,
                "events": [], "revision": 0, "last_event_sha256": None,
                "diagnostics": ["identity-storage-unavailable"], "evidence_status": "unknown",
                "evidence_verified": False, "execution_capability": False,
                "read_only": True, "writes_performed": False, "network_performed": False}


def append_workstream_identity_event(
    project_root: Path, *, workstream_id: str, expected_revision: int,
    expected_previous_event_sha256: str | None, idempotency_key: str,
    occurred_at: str, event_type: str, source_class: str,
    evidence_refs: Sequence[str], payload: Mapping[str, Any],
) -> dict[str, Any]:
    """Append one observation under a per-identity lock and exact predecessor CAS.

    Retrying requires the identical request (including timestamp and original CAS).
    A crash-retained lock fails closed; this API never steals or repairs locks.
    """
    if type(expected_revision) is not int or not 0 <= expected_revision < 999999999:
        raise ValueError("invalid expected revision")
    event = {"schema_version": 2, "contract_type": "workstream-identity-event",
             "workstream_id": workstream_id, "revision": expected_revision + 1,
             "previous_event_sha256": expected_previous_event_sha256,
             "idempotency_key": idempotency_key, "occurred_at": occurred_at,
             "event_type": event_type, "source_class": source_class,
             "evidence_refs": list(evidence_refs), "payload": dict(payload)}
    event["event_id"] = "identity-event-" + _digest(event)[:24]
    validate_identity_event(event)
    directory = _identity_directory(project_root, workstream_id)
    for path in (directory.parent.parent.parent, directory.parent.parent, directory.parent, directory):
        if os.path.lexists(path) and (not path.is_dir() or _unsafe(path)):
            raise ValueError("unsafe identity storage")
        path.mkdir(exist_ok=True)
    # Keep writer metadata inside the identity, outside the event filename
    # namespace. A schema-valid ID such as task.lock remains an ordinary sibling.
    legacy_lock = directory.parent / (workstream_id + ".lock")
    if os.path.lexists(legacy_lock) and (not legacy_lock.is_dir() or _unsafe(legacy_lock)):
        raise ValueError("legacy identity writer locked; explicit reconciliation required")
    lock = directory / ".writer.lock"
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError("identity writer locked; explicit reconciliation required") from exc
    temporary: Path | None = None
    try:
        current = _inspect_identity_directory(directory, workstream_id)
        if current["status"] == "degraded":
            raise ValueError("identity chain degraded; append refused")
        for old in current["events"]:
            if old["idempotency_key"] == idempotency_key:
                if old != event:
                    raise ValueError("identity idempotency conflict")
                return {"event": old, "event_sha256": _digest(old), "writes_performed": False}
        if current["revision"] != expected_revision or current["last_event_sha256"] != expected_previous_event_sha256:
            raise ValueError("identity CAS conflict")
        if current["revision"] >= MAX_RECORDS:
            raise ValueError("identity event count limit")
        fd, name = tempfile.mkstemp(prefix=".pending-", suffix=".tmp", dir=directory)
        temporary = Path(name)
        with os.fdopen(fd, "wb") as stream:
            stream.write(_canonical(event))
            stream.flush()
            os.fsync(stream.fileno())
        digest = _digest(event)
        # Atomic create-if-absent publication; never exposes a partially written
        # final file and never replaces another writer's revision.
        os.link(temporary, directory / f"{event['revision']}-{digest}.json")
        return {"event": event, "event_sha256": digest, "writes_performed": True}
    finally:
        try:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        finally:
            os.close(descriptor)
            lock.unlink()


def inspect_workstream_catalog(project_root: Path) -> dict[str, Any]:
    """Unify identity keys while retaining distinct v1 and v2 evidence sources."""
    diagnostics: list[str] = []
    identities: dict[str, Any] = {}
    legacy: dict[str, Any] = {}
    try:
        root = history_storage_root(project_root)
        _validate_storage_boundary(root)
        identity_root = root / "identity-events"
        if os.path.lexists(identity_root):
            if _unsafe(identity_root) or not identity_root.is_dir():
                raise ValueError("unsafe catalog")
            for entry_count, path in enumerate(identity_root.iterdir(), 1):
                if entry_count > MAX_RECORDS * 2:
                    raise ValueError("catalog entry limit")
                if path.name.endswith(".lock") and path.is_file() and not _unsafe(path):
                    diagnostics.append("legacy-identity-writer-lock")
                    continue
                if not _SAFE_ID.fullmatch(path.name) or len(identities) >= MAX_RECORDS:
                    raise ValueError("invalid catalog entry or limit")
                identities[path.name] = inspect_workstream_identity(project_root, path.name)
    except (ValueError, OSError):
        diagnostics.append("identity-catalog-degraded")
    try:
        legacy = {record["workstream_id"]: record for record in inspect_workstream_history(project_root)["records"]}
    except (ValueError, OSError):
        diagnostics.append("v1-history-degraded")
    items = []
    for identifier in sorted(set(identities) | set(legacy)):
        identity, history = identities.get(identifier), legacy.get(identifier)
        conflicts = []
        if identity and history and identity["events"]:
            registration = identity["events"][0]["payload"]
            if registration["label"] != history["display"]["label"]:
                conflicts.append("label")
            if registration["primary_subsystem_id"] != history["classification"]["primary_subsystem_id"]:
                conflicts.append("primary-subsystem")
            observations = [e["payload"] for e in identity["events"] if e["event_type"] == "status-observed"]
            if observations and (observations[-1]["lifecycle_phase"] != history["historical_state"]["observed_lifecycle_phase"]
                                 or observations[-1]["runtime_condition"] != history["historical_state"]["runtime_condition"]):
                conflicts.append("status-observation")
            if observations and observations[-1]["head_oid"] != history["git"]["final_head_oid"]:
                conflicts.append("head-observation")
        items.append({"workstream_id": identifier, "v2": identity, "v1": history,
                      "registered_v2": bool(identity and identity["registered_v2"]),
                      "sources": (["v1-history"] if history else []) + (["v2-identity"] if identity else []),
                      "source_conflicts": conflicts, "evidence_status": "unknown",
                      "execution_capability": False, "closure_authorized": False})
    degraded = bool(diagnostics) or any(item["source_conflicts"] or (item["v2"] and item["v2"]["status"] == "degraded") for item in items)
    return {"schema_version": 2, "contract_type": "workstream-identity-catalog",
            "status": "degraded" if degraded else "ready" if items else "unavailable",
            "items": items, "diagnostics": diagnostics, "read_only": True,
            "writes_performed": False, "network_performed": False, "execution_capability": False}


__all__ = [
    "validate_identity_event", "append_workstream_identity_event", "inspect_workstream_identity", "inspect_workstream_catalog",
    "HISTORY_CONTRACT", "HISTORY_SCHEMA_VERSION", "apply_legacy_history_migration", "build_verified_closure_snapshot",
    "history_nodes", "history_storage_root", "inspect_workstream_history", "preview_legacy_history_migration", "validate_history_record",
]
