"""Bounded caller-supplied delivery conditions; no source resolver or execution gate.

validate_delivery_conditions accepts a JSON string or JSON-native dict and returns
an isolated, strictly validated object. evaluate_delivery_conditions additionally
returns explanatory states. Neither function performs Git, network, or writes.
The schema resource is Core-owned; its local subset is interpreted without adding
a runtime dependency. Source resolution/confirmation remain caller assertions.
"""
from __future__ import annotations

import copy
from datetime import datetime
import json
import re
from typing import Any

from .schema import WORKSTREAM_DELIVERY_CONDITIONS_SCHEMA as SCHEMA

MAX_INPUT_BYTES = 1024 * 1024
STATES = ("satisfied", "unsatisfied", "unknown", "stale", "conflicting")
STAGE_KEYS = ("consumer_workstream_id", "consumer_scope", "required_for", "checkpoint")


class DeliveryConditionsError(ValueError):
    """Invalid structure or incoherent membership, not an execution denial."""


def _fail(code: str, path: str = "$") -> None:
    raise DeliveryConditionsError(f"{code} at {path}")


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            _fail("duplicate-json-key")
        result[key] = value
    return result


def _json_shape(value: Any, depth: int = 0, budget: list[int] | None = None) -> None:
    if budget is None:
        budget = [32768]
    budget[0] -= 1
    if budget[0] < 0:
        _fail("input-value-limit")
    if depth > 20:
        _fail("input-depth-limit")
    if type(value) is dict:
        if len(value) > 64 or any(type(key) is not str for key in value):
            _fail("invalid-object")
        for child in value.values():
            _json_shape(child, depth + 1, budget)
    elif type(value) is list:
        if len(value) > 256:
            _fail("input-array-limit")
        for child in value:
            _json_shape(child, depth + 1, budget)
    elif type(value) is str:
        if len(value) > 400 or any(ord(char) < 32 or ord(char) == 127 for char in value):
            _fail("invalid-text")
    elif value is not None and type(value) not in (int, bool):
        _fail("non-json-or-noninteger-value")


def _matches(value: Any, spec: dict[str, Any]) -> bool:
    try:
        _validate(value, spec, "$")
        return True
    except DeliveryConditionsError:
        return False


def _validate(value: Any, spec: dict[str, Any], path: str) -> None:
    if "$ref" in spec:
        name = spec["$ref"].removeprefix("#/$defs/")
        if spec["$ref"] != "#/$defs/" + name or name not in SCHEMA["$defs"]:
            _fail("unsupported-schema-reference", path)
        _validate(value, SCHEMA["$defs"][name], path)
        # The frozen resource's lookahead starts after docs/, so a leading ../
        # segment passes its regex. Semantic reference validation stays stricter;
        # no resource bytes, resolver, or filesystem access are changed here.
        if name == "path" and any(part in ("", ".", "..") for part in value.split("/")):
            _fail("noncanonical-authority-path", path)
    kind = spec.get("type")
    types = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool, "null": type(None)}
    if kind is not None and (kind not in types or type(value) is not types[kind]):
        _fail("invalid-type", path)
    if "const" in spec and (type(value) is not type(spec["const"]) or value != spec["const"]):
        _fail("invalid-constant", path)
    if "enum" in spec and not any(type(value) is type(item) and value == item for item in spec["enum"]):
        _fail("invalid-enum", path)
    if "oneOf" in spec and sum(_matches(value, item) for item in spec["oneOf"]) != 1:
        _fail("invalid-union", path)
    for item in spec.get("allOf", []):
        _validate(value, item, path)
    if "if" in spec:
        branch = "then" if _matches(value, spec["if"]) else "else"
        if branch in spec:
            _validate(value, spec[branch], path)
    if type(value) is dict:
        properties = spec.get("properties", {})
        if any(key not in value for key in spec.get("required", [])):
            _fail("missing-field", path)
        if spec.get("additionalProperties") is False and set(value) - set(properties):
            _fail("unknown-field", path)
        for key, child in value.items():
            if key in properties:
                _validate(child, properties[key], path + "." + key)
    elif type(value) is list:
        if not spec.get("minItems", 0) <= len(value) <= spec.get("maxItems", 256):
            _fail("array-limit", path)
        if spec.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            _fail("duplicate-member", path)
        if "items" in spec:
            for index, child in enumerate(value):
                _validate(child, spec["items"], f"{path}[{index}]")
    elif type(value) is str:
        if not spec.get("minLength", 0) <= len(value) <= spec.get("maxLength", 400):
            _fail("text-limit", path)
        if "pattern" in spec and re.search(spec["pattern"], value) is None:
            _fail("invalid-pattern", path)
        if spec.get("format") == "date-time":
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", value):
                _fail("invalid-timestamp", path)
            try:
                datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError:
                _fail("invalid-timestamp", path)
    elif type(value) is int and not spec.get("minimum", value) <= value <= spec.get("maximum", value):
        _fail("integer-limit", path)


