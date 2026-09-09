"""Version-bound feedback ledger. Real source authentication is unsupported.

Only module-owned disposable fixtures can write in this initial implementation.
The record's source.kind never grants trust or task execution authority.
"""
from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Mapping

from .coordination_events import coordination_storage_root
from .schema import _read_schema

SCHEMA = _read_schema("feedback-coverage-v1.json")
MAX_RECORD_BYTES = 64 * 1024
MAX_RECORDS = 256
_IDENTITY = ("workstream_id", "delivery_ref", "head_oid", "scope_ref")
_FILE = re.compile(r"([0-9a-f]{64})-([0-9]{10})\.json")
_FIXTURE_TOKEN = object()


class FeedbackCoverageError(ValueError):
    """Invalid, unavailable or unsafe feedback input/storage."""


def _bytes(value: Any) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                          allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, UnicodeError, RecursionError) as exc:
        raise FeedbackCoverageError("feedback must contain JSON values") from exc


def feedback_sha256(record: Mapping[str, Any]) -> str:
    return hashlib.sha256(_bytes({k: v for k, v in record.items() if k != "event_sha256"})).hexdigest()


def _semantic_hash(record: Mapping[str, Any]) -> str:
    # Set-valued coverage/supersedes and retry timestamps do not change intent.
    value = {k: v for k, v in record.items() if k not in {"event_sha256", "recorded_at"}}
    for key in ("coverage", "supersedes"):
        value[key] = sorted(value[key], key=_bytes)
    return hashlib.sha256(_bytes(value)).hexdigest()


def _shape(value: Any, schema: Mapping[str, Any], label: str) -> None:
    """Apply the finite field constraints of the shipped resource, not a second schema."""
    kind = schema.get("type")
    if "oneOf" in schema:
        for option in schema["oneOf"]:
            try:
                _shape(value, option, label)
                return
            except FeedbackCoverageError:
                pass
        raise FeedbackCoverageError(f"{label}: invalid union value")
    if "const" in schema and (type(value) is not type(schema["const"]) or value != schema["const"]):
        raise FeedbackCoverageError(f"{label}: unsupported constant")
    if "enum" in schema and value not in schema["enum"]:
        raise FeedbackCoverageError(f"{label}: unsupported value")
    if kind == "object":
        if not isinstance(value, dict) or set(value) != set(schema["required"]):
            raise FeedbackCoverageError(f"{label}: strict object shape required")
        for key, child in schema["properties"].items():
            _shape(value[key], child, f"{label}.{key}")
    elif kind == "array":
        if not isinstance(value, list) or not schema.get("minItems", 0) <= len(value) <= schema["maxItems"]:
            raise FeedbackCoverageError(f"{label}: invalid array size")
        for item in value:
            _shape(item, schema["items"], label)
        if len({_bytes(item) for item in value}) != len(value):
            raise FeedbackCoverageError(f"{label}: duplicate items")
    elif kind == "string":
        if not isinstance(value, str) or not schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", 512):
            raise FeedbackCoverageError(f"{label}: invalid string")
        if "pattern" in schema and re.fullmatch(schema["pattern"], value) is None:
            raise FeedbackCoverageError(f"{label}: invalid string pattern")
        # Credential prefixes must begin a token; the suffix of "task-one"
        # is not an API key. Keep the separate private-body restrictions.
        if re.search(r"(?i)(?:(?<![A-Za-z0-9_])(?:sk-|ghp_|github_pat_|bearer\s)|prompt|transcript)", value):
            raise FeedbackCoverageError(f"{label}: private content is not supported")
    elif kind == "integer":
        if type(value) is not int or not schema["minimum"] <= value <= schema["maximum"]:
            raise FeedbackCoverageError(f"{label}: invalid integer")
    elif kind == "null" and value is not None:
        raise FeedbackCoverageError(f"{label}: null required")


