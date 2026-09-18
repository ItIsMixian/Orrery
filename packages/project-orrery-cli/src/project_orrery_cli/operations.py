"""Explicit local prepare, controlled resume and bounded operation commands."""
import argparse
import json
from pathlib import Path

from project_orrery_core.operation_context import OperationError, NeedsRevalidation, prepare_operation_context, read_json
from project_orrery_core.local_operation_adapter import resume_local_context
from project_orrery_core.operation_source_evidence import record_source
from project_orrery_core.task_operations import record_operation, query_operations
from project_orrery_core.execution_planning import prepare_operation_with_native_sync
from project_orrery_core.delivery_workflow import deliver_workflow, deliver_local_workflow
from project_orrery_core.read_subscription import enable_subscription, inspect_subscription, disable_subscription, update_subscription


def execute(context, action, **arguments):
    """Shared entry for a supported single-session or multi-agent adapter."""
    if action == "query":
        return query_operations(context, **arguments)
    return record_operation(context, kind=action, **arguments)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Task operations require a supported prepared context")
    parser.add_argument("action", choices=["prepare", "source", "bind", "delivery", "delivery-workflow", "subscription-enable", "subscription-inspect", "subscription-disable", "subscription-update", "technical-review", "feedback", "rework",
                                         "acceptance-carry-forward", "close", "reopen", "query", 'acceptance-policy',
                                         'technical-acceptance', 'read-sources-configure', 'read-sources-inspect',
                                         'read-sources-query', 'authority-continuation-prepare',
                                         'authority-continuation-inspect', 'authority-continuation-apply', 'historical-acceptance-inspect'])
    parser.add_argument("--context-ref")
    parser.add_argument('--slot-id')
    parser.add_argument('--collection-id', default='active')
    parser.add_argument("--project")
    parser.add_argument("--policy-path", default="docs/implementation/plans/2026-09-08-operation-authorizations.md")
    parser.add_argument("--grant-id")
    parser.add_argument("--actor-ref")
    parser.add_argument("--host-ref")
    parser.add_argument("--mode", choices=["read", "write"], default="write")
    parser.add_argument("--history-ref")
    parser.add_argument("--author-sha", help="Expected configured author revision, never an authority selector")
    parser.add_argument("--request", help="Bounded JSON arguments, never a descriptor or grant")
    parser.add_argument("--sync-native", action="store_true",
                        help="Explicit write prepare only: maintain native Scope/participation before authority checks")
    parser.add_argument("--resume-local", action="store_true",
                        help="Delivery workflow only: authorized local resumption, native sync, prepare and delivery")
    parser.add_argument("--native-recovery", help="Bounded native checkpoint, not a permission or record context")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.slot_id is not None and not args.action.startswith('subscription-'):
            raise OperationError('slot id is only for explicit subscription operations')
        if args.native_recovery and not args.resume_local:
            raise OperationError("native recovery requires explicit local resumption")
        if args.resume_local:
            if (args.action != "delivery-workflow" or args.mode != "write" or args.sync_native or
                    args.context_ref is not None or args.history_ref is not None or
                    not all((args.project, args.policy_path, args.grant_id, args.actor_ref,
                             args.host_ref, args.author_sha, args.request))):
                raise OperationError("local delivery resumption requires exact project/author/request, without context/history")
            request = read_json(Path(args.request).absolute())
            recovery = read_json(Path(args.native_recovery).absolute()) if args.native_recovery else None
            result = deliver_local_workflow(Path(args.project), policy_path=args.policy_path,
                grant_id=args.grant_id, actor_ref=args.actor_ref, host_ref=args.host_ref,
                author_sha=args.author_sha, request=request, native_recovery=recovery)
        elif args.sync_native:
            if (args.action != "prepare" or not args.project or args.mode != "write" or
                    args.context_ref is not None or args.history_ref is not None or args.request is not None):
                raise OperationError("--sync-native requires explicit project write prepare, without context/history/request")
            result = prepare_operation_with_native_sync(Path(args.project), policy_path=args.policy_path,
                grant_id=args.grant_id, actor_ref=args.actor_ref, host_ref=args.host_ref, author_sha=args.author_sha)
            result.pop("context", None)
        elif args.action == "prepare" and args.project is None:
            result = prepare_operation_context(context_ref=args.context_ref)
        elif args.action == "prepare":
            result = prepare_operation_context(project_root=Path(args.project), policy_path=args.policy_path,
                grant_id=args.grant_id, actor_ref=args.actor_ref, host_ref=args.host_ref, mode=args.mode,
                history_ref=args.history_ref, context_ref=args.context_ref, author_sha=args.author_sha)
            result.pop("context", None)
        elif args.action == 'historical-acceptance-inspect':
            if not args.project or not args.request or args.context_ref or args.history_ref:
                raise OperationError('historical inspection requires project and exact request, no context')
            from project_orrery_core.local_operation_adapter import inspect_historical_acceptance_target
            result = inspect_historical_acceptance_target(Path(args.project), **read_json(Path(args.request).absolute()))
        elif args.action.startswith('read-sources-') or args.action.startswith('authority-continuation-'):
            if not args.project or args.context_ref or args.history_ref:
                raise OperationError('read source configuration requires explicit project, not execution context')
            arguments = read_json(Path(args.request).absolute()) if args.request else {}
            from project_orrery_core.read_source_collection import (
                configure_read_collection, inspect_read_collection, ReadSourceCollectionReader)
            if args.action == 'read-sources-configure':
                result = configure_read_collection(Path(args.project), args.collection_id, **arguments)
            elif args.action == 'authority-continuation-prepare':
                from project_orrery_core.read_authority_continuation import prepare_authority_continuation
                result = prepare_authority_continuation(Path(args.project), **arguments)
            elif args.action == 'authority-continuation-inspect':
                from project_orrery_core.read_authority_continuation import inspect_authority_continuation
                result = inspect_authority_continuation(Path(args.project), **arguments)
            elif args.action == 'authority-continuation-apply':
                from project_orrery_core.read_authority_continuation import apply_authority_continuation
                result = apply_authority_continuation(Path(args.project), **arguments)
            elif arguments:
                raise OperationError('collection inspection/query does not accept write arguments')
            elif args.action == 'read-sources-inspect':
                result = inspect_read_collection(Path(args.project), args.collection_id)
            else:
                result = ReadSourceCollectionReader(Path(args.project), args.collection_id).query()
        elif args.action.startswith("subscription-"):
            if not args.project:
                raise OperationError("explicit subscription project required")
            arguments = read_json(Path(args.request).absolute()) if args.request else {}
            if 'slot_id' in arguments:
                raise OperationError('subscription slot is selected only by --slot-id')
            if args.slot_id is not None:
                arguments['slot_id'] = args.slot_id
            if args.action == "subscription-enable":
                result = enable_subscription(Path(args.project), context_ref=args.context_ref, **arguments)
            elif args.action == 'subscription-update':
                result = update_subscription(Path(args.project), context_ref=args.context_ref, **arguments)
            elif args.action == "subscription-disable":
                result = disable_subscription(Path(args.project), **arguments)
            else:
                if set(arguments) - {'slot_id'} or args.context_ref:
                    raise OperationError("subscription inspection accepts only project")
                result = inspect_subscription(Path(args.project), **arguments)
        elif args.project and args.context_ref:
            context = resume_local_context(Path(args.project), args.context_ref)
            arguments = read_json(Path(args.request).absolute()) if args.request else {}
            if args.action == "delivery-workflow":
                result = deliver_workflow(context, **arguments)
            else:
                result = record_source(context, **arguments) if args.action == "source" else execute(context, args.action, **arguments)
        else:
            raise NeedsRevalidation("needs-revalidation: explicit project and controlled context reference required")
    except (ValueError, OSError, TypeError) as exc:
        result = {"status": "needs-revalidation" if isinstance(exc, NeedsRevalidation) else "rejected",
                  "reason": str(exc) if isinstance(exc, OperationError) else "local source, arguments or storage unavailable",
                  "execution_capability": False, "model_calls": 0}
    print(json.dumps(result))
    return 2 if result.get("status") in {"unsupported", "needs-revalidation", "rejected", "indeterminate", "unavailable"} else 0


if __name__ == "__main__":
    raise SystemExit(main())