def _index(items: list[dict[str, Any]], field: str, *, identical_ok: bool = False) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in items:
        key = item[field]
        if key in result and not (identical_ok and result[key] == item):
            _fail("duplicate-" + field)
        result[key] = item
    return result


def validate_delivery_conditions(value: str | dict[str, Any]) -> dict[str, Any]:
    """Strict structure + membership validation; mismatch evidence stays evaluable."""
    try:
        if type(value) is str:
            if len(value.encode("utf-8")) > MAX_INPUT_BYTES:
                _fail("input-byte-limit")
            value = json.loads(value, object_pairs_hook=_pairs)
        _json_shape(value)
        if len(json.dumps(value, ensure_ascii=False).encode("utf-8")) > MAX_INPUT_BYTES:
            _fail("input-byte-limit")
        _validate(value, SCHEMA, "$")
    except (TypeError, RecursionError, UnicodeError, json.JSONDecodeError) as exc:
        raise DeliveryConditionsError("invalid-json-input") from exc
    result = copy.deepcopy(value)
    requirements = _index(result["requirements"], "requirement_id")
    groups = _index(result["groups"], "group_id")
    observations = _index(result["observations"], "observation_id", identical_ok=True)
    for group in groups.values():
        members = set(group["members"])
        if not members <= requirements.keys():
            _fail("unknown-group-member")
        if any(any(requirements[member][key] != group[key] for key in STAGE_KEYS) for member in members):
            _fail("cross-scope-or-stage-group")
        peers = {key for key, requirement in requirements.items()
                 if all(requirement[axis] == group[axis] for axis in STAGE_KEYS)}
        if group["complete_coverage"] and members != peers:
            _fail("incomplete-declared-group-coverage")
    for observation in observations.values():
        if observation["requirement_id"] not in requirements:
            _fail("unknown-observation-requirement")
        if observation["occurred_at"] is not None:
            occurred = datetime.fromisoformat(observation["occurred_at"].replace("Z", "+00:00"))
            recorded = datetime.fromisoformat(observation["recorded_at"].replace("Z", "+00:00"))
            if recorded < occurred:
                _fail("recorded-before-occurrence")
    result["observations"] = list(observations.values())
    return result


def _observation_state(requirement: dict[str, Any], observation: dict[str, Any]) -> tuple[str, str]:
    delivery, expected = observation["delivery"], requirement["required_delivery"]
    if (observation["requirement_revision"] != requirement["revision"]
            or observation["consumer_scope"] != requirement["consumer_scope"]
            or observation["producer_workstream_id"] != requirement["producer_workstream_id"]
            or any(delivery[key] != expected[key] for key in ("head_oid", "scope_ref", "kind"))):
        return "stale", "requirement-scope-or-delivery-version-mismatch"
    if observation["freshness"] == "stale":
        return "stale", "evidence-stale"
    if observation["source_resolution"] == "conflicting":
        return "conflicting", "caller-reports-source-conflict"
    if observation["source_resolution"] != "resolved" or observation["freshness"] != "current":
        return "unknown", "source-unresolved-or-freshness-unknown"
    if "unknown" in (expected["result"], delivery["result"], observation["assertion"]):
        return "unknown", "result-or-assertion-unknown"
    if observation["assertion"] == "satisfied":
        if delivery["result"] != expected["result"]:
            return "conflicting", "positive-assertion-result-mismatch"
        return "satisfied", "matching-caller-supplied-positive-observation"
    return "unsatisfied", "matching-caller-supplied-negative-observation"


