"""Bounded resumption of a retained identity, never restoration of old authority.

Environment restoration belongs to an explicitly supplied host adapter. The
default CLI has no such capability. An adapter must journal attempts before
acting and make restore_once idempotent; unknown outcomes are inspected, never
automatically retried or rolled back here. No daemon is introduced. Queries and
native admission reuse existing Core readers, some of which invoke Git.
"""
from __future__ import annotations

import hashlib
import datetime as dt
import json
import os
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Protocol

from . import collaboration, workstream_history as history


class ResumptionHost(Protocol):
    """Trusted embedding boundary, not a capability supplied in request JSON."""

    supports_restore: bool

    def inspect_restore(self, operation_id: str) -> Mapping[str, Any] | None: ...

    def restore_once(self, request: Mapping[str, Any]) -> Mapping[str, Any]: ...


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode("utf-8")).hexdigest()


def _token(value: str, name: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:@-]{0,127}", value):
        raise ValueError(f"invalid {name}")
    return value


def inspect_resumption(project_root: Path, workstream_id: str) -> dict[str, Any]:
    """Read retained references without requiring the removed directory."""
    _token(workstream_id, "workstream_id")
    catalog = history.inspect_workstream_catalog(project_root)
    matches = [item for item in catalog["items"] if item["workstream_id"] == workstream_id]
    records = [item for item in history.inspect_preservations(project_root)["records"]
               if item["workstream_id"] == workstream_id]
    identity = matches[0] if len(matches) == 1 else None
    refs = {ref for record in records for ref in record["snapshot"]["validation_refs"]}
    if identity and identity.get("v1"):
        refs.update(identity["v1"]["references"]["validation_refs"])
    events = (identity.get("v2") or {}).get("events", []) if identity else []
    deliveries = [event for event in events if event["event_type"] == "delivery-referenced"]
    refs.update(event["payload"]["reference"] for event in deliveries)
    return {
        "workstream_id": workstream_id,
        "status": "degraded" if catalog["status"] == "degraded" else
                  "retained" if identity or records else "unavailable",
        "identity": identity, "preservations": records,
        "delivery_events": deliveries, "result_refs": sorted(refs),
        "source_fingerprint": _digest({"identity": identity, "preservations": records}),
        "read_only": True, "writes_performed": False, "execution_capability": False,
        "old_authority_restored": False,
    }


