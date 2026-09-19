"""Bounded intent/owner/receipt operation journal and package history projection."""
from __future__ import annotations

import copy
import datetime as dt
import os
import re

from . import feedback_coverage as feedback
from .operation_context import (OperationError, NeedsRevalidation, canonical, digest, evidence, privacy, publish,
                                read_json, require_context, shape, controlled_feedback_root, issuance, currentness_claims)
from .schema import _read_schema

SCHEMA = _read_schema("task-operation-v1.json")
SCHEMA_V2 = _read_schema('task-operation-v2.json')
MAX_OPERATIONS = 256


def validate_catalog(catalog):
    version = catalog.get('catalog_version', 1)
    if version not in (1, 2) or type(version) is not int:
        raise OperationError('unsupported catalog version')
    policy = catalog["policy"]
    if (not isinstance(policy, dict) or set(policy) != {"ref", "actors", "agent_transcription"}
            or type(policy["agent_transcription"]) is not bool or not isinstance(policy["actors"], list)
            or not 1 <= len(policy["actors"]) <= 16 or len(set(policy["actors"])) != len(policy["actors"])):
        raise OperationError("invalid controlled policy")
    identities = set()
    for package in catalog["packages"]:
        fields = {"workstream_id", "binding", "required_scopes", "requires_review", "input_refs"}
        if version == 2:
            fields.add('acceptance_policy')
        if set(package) != fields:
            raise OperationError("invalid registry package")
        shape(package["binding"], SCHEMA["allOf"][0]["then"]["properties"]["payload"])
        shape(package["workstream_id"], SCHEMA["properties"]["workstream_id"])
        if (type(package["requires_review"]) is not bool or not isinstance(package["required_scopes"], list)
                or not 1 <= len(package["required_scopes"]) <= 64 or not isinstance(package["input_refs"], list)
                or len(package["input_refs"]) > 64):
            raise OperationError("invalid registry requirements")
        key = (package["binding"]["plan_id"], package["binding"]["package_id"])
        if key in identities:
            raise OperationError("duplicate registry package")
        identities.add(key)
        if version == 2:
            from .acceptance_responsibility import validate_policy
            validate_policy(package['acceptance_policy'], package)


def event_hash(record):
    return digest({k: v for k, v in record.items() if k != "event_sha256"})


def validate_operation(record):
    if len(canonical(record)) > 128 * 1024:
        raise OperationError("operation byte limit")
    version = record.get('schema_version')
    if type(version) is not int or version not in (1, 2):
        raise OperationError('unsupported operation version')
    shape(record, SCHEMA if version == 1 else SCHEMA_V2)
    privacy(record)
    if (record["revision"] == 1) != (record["previous_event_sha256"] is None):
        raise OperationError("operation prior hash/revision mismatch")
    if record["event_sha256"] != event_hash(record):
        raise OperationError("operation hash mismatch")


def binding_reference(workstream_id, binding):
    return "binding:" + digest([workstream_id, binding])[:32]


def _load(context):
    host = require_context(context)["host"]
    return _load_host_events(host)


def _load_host_events(host):
    directory = host.store / "events"
    feedback._ancestors(directory)
    if not directory.exists():
        return []
    records = []
    with os.scandir(directory) as children:
        for count, entry in enumerate(children, 1):
            if count > 2 * MAX_OPERATIONS:
                raise OperationError("operation entry limit")
            path = directory / entry.name
            feedback._safe(path, directory=False)
            if re.fullmatch(r"\.pending-[0-9a-f]{32}\.tmp", entry.name):
                continue
            if not re.fullmatch(r"[0-9]{10}\.json", entry.name) or len(records) >= MAX_OPERATIONS:
                raise OperationError("invalid operation entry or count")
            record = read_json(path)
            validate_operation(record)
            if path.name != f"{record['revision']:010d}.json":
                raise OperationError("operation filename mismatch")
            records.append(record)
    records.sort(key=lambda item: item["revision"])
    previous = None
    ids, keys = set(), set()
    for revision, record in enumerate(records, 1):
        if record["revision"] != revision or record["previous_event_sha256"] != previous:
            raise OperationError("operation chain gap/fork")
        if record["operation_id"] in ids or record["idempotency_key"] in keys:
            raise OperationError("operation identity/idempotency fork")
        previous = record["event_sha256"]
        ids.add(record["operation_id"])
        keys.add(record["idempotency_key"])
    return records


def _receipt_path(context, event):
    return require_context(context)["host"].store / "receipts" / (event["event_sha256"] + ".json")


def _receipt(context, event):
    path = _receipt_path(context, event)
    feedback._ancestors(path.parent)
    if not os.path.lexists(path):
        return None
    result = read_json(path)
    if set(result) != {"operation_sha256", "result", "receipt_sha256"} or result["operation_sha256"] != event["event_sha256"]:
        raise OperationError("operation receipt binding mismatch")
    if result["receipt_sha256"] != digest({k: v for k, v in result.items() if k != "receipt_sha256"}):
        raise OperationError("operation receipt hash mismatch")
    return result["result"]


def _coverage_key(item):
    return tuple(item[k] for k in ("plan_id", "package_id", "scope_ref", "delivery_ref", "version"))


