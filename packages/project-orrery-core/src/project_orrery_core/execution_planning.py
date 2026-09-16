"""On-demand planning and pre-dispatch checks over existing Core sources.

No scheduler, task creation, persistent cache or replacement authority store.
The in-process planner only reuses a projection after re-reading source versions;
native preflight is always fresh and never takes permission from a saved plan.
"""
from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
import re
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from . import collaboration, planning_context
from . import task_operations

MAX_SELECTED = 32
MAX_RELATED = 64
MAX_BYTES = 512 * 1024


class ExecutionPlanningError(ValueError):
    pass


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def _ids(values: Sequence[str]) -> list[str]:
    if (isinstance(values, (str, bytes)) or not values or len(values) > MAX_SELECTED or
            any(not isinstance(v, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:@-]{0,127}", v)
                for v in values) or len(set(values)) != len(values)):
        raise ExecutionPlanningError("explicit unique bounded workstream IDs required")
    return sorted(values)


def _selected_sources(context: Mapping[str, Any], selected: list[str]) -> dict[str, Any]:
    """Expand relevant explicit prerequisites; never silently drop endpoints."""
    planning = context["planning"]
    # Package IDs and dependency endpoints are local to their owning Plan.
    # Keep that ownership through closure, hashing and the returned references.
    packages = [{**p, "plan_id": plan["plan_id"]}
                for plan in planning.get("plans", []) for p in plan["packages"]]
    by_package = {(p["plan_id"], p["package_id"]): p for p in packages}
    related = set(selected)
    selected_packages: set[tuple[str, str]] = set()
    dependencies = context.get("blocking_dependencies", [])
    changed = True
    while changed:
        before = (len(related), len(selected_packages))
        for package in packages:
            key = (package["plan_id"], package["package_id"])
            if related.intersection(package["task_ids"]) or key in selected_packages:
                selected_packages.add(key)
                related.update(package["task_ids"])
                for edge in package["depends_on"]:
                    endpoint = (package["plan_id"], edge["package_id"])
                    selected_packages.add(endpoint)
                    related.update(by_package.get(endpoint, {}).get("task_ids", []))
        for edge in dependencies:
            if edge["source_workstream_id"] in related:
                related.add(edge["target_workstream_id"])
        if len(related) > MAX_RELATED or len(selected_packages) > MAX_RELATED:
            raise ExecutionPlanningError("related dependency coverage exceeds bounded limit")
        changed = before != (len(related), len(selected_packages))
    actual = {row["workstream_id"]: row for row in context["actual_tasks"]}
    facts = {
        "selected": selected, "related": sorted(related),
        "tasks": [actual.get(i, {"workstream_id": i, "record_present": False,
                                "diagnostics": ["task-source-missing"]}) for i in sorted(related)],
        "packages": [p for p in packages if (p["plan_id"], p["package_id"]) in selected_packages],
        "dependencies": [e for e in dependencies if e["source_workstream_id"] in related],
        "planning_status": planning.get("status", "unknown"),
        "authority_sha": planning.get("authority_sha"),
        "planning_sources": planning.get("sources", []),
        "source_statuses": context.get("source_statuses", {}),
        "diagnostics": context.get("diagnostics", []) + planning.get("diagnostics", []),
        "coverage": {"scope": "explicit-selected-with-prerequisites",
                     "selected_count": len(selected), "related_count": len(related),
                     "consumer_completeness": "unknown",
                     "all_effective_plans_discovered": False},
    }
    if len(json.dumps(facts, ensure_ascii=False).encode("utf-8")) > MAX_BYTES:
        raise ExecutionPlanningError("selected source byte limit exceeded")
    return facts