def validate_feedback(record: Mapping[str, Any]) -> None:
    if len(_bytes(record)) > MAX_RECORD_BYTES:
        raise FeedbackCoverageError("feedback exceeds byte limit")
    _shape(record, SCHEMA, "feedback")
    if (record["revision"] == 1) != (record["previous_event_sha256"] is None):
        raise FeedbackCoverageError("previous hash does not match revision")
    try:
        timestamp = dt.datetime.fromisoformat(record["recorded_at"].replace("Z", "+00:00"))
        if timestamp.utcoffset() is None:
            raise ValueError("timezone required")
    except ValueError as exc:
        raise FeedbackCoverageError("invalid recorded_at") from exc
    if len({_key(item) for item in record["coverage"]}) != len(record["coverage"]):
        raise FeedbackCoverageError("duplicate coverage identity")
    if record["event_sha256"] != feedback_sha256(record):
        raise FeedbackCoverageError("feedback hash mismatch")


def build_feedback(**fields: Any) -> dict[str, Any]:
    record = {"schema_version": 1, "contract_type": "feedback-coverage-event", **copy.deepcopy(fields)}
    record["event_sha256"] = feedback_sha256(record)
    validate_feedback(record)
    return record


def _key(coverage: Mapping[str, Any]) -> tuple[str, ...]:
    return tuple(coverage[name] for name in _IDENTITY)


def _safe(path: Path, *, directory: bool) -> None:
    try:
        info = path.lstat()
        if (stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024
                or not (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))):
            raise FeedbackCoverageError("unsafe feedback path")
    except OSError as exc:
        raise FeedbackCoverageError("unavailable feedback path") from exc


def _ancestors(path: Path) -> None:
    for parent in (*reversed(path.absolute().parents), path):
        if os.path.lexists(parent):
            _safe(parent, directory=True)


def feedback_storage_root(project_root: Path) -> Path:
    _ancestors(Path(project_root).absolute())
    try:
        root = coordination_storage_root(project_root).parent / "feedback-coverage-v1"
    except ValueError as exc:
        raise FeedbackCoverageError("feedback requires a local Git repository") from exc
    _ancestors(root)
    return root


def _no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise FeedbackCoverageError("duplicate JSON key")
        result[key] = value
    return result


def read_feedback_input(path: Path) -> dict[str, Any]:
    path = Path(path).absolute()
    _ancestors(path.parent)
    _safe(path, directory=False)
    try:
        with path.open("rb") as stream:
            payload = stream.read(MAX_RECORD_BYTES + 1)
        if len(payload) > MAX_RECORD_BYTES:
            raise FeedbackCoverageError("feedback exceeds byte limit")
        record = json.loads(payload, object_pairs_hook=_no_duplicates)
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        raise FeedbackCoverageError("cannot read feedback JSON") from exc
    validate_feedback(record)
    return record


def _read(root: Path) -> list[dict[str, Any]]:
    _ancestors(root)
    if not root.exists():
        return []
    records = []
    try:
        with os.scandir(root) as entries:
            for count, entry in enumerate(entries, 1):
                if count > 2 * MAX_RECORDS + 1:
                    raise FeedbackCoverageError("feedback entry limit exceeded")
                path = Path(entry.path)
                _safe(path, directory=False)
                if path.name == ".writer.lock" or re.fullmatch(r"\.pending-[0-9a-f]{32}\.tmp", path.name):
                    continue  # Unpublished writes never enter the effective ledger.
                match = _FILE.fullmatch(path.name)
                if match is None:
                    raise FeedbackCoverageError("invalid feedback storage entry")
                if len(records) >= MAX_RECORDS:
                    raise FeedbackCoverageError("feedback record limit exceeded")
                record = read_feedback_input(path)
                if _filename(record) != path.name:
                    raise FeedbackCoverageError("feedback filename mismatch")
                records.append(record)
    except OSError as exc:
        raise FeedbackCoverageError("cannot enumerate feedback storage") from exc
    records.sort(key=lambda r: (r["feedback_id"], r["revision"]))
    _validate_history(records)
    return records


