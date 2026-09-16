"""Verified package delivery -> query-only local role inbox, never a sender."""
from __future__ import annotations

import copy
import re
from pathlib import Path

from . import collaboration as c, coordination_events as events, coordination_delivery as queue
from .local_operation_adapter import resume_local_context
from .operation_context import OperationError, digest, issuance, read_json, require_context
from .operation_source_evidence import operation_source
from .task_operations import binding_reference, event_hash, query_operations


ROLE = "execution-coordination"
PURPOSE = "verified-delivery-inspection-v1"
MARKER = "await-delivery-inspection"
TEXT = "该版本交付的验证已通过，结果待查看"
_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:@-]{0,159}")
_HASH = r"[0-9a-f]{64}"


def is_package_query_event(value):
    """Classification only. A marker is not proof of a verified delivery.

    Source authenticity is checked by queue_verified_delivery, not this pure
    lifecycle projection. Require the whole namespaced shape, not next_event alone.
    """
    facts = value.get("facts", {})
    refs = value.get("source_references", [])
    patterns = [r"binding:[0-9a-f]{32}", r"task-operation:[A-Za-z0-9._:@-]{1,160}",
        "task-operation-sha256:" + _HASH, r"task-operation-revision:[1-9][0-9]{0,9}",
        r"validation-source:[A-Za-z0-9][A-Za-z0-9._:@#/-]{0,255}",
        "validation-receipt-sha256:" + _HASH, "delivery-scope-sha256:" + _HASH,
        "verified-delivery-origin:" + _HASH]
    return (value.get("event_type") == "validation-passed" and
        facts.get("validation_status") == "passed" and facts.get("next_event") == MARKER and
        set(facts) == {"validation_status", "next_event", "candidate_sha"} and
        isinstance(facts.get("candidate_sha"), str) and re.fullmatch(r"[0-9a-f]{40}", facts["candidate_sha"]) is not None and
        isinstance(value.get("event_key"), str) and re.fullmatch("verified-delivery:" + _HASH, value["event_key"]) is not None and
        value["event_key"] == "verified-delivery:" + value.get("binding_ref", "") and
        len(refs) == len(patterns) and all(sum(isinstance(ref, str) and re.fullmatch(pattern, ref) is not None
            for ref in refs) == 1 for pattern in patterns) and
        "verified-delivery-origin:" + value.get("binding_ref", "") in refs and
        value.get("route", {}).get("first_target") == ROLE)


def _owner(root, member_id, host_id):
    config = c.load_collaboration_config(root)
    identity = c.inspect_worktree_identity(root, config)
    if (config.project_mode != "personal" or identity["member_id"] != member_id or
            identity["host_id"] != host_id or Path(identity["worktree_path"]).resolve() != root.resolve()):
        raise OperationError("local Personal member/host and exact project required")
    return identity


