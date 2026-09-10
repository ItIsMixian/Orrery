"""Explicit project-local read subscriptions; no issuer creation or write grant.

Persistent selection is signed once. Read leases are process-local and bounded;
renewal never appends context/snapshot archives or calls historical prepare.
"""
from __future__ import annotations

import copy
import datetime as dt
import os
from pathlib import Path
import threading
import time

from .operation_context import OperationError, NeedsRevalidation, canonical, digest, read_json, require_context, timestamp
from .exclusive_resource_platform import domain_lock, publish_record, checked_stat


LEASE_SECONDS = 300
MAX_SELECTION = 32


def _now():
    return dt.datetime.now(dt.timezone.utc)


def _paths(root):
    from .local_operation_adapter import _layout
    root, common = _layout(root)
    name = "read-subscription-" + digest(os.path.normcase(str(root)))
    directory = common / "orrery/operation-issuer-v1"
    return root, common, directory / (name + ".json"), directory / (name + ".lock")


def _identity(host):
    from .local_operation_adapter import _file_identity
    return {name: _file_identity(getattr(host, name)) for name in ("root", "common", "store")}


def _document(host, path):
    from .local_operation_adapter import _private_permissions
    _private_permissions(path, directory=False)
    value = read_json(path)
    fields = {"format", "revision", "enabled", "source_context_ref", "source_sha256", "catalog_sha256",
              "identity", "actor_ref", "host_ref", "selection", "include_future", "initial_cursor",
              "created_at", "issuer_key_id", "signature"}
    if (not isinstance(value, dict) or set(value) != fields or value["format"] != "read-subscription-v1" or
            type(value["revision"]) is not int or value["revision"] < 1 or type(value["enabled"]) is not bool or
            type(value["include_future"]) is not bool or value["issuer_key_id"] != host.issuer.key_id):
        raise NeedsRevalidation("subscription record invalid")
    host.issuer.verify({k: v for k, v in value.items() if k != "signature"}, value["signature"])
    return value


def _read(host):
    root, common, path, lock = _paths(host.root)
    if (root, common) != (host.root, host.common):
        raise NeedsRevalidation("subscription project/common locator changed")
    checked_stat(lock)
    _publication_clear(path.parent)
    value = _document(host, path)
    if value["revision"] != 1 or not value["enabled"]:
        raise NeedsRevalidation("invalid initial subscription")
    disabled = path.with_suffix(".disabled.json")
    if os.path.lexists(disabled):
        stopped = _document(host, disabled)
        expected = {**value, "revision": value["revision"] + 1, "enabled": False}
        if {k: v for k, v in stopped.items() if k != "signature"} != {k: v for k, v in expected.items() if k != "signature"}:
            raise NeedsRevalidation("subscription disable record conflicts")
        return stopped
    return value


def _source(host, subscription):
    if not subscription["enabled"] or subscription["identity"] != _identity(host):
        raise NeedsRevalidation("subscription disabled or identity changed")
    original, catalog = host.archive.load(subscription["source_context_ref"])
    if (original["mode"] != "read" or original["schema_version"] != 3 or
            digest(original) != subscription["source_sha256"] or digest(catalog) != subscription["catalog_sha256"] or
            original["actor_ref"] != subscription["actor_ref"] or original["host_ref"] != subscription["host_ref"]):
        raise NeedsRevalidation("subscription source changed")
    if os.path.lexists(host.issuer.directory / ("revoked-" + digest(original["context_id"]))):
        raise NeedsRevalidation("subscription source revoked")
    # The original signed snapshot and its target binding remain trust inputs,
    # even though its short-lived expiry is replaced by explicit subscription.
    from .local_operation_adapter import _relative, _anchor, _highwater
    # Ref advancement does not grant new bindings. Anchor replacement/revocation
    # and missing signed authority history do stop this continuing subscription.
    _, source = _anchor(host.common)
    if any(source[k] != original["author_source"][k] for k in
           ("anchor_ref", "anchor_id", "anchor_revision", "anchor_sha256", "author_ref")):
        raise NeedsRevalidation("subscription authority source replaced")
    _highwater(host.common, host.issuer)
    if _now() < timestamp(subscription["created_at"]):
        raise NeedsRevalidation("subscription clock moved backward")
    refs = original["source_fingerprints"]
    if len(refs) != 1 or not refs[0]["ref"].startswith("git/orrery/operation-inputs-v1/"):
        raise NeedsRevalidation("subscription source snapshot invalid")
    snapshot = read_json(host.common / _relative(refs[0]["ref"][4:]))
    if (digest(snapshot) != refs[0]["sha256"] or snapshot["root_identity"] != subscription["identity"]["root"] or
            snapshot["store_identity"] != subscription["identity"]["store"]):
        raise NeedsRevalidation("subscription source snapshot changed")
    from .task_operations import binding_reference
    supported = {binding_reference(p["workstream_id"], p["binding"]) for p in catalog["packages"]}
    selection = subscription["selection"]
    if (not isinstance(selection, list) or not 1 <= len(selection) <= MAX_SELECTION or
            any(not isinstance(x, str) for x in selection) or len(set(selection)) != len(selection) or
            not set(selection) <= supported):
        raise NeedsRevalidation("subscription selection outside source")
    return original, catalog, snapshot


