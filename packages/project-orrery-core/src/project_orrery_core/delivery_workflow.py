"""One explicit source-first delivery; no prepare, scheduler or second ledger."""
from __future__ import annotations

import copy
import re
from pathlib import Path

from . import collaboration, execution_planning, worktree_participation

from .operation_context import OperationError, canonical, digest, privacy, require_context
from .operation_source_evidence import operation_source, record_source, resolve_source
from .task_operations import binding_reference, query_operations, record_operation


def _text(value):
    if not isinstance(value, str) or not value or len(value) > 160:
        raise OperationError("bounded explicit workflow reference required")
    privacy(value)
    return value


def _intent(context, request):
    required = {"intent_id", "workstream_id", "validation"}
    optional = {"remaining_scope", "completeness", "artifact_sha256", "review_refs", "validation_refs"}
    if not isinstance(request, dict) or not required <= request.keys() or request.keys() - required - optional:
        raise OperationError("unsupported workflow fields")
    if len(canonical(request)) > 64 * 1024:
        raise OperationError("workflow byte limit")
    privacy(request)
    state = require_context(context)
    descriptor = state["record"]
    if descriptor.get("adapter") != "local" or descriptor["mode"] != "write":
        raise OperationError("workflow requires an existing current local write context")
    packages = state["host"].catalog["packages"]
    if len(packages) != 1:
        raise OperationError("workflow requires one exact authorized package")
    package = packages[0]
    grant = state["snapshot"]["grant"]
    if (_text(request["workstream_id"]) != package["workstream_id"] or
            "delivery" not in grant["permitted_operation_kinds"]):
        raise OperationError("workflow target or delivery not granted")
    validation = request["validation"]
    fields = {"delivery_ref", "head_oid", "coverage", "result", "evidence_ref"}
    if not isinstance(validation, dict) or set(validation) != fields:
        raise OperationError("exact single validation required")
    _text(validation["delivery_ref"])
    if (not isinstance(validation["head_oid"], str) or
            not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", validation["head_oid"]) or
            validation["head_oid"] not in state["snapshot"]["validation_heads"] or
            validation["result"] != "passed" or
            validation["evidence_ref"] not in package["input_refs"]):
        raise OperationError("validation version, result or input not granted")
    coverage = validation["coverage"]
    if not isinstance(coverage, list) or not 1 <= len(coverage) <= 64:
        raise OperationError("bounded nonempty explicit coverage required")
    scopes = []
    for row in coverage:
        if not isinstance(row, dict) or set(row) != {"plan_id", "package_id", "scope_ref", "delivery_ref", "version"}:
            raise OperationError("exact coverage fields required")
        if (row["plan_id"] != package["binding"]["plan_id"] or row["package_id"] != package["binding"]["package_id"] or
                row["delivery_ref"] != validation["delivery_ref"] or row["version"] != validation["head_oid"] or
                row["scope_ref"] not in package["required_scopes"]):
            raise OperationError("coverage outside exact delivery or grant")
        scopes.append(_text(row["scope_ref"]))
    if len(set(scopes)) != len(scopes):
        raise OperationError("duplicate coverage scope")
    # Owner namespace deliberately excludes mutable target/grant/payload. A
    # changed target under the same owner's intent must hit the old receipt.
    namespace = {k: descriptor[k] for k in ("project_ref", "worktree_ref", "actor_ref", "host_ref")}
    source_ref = "workflow-validation:" + digest([namespace, _text(request["intent_id"])])
    remaining = sorted(set(package["required_scopes"]) - set(scopes))
    delivery = {k: copy.deepcopy(validation[k]) for k in ("delivery_ref", "head_oid", "coverage")}
    delivery.update(remaining_scope=remaining, completeness="partial" if remaining else "complete",
                    artifact_sha256=None, review_refs=[], validation_refs=[source_ref])
    if any(request[k] != delivery[k] for k in optional if k in request):
        raise OperationError("explicit derived field differs from canonical intent")
    return state, package, copy.deepcopy(validation), source_ref, delivery