def _verified(context, root, identity, operation_id):
    state = require_context(context)
    descriptor = state["record"]
    project = read_json(root / ".project-orrery.json")["name"]
    if (descriptor.get("adapter") != "local" or descriptor.get("mode") not in {"read", "write"} or
            Path(state["host"].root).resolve() != root.resolve() or descriptor["project_ref"] != project or
            descriptor["worktree_ref"] != identity["worktree_id"] or
            descriptor["actor_ref"] != identity["member_id"] or descriptor["host_ref"] != identity["host_id"]):
        raise OperationError("source context is not this local project/worktree/member/host")
    snapshot = query_operations(context)  # Never accept a caller cursor or a claimed passed flag.
    rows = snapshot["events"]
    if (snapshot["pending_operations"] or snapshot["intent_revision"] != len(rows) or
            snapshot["cursor"] != {"revision": len(rows), "event_sha256": rows[-1]["event_sha256"] if rows else None}):
        raise OperationError("complete durable operation prefix required")
    previous = None
    for index, row in enumerate(rows, 1):
        if row["revision"] != index or row["previous_event_sha256"] != previous or row["event_sha256"] != event_hash(row):
            raise OperationError("operation prefix hash or revision mismatch")
        previous = row["event_sha256"]
    selected = [row for row in rows if row["operation_id"] == operation_id and row["kind"] == "delivery"]
    if len(selected) != 1:
        raise OperationError("one exact completed delivery operation required")
    delivery = selected[0]
    payload = delivery["payload"]
    binds = [row for row in rows if row["kind"] == "bind" and row["revision"] < delivery["revision"] and
        row["workstream_id"] == delivery["workstream_id"] and
        binding_reference(row["workstream_id"], row["payload"]) == delivery["binding_ref"]]
    if len(binds) != 1:
        raise OperationError("unique original package binding required")
    binding = binds[0]["payload"]
    origin, catalog = issuance(context, delivery["context_ref"])
    bind_origin, _ = issuance(context, binds[0]["context_ref"])
    for issued in (origin, bind_origin):
        if (issued.get("adapter") != "local" or any(issued[k] != descriptor[k]
                for k in ("project_ref", "worktree_ref", "actor_ref", "host_ref"))):
            raise OperationError("original issuance project/worktree/executor mismatch")
    packages = [package for package in catalog["packages"] if package["workstream_id"] == delivery["workstream_id"]
                and package["binding"] == binding]
    if len(packages) != 1 or type(binding["registry_revision"]) is not int or binding["registry_revision"] < 1:
        raise OperationError("original authorized plan/package/registry binding missing")
    coverage = payload["coverage"]
    if (not coverage or not isinstance(payload["head_oid"], str) or
            not re.fullmatch(r"[0-9a-f]{40}", payload["head_oid"]) or
            any(row["plan_id"] != binding["plan_id"] or row["package_id"] != binding["package_id"] or
                row["delivery_ref"] != payload["delivery_ref"] or row["version"] != payload["head_oid"] for row in coverage)):
        raise OperationError("exact supported HEAD/coverage required")
    covered = [row["scope_ref"] for row in coverage]
    required = set(packages[0]["required_scopes"])
    if (len(set(covered)) != len(covered) or not set(covered) <= required or
            sorted(payload["remaining_scope"]) != sorted(required - set(covered)) or
            payload["completeness"] != ("partial" if payload["remaining_scope"] else "complete")):
        raise OperationError("partial scope does not match authorized coverage")
    refs = payload["validation_refs"]
    if not isinstance(refs, list) or len(refs) != 1:
        raise OperationError("one exact signed validation source required")
    receipt, validation = operation_source(context, refs[0], "validation", delivery["context_ref"])
    if (validation["result"] != "passed" or validation["head_oid"] != payload["head_oid"] or
            validation["delivery_ref"] != payload["delivery_ref"] or validation["coverage"] != coverage or
            receipt["source_type"] != "validation" or receipt["source_ref"] != refs[0]):
        raise OperationError("signed validation does not prove this exact delivery")
    summary = {"project_ref": project, "workstream_id": delivery["workstream_id"],
        "binding_ref": delivery["binding_ref"], "plan_id": binding["plan_id"], "package_id": binding["package_id"],
        "registry_revision": binding["registry_revision"], "delivery_ref": payload["delivery_ref"],
        "version": payload["head_oid"], "coverage": copy.deepcopy(coverage),
        "remaining_scope": copy.deepcopy(payload["remaining_scope"]), "completeness": payload["completeness"],
        "operation_id": operation_id, "operation_sha256": delivery["event_sha256"],
        "validation_source_ref": refs[0], "validation_receipt_sha256": digest(receipt)}
    origin_hash = digest([PURPOSE, project, descriptor["worktree_ref"], delivery["workstream_id"], binding, ROLE])
    sources = [delivery["binding_ref"], "task-operation:" + operation_id,
        "task-operation-sha256:" + delivery["event_sha256"], "task-operation-revision:" + str(delivery["revision"]),
        "validation-source:" + refs[0], "validation-receipt-sha256:" + digest(receipt),
        "delivery-scope-sha256:" + digest(summary), "verified-delivery-origin:" + origin_hash]
    return summary, {"event_key": "verified-delivery:" + origin_hash, "workstream_id": delivery["workstream_id"],
        "worktree_id": descriptor["worktree_ref"], "binding_ref": origin_hash, "event_type": "validation-passed",
        "occurred_at": receipt["recorded_at"], "source_references": sources,
        "facts": {"validation_status": "passed", "candidate_sha": payload["head_oid"], "next_event": MARKER}}


