"""Lightweight Git-private active-task projection for Personal Mode.

The startup path is deliberately narrow: one Git worktree-registry read,
bounded Git-private session JSON reads, and one existing Maintenance cache
snapshot.  It never opens worktree source files, Scope observations, findings,
or diffs.  Target-scoped Git evidence is collected only by the detail API.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import stat
import subprocess
import time
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from project_orrery_core.candidate_freeze import inspect_candidate_lifecycle
from project_orrery_core.subprocess_policy import no_window_options
from project_orrery_core.planning_context import planning_input_paths
from .unified_observatory import render_source_notice


PROJECTION_CONTRACT = "orrery-active-task-projection-v1"
SESSION_LIMIT = 512 * 1024
WORKTREE_LIMIT = 256
FINISHED_PHASES = {"integrated", "closed", "superseded"}


def _normalized(value: object) -> str:
    return os.path.normcase(os.path.normpath(os.path.abspath(os.fspath(value))))


def _git(root: Path, *arguments: str) -> str:
    completed = subprocess.run(
        ["git", *arguments], cwd=root, capture_output=True, text=True, check=False,
        **no_window_options(),
    )
    if completed.returncode != 0:
        raise ValueError(completed.stderr.strip() or "Git worktree registry is unavailable")
    return completed.stdout


def _parse_worktree_porcelain(value: str) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    current: dict[str, Any] = {}
    for line in value.splitlines() + [""]:
        if not line:
            if current:
                records.append(current)
                current = {}
            continue
        key, _, data = line.partition(" ")
        current[key] = data if data else True
    if len(records) > WORKTREE_LIMIT:
        raise ValueError("Git worktree registry exceeds the bounded task projection limit")
    return records


def discover_worktree_registry(project_root: Path) -> dict[str, Any]:
    """Resolve registry records and private session paths without opening worktrees."""

    root = Path(project_root).resolve()
    records = _parse_worktree_porcelain(_git(root, "worktree", "list", "--porcelain"))
    common_value = _git(root, "rev-parse", "--git-common-dir").strip()
    common = Path(common_value)
    if not common.is_absolute():
        common = root / common
    common = common.resolve()
    return _registered_session_paths(common, records)


def _registered_session_paths(common: Path, records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Reuse an already-read Git registry; no child process or source-tree scan."""
    if len(records) > WORKTREE_LIMIT:
        raise ValueError("Git worktree registry exceeds the bounded task projection limit")
    primary_path = _normalized(records[0]["worktree"]) if records else ""
    admin_by_path: dict[str, Path] = {}
    linked_root = common / "worktrees"
    if linked_root.is_dir():
        for admin in list(linked_root.iterdir())[:WORKTREE_LIMIT]:
            marker = admin / "gitdir"
            try:
                if marker.is_symlink() or marker.stat().st_size > 16 * 1024:
                    continue
                git_file = Path(marker.read_text(encoding="utf-8").strip())
                worktree = git_file.parent if git_file.name == ".git" else git_file
                admin_by_path[_normalized(worktree)] = admin.resolve()
            except (OSError, UnicodeError):
                continue
    enriched: list[dict[str, Any]] = []
    for item in records:
        path_key = _normalized(item["worktree"])
        is_primary = path_key == primary_path
        git_dir = common if is_primary else admin_by_path.get(path_key)
        enriched.append({
            **item,
            "is_primary": is_primary,
            "worktree_exists": Path(str(item["worktree"])).is_dir(),
            "session_path": str(git_dir / "orrery" / "worktree.json") if git_dir else None,
        })
    return {"common_dir": common, "records": enriched, "registry_calls": 2}


def _bounded_session(path_value: object, common_dir: Path) -> tuple[dict[str, Any] | None, str, int]:
    if not path_value:
        return None, "missing", 0
    path = Path(str(path_value))
    try:
        resolved = path.resolve()
        resolved.relative_to(common_dir.resolve())
        if path.is_symlink() or not path.is_file():
            return None, "missing", 0
        size = path.stat().st_size
        if size > SESSION_LIMIT:
            return None, "broken", 0
        with path.open("rb") as stream:
            raw = stream.read(SESSION_LIMIT + 1)
        if len(raw) > SESSION_LIMIT:
            return None, "broken", 0
        value = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError):
        return None, "broken", 0
    if not isinstance(value, dict) or value.get("contract_type") != "workstream-session":
        return None, "broken", size
    return value, "available", size


def _candidate_status(record: Mapping[str, Any], session: Mapping[str, Any] | None) -> dict[str, Any]:
    session_path = record.get("session_path")
    if not session_path or session is None:
        return {
            "candidate_state": "unknown", "validation_status": "unknown",
            "closure_state": "unknown", "status_code": "candidate-evidence-unknown",
            "display_label": "候选证据待确认", "candidate_sha": None,
            "freeze_receipt_id": None, "validation_receipt_ids": [],
            "receipt_files_read": 0, "receipt_bytes_read": 0, "broken_receipt_files": 0,
            "writes_performed": False, "network_performed": False,
        }
    return inspect_candidate_lifecycle(
        Path(str(session_path)).parent,
        workstream_id=str(session.get("workstream_id", "")),
        head_oid=str(record.get("HEAD", "")) or None,
        lifecycle_phase=str(session.get("lifecycle_phase", "unknown")),
        closure_reason=str(session["closure_reason"]) if session.get("closure_reason") else None,
    )


def _graph_session_row(record: Mapping[str, Any], session: Mapping[str, Any]) -> dict[str, Any]:
    """Whitelist a private binding after registry identity checks; never infer activity."""
    admin = Path(str(record["session_path"])).parent.parent
    normalized = os.path.normcase(os.path.realpath(os.path.abspath(admin)))
    expected_id = "local-" + hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:24]
    row = {"workstream_id": session.get("workstream_id"), "status": "missing"}
    if session.get("worktree_id") != expected_id:
        return {**row, "status": "wrong-identity"}
    if (not record.get("worktree_exists") or session.get("head") != record.get("HEAD")
            or session.get("branch") != record.get("branch")
            or session.get("lifecycle_phase") in FINISHED_PHASES):
        return {**row, "status": "stale"}
    binding = session.get("platform_session")
    if binding is None:
        return row
    if (not isinstance(binding, Mapping) or set(binding) != {"adapter", "session_id"}
            or any(not isinstance(binding.get(k), str) or not binding[k].strip()
                   or len(binding[k]) > 256 or any(ord(c) < 32 for c in binding[k])
                   for k in ("adapter", "session_id"))):
        return {**row, "status": "ambiguous"}
    # This existing contract has no trusted title or navigation capability.
    return {**row, "status": "available", "adapter": binding["adapter"],
            "session_id": binding["session_id"], "navigation": "unsupported"}