def deliver_workflow(context, **request):
    """Resume explicitly with the same request; unknown outcomes never retry here.

    Only a real signed validation source fixes the canonical intent. No source
    receipt, signature, context locator or grant descriptor is returned by CLI.
    """
    result = {"status": "rejected", "completed_steps": [], "writes_performed": False,
              "automatic_retry_allowed": False, "execution_capability": False, "model_calls": 0}
    stage = "validate"
    mutation = False
    try:
        state, package, validation, source_ref, payload = _intent(context, request)
        workstream = package["workstream_id"]
        binding = package["binding"]
        bound_ref = binding_reference(workstream, binding)
        keys = {kind: "workflow-" + kind + "-" + digest(source_ref) for kind in ("bind", "delivery")}
        result["recovery"] = {"intent_id": request["intent_id"], "source_ref": source_ref,
                              "binding_ref": bound_ref, "stage_keys": keys}
        stage = "query"
        before = query_operations(context)  # Full prefix, never a caller cursor.
        expected = {"bind": (None, binding), "delivery": (bound_ref, payload)}
        for event in before["events"]:
            own = event["idempotency_key"] in keys.values()
            if own:
                kind = next(k for k in keys if keys[k] == event["idempotency_key"])
                if (event["kind"] != kind or event["workstream_id"] != workstream or
                        (event["binding_ref"], event["payload"]) != expected[kind]):
                    raise OperationError("workflow stage idempotency conflict")
            if event["operation_id"] in before["pending_operations"] and not own:
                raise OperationError("unrelated pending operation requires its original explicit recovery")
        binds = [e for e in before["events"] if e["kind"] == "bind" and
                 e["workstream_id"] == workstream and e["payload"] == binding]
        deliveries = [e for e in before["events"] if e["kind"] == "delivery" and
                      e["binding_ref"] == bound_ref and e["payload"]["delivery_ref"] == payload["delivery_ref"]]
        if len(binds) > 1 or len(deliveries) > 1 or any(
                {k: v for k, v in e["payload"].items() if k != "validation_refs"} !=
                {k: v for k, v in payload.items() if k != "validation_refs"} for e in deliveries):
            raise OperationError("existing binding or delivery conflicts with canonical intent")
        if deliveries:
            # A fresh intent may refer to the same immutable delivered result.
            # Verify its original single source under this exact grant before
            # accepting the old event; never rewrite its validation reference.
            refs = deliveries[0]["payload"]["validation_refs"]
            if not isinstance(refs, list) or len(refs) != 1:
                raise OperationError("existing delivery requires one exact validation")
            _, prior_validation = operation_source(context, refs[0], "validation", state["record"]["context_id"])
            if prior_validation != validation:
                raise OperationError("existing delivery validation differs")
        if not binds and "bind" not in state["snapshot"]["grant"]["permitted_operation_kinds"]:
            raise OperationError("new binding not granted")
        stage = "source"
        existing = resolve_source(context, source_ref)
        if existing is None:
            mutation = True
            result["writes_performed"] = None
            record_source(context, source_type="validation", source_ref=source_ref, payload=validation)
            result["writes_performed"] = True
        # Read back even a newly written source. Historical validation and
        # exact current policy/grant comparison work across same-grant contexts.
        receipt, original = operation_source(context, source_ref, "validation", state["record"]["context_id"])
        if original != validation:
            raise OperationError("workflow source intent conflict")
        result["source_sha256"] = digest(receipt)
        result["completed_steps"].append("source")
        if deliveries:
            expected["delivery"] = (bound_ref, deliveries[0]["payload"])
        for kind in ("bind", "delivery"):
            stage = kind
            matches = binds if kind == "bind" else deliveries
            event = matches[0] if matches else None
            if event is None or event["operation_id"] in before["pending_operations"]:
                # Existing pending event keeps original key, payload and CAS.
                mutation = True
                result["writes_performed"] = None
                current = query_operations(context)
                outcome = record_operation(context, workstream_id=workstream, kind=kind,
                    binding_ref=expected[kind][0], payload=expected[kind][1],
                    idempotency_key=event["idempotency_key"] if event else keys[kind],
                    expected_revision=event["revision"] - 1 if event else current["intent_revision"])
                event = outcome["event"]
                result["writes_performed"] = True
            result[kind + "_operation_ref"] = event["operation_id"]
            result["completed_steps"].append(kind)
        stage = "readback"
        final = query_operations(context)
        if (final["events"][:len(before["events"])] != before["events"] or final["pending_operations"] or
                final["cursor"]["revision"] != final["intent_revision"] or
                final["cursor"]["event_sha256"] != (final["events"][-1]["event_sha256"] if final["events"] else None)):
            raise OperationError("workflow final prefix or cursor mismatch")
        for kind in ("bind", "delivery"):
            events = [e for e in final["events"] if e["operation_id"] == result[kind + "_operation_ref"]
                      and e["workstream_id"] == workstream and e["kind"] == kind
                      and (e["binding_ref"], e["payload"]) == expected[kind]]
            if len(events) != 1:
                raise OperationError("workflow final operation mismatch")
        result.update(status="completed", cursor=final["cursor"], binding_ref=bound_ref,
                      delivery_ref=payload["delivery_ref"], completeness=payload["completeness"],
                      coverage=payload["coverage"], remaining_scope=payload["remaining_scope"],
                      deduplicated=not mutation)
        result["completed_steps"].append("readback")
    except (Exception, KeyboardInterrupt) as exc:
        # A raised writer can already have published. Preserve an unknown
        # outcome, including cancellation, and do not guess or roll it back.
        unknown_read = stage != "validate" and not isinstance(exc, OperationError)
        result.update(status="indeterminate" if mutation or unknown_read else "rejected", failed_stage=stage,
                      reason_code=type(exc).__name__)
        if mutation:
            result["writes_performed"] = None
    return result


