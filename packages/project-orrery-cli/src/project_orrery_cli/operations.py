"""Standalone operation entry; real or serialized contexts cannot grant writes."""
import argparse
import json

from project_orrery_core.operation_context import OperationError, prepare_operation_context
from project_orrery_core.task_operations import record_operation, query_operations


def execute(context, action, **arguments):
    """Shared entry for a supported single-session or multi-agent adapter."""
    if action == "query":
        return query_operations(context, **arguments)
    return record_operation(context, kind=action, **arguments)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Task operations require a supported prepared context")
    parser.add_argument("action", choices=["prepare", "bind", "delivery", "technical-review", "feedback", "rework",
                                         "acceptance-carry-forward", "close", "reopen", "query"])
    parser.add_argument("--context-ref")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.action == "prepare":
        result = prepare_operation_context(context_ref=args.context_ref)
    else:
        result = {"status": "needs-revalidation", "reason": "cross-process host adapter unavailable",
                  "execution_capability": False, "git_calls": 0, "model_calls": 0}
    print(json.dumps(result))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