def graph_session_associations(registry: Mapping[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Background-only read of registry-owned private files, never a caller locator."""
    common = Path(registry["common_dir"]).resolve()
    result: dict[str, list[dict[str, Any]]] = {}
    records = registry.get("records", [])
    if len(records) > WORKTREE_LIMIT:
        return result
    for record in records:
        if not record.get("session_path"):
            continue
        path = Path(record["session_path"])
        try:
            relative = path.relative_to(common)
            parts = relative.parts
            if not (parts == ("orrery", "worktree.json") or
                    len(parts) == 4 and parts[0] == "worktrees" and parts[2:] == ("orrery", "worktree.json")):
                continue
            # Reject parent junctions as well as leaf symlinks before bounded reads.
            if any(p.is_symlink() or getattr(p.lstat(), "st_file_attributes", 0)
                   & stat.FILE_ATTRIBUTE_REPARSE_POINT for p in [path, *path.parents]
                   if p != common and common in p.parents):
                continue
            session, _, _ = _bounded_session(path, common)
            if not session or not isinstance(session.get("workstream_id"), str) or not session["workstream_id"]:
                continue
            row = _graph_session_row(record, session)
            result.setdefault(session["workstream_id"], []).append(row)
        except (OSError, ValueError, TypeError):
            continue
    # A platform session attached to different workstreams is not a unique mapping.
    owners: dict[tuple[str, str], set[str]] = {}
    for identity, rows in result.items():
        for row in rows:
            if row["status"] == "available":
                owners.setdefault((row["adapter"], row["session_id"]), set()).add(identity)
    for rows in result.values():
        for row in rows:
            if row["status"] == "available" and len(owners[(row["adapter"], row["session_id"])]) > 1:
                row["status"] = "ambiguous"
    return result


def candidate_lifecycle_by_workstream(
    project_root: Path,
    *,
    registry_provider: Callable[[Path], Mapping[str, Any]] = discover_worktree_registry,
) -> dict[str, dict[str, Any]]:
    """Return bounded Git-private candidate axes keyed by registered Workstream ID."""
    root = Path(project_root).resolve()
    registry = registry_provider(root)
    common = Path(registry["common_dir"]).resolve()
    result: dict[str, dict[str, Any]] = {}
    for record in registry.get("records", []):
        session, _, _ = _bounded_session(record.get("session_path"), common)
        if session and session.get("workstream_id"):
            result[str(session["workstream_id"])] = _candidate_status(record, session)
    return result


def _maintenance_entries(snapshot: Mapping[str, Any] | None) -> tuple[dict[str, Mapping[str, Any]], str]:
    cache = snapshot.get("cache", {}) if isinstance(snapshot, Mapping) else {}
    summary = cache.get("summary", {}) if isinstance(cache, Mapping) else {}
    entries = summary.get("entries", []) if isinstance(summary, Mapping) else []
    by_path = {
        _normalized(item["registered_path"]): item
        for item in entries
        if isinstance(item, Mapping) and item.get("registered_path")
    }
    state = str(cache.get("summary_state") or cache.get("status") or "unknown")
    return by_path, state


def _task_identity(session: Mapping[str, Any] | None, record: Mapping[str, Any]) -> tuple[str, str, str]:
    branch = str(record.get("branch", "")).removeprefix("refs/heads/") or "detached-worktree"
    workstream = str(session.get("workstream_id")) if session and session.get("workstream_id") else branch
    code, separator, name = workstream.partition("-")
    display_name = name.replace("-", " ") if separator else workstream.replace("-", " ")
    return workstream, code, display_name


def _default_maintenance_loader(root: Path) -> Mapping[str, Any]:
    from project_orrery_core.maintenance import maintenance_status

    return maintenance_status(root)


def _shared_task_rows(local_rows: list[dict[str, Any]], context: Mapping[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Join by the Core identity key, retaining local detail IDs only when real."""
    from .workstream_relation_graph import _display_identity
    actual = {item["workstream_id"]: item for item in context.get("actual_tasks", []) if item.get("record_present")}
    auxiliary = {item["auxiliary_workstream_id"]: item["parent_workstream_id"]
                 for item in context.get("auxiliary_sessions", [])}
    locations: dict[str, list[dict[str, Any]]] = {}
    unmatched = []
    for row in local_rows:
        declaration = row.get("participation_declaration") or {}
        identifier = declaration.get("parent_workstream_id") or auxiliary.get(row["workstream_id"]) or row["workstream_id"]
        if not row.get("identity_registered") or identifier not in actual:
            unmatched.append(row)
            continue
        locations.setdefault(identifier, []).append(row)
    mapped = {identifier for plan in context.get("planning", {}).get("plans", [])
              for package in plan["packages"] for identifier in package["task_ids"]}
    rows = []
    for identifier, observation in actual.items():
        local = sorted(locations.get(identifier, []), key=lambda row: (
            row["workstream_id"] != identifier, not row["technical_detail_available"], row["task_id"],
        ))
        own = [row for row in local if row["workstream_id"] == identifier]
        base = dict(own[0]) if own else {
            "task_id": hashlib.sha256(("retained:" + identifier).encode()).hexdigest()[:20],
            "workstream_id": identifier, "task_code": "记录", "display_name": "保留的任务记录",
            "branch": "", "head": "", "primary_subsystem_id": "Unknown", "affected_subsystem_ids": [],
            "candidate_status_code": "retained-observation", "candidate_status_label": "保留记录 · 非实时执行",
            "candidate_state": "unknown", "validation_status": "unknown", "closure_state": "unknown",
            "session_status": "unavailable", "session_revision": 0, "captured_at": None,
            "is_primary": False, "worktree_presence": "missing", "workspace_state": "无可用本机环境",
            "cache_state": "unknown", "technical_detail_available": False,
        }
        # Author/source labels are observations, not task-renaming approvals.
        label = str(observation.get("label") or identifier)
        if label != identifier:
            base["display_name"] = label
        else:
            base["display_name"] = _display_identity(identifier)[1]
        axes = observation.get("graph_observation") or {}
        historical = observation.get("history_observation") or {}
        is_history = not own or axes.get("origin") == "workstream-history-index"
        base.update({
            "workstream_id": identifier,
            "phase": historical.get("observed_lifecycle_phase", "unknown") if axes.get("origin") == "workstream-history-index" else axes.get("lifecycle_phase", "unknown"),
            "runtime_condition": historical.get("runtime_condition", "unknown") if axes.get("origin") == "workstream-history-index" else axes.get("runtime_condition", "unknown"),
            "evidence_freshness": "current" if axes.get("evidence_freshness") == "current" and axes.get("scope_status") == "current" else "refresh-needed",
            "category": "history" if is_history else "primary" if base["is_primary"] else "current",
            "planning_mapped": identifier in mapped, "shared_observation": observation,
            "local_locations": [{key: row.get(key) for key in (
                "task_id", "workstream_id", "branch", "head", "phase", "runtime_condition",
                "worktree_presence", "technical_detail_available",
            )} for row in local],
            "multiple_location_observations": len(local) > 1,
            "identity_registered": True,
        })
        if observation.get("source_conflicts") or len({(r["phase"], r["runtime_condition"], r["head"]) for r in own}) > 1:
            base["evidence_freshness"] = "refresh-needed"
            base["candidate_status_label"] = "多处观察待核对"
        rows.append(base)
    rows.sort(key=lambda row: (not row["planning_mapped"], row["category"] == "history", row["workstream_id"]))
    return rows, unmatched


def build_active_task_projection(
    project_root: Path,
    *,
    registry_provider: Callable[[Path], Mapping[str, Any]] = discover_worktree_registry,
    maintenance_loader: Callable[[Path], Mapping[str, Any]] = _default_maintenance_loader,
    participation_loader: Callable[[Path], Mapping[str, Any]] | None = None,
    planning_loader: Callable[[Path], Mapping[str, Any]] | None = None,
    captured_at: str | None = None,
) -> dict[str, Any]:
    """Build the bounded startup/status projection used by Unified Personal Mode."""

    started = time.perf_counter()
    root = Path(project_root).resolve()
    shared_context = None
    shared_participation = None
    if planning_loader is not None or planning_input_paths():
        if planning_loader is None:
            from project_orrery_core.planning_context import collect_project_planning_context

            collected = collect_project_planning_context(root, include_sources=True)
            components = collected.pop("_sources")
            shared_participation = components["worktree_participation"]
            shared_context = collected
        else:
            shared_context = dict(planning_loader(root))
        if participation_loader is None and shared_participation is not None:
            participation_loader = lambda _root: shared_participation
    delivery = (shared_context or {}).get("graph_delivery")
    if delivery is not None and not isinstance(shared_context.get("actual_tasks"), list):
        return {
            "schema_version": 1, "contract_type": PROJECTION_CONTRACT,
            "status": "loading", "mode": "personal", "network_performed": False,
            "writes_performed": False, "captured_at": delivery.get("captured_at"),
            "revision": "pending", "counts": {}, "tasks": [], "planning_context": None,
            "graph_delivery": delivery, "retry_after_ms": 2000,
            "read_boundary": {"shared_planning_collection": False, "elapsed_ms": round((time.perf_counter() - started) * 1000, 3)},
        }
    registry = registry_provider(root)
    common = Path(registry["common_dir"]).resolve()
    try:
        maintenance = maintenance_loader(root)
        maintenance_error = None
    except Exception as error:  # cache failure remains Unknown; task identity survives
        maintenance = {}
        maintenance_error = type(error).__name__
    cache_by_path, cache_summary_state = _maintenance_entries(maintenance)
    participation_by_worktree: dict[str, Mapping[str, Any]] = {}
    if participation_loader is not None:
        try:
            participation_store = participation_loader(root)
            participation_by_worktree = {
                str(item["worktree_id"]): item
                for item in participation_store.get("current_events", [])
                if isinstance(item, Mapping) and item.get("worktree_id")
            }
        except (OSError, ValueError):
            participation_by_worktree = {}
    tasks: list[dict[str, Any]] = []
    session_reads = 0
    session_bytes = 0
    receipt_reads = 0
    receipt_bytes = 0
    broken_receipts = 0
    participation_inspections = 1 if participation_loader is not None else 0
    revision_parts: list[str] = []
    for index, record in enumerate(registry.get("records", [])):
        session, session_status, byte_count = _bounded_session(record.get("session_path"), common)
        session_reads += 1
        session_bytes += byte_count
        candidate = _candidate_status(record, session)
        receipt_reads += int(candidate["receipt_files_read"])
        receipt_bytes += int(candidate["receipt_bytes_read"])
        broken_receipts += int(candidate["broken_receipt_files"])
        workstream_id, task_code, display_name = _task_identity(session, record)
        branch = str(record.get("branch", "")).removeprefix("refs/heads/") or "detached"
        maintenance_entry = cache_by_path.get(_normalized(record.get("worktree", "")), {})
        phase = str(session.get("lifecycle_phase", "unknown")) if session else "unknown"
        runtime = str(session.get("runtime_condition", "unknown")) if session else "unknown"
        declared_freshness = str(session.get("evidence_freshness", "unknown")) if session else "unknown"
        session_matches_registry = bool(
            session
            and str(session.get("head")) == str(record.get("HEAD"))
            and str(session.get("branch", "")) == str(record.get("branch", ""))
        )
        cache_state = str(maintenance_entry.get("cache_state", cache_summary_state))
        evidence_freshness = (
            "current"
            if session_status == "available" and session_matches_registry and cache_state == "current"
            and declared_freshness == "current"
            else "refresh-needed"
        )
        category = "primary" if record.get("is_primary") else (
            "history" if phase in FINISHED_PHASES else "current"
        )
        tasks.append({
            "task_id": hashlib.sha256((str(record.get("worktree")) + "\0" + workstream_id).encode()).hexdigest()[:20],
            "workstream_id": workstream_id,
            "identity_registered": bool(session and session.get("workstream_id")),
            "task_code": task_code,
            "display_name": display_name,
            "branch": branch,
            "head": str(record.get("HEAD", "Unknown"))[:12],
            "phase": phase,
            "runtime_condition": runtime,
            "candidate_state": candidate["candidate_state"],
            "validation_status": candidate["validation_status"],
            "closure_state": candidate["closure_state"],
            "candidate_status_code": candidate["status_code"],
            "candidate_status_label": candidate["display_label"],
            "primary_subsystem_id": str(session.get("primary_subsystem_id", "Unknown")) if session else "Unknown",
            "affected_subsystem_ids": list(session.get("affected_subsystem_ids", [])) if session else [],
            "evidence_freshness": evidence_freshness,
            "session_status": session_status,
            "session_revision": int(session.get("lifecycle_revision", session.get("scope_revision", 0))) if session else 0,
            "captured_at": str(session.get("captured_at")) if session and session.get("captured_at") else None,
            "category": category,
            "is_primary": bool(record.get("is_primary")),
            "worktree_presence": "present" if record.get("worktree_exists") else "missing",
            "workspace_state": str(maintenance_entry.get("classification", "unknown")),
            "cache_state": cache_state,
            "cache_scanned_at": maintenance_entry.get("scanned_at"),
            "technical_detail_available": bool(record.get("worktree_exists") and session_status == "available"),
            "participation_declaration": (
                dict(participation_by_worktree[str(session.get("worktree_id"))])
                if session and str(session.get("worktree_id")) in participation_by_worktree
                else None
            ),
            "_registry_index": index,
        })
        revision_parts.append("|".join((branch, str(record.get("HEAD")), workstream_id, str(session and session.get("captured_at")), cache_state, str(candidate["status_code"]))))
    tasks.sort(key=lambda item: (
        {"current": 0, "history": 1, "primary": 2}.get(str(item["category"]), 3),
        item["runtime_condition"] != "active",
        item["workstream_id"],
    ))
    for item in tasks:
        item.pop("_registry_index", None)
    unmatched_workspaces: list[dict[str, Any]] = []
    if shared_context is not None:
        tasks, unmatched_workspaces = _shared_task_rows(tasks, shared_context)
        revision_parts.append(str(shared_context.get("source_version", "unknown")))
    stale_delivery = delivery is not None and delivery.get("cache_state") not in {"ready", "cached-current"}
    if stale_delivery:
        for item in tasks:
            item["evidence_freshness"] = "refresh-needed"
    current_count = sum(item["category"] == "current" for item in tasks)
    history_count = sum(item["category"] == "history" for item in tasks)
    return {
        "schema_version": 1,
        "contract_type": PROJECTION_CONTRACT,
        "status": "degraded" if stale_delivery or shared_context and shared_context.get("status") == "degraded" else "ready",
        "mode": "personal",
        "network_performed": False,
        "writes_performed": False,
        "captured_at": captured_at or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "revision": hashlib.sha256("\n".join(revision_parts).encode()).hexdigest(),
        "counts": {
            "registry_worktrees": len(registry.get("records", [])),
            "projected_workstreams": len(tasks),
            "participation_declarations": len(participation_by_worktree),
            "current": current_count,
            "history": history_count,
            "primary": sum(item["category"] == "primary" for item in tasks),
            "refresh_needed": sum(item["evidence_freshness"] != "current" for item in tasks),
            "planning_mapped": sum(bool(item.get("planning_mapped")) for item in tasks),
            "local_environment_tasks": sum(any(location.get("technical_detail_available") for location in item.get("local_locations", [])) for item in tasks),
            "unmatched_workspaces": len(unmatched_workspaces),
        },
        "tasks": tasks,
        "planning_context": shared_context,
        "graph_delivery": delivery,
        "retry_after_ms": 2000 if stale_delivery else None,
        "unmatched_workspaces": unmatched_workspaces,
        "display_filter": "Core record_present identities; unmatched workspaces listed separately" if shared_context else "local registry",
        "participation": {
            "status": "declared-unverified" if participation_by_worktree else "unavailable",
            "current_declaration_count": len(participation_by_worktree),
            "folding_performed": False,
            "detail_required_for_currentness": True,
        },
        "maintenance": dict(maintenance),
        "cache_summary_state": cache_summary_state,
        "maintenance_error": maintenance_error,
        "read_boundary": {
            "registry_calls": int(registry.get("registry_calls", 0)),
            "session_files_attempted": session_reads,
            "session_bytes_read": session_bytes,
            "candidate_receipt_files_read": receipt_reads,
            "candidate_receipt_bytes_read": receipt_bytes,
            "candidate_receipt_files_broken": broken_receipts,
            "maintenance_cache_snapshots": 0 if delivery is not None else 1,
            "worktree_source_files_read": 0,
            "scope_observations": 0,
            "diff_reads": 0,
            "participation_inspections": participation_inspections,
            "startup_full_scan": False,
            "shared_planning_collection": shared_context is not None and planning_loader is None,
            "published_graph_snapshot_reused": delivery is not None,
            "elapsed_ms": round((time.perf_counter() - started) * 1000, 3),
        },
    }


def collect_active_task_detail(
    project_root: Path,
    task_id: str,
    *,
    registry_provider: Callable[[Path], Mapping[str, Any]] = discover_worktree_registry,
    status_provider: Callable[[Path], Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Collect target-only Git evidence after an explicit technical-detail request."""

    root = Path(project_root).resolve()
    registry = registry_provider(root)
    common = Path(registry["common_dir"]).resolve()
    target: Mapping[str, Any] | None = None
    target_session: Mapping[str, Any] | None = None
    for record in registry.get("records", []):
        session, _, _ = _bounded_session(record.get("session_path"), common)
        workstream_id, _, _ = _task_identity(session, record)
        candidate_id = hashlib.sha256((str(record.get("worktree")) + "\0" + workstream_id).encode()).hexdigest()[:20]
        if candidate_id == task_id:
            target, target_session = record, session
            break
    if target is None:
        raise ValueError("task is not present in the current Git worktree registry")
    if not target.get("worktree_exists"):
        return {"status": "unavailable", "reason": "worktree-missing", "task_id": task_id}
    if status_provider is None:
        from project_orrery_core.collaboration import inspect_worktree_status

        status_provider = inspect_worktree_status
    status = status_provider(Path(str(target["worktree"])))
    identity = status.get("identity", {})
    return {
        "status": "available",
        "task_id": task_id,
        "workstream_id": (target_session or {}).get("workstream_id"),
        "branch": str(identity.get("branch", target.get("branch", "Unknown"))).removeprefix("refs/heads/"),
        "head": str(identity.get("head", target.get("HEAD", "Unknown")))[:12],
        "ahead": identity.get("ahead"),
        "behind": identity.get("behind"),
        "dirty": identity.get("dirty"),
        "dirty_entry_count": identity.get("dirty_entry_count"),
        "untracked_count": identity.get("untracked_count"),
        "session_state": (status.get("session") or {}).get("state", "unknown"),
        "path_exposed": False,
        "source_content_read": False,
        "target_only": True,
    }


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


PHASE_LABELS = {
    "implementing": "实现中", "validating": "验证中", "review-ready": "待审查",
    "integrated": "已集成", "closed": "已关闭", "superseded": "已被接续",
    "unknown": "阶段待确认",
}
RUNTIME_LABELS = {
    "active": "正在推进", "waiting-for-user": "等待确认", "paused": "已暂停",
    "blocked-by-conflict": "冲突阻塞", "failed": "执行失败", "offline": "离线",
    "unknown": "运行状态待刷新", "stale-unknown": "运行状态待刷新",
}


def _render_shared_fragment(projection: Mapping[str, Any]) -> str:
    context = projection["planning_context"]
    planning = context.get("planning", {})
    packages = [package for plan in planning.get("plans", []) for package in plan["packages"]]
    tasks = list(projection.get("tasks", []))
    mapped = [item for item in tasks if item.get("planning_mapped")]
    review_count = sum(item.get("evidence_freshness") != "current" for item in mapped) + int(context.get("coverage", {}).get("missing_mapped_task_count", 0))
    warning = (
        '<p class="at-notice">部分来源读取不完整，记录待核对；没有读到不代表任务不存在。</p>'
        if context.get("status") == "degraded" or planning.get("status") != "ready" else ""
    )
    package_names = "、".join(package["label"] for package in packages if package["task_ids"])
    delivery = projection.get("graph_delivery")
    if delivery:
        warning += '<p data-active-snapshot-note>%s · 更新于 %s UTC</p>' % (
            ("固定版本预览" if context.get("source_mode") == "fixed-authority" else "快照已载入") if delivery.get("cache_state") in {"ready", "cached-current"} else "上次快照，尚未核实更新",
            _esc(str(delivery.get("captured_at") or "未知")[:16].replace("T", " ")))
    summary = (
        '<section class="at-plan-summary" aria-label="本轮计划与实际任务" data-planning-source-version="%s">'
        '<h3>本轮计划与实际任务</h3><p>%d 个工作包 · 关联 %d 个实际任务 · 关联记录待核对 %d</p>'
        '<p>%s</p><a href="#workstream-relation-graph">查看完整计划与实际关系</a>%s</section>'
        % (_esc(context.get("source_version", "unknown")), len(packages), len(mapped), review_count,
           _esc("计划关联：" + package_names + "。映射不改名，也不证明工作包完成。" if package_names else "本轮未声明实际任务映射；不据此推断未开展准备。"), warning)
    )

    def row(item: Mapping[str, Any]) -> str:
        observation = item.get("shared_observation", {})
        historical = item.get("category") == "history"
        location_details = []
        for location in item.get("local_locations", []):
            if location.get("technical_detail_available"):
                location_details.append(
                    '<details class="at-detail" data-task-detail="%s"><summary>本机位置的 Git 证据</summary>'
                    '<div data-task-detail-body>展开后只读取该本机位置的 Git 证据。</div></details>'
                    % _esc(location["task_id"])
                )
        retained_note = "" if location_details else '<p>没有可用本机执行环境；仅展示已保存的记录。</p>'
        technical = {
            "workstream_id": item["workstream_id"], "source_observation": observation,
            "execution_locations": item.get("local_locations", []), "execution_capability": False,
        }
        return (
            '<article class="at-row" data-task-id="%s" data-task-category="%s">'
            '<div class="at-identity"><div><b>%s</b><small>%s</small></div></div>'
            '<div class="at-cell"><small>%s</small><b>%s</b><span>%s</span></div>'
            '<div class="at-cell"><small>记录来源</small><b>%s</b><span>%s</span></div>'
            '<div class="at-cell"><small>证据</small><b class="%s">%s</b></div>'
            '<details class="at-observations"><summary>身份、观察与执行位置</summary>%s<pre>%s</pre>%s</details></article>'
            % (_esc(item["task_id"]), _esc(item["category"]), _esc(item["display_name"]),
               "本轮已关联 · 不是新的任务身份" if item.get("planning_mapped") else "同源任务记录",
               "历史观察 · 非实时" if historical else "任务观察 · 非工作包状态",
               _esc(PHASE_LABELS.get(str(item.get("phase")), "阶段待核对")),
               _esc(RUNTIME_LABELS.get(str(item.get("runtime_condition")), "运行状态待核对")),
               "已有历史保存" if "v1-history" in observation.get("sources", []) else "新版身份记录" if observation.get("registered_v2") else "已有会话观察",
               "多处执行位置 · 保留独立观察" if item.get("multiple_location_observations") else "不自动升级为执行权或完成证明",
               "current" if item["evidence_freshness"] == "current" else "refresh",
               "当前观察" if item["evidence_freshness"] == "current" else "记录待核对",
               retained_note, _esc(json.dumps(technical, ensure_ascii=False, indent=2)), "".join(location_details))
        )

    focused = "".join(row(item) for item in mapped) or '<p class="at-empty">没有已声明映射且可读取的实际任务；不能推断执行状态。</p>'
    other = [item for item in tasks if not item.get("planning_mapped") and item.get("category") != "history"]
    retained = [item for item in tasks if not item.get("planning_mapped") and item.get("category") == "history"]
    sections = []
    for title, values in (("其他本机任务", other), ("历史与无环境任务记录", retained)):
        if values:
            sections.append('<details class="at-history"><summary>%s · %d</summary>%s</details>' % (title, len(values), "".join(row(item) for item in values)))
    workspaces = projection.get("unmatched_workspaces", [])
    if workspaces:
        sections.append('<details class="at-history"><summary>未匹配到正式任务身份的工作区 · %d</summary><p class="at-empty">这些位置未计入任务数量；工作区或分支名不是任务登记。</p><pre>%s</pre></details>' % (
            len(workspaces), _esc(json.dumps([{key: item.get(key) for key in ("task_id", "display_name", "identity_registered", "worktree_presence")} for item in workspaces], ensure_ascii=False, indent=2))))
    coverage = context.get("coverage", {})
    sources = '<details class="at-history"><summary>来源版本、覆盖范围与协议详情</summary><p class="at-empty">旧版历史已保存 %d 个任务；新版身份记录 %d 个。尚未接入新版不等于旧历史未保存。当前列表按身份去重为 %d 行；本机工作区另计。</p><pre>%s</pre></details>' % (
        coverage.get("v1_saved_history_count", 0), coverage.get("v2_registered_count", 0), len(tasks),
        _esc(json.dumps({"source_version": context.get("source_version"), "source_mode": context.get("source_mode"),
                         "planning_sources": planning.get("sources", []), "coverage": coverage,
                         "graph_delivery": delivery,
                         "source_statuses": context.get("source_statuses"), "diagnostics": context.get("diagnostics", []),
                         "planning_diagnostics": planning.get("diagnostics", []), "display_filter": projection.get("display_filter")}, ensure_ascii=False, indent=2)))
    return summary + focused + "".join(sections) + sources


def _render_task_records(projection: Mapping[str, Any]) -> str:
    if projection.get("status") == "loading":
        delivery = projection.get("graph_delivery") or {}
        return '<p class="at-empty">正在等待后台发布任务快照；尚不能判断任务为空。其他页面仍可使用。</p><details><summary>来源技术详情</summary><pre>%s</pre></details>' % _esc(json.dumps(delivery, ensure_ascii=False, indent=2))
    if isinstance(projection.get("planning_context"), Mapping):
        return _render_shared_fragment(projection)
    def task_row(item: Mapping[str, Any]) -> str:
        modules = [item.get("primary_subsystem_id", "Unknown"), *item.get("affected_subsystem_ids", [])]
        detail = (
            '<details class="at-detail" data-task-detail="%s"><summary>技术详情</summary>'
            '<div data-task-detail-body>展开后按需读取目标 Git 证据；不会读取源码正文。</div></details>'
            % _esc(item.get("task_id"))
            if item.get("technical_detail_available") else
            '<span class="at-detail-unavailable">技术详情暂不可用</span>'
        )
        return (
            '<article class="at-row" data-task-id="%s" data-task-category="%s" data-candidate-status="%s">'
            '<div class="at-identity"><span class="at-code">%s</span><div><b>%s</b><small>%s</small></div></div>'
            '<div class="at-cell"><small>阶段</small><b>%s</b><span>%s · %s</span></div>'
            '<div class="at-cell"><small>主要模块</small><b>%s</b><span>%s</span></div>'
            '<div class="at-cell"><small>证据</small><b class="%s">%s</b><span>%s</span></div>%s</article>'
            % (
                _esc(item.get("task_id")), _esc(item.get("category")), _esc(item.get("candidate_status_code")),
                _esc(item.get("task_code")), _esc(item.get("display_name")), _esc(item.get("branch")),
                _esc(PHASE_LABELS.get(str(item.get("phase")), item.get("phase"))),
                _esc(RUNTIME_LABELS.get(str(item.get("runtime_condition")), item.get("runtime_condition"))),
                _esc(item.get("candidate_status_label", "候选证据待确认")),
                _esc(item.get("primary_subsystem_id", "Unknown")),
                _esc(" + ".join(str(value) for value in modules[1:]) or "无关联模块"),
                "current" if item.get("evidence_freshness") == "current" else "refresh",
                "证据最新" if item.get("evidence_freshness") == "current" else "状态待刷新",
                _esc(item.get("workspace_state", "Unknown")), detail,
            )
        )

    current = [item for item in projection.get("tasks", []) if item.get("category") == "current"]
    history = [item for item in projection.get("tasks", []) if item.get("category") == "history"]
    primary = [item for item in projection.get("tasks", []) if item.get("category") == "primary"]
    current_html = "".join(task_row(item) for item in current) or '<p class="at-empty">当前没有已登记、未结束的本机任务；远端与未上报任务仍为 Unknown。</p>'
    history_html = "".join(task_row(item) for item in history + primary)
    history_panel = (
        '<details class="at-history"><summary>历史与受保护工作区 · %d</summary><div>%s</div></details>'
        % (len(history) + len(primary), history_html)
        if history_html else ""
    )
    return current_html + history_panel


def render_task_fragment(projection: Mapping[str, Any]) -> str:
    context = projection.get("planning_context") or {}
    delivery = projection.get("graph_delivery") or {}
    reliable = (
        context.get("source_mode") == "committed-integration-ref"
        and context.get("status") == "ready"
        and delivery.get("cache_state") in {"ready", "cached-current"}
    )
    pending = []
    for item in projection.get("tasks", []) if reliable else []:
        observation = item.get("shared_observation") or {}
        local_wait = any(location.get("workstream_id") == item.get("workstream_id")
                         and location.get("runtime_condition") == "waiting-for-user"
                         and location.get("phase") == item.get("phase")
                         and location.get("technical_detail_available")
                         for location in item.get("local_locations", []))
        if (item.get("category") in {"current", "primary"}
                and item.get("phase") in PHASE_LABELS
                and item.get("phase") not in FINISHED_PHASES
                and item.get("runtime_condition") == "waiting-for-user"
                and item.get("evidence_freshness") == "current"
                and not observation.get("source_conflicts")
                and local_wait):
            pending.append('<article class="at-action"><b>%s</b><p>当前任务记录明确等待你的确认；具体事项请查看任务记录。</p>'
                           '<details><summary>查看等待记录</summary><pre>%s</pre></details></article>' % (
                               _esc(item.get("display_name") or item.get("workstream_id")),
                               _esc(json.dumps({key: item.get(key) for key in
                                               ("workstream_id", "runtime_condition", "evidence_freshness", "shared_observation", "local_locations")}, ensure_ascii=False, indent=2))))
    needs = "".join(pending) or '<p>当前未提供可确认的待处理事项；不代表所有工作已完成。状态待核对与计划待验收保留在下方记录。</p>'
    return (render_source_notice(context, delivery or None)
            + '<section class="at-home"><h3>工作入口</h3><nav aria-label="本机工作入口">'
            '<a href="#workstream-relation-graph">任务与关系图 →</a>'
            '<a href="#workspace-maintenance">本机工作区 →</a></nav>'
            '<h3>需要你处理</h3>' + needs + '</section>'
            '<details class="at-history" data-personal-records><summary>任务与技术记录（按需展开）</summary>'
            + _render_task_records(projection)
            + '<details class="at-history"><summary>统计口径与数量</summary><pre>'
            + _esc(json.dumps(projection.get("counts", {}), ensure_ascii=False, indent=2))
            + '</pre></details></details>')


def render_active_task_panel(projection: Mapping[str, Any], *, dynamic: bool) -> str:
    refresh = (
        '<button class="at-refresh" type="button" data-active-task-refresh>刷新任务状态</button>'
        if dynamic else '<span class="at-static">静态快照</span>'
    )
    return (
        '<article class="page wide" id="personal-observatory" data-kind="active-task-projection" '
        'data-title="个人工作台" data-status="ready" data-read-only="true">'
        '<section class="at-shell" data-active-task-projection data-endpoint="/api/v1/personal/tasks">'
        '<header class="at-head"><div><span class="at-kicker">PERSONAL / LOCAL EVIDENCE</span>'
        '<h2>%s</h2><p>%s</p></div>%s</header>'
        '<div class="at-list" data-active-task-list>%s</div>'
        '<footer><span data-active-task-status aria-live="polite">采集于 %s</span>'
        '<span>Personal zero-network · 主工作区受保护 · Unknown 不推断</span></footer></section></article>'
        % (
            "个人工作台",
            "从本机工作入口继续；这里只列可靠记录明确要求你处理的事项。",
            refresh,
            render_task_fragment(projection), _esc(projection.get("captured_at", "Unknown")),
        )
    )


ACTIVE_TASK_CSS = r"""
.at-home{padding:16px 24px 24px}.at-home h3{font-size:17px;margin:12px 0}.at-home nav{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:30px}.at-home a{display:block;padding:14px 18px;border:1px solid var(--line);border-radius:8px;color:var(--acc);text-decoration:none}.at-home a:hover,.at-home a:focus-visible{border-color:var(--acc)}.at-home p{font-size:14px;line-height:1.8;color:var(--mut);max-width:760px}.at-action{padding:14px 0;border-bottom:1px solid var(--line)}.at-action summary{cursor:pointer;font-size:13px}.at-action pre{font-size:12px;white-space:pre-wrap;overflow-wrap:anywhere}.at-list>.uo-source-notice{margin:16px 24px 0}
.at-plan-summary{padding:18px 24px;border-bottom:1px solid var(--line)}.at-plan-summary h3{margin:0 0 8px;font-size:19px}.at-plan-summary p{color:var(--mut);font-size:12px;line-height:1.7}.at-plan-summary a{color:var(--acc)}.at-notice{color:var(--warn)!important}.at-observations{grid-column:1/-1;font-size:11px;color:var(--mut)}.at-observations>summary{cursor:pointer}.at-observations pre,.at-history pre{white-space:pre-wrap;overflow-wrap:anywhere;padding:12px 24px;font-size:11px}.at-observations p{line-height:1.7}
.at-shell{background:var(--bg2);border:1px solid var(--line);border-radius:13px;overflow:hidden;box-shadow:0 18px 45px rgba(0,0,0,.13)}
.at-head{display:flex;justify-content:space-between;align-items:flex-start;gap:18px;padding:22px 24px;border-bottom:1px solid var(--line)}.at-head h2{margin:4px 0 5px;font-size:24px}.at-head p{margin:0;color:var(--mut);font-size:12px;max-width:720px}.at-kicker{color:var(--acc);font:700 10px/1.3 "Cascadia Code",Consolas,monospace;letter-spacing:.13em}.at-refresh{border:1px solid var(--line);border-radius:8px;background:var(--bg3);color:var(--fg);padding:9px 12px;font:700 11px/1.2 inherit;cursor:pointer}.at-refresh:hover,.at-refresh:focus-visible{border-color:var(--acc);color:var(--acc);outline:none}.at-refresh[disabled]{opacity:.55;cursor:wait}.at-static{color:var(--mut);font-size:11px}
.at-stats{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:1px solid var(--line)}.at-stats>div{padding:13px 18px;border-right:1px solid var(--line)}.at-stats>div:last-child{border-right:0}.at-stats b{display:block;font:700 20px/1.2 "Cascadia Code",Consolas,monospace}.at-stats span{color:var(--mut);font-size:10px}.at-list-head,.at-row{display:grid;grid-template-columns:minmax(230px,1.45fr) minmax(145px,.8fr) minmax(175px,1fr) minmax(135px,.72fr);gap:14px;align-items:center}.at-list-head{padding:9px 24px;color:var(--mut);font:700 9px/1.2 "Cascadia Code",Consolas,monospace;letter-spacing:.09em;text-transform:uppercase;border-bottom:1px solid var(--line)}.at-row{padding:14px 24px;border-bottom:1px solid var(--line);position:relative}.at-row:last-child{border-bottom:0}.at-identity{display:flex;gap:11px;align-items:center;min-width:0}.at-code{display:grid;place-items:center;min-width:47px;height:29px;border:1px solid var(--line);border-radius:5px;color:var(--acc);font:700 10px/1 "Cascadia Code",Consolas,monospace}.at-identity div,.at-cell{min-width:0}.at-identity b,.at-cell b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:12px}.at-identity small,.at-cell small,.at-cell span{display:block;color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:9.5px}.at-cell b.refresh{color:var(--warn)}.at-cell b.current{color:var(--accepted)}.at-detail{grid-column:1/-1;margin:0}.at-detail summary{cursor:pointer;color:var(--mut);font-size:10px;width:max-content}.at-detail>div{margin-top:9px;padding:10px 12px;border:1px solid var(--line);border-radius:7px;background:var(--bg);color:var(--mut);font:11px/1.6 "Cascadia Code",Consolas,monospace}.at-detail-unavailable{grid-column:1/-1;color:var(--mut);font-size:10px}.at-history{border-top:1px solid var(--line)}.at-history>summary{padding:12px 24px;cursor:pointer;color:var(--mut);font-size:11px}.at-empty{margin:0;padding:26px 24px;color:var(--mut);font-size:12px}.at-shell footer{display:flex;justify-content:space-between;gap:12px;padding:11px 24px;color:var(--mut);font-size:9.5px;border-top:1px solid var(--line)}
@media(max-width:980px){.at-list-head{display:none}.at-row{grid-template-columns:1.2fr 1fr}.at-stats{grid-template-columns:1fr 1fr}.at-stats>div:nth-child(2){border-right:0}.at-stats>div:nth-child(-n+2){border-bottom:1px solid var(--line)}}
@media(max-width:560px){.at-head{padding:18px;flex-direction:column}.at-refresh{width:100%}.at-row{grid-template-columns:1fr;padding:14px 18px;gap:10px}.at-stats>div{padding:11px 14px}.at-shell footer{padding:10px 18px;flex-direction:column}.at-identity b,.at-cell b{white-space:normal}.at-cell span{white-space:normal}}
@media(prefers-reduced-motion:reduce){.at-shell *{scroll-behavior:auto!important;transition:none!important}}
"""


ACTIVE_TASK_JS = r"""
(function(){
 const shell=document.querySelector('[data-active-task-projection]');if(!shell)return;
 const list=shell.querySelector('[data-active-task-list]'),status=shell.querySelector('[data-active-task-status]'),button=shell.querySelector('[data-active-task-refresh]');
 let evidenceKey='initial';
 async function loadDetail(details){
  if(details.dataset.loading==='true'||details.dataset.loaded==='true'&&details.dataset.evidenceKey===evidenceKey)return;
  const requestedKey=evidenceKey,body=details.querySelector('[data-task-detail-body]');details.dataset.loading='true';body.textContent='正在读取目标 Git 证据…';
  try{
   const response=await fetch('/api/v1/personal/tasks/'+encodeURIComponent(details.dataset.taskDetail),{signal:AbortSignal.timeout(10000)});if(!response.ok)throw new Error('request failed');const value=await response.json();
   if(!details.isConnected||requestedKey!==evidenceKey)return;
   body.textContent=value.status==='available'?('HEAD '+value.head+' · +'+value.ahead+' / −'+value.behind+' · '+(value.dirty?'有未提交改动':'工作区干净')+' · session '+value.session_state):'技术证据暂不可用：'+value.reason;
   details.dataset.loaded='true';details.dataset.evidenceKey=requestedKey;
  }catch(error){if(details.isConnected&&requestedKey===evidenceKey)body.textContent='技术证据读取失败；状态保持 Unknown。'}finally{delete details.dataset.loading}
 }
 function bindDetails(){list.querySelectorAll('[data-task-detail]').forEach(item=>item.addEventListener('toggle',()=>{if(item.dataset.restoredOpen){delete item.dataset.restoredOpen;return}if(item.open)loadDetail(item)},{once:false}))}
 let retry=0,timer=null,appliedKey='',nextAttempt=0,failures=0;const delays=[2000,4000,8000,16000,30000,30000,30000,30000];
 const visible=()=>!document.hidden&&!!shell.closest('article.page.on');
 function detailKey(node){return (node.closest('[data-task-id]')?.dataset.taskId||'group')+'|'+(node.dataset.taskDetail||node.querySelector('summary')?.textContent.split(' · ')[0]||'')}
 function replaceFragment(fragment,nextEvidenceKey){
  const saved=new Map([...list.querySelectorAll('details')].map(node=>[detailKey(node),{open:node.open,loaded:node.dataset.loaded,key:node.dataset.evidenceKey,body:node.querySelector('[data-task-detail-body]')?.textContent}]));
  evidenceKey=nextEvidenceKey;
  list.innerHTML=fragment;
  for(const node of list.querySelectorAll('details')){
   const prior=saved.get(detailKey(node));if(!prior)continue;const body=node.querySelector('[data-task-detail-body]');
   if(body&&prior.loaded==='true'&&prior.key===evidenceKey){node.dataset.loaded='true';node.dataset.evidenceKey=evidenceKey;body.textContent=prior.body}
   else if(body){
    node.dataset.loaded='false';body.textContent='旧 Git 详情已失效或尚未核对；请按需重新读取该位置。';
    const refresh=document.createElement('button');refresh.type='button';refresh.dataset.taskDetailRefresh='';refresh.textContent='重新核对该位置';refresh.addEventListener('click',()=>loadDetail(node));body.append(' ',refresh);
   }
   if(body&&prior.open)node.dataset.restoredOpen='true';node.open=prior.open;
  }
 }
 function unverified(){appliedKey='';status.textContent='暂未核对更新；保留上次快照。';const note=list.querySelector('[data-active-snapshot-note]');if(note)note.textContent='上次快照，当前更新尚未核实。'}
 window.addEventListener('orrery-graph-health',event=>{if(!visible())return;const info=event.detail;if(!info.ok){unverified();return}if(info.key!==appliedKey&&!button.disabled&&Date.now()>=nextAttempt){button.dataset.healthKey=info.key;button.click()}});
 if(button)button.addEventListener('click',async(event)=>{
  if(!visible()||button.disabled)return;
  if(event.isTrusted)retry=0;clearTimeout(timer);const requestedKey=button.dataset.healthKey||'';button.disabled=true;status.textContent='正在核对任务快照…';
  try{
   const response=await fetch(shell.dataset.endpoint,{headers:{'Accept':'application/json'},signal:AbortSignal.timeout(10000)});if(!response.ok)throw new Error('request failed');
   const value=await response.json(),projection=value.projection,delivery=projection.graph_delivery;
   if(!visible())return;
   const nextEvidenceKey=JSON.stringify([projection.planning_context?.source_version,delivery?.generation,delivery?.source_fingerprint,delivery?.cache_state,projection.revision]);
   replaceFragment(value.fragment,nextEvidenceKey);appliedKey=requestedKey;nextAttempt=0;failures=0;
   shell.querySelectorAll('[data-active-count]').forEach(node=>{node.textContent=String(projection.counts[node.dataset.activeCount]??'—')});
   shell.dataset.snapshotGeneration=delivery?.generation??'';
   const sourceLabel=projection.planning_context?.source_mode==='fixed-authority'?'固定版本预览':projection.planning_context?.source_mode==='committed-integration-ref'?'最新已发布来源':'来源待核对';
   status.textContent=projection.status==='loading'?'后台快照尚未就绪；尚不能判断为空。':delivery?((['ready','cached-current'].includes(delivery.cache_state)?sourceLabel:sourceLabel+' · 上次快照，尚未核实更新')+' · '+String(delivery.captured_at||'').slice(11,16)+' UTC'):(projection.status==='degraded'?'部分来源待核对':'已刷新');
   bindDetails();
   if(!window.__orrerySharedGraphHealth&&projection.retry_after_ms&&retry<delays.length){timer=setTimeout(()=>button.click(),Math.max(projection.retry_after_ms,delays[retry++]));}
  }catch(error){nextAttempt=Date.now()+Math.min(120000,20000*2**Math.min(++failures,3));unverified();}finally{button.disabled=false}
 });
 document.addEventListener('visibilitychange',()=>{if(document.hidden)clearTimeout(timer)});
 window.addEventListener('pagehide',()=>clearTimeout(timer),{once:true});
 bindDetails();
})();
"""


__all__ = [
    "ACTIVE_TASK_CSS", "ACTIVE_TASK_JS", "PROJECTION_CONTRACT",
    "build_active_task_projection", "candidate_lifecycle_by_workstream", "collect_active_task_detail",
    "discover_worktree_registry", "render_active_task_panel", "render_task_fragment",
]