def _local_request(request):
    """Reject malformed intentions before any native observation or write.

    Exact package/version/evidence authorization remains in _intent after prepare.
    This check neither accepts evidence nor manufactures a recording capability.
    """
    required = {"intent_id", "workstream_id", "validation"}
    optional = {"remaining_scope", "completeness", "artifact_sha256", "review_refs", "validation_refs"}
    if (not isinstance(request, dict) or not required <= request.keys() or
            request.keys() - required - optional or len(canonical(request)) > 64 * 1024):
        raise OperationError("bounded delivery intention required")
    privacy(request)
    _text(request["intent_id"])
    _text(request["workstream_id"])
    for key in ("remaining_scope", "review_refs", "validation_refs"):
        if key in request:
            values = request[key]
            if not isinstance(values, list) or len(values) > 64:
                raise OperationError("bounded optional references required")
            for value in values:
                _text(value)
    if ("completeness" in request and request["completeness"] not in {"partial", "complete"} or
            request.get("artifact_sha256") is not None):
        raise OperationError("unsupported optional delivery intention")
    validation = request["validation"]
    if (not isinstance(validation, dict) or set(validation) !=
            {"delivery_ref", "head_oid", "coverage", "result", "evidence_ref"} or
            not isinstance(validation["head_oid"], str) or
            not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", validation["head_oid"]) or
            validation["result"] != "passed"):
        raise OperationError("exact validation intention required")
    for key in ("delivery_ref", "evidence_ref"):
        _text(validation[key])
    rows = validation["coverage"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 64:
        raise OperationError("bounded nonempty coverage required")
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"plan_id", "package_id", "scope_ref", "delivery_ref", "version"}:
            raise OperationError("exact coverage shape required")
        for value in row.values():
            _text(value)


def _local_target(root, *, actor_ref, host_ref, workstream_id):
    """Same local Personal maintenance boundary as explicit native sync.

    The invocation requests an authorized local operation, not an HTTP/record
    capability. Check actual configuration and binding, never caller owner flags.
    Return only CAS conditions; they do not grant permissions to other callers.
    """
    c = collaboration
    status = c.inspect_worktree_status(root)
    identity, session = status["identity"], status["session"]["record"]
    if (not isinstance(session, dict) or status["session"]["state"] not in {"current", "stale"} or
            c.load_collaboration_config(root).project_mode != "personal" or
            session["project_mode"] != "personal" or identity["is_primary"] or
            Path(identity["worktree_path"]).resolve() != root.resolve() or
            session["workstream_id"] != workstream_id or not session.get("expected_writes") or
            any(session[key] != identity[key] for key in ("worktree_id", "branch", "member_id", "host_id")) or
            actor_ref != identity["member_id"] or host_ref != identity["host_id"] or
            session["active_host_id"] != identity["host_id"] or session["observability"] != "local" or
            session["lifecycle_phase"] in {"closed", "integrated"} or session["runtime_condition"] != "active" or
            not isinstance(session.get("platform_session"), dict) or
            not session["platform_session"].get("adapter") or not session["platform_session"].get("session_id") or
            not c._session_scope_gate(session)["allowed"]):
        raise OperationError("current local Personal executor and authorized scope required")
    participation = worktree_participation.inspect_participation_identity(root, identity=identity,
        session=session, session_state=status["session"]["state"])
    event = participation.get("event") or {}
    if (event.get("participant_kind") != "workstream" or event.get("workstream_role") != "primary" or
            event.get("workstream_id") != workstream_id or event.get("worktree_id") != identity["worktree_id"] or
            event.get("claim_state") != "active" or event.get("participation_state") != "active" or
            any(f.get("code") not in {"participation-identity-stale", "workstream-participation-session-unavailable"}
                for f in participation.get("findings", []))):
        raise OperationError("existing unique active primary participation required")
    return {"session_version": c.workstream_session_version(session),
            "identity": {key: identity[key] for key in c._SESSION_IDENTITY_FIELDS}}