def _package(context, bind):
    _, catalog = issuance(context, bind["context_ref"])
    candidates = [item for item in catalog["packages"] if item["workstream_id"] == bind["workstream_id"]
                  and item["binding"] == bind["payload"]]
    if len(candidates) != 1:
        raise OperationError("binding is not in effective controlled registry")
    return candidates[0]


def _find_delivery(state, ref):
    if ref not in state["deliveries"]:
        raise OperationError("delivery reference unresolved")
    return state["deliveries"][ref]


def _check_coverage(state, coverage):
    if not coverage:
        raise OperationError("explicit nonempty coverage required")
    for item in coverage:
        delivery = _find_delivery(state, item["delivery_ref"])
        if item not in delivery["coverage"]:
            raise OperationError("exact delivery coverage/version mismatch")


def _feedback_result(context, payload, state, origin):
    if require_context(context)["record"].get("adapter") == "local":
        from .operation_source_evidence import local_feedback_result
        return local_feedback_result(context, payload, state, origin)
    record = evidence(context, payload["feedback_ref"], payload["feedback_sha256"])
    if record is None:
        return {"source": "unverified", "feedback": None}
    feedback.validate_feedback(record)
    receipt = evidence(context, payload["source_receipt_ref"], payload["source_receipt_sha256"])
    descriptor, catalog = issuance(context, origin)
    expected = {"kind": "agent-transcribed", "policy_ref": descriptor["policy_ref"],
                "policy_sha256": descriptor["policy_sha256"], "actor_ref": payload["actor_ref"],
                "user_feedback_ref": payload["user_feedback_ref"], "feedback_sha256": payload["feedback_sha256"],
                "delivery_semantics_sha256": digest(payload["coverage"]), "explicit": True}
    trusted = (receipt == expected and payload["policy_ref"] == descriptor["policy_ref"]
               and payload["actor_ref"] in catalog["policy"]["actors"])
    user_feedback = evidence(context, payload["user_feedback_ref"])
    trusted = trusted and user_feedback == {"explicit": True, "feedback_sha256": payload["feedback_sha256"],
                                            "delivery_semantics_sha256": digest(payload["coverage"])}
    if trusted:
        expected_coverage = {(state["workstream_id"], item["delivery_ref"], item["version"], item["scope_ref"])
                             for item in payload["coverage"]}
        actual = {feedback._key(item) for item in record["coverage"]}
        trusted = expected_coverage == actual and record["source"]["member_id"] == payload["actor_ref"]
    return {"source": "agent-transcribed" if trusted else "unverified", "feedback": record}