def _arrangements(facts: Mapping[str, Any]) -> list[dict[str, Any]]:
    rows = []
    tasks = {t["workstream_id"]: t for t in facts["tasks"]}
    for identifier in facts["selected"]:
        task = tasks[identifier]
        reasons = list(task.get("diagnostics", []))
        conflicts = task.get("source_conflicts", [])
        if conflicts:
            reasons.append("task-source-conflict")
        if not task.get("record_present"):
            reasons.append("task-source-missing")
        if facts["planning_status"] != "ready":
            reasons.append("planning-source-not-ready")
        if facts["diagnostics"] or any(
                v not in {"ready", "read-only"} and not (key == "history" and v == "unavailable")
                for key, v in facts["source_statuses"].items()):
            # Empty legacy history is normal for a new/v2-only identity. A
            # failed history read still supplies a diagnostic and blocks reuse.
            reasons.append("shared-source-incomplete")
        packages = [p for p in facts["packages"] if identifier in p["task_ids"]]
        if not packages:
            reasons.append("explicit-package-mapping-missing")
        # Plan prerequisites are conditions to satisfy, not invented completion
        # facts. Mere delivery/closed observations cannot satisfy interface-ready.
        prerequisites = [{**edge, "plan_id": p["plan_id"]} for p in packages for edge in p["depends_on"]]
        native = [e for e in facts["dependencies"] if e["source_workstream_id"] == identifier]
        if any(not t.get("record_present") or t.get("source_conflicts") or t.get("diagnostics")
               for t in tasks.values()):
            reasons.append("related-task-source-incomplete")
        # Succession observations include proposed edges and do not carry the
        # original lifecycle/approval. Do not present those as confirmed gates.
        if native:
            reasons.append("native-dependency-confirmation-required")
        observation = task.get("graph_observation") or {}
        if observation.get("evidence_freshness") not in {None, "current"}:
            reasons.append("task-observation-stale")
        if observation.get("lifecycle_phase") in {"closed", "integrated"}:
            reasons.append("finished-identity-needs-explicit-resumption-or-distinct-delivery")
        rows.append({
            "workstream_id": identifier,
            "arrangement": "conditional" if reasons else "wait-for-input" if prerequisites or native else "reuse",
            "reason_codes": sorted(set(reasons + (["explicit-prerequisite-needs-verification"]
                                                  if prerequisites or native else []))),
            "package_ids": [p["package_id"] for p in packages],
            "package_refs": [{"plan_id": p["plan_id"], "package_id": p["package_id"]} for p in packages],
            "plan_prerequisites": prerequisites, "native_dependency_observations": native,
            "candidate_bindings": task.get("candidate_bindings", []),
            "participation": task.get("participation_declarations", []),
            "delivery_refs": [d.get("payload", {}).get("reference") for d in task.get("deliveries", [])],
            "execution_capability": False,
        })
    return rows


