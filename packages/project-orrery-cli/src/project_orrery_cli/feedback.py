"""Standalone feedback inspection and disposable fixture execution."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from project_orrery_core.feedback_coverage import (
    FeedbackCoverageError, append_feedback, inspect_feedback,
    isolated_feedback_fixture, read_feedback_input,
)
from .protocol import JsonExitCode, emit, issue, response


def build_parser():
    parser = argparse.ArgumentParser(description="Inspect version-bound feedback; real writes unsupported")
    actions = parser.add_subparsers(dest="action", required=True)
    inspect = actions.add_parser("inspect")
    inspect.add_argument("--target", type=Path, default=Path("."))
    validate = actions.add_parser("validate")
    validate.add_argument("record", type=Path)
    fixture = actions.add_parser("fixture-run", help="append and query unverified input in a disposable Git fixture")
    fixture.add_argument("record", type=Path)
    for action in (inspect, validate, fixture):
        action.add_argument("--json", action="store_true", dest="json_output")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    command = f"feedback-{args.action}"
    try:
        if args.action == "inspect":
            data = inspect_feedback(args.target)
        elif args.action == "validate":
            record = read_feedback_input(args.record)
            data = {"valid": True, "feedback_id": record["feedback_id"], "source_verified": False,
                    "execution_capability": False, "writes_performed": False, "network_performed": False}
        else:
            record = read_feedback_input(args.record)
            # CLI input cannot provide its own trusted delivery/source evidence.
            with isolated_feedback_fixture([]) as context:
                result = append_feedback(context.root, record, expected_revision=0, fixture=context)
                data = inspect_feedback(context.root, fixture=context)
                data.update({"fixture_append": result, "disposable_fixture": True})
        payload = response(command, status="ok", exit_code=JsonExitCode.OK, data=data)
        code = int(JsonExitCode.OK)
    except FeedbackCoverageError as exc:
        code = int(JsonExitCode.OPERATION_FAILED)
        payload = response(command, status="error", exit_code=JsonExitCode.OPERATION_FAILED,
                           errors=[issue("feedback_operation_failed", str(exc))])
    if args.json_output:
        emit(payload)
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