def _apply(context, event, states):
    kind, payload = event["kind"], event["payload"]
    if kind == "bind":
        if event["binding_ref"] is not None:
            raise OperationError("bind cannot supply its own binding reference")
        package = _package(context, event)
        ref = binding_reference(event["workstream_id"], payload)
        if ref in states:
            raise OperationError("package already bound")
        states[ref] = {"binding_ref": ref, "workstream_id": event["workstream_id"], "binding": payload,
                       "requirements": package, "deliveries": {}, "reviews": {}, "feedback": {},
                       "acceptance": {}, "rework": [], "closed": False, "closed_coverage": [], "last_close": None,
                       "history": [], "current_delivery": None}
        states[ref].update(acceptance_policy=copy.deepcopy(package.get('acceptance_policy')), assessments={})
        return {"binding_ref": ref}
    if event["binding_ref"] not in states:
        raise OperationError("operation binding unresolved")
    state = states[event["binding_ref"]]
    if event["workstream_id"] != state["workstream_id"]:
        raise OperationError("workstream binding mismatch")
    if state["closed"] and kind not in {"rework", "feedback", "reopen", "technical-acceptance", "acceptance-policy"}:
        raise OperationError("closed package requires explicit rework/reopen")
    binding, requirements = state["binding"], state["requirements"]
    if kind == 'acceptance-policy':
        from .acceptance_responsibility import validate_policy, base_requirements
        _, catalog = issuance(context, event['context_ref'])
        candidates = [p for p in catalog['packages'] if p['binding'] == binding and p['workstream_id'] == event['workstream_id']]
        if len(candidates) != 1 or base_requirements(candidates[0]) != base_requirements(requirements):
            raise OperationError('acceptance policy cannot change original requirements')
        policy = candidates[0].get('acceptance_policy')
        if not policy:
            raise OperationError('explicit author acceptance policy required')
        validate_policy(policy, requirements)
        if payload['reason_ref'] != catalog['policy']['ref'] and evidence(context, payload['reason_ref']) is None:
            raise OperationError('acceptance policy reason source unresolved')
        previous = state.get('acceptance_policy')
        if previous:
            old_responsibilities = {x['scope_ref']: x['responsibility'] for x in previous['scopes']}
            if any((old_responsibilities[x['scope_ref']] in {'user', 'both'} and x['responsibility'] not in {'user', 'both'}) or
                   (old_responsibilities[x['scope_ref']] == 'both' and x['responsibility'] != 'both')
                   for x in policy['scopes']):
                raise OperationError('policy upgrade cannot remove required user acceptance')
        if (payload['previous_policy_sha256'] != (previous['sha256'] if previous else None)
                or payload['policy_sha256'] != policy['sha256']
                or payload['requirements_sha256'] != digest(base_requirements(requirements))
                or previous and (policy['policy_id'] != previous['policy_id'] or policy['revision'] <= previous['revision'])):
            raise OperationError('acceptance policy revision/CAS mismatch')
        state['acceptance_policy'] = copy.deepcopy(policy)
        return dict(policy_sha256=policy['sha256'])
    if kind == 'technical-acceptance':
        from .operation_source_evidence import operation_source
        from .acceptance_responsibility import validate_assessment
        _check_coverage(state, payload['coverage'])
        receipt, assessment = operation_source(context, payload['source_ref'], kind, event['context_ref'])
        descriptor, _ = issuance(context, event['context_ref'])
        validate_assessment(assessment, state, descriptor['actor_ref'])
        actual_coverage = {(x['delivery_ref'], x['version'], x['scope_ref']) for x in assessment['assertions']}
        if (digest(receipt) != payload['source_sha256'] or assessment['assessment_id'] != payload['assessment_id']
                or assessment['acceptance_policy_sha256'] != payload['policy_sha256']
                or actual_coverage != {(x['delivery_ref'], x['version'], x['scope_ref']) for x in payload['coverage']}
                or assessment['assessment_id'] in state['assessments']):
            raise OperationError('technical source coverage or immutable identity mismatch')
        state['assessments'][assessment['assessment_id']] = dict(payload=assessment, source_ref=payload['source_ref'],
            source_sha256=payload['source_sha256'], context_ref=event['context_ref'])
        if assessment.get('decision_provenance'):
            from .local_operation_adapter import _snapshot_for_record
            snapshot = _snapshot_for_record(require_context(context)['host'], descriptor)
            state['assessments'][assessment['assessment_id']]['recorder'] = dict(
                actor_ref=descriptor['actor_ref'], host_ref=descriptor['host_ref'],
                session_ref=snapshot['grant']['platform_session_ref'])
        return dict(assessment_id=assessment['assessment_id'], source_sha256=payload['source_sha256'])
    for name in ("coverage", "affected_coverage", "unchanged_coverage"):
        for item in payload.get(name, []):
            if (item["plan_id"], item["package_id"]) != (binding["plan_id"], binding["package_id"]):
                raise OperationError("coverage targets another package")
    if kind == "delivery":
        if not payload["head_oid"] and not payload["artifact_sha256"]:
            raise OperationError("exact delivery version required")
        if payload["delivery_ref"] in state["deliveries"] or not payload["coverage"]:
            raise OperationError("delivery must have a new immutable reference and explicit coverage")
        version = payload["head_oid"] or payload["artifact_sha256"]
        if any(item["delivery_ref"] != payload["delivery_ref"] or item["version"] != version for item in payload["coverage"]):
            raise OperationError("delivery version/coverage mismatch")
        covered = {item["scope_ref"] for item in payload["coverage"]}
        required = set(requirements["required_scopes"])
        if not covered <= required or set(payload["remaining_scope"]) != required-covered:
            raise OperationError("remaining scope does not match actual coverage")
        if (payload["completeness"] == "complete") != (not payload["remaining_scope"]):
            raise OperationError("partial/complete mismatch")
        for ref in payload["validation_refs"]:
            if evidence(context, ref) is None:
                raise OperationError("validation evidence unresolved")
            if require_context(context)["record"].get("adapter") == "local":
                from .operation_source_evidence import operation_source
                _, validation = operation_source(context, ref, "validation", event["context_ref"])
                if (validation["delivery_ref"] != payload["delivery_ref"] or validation["head_oid"] != payload["head_oid"]
                        or validation["coverage"] != payload["coverage"] or validation["result"] != "passed"):
                    raise OperationError("validation source exact delivery mismatch")
        if payload["review_refs"]:
            raise OperationError("technical review must use the explicit verified review operation")
        state["deliveries"][payload["delivery_ref"]] = payload
        state["current_delivery"] = payload["delivery_ref"]
        return {"delivery_ref": payload["delivery_ref"], "completeness": payload["completeness"]}
    if kind == "technical-review":
        _check_coverage(state, payload["coverage"])
        if any(item["delivery_ref"] != payload["delivery_ref"] for item in payload["coverage"]):
            raise OperationError("review delivery mismatch")
        review = evidence(context, payload["review_ref"], payload["review_sha256"])
        if require_context(context)["record"].get("adapter") == "local":
            from .operation_source_evidence import operation_source
            _, native = operation_source(context, payload["review_ref"], "technical-review", event["context_ref"])
            if native["coverage"] != payload["coverage"] or native["delivery_ref"] != payload["delivery_ref"]:
                raise OperationError("native review exact coverage mismatch")
            review = {"authorized": True, "result": "passed", "delivery_ref": native["delivery_ref"], "coverage": native["coverage"]}
        if review != {"authorized": True, "result": "passed", "delivery_ref": payload["delivery_ref"], "coverage": payload["coverage"]}:
            raise OperationError("authorized technical review evidence unavailable")
        state["reviews"][payload["review_ref"]] = review
        return {"review_ref": payload["review_ref"]}
    if kind == "feedback":
        _check_coverage(state, payload["coverage"])
        result = _feedback_result(context, payload, state, event["context_ref"])
        ref = payload["feedback_ref"]
        if ref in state["feedback"]:
            raise OperationError("feedback reference already registered")
        state["feedback"][ref] = {**result, "coverage": payload["coverage"]}
        if result["source"] == "agent-transcribed":
            record = result["feedback"]
            supersedes = {(x["feedback_id"], x["revision"]) for x in record["supersedes"]}
            for item in payload["coverage"]:
                key = _coverage_key(item)
                rows = state["acceptance"].setdefault(key, [])
                for row in rows:
                    if (row["feedback_id"], row["revision"]) in supersedes:
                        row["active"] = False
                match = next(x for x in record["coverage"] if (x["delivery_ref"], x["head_oid"], x["scope_ref"]) ==
                             (item["delivery_ref"], item["version"], item["scope_ref"]))
                rows.append({"feedback_id": record["feedback_id"], "revision": record["revision"],
                             "decision": match["decision"], "active": True, "source": "agent-transcribed"})
        return {"source": result["source"], "feedback_ref": ref}
    if kind == "rework":
        _check_coverage(state, payload["affected_coverage"])
        source = state["feedback"].get(payload["feedback_ref"])
        if not source or source["source"] != "agent-transcribed" or not payload["evidence_refs"]:
            raise OperationError("rework requires located verified feedback and evidence")
        if any(item not in source["coverage"] for item in payload["affected_coverage"]):
            raise OperationError("rework outside feedback coverage")
        if any(not any(r["decision"] in {"changes-requested", "rejected"}
                       and (r["delivery_ref"], r["head_oid"], r["scope_ref"]) ==
                       (item["delivery_ref"], item["version"], item["scope_ref"])
                       for r in source["feedback"]["coverage"]) for item in payload["affected_coverage"]):
            raise OperationError("rework requires explicit negative feedback for affected scope")
        if not set(payload["affected_input_refs"]) <= set(requirements["input_refs"]):
            raise OperationError("rework input unresolved")
        for ref in payload["evidence_refs"]:
            if evidence(context, ref) is None:
                raise OperationError("rework evidence unresolved")
        state["rework"].append(payload)
        state["closed_coverage"] = [x for x in state["closed_coverage"] if x not in payload["affected_coverage"]]
        state["closed"] = False
        state["history"].append({"kind": "reopened", "operation_ref": event["operation_id"], "coverage": payload["affected_coverage"]})
        return {"reopened": True, "affected_coverage": payload["affected_coverage"]}
    if kind == "acceptance-carry-forward":
        old = _find_delivery(state, payload["old_delivery_ref"])
        new = _find_delivery(state, payload["new_delivery_ref"])
        _check_coverage(state, payload["unchanged_coverage"])
        expected = {"old_delivery_sha256": digest(old), "new_delivery_sha256": digest(new),
                    "unchanged_coverage": payload["unchanged_coverage"], "verified": True}
        if require_context(context)["record"].get("adapter") == "local":
            from .operation_source_evidence import operation_source
            verified = False
            for ref in payload["evidence_refs"]:
                _, source = operation_source(context, ref, "carry-forward", event["context_ref"])
                verified = verified or {k: source[k] for k in expected if k != "verified"} == {k: v for k, v in expected.items() if k != "verified"}
        else:
            verified = any(evidence(context, ref) == expected for ref in payload["evidence_refs"])
        if old is new or not payload["evidence_refs"] or not verified:
            raise OperationError("carry-forward evidence unresolved")
        for item in payload["unchanged_coverage"]:
            if item not in new["coverage"]:
                raise OperationError("carry-forward must target exact new coverage")
            prior = next((x for x in old["coverage"] if x["scope_ref"] == item["scope_ref"]), None)
            if prior is None or _decision(state, prior) != "accepted":
                raise OperationError("old exact coverage is not accepted")
            state["acceptance"].setdefault(_coverage_key(item), []).append({"feedback_id": event["operation_id"],
                "revision": event["revision"], "decision": "accepted", "active": True, "source": "explicit-carry-forward"})
        return {"carried_coverage": payload["unchanged_coverage"]}
    if kind == "reopen":
        close = state["last_close"]
        if close is None or (payload["close_operation_id"], payload["close_revision"], payload["close_event_sha256"]) != (
                close["operation_id"], close["revision"], close["event_sha256"]):
            raise OperationError("reopen close reference is absent, mismatched or superseded")
        _check_coverage(state, payload["coverage"])
        if any(x not in close["payload"]["coverage"] for x in payload["coverage"]):
            raise OperationError("reopen coverage is outside the referenced close")
        if any(x not in state["closed_coverage"] for x in payload["coverage"]):
            raise OperationError("conflicting reopen: scope already reopened")
        descriptor, _ = issuance(context, event["context_ref"])
        expected = {"kind": "user-reopen-request", "explicit": True,
                    "actor_ref": descriptor["actor_ref"], "policy_ref": descriptor["policy_ref"],
                    "policy_sha256": descriptor["policy_sha256"], "close_event_sha256": payload["close_event_sha256"],
                    "coverage": payload["coverage"], "reason": payload["reason"]}
        if require_context(context)["record"].get("adapter") == "local":
            from .operation_source_evidence import operation_source
            matched = False
            for ref in payload["evidence_refs"]:
                _, request = operation_source(context, ref, "reopen-request", event["context_ref"])
                matched = matched or request == {k: payload[k] for k in ("close_event_sha256", "coverage", "reason")}
        else:
            matched = any(evidence(context, ref) == expected for ref in payload["evidence_refs"])
        if not matched:
            raise OperationError("reopen requires authorized explicit request evidence")
        state["closed_coverage"] = [x for x in state["closed_coverage"] if x not in payload["coverage"]]
        state["closed"] = False
        result = {"kind": "reopened", "operation_ref": event["operation_id"], "close_operation_id": close["operation_id"],
                  "close_revision": close["revision"], "close_event_sha256": close["event_sha256"],
                  "coverage": payload["coverage"], "remaining_closed_coverage": copy.deepcopy(state["closed_coverage"]),
                  "reason": payload["reason"]}
        state["history"].append(result)
        return result
    if kind == "close":
        _check_coverage(state, payload["coverage"])
        current = _find_delivery(state, state["current_delivery"])
        if payload["coverage"] != current["coverage"] or not payload["evidence_refs"]:
            raise OperationError("close requires current exact package coverage and explicit evidence")
        if any(evidence(context, ref) is None for ref in payload["evidence_refs"]):
            raise OperationError("close evidence unresolved")
        if payload["reason"] == "completed":
            if event['schema_version'] == 2:
                from .acceptance_responsibility import close_eligibility
                result = close_eligibility(state)
                if (not result['eligible'] or payload['acceptance_policy_sha256'] != result['policy_sha256']
                        or payload['acceptance_evidence_digest'] != result['evidence_digest']):
                    raise OperationError('close conditions: responsibility or exact evidence unmet')
            elif current["completeness"] != "complete" or any(_decision(state, x) != "accepted" for x in current["coverage"]):
                raise OperationError("close conditions: incomplete or unaccepted coverage")
            reviewed = { _coverage_key(x) for r in state["reviews"].values() for x in r["coverage"] }
            from .acceptance_responsibility import task_review_requirement
            if (requirements["requires_review"] and
                    task_review_requirement(state)['status'] != 'explicitly-replaced' and
                    any(_coverage_key(x) not in reviewed for x in current["coverage"])):
                raise OperationError("close conditions: required technical review missing")
        state["closed"] = True
        state["closed_coverage"] = copy.deepcopy(payload["coverage"])
        state["last_close"] = copy.deepcopy(event)
        snapshot = {"kind": "closed", "operation_ref": event["operation_id"], "reason": payload["reason"],
                    "binding": copy.deepcopy(binding), "coverage": payload["coverage"],
                    "acceptance": [{"coverage": x, "decision": _decision(state, x)} for x in payload["coverage"]],
                    "input_refs": requirements["input_refs"], "workstream_id": state["workstream_id"]}
        snapshot["input_relations"] = [_relation(context, ref) for ref in requirements["input_refs"]]
        snapshot["deliveries"] = copy.deepcopy(list(state["deliveries"].values()))
        snapshot["feedback"] = copy.deepcopy(state["feedback"])
        state["history"].append(snapshot)
        return snapshot
    raise OperationError("unsupported operation")


