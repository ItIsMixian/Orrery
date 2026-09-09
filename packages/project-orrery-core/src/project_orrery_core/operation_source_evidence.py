"""Persistent source receipt codec, separate from source authorization.

No public source-signing entry is provided by this storage layer: the local
adapter must validate current grants and exact semantic coverage first. A valid
HMAC alone is not a technical review, user acceptance, or an execution grant.
"""
from __future__ import annotations

import os
import datetime as dt

from .local_operation_adapter import _entries, _seal, _verify
from .operation_context import OperationError, digest, privacy, publish, read_json, shape, require_context, issuance
from .feedback_coverage import _ancestors
from .schema import _read_schema

SOURCE_SCHEMA = _read_schema("task-operation-source-v1.json")


class _SourceArchive:
    """Bounded immutable source/payload persistence for the admitted adapter."""

    def __init__(self, issuer):
        self.issuer = issuer
        self.directory = issuer.directory.parent / "operation-sources-v1"

    def _path(self, source_ref):
        shape(source_ref, SOURCE_SCHEMA["properties"]["source_ref"])
        privacy(source_ref)
        return self.directory / (digest(source_ref) + ".json")

    def store(self, material, payload, *, verify_current=None):
        _ancestors(self.directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        lock = self.directory / ".writer.lock"
        try:
            descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except OSError as exc:
            raise OperationError("source writer locked; never steal an existing lock") from exc
        try:
            if verify_current:
                verify_current()
            return self._store(material, payload, verify_current=verify_current)
        finally:
            os.close(descriptor)
            lock.unlink(missing_ok=True)

    def _store(self, material, payload, *, verify_current):
        privacy(payload)
        payload_hash = digest(payload)
        expected_ref = "payload:" + payload_hash
        if material["payload_ref"] != expected_ref or material["payload_sha256"] != payload_hash:
            raise OperationError("source payload binding mismatch")
        transcribed = material["source_type"] in {"user-feedback", "reopen-request"}
        if (transcribed != (material["source_class"] == "agent-transcribed")
                or transcribed != (material["user_feedback_ref"] is not None)):
            raise OperationError("source attribution mismatch")
        record = _seal(self.issuer, material, schema=SOURCE_SCHEMA, hash_field="record_sha256")
        path = self._path(record["source_ref"])
        if os.path.lexists(path):
            previous, previous_payload = self.load(record["source_ref"])
            # recorded_at belongs to the first durable source, not retries.
            ignored = {"recorded_at", "record_sha256", "signature"}
            if ({k: v for k, v in previous.items() if k not in ignored}
                    != {k: v for k, v in record.items() if k not in ignored} or previous_payload != payload):
                raise OperationError("source reference idempotency conflict")
            return previous
        if self.directory.exists():
            # Preserve the rejecting 257th total entry, including the active
            # writer lock and payloads directory, without collecting all names.
            _entries(self.directory, 256)
        payload_path = self.directory / "payloads" / (payload_hash + ".json")
        if os.path.lexists(payload_path):
            if read_json(payload_path) != payload:
                raise OperationError("source payload content conflict")
        else:
            if payload_path.parent.exists():
                _entries(payload_path.parent, 255)
            publish(payload_path, payload)
        if verify_current:
            verify_current()
        publish(path, record)
        return record

    def load(self, source_ref):
        record = _verify(self.issuer, read_json(self._path(source_ref)), schema=SOURCE_SCHEMA, hash_field="record_sha256")
        if record["source_ref"] != source_ref or record["payload_ref"] != "payload:" + record["payload_sha256"]:
            raise OperationError("source locator binding mismatch")
        payload = read_json(self.directory / "payloads" / (record["payload_sha256"] + ".json"))
        privacy(payload)
        if digest(payload) != record["payload_sha256"]:
            raise OperationError("source payload changed")
        return record, payload


def _fields(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys.split()):
        raise OperationError("source requires exact normalized fields")


def _states(context):
    from . import task_operations as op
    return op._states(context, op._load(context))


def _coverage(context, coverage, *, recorded=True):
    state = require_context(context)
    package = state["host"].catalog["packages"][0]
    binding = package["binding"]
    if not isinstance(coverage, list) or not coverage or len(coverage) > 64 or len({digest(x) for x in coverage}) != len(coverage):
        raise OperationError("source coverage must be bounded and nonempty")
    for item in coverage:
        _fields(item, "plan_id package_id scope_ref delivery_ref version")
        if ((item["plan_id"], item["package_id"]) != (binding["plan_id"], binding["package_id"])
                or item["scope_ref"] not in package["required_scopes"]):
            raise OperationError("source coverage outside current exact grant")
    if recorded:
        states = _states(context)
        for item in coverage:
            if not any(item in delivery["coverage"] for s in states.values() for delivery in s["deliveries"].values()):
                raise OperationError("source coverage has no exact recorded delivery")


def _authorized_input(state, ref, expected):
    from .local_operation_adapter import _input_path
    if ref not in state["snapshot"]["grant"]["input_source_refs"]:
        raise OperationError("source not in author input set")
    value = read_json(_input_path(state["host"].root, state["host"].common, ref))
    if value != expected:
        raise OperationError("source assertion differs from frozen author-authorized input")


def record_source(context, *, source_type, source_ref, payload, user_feedback_ref=None):
    """Sign only semantically checked normalized sources under a current grant."""
    state = require_context(context)
    if state["record"].get("adapter") != "local" or state["record"]["mode"] != "write":
        raise OperationError("source signing requires a current local write context")
    required = {"delivery": "delivery", "validation": "delivery", "technical-review": "technical-review",
                "user-feedback": "feedback", "reopen-request": "reopen", "carry-forward": "acceptance-carry-forward"}
    if source_type not in required or required[source_type] not in state["snapshot"]["grant"]["permitted_operation_kinds"]:
        raise OperationError("source kind not granted")
    privacy(payload)
    privacy(source_ref)
    if "#" in source_ref:
        raise OperationError("source reference cannot use a projection suffix")
    if source_type == "validation":
        _fields(payload, "delivery_ref head_oid coverage result evidence_ref")
        _coverage(context, payload["coverage"], recorded=False)
        if (payload["result"] != "passed" or payload["head_oid"] not in state["snapshot"]["validation_heads"]
                or any(x["delivery_ref"] != payload["delivery_ref"] or x["version"] != payload["head_oid"] for x in payload["coverage"])):
            raise OperationError("validation version or delivery mismatch")
        _authorized_input(state, payload["evidence_ref"], {k: v for k, v in payload.items() if k != "evidence_ref"})
    elif source_type == "delivery":
        _coverage(context, payload.get("coverage"))
        if not any(payload == d for s in _states(context).values() for d in s["deliveries"].values()):
            raise OperationError("delivery source must match a completed operation")
    elif source_type == "technical-review":
        _fields(payload, "delivery_ref coverage review_ref review_sha256 decision_ids")
        _coverage(context, payload["coverage"])
        if not any(_review_matches(entry["mapping"], payload) for entry in state["snapshot"]["reviews"]):
            raise OperationError("no exact verified native review mapping")
    elif source_type == "user-feedback":
        from . import feedback_coverage as fb
        _fields(payload, "feedback coverage")
        fb.validate_feedback(payload["feedback"])
        _coverage(context, payload["coverage"])
        record = payload["feedback"]
        if not isinstance(user_feedback_ref, str) or not user_feedback_ref or len(user_feedback_ref) > 160:
            raise OperationError("opaque user feedback reference required")
        privacy(user_feedback_ref)
        if (record["source"] != {"kind": "unverified-external", "member_id": state["record"]["actor_ref"], "evidence_ref": user_feedback_ref}
                or record["note"] != ""):
            raise OperationError("feedback stores normalized decisions only, never chat or identity claims")
        expected = {(state["snapshot"]["grant"]["workstream_id"], x["delivery_ref"], x["version"], x["scope_ref"]) for x in payload["coverage"]}
        if {fb._key(x) for x in record["coverage"]} != expected:
            raise OperationError("feedback exact coverage mismatch")
    elif source_type == "reopen-request":
        _fields(payload, "close_event_sha256 coverage reason")
        _coverage(context, payload["coverage"])
        if not user_feedback_ref or not isinstance(user_feedback_ref, str):
            raise OperationError("opaque reopen request reference required")
        privacy(user_feedback_ref)
        if not any(s["last_close"] and s["last_close"]["event_sha256"] == payload["close_event_sha256"]
                   and all(x in s["closed_coverage"] for x in payload["coverage"]) for s in _states(context).values()):
            raise OperationError("reopen source must reference a current exact close")
    elif source_type == "carry-forward":
        _fields(payload, "old_delivery_sha256 new_delivery_sha256 unchanged_coverage evidence_ref")
        _coverage(context, payload["unchanged_coverage"])
        _authorized_input(state, payload["evidence_ref"], {k: v for k, v in payload.items() if k != "evidence_ref"})
    descriptor = state["record"]
    material = {"schema_version": 1, "contract_type": "task-operation-source", "source_ref": source_ref,
        "source_type": source_type, "source_class": "agent-transcribed" if source_type in {"user-feedback", "reopen-request"} else "verified-local-record",
        "actor_ref": descriptor["actor_ref"], "policy_ref": descriptor["policy_ref"], "policy_revision": state["snapshot"]["policy"]["revision"],
        "grant_ref": descriptor["grant_ref"], "grant_revision": descriptor["grant_revision"], "grant_sha256": descriptor["grant_sha256"],
        "authority_sha": descriptor["authority_sha"], "payload_ref": "payload:" + digest(payload), "payload_sha256": digest(payload),
        "user_feedback_ref": user_feedback_ref, "recorded_at": dt.datetime.now(dt.timezone.utc).isoformat()}
    require_context(context)
    receipt = state["host"].sources_archive.store(material, payload, verify_current=lambda: require_context(context))
    return {"receipt": receipt, "source_sha256": digest(receipt), "git_calls": 0, "model_calls": 0}


def _review_matches(mapping, payload):
    return (payload["delivery_ref"] == mapping["delivery_ref"] and payload["review_ref"] == mapping["review_package_id"]
            and payload["review_sha256"] == mapping["review_package_content_hash"]
            and set(payload["decision_ids"]) == set(mapping["decision_ids"])
            and {x["scope_ref"] for x in payload["coverage"]} == set(mapping["coverage"])
            and all(x["version"] == mapping["candidate_head"] and x["delivery_ref"] == mapping["delivery_ref"] for x in payload["coverage"]))


def resolve_source(context, reference, expected_hash=None):
    state = require_context(context)
    base, separator, projection = reference.partition("#")
    path = state["host"].sources_archive._path(base)
    if not os.path.lexists(path):
        return None
    receipt, payload = state["host"].sources_archive.load(base)
    if separator:
        if projection != "feedback" or receipt["source_type"] != "user-feedback":
            raise OperationError("unsupported source projection")
        value = payload["feedback"]
    else:
        value = receipt
    if expected_hash is not None and digest(value) != expected_hash:
        raise OperationError("source hash mismatch")
    return value


def local_feedback_result(context, payload, package_state, origin):
    from . import feedback_coverage as fb
    state = require_context(context)
    receipt, source = state["host"].sources_archive.load(payload["source_receipt_ref"])
    descriptor, _ = issuance(context, origin)
    _bind_receipt(context, receipt, descriptor)
    record = source.get("feedback")
    if receipt["source_type"] != "user-feedback" or record is None:
        raise OperationError("feedback source has wrong type")
    fb.validate_feedback(record)
    expected = {(package_state["workstream_id"], x["delivery_ref"], x["version"], x["scope_ref"]) for x in payload["coverage"]}
    trusted = (payload["feedback_ref"] == receipt["source_ref"] + "#feedback"
        and payload["source_receipt_sha256"] == digest(receipt) and payload["feedback_sha256"] == digest(record)
        and payload["coverage"] == source["coverage"] and {fb._key(x) for x in record["coverage"]} == expected
        and receipt["grant_sha256"] == descriptor["grant_sha256"] and receipt["authority_sha"] == descriptor["authority_sha"]
        and receipt["actor_ref"] == payload["actor_ref"] == record["source"]["member_id"] == descriptor["actor_ref"]
        and receipt["user_feedback_ref"] == payload["user_feedback_ref"] == record["source"]["evidence_ref"]
        and receipt["policy_ref"] == payload["policy_ref"] == descriptor["policy_ref"])
    return {"source": "agent-transcribed" if trusted else "unverified", "feedback": record}


def operation_source(context, reference, kind, origin):
    """Resolve a typed source against its operation's signed historical grant."""
    state = require_context(context)
    receipt, payload = state["host"].sources_archive.load(reference)
    descriptor, _ = issuance(context, origin)
    _bind_receipt(context, receipt, descriptor)
    if (receipt["source_type"] != kind or receipt["grant_sha256"] != descriptor["grant_sha256"]
            or receipt["actor_ref"] != descriptor["actor_ref"] or receipt["authority_sha"] != descriptor["authority_sha"]):
        raise OperationError("source kind or historical authorization mismatch")
    return receipt, payload


def _bind_receipt(context, receipt, descriptor):
    from .local_operation_adapter import _relative
    state = require_context(context)
    fingerprints = descriptor["source_fingerprints"]
    if len(fingerprints) != 1 or not fingerprints[0]["ref"].startswith("git/orrery/operation-inputs-v1/"):
        raise OperationError("source original input locator invalid")
    snapshot = read_json(state["host"].common / _relative(fingerprints[0]["ref"][4:]))
    if digest(snapshot) != fingerprints[0]["sha256"]:
        raise OperationError("source original input snapshot changed")
    if (receipt["policy_revision"] != snapshot["policy"]["revision"] or receipt["policy_ref"] != descriptor["policy_ref"]
            or any(receipt[k] != descriptor[k] for k in ("grant_ref", "grant_revision", "grant_sha256", "authority_sha", "actor_ref"))):
        raise OperationError("source policy, grant or executor binding mismatch")