class ExecutionPlanner:
    """One bounded, private projection cache, not caller-supplied permission."""

    def __init__(self) -> None:
        self._fingerprint: str | None = None
        self._projection: dict[str, Any] | None = None

    def collect(self, project_root: Path, *, workstream_ids: Sequence[str]) -> dict[str, Any]:
        selected = _ids(workstream_ids)
        context = planning_context.collect_project_planning_context(Path(project_root))
        facts = _selected_sources(context, selected)
        fingerprint = _digest(facts)
        reused = fingerprint == self._fingerprint and self._projection is not None
        if not reused:
            self._projection = {"schema_version": 1, "contract_type": "execution-planning-input",
                "source_fingerprint": fingerprint, "authority_sha": facts["authority_sha"],
                "selected_workstream_ids": selected, "related_workstream_ids": facts["related"],
                "arrangements": _arrangements(facts), "source_statuses": facts["source_statuses"],
                "source_references": facts["planning_sources"], "coverage": facts["coverage"],
                "diagnostics": facts["diagnostics"], "read_only": True, "writes_performed": False,
                "execution_capability": False, "model_calls": 0}
            self._fingerprint = fingerprint
        result = copy.deepcopy(self._projection)
        result["projection_reused"] = reused
        result["captured_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
        return result


def collect_execution_planning(project_root: Path, *, workstream_ids: Sequence[str]) -> dict[str, Any]:
    return ExecutionPlanner().collect(project_root, workstream_ids=workstream_ids)


def _preflight_response(workstream_id, current, native, reasons, *, checks_complete):
    if current["arrangements"][0]["arrangement"] != "reuse":
        reasons.append("planning-conditions-not-established")
    return {"schema_version": 1, "contract_type": "execution-preflight", "workstream_id": workstream_id,
            "status": "needs-review" if reasons else "checked-within-scope",
            "reason_codes": sorted(set(reasons)), "native_gate": native,
            "current": current, "read_only": True, "writes_performed": False,
            "execution_capability": False, "dispatch_performed": False,
            "native_checks_complete": checks_complete, "consumer_completeness": "unknown"}


def preflight_execution(project_root: Path, *, workstream_id: str,
                        previous_source_fingerprint: str, expected_head: str,
                        expected_scope_revision: int, planner: ExecutionPlanner | None = None) -> dict[str, Any]:
    """Fresh read-only native check; saved planning output is never trusted."""
    if (not isinstance(previous_source_fingerprint, str) or not re.fullmatch(r"[0-9a-f]{64}", previous_source_fingerprint)
            or not isinstance(expected_head, str) or not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", expected_head)
            or type(expected_scope_revision) is not int or expected_scope_revision < 1):
        raise ExecutionPlanningError("exact source fingerprint, HEAD and positive Scope revision required")
    selected = _ids([workstream_id])
    current = (planner or ExecutionPlanner()).collect(project_root, workstream_ids=selected)
    reasons = []
    if current["source_fingerprint"] != previous_source_fingerprint:
        reasons.append("planning-inputs-changed")
    native = None
    checks_complete = False
    try:
        status = collaboration.inspect_worktree_status(project_root)
        session = status["session"].get("record")
        if (status["identity"]["is_primary"] or status["session"]["state"] != "current" or
                not isinstance(session, Mapping) or session["workstream_id"] != workstream_id):
            reasons.append("current-isolated-task-binding-required")
        else:
            if not session.get("expected_writes") or not session.get("platform_session"):
                reasons.append("explicit-write-scope-and-platform-binding-required")
            from .worktree_participation import inspect_participation_identity
            participation = inspect_participation_identity(project_root, identity=status["identity"],
                session=session, session_state=status["session"]["state"])
            event = participation.get("event") or {}
            if (participation.get("status") != "current" or event.get("claim_state") != "active" or
                    event.get("participation_state") != "active"):
                reasons.append("current-active-participation-required")
            if status["identity"]["head"] != expected_head or session["scope_revision"] != expected_scope_revision:
                reasons.append("head-or-scope-revision-changed")
            gate = collaboration._session_scope_gate(session)
            if not gate["allowed"]:
                reasons.append(gate["reason"])
            if session["lifecycle_phase"] in {"closed", "integrated"}:
                reasons.append("finished-execution-binding")
            overlap = collaboration.inspect_worktree_overlap(project_root)
            native = collaboration.evaluate_scope_expansion(overlap["current_scope"], session, overlap["findings"])
            if not native["allowed"]:
                reasons.append(native["reason"])
            if any(f.get("kind") in {"unknown", "direct"} or f.get("severity") == "l3" or
                   not f.get("acknowledgement_complete", False) for f in overlap["findings"]):
                reasons.append("native-overlap-not-cleared")
            if not native["allowed"] or "native-overlap-not-cleared" in reasons:
                # A hard refusal cannot become permission by reading more
                # dependencies. Keep the skipped checks explicit, never cached.
                return _preflight_response(workstream_id, current, native, reasons, checks_complete=False)
            from .workstream_relation_capture import relation_gate_eligibility
            dependencies = relation_gate_eligibility(project_root, source_workstream_id=workstream_id,
                                                       required_for="implementation")
            if not dependencies["eligible"]:
                reasons.append("native-implementation-dependency")
            end = collaboration.inspect_worktree_status(project_root)
            end_session = end["session"].get("record") or {}
            if (end["session"]["state"] != "current" or
                    any(end["identity"].get(k) != status["identity"].get(k)
                        for k in ("head", "integration_oid", "dirty_fingerprint", "worktree_id")) or
                    any(end_session.get(k) != session.get(k) for k in
                        ("workstream_id", "scope_revision", "scope_fingerprint", "platform_session", "lifecycle_phase"))):
                reasons.append("native-binding-changed-during-check")
            checks_complete = True
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        reasons.append("native-source-unavailable")
        native = {"allowed": False, "error_type": type(error).__name__}
    return _preflight_response(workstream_id, current, native, reasons, checks_complete=checks_complete)


def reconcile_execution_records(context: Any, *, cursor: Mapping[str, Any] | None = None,
                                requests: Sequence[Mapping[str, Any]] = (), apply: bool = False) -> dict[str, Any]:
    """Replay only existing pending intents through the original authorized writer."""
    if not isinstance(requests, (list, tuple)) or len(requests) > 8 or type(apply) is not bool:
        raise ExecutionPlanningError("at most eight explicit pending replays")
    before = task_operations.query_operations(context, cursor=cursor)
    pending = set(before["pending_operations"])
    replayable = {e["idempotency_key"]: e for e in before["events"] if e["operation_id"] in pending}
    checked = []
    seen = set()
    for request in requests:
        keys = {"workstream_id", "kind", "payload", "idempotency_key", "expected_revision", "binding_ref"}
        if not isinstance(request, Mapping) or set(request) != keys:
            raise ExecutionPlanningError("pending replay requires exact original request fields")
        key = request["idempotency_key"]
        if not isinstance(key, str) or key in seen:
            raise ExecutionPlanningError("pending replay keys must be unique strings")
        seen.add(key)
        event = replayable.get(key)
        if event is None or any(request[k] != event[k] for k in keys - {"expected_revision"}):
            raise ExecutionPlanningError("cannot infer or replace a missing operation")
        if type(request["expected_revision"]) is not int or request["expected_revision"] != event["revision"] - 1:
            raise ExecutionPlanningError("pending replay revision mismatch")
        checked.append(dict(request))
    results = []
    if apply:
        for request in checked:
            results.append(task_operations.record_operation(context, **request))
    after = task_operations.query_operations(context, cursor=cursor) if results else before
    return {"status": "pending" if after["pending_operations"] else "caught-up",
            "cursor": after["cursor"], "pending_operations": after["pending_operations"],
            "replayed_count": len(results), "planned_replay_count": len(checked),
            "writes_performed": bool(results), "execution_capability": False,
            "git_calls": 0, "model_calls": 0, "source": after["source"]}


def _native_sync_unnecessary(root: Path, status: Mapping[str, Any]) -> bool:
    """Fresh local maintenance decision only, never a reusable admission proof.

    The caller obtains status from the native reader in this invocation. Do not
    collect a second full overlap here: the complete prepare still owns that
    check. Retain the owner/binding and implementation relation gate which sync
    additionally enforces; a failed observation cannot become a fast path.
    """
    from . import worktree_participation as participation
    from .workstream_relation_capture import relation_gate_eligibility
    c = collaboration
    session, identity = status["session"]["record"], status["identity"]
    if status["session"]["state"] != "current":
        return False
    observation = session.get("scope_observation") or {}
    fingerprint = session.get("scope_fingerprint")
    if (c.load_collaboration_config(root).project_mode != "personal" or session["project_mode"] != "personal"
            or identity["is_primary"] or Path(identity["worktree_path"]).resolve() != root.resolve()
            or any(session[key] != identity[key] for key in c._SESSION_IDENTITY_FIELDS)
            or session["member_id"] != identity["member_id"] or session["host_id"] != identity["host_id"]
            or session["active_host_id"] != identity["host_id"] or session["observability"] != "local"
            or session["runtime_condition"] != "active" or not session.get("platform_session")
            or session["lifecycle_phase"] not in {"implementing", "validating", "review-ready"}
            or not isinstance(fingerprint, str) or not re.fullmatch(r"[0-9a-f]{64}", fingerprint)
            or observation.get("scope_fingerprint") != fingerprint
            or observation.get("scope_revision") != session["scope_revision"]
            or not c._session_scope_gate(session)["allowed"]
            or any(f.get("disposition") in {"open", "acknowledged"} for f in session.get("findings", []))):
        return False
    part = participation.inspect_participation_identity(root, identity=identity, session=session, session_state="current")
    event = part.get("event") or {}
    if (part["status"] != "current" or part.get("participant_effect") != "workstream-peer"
            or event.get("participant_kind") != "workstream" or event.get("workstream_role") != "primary"
            or event.get("worktree_id") != identity["worktree_id"] or event.get("workstream_id") != session["workstream_id"]
            or event.get("claim_state") != "active" or event.get("participation_state") != "active"):
        return False
    return relation_gate_eligibility(root, source_workstream_id=session["workstream_id"],
                                     required_for="implementation")["eligible"] is True


def prepare_operation_with_native_sync(project_root: Path, *, policy_path: str, grant_id: str,
                                       actor_ref: str, host_ref: str, author_sha: str | None = None,
                                       native_target: Mapping[str, Any] | None = None,
                                       native_recovery: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Explicit write-prepare composition, never used by ordinary record/query.

    Capture native concurrency conditions from the actual target, not a caller
    descriptor. Native maintenance is not a grant: prepare still checks the
    configured authority. Neither step is rolled back or automatically replayed.
    """
    from .operation_context import OperationError, NeedsRevalidation, prepare_operation_context
    if (not isinstance(project_root, (str, Path)) or not str(project_root).strip() or
            any(not isinstance(value, str) or not value.strip() for value in
                (policy_path, grant_id, actor_ref, host_ref)) or
            (author_sha is not None and (not isinstance(author_sha, str) or not author_sha.strip()))):
        raise OperationError("explicit project, policy, grant, actor and host required for native sync prepare")
    root = Path(project_root).expanduser().absolute()
    result = {"status": "needs-revalidation", "prepare_attempted": False, "prepare_completed": False,
              "execution_capability": False, "model_calls": 0, "automatic_retry_allowed": False}
    try:
        status = collaboration.inspect_worktree_status(root)
        session = status["session"]["record"]
        if not isinstance(session, Mapping):
            raise NeedsRevalidation("needs-revalidation: existing native session required")
        if native_target is not None and (set(native_target) != {"session_version", "identity"} or
                native_target["session_version"] != collaboration.workstream_session_version(session) or
                native_target["identity"] != {key: status["identity"][key]
                                              for key in collaboration._SESSION_IDENTITY_FIELDS}):
            raise NeedsRevalidation("native operation target changed")
        conditions = {
            "expected_session_version": collaboration.workstream_session_version(session),
            "expected_scope_revision": session["scope_revision"],
            "expected_identity": {key: status["identity"][key] for key in collaboration._SESSION_IDENTITY_FIELDS},
            "reason": ("Authorized local delivery-workflow resumption maintenance" if native_target is not None else
                       "Explicit task-operations prepare --sync-native maintenance"),
        }
        if native_recovery is not None:
            if (not isinstance(native_recovery, Mapping) or
                    set(native_recovery) != {"original_conditions", "resume"} or
                    not isinstance(native_recovery["original_conditions"], Mapping) or
                    set(native_recovery["original_conditions"]) != set(conditions) or
                    not isinstance(native_recovery["resume"], Mapping) or
                    native_recovery["original_conditions"]["expected_identity"] != conditions["expected_identity"]):
                raise NeedsRevalidation("native recovery target or shape changed")
            conditions = dict(native_recovery["original_conditions"])
        # A checkpoint must be verified by the original native backup/CAS path,
        # even if a current observation could otherwise skip maintenance.
        skip_sync = native_recovery is None and _native_sync_unnecessary(root, status)
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        return {**result, "reason": "native target conditions unavailable", "native_sync": {
            "status": "refused", "writes_performed": False, "local_work_allowed": False}}
    if skip_sync:
        synchronized = {"status": "not-needed", "performed": False, "writes_performed": False,
            "steps_completed": [], "local_work_allowed": False, "execution_capability": False,
            "reason": "local-state-current; full-prepare-required"}
    else:
        try:
            recovery_arguments = {} if native_recovery is None else {"resume": dict(native_recovery["resume"])}
            synchronized = sync_local_execution(root, **conditions, apply=True, **recovery_arguments)
        except (OSError, ValueError, TypeError, subprocess.SubprocessError, KeyboardInterrupt):
            # An exceptional native call may have published before losing its result.
            # Preserve its input conditions, not a false 'nothing was written' claim.
            return {**result, "reason": "native maintenance outcome unconfirmed", "native_sync": {
                "status": "indeterminate", "writes_performed": None, "local_work_allowed": False,
                "original_conditions": conditions, "automatic_retry_allowed": False}}
    result["native_sync"] = synchronized
    if synchronized.get("resume") is not None:
        result["native_recovery"] = {"original_conditions": conditions, "resume": synchronized["resume"]}
    if not skip_sync and (synchronized.get("status") != "synchronized" or synchronized.get("local_work_allowed") is not True):
        return {**result, "reason": "native maintenance did not clear preparation"}
    result["prepare_attempted"] = True
    try:
        prepared = prepare_operation_context(project_root=root, policy_path=policy_path, grant_id=grant_id,
            actor_ref=actor_ref, host_ref=host_ref, mode="write", author_sha=author_sha)
    except (OSError, ValueError, TypeError, subprocess.SubprocessError, KeyboardInterrupt) as exc:
        return {**result, "status": "needs-revalidation" if isinstance(exc, NeedsRevalidation) else "rejected",
            "reason": str(exc) if isinstance(exc, OperationError) else "local preparation outcome unconfirmed",
            "prepare_outcome": "unconfirmed"}
    return {**result, **prepared, "native_sync": synchronized, "prepare_attempted": True,
            "prepare_completed": prepared.get("status") == "ready", "automatic_retry_allowed": False}


def sync_local_execution(project_root: Path, *, expected_session_version: str,
                         expected_scope_revision: int, expected_identity: Mapping[str, Any],
                         reason: str, apply: bool = False,
                         resume: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Explicit local Personal maintenance, independent of operation credentials.

    Request versions/checkpoints are concurrency conditions, never permission.
    No background events, source writes, automatic confirmation or task records.
    """
    from . import worktree_participation as participation
    from .workstream_relation_capture import relation_gate_eligibility
    c = collaboration
    root = Path(project_root).expanduser().absolute()
    if (not isinstance(reason, str) or not reason.strip() or len(reason) > 512 or
            type(apply) is not bool or type(expected_scope_revision) is not int or expected_scope_revision < 1 or
            not isinstance(expected_session_version, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_session_version) or
            not isinstance(expected_identity, Mapping)):
        raise ExecutionPlanningError("bounded reason and exact version/Scope/identity conditions required")
    result = {"status": "refused", "steps_completed": [], "writes_performed": False,
              "local_work_allowed": False, "execution_capability": False, "automatic": False,
              "network_performed": False, "model_calls": 0, "resume": None, "reason_codes": [],
              "maintenance_reason": reason}
    pending_write = None
    try:
        status = c.inspect_worktree_status(root)
        identity, session = status["identity"], status["session"]["record"]
        if (not isinstance(session, Mapping) or c.load_collaboration_config(root).project_mode != "personal" or
                session["project_mode"] != "personal" or identity["is_primary"] or
                Path(identity["worktree_path"]).resolve() != root.resolve() or
                session["worktree_id"] != identity["worktree_id"] or session["branch"] != identity["branch"] or
                session["member_id"] != identity["member_id"] or session["host_id"] != identity["host_id"] or
                session["active_host_id"] != identity["host_id"] or session["observability"] != "local" or
                session["lifecycle_phase"] in {"closed", "integrated"} or not session.get("platform_session")):
            raise ExecutionPlanningError("current local isolated Personal owner and explicit binding required")
        if any(key not in expected_identity or identity[key] != expected_identity[key] for key in c._SESSION_IDENTITY_FIELDS):
            raise ExecutionPlanningError("actual target identity changed")
        version = c.workstream_session_version(session)
        part = participation.inspect_participation_identity(root, identity=identity, session=session,
                                                           session_state=status["session"]["state"])
        event = part.get("event") or {}
        if (event.get("participant_kind") != "workstream" or event.get("workstream_role") != "primary" or
                event.get("worktree_id") != identity["worktree_id"] or event.get("workstream_id") != session["workstream_id"] or
                event.get("claim_state") != "active" or event.get("participation_state") != "active" or
                any(f["code"] not in {"participation-identity-stale", "workstream-participation-session-unavailable"}
                    for f in part.get("findings", []))):
            raise ExecutionPlanningError("existing active primary participation required; cannot infer or recreate")
        scope_done = resume is not None
        if scope_done:
            if (not isinstance(resume, Mapping) or set(resume) != {
                    "scope_session_version", "backup_digest", "participation_revision"} or
                    resume["scope_session_version"] != version or
                    not isinstance(resume["backup_digest"], str) or not re.fullmatch(r"[0-9a-f]{64}", resume["backup_digest"]) or
                    type(resume["participation_revision"]) is not int):
                raise ExecutionPlanningError("resume conditions changed")
            backup = c.worktree_session_path(root).parent / "session-backups" / (resume["backup_digest"] + ".json")
            if c._session_path_is_reparse(backup.parent.lstat()) or not backup.parent.is_dir():
                raise ExecutionPlanningError("original local backup directory is unsafe")
            raw = c._session_bytes(backup)
            if raw is None or hashlib.sha256(raw).hexdigest() != resume["backup_digest"]:
                raise ExecutionPlanningError("original local backup is unavailable")
            original = json.loads(raw)
            c.validate_collaboration_contract(original)
            observed_fields = {*c._SESSION_IDENTITY_FIELDS, "captured_at", "scope_revision", "scope_observation",
                               "scope_fingerprint", "last_scope_expansion", "affected_subsystem_ids", "findings",
                               "finding_history", "runtime_condition"}
            if (c.workstream_session_version(original) != expected_session_version or
                    original["scope_revision"] != expected_scope_revision or
                    session["scope_revision"] not in {expected_scope_revision, expected_scope_revision + 1} or
                    any(session.get(key) != original.get(key) for key in set(original) | set(session) if key not in observed_fields) or
                    session.get("finding_history", [])[:len(original.get("finding_history", []))] != original.get("finding_history", []) or
                    status["session"]["state"] != "current" or
                    event["revision"] not in {resume["participation_revision"], resume["participation_revision"] + 1}):
                raise ExecutionPlanningError("resume no longer matches the original local intent")
            if event["revision"] != resume["participation_revision"] and part["status"] != "current":
                raise ExecutionPlanningError("participation changed independently")
            result["resume"] = dict(resume)
            result["steps_completed"] = ["scope"]
        elif version != expected_session_version or session["scope_revision"] != expected_scope_revision:
            raise ExecutionPlanningError("original session or Scope version changed")
        overlap = c.inspect_worktree_overlap(root)
        expansion = c.evaluate_scope_expansion(overlap["current_scope"], session, overlap["findings"])
        result["expansion"] = expansion
        if (not expansion["allowed"] or any(f.get("kind") in {"unknown", "direct"} or f.get("severity") == "l3" or
                not f.get("acknowledgement_complete", False) for f in overlap["findings"])):
            result.update(status="needs-review", reason_codes=["native-scope-needs-review"], findings=overlap["findings"])
            return result
        already_current = (status["session"]["state"] == "current" and part["status"] == "current" and
                           session.get("scope_fingerprint") == overlap["current_scope"]["scope_fingerprint"] and
                           c._session_scope_gate(session)["allowed"])
        if not apply:
            result.update(status="preview", planned_steps=[] if already_current else
                          (["participation", "fresh"] if scope_done else ["scope", "participation", "fresh"]),
                          current_session_version=version, current_scope_revision=session["scope_revision"])
            return result
        if not scope_done and not already_current:
            pending_write = {"step": "scope", "expected_session_version": version,
                             "expected_scope_revision": session["scope_revision"],
                             "expected_identity": {key: identity[key] for key in c._SESSION_IDENTITY_FIELDS},
                             "session_path": status["session"].get("path")}
            refreshed = c.refresh_workstream_scope(root, expected_session_version=version,
                                                   expected_identity=identity, reason=reason)
            pending_write = None
            result["steps_completed"].append("scope")
            result["writes_performed"] = True
            session, version = refreshed["session"], refreshed["session_version"]
            result["resume"] = {"scope_session_version": version,
                                "backup_digest": Path(refreshed["backup_path"]).stem,
                                "participation_revision": event["revision"]}
            if not refreshed["local_work_allowed"] or refreshed["review_ready_blocked"]:
                result.update(status="needs-review", reason_codes=["scope-updated-but-not-allowed"])
                return result
            status = c.inspect_worktree_status(root)
            part = participation.inspect_participation_identity(root, identity=status["identity"],
                session=status["session"]["record"], session_state=status["session"]["state"])
        if not already_current and part["status"] != "current":
            pending_write = {"step": "participation", "expected_session_version": version,
                             "expected_participation_revision": event["revision"],
                             "expected_identity": {key: identity[key] for key in c._SESSION_IDENTITY_FIELDS},
                             "session_path": status["session"].get("path")}
            participation.transition_worktree_participation(root, expected_revision=event["revision"],
                expected_session_version=version, expected_identity=identity)
            pending_write = None
            result["writes_performed"] = True
            result["steps_completed"].append("participation")
        end = c.inspect_worktree_status(root)
        end_session = end["session"]["record"]
        final_overlap = c.inspect_worktree_overlap(root)
        final_gate = c.evaluate_scope_expansion(final_overlap["current_scope"], end_session, final_overlap["findings"])
        final_part = participation.inspect_participation_identity(root, identity=end["identity"],
            session=end_session, session_state=end["session"]["state"])
        dependencies = relation_gate_eligibility(root, source_workstream_id=session["workstream_id"], required_for="implementation")
        last = c.inspect_worktree_status(root)
        allowed = (end["session"]["state"] == last["session"]["state"] == "current" and c.workstream_session_version(end_session) == version and
            c.workstream_session_version(last["session"]["record"]) == version and
            all(last["identity"][key] == identity[key] == end["identity"][key] for key in c._SESSION_IDENTITY_FIELDS) and
            final_part["status"] == "current" and final_gate["allowed"] and c._session_scope_gate(end_session)["allowed"] and
            dependencies["eligible"] and not final_overlap["findings"])
        result.update(status="synchronized" if allowed else "needs-review", local_work_allowed=bool(allowed),
            final_session_version=c.workstream_session_version(end_session), final_scope_revision=end_session["scope_revision"],
            final_participation_revision=(final_part.get("event") or {}).get("revision"),
            reason_codes=[] if allowed else ["final-native-check-not-cleared"])
        result["steps_completed"].append("fresh")
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        result.update(status="partial" if result["steps_completed"] else "refused",
                      reason_codes=[str(error)[:512]], error_type=type(error).__name__)
        if pending_write is not None:
            # A native writer can publish before losing its return value. Never
            # infer no write from an exception, including a resumed append.
            result.update(status="indeterminate", writes_performed=None, local_work_allowed=False,
                          pending_write=pending_write, automatic_retry_allowed=False,
                          original_conditions={"expected_session_version": expected_session_version,
                              "expected_scope_revision": expected_scope_revision,
                              "expected_identity": dict(pending_write["expected_identity"]), "reason": reason})
    return result