def _decision(state, coverage):
    values = {x["decision"] for x in state["acceptance"].get(_coverage_key(coverage), []) if x["active"]}
    return "conflicted" if len(values) > 1 else next(iter(values)) if values else "unverified"


def _states(context, records):
    result = {}
    for index, event in enumerate(records):
        if _receipt(context, event) is None:
            if any(_receipt(context, later) is not None for later in records[index+1:]):
                raise OperationError("operation receipt gap before completed records")
            break
        actual = _apply(context, event, result)
        if actual != _receipt(context, event):
            raise OperationError("receipt does not match source operation semantics")
        if event["kind"] == "feedback":
            source = evidence(context, event["payload"]["feedback_ref"], event["payload"]["feedback_sha256"])
            if source is not None:
                host = require_context(context)["host"]
                rows = feedback._read(controlled_feedback_root(context, host.root))
                if not any(row["event_sha256"] == source["event_sha256"] for row in rows):
                    raise OperationError("feedback owner result missing")
    return result


def _authorize_write(context, event, states):
    """Historical issuances permit reading; current exact grants permit mutation."""
    current = require_context(context)
    if current.get('historical_inspection'):
        raise OperationError('historical inspection cannot write')
    if event['kind'] == 'close' and event['payload']['reason'] == 'completed':
        from .acceptance_responsibility import close_eligibility
        bound = states.get(event['binding_ref'])
        if not bound or event['schema_version'] != 2 or not close_eligibility(bound, invalid_sources=_invalid_technical_sources(context, bound))['eligible']:
            raise OperationError('completed close requires explicit current responsibility and evidence')
    if current["record"].get("adapter") == "local":
        if current["record"]["mode"] != "write" or event["kind"] not in current["snapshot"]["grant"]["permitted_operation_kinds"]:
            raise OperationError("current write authority: operation kind or mode not granted")
        historical = current['snapshot']['grant'].get('historical_binding_target')
        if historical and (event['kind'] in {'bind', 'delivery'} or event['binding_ref'] != historical['binding_ref']):
            raise OperationError('historical grant permits only exact target updates')
        if event["kind"] == "delivery" and (event["payload"]["head_oid"] not in current["snapshot"]["validation_heads"]
                or event["payload"]["artifact_sha256"] is not None or not event["payload"]["validation_refs"]):
            raise OperationError("current write authority: delivery needs exact prepared head and validation")
        from .operation_source_evidence import _review_matches, _authorized_input
        if event["kind"] == "delivery":
            for ref in event["payload"]["validation_refs"]:
                _, proof = current["host"].sources_archive.load(ref)
                _authorized_input(current, proof["evidence_ref"], {k: v for k, v in proof.items() if k != "evidence_ref"})
        if event["kind"] == "technical-review":
            _, proof = current["host"].sources_archive.load(event["payload"]["review_ref"])
            if not any(_review_matches(entry["mapping"], proof) for entry in current["snapshot"]["reviews"]):
                raise OperationError("current write authority: native review mapping changed")
        if event["kind"] == "close" and event["payload"]["reason"] == "completed" and current["snapshot"]["review_policy"]["mode"] == "required":
            bound = states.get(event["binding_ref"])
            covered = []
            for ref in bound["reviews"] if bound else []:
                _, proof = current["host"].sources_archive.load(ref)
                if any(_review_matches(entry["mapping"], proof) for entry in current["snapshot"]["reviews"]):
                    covered.extend(proof["coverage"])
            from .acceptance_responsibility import task_review_requirement
            if (task_review_requirement(bound)['status'] != 'explicitly-replaced' and
                    any(x not in covered for x in event["payload"]["coverage"])):
                raise OperationError("current write authority: current required native review missing")
    if event["kind"] == "bind":
        required = _package(context, event)
    else:
        bound = states.get(event["binding_ref"])
        if bound is None or bound["workstream_id"] != event["workstream_id"]:
            raise OperationError("current write authority: binding unresolved")
        required = bound["requirements"]
    candidates = current['host'].catalog['packages']
    if event['kind'] != 'bind':
        effective = {**required, 'acceptance_policy': states[event['binding_ref']].get('acceptance_policy')}
        if event['kind'] == 'acceptance-policy':
            from .acceptance_responsibility import base_requirements
            candidates = [p for p in candidates if p['binding'] == required['binding']
                          and p['workstream_id'] == required['workstream_id']
                          and base_requirements(p) == base_requirements(required)]
            permitted = len(candidates) == 1 and candidates[0].get('acceptance_policy') is not None
        else:
            permitted = required in candidates if effective['acceptance_policy'] is None else effective in candidates
    else:
        permitted = required in candidates
    if not permitted:
        raise OperationError("current write authority: exact package/binding/scope no longer granted")
    if event["kind"] == "feedback" and event["payload"].get("actor_ref") != current["record"]["actor_ref"]:
        raise OperationError("feedback actor does not match prepared executor")
    origin, _ = issuance(context, event["context_ref"])
    if (origin["policy_ref"], origin["policy_sha256"]) != (current["record"]["policy_ref"], current["record"]["policy_sha256"]):
        raise OperationError("current write authority: original operation policy changed")


