"""Versioned schema facts owned by Project Orrery Core."""
from __future__ import annotations

import json
from importlib.resources import files
from typing import Any


PROJECT_MANIFEST_FORMAT = 1
DOCUMENT_SCHEMA = 1


def _read_schema(name: str) -> dict[str, Any]:
    resource = files("project_orrery_core").joinpath("schema", name)
    payload = json.loads(resource.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"invalid Core schema resource: {name}")
    return payload


AUTHORITY_SCHEMA = _read_schema("authority-v1.json")
PROJECT_MANIFEST_SCHEMA = _read_schema("project-manifest-v1.json")
COLLABORATION_SCHEMA = _read_schema("collaboration-v1.json")
TEAM_SCHEMA = _read_schema("team-v1.json")
WORKSTREAM_RELATIONS_SCHEMA = _read_schema("workstream-relations-v1.json")
WORKSTREAM_RELATION_EXECUTION_SCHEMA = _read_schema("workstream-relation-execution-v1.json")
WORKSTREAM_RELATION_CAPTURE_SCHEMA = _read_schema("workstream-relation-capture-v2.json")
WORKSTREAM_PROGRAM_HIERARCHY_SCHEMA = _read_schema("workstream-program-hierarchy-v1.json")
DOCUMENTATION_GOVERNANCE_FINDING_SCHEMA = _read_schema("documentation-governance-finding-v1.json")
CANDIDATE_FREEZE_RECEIPT_SCHEMA = _read_schema("candidate-freeze-receipt-v1.json")
CANDIDATE_VALIDATION_RECEIPT_SCHEMA = _read_schema("candidate-validation-receipt-v1.json")
PLATFORM_SESSION_BINDING_SCHEMA = _read_schema("platform-session-binding-v1.json")
WORKTREE_PARTICIPATION_SCHEMA = _read_schema("worktree-participation-v1.json")
COORDINATION_EVENT_SCHEMA = _read_schema("coordination-event-v1.json")
WORKSTREAM_DELIVERY_CONDITIONS_SCHEMA = _read_schema("workstream-delivery-conditions-v1.json")
EXCLUSIVE_RESOURCE_OWNERSHIP_SCHEMA = _read_schema("exclusive-resource-ownership-v1.json")
REQUIRED_SCAFFOLD_FILES = tuple(AUTHORITY_SCHEMA["required_scaffold_files"])
