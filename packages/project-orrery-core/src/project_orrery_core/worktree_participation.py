"""Explicit Local-only worktree participation and auxiliary lifecycle facts."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import stat
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .schema import WORKTREE_PARTICIPATION_SCHEMA
from .subprocess_policy import no_window_options


PARTICIPATION_SCHEMA_VERSION = 1
CAPABILITIES = ("conflict-participation", "auxiliary-parentage", "claim-release")
MAX_EVENT_BYTES = 64 * 1024
MAX_EVENTS = 4096
_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@-]{0,127}$")
_OID = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
_HASH = re.compile(r"^[0-9a-f]{64}$")
_EVENT_FILE = re.compile(r"^([1-9][0-9]{0,8})-([A-Za-z0-9][A-Za-z0-9._:@-]{0,127})\.json$")


class WorktreeParticipationError(ValueError):
    """Raised when participation evidence must fail closed."""


def _canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def participation_event_sha256(value: Mapping[str, Any]) -> str:
    """Return the chain hash of the normalized, schema-valid event."""
    return hashlib.sha256(_canonical(normalize_worktree_participation_event(value))).hexdigest()


def _timestamp(value: str | None) -> str:
    candidate = value or dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    if not isinstance(candidate, str) or len(candidate) > 64:
        raise WorktreeParticipationError("recorded_at must be bounded")
    try:
        parsed = dt.datetime.fromisoformat(candidate.replace("Z", "+00:00"))
    except ValueError as exc:
        raise WorktreeParticipationError("recorded_at must be an ISO date-time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise WorktreeParticipationError("recorded_at must include a timezone")
    return parsed.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _identifier(value: Any, label: str, *, worktree: bool = False) -> str:
    pattern = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@-]{0,255}$") if worktree else _SAFE_ID
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise WorktreeParticipationError(f"{label} is invalid")
    lowered = value.lower()
    if "/" in value or "\\" in value or re.match(r"^[a-z]:", value, re.I) or lowered.startswith(
        ("sk-", "ghp_", "github_pat_", "bearer-", "api-key-")
    ):
        raise WorktreeParticipationError(f"{label} must not contain a private path or secret-bearing value")
    return value


def validate_worktree_participation_event(value: Mapping[str, Any]) -> None:
    """Validate strict schema shape plus cross-field and safety constraints."""
    if not isinstance(value, Mapping):
        raise WorktreeParticipationError("participation event must be an object")
    required = tuple(WORKTREE_PARTICIPATION_SCHEMA["required"])
    if set(value) != set(required):
        missing = sorted(set(required) - set(value))
        unknown = sorted(set(value) - set(required))
        detail = f"missing required field {missing[0]}" if missing else f"forbidden field {unknown[0]}"
        raise WorktreeParticipationError(f"participation event has {detail}")
    if value.get("schema_version") != 1 or value.get("contract_type") != "worktree-participation-event":
        raise WorktreeParticipationError("unsupported worktree participation contract")
    for field in ("participation_id", "event_id"):
        _identifier(value.get(field), field)
    _identifier(value.get("worktree_id"), "worktree_id", worktree=True)
    revision = value.get("revision")
    if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
        raise WorktreeParticipationError("revision must be a positive integer")
    previous = value.get("previous_event_sha256")
    if (revision == 1) != (previous is None):
        raise WorktreeParticipationError("previous_event_sha256 does not match revision")
    if previous is not None and (not isinstance(previous, str) or not _HASH.fullmatch(previous)):
        raise WorktreeParticipationError("previous_event_sha256 is invalid")
    _timestamp(value.get("recorded_at"))
    if not isinstance(value.get("head_oid"), str) or not _OID.fullmatch(str(value["head_oid"])):
        raise WorktreeParticipationError("head_oid is invalid")
    branch = value.get("branch")
    if branch is not None and (
        not isinstance(branch, str) or not branch.startswith("refs/heads/") or branch.endswith("/")
        or ".." in branch or "\\" in branch
    ):
        raise WorktreeParticipationError("branch is invalid")
    if not isinstance(value.get("dirty_fingerprint"), str) or not _HASH.fullmatch(str(value["dirty_fingerprint"])):
        raise WorktreeParticipationError("dirty_fingerprint is invalid")
    if list(value.get("capabilities", [])) != list(CAPABILITIES):
        raise WorktreeParticipationError("capabilities must contain the exact supported set")
    if value.get("participation_state") not in {"active", "consumed", "retired"}:
        raise WorktreeParticipationError("participation_state is unsupported")
    if value.get("claim_state") not in {"active", "released"}:
        raise WorktreeParticipationError("claim_state is unsupported")
    if value["participation_state"] in {"consumed", "retired"} and value["claim_state"] != "released":
        raise WorktreeParticipationError("consumed or retired participation requires released claims")
    if value.get("visibility") != "git-private-local-only":
        raise WorktreeParticipationError("visibility must remain Git-private Local-only")
    if value.get("writes_author_documents") is not False or value.get("network_performed") is not False:
        raise WorktreeParticipationError("participation events cannot write author documents or perform network access")
    kind = value.get("participant_kind")
    if kind == "operational":
        if any(value.get(field) is not None for field in ("workstream_id", "workstream_role", "parent_workstream_id")):
            raise WorktreeParticipationError("operational participation cannot claim Workstream identity")
        if value.get("operational_role") not in {"product-decision", "execution-coordination", "integration"}:
            raise WorktreeParticipationError("operational_role is unsupported")
    elif kind == "workstream":
        workstream_id = _identifier(value.get("workstream_id"), "workstream_id")
        role = value.get("workstream_role")
        if role not in {"primary", "auxiliary"} or value.get("operational_role") is not None:
            raise WorktreeParticipationError("workstream participation fields are inconsistent")
        parent = value.get("parent_workstream_id")
        if role == "auxiliary":
            parent_id = _identifier(parent, "parent_workstream_id")
            if parent_id == workstream_id:
                raise WorktreeParticipationError("auxiliary parent must be a different Workstream")
        elif parent is not None:
            raise WorktreeParticipationError("primary Workstream cannot have a parent_workstream_id")
    else:
        raise WorktreeParticipationError("participant_kind is unsupported")


def normalize_worktree_participation_event(value: Mapping[str, Any]) -> dict[str, Any]:
    validate_worktree_participation_event(value)
    normalized = dict(value)
    normalized["capabilities"] = list(CAPABILITIES)
    normalized["recorded_at"] = _timestamp(str(value["recorded_at"]))
    return {name: normalized[name] for name in WORKTREE_PARTICIPATION_SCHEMA["required"]}


def participation_storage_root(project_root: Path) -> Path:
    root = Path(project_root).resolve()
    completed = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--git-common-dir"], stdin=subprocess.DEVNULL,
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"}, **no_window_options(),
    )
    if completed.returncode:
        raise WorktreeParticipationError("participation storage requires a local Git repository")
    common = Path(completed.stdout.strip())
    if not common.is_absolute():
        common = root / common
    return Path(os.path.realpath(common)) / "orrery" / "worktree-participation-v1"


def _unsafe(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        return bool(getattr(path.lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))
    except OSError:
        return True


def _read_histories(root: Path) -> dict[str, list[dict[str, Any]]]:
    if not root.exists():
        return {}
    if _unsafe(root) or not root.is_dir():
        raise WorktreeParticipationError("participation storage root is unsafe")
    files = sorted(root.rglob("*.json"))
    if len(files) > MAX_EVENTS:
        raise WorktreeParticipationError("participation event count exceeds limit")
    histories: dict[str, list[dict[str, Any]]] = {}
    for path in files:
        if not _EVENT_FILE.fullmatch(path.name) or _unsafe(path) or not path.is_file() or path.stat().st_size > MAX_EVENT_BYTES:
            raise WorktreeParticipationError("participation storage contains an invalid entry")
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise WorktreeParticipationError("cannot read participation event") from exc
        validate_worktree_participation_event(value)
        identifier = str(value["participation_id"])
        if path.parent.name != identifier:
            raise WorktreeParticipationError("participation event path does not match its identity")
        histories.setdefault(identifier, []).append(normalize_worktree_participation_event(value))
    for identifier, events in histories.items():
        events.sort(key=lambda item: int(item["revision"]))
        previous = None
        worktree_id = None
        for revision, event in enumerate(events, 1):
            if event["revision"] != revision or event["previous_event_sha256"] != previous:
                raise WorktreeParticipationError("participation revision chain is invalid")
            if worktree_id is not None and event["worktree_id"] != worktree_id:
                raise WorktreeParticipationError("participation chain changed worktree identity")
            worktree_id = str(event["worktree_id"])
            previous = participation_event_sha256(event)
        if identifier != events[-1]["participation_id"]:
            raise WorktreeParticipationError("participation chain identity is invalid")
    return histories


def _event_id(participation_id: str, revision: int, recorded_at: str) -> str:
    digest = hashlib.sha256(_canonical([participation_id, revision, recorded_at])).hexdigest()[:24]
    return f"participation-{digest}"


def _build_event(*, participation_id: str, revision: int, previous: str | None, identity: Mapping[str, Any],
                 participant_kind: str, workstream_id: str | None, workstream_role: str | None,
                 parent_workstream_id: str | None, operational_role: str | None,
                 participation_state: str, claim_state: str, recorded_at: str | None) -> dict[str, Any]:
    timestamp = _timestamp(recorded_at)
    value = {
        "schema_version": 1, "contract_type": "worktree-participation-event",
        "participation_id": participation_id, "event_id": _event_id(participation_id, revision, timestamp),
        "revision": revision, "previous_event_sha256": previous, "recorded_at": timestamp,
        "worktree_id": identity["worktree_id"], "head_oid": identity["head"], "branch": identity.get("branch"),
        "dirty_fingerprint": identity["dirty_fingerprint"], "participant_kind": participant_kind,
        "workstream_id": workstream_id, "workstream_role": workstream_role,
        "parent_workstream_id": parent_workstream_id, "operational_role": operational_role,
        "capabilities": list(CAPABILITIES), "participation_state": participation_state,
        "claim_state": claim_state, "visibility": "git-private-local-only",
        "writes_author_documents": False, "network_performed": False,
    }
    return normalize_worktree_participation_event(value)


def _append(root: Path, value: dict[str, Any], expected_revision: int, *, apply: bool,
            project_root: Path, expected_session: Mapping[str, Any] | None,
            expected_identity: Mapping[str, Any]) -> dict[str, Any]:
    # One global order: session guard, then participation-chain guard. Existing
    # session writers obey this same first lock, not a wrapper-only mutex.
    from .collaboration import _session_update_guard, _check_session_condition, worktree_session_path
    if not apply:
        _check_session_condition(project_root, worktree_session_path(project_root),
                                 expected_session, expected_identity)
        return _append_participation(root, value, expected_revision, apply=False)
    with _session_update_guard(project_root, expected_session=expected_session) as (path, before):
        def before_publish():
            if _check_session_condition(project_root, path, expected_session, expected_identity) != before:
                raise WorktreeParticipationError("session bytes changed before participation publication")
        return _append_participation(root, value, expected_revision, apply=True, before_publish=before_publish)


def _append_participation(root: Path, value: dict[str, Any], expected_revision: int, *, apply: bool,
                          before_publish=None) -> dict[str, Any]:
    if not apply:
        histories = _read_histories(root)
        current = histories.get(value["participation_id"], [])
        _validate_append_cas(current, value, expected_revision)
        return {"event": value, "event_sha256": participation_event_sha256(value), "writes_performed": False,
                "network_performed": False, "author_documents_written": False}
    # Serialization and size rejection must not leak an already acquired lock.
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
    if len(payload) > MAX_EVENT_BYTES:
        raise WorktreeParticipationError("participation event exceeds size limit")
    target = root / value["participation_id"]
    lock_root = root / ".locks"
    for ancestor in (root.parent, root, lock_root, target):
        if ancestor.exists() and (_unsafe(ancestor) or not ancestor.is_dir()):
            raise WorktreeParticipationError("participation write target is unsafe")
        ancestor.mkdir(parents=True, exist_ok=True)
    lock_path = lock_root / f"{value['participation_id']}.lock"
    try:
        lock_descriptor = os.open(
            lock_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600
        )
    except OSError as exc:
        raise WorktreeParticipationError("participation chain is locked by another writer") from exc
    destination = target / f"{value['revision']}-{value['event_id']}.json"
    try:
        current = _read_histories(root).get(value["participation_id"], [])
        _validate_append_cas(current, value, expected_revision)
        if before_publish is not None:
            before_publish()
        descriptor = os.open(
            destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600
        )
        try:
            os.write(descriptor, payload)
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise WorktreeParticipationError(f"cannot append participation event: {exc}") from exc
    finally:
        os.close(lock_descriptor)
        try:
            lock_path.unlink()
        except OSError:
            pass
    return {"event": value, "event_sha256": participation_event_sha256(value), "path": str(destination),
            "writes_performed": True, "network_performed": False, "author_documents_written": False}


def _validate_append_cas(current: Sequence[Mapping[str, Any]], value: Mapping[str, Any], expected_revision: int) -> None:
    if len(current) != expected_revision:
        raise WorktreeParticipationError("participation CAS revision mismatch")
    expected_previous = participation_event_sha256(current[-1]) if current else None
    if value["revision"] != expected_revision + 1 or value["previous_event_sha256"] != expected_previous:
        raise WorktreeParticipationError("participation CAS prior-event hash mismatch")
    if current and current[-1]["worktree_id"] != value["worktree_id"]:
        raise WorktreeParticipationError("participation chain is bound to another worktree")


def _current_identity(project_root: Path) -> tuple[dict[str, Any], dict[str, Any] | None, str]:
    from .collaboration import inspect_worktree_status
    status = inspect_worktree_status(Path(project_root))
    return dict(status["identity"]), status["session"].get("record"), str(status["session"].get("state", "absent"))


def declare_worktree_participation(project_root: Path, *, participant_kind: str, workstream_id: str | None = None,
                                   workstream_role: str | None = None, parent_workstream_id: str | None = None,
                                   operational_role: str | None = None, participation_state: str = "active",
                                   claim_state: str = "active", participation_id: str | None = None,
                                   expected_revision: int = 0, recorded_at: str | None = None,
                                   apply: bool = True) -> dict[str, Any]:
    identity, session, session_state = _current_identity(Path(project_root))
    identifier = participation_id or str(identity["worktree_id"])
    root = participation_storage_root(Path(project_root))
    history = _read_histories(root).get(identifier, [])
    if len(history) != expected_revision:
        raise WorktreeParticipationError("participation CAS revision mismatch")
    previous = participation_event_sha256(history[-1]) if history else None
    event = _build_event(
        participation_id=identifier, revision=expected_revision + 1, previous=previous, identity=identity,
        participant_kind=participant_kind, workstream_id=workstream_id, workstream_role=workstream_role,
        parent_workstream_id=parent_workstream_id, operational_role=operational_role,
        participation_state=participation_state, claim_state=claim_state, recorded_at=recorded_at,
    )
    _validate_lifecycle_against_session(event, session, session_state)
    return _append(root, event, expected_revision, apply=apply, project_root=Path(project_root),
                   expected_session=session, expected_identity=identity)


def transition_worktree_participation(project_root: Path, *, expected_revision: int,
                                      participation_state: str | None = None, claim_state: str | None = None,
                                      recorded_at: str | None = None, apply: bool = True,
                                      expected_session_version: str | None = None,
                                      expected_identity: Mapping[str, Any] | None = None) -> dict[str, Any]:
    identity, session, session_state = _current_identity(Path(project_root))
    from .collaboration import workstream_session_version, SessionConflictError, _SESSION_IDENTITY_FIELDS
    if expected_session_version is not None and expected_session_version != workstream_session_version(session):
        raise SessionConflictError("requested session version changed before participation update")
    if expected_identity is not None and any(
            key not in expected_identity or identity[key] != expected_identity[key]
            for key in _SESSION_IDENTITY_FIELDS):
        raise SessionConflictError("requested target identity changed before participation update")
    root = participation_storage_root(Path(project_root))
    histories = _read_histories(root)
    matching = [events for events in histories.values() if events and events[-1]["worktree_id"] == identity["worktree_id"]]
    if len(matching) != 1:
        raise WorktreeParticipationError("current worktree must have exactly one participation chain")
    current = matching[0][-1]
    event = _build_event(
        participation_id=str(current["participation_id"]), revision=expected_revision + 1,
        previous=participation_event_sha256(current), identity=identity,
        participant_kind=str(current["participant_kind"]), workstream_id=current.get("workstream_id"),
        workstream_role=current.get("workstream_role"), parent_workstream_id=current.get("parent_workstream_id"),
        operational_role=current.get("operational_role"),
        participation_state=participation_state or str(current["participation_state"]),
        claim_state=claim_state or str(current["claim_state"]), recorded_at=recorded_at,
    )
    _validate_lifecycle_against_session(event, session, session_state)
    return _append(root, event, expected_revision, apply=apply, project_root=Path(project_root),
                   expected_session=session, expected_identity=identity)


def _validate_lifecycle_against_session(event: Mapping[str, Any], session: Mapping[str, Any] | None,
                                        session_state: str) -> None:
    if event["participant_kind"] == "workstream":
        if not isinstance(session, Mapping) or session.get("workstream_id") != event.get("workstream_id"):
            raise WorktreeParticipationError("Workstream participation requires the exact local Workstream session")
        if event["participation_state"] in {"consumed", "retired"}:
            if session.get("expected_writes"):
                raise WorktreeParticipationError("consumed or retired auxiliary requires empty active expected writes")
            if session.get("runtime_condition") == "active":
                raise WorktreeParticipationError("consumed or retired auxiliary requires non-active runtime")
            if session_state != "current":
                raise WorktreeParticipationError("consumed or retired auxiliary requires a current session")


def inspect_participation_identity(project_root: Path, *, identity: Mapping[str, Any],
                                   session: Mapping[str, Any] | None = None, session_state: str = "absent",
                                   parent_workstream_ids: Sequence[str] = ()) -> dict[str, Any]:
    """Inspect one supplied exact identity against Git-private evidence without mutation."""
    root = participation_storage_root(Path(project_root))
    try:
        histories = _read_histories(root)
    except WorktreeParticipationError as exc:
        return _unknown(str(exc), identity, evidence_status="malformed")
    matching = [events[-1] for events in histories.values() if events and events[-1]["worktree_id"] == identity.get("worktree_id")]
    if len(matching) != 1:
        return _unknown(
            "participation-evidence-missing-or-ambiguous", identity,
            evidence_status="absent" if not matching else "malformed",
        )
    event = matching[0]
    stale_reasons = []
    for event_field, identity_field in (("worktree_id", "worktree_id"), ("head_oid", "head"),
                                        ("branch", "branch"), ("dirty_fingerprint", "dirty_fingerprint")):
        if event.get(event_field) != identity.get(identity_field):
            stale_reasons.append(f"{event_field}-changed")
    if stale_reasons:
        return _unknown("participation-identity-stale", identity, event=event, reasons=stale_reasons)
    if event["participant_kind"] == "operational":
        if identity.get("dirty") or event["claim_state"] != "released":
            return _unknown("operational-participation-has-drift-or-active-claims", identity, event=event)
        effect = "operational-non-workstream"
    elif not isinstance(session, Mapping) or session.get("workstream_id") != event.get("workstream_id"):
        return _unknown("workstream-participation-session-unavailable", identity, event=event)
    elif event["workstream_role"] == "auxiliary":
        if event["parent_workstream_id"] not in set(parent_workstream_ids):
            return _unknown("auxiliary-parent-evidence-missing", identity, event=event)
        stale_only_from_integration_advance = (
            session_state == "stale"
            and event["participation_state"] in {"consumed", "retired"}
            and event["claim_state"] == "released"
            and all(
                session.get(field) == identity.get(field)
                for field in ("worktree_id", "branch", "head", "integration_ref", "dirty_fingerprint")
            )
        )
        if session_state != "current" and not stale_only_from_integration_advance:
            return _unknown("workstream-participation-session-unavailable", identity, event=event)
        try:
            _validate_lifecycle_against_session(
                event, session, "current" if stale_only_from_integration_advance else session_state
            )
        except WorktreeParticipationError as exc:
            return _unknown(str(exc), identity, event=event)
        effect = "auxiliary-folded"
    elif session_state != "current":
        return _unknown("workstream-participation-session-unavailable", identity, event=event)
    else:
        effect = "workstream-peer"
    return {
        "schema_version": 1, "contract_type": "worktree-participation-inspection", "status": "current",
        "evidence_status": "present",
        "participant_effect": effect, "event": dict(event), "event_sha256": participation_event_sha256(event),
        "findings": [], "source_links": [f"git-private:worktree-participation:{event['participation_id']}:{event['revision']}"],
        "writes_performed": False, "network_performed": False, "author_documents_written": False,
    }


def _unknown(reason: str, identity: Mapping[str, Any], *, event: Mapping[str, Any] | None = None,
             reasons: Sequence[str] = (), evidence_status: str = "present") -> dict[str, Any]:
    return {
        "schema_version": 1, "contract_type": "worktree-participation-inspection", "status": "unknown",
        "participant_effect": "unknown-safety-participant", "event": dict(event) if event else None,
        "evidence_status": evidence_status,
        "event_sha256": participation_event_sha256(event) if event else None,
        "findings": [{"code": reason, "severity": "blocking-unknown", "reason_codes": list(reasons)}],
        "source_links": ([f"git-private:worktree-participation:{event['participation_id']}:{event['revision']}"] if event else []),
        "worktree_id": identity.get("worktree_id"), "writes_performed": False, "network_performed": False,
        "author_documents_written": False,
    }


def integration_stale_parent_session_is_current(*, identity: Mapping[str, Any],
                                                session: Mapping[str, Any] | None,
                                                session_state: str) -> bool:
    """Keep a released parent identity usable when only the integration OID advanced."""
    if not isinstance(session, Mapping) or session_state != "stale":
        return False
    if session.get("runtime_condition") == "active" or session.get("expected_writes"):
        return False
    if session.get("integration_oid") == identity.get("integration_oid"):
        return False
    return all(
        session.get(field) == identity.get(field)
        for field in ("worktree_id", "branch", "head", "integration_ref", "dirty_fingerprint")
    )


def inspect_worktree_participation(project_root: Path) -> dict[str, Any]:
    identity, session, session_state = _current_identity(Path(project_root))
    parent_ids: list[str] = []
    from .collaboration import _worktree_records, inspect_worktree_status
    for record in _worktree_records(Path(project_root)):
        candidate = Path(str(record["worktree"]))
        if not candidate.is_dir():
            continue
        try:
            peer = inspect_worktree_status(candidate)
        except ValueError:
            continue
        peer_session = peer["session"].get("record")
        if isinstance(peer_session, Mapping) and (
            peer["session"].get("state") == "current"
            or integration_stale_parent_session_is_current(
                identity=peer["identity"], session=peer_session,
                session_state=str(peer["session"].get("state", "absent")),
            )
        ):
            parent_ids.append(str(peer_session.get("workstream_id")))
    return inspect_participation_identity(
        Path(project_root), identity=identity, session=session, session_state=session_state,
        parent_workstream_ids=parent_ids,
    )


def inspect_all_worktree_participation(project_root: Path) -> dict[str, Any]:
    histories = _read_histories(participation_storage_root(Path(project_root)))
    current = [dict(events[-1]) for events in histories.values() if events]
    return {
        "schema_version": 1, "contract_type": "worktree-participation-store-inspection",
        "current_events": sorted(current, key=lambda item: (str(item["worktree_id"]), str(item["participation_id"]))),
        "event_count": sum(len(events) for events in histories.values()), "chain_count": len(histories),
        "read_only": True, "writes_performed": False, "network_performed": False,
    }


__all__ = [
    "CAPABILITIES", "PARTICIPATION_SCHEMA_VERSION", "WorktreeParticipationError",
    "declare_worktree_participation", "inspect_all_worktree_participation", "inspect_participation_identity",
    "inspect_worktree_participation", "normalize_worktree_participation_event", "participation_event_sha256",
    "participation_storage_root", "transition_worktree_participation", "validate_worktree_participation_event",
]
