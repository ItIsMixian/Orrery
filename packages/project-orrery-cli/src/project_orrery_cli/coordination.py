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
from project_orrery_core.control_snapshot import ControlSnapshotError, MAX_INPUT_BYTES, build_control_snapshot
from project_orrery_core.coordination_transport import (
    CoordinationTransportError,
    MAX_INPUT_BYTES as MAX_TRANSPORT_INPUT_BYTES,
    build_progressive_inspection_plan,
    build_reference_notice,
)

from .protocol import JsonExitCode, emit, issue, response


def _target(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--target", type=Path, default=Path("."))
    parser.add_argument("--json", action="store_true", dest="json_output")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inspect and update the Local-only coordination inbox")
    actions = parser.add_subparsers(dest="action", required=True)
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
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_TRANSPORT_INPUT_BYTES:
            raise CoordinationTransportError("transport input is absent or exceeds the byte limit")
        value = json.loads(path.read_text(encoding="utf-8"))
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
        if arguments.action == "inspect":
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
    except (CoordinationEventError, ControlSnapshotError, CoordinationTransportError) as exc:
        payload = response(command, status="error", exit_code=JsonExitCode.OPERATION_FAILED,
                           errors=[issue("coordination_operation_failed", str(exc))])
        if getattr(arguments, "json_output", False):
            emit(payload)
        else:
            print(f"ERROR: {exc}")
        return int(JsonExitCode.OPERATION_FAILED)
    payload = response(command, status="ok", exit_code=JsonExitCode.OK, data=data)
    if getattr(arguments, "json_output", False):
        emit(payload)
    else:
        print(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True))
    return int(JsonExitCode.OK)


if __name__ == "__main__":
    raise SystemExit(main())