def queue_verified_delivery(project_root, *, context_ref, operation_id, member_id, host_id, apply=False):
    """Verify through original readers, then optionally append to the fixed role box.

    The explicit local queue operation supplies its own Personal boundary. Neither
    the read context nor `apply` grants native maintenance or delivery-write rights.
    """
    result = {"status": "rejected", "writes_performed": False, "completed_steps": [],
        "automatic_retry_allowed": False, "execution_capability": False, "network_performed": False,
        "model_calls": 0, "notification_sent": False, "acceptance_written": False, "route_target": ROLE}
    stage, mutation = "verify", False
    try:
        if (type(apply) is not bool or not isinstance(project_root, (str, Path)) or not str(project_root).strip() or
                any(not isinstance(v, str) or not _TOKEN.fullmatch(v) for v in (context_ref, operation_id, member_id, host_id))):
            raise OperationError("bounded exact local queue inputs required")
        root = Path(project_root).expanduser().absolute()
        identity = _owner(root, member_id, host_id)
        context = resume_local_context(root, context_ref)
        summary, fields = _verified(context, root, identity, operation_id)
        result.update(summary=summary, message=TEXT, item_key=fields["event_key"])
        stage = "inspect"
        inbox = events.load_coordination_inbox(root)
        histories = [row["events"] for row in inbox["histories"] if row["event_key"] == fields["event_key"]]
        if len(histories) > 1:
            raise OperationError("ambiguous event history")
        chain = histories[0] if histories else []
        prior = chain[-1] if chain else None
        same = prior is not None and all(prior[k] == fields[k] for k in
            ("workstream_id", "worktree_id", "binding_ref", "event_type", "facts")) and set(prior["source_references"]) == set(fields["source_references"])
        if prior is not None:
            if not is_package_query_event(prior):
                raise OperationError("existing event is not this package query chain")
            old_revision = int(next(ref.split(":")[-1] for ref in prior["source_references"]
                                    if ref.startswith("task-operation-revision:")))
            new_revision = int(next(ref.split(":")[-1] for ref in fields["source_references"]
                                    if ref.startswith("task-operation-revision:")))
            if not same and new_revision <= old_revision:
                raise OperationError("older or conflicting delivery cannot replace the role item")
        event = prior if same else events.build_coordination_event(**fields,
            revision=prior["revision"] + 1 if prior else 1,
            previous_event_sha256=events.coordination_event_sha256(prior) if prior else None)
        if not is_package_query_event(event):
            raise OperationError("source cannot be represented by the package query event")
        queued = queue.load_coordination_deliveries(root)
        matches = [row["records"] for row in queued["histories"] if row["item_key"] == fields["event_key"]]
        if len(matches) > 1:
            raise OperationError("ambiguous role queue")
        records = matches[0] if matches else []
        result.update(event_id=event["event_id"], source_identity_sha256=fields["binding_ref"],
                      source_identity_use="package-source-association-only", queue_revision=len(records))
        if not apply:
            return {**result, "status": "preview", "event_would_append": not same,
                    "current_action": records[-1]["action"] if records else None}
        # Recheck actual local identity and the original source capability before
        # publication; this is not a scope refresh or a recording permission.
        if _owner(root, member_id, host_id) != identity:
            raise OperationError("local queue identity changed")
        require_context(context)
        stage = "event"
        if not same:
            mutation = True
            events.append_coordination_event(root, event, expected_revision=prior["revision"] if prior else 0)
            result["writes_performed"] = True
        result["completed_steps"].append("event")
        stage = "queue"
        tips = [row for row in events.load_coordination_inbox(root)["current_events"]
                if row["event_key"] == fields["event_key"]]
        if tips != [event]:
            raise OperationError("package event advanced before queue publication")
        mutation = True
        outcome = queue.queue_coordination_delivery(root, item_key=fields["event_key"], source_event_id=event["event_id"],
            route_target=ROLE, expected_revision=len(records), recorded_at=event["occurred_at"])
        result["writes_performed"] = result["writes_performed"] or outcome["writes_performed"]
        result["completed_steps"].append("queue")
        stage = "readback"
        final = queue.load_coordination_deliveries(root)
        tips = [row for row in events.load_coordination_inbox(root)["current_events"]
                if row["event_key"] == fields["event_key"]]
        current = [row for row in final["current_records"] if row["item_key"] == fields["event_key"]]
        if (tips != [event] or len(current) != 1 or current[0]["source_event_id"] != event["event_id"] or current[0]["route_target"] != ROLE or
                current[0]["source_event_sha256"] != events.coordination_event_sha256(event)):
            raise OperationError("queue final readback mismatch")
        result.update(status="queued" if current[0]["action"] == "queued" else "already-recorded",
                      current_action=current[0]["action"], queue_revision=current[0]["revision"],
                      deduplicated=same and outcome["deduplicated"])
        result["completed_steps"].append("readback")
        return result
    except (Exception, KeyboardInterrupt) as exc:
        result.update(status="indeterminate" if mutation else "rejected", failed_stage=stage,
                      reason_code=type(exc).__name__)
        if mutation:
            result["writes_performed"] = None
        return result