def deliver_local_workflow(project_root, *, policy_path, grant_id, actor_ref, host_ref, author_sha,
                           request, native_recovery=None):
    """One explicit local resumption: native maintenance, prepare, then delivery.

    Record-only callers keep deliver_workflow; a record grant never selects this
    path. No stage rolls back another, automatically retries, or grants source use.
    """
    result = {"status": "rejected", "completed_steps": [], "failed_stage": "validate",
              "writes_performed": False, "execution_capability": False, "model_calls": 0,
              "automatic_retry_allowed": False,
              "native_sync": {"status": "not-attempted", "writes_performed": False},
              "prepare": {"status": "not-attempted"}, "delivery": {"status": "not-attempted"}}
    stage = "validate"
    try:
        _local_request(request)
        if (not isinstance(project_root, (str, Path)) or not str(project_root).strip() or
                any(not isinstance(v, str) or not v.strip() for v in (policy_path, grant_id, actor_ref, host_ref)) or
                not isinstance(author_sha, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", author_sha)):
            raise OperationError("explicit local target and existing author inputs required")
        root = Path(project_root).expanduser().absolute()
        target = _local_target(root, actor_ref=actor_ref, host_ref=host_ref, workstream_id=request["workstream_id"])
        stage = "native-sync"
        prepared = execution_planning.prepare_operation_with_native_sync(root, policy_path=policy_path,
            grant_id=grant_id, actor_ref=actor_ref, host_ref=host_ref, author_sha=author_sha,
            native_target=target, native_recovery=native_recovery)
        native = prepared["native_sync"]
        # An allowlist prevents an issued descriptor, context locator or future
        # credential field in prepare from leaking through the composed result.
        result["native_sync"] = {key: native[key] for key in (
            "status", "writes_performed", "steps_completed", "local_work_allowed", "automatic_retry_allowed",
            "pending_write", "original_conditions", "resume") if key in native}
        result["writes_performed"] = native.get("writes_performed")
        if "native_recovery" in prepared:
            result["native_recovery"] = prepared["native_recovery"]
        if native.get("status") == "indeterminate":
            result.update(status="indeterminate", failed_stage=stage)
            return result
        if prepared.get("prepare_attempted"):
            result["completed_steps"].append("native-sync")
            stage = "prepare"
            result["prepare"] = {"status": prepared["status"],
                                 "completed": prepared.get("prepare_completed") is True}
        if prepared.get("prepare_completed") is not True:
            result.update(status="needs-revalidation", failed_stage=stage)
            # Issuance can publish before losing its return value. This is
            # separate from the known native maintenance result above.
            if prepared.get("prepare_outcome") == "unconfirmed":
                result["prepare"]["outcome"] = "unconfirmed"
                result.update(status="indeterminate", writes_performed=None)
            return result
        result["completed_steps"].append("prepare")
        result["writes_performed"] = True  # A fresh context was issued.
        stage = "delivery"
        delivery = deliver_workflow(prepared["context"], **request)
        result["delivery"] = delivery
        result["status"] = delivery["status"]
        result["failed_stage"] = None if delivery["status"] == "completed" else stage
        if delivery.get("writes_performed") is None:
            result["writes_performed"] = None
        if delivery["status"] == "completed":
            result["completed_steps"].extend(["delivery", "readback"])
        return result
    except (Exception, KeyboardInterrupt) as exc:
        result.update(status="rejected" if stage == "validate" else "indeterminate",
                      failed_stage=stage, reason_code=type(exc).__name__)
        if stage != "validate":
            result["writes_performed"] = None
        return result
