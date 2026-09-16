"""Standalone CLI for durable Local-only coordination delivery records."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from project_orrery_core.coordination_delivery import (
    MAX_DELIVERY_RECORD_BYTES,
    CoordinationDeliveryError,
    append_coordination_delivery,
    load_coordination_deliveries,
    validate_coordination_delivery,
)

from .protocol import JsonExitCode, emit, issue, response
from project_orrery_core.verified_delivery_inbox import queue_verified_delivery


def _target(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--target", type=Path, default=Path("."))
    parser.add_argument("--json", action="store_true", dest="json_output")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inspect and append durable coordination delivery records")
    actions = parser.add_subparsers(dest="action", required=True)
    inspect = actions.add_parser("inspect", help="inspect bounded append-only delivery histories")
    _target(inspect)
    validate = actions.add_parser("validate", help="validate one delivery record without writing")
    validate.add_argument("record", type=Path)
    validate.add_argument("--json", action="store_true", dest="json_output")
    append = actions.add_parser("append", help="append one delivery record under item CAS")
    _target(append)
    append.add_argument("record", type=Path)
    append.add_argument("--expected-revision", type=int, required=True)
    append.add_argument("--dry-run", action="store_true")
    verified = actions.add_parser("queue-verified", help="Verify one delivery into the local query-only role inbox")
    verified.add_argument("--target", type=Path, required=True)
    verified.add_argument("--context-ref", required=True, help="Existing source-read locator, never queue authority")
    verified.add_argument("--operation-id", required=True)
    verified.add_argument("--member-id", required=True)
    verified.add_argument("--host-id", required=True)
    verified.add_argument("--apply", action="store_true", help="Explicit local enqueue; default is read-only preview")
    verified.add_argument("--json", action="store_true", dest="json_output")
    return parser


def _load(path: Path) -> dict[str, object]:
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_DELIVERY_RECORD_BYTES:
            raise CoordinationDeliveryError("delivery input is absent or exceeds the byte limit")
        value = json.loads(path.read_text(encoding="utf-8"))
    except CoordinationDeliveryError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CoordinationDeliveryError(f"cannot read delivery record: {exc}") from exc
    if not isinstance(value, dict):
        raise CoordinationDeliveryError("delivery input must contain a JSON object")
    return value


def main(argv: list[str] | None = None) -> int:
    arguments = build_parser().parse_args(argv)
    command = f"coordination-delivery-{arguments.action}"
    try:
        if arguments.action == "queue-verified":
            data = queue_verified_delivery(arguments.target, context_ref=arguments.context_ref,
                operation_id=arguments.operation_id, member_id=arguments.member_id, host_id=arguments.host_id,
                apply=arguments.apply)
            if data["status"] in {"rejected", "indeterminate"}:
                if arguments.json_output:
                    emit(response(command, status="error", exit_code=JsonExitCode.OPERATION_FAILED, data=data))
                else:
                    print(json.dumps(data, ensure_ascii=False))
                return int(JsonExitCode.OPERATION_FAILED)
        elif arguments.action == "inspect":
            data = load_coordination_deliveries(arguments.target)
        elif arguments.action == "validate":
            record = _load(arguments.record)
            validate_coordination_delivery(record)
            data = {
                "valid": True, "record_id": record["record_id"],
                "writes_performed": False, "network_performed": False,
            }
        else:
            data = append_coordination_delivery(
                arguments.target, _load(arguments.record),
                expected_revision=arguments.expected_revision, apply=not arguments.dry_run,
            )
    except CoordinationDeliveryError as exc:
        payload = response(
            command, status="error", exit_code=JsonExitCode.OPERATION_FAILED,
            errors=[issue("coordination_delivery_operation_failed", str(exc))],
        )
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