def _publication_clear(directory):
    with os.scandir(directory) as entries:
        for count, entry in enumerate(entries, 1):
            if count > 1024 or entry.name.startswith(".prepared-"):
                raise NeedsRevalidation("unresolved subscription publication or storage bound")


def _save(host, value, *, disabled=False):
    value = {k: v for k, v in value.items() if k != "signature"}
    value["issuer_key_id"] = host.issuer.key_id
    value["signature"] = host.issuer.sign(value)
    path = _paths(host.root)[2]
    if disabled:
        path = path.with_suffix(".disabled.json")
    payload = canonical(value)
    if len(payload) > 128 * 1024:
        raise OperationError("subscription byte limit")
    # Immutable initial selection plus immutable terminal disable record.
    # Reads/lease renewal never publish, so concurrent old renewal cannot revive.
    # An interrupted publication remains evidence, not permission to repeat a
    # write. Block before creating another temporary file until it is inspected.
    _publication_clear(path.parent)
    publish_record(path, payload)
    return value


def enable_subscription(root, *, context_ref, actor_ref, host_ref, selection, include_future,
                        expected_revision=0):
    """Explicit selection from a currently valid service-root read context.

    Disabled records are terminal. They cannot be revived by a stale enable or
    renewal; this version intentionally has no automatic re-enable operation.
    """
    from .local_operation_adapter import resume_local_context
    from .task_operations import query_operations
    if type(expected_revision) is not int or expected_revision != 0 or type(include_future) is not bool:
        raise OperationError("explicit initial subscription conditions required")
    context = resume_local_context(root, context_ref)
    state = require_context(context)
    host, original = state["host"], state["record"]
    if original["mode"] != "read" or (original["actor_ref"], original["host_ref"]) != (actor_ref, host_ref):
        raise OperationError("current read context and exact reader identity required")
    if not isinstance(selection, list) or not selection:
        raise OperationError("explicit binding selection required")
    _, _, path, lock = _paths(host.root)
    with domain_lock(lock):
        if os.path.lexists(path) or os.path.lexists(path.with_suffix(".disabled.json")):
            raise OperationError("subscription already exists; never replace or revive")
        require_context(context)
        current = query_operations(context)
        if current["pending_operations"]:
            raise NeedsRevalidation("source has incomplete records")
        value = dict(format="read-subscription-v1", revision=1, enabled=True,
            source_context_ref=original["context_id"], source_sha256=digest(original), catalog_sha256=digest(host.catalog),
            identity=_identity(host), actor_ref=actor_ref, host_ref=host_ref, selection=copy.deepcopy(selection),
            include_future=include_future, initial_cursor=current["cursor"], created_at=_now().isoformat())
        _source(host, value)
        require_context(context)
        try:
            _save(host, value)
        except (OSError, ValueError, KeyboardInterrupt):
            return {"status": "indeterminate", "writes_performed": None, "execution_capability": False}
    return {"status": "enabled", "revision": 1, "selection": selection, "include_future": include_future,
            "execution_capability": False}


def inspect_subscription(root):
    from .local_operation_adapter import _LocalHost
    try:
        _, _, path, _ = _paths(root)
        if not os.path.lexists(path) and not os.path.lexists(path.with_suffix(".disabled.json")):
            return {"status": "not-configured", "enabled": False, "revision": 0, "execution_capability": False}
        host = _LocalHost(root)  # create=False, including after key loss.
        value = _read(host)
        if value["enabled"]:
            _source(host, value)
        return {"status": "enabled" if value["enabled"] else "disabled", "enabled": value["enabled"],
                "revision": value["revision"], "selection": value["selection"],
                "include_future": value["include_future"], "execution_capability": False}
    except (OSError, ValueError, KeyError, TypeError):
        return {"status": "unavailable", "enabled": False, "fresh": False, "execution_capability": False}


def disable_subscription(root, *, expected_revision):
    from .local_operation_adapter import _LocalHost
    host = _LocalHost(root)
    with domain_lock(_paths(root)[3]):
        value = _read(host)
        if type(expected_revision) is not int or value["revision"] != expected_revision:
            raise OperationError("subscription revision changed")
        if value["enabled"]:
            try:
                _save(host, {**value, "enabled": False, "revision": value["revision"] + 1}, disabled=True)
            except (OSError, ValueError, KeyboardInterrupt):
                return {"status": "indeterminate", "writes_performed": None, "execution_capability": False}
        return {"status": "disabled", "revision": value["revision"] + int(value["enabled"]),
                "execution_capability": False}