def _validate_history(records: list[dict[str, Any]]) -> None:
    chains: dict[str, dict[str, Any]] = {}
    keys = set()
    index = {(r["feedback_id"], r["revision"]): r for r in records}
    if len(index) != len(records):
        raise FeedbackCoverageError("feedback revision fork")
    edges = {}
    for record in records:
        previous = chains.get(record["feedback_id"])
        if record["revision"] != (previous["revision"] + 1 if previous else 1):
            raise FeedbackCoverageError("feedback revision gap or fork")
        if record["previous_event_sha256"] != (previous["event_sha256"] if previous else None):
            raise FeedbackCoverageError("feedback previous hash mismatch")
        if previous and record["source"]["member_id"] != previous["source"]["member_id"]:
            raise FeedbackCoverageError("feedback revision source member changed")
        if record["idempotency_key"] in keys:
            raise FeedbackCoverageError("duplicate stored idempotency key")
        keys.add(record["idempotency_key"])
        identity = (record["feedback_id"], record["revision"])
        refs = [(ref["feedback_id"], ref["revision"]) for ref in record["supersedes"]]
        if any(ref not in index or ref == identity for ref in refs):
            raise FeedbackCoverageError("supersedes must refer to another stored revision")
        edges[identity] = refs
        chains[record["feedback_id"]] = record
    done = set()
    def visit(key, active):
        if key in active:
            raise FeedbackCoverageError("supersedes cycle")
        if key not in done:
            for target in edges[key]:
                visit(target, active | {key})
            done.add(key)
    for key in edges:
        visit(key, set())


def _filename(record: Mapping[str, Any]) -> str:
    return f"{hashlib.sha256(record['feedback_id'].encode()).hexdigest()}-{record['revision']:010d}.json"