def authorize_feedback_append(context, record):
    """Guard the controlled owner adapter too, including direct calls to it."""
    current = require_context(context)
    if current["record"].get("adapter") == "local":
        if current["record"]["mode"] != "write" or "feedback" not in current["snapshot"]["grant"]["permitted_operation_kinds"]:
            raise OperationError("current write authority: feedback mode or grant denied")
        from .operation_source_evidence import _bind_receipt
        archive = current["host"].sources_archive
        source_found = False
        if archive.directory.is_dir():
            from .local_operation_adapter import _entries
            # Enforce the total bound before filtering receipts: hidden,
            # unknown and lock entries cannot evade the bounded enumeration.
            paths = _entries(archive.directory, 256)
            for path in paths:
                if path.suffix != ".json":
                    continue
                candidate = read_json(path)
                if candidate.get("source_type") != "user-feedback":
                    continue
                receipt, payload = archive.load(candidate["source_ref"])
                if payload.get("feedback") == record:
                    _bind_receipt(context, receipt, current["record"])
                    source_found = True
                    break
        if not source_found:
            raise OperationError("current write authority: independently signed feedback source required")
    if record["source"]["member_id"] != current["record"]["actor_ref"]:
        raise OperationError("current write authority: feedback executor mismatch")
    states = _states(context, _load(context))
    for item in record["coverage"]:
        authorized = False
        for state in states.values():
            delivery = state["deliveries"].get(item["delivery_ref"])
            required = state['requirements']
            if state.get('acceptance_policy') is not None:
                required = {**required, 'acceptance_policy': state['acceptance_policy']}
            if (state["workstream_id"] == item["workstream_id"] and delivery is not None
                    and required in current["host"].catalog["packages"]
                    and any((x["version"], x["scope_ref"]) == (item["head_oid"], item["scope_ref"])
                            for x in delivery["coverage"])):
                authorized = True
                break
        if not authorized:
            raise OperationError("current write authority: feedback coverage no longer granted")