def evaluate_delivery_conditions(value: str | dict[str, Any]) -> dict[str, Any]:
    """Explain this supplied snapshot only; never permit execution or resolve refs."""
    data = validate_delivery_conditions(value)
    results: list[dict[str, Any]] = []
    for requirement in data["requirements"]:
        observations = [item for item in data["observations"] if item["requirement_id"] == requirement["requirement_id"]]
        evidence = []
        for observation in observations:
            state, reason = _observation_state(requirement, observation)
            evidence.append({**copy.deepcopy(observation), "state": state, "reason": reason})
        states = {item["state"] for item in evidence}
        event_hashes: dict[tuple[str, int], set[str]] = {}
        for item in evidence:
            if item["event_id"] is not None and item["state"] != "stale":
                event_hashes.setdefault((item["event_id"], item["event_revision"]), set()).add(item["evidence_sha256"])
        event_conflict = any(len(hashes) > 1 for hashes in event_hashes.values())
        if event_conflict or "conflicting" in states or {"satisfied", "unsatisfied"} <= states:
            state = "conflicting"
        elif "unknown" in states:
            state = "unknown"
        elif "satisfied" in states:
            state = "satisfied"
        elif "unsatisfied" in states:
            state = "unsatisfied"
        else:
            state = "stale" if "stale" in states else "unknown"
        confirmation = requirement["confirmation"]
        confirmation_current = (confirmation["status"] == "confirmed" and confirmation["freshness"] == "current"
                                and confirmation["requirement_revision"] == requirement["revision"])
        confirmation_state = "current" if confirmation_current else "revoked" if confirmation["status"] == "revoked" else "stale" if confirmation["freshness"] == "stale" or confirmation["requirement_revision"] != requirement["revision"] else "unconfirmed"
        results.append({"requirement_id": requirement["requirement_id"], "revision": requirement["revision"],
                        "state": state, "requirement": copy.deepcopy(requirement), "observations": evidence,
                        "reasons": sorted({item["reason"] for item in evidence} | ({"same-event-version-hash-conflict"} if event_conflict else set())) or ["no-evidence-observation"],
                        "confirmation": {**copy.deepcopy(confirmation), "effective_status": confirmation_state},
                        "execution_capability": False})
    by_id = {item["requirement_id"]: item for item in results}
    groups = []
    for group in data["groups"]:
        members = {state: [member for member in group["members"] if by_id[member]["state"] == state] for state in STATES}
        all_satisfied = group["complete_coverage"] and len(members["satisfied"]) == len(group["members"])
        groups.append({**copy.deepcopy(group), "state": "all-satisfied" if all_satisfied else "not-all-satisfied",
                       "members_by_state": members, "coverage_basis": "caller-declared-input-only",
                       "relation_confirmation_complete": all(by_id[member]["confirmation"]["effective_status"] == "current" for member in group["members"]),
                       "execution_capability": False})
    return {"schema_version": 1, "contract_type": "workstream-delivery-condition-evaluation",
            "requirements": results, "groups": groups, "coverage": {"requirement_count": len(results),
                "group_count": len(groups), "all_requirements_discovered": False},
            "input_provenance": "caller-supplied", "sources_independently_verified": False,
            "read_only": True, "writes_performed": False, "network_performed": False, "execution_capability": False}


def describe_legacy_condition(required_for: str) -> dict[str, Any]:
    """Represent an old gate without fabricating a versioned requirement."""
    if type(required_for) is not str or required_for not in SCHEMA["$defs"]["gate"]["enum"]:
        _fail("invalid-legacy-stage")
    return {"required_for": required_for, "state": "unknown", "reason": "legacy-unspecified",
            "input_provenance": "caller-supplied", "sources_independently_verified": False,
            "read_only": True, "writes_performed": False, "network_performed": False, "execution_capability": False}