def plan_resumption(project_root: Path, *, workstream_id: str, preservation_ref: str,
                    operation_id: str, target: Path, authority_sha: str,
                    governing_docs: Sequence[str], expected_writes: Sequence[str],
                    adapter_manifest: Path, platform_session_id: str,
                    recovery_baseline: str | None = None, branch: str | None = None) -> dict[str, Any]:
    """Produce an exact preview; even a valid preview does not grant execution."""
    _token(operation_id, "operation_id")
    _token(platform_session_id, "platform_session_id")
    if not isinstance(authority_sha, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", authority_sha):
        raise ValueError("authority_sha must be an exact commit")
    if (isinstance(governing_docs, (str, bytes)) or isinstance(expected_writes, (str, bytes)) or
            not governing_docs or not expected_writes or len(governing_docs) > 16 or len(expected_writes) > 64):
        raise ValueError("fresh authority paths and bounded expected writes are required")
    paths = [*governing_docs, *expected_writes]
    if any(not isinstance(p, str) or not p or len(p) > 512 or "\\" in p or
           p.startswith("/") or ":" in p or any(x in p for x in "*?[]\x00\r\n") or
           any(x in {"", ".", ".."} for x in p.split("/"))
           for p in paths):
        raise ValueError("scope paths must be exact repository-relative paths")
    root = Path(project_root).resolve()
    destination = Path(target).resolve()
    if destination == root or root in destination.parents or destination in root.parents:
        raise ValueError("restore target must be a separate execution directory")
    if os.path.lexists(destination) or not destination.parent.is_dir():
        raise ValueError("restore requires a nonexistent target with an existing parent")
    if not isinstance(recovery_baseline, str) or not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", recovery_baseline):
        raise ValueError("an explicit exact recovery baseline is required")
    if not isinstance(branch, str) or not branch.startswith("codex/"):
        raise ValueError("an explicit new codex branch is required")
    observation = inspect_resumption(root, workstream_id)
    records = [r for r in observation["preservations"] if r["event_sha256"] == preservation_ref]
    if observation["status"] != "retained" or len(records) != 1:
        raise ValueError("an exact committed preservation is required")
    capabilities = collaboration.load_adapter_capabilities(adapter_manifest)
    if not capabilities["attach"]:
        raise ValueError("adapter does not support the required fresh session attach")
    # Read the explicitly named authority, never infer it from old grants/Scope.
    for path in governing_docs:
        if not path.startswith("docs/"):
            raise ValueError("governing documents must be explicit docs paths")
        collaboration._run_git(root, "cat-file", "-e", f"{authority_sha}:{path}")
    record = records[0]
    identity = observation["identity"] or {}
    chain = identity.get("v2") or {}
    if not chain.get("registered_v2") or chain.get("status") != "ready" or identity.get("source_conflicts"):
        raise ValueError("supported resumption requires a current retained v2 registration")
    events = chain["events"]
    prior = {}
    for event in events:
        if event["event_type"] == "binding-observed":
            binding = event["payload"]
            prior[tuple(binding[k] for k in ("adapter", "host_id", "session_id", "worktree_id"))] = binding
    if len(prior) > 32:
        raise ValueError("retained binding coverage exceeds bounded limit")
    _check_recovery_baseline(root, recovery_baseline, authority_sha, record["binding"]["head_oid"])
    collaboration._validate_new_branch(root, branch)
    plan = {
        "schema_version": 1, "contract_type": "workstream-resumption-preview",
        "operation_id": operation_id, "workstream_id": workstream_id,
        "preservation_ref": preservation_ref, "source_fingerprint": observation["source_fingerprint"],
        "source_head": record["binding"]["head_oid"], "authority_sha": authority_sha,
        "recovery_baseline": recovery_baseline, "branch": branch,
        "identity_prefix_count": len(events), "identity_prefix_sha256": _digest(events),
        "v1_sha256": _digest(identity.get("v1")),
        "preservations_sha256": _digest(observation["preservations"]),
        "prior_bindings": list(prior.values()),
        "governing_docs": list(governing_docs), "expected_writes": list(expected_writes),
        "primary_subsystem_id": record["snapshot"]["primary_subsystem_id"],
        "target": str(destination), "adapter_manifest": str(Path(adapter_manifest).resolve()),
        "adapter_manifest_sha256": hashlib.sha256(Path(adapter_manifest).read_bytes()).hexdigest(),
        "platform_session_id": platform_session_id,
        "adapter_id": capabilities["adapter_id"], "result_refs": observation["result_refs"],
        "read_only": True, "execution_capability": False, "old_authority_restored": False,
        "host_restore_support": "not-provided",
    }
    plan["preview_sha256"] = _digest(plan)
    return plan


def _check_recovery_baseline(root: Path, baseline: str, authority: str, retained_head: str) -> None:
    config = collaboration.load_collaboration_config(root)
    actual = str(collaboration._run_git(root, "rev-parse", "--verify", config.integration_ref + "^{commit}")).strip()
    if actual != baseline:
        raise ValueError("recovery baseline must match the current configured integration commit")
    for required in (authority, retained_head):
        if not collaboration._git_succeeds(root, "merge-base", "--is-ancestor", required, baseline):
            raise ValueError("recovery baseline must contain both current authority and retained delivery")


def create_resumption_environment(project_root: Path, request: Mapping[str, Any], *,
                                  confirmed_preview_sha256: str) -> dict[str, Any]:
    """Trusted host's native create step, called only after its durable intent.

    This is not a CLI capability or a host journal. The embedding host owns
    serialization per retained identity and durable outcome/unknown handling.
    Never call this again to recover an uncertain create. Existing destinations
    are refused, including closed sessions; no reset or cleanup is performed.
    """
    preview = dict(request)
    checksum = preview.pop("preview_sha256", None)
    if checksum != confirmed_preview_sha256 or checksum != _digest(preview):
        raise ValueError("preview confirmation mismatch")
    root = Path(project_root).resolve()
    # Rebuild all constraints from original readers, not caller-supplied fields.
    fresh = plan_resumption(root, workstream_id=preview["workstream_id"],
        preservation_ref=preview["preservation_ref"], operation_id=preview["operation_id"],
        target=Path(preview["target"]), authority_sha=preview["authority_sha"],
        governing_docs=preview["governing_docs"], expected_writes=preview["expected_writes"],
        adapter_manifest=Path(preview["adapter_manifest"]), platform_session_id=preview["platform_session_id"],
        recovery_baseline=preview["recovery_baseline"], branch=preview["branch"])
    if fresh["preview_sha256"] != checksum:
        raise ValueError("resumption inputs changed before environment creation")
    records = collaboration._worktree_records(root)
    if len(records) > 32:
        raise ValueError("live binding inventory exceeds bounded resumption coverage")
    for item in records:
        status = collaboration.inspect_worktree_status(Path(item["worktree"]), worktree_records=records)
        session = status["session"].get("record")
        if (status["session"]["state"] not in {"absent", "current"} or
                not status["identity"]["is_primary"] and status["session"]["state"] != "current"):
            raise ValueError("live binding inventory contains an unknown or stale session")
        if isinstance(session, Mapping) and session.get("workstream_id") == preview["workstream_id"]:
            if session.get("lifecycle_phase") not in {"closed", "integrated"}:
                raise ValueError("same identity already has an unfinished execution binding")
    _check_recovery_baseline(root, preview["recovery_baseline"], preview["authority_sha"], preview["source_head"])
    created = collaboration.create_worktree(root, workstream_id=preview["workstream_id"],
        branch=preview["branch"], path=Path(preview["target"]),
        primary_subsystem_id=preview["primary_subsystem_id"],
        expected_writes=preview["expected_writes"], governing_docs=preview["governing_docs"])
    if created["source"]["task_start_oid"] != preview["recovery_baseline"]:
        raise ValueError("integration changed during native environment creation; inspect retained outcome")
    from .worktree_participation import declare_worktree_participation
    participation = declare_worktree_participation(Path(preview["target"]), participant_kind="workstream",
        workstream_id=preview["workstream_id"], workstream_role="primary", expected_revision=0)
    return {"operation_id": preview["operation_id"], "preview_sha256": checksum,
            "status": "restored", "target": preview["target"], "writes_performed": True,
            "worktree_id": created["status"]["identity"]["worktree_id"],
            "participation_revision": participation["event"]["revision"],
            "mechanism": "controlled-host-calls-core-create-worktree", "execution_capability": False,
            "native_codex_restore_supported": False}


def _binding_requests(preview: Mapping[str, Any], worktree_id: str, host_id: str) -> dict[str, dict]:
    prefix = "resume-" + _digest(preview)[:32]
    result = {prefix + "-release-" + str(i): {**binding, "binding_state": "released"}
              for i, binding in enumerate(preview["prior_bindings"]) if binding["binding_state"] == "active"}
    result[prefix + "-active"] = {"adapter": preview["adapter_id"], "host_id": host_id,
        "session_id": preview["platform_session_id"], "worktree_id": worktree_id, "binding_state": "active"}
    return result


def _own_binding_extension(current: Mapping[str, Any], preview: Mapping[str, Any]) -> bool:
    """Only this exact attempt's binding suffix may differ on an explicit replay."""
    required = {"identity_prefix_count", "identity_prefix_sha256", "v1_sha256", "preservations_sha256", "prior_bindings"}
    if not required <= set(preview):
        return False
    identity = current.get("identity") or {}
    chain = identity.get("v2") or {}
    events = chain.get("events", [])
    count = preview["identity_prefix_count"]
    if (type(count) is not int or count < 1 or count > len(events) or chain.get("status") != "ready" or
            identity.get("source_conflicts") or _digest(events[:count]) != preview["identity_prefix_sha256"] or
            _digest(identity.get("v1")) != preview["v1_sha256"] or
            _digest(current.get("preservations")) != preview["preservations_sha256"]):
        return False
    prefix = "resume-" + _digest(preview)[:32]
    suffix = events[count:]
    if len(suffix) > len(preview["prior_bindings"]) + 1:
        return False
    for event in suffix:
        payload = event.get("payload", {})
        expected = _binding_requests(preview, payload.get("worktree_id"), payload.get("host_id"))
        if (event.get("event_type") != "binding-observed" or
                event.get("idempotency_key") not in expected or
                payload != expected[event["idempotency_key"]] or
                not event["idempotency_key"].startswith(prefix)):
            return False
    return True


def _record_resumption_bindings(root: Path, preview: Mapping[str, Any], session: Mapping[str, Any]) -> None:
    requests = _binding_requests(preview, session["worktree_id"], session["host_id"])
    for key, payload in requests.items():
        current = history.inspect_workstream_identity(root, preview["workstream_id"])
        if current["status"] != "ready":
            raise ValueError("retained identity is no longer current")
        events = current["events"]
        count = preview["identity_prefix_count"]
        if (_digest(events[:count]) != preview["identity_prefix_sha256"] or
                any(event["event_type"] != "binding-observed" or
                    event["idempotency_key"] not in requests or
                    event["payload"] != requests[event["idempotency_key"]] for event in events[count:])):
            raise ValueError("retained identity changed during resumption")
        existing = [event for event in current["events"] if event["idempotency_key"] == key]
        if existing:
            if len(existing) != 1 or existing[0]["payload"] != payload:
                raise ValueError("resumption binding idempotency conflict")
            continue
        history.append_workstream_identity_event(root, workstream_id=preview["workstream_id"],
            expected_revision=current["revision"], expected_previous_event_sha256=current["last_event_sha256"],
            idempotency_key=key, occurred_at=dt.datetime.now(dt.timezone.utc).isoformat(),
            event_type="binding-observed", source_class="tool-derived",
            evidence_refs=["resumption:" + _digest(preview), "preservation:" + preview["preservation_ref"]],
            payload=payload)


def execute_resumption(project_root: Path, plan: Mapping[str, Any], *,
                       confirmed_preview_sha256: str, host: ResumptionHost | None = None) -> dict[str, Any]:
    """Restore through the host, then require independent fresh native admission.

This entry deliberately does not initialize/reset a session or its lifecycle.
A supported host creates a new environment through the native create helper
inside its serialized, durable restore_once workflow, never reopens an old one.
We inspect that result and only attach through the existing native entry. Thus
closed/stale/absent sessions remain blocked, rather than being silently revived.
"""
    preview = dict(plan)
    fingerprint = preview.pop("preview_sha256", None)
    if fingerprint != confirmed_preview_sha256 or _digest(preview) != fingerprint:
        raise ValueError("preview confirmation mismatch")
    required = {"operation_id", "workstream_id", "preservation_ref", "source_fingerprint", "source_head",
                "target", "authority_sha", "governing_docs", "expected_writes", "adapter_manifest",
                "adapter_manifest_sha256", "platform_session_id", "adapter_id"}
    if not required <= set(preview):
        raise ValueError("incomplete preview")
    result = {"workstream_id": preview["workstream_id"], "operation_id": preview["operation_id"],
              "status": "unsupported", "reason": "host-restore-unavailable", "writes_performed": False,
              "execution_capability": False, "old_authority_restored": False,
              "native_codex_restore_supported": False,
              "capability_scope": "existing-core-local-session-route",
              "result_refs": preview.get("result_refs", []), "retry_automatically": False}
    if host is None or host.supports_restore is not True:
        return result
    current = inspect_resumption(project_root, preview["workstream_id"])
    if (current["status"] != "retained" or current["source_fingerprint"] != preview["source_fingerprint"] and
            not _own_binding_extension(current, preview)):
        return {**result, "status": "blocked", "reason": "retained-source-changed"}
    manifest = Path(preview["adapter_manifest"])
    if hashlib.sha256(manifest.read_bytes()).hexdigest() != preview["adapter_manifest_sha256"]:
        return {**result, "status": "blocked", "reason": "adapter-capabilities-changed"}
    # The host owns durable intent/outcome and exact-operation replay. No blind
    # retry following an exception, including after a partially restored tree.
    try:
        receipt = host.inspect_restore(preview["operation_id"])
        if receipt is None:
            receipt = host.restore_once({**preview, "preview_sha256": fingerprint})
        if not isinstance(receipt, Mapping):
            raise ValueError("invalid host receipt")
        if (receipt.get("operation_id") != preview["operation_id"] or
                receipt.get("preview_sha256") != fingerprint):
            raise ValueError("host receipt does not bind the confirmed preview")
        if receipt.get("status") != "restored":
            return {**result, "status": "unknown", "reason": "host-restore-not-confirmed",
                    "writes_performed": None}
        if not isinstance(receipt.get("evidence_ref"), str) or not receipt["evidence_ref"]:
            raise ValueError("host restore evidence reference required")
        target = Path(preview["target"])
        if Path(str(receipt.get("target", ""))).resolve() != target.resolve():
            raise ValueError("host restored a different target")
        source_common = history.history_storage_root(project_root).resolve()
        if history.history_storage_root(target).resolve() != source_common:
            raise ValueError("restored target belongs to another repository")
        status = collaboration.inspect_worktree_status(target)
        session = status["session"].get("record")
        if (status["identity"]["is_primary"] or status["identity"]["dirty"] or
                status["session"]["state"] != "current" or not isinstance(session, Mapping) or
                session["workstream_id"] != preview["workstream_id"] or
                session["lifecycle_phase"] in {"integrated", "closed"} or
                set(session["expected_writes"]) != set(preview["expected_writes"]) or
                set(session["governing_docs"]) != set(preview["governing_docs"])):
            return {**result, "status": "blocked", "reason": "fresh-authorized-session-required",
                    "host_evidence_ref": receipt["evidence_ref"], "writes_performed": True}
        if (receipt.get("worktree_id") != status["identity"].get("worktree_id") or
                not receipt.get("worktree_id") or
                status["identity"].get("branch") != "refs/heads/" + preview["branch"]):
            raise ValueError("host receipt no longer identifies the exact created environment")
        chain = (current["identity"].get("v2") or {})["events"]
        requests = _binding_requests(preview, session["worktree_id"], session["host_id"])
        if any(event["event_type"] != "binding-observed" or event["idempotency_key"] not in requests or
               event["payload"] != requests[event["idempotency_key"]] for event in chain[preview["identity_prefix_count"]:]):
            raise ValueError("resumption binding suffix does not match the actual environment")
        if not collaboration._git_succeeds(target, "merge-base", "--is-ancestor",
                                          preview["authority_sha"], status["identity"]["head"]):
            raise ValueError("current authority not imported into restored target")
        _check_recovery_baseline(Path(project_root), preview["recovery_baseline"],
                                 preview["authority_sha"], preview["source_head"])
        if status["identity"]["head"] != preview["recovery_baseline"]:
            raise ValueError("restored target baseline changed")
        gate = collaboration.refresh_workstream_scope(target)
        if (not gate["local_work_allowed"] or gate["review_ready_blocked"] or
                any(f.get("blocking") or f.get("kind") in {"unknown", "direct"} for f in gate["findings"])):
            return {**result, "status": "blocked", "reason": "native-scope-admission-required",
                    "host_evidence_ref": receipt["evidence_ref"], "writes_performed": True}
        if hashlib.sha256(manifest.read_bytes()).hexdigest() != preview["adapter_manifest_sha256"]:
            raise ValueError("adapter capabilities changed during native admission")
        attached = collaboration.attach_platform_session(target, adapter_manifest=manifest,
            platform_session_id=preview["platform_session_id"])
        # Native creation deliberately starts with unknown evidence freshness.
        # Only after the exact baseline and fresh Scope above have been checked
        # can this new session record the observation through its public API.
        # No historical closed session, approval or validation result is changed.
        if attached["session"].get("evidence_freshness") != "current":
            collaboration.transition_workstream_session(target,
                lifecycle_phase=attached["session"]["lifecycle_phase"], evidence_freshness="current",
                reason="Exact recovery baseline and fresh native Scope verified for confirmed preview " + str(fingerprint))
        from .worktree_participation import inspect_participation_identity, transition_worktree_participation
        attached_status = collaboration.inspect_worktree_status(target)
        participation = inspect_participation_identity(target, identity=attached_status["identity"],
            session=attached_status["session"]["record"], session_state=attached_status["session"]["state"])
        transition_worktree_participation(target, expected_revision=participation["event"]["revision"])
        route = collaboration.plan_adapter_session_route(target, adapter_manifest=manifest,
            platform_session_id=preview["platform_session_id"])
        if route["allowed"]:
            _record_resumption_bindings(Path(project_root), preview, attached["session"])
        return {**result, "status": "ready" if route["allowed"] else "blocked",
                "reason": route["reason"], "writes_performed": True,
                "host_evidence_ref": receipt["evidence_ref"],
                "scope_revision": attached["session"]["scope_revision"],
                "execution_capability": route["allowed"]}
    except Exception as exc:
        return {**result, "status": "unknown", "reason": "resumption-incomplete",
                "error_type": type(exc).__name__, "writes_performed": None}
