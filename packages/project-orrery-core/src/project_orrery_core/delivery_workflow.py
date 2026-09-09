"""One explicit source-first delivery; no prepare, scheduler or second ledger."""
from __future__ import annotations

import copy
import re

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