def _finish(context, event, prior):
    states = _states(context, prior)
    _authorize_write(context, event, states)
    result = _apply(context, event, copy.deepcopy(states))
    if event["kind"] == "feedback":
        source = evidence(context, event["payload"]["feedback_ref"], event["payload"]["feedback_sha256"])
        if source is not None:
            host = require_context(context)["host"]
            feedback.append_feedback(host.root, source, expected_revision=source["revision"]-1, operation_context=context)
    receipt = {"operation_sha256": event["event_sha256"], "result": result}
    receipt["receipt_sha256"] = digest(receipt)
    _authorize_write(context, event, states)
    publish(_receipt_path(context, event), receipt)
    return result


def record_operation(context, *, workstream_id, kind, payload, idempotency_key, expected_revision,
                     binding_ref=None, recorded_at=None):
    state = require_context(context)
    if type(expected_revision) is not int or expected_revision < 0:
        raise OperationError("invalid CAS revision")
    if state["record"].get("mode") == "read":
        # Complete replays are reads: do not create a lock or call an owner.
        intent = {"workstream_id": workstream_id, "binding_ref": binding_ref, "kind": kind,
                  "payload": payload, "idempotency_key": idempotency_key}
        records = _load(context)
        for event in records:
            if event["idempotency_key"] == idempotency_key:
                if {k: event[k] for k in intent} != intent:
                    raise OperationError("operation idempotency conflict")
                result = _receipt(context, event)
                if result is not None:
                    _states(context, records[:event["revision"]])
                    return {"event": event, "result": result, "deduplicated": True, "git_calls": 0, "model_calls": 0}
        raise OperationError("current write authority: read context cannot write or finish pending operations")
    lock = state["host"].store / ".writer.lock"
    try:
        fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except OSError as exc:
        raise OperationError("operation writer locked; never steal a stale lock") from exc
    try:
        records = _load(context)
        intent = {"workstream_id": workstream_id, "binding_ref": binding_ref, "kind": kind,
                  "payload": copy.deepcopy(payload), "idempotency_key": idempotency_key}
        for event in records:
            if event["idempotency_key"] == idempotency_key:
                if {k: event[k] for k in intent} != intent:
                    raise OperationError("operation idempotency conflict")
                result = _receipt(context, event)
                if result is None:
                    result = _finish(context, event, records[:event["revision"]-1])
                else:
                    _states(context, records[:event["revision"]])
                return {"event": event, "result": result, "deduplicated": True, "git_calls": 0, "model_calls": 0}
        if len(records) != expected_revision or len(records) >= MAX_OPERATIONS:
            raise OperationError("operation CAS/count mismatch")
        if any(_receipt(context, event) is None for event in records):
            raise OperationError("registration-pending: replay the unfinished intent first")
        event = {"schema_version": state['host'].catalog.get('catalog_version', 1), "contract_type": "task-operation-event", **intent,
                 "operation_id": "operation-"+digest(idempotency_key)[:32], "revision": len(records)+1,
                 "previous_event_sha256": records[-1]["event_sha256"] if records else None,
                 "recorded_at": recorded_at or dt.datetime.now(dt.timezone.utc).isoformat(),
                 "context_ref": state["record"]["context_id"]}
        event["event_sha256"] = event_hash(event)
        validate_operation(event)
        prior_states = _states(context, records)
        _authorize_write(context, event, prior_states)
        _apply(context, event, copy.deepcopy(prior_states))
        if kind == "feedback":
            source = evidence(context, payload["feedback_ref"], payload["feedback_sha256"])
            if source is not None:
                feedback.append_feedback(state["host"].root, source, expected_revision=source["revision"]-1,
                                         operation_context=context, apply=False)
        _authorize_write(context, event, prior_states)
        publish(state["host"].store / "events" / f"{event['revision']:010d}.json", event)
        result = _finish(context, event, records)
        return {"event": event, "result": result, "deduplicated": False, "git_calls": 0, "model_calls": 0}
    finally:
        os.close(fd)
        lock.unlink(missing_ok=True)


