"""Unified source-checkout entry point for the Project Orrery CLI."""
from __future__ import annotations

import sys

from . import (
    authority_consumer,
    authority_migrate,
    authority_restore,
    collaboration_contract,
    coordination,
    delivery,
    exclusive_resources,
    feedback,
    integration,
    maintenance,
    operating_rules,
    operations,
    review,
    resumption,
    scaffold,
    team,
    update,
    validate,
    worktree,
    workstream_relations,
)


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if not arguments or arguments[0] in {"-h", "--help"}:
        print(
            "usage: project-orrery "
            "{scaffold|validate|check-update|operating-rules|authority-consumer|migrate-authority-model|"
            "restore-authority-model|collaboration-contract|coordination|coordination-delivery|exclusive-resources|feedback|task-operations|resumption|worktree|relations|integrate|review|team|maintenance} [options]"
        )
        return 0
    command = arguments.pop(0)
    commands = {
        "authority-consumer": authority_consumer.main,
        "operating-rules": operating_rules.main,
        "scaffold": scaffold.main,
        "validate": validate.main,
        "check-update": update.main,
        "migrate-authority-model": authority_migrate.main,
        "restore-authority-model": authority_restore.main,
        "collaboration-contract": collaboration_contract.main,
        "coordination": coordination.main,
        "coordination-delivery": delivery.main,
        "exclusive-resources": exclusive_resources.main,
        "feedback": feedback.main,
        "task-operations": operations.main,
        "resumption": resumption.main,
        "worktree": worktree.main,
        "relations": workstream_relations.main,
        "integrate": integration.main,
        "review": review.main,
        "team": team.main,
        "maintenance": maintenance.main,
    }
    selected = commands.get(command)
    if selected is None:
        print(f"ERROR: unknown command: {command}", file=sys.stderr)
        return 2
    return selected(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