class FeedbackFixture:
    """Controlled test context owning a fresh disposable Git directory.

    No API adopts a caller-supplied project directory. Confirmations are separate
    from persisted records and must be explicitly supplied by the fixture harness.
    """
    def __init__(self, token, deliveries):
        if token is not _FIXTURE_TOKEN:
            raise FeedbackCoverageError("use isolated_feedback_fixture")
        self._temporary = tempfile.TemporaryDirectory(prefix="orrery-feedback-fixture-")
        self.root = Path(self._temporary.name)
        self._owned_root = self.root
        self._active = True
        self._confirmed: set[tuple[str, str, str]] = set()
        self._deliveries = frozenset(_key(item) for item in deliveries)
        try:
            subprocess.run(["git", "-c", "init.templateDir=", "init", "-q", str(self.root)],
                           check=True, capture_output=True, timeout=15,
                           env={k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")},
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.SubprocessError) as exc:
            self.close()
            raise FeedbackCoverageError("cannot create isolated Git fixture") from exc

    def _check(self, root):
        if not self._active or Path(root).absolute() != self._owned_root or self.root != self._owned_root:
            raise FeedbackCoverageError("fixture context does not own this project")
        _ancestors(self.root / ".git")
        if not (self.root / ".git").is_dir():
            raise FeedbackCoverageError("fixture Git directory changed")
        expected = self.root / ".git" / "orrery" / "feedback-coverage-v1"
        if feedback_storage_root(self.root) != expected:
            raise FeedbackCoverageError("fixture Git storage redirected")

    def confirm_feedback(self, record):
        self._check(self.root)
        validate_feedback(record)
        if record["source"]["kind"] != "fixture-confirmed":
            raise FeedbackCoverageError("fixture confirmation requires fixture source")
        self._confirmed.add((record["source"]["evidence_ref"], record["source"]["member_id"], _semantic_hash(record)))

    def close(self):
        self._active = False
        self._temporary.cleanup()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


def isolated_feedback_fixture(deliveries: list[dict[str, str]]) -> FeedbackFixture:
    if not isinstance(deliveries, list) or len(deliveries) > 64:
        raise FeedbackCoverageError("fixture delivery limit exceeded")
    for item in deliveries:
        _shape({**item, "decision": "accepted"}, SCHEMA["properties"]["coverage"]["items"], "fixture delivery")
    if len({_key(item) for item in deliveries}) != len(deliveries):
        raise FeedbackCoverageError("duplicate fixture delivery")
    return FeedbackFixture(_FIXTURE_TOKEN, copy.deepcopy(deliveries))


def append_feedback(project_root: Path, record: Mapping[str, Any], *, expected_revision: int,
                    fixture: FeedbackFixture | None = None, apply: bool = True,
                    operation_context=None) -> dict[str, Any]:
    validate_feedback(record)
    if type(expected_revision) is not int or expected_revision < 0:
        raise FeedbackCoverageError("invalid expected revision")
    if operation_context is not None:
        from .operation_context import controlled_feedback_root
        if fixture is not None:
            raise FeedbackCoverageError("conflicting controlled contexts")
        root = controlled_feedback_root(operation_context, project_root)
        from .operation_context import require_context
        if require_context(operation_context)["record"].get("mode") == "read":
            # Read-only exact replay must not create a directory or writer lock.
            for existing in _read(root):
                if existing["idempotency_key"] == record["idempotency_key"]:
                    if _semantic_hash(existing) != _semantic_hash(record):
                        raise FeedbackCoverageError("idempotency key conflicts with another payload")
                    return {"record": existing, "deduplicated": True, "writes_performed": False,
                            "execution_capability": False, "network_performed": False}
            raise FeedbackCoverageError("read context cannot append feedback")
    else:
        if type(fixture) is not FeedbackFixture:
            raise FeedbackCoverageError("feedback writer supports owned isolated fixtures only")
        fixture._check(project_root)
        root = feedback_storage_root(project_root)
    value = copy.deepcopy(record)
    if apply:
        root.mkdir(parents=True, exist_ok=True)
    lock = root / ".writer.lock"
    lock_fd = None
    temporary = None
    try:
        if apply:
            try:
                lock_fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except OSError as exc:
                raise FeedbackCoverageError("feedback writer is locked; recovery requires owner review") from exc
        records = _read(root)
        for existing in records:
            if existing["idempotency_key"] == value["idempotency_key"]:
                if _semantic_hash(existing) != _semantic_hash(value):
                    raise FeedbackCoverageError("idempotency key conflicts with another payload")
                return {"record": existing, "deduplicated": True, "writes_performed": False,
                        "execution_capability": False, "network_performed": False}
        chain = [r for r in records if r["feedback_id"] == value["feedback_id"]]
        if expected_revision != len(chain) or value["revision"] != expected_revision + 1:
            raise FeedbackCoverageError("feedback CAS revision mismatch")
        if len(records) >= MAX_RECORDS:
            raise FeedbackCoverageError("feedback record limit exceeded")
        _validate_history(sorted([*records, value], key=lambda r: (r["feedback_id"], r["revision"])))
        if operation_context is not None:
            from .task_operations import authorize_feedback_append
            authorize_feedback_append(operation_context, value)
        if apply:
            if operation_context is not None:
                controlled_feedback_root(operation_context, project_root)
            else:
                fixture._check(project_root)
            import uuid
            temporary = root / f".pending-{uuid.uuid4().hex}.tmp"
            with temporary.open("xb") as stream:
                stream.write(_bytes(value))
                stream.flush()
                os.fsync(stream.fileno())
            destination = root / _filename(value)
            if os.path.lexists(destination):
                raise FeedbackCoverageError("feedback destination already exists")
            os.replace(temporary, destination)
        return {"record": value, "deduplicated": False, "writes_performed": apply,
                "execution_capability": False, "network_performed": False}
    except OSError as exc:
        raise FeedbackCoverageError("feedback atomic publication failed") from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        if lock_fd is not None:
            os.close(lock_fd)
            lock.unlink(missing_ok=True)


def inspect_feedback(project_root: Path, *, fixture: FeedbackFixture | None = None,
                     coverage: list[dict[str, str]] | None = None, operation_context=None) -> dict[str, Any]:
    controlled_sources, controlled_deliveries = set(), set()
    if operation_context is not None:
        from .operation_context import controlled_feedback_root
        from .task_operations import feedback_projection
        if fixture is not None:
            raise FeedbackCoverageError("conflicting controlled contexts")
        root = controlled_feedback_root(operation_context, project_root)
        controlled_sources, controlled_deliveries = feedback_projection(operation_context)
    else:
        root = feedback_storage_root(project_root)
    if fixture is not None:
        if type(fixture) is not FeedbackFixture:
            raise FeedbackCoverageError("invalid fixture context")
        fixture._check(project_root)
    if coverage is not None:
        if not isinstance(coverage, list) or len(coverage) > 64:
            raise FeedbackCoverageError("query coverage limit exceeded")
        for item in coverage:
            _shape({**item, "decision": "accepted"}, SCHEMA["properties"]["coverage"]["items"], "query coverage")
    records = _read(root)
    claims: dict[tuple[str, ...], list[dict[str, Any]]] = {}
    unresolved = []
    verified = {}
    for record in records:
        source = record["source"]
        trusted = fixture is not None and source["kind"] == "fixture-confirmed" and (
            source["evidence_ref"], source["member_id"], _semantic_hash(record)) in fixture._confirmed
        controlled = record["event_sha256"] in controlled_sources
        trusted = trusted or controlled
        ref = (record["feedback_id"], record["revision"])
        verified[ref] = trusted
        for item in record["coverage"]:
            key = _key(item)
            resolved = (fixture is not None and key in fixture._deliveries) or key in controlled_deliveries
            if not resolved:
                unresolved.append({**dict(zip(_IDENTITY, key)), "feedback_id": ref[0], "revision": ref[1]})
            claims.setdefault(key, []).append({"feedback_id": ref[0], "revision": ref[1],
                "decision": item["decision"], "source_status": "agent-transcribed" if controlled else "fixture-confirmed" if trusted else "unverified",
                "delivery_resolved": resolved, "active": True, "superseded_by": []})
    for record in records:
        ref = (record["feedback_id"], record["revision"])
        if not verified[ref]:
            continue
        targets = {(item["feedback_id"], item["revision"]) for item in record["supersedes"]}
        for item in record["coverage"]:
            key = _key(item)
            if not ((fixture is not None and key in fixture._deliveries) or key in controlled_deliveries):
                continue
            for claim in claims[key]:
                if (claim["feedback_id"], claim["revision"]) in targets:
                    claim["active"] = False
                    claim["superseded_by"].append({"feedback_id": ref[0], "revision": ref[1]})
    selected = sorted({_key(item) for item in coverage} if coverage is not None else claims)
    results = []
    for key in selected:
        rows = claims.get(key, [])
        decisions = {r["decision"] for r in rows if r["active"] and r["source_status"] in {"fixture-confirmed", "agent-transcribed"}
                     and r["delivery_resolved"]}
        status = "conflicted" if len(decisions) > 1 else next(iter(decisions)) if decisions else "unverified" if rows else "pending"
        reported_conflict = len({r["decision"] for r in rows if r["active"]}) > 1
        requires_reconciliation = reported_conflict or not rows or any(
            r["active"] and (r["source_status"] not in {"fixture-confirmed", "agent-transcribed"} or not r["delivery_resolved"]) for r in rows)
        results.append({**dict(zip(_IDENTITY, key)), "status": status, "claims": rows,
                        "reported_conflict": reported_conflict, "requires_reconciliation": requires_reconciliation})
    return {"schema_version": 1, "contract_type": "feedback-coverage-inspection", "records": records,
            "coverage": results, "unresolved_references": unresolved, "record_count": len(records),
            "source_capability": "isolated-operation-context" if operation_context is not None else "isolated-fixture" if fixture else "unsupported",
            "references_complete": not unresolved,
            "coverage_complete": bool(results) and all(not r["requires_reconciliation"]
                                                       and r["status"] in {"accepted", "changes-requested", "rejected"}
                                                       for r in results),
            "execution_capability": False, "writes_performed": False,
            "network_performed": False, "task_lifecycle_written": False}
