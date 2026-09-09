"""Local retained-task query/preview; host restoration is default unsupported.

The top-level CLI dispatcher is owned by the integrator. This module is directly
invokable meanwhile; it never imports an adapter named in a JSON request.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from project_orrery_core.workstream_resumption import (
    execute_resumption, inspect_resumption, plan_resumption,
)
from .protocol import JsonExitCode, emit, issue, response


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inspect retained tasks and preview resumption")
    actions = parser.add_subparsers(dest="action", required=True)
    query = actions.add_parser("query")
    preview = actions.add_parser("preview")
    execute = actions.add_parser("execute")
    for command in (query, preview, execute):
        command.add_argument("--target", type=Path, default=Path("."))
        command.add_argument("--json", action="store_true", dest="json_output")
    query.add_argument("--workstream-id", required=True)
    preview.add_argument("--workstream-id", required=True)
    preview.add_argument("--preservation-ref", required=True)
    preview.add_argument("--operation-id", required=True)
    preview.add_argument("--destination", required=True, type=Path)
    preview.add_argument("--authority-sha", required=True)
    preview.add_argument("--recovery-baseline", required=True)
    preview.add_argument("--branch", required=True)
    preview.add_argument("--governing-doc", action="append", required=True)
    preview.add_argument("--expected-write", action="append", required=True)
    preview.add_argument("--adapter-manifest", required=True, type=Path)
    preview.add_argument("--platform-session-id", required=True)
    execute.add_argument("--preview", required=True, type=Path)
    execute.add_argument("--confirm-preview-sha256", required=True)
    return parser


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _read_preview(path: Path) -> dict:
    with path.open("rb") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError("preview exceeds 64 KiB")
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
    if not isinstance(value, dict):
        raise ValueError("preview must be an object")
    # Accept the exact output envelope as well as the bare preview.
    if value.get("command") == "resumption-preview" and value.get("status") == "ok":
        value = value.get("data")
    if not isinstance(value, dict) or value.get("contract_type") != "workstream-resumption-preview":
        raise ValueError("not a resumption preview")
    return value


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    command = "resumption-" + args.action
    try:
        if args.action == "query":
            data = inspect_resumption(args.target, args.workstream_id)
        elif args.action == "preview":
            data = plan_resumption(args.target, workstream_id=args.workstream_id,
                preservation_ref=args.preservation_ref, operation_id=args.operation_id,
                target=args.destination, authority_sha=args.authority_sha,
                governing_docs=args.governing_doc, expected_writes=args.expected_write,
                adapter_manifest=args.adapter_manifest, platform_session_id=args.platform_session_id,
                recovery_baseline=args.recovery_baseline, branch=args.branch)
        else:
            data = execute_resumption(args.target, _read_preview(args.preview),
                confirmed_preview_sha256=args.confirm_preview_sha256)
        unavailable = data.get("status") in {"unsupported", "blocked", "unknown", "degraded", "unavailable"}
        code = JsonExitCode.OPERATION_FAILED if unavailable else JsonExitCode.OK
        payload = response(command, status="warning" if unavailable else "ok", exit_code=code, data=data)
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        code = JsonExitCode.INVALID_REQUEST
        payload = response(command, status="error", exit_code=code,
            errors=[issue("resumption_request_failed", "Request or retained source could not be verified",
                          error_type=type(error).__name__)])
    if args.json_output:
        emit(payload)
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return int(code)


if __name__ == "__main__":
    raise SystemExit(main())
