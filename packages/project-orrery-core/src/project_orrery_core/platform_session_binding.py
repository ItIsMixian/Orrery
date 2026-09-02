"""Pure, provider-neutral inspection of Local-only platform session bindings."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from .schema import PLATFORM_SESSION_BINDING_SCHEMA


PLATFORM_SESSION_BINDING_SCHEMA_VERSION = 1
_CAPABILITY_ORDER = ("status", "open", "message", "launch", "attach", "rebind")
_AXIS_NAMES = (
    "lifecycle_phase",
    "runtime_condition",
    "evidence_freshness",
    "validation_status",
    "cleanup_eligibility",
)


class PlatformSessionBindingError(ValueError):
    """Raised when a platform binding or inspection input fails closed."""


def _schema_type_matches(value: Any, expected: str) -> bool:
    return {
        "object": isinstance(value, Mapping),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "boolean": isinstance(value, bool),
    }.get(expected, False)


def _parse_timestamp(value: str, path: str) -> dt.datetime:
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise PlatformSessionBindingError(f"{path} must be an ISO date-time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise PlatformSessionBindingError(f"{path} must include a timezone")
    return parsed.astimezone(dt.timezone.utc)


def _validate_schema_value(value: Any, schema: Mapping[str, Any], path: str) -> None:
    if "const" in schema and (
        value != schema["const"] or type(value) is not type(schema["const"])
    ):
        raise PlatformSessionBindingError(f"{path} must equal {schema['const']!r}")
    allowed = schema.get("enum")
    if isinstance(allowed, list) and value not in allowed:
        raise PlatformSessionBindingError(f"{path} is not an allowed value")
    expected = schema.get("type")
    if isinstance(expected, str) and not _schema_type_matches(value, expected):
        raise PlatformSessionBindingError(f"{path} must be {expected}")
    if isinstance(value, Mapping):
        properties = schema.get("properties", {})
        for name in schema.get("required", []):
            if name not in value:
                raise PlatformSessionBindingError(f"{path} is missing required field {name}")
        if schema.get("additionalProperties") is False:
            unknown = sorted(set(value) - set(properties))
            if unknown:
                raise PlatformSessionBindingError(f"{path} contains forbidden field {unknown[0]}")
        for name, item in value.items():
            child = properties.get(name)
            if isinstance(child, Mapping):
                _validate_schema_value(item, child, f"{path}.{name}")
    if isinstance(value, list):
        maximum = schema.get("maxItems")
        if isinstance(maximum, int) and len(value) > maximum:
            raise PlatformSessionBindingError(f"{path} has too many items")
        if schema.get("uniqueItems"):
            canonical = [json.dumps(item, sort_keys=True) for item in value]
            if len(canonical) != len(set(canonical)):
                raise PlatformSessionBindingError(f"{path} must contain unique items")
        item_schema = schema.get("items")
        if isinstance(item_schema, Mapping):
            for index, item in enumerate(value):
                _validate_schema_value(item, item_schema, f"{path}[{index}]")
    if isinstance(value, str):
        pattern = schema.get("pattern")
        if isinstance(pattern, str) and re.fullmatch(pattern, value) is None:
            raise PlatformSessionBindingError(f"{path} does not match the required pattern")
        if schema.get("format") == "date-time":
            _parse_timestamp(value, path)


def validate_platform_session_binding(value: Mapping[str, Any]) -> None:
    """Validate one binding against the registered v1 contract."""

    _validate_schema_value(value, PLATFORM_SESSION_BINDING_SCHEMA, "binding")
    for name in ("workstream_id", "worktree_id", "adapter", "host_id", "opaque_session_id"):
        item = str(value[name])
        lowered = item.lower()
        if (
            re.match(r"^[a-z]:", item, re.IGNORECASE)
            or "\\" in item
            or "/" in item
            or lowered.startswith(("sk-", "ghp_", "github_pat_", "bearer-", "api-key-"))
        ):
            raise PlatformSessionBindingError(
                f"binding.{name} must not contain a private path or secret-bearing value"
            )


def _timestamp_text(value: dt.datetime) -> str:
    return value.isoformat(timespec="seconds").replace("+00:00", "Z")


def normalize_platform_session_binding(value: Mapping[str, Any]) -> dict[str, Any]:
    """Return a deterministic, schema-valid representation without mutating input."""

    validate_platform_session_binding(value)
    normalized = dict(value)
    normalized["capabilities"] = [
        capability for capability in _CAPABILITY_ORDER if capability in value["capabilities"]
    ]
    normalized["observed_at"] = _timestamp_text(_parse_timestamp(value["observed_at"], "binding.observed_at"))
    return {name: normalized[name] for name in PLATFORM_SESSION_BINDING_SCHEMA["required"]}


def _binding_key(binding: Mapping[str, Any]) -> tuple[str, ...]:
    return (
        str(binding["workstream_id"]),
        str(binding["worktree_id"]),
        str(binding["adapter"]),
        str(binding["host_id"]),
        str(binding["opaque_session_id"]),
    )


def _finding(code: str, severity: str, message: str, sources: Sequence[str]) -> dict[str, Any]:
    return {
        "code": code,
        "severity": severity,
        "message": message,
        "source_references": list(sources),
    }


def inspect_platform_session_bindings(
    bindings: Iterable[Mapping[str, Any]],
    *,
    workstream_id: str,
    worktree_id: str,
    as_of: str,
    maximum_age_seconds: int = 300,
    source_evidence_present: bool = True,
    candidate_frozen: bool = False,
    source_references: Iterable[str] = (),
    workstream_axes: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Inspect bindings without files, subprocesses, network, clocks, or mutations.

    The caller supplies ``as_of`` so the same facts always produce the same report.
    Platform availability is projected beside, never into, the five Workstream axes.
    """

    if not isinstance(maximum_age_seconds, int) or isinstance(maximum_age_seconds, bool) or maximum_age_seconds < 0:
        raise PlatformSessionBindingError("maximum_age_seconds must be a non-negative integer")
    target_schema = PLATFORM_SESSION_BINDING_SCHEMA["properties"]
    _validate_schema_value(workstream_id, target_schema["workstream_id"], "workstream_id")
    _validate_schema_value(worktree_id, target_schema["worktree_id"], "worktree_id")
    as_of_value = _parse_timestamp(as_of, "as_of")
    supplied_references = tuple(sorted(set(source_references)))
    axes = {name: "Unknown" for name in _AXIS_NAMES}
    if workstream_axes is not None:
        unknown_axes = sorted(set(workstream_axes) - set(_AXIS_NAMES))
        if unknown_axes:
            raise PlatformSessionBindingError(f"workstream_axes contains forbidden field {unknown_axes[0]}")
        axes.update({name: str(value) for name, value in workstream_axes.items()})

    normalized = [normalize_platform_session_binding(binding) for binding in bindings]
    selected = sorted(
        (
            binding
            for binding in normalized
            if binding["workstream_id"] == workstream_id and binding["worktree_id"] == worktree_id
        ),
        key=_binding_key,
    )
    references = supplied_references or tuple(
        f"platform-session-binding:{binding['adapter']}:{binding['host_id']}:{binding['opaque_session_id']}"
        for binding in selected
    ) or (f"workstream:{workstream_id}:worktree:{worktree_id}",)
    findings: list[dict[str, Any]] = []
    channel_status = "Unknown"

    if not source_evidence_present:
        findings.append(_finding(
            "platform-session-source-evidence-missing", "warning",
            "Binding source evidence is absent; platform availability remains Unknown.", references,
        ))
    elif not selected:
        channel_status = "missing"
        findings.append(_finding(
            "execution-channel-missing", "warning",
            "No platform session binding exists for the requested Workstream and worktree.", references,
        ))
    else:
        primary_active = [
            binding for binding in selected
            if binding["is_primary"] and binding["observed_status"] == "active"
        ]
        stale = [
            binding for binding in selected
            if (as_of_value - _parse_timestamp(binding["observed_at"], "binding.observed_at")).total_seconds()
            > maximum_age_seconds
            or _parse_timestamp(binding["observed_at"], "binding.observed_at") > as_of_value
        ]
        if stale:
            channel_status = "stale"
            findings.append(_finding(
                "platform-session-observation-stale", "warning",
                "At least one binding observation is stale or lies after the inspection time.", references,
            ))
        elif len(primary_active) > 1:
            channel_status = "ambiguous"
            findings.append(_finding(
                "platform-session-primary-ambiguous", "error",
                "Multiple primary active platform sessions match the requested Workstream and worktree.", references,
            ))
        elif candidate_frozen:
            channel_status = "historical-bound"
            findings.append(_finding(
                "platform-session-historical-binding", "info",
                "The Candidate-frozen binding is historical and does not establish an active write owner.", references,
            ))
        else:
            chosen = primary_active[0] if primary_active else selected[0]
            observed_status = chosen["observed_status"]
            if observed_status in {"archived", "unavailable"}:
                channel_status = observed_status
                findings.append(_finding(
                    f"platform-session-{observed_status}", "warning",
                    f"The bound platform session is {observed_status}; its opaque identity is preserved.", references,
                ))
            elif observed_status in {"active", "idle"}:
                channel_status = "available"
            else:
                channel_status = "failed"
                findings.append(_finding(
                    "platform-session-failed", "warning",
                    "The bound platform session reports failure.", references,
                ))

    findings.sort(key=lambda item: (item["severity"], item["code"], item["message"]))
    payload = {
        "schema_version": PLATFORM_SESSION_BINDING_SCHEMA_VERSION,
        "contract_type": "platform-session-binding-inspection",
        "workstream_id": workstream_id,
        "worktree_id": worktree_id,
        "as_of": _timestamp_text(as_of_value),
        "platform_channel_status": channel_status,
        "workstream_axes": axes,
        "bindings": selected,
        "findings": findings,
        "active_write_owner_inferred": False,
        "writes_performed": False,
        "subprocesses_performed": False,
        "network_performed": False,
    }
    canonical = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    payload["inspection_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return payload


__all__ = [
    "PLATFORM_SESSION_BINDING_SCHEMA_VERSION",
    "PlatformSessionBindingError",
    "inspect_platform_session_bindings",
    "normalize_platform_session_binding",
    "validate_platform_session_binding",
]