def _relation(context, ref):
    value = evidence(context, ref)
    required = {"source_plan_id", "source_package_id", "target_plan_id", "target_package_id", "active"}
    if not isinstance(value, dict) or set(value) != required or type(value["active"]) is not bool:
        return {"reference": ref, "status": "unknown"}
    return {"reference": ref, "status": "verified-fixture", **value}


def feedback_projection(context):
    """Read-only source/delivery resolver for the unchanged feedback-v1 records."""
    states = _states(context, _load(context))
    sources, deliveries = set(), set()
    for state in states.values():
        for result in state["feedback"].values():
            if result["source"] == "agent-transcribed":
                sources.add(result["feedback"]["event_sha256"])
        for delivery in state["deliveries"].values():
            for item in delivery["coverage"]:
                deliveries.add((state["workstream_id"], item["delivery_ref"], item["version"], item["scope_ref"]))
    return sources, deliveries


def _invalid_technical_sources(context, state):
    """Current invalidation is a projection; immutable receipt replay is unchanged."""
    current = require_context(context)
    if current['record'].get('adapter') != 'local':
        return set()
    from .operation_source_evidence import validate_technical_inputs
    host = current['host']
    invalid = set()
    for record in state.get('assessments', {}).values():
        try:
            descriptor, _ = issuance(context, record['context_ref'])
            if os.path.lexists(host.issuer.directory / ('revoked-' + digest(descriptor['context_id']))):
                raise OperationError('assessment source authorization revoked')
            from .local_operation_adapter import _relative
            fingerprint = descriptor['source_fingerprints'][0]
            snapshot = read_json(host.common / _relative(fingerprint['ref'][4:]))
            if digest(snapshot) != fingerprint['sha256']:
                raise OperationError('assessment source snapshot changed')
            from .local_operation_adapter import _validate_historical_currentness
            _validate_historical_currentness(host, snapshot)
            if snapshot['grant'].get('acceptance_policy', {}).get('technical_authority'):
                from .local_operation_adapter import _anchor, current_author_preserves_grant
                anchor, author = _anchor(host.common)
                if (anchor['status'] != 'active' or
                        (author != descriptor.get('author_source') and not current_author_preserves_grant(
                            host, author, descriptor, snapshot['policy']))):
                    raise NeedsRevalidation('central decision authorization source needs revalidation')
            validate_technical_inputs({'host': host, 'snapshot': snapshot, 'record': descriptor}, record['payload'])
        except (OSError, ValueError, KeyError, TypeError):
            invalid.add(record['source_ref'])
    return invalid


