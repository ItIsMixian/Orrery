"""Service-owned, bounded historical operation reads; never issue capabilities."""
from __future__ import annotations

import copy
import hashlib
import json
import threading
import time
from pathlib import Path
from typing import Any


def _fingerprint(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()


class TaskOperationReader:
    """Keep one service-local snapshot. No discovery, disk cache, timer or prepare."""

    def __init__(self, root: Path, common: Path, context_ref: str | None = None):
        self.root, self.common = Path(root).absolute(), Path(common).absolute()
        self._context_ref = context_ref
        self._lock = threading.Lock()
        self._next_read = 0.0
        self._cursor = None
        self._events: list[dict[str, Any]] = []
        self._last = None
        self._view = self._empty("not-configured" if context_ref is None else "unavailable")

    @staticmethod
    def _empty(status):
        return {"status": status, "packages": [], "history": [], "events": [],
                "pending_operations": [], "cursor": None, "relation_scope": "bounded-grant-only",
                "currentness_scope": "historical-not-revalidated", "source_write_authority": "not-granted",
                "execution_capability": False, "writes_performed": False, "source": "local-controlled-adapter"}

    def snapshot(self):
        with self._lock:
            # Even health/Graph requests share this budget; no per-frame query.
            if self._context_ref is not None and time.monotonic() >= self._next_read:
                self._next_read = time.monotonic() + 5.0
                self._read()
            result = copy.deepcopy(self._view)
            result["fingerprint"] = _fingerprint(result)
            return result

    def _read(self):
        from project_orrery_core.local_operation_adapter import resume_local_context
        from project_orrery_core.operation_context import OperationError, require_context
        from project_orrery_core.task_operations import query_operations

        try:
            context = resume_local_context(self.root, self._context_ref)
            state = require_context(context)
            if (state["record"].get("mode") != "read" or state["record"].get("adapter") != "local"
                    or state["host"].root != self.root or state["host"].common != self.common):
                raise OperationError("read context identity mismatch")
            reset = False
            try:
                result = query_operations(context, cursor=self._cursor)
            except OperationError as error:
                if self._cursor is None or "cursor" not in str(error):
                    raise
                # One same-context full read; a changed/lost accepted prefix is not recovery.
                result = query_operations(context)
                reset = True
            if (result.get("context_mode") != "read" or result.get("source") != "local-controlled-adapter"
                    or result.get("execution_capability") is not False
                    or result.get("source_write_authority") != "not-granted"
                    or result.get("writes_performed") is not False):
                raise OperationError("unexpected read contract")
            completed = result["cursor"]["revision"]
            incoming = [e for e in result["events"] if e["revision"] <= completed]
            if reset:
                if incoming[:len(self._events)] != self._events:
                    raise OperationError("completed prefix changed")
                events = incoming
            else:
                events = self._events + incoming
            if (len(events) != completed or len(events) > 256
                    or any(e["revision"] != i + 1 for i, e in enumerate(events))):
                raise OperationError("incomplete receipt prefix")
            view = copy.deepcopy(result)
            # Locator stays inside the service, not in browser/source disclosures.
            view["events"] = [{k: copy.deepcopy(v) for k, v in e.items() if k != "context_ref"}
                              for e in events]
            view["status"] = "ready"
            if len(json.dumps(view, ensure_ascii=False).encode()) > 2 * 1024 * 1024:
                raise OperationError("operation projection size limit")
            self._cursor, self._events = copy.deepcopy(result["cursor"]), events
            self._last = view
            self._view = view
        except (OSError, ValueError, KeyError, TypeError):
            self._view = copy.deepcopy(self._last) if self._last is not None else self._empty("unavailable")
            self._view["status"] = "stale" if self._last is not None else "unavailable"
            self._view["reason"] = "read-context-or-source-unavailable"


def attach_operation_records(nodes, work_items, snapshot):
    """Associate exact package bindings, keeping historical and authored axes apart."""
    from project_orrery_core.task_operations import binding_reference

    index = {(w["plan_id"], w["package_id"]): w for w in work_items}
    counts = {}
    for record in snapshot.get("packages", []):
        key = (record["plan_id"], record["package_id"])
        counts[key] = counts.get(key, 0) + 1
    for record in snapshot.get("packages", []):
        key = (record["plan_id"], record["package_id"])
        identity = "planned:" + key[0] + ":" + key[1]
        work = index.get(key)
        events = [e for e in snapshot.get("events", []) if e.get("binding_ref") == record["binding_ref"]]
        refs = {e["operation_id"] for e in events}
        history = [h for h in snapshot.get("history", []) if h.get("operation_ref") in refs]
        binding = next((e["payload"] for e in snapshot.get("events", [])
                        if e["kind"] == "bind" and e["workstream_id"] == record["workstream_id"]
                        and (e["payload"]["plan_id"], e["payload"]["package_id"]) == key
                        and e["payload"]["authority_sha"] == record["authority_sha"]
                        and e["payload"]["registry_revision"] == record["registry_revision"]
                        and binding_reference(e["workstream_id"], e["payload"]) == record["binding_ref"]), None)
        if work is None:
            # Retain packages that left the current registry. Never invent a task mapping.
            work = {"id": identity, "plan_id": key[0], "package_id": key[1], "label": key[1],
                    "display_ids": [identity], "task_ids": [], "depends_on": [],
                    "scope_ref": binding.get("plan_path", "") if binding else "",
                    "purpose": record["purpose"], "purpose_basis": "operation-history",
                    "status": "仅有历史操作记录", "source": {}, "operation_only": True}
            work_items.append(work)
            index[key] = work
            nodes[identity] = {"id": identity, "code": key[1], "title": key[1], "module": "unassigned",
                               "additional": [], "status": work["status"], "visual": "history",
                               "current": False, "historical": True, "auxiliary": False,
                               "planned_work": True, "work_items": [identity], "source": {},
                               "observations": {}, "execution_task_ids": []}
        conflicts = []
        if counts[key] != 1:
            conflicts.append("multiple-operation-bindings")
        if not binding:
            conflicts.append("binding-version-unavailable")
        if not work.get("operation_only"):
            source = work.get("plan_source", {})
            if (work["source"].get("revision") != record["registry_revision"]
                    or source.get("sha") != record["authority_sha"]
                    or not binding or source.get("path") != binding["plan_path"]
                    or source.get("anchor") != binding["anchor"]
                    or record["workstream_id"] not in work.get("task_ids", [])):
                conflicts.append("current-package-binding-version-mismatch")
            observation = work.get("progress", {}).get("observation") or {}
            delivery = record.get("delivery")
            observed_delivery = observation.get("delivery_state")
            if delivery and observed_delivery not in (None, "unknown"):
                formal = "delivered" if delivery["completeness"] == "complete" else "partial"
                if formal != observed_delivery:
                    conflicts.append("author-delivery-observation-differs")
            decisions = {a["decision"] for a in record.get("acceptance", [])}
            authored = observation.get("acceptance_state")
            if decisions and authored == "accepted" and decisions != {"accepted"}:
                conflicts.append("author-acceptance-observation-differs")
            elif decisions == {"accepted"} and authored not in (None, "unknown", "accepted"):
                conflicts.append("author-acceptance-observation-differs")
        entry = {"record": copy.deepcopy(record), "binding": copy.deepcopy(binding),
                 "binding_status": "available" if binding is not None else "unavailable",
                 "events": copy.deepcopy(events), "history": copy.deepcopy(history), "conflicts": conflicts,
                 **{k: snapshot.get(k) for k in ("status", "currentness_scope", "source_write_authority",
                                                "relation_scope", "authority_currentness", "cursor")}}
        node = nodes[identity]
        node.setdefault("operation_records", []).append(entry)
        # A bounded grant cannot prove absence of consumers. Keep all existing anchors.
        node["operation_anchor"] = "unknown"
        if conflicts:
            node["current_note"] = "正式历史记录与当前作者来源存在差异，详情保留双方版本。"
        elif snapshot.get("status") != "ready":
            node["current_note"] = "正式操作来源已过期；保留上次可读记录。"
        elif record["closed"]:
            node["current_note"] = "历史记录已收尾；当前消费者待核对，保留锚点。"
        elif history and history[-1]["kind"] == "reopened":
            node["current_note"] = "历史记录已重开；当前执行状态仍按原来源展示。"
        else:
            node["current_note"] = "已有正式交付或反馈记录，具体版本与范围见详情。"
