"""CLI boundary for the provider-neutral coordination inbox."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from project_orrery_core.coordination_events import (
    CoordinationEventError,
    acquire_focus_lease,
    append_coordination_event,
    inspect_focus_lease,
    load_coordination_inbox,
    plan_coordination_delivery,
    plan_execution_lifecycle,
    release_focus_lease,
    validate_coordination_event,
)
from project_orrery_core.execution_planning import ExecutionPlanningError, reconcile_execution_records, sync_local_execution
from project_orrery_core.control_snapshot import ControlSnapshotError, MAX_INPUT_BYTES, build_control_snapshot
from project_orrery_core.coordination_transport import (
    CoordinationTransportError,
    MAX_INPUT_BYTES as MAX_TRANSPORT_INPUT_BYTES,
    build_progressive_inspection_plan,
    build_reference_notice,
    preflight_reference_dispatch,
)
from project_orrery_core.control_snapshot import collect_planning_snapshot

from .protocol import JsonExitCode, emit, issue, response


def _target(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--target", type=Path, default=Path("."))
    parser.add_argument("--json", action="store_true", dest="json_output")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inspect and update the Local-only coordination inbox")
    actions = parser.add_subparsers(dest="action", required=True)
    planning = actions.add_parser("planning", help="collect actual shared planning sources")
    _target(planning)
    planning.add_argument("--workstream-id", action="append", required=True)
    preflight = actions.add_parser("execution-preflight", help="fresh read-only check before dispatch")
    _target(preflight)
    preflight.add_argument("--workstream-id", required=True)
    preflight.add_argument("--source-fingerprint", required=True)
    preflight.add_argument("--expected-head", required=True)
    preflight.add_argument("--expected-scope-revision", type=int, required=True)
    reconcile = actions.add_parser("reconcile", help="inspect or replay existing pending operation intents")
    _target(reconcile)
    reconcile.add_argument("--context-ref", required=True)
    reconcile.add_argument("--request", type=Path, help="bounded cursor/requests JSON")
    reconcile.add_argument("--apply", action="store_true")
    sync = actions.add_parser("sync", help="preview or explicitly synchronize local native observations")
    _target(sync)
    sync.add_argument("--request", type=Path, required=True, help="bounded exact version/identity conditions, not permission")
    sync.add_argument("--apply", action="store_true")
    inspect = actions.add_parser("inspect", help="inspect append-only event chains")
    _target(inspect)
    validate = actions.add_parser("validate", help="validate one event envelope")
    validate.add_argument("event", type=Path)
    validate.add_argument("--json", action="store_true", dest="json_output")
    append = actions.add_parser("append", help="append one event using per-chain CAS")
    _target(append)
    append.add_argument("event", type=Path)
    append.add_argument("--expected-revision", type=int, required=True)
    append.add_argument("--dry-run", action="store_true")
    delivery = actions.add_parser("delivery", help="plan focus-safe delivery without acknowledging it")
    _target(delivery)
    delivery.add_argument("--focus-active", action="store_true")
    delivery.add_argument("--acknowledged-event-id", action="append", default=[])
    snapshot = actions.add_parser("snapshot", help="inspect an explicit bounded current-facts JSON file")
    snapshot.add_argument("input", type=Path)
    snapshot.add_argument("--limit", type=int, default=8)
    snapshot.add_argument("--cursor")
    snapshot.add_argument("--json", action="store_true", dest="json_output")
    reference = actions.add_parser("reference-notice", help="build a strict reference-only task notice")
    reference.add_argument("input", type=Path)
    reference.add_argument("--json", action="store_true", dest="json_output")
    inspection_plan = actions.add_parser(
        "inspection-plan", help="plan bounded progressive task inspection without reading it"
    )
    inspection_plan.add_argument("input", type=Path)
    inspection_plan.add_argument("--json", action="store_true", dest="json_output")
    playbook = actions.add_parser("playbook", help="project the Execution-first lifecycle for one event")
    playbook.add_argument("event", type=Path)
    playbook.add_argument("--json", action="store_true", dest="json_output")
    focus = actions.add_parser("focus", help="inspect or CAS-update the Product focus lease")
    focus_actions = focus.add_subparsers(dest="focus_action", required=True)
    focus_inspect = focus_actions.add_parser("inspect")
    _target(focus_inspect)
    for name in ("acquire", "release"):
        item = focus_actions.add_parser(name)
        _target(item)
        item.add_argument("--lease-id", required=True)
        item.add_argument("--turn-ref", required=True)
        item.add_argument("--expected-revision", type=int, required=True)
        item.add_argument("--occurred-at", required=name == "acquire")
        item.add_argument("--dry-run", action="store_true")
    return parser


def _load(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CoordinationEventError(f"cannot read event envelope: {exc}") from exc
    if not isinstance(value, dict):
        raise CoordinationEventError("event envelope must contain a JSON object")
    return value


def _load_snapshot(path: Path) -> dict[str, object]:
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_INPUT_BYTES:
            raise ControlSnapshotError("snapshot input is absent or exceeds the byte limit")
        value = json.loads(path.read_text(encoding="utf-8"))
    except ControlSnapshotError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ControlSnapshotError(f"cannot read snapshot input: {exc}") from exc
    if not isinstance(value, dict):
        raise ControlSnapshotError("snapshot input must contain a JSON object")
    return value


def _load_transport(path: Path) -> dict[str, object]:
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise CoordinationTransportError("duplicate transport JSON key")
            result[key] = value
        return result

    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_TRANSPORT_INPUT_BYTES:
            raise CoordinationTransportError("transport input is absent or exceeds the byte limit")
        with path.open("rb") as stream:
            raw = stream.read(MAX_TRANSPORT_INPUT_BYTES + 1)
        if len(raw) > MAX_TRANSPORT_INPUT_BYTES:
            raise CoordinationTransportError("transport byte limit exceeded")
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    except CoordinationTransportError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CoordinationTransportError(f"cannot read transport input: {exc}") from exc
    if not isinstance(value, dict):
        raise CoordinationTransportError("transport input must contain a JSON object")
    return value


def main(argv: list[str] | None = None) -> int:
    arguments = build_parser().parse_args(argv)
    command = f"coordination-{arguments.action}"
    try:
        if arguments.action == "planning":
            data = collect_planning_snapshot(arguments.target, workstream_ids=arguments.workstream_id)
        elif arguments.action == "execution-preflight":
            data = preflight_reference_dispatch(arguments.target, workstream_id=arguments.workstream_id,
                previous_source_fingerprint=arguments.source_fingerprint, expected_head=arguments.expected_head,
                expected_scope_revision=arguments.expected_scope_revision)
        elif arguments.action == "reconcile":
            from project_orrery_core.local_operation_adapter import resume_local_context
            request = _load_transport(arguments.request) if arguments.request else {}
            if set(request) - {"cursor", "requests"}:
                raise ExecutionPlanningError("reconciliation accepts only cursor and original pending requests")
            context = resume_local_context(arguments.target, arguments.context_ref)
            data = reconcile_execution_records(context, **request, apply=arguments.apply)
        elif arguments.action == "sync":
            request = _load_transport(arguments.request)
            required = {"expected_session_version", "expected_scope_revision", "expected_identity", "reason"}
            if not required.issubset(request) or set(request) - required - {"resume"}:
                raise ExecutionPlanningError("sync accepts exact version/identity conditions and optional resume only")
            data = sync_local_execution(arguments.target, **request, apply=arguments.apply)
        elif arguments.action == "inspect":
            data = load_coordination_inbox(arguments.target)
        elif arguments.action == "validate":
            event = _load(arguments.event)
            validate_coordination_event(event)
            data = {"valid": True, "event_id": event["event_id"], "writes_performed": False}
        elif arguments.action == "append":
            data = append_coordination_event(
                arguments.target, _load(arguments.event), expected_revision=arguments.expected_revision,
                apply=not arguments.dry_run,
            )
        elif arguments.action == "delivery":
            inbox = load_coordination_inbox(arguments.target)
            data = plan_coordination_delivery(
                inbox["current_events"], focus_active=arguments.focus_active,
                acknowledged_event_ids=arguments.acknowledged_event_id,
            )
        elif arguments.action == "snapshot":
            data = build_control_snapshot(
                _load_snapshot(arguments.input), limit=arguments.limit, cursor=arguments.cursor,
            )
        elif arguments.action == "reference-notice":
            data = build_reference_notice(_load_transport(arguments.input))
        elif arguments.action == "inspection-plan":
            data = build_progressive_inspection_plan(_load_transport(arguments.input))
        elif arguments.action == "playbook":
            data = plan_execution_lifecycle(_load(arguments.event))
        elif arguments.focus_action == "inspect":
            command = "coordination-focus-inspect"
            data = inspect_focus_lease(arguments.target)
        elif arguments.focus_action == "acquire":
            command = "coordination-focus-acquire"
            data = acquire_focus_lease(
                arguments.target, lease_id=arguments.lease_id, turn_ref=arguments.turn_ref,
                expected_revision=arguments.expected_revision, acquired_at=arguments.occurred_at,
                apply=not arguments.dry_run,
            )
        else:
            command = "coordination-focus-release"
            data = release_focus_lease(
                arguments.target, lease_id=arguments.lease_id, turn_ref=arguments.turn_ref,
                expected_revision=arguments.expected_revision, apply=not arguments.dry_run,
            )
    except (CoordinationEventError, ControlSnapshotError, CoordinationTransportError, ExecutionPlanningError,
            OSError, ValueError, TypeError) as exc:
        payload = response(command, status="error", exit_code=JsonExitCode.OPERATION_FAILED,
                           errors=[issue("coordination_operation_failed", str(exc))])
        if getattr(arguments, "json_output", False):
            emit(payload)
        else:
            print(f"ERROR: {exc}")
        return int(JsonExitCode.OPERATION_FAILED)
    if (arguments.action == "execution-preflight" and data.get("status") != "checked-within-scope" or
            arguments.action == "sync" and data.get("status") not in {"preview", "synchronized"}):
        code = JsonExitCode.OPERATION_FAILED
    else:
        code = JsonExitCode.OK
    payload = response(command, status="ok" if code == JsonExitCode.OK else "warning", exit_code=code, data=data)
    if getattr(arguments, "json_output", False):
        emit(payload)
    else:
        print(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True))
    return int(code)


if __name__ == "__main__":
    raise SystemExit(main())