def technical_source_currentness(context, events):
    """Git0 projection dependency stamp, including revocation without new events."""
    technical = [event for event in events if event['kind'] == 'technical-acceptance']
    if not technical:
        return digest([])
    current = require_context(context)
    assessments = {}
    for event in technical:
        receipt, payload = current['host'].sources_archive.load(event['payload']['source_ref'])
        if digest(receipt) != event['payload']['source_sha256']:
            raise NeedsRevalidation('technical source receipt changed')
        assessments[event['operation_id']] = dict(payload=payload, source_ref=event['payload']['source_ref'],
                                                 context_ref=event['context_ref'])
    return digest(sorted(_invalid_technical_sources(context, {'assessments': assessments})))


def query_operations(context, *, cursor=None, selected_packages=()):
    if not isinstance(selected_packages, (tuple, list)) or len(selected_packages) > 32:
        raise OperationError("selected package limit")
    records = _load(context)
    offset = 0
    if cursor is not None:
        if not isinstance(cursor, dict) or set(cursor) != {"revision", "event_sha256"} or type(cursor["revision"]) is not int:
            raise OperationError("invalid cursor")
        offset = cursor["revision"]
        if not 0 <= offset <= len(records) or cursor["event_sha256"] != (records[offset-1]["event_sha256"] if offset else None):
            raise OperationError("stale/foreign cursor")
    states = _states(context, records)
    completed = next((index for index, event in enumerate(records) if _receipt(context, event) is None), len(records))
    if offset > completed:
        raise OperationError("cursor points beyond completed durable operations")
    catalog = require_context(context)["host"].catalog
    local = require_context(context)["record"].get("adapter") == "local"
    input_refs = {ref for package in catalog["packages"] for ref in package["input_refs"]}
    relations = [_relation(context, ref) for ref in sorted(input_refs)]
    relation_unknown = local or any(x["status"] == "unknown" for x in relations)
    packages, history = [], []
    for state in states.values():
        package_id = state["binding"]["package_id"]
        delivery = state["deliveries"].get(state["current_delivery"])
        coverage = [{"coverage": item, "decision": _decision(state, item)} for item in delivery["coverage"]] if delivery else []
        consumers = [x for x in relations if x["status"] != "unknown" and x["active"]
                     and (x["source_plan_id"], x["source_package_id"]) == (state["binding"]["plan_id"], package_id)]
        consumer_status = "present" if consumers else "unknown" if relation_unknown else "none"
        from .acceptance_responsibility import acceptance_state, close_eligibility, closure_current, task_review_requirement
        invalid = _invalid_technical_sources(context, state)
        packages.append({"binding_ref": state["binding_ref"], "workstream_id": state["workstream_id"],
            "plan_id": state["binding"]["plan_id"], "package_id": package_id, "purpose": state["binding"]["purpose"],
            "closed": state["closed"], "delivery": delivery, "acceptance": coverage,
            'acceptance_state': acceptance_state(state, invalid_sources=invalid),
            'close_eligibility': close_eligibility(state, invalid_sources=invalid),
            'closure_current': closure_current(state, invalid_sources=invalid),
            'task_review_requirement': task_review_requirement(state, invalid_sources=invalid),
            "closed_coverage": state["closed_coverage"],
            "rework": state["rework"], "feedback_sources": {k: v["source"] for k, v in state["feedback"].items()},
            "operation_revision": records[-1]["revision"] if records else 0,
            "registry_revision": state["binding"]["registry_revision"], "authority_sha": state["binding"]["authority_sha"],
            "consumer_status": consumer_status, "consumers": consumers,
            "execution_anchor": not state["closed"] or package_id in selected_packages or consumer_status != "none"})
        history.extend(state["history"])
    return {"packages": packages, "history": history, "events": records[offset:],
            "cursor": {"revision": completed, "event_sha256": records[completed-1]["event_sha256"] if completed else None},
            "intent_revision": len(records),
            "pending_operations": [r["operation_id"] for r in records if _receipt(context, r) is None],
            "relations": relations, "relation_scope": "bounded-grant-only" if local else "complete-supported-registry",
            "source": "local-controlled-adapter" if local else "isolated-controlled-adapter", "execution_capability": False,
            "git_calls": 0, "model_calls": 0, "writes_performed": False,
            **currentness_claims(context)}