def _validate_lease(host, state):
    """Called at each ordinary Core read, not only at lease construction."""
    lease = state["read_subscription"]
    current = _read(host)
    if digest(current) != lease["subscription_sha256"]:
        raise NeedsRevalidation("subscription disabled or replaced")
    original, catalog, snapshot = _source(host, current)
    now = _now()
    if now < timestamp(lease["created_at"]) or now >= timestamp(lease["expires_at"]):
        raise NeedsRevalidation("subscription short lease expired or clock moved backward")
    if state["record"] != original or host.catalog != catalog or state["snapshot"] != snapshot:
        raise NeedsRevalidation("subscription lease altered")
    return state


class SubscriptionReader:
    """On-demand bounded reader for an existing backend worker, never a thread.

    The returned projection is confined to exact binding selections. Unselected
    global events remain in their original archive, not in this projection.
    """
    def __init__(self, root):
        self.root = Path(root)
        self._lock = threading.Lock()
        self._context = None
        self._last = None
        self._retry_at = 0.0
        self._failures = 0

    def _read_context(self):
        """Private background proof seam; never serialize this capability."""
        with self._lock:
            require_context(self._context)
            return self._context

    def check_current(self):
        """Request-side validation only: no renewal, publication or Git."""
        try:
            self._read_context()
            return True
        except (OSError, ValueError, KeyError, TypeError):
            return False

    def query(self):
        from .local_operation_adapter import _LocalHost
        from .operation_context import OperationContext, _CAPABILITIES
        from .task_operations import query_operations, binding_reference
        with self._lock:
            if time.monotonic() < self._retry_at:
                return {"status": "unavailable", "fresh": False, "snapshot": copy.deepcopy(self._last),
                        "execution_capability": False}
            try:
                _, _, path, _ = _paths(self.root)
                if not os.path.lexists(path) and not os.path.lexists(path.with_suffix(".disabled.json")):
                    # A formerly enabled reader must not conceal lost settings.
                    return {"status": "not-configured" if self._last is None else "unavailable",
                            "fresh": False, "snapshot": copy.deepcopy(self._last), "execution_capability": False}
                host = _LocalHost(self.root)
                value = _read(host)
                original, catalog, snapshot = _source(host, value)
                now = _now()
                if self._context is None or now >= timestamp(_CAPABILITIES[self._context]["read_subscription"]["expires_at"]):
                    lease = {"subscription_sha256": digest(value), "created_at": now.isoformat(),
                             "expires_at": (now + dt.timedelta(seconds=LEASE_SECONDS)).isoformat()}
                    host.catalog = catalog
                    context = OperationContext()
                    state = {"host": host, "record": original,
                             "snapshot": snapshot, "read_subscription": lease}
                    _validate_lease(host, state)
                    _CAPABILITIES[context] = state
                    self._context = context  # Old weak capability is discarded.
                context = self._context
                result = query_operations(context)
                selected = set(value["selection"])
                if not value["include_future"] and result["cursor"] != value["initial_cursor"]:
                    raise NeedsRevalidation("subscription excludes future records")
                events = [e for e in result["events"] if (binding_reference(e["workstream_id"], e["payload"])
                          if e["kind"] == "bind" else e["binding_ref"]) in selected]
                allowed_ids = {e["operation_id"] for e in events}
                if result["pending_operations"]:
                    raise NeedsRevalidation("subscription source has incomplete records")
                projection = {**result, "events": events,
                    "packages": [p for p in result["packages"] if p["binding_ref"] in selected],
                    "history": [h for h in result["history"] if h.get("operation_ref") in allowed_ids],
                    "pending_operations": [x for x in result["pending_operations"] if x in allowed_ids],
                    "relations": [], "relation_scope": "subscription-exact-bindings"}
                projection["events"] = [{k: v for k, v in e.items() if k != "context_ref"} for e in events]
                if len(canonical(projection)) > 2 * 1024 * 1024:
                    raise NeedsRevalidation("subscription projection byte limit")
                # Final check catches disable/revocation during source reading.
                require_context(context)
                self._last = projection
                self._failures = 0
                return {"status": "ready", "fresh": True, "snapshot": copy.deepcopy(projection),
                        "execution_capability": False}
            except (OSError, ValueError, KeyError, TypeError):
                self._context = None
                self._failures = min(6, self._failures + 1)
                self._retry_at = time.monotonic() + min(60, 2 ** self._failures)
                return {"status": "unavailable", "fresh": False, "snapshot": copy.deepcopy(self._last),
                        "execution_capability": False}
