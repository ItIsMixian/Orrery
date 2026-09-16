"""Explicit project-local read subscriptions; no issuer creation or write grant.

Persistent selections have bounded signed history. Read leases are process-local;
renewal never appends context/snapshot archives or calls historical prepare.
"""
from __future__ import annotations

import copy
import datetime as dt
import os
import re
from pathlib import Path
import threading
import time

from .operation_context import OperationError, NeedsRevalidation, canonical, digest, read_json, require_context, timestamp, shape
from .exclusive_resource_platform import domain_lock, publish_record, replace_fence, checked_stat


LEASE_SECONDS = 300
MAX_SELECTION = 32
MAX_UPDATES = 16


def _now():
    return dt.datetime.now(dt.timezone.utc)


def _paths(root, slot_id=None):
    from .local_operation_adapter import _layout
    root, common = _layout(root)
    name = "read-subscription-" + digest(os.path.normcase(str(root)))
    directory = common / "orrery/operation-issuer-v1"
    if slot_id is not None:
        if not isinstance(slot_id, str) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', slot_id) or slot_id in ('default', 'legacy-default'):
            raise OperationError('invalid named subscription slot')
        directory = common / 'orrery/read-sources-v1' / digest(os.path.normcase(str(root)))
        name = slot_id
    return root, common, directory / (name + ".json"), directory / (name + ".lock")


def _identity(host):
    from .local_operation_adapter import _file_identity
    return {name: _file_identity(getattr(host, name)) for name in ("root", "common", "store")}


def _document(host, path):
    from .local_operation_adapter import _private_permissions
    _private_permissions(path, directory=False)
    value = read_json(path)
    if isinstance(value, dict) and value.get('format') == 'read-subscription-slot-v1':
        from .schema import _read_schema
        shape(value, _read_schema('read-subscription-slot-v1.json'))
        if value['issuer_key_id'] != host.issuer.key_id:
            raise NeedsRevalidation('named subscription issuer changed')
        host.issuer.verify({k: v for k, v in value.items() if k != 'signature'}, value['signature'])
        return value
    fields = {"format", "revision", "enabled", "source_context_ref", "source_sha256", "catalog_sha256",
              "identity", "actor_ref", "host_ref", "selection", "include_future", "initial_cursor",
              "created_at", "issuer_key_id", "signature"}
    if isinstance(value, dict) and value.get('format') == 'read-subscription-v2':
        fields.add('previous_sha256')
    if (not isinstance(value, dict) or set(value) != fields or value["format"] not in ('read-subscription-v1', 'read-subscription-v2') or
            type(value["revision"]) is not int or value["revision"] < 1 or type(value["enabled"]) is not bool or
            type(value["include_future"]) is not bool or value["issuer_key_id"] != host.issuer.key_id):
        raise NeedsRevalidation("subscription record invalid")
    host.issuer.verify({k: v for k, v in value.items() if k != "signature"}, value["signature"])
    return value


def _read(host, slot_id=None):
    root, common, path, lock = _paths(host.root, slot_id)
    if (root, common) != (host.root, host.common):
        raise NeedsRevalidation("subscription project/common locator changed")
    checked_stat(lock)
    _publication_clear(path.parent)
    value = _document(host, path)
    if (slot_id is not None and value.get('slot_id') != slot_id or
            slot_id is None and value.get('format') == 'read-subscription-slot-v1'):
        raise NeedsRevalidation('subscription slot identity mismatch')
    if not value['enabled'] or not 1 <= value['revision'] <= MAX_UPDATES + 1:
        raise NeedsRevalidation("invalid initial subscription")
    _history(host, path, value)
    disabled = path.with_suffix(".disabled.json")
    if os.path.lexists(disabled):
        stopped = _document(host, disabled)
        expected = {**value, "revision": value["revision"] + 1, "enabled": False}
        if slot_id is not None:
            expected['previous_sha256'] = digest(value)
        if {k: v for k, v in stopped.items() if k != "signature"} != {k: v for k, v in expected.items() if k != "signature"}:
            raise NeedsRevalidation("subscription disable record conflicts")
        return stopped
    return value


def _history(host, path, current):
    """Validate the complete bounded predecessor chain, never truncate it."""
    directory = path.with_suffix('.history')
    paths = []
    if os.path.lexists(directory):
        from .local_operation_adapter import _private_permissions
        _private_permissions(directory, directory=True)
        with os.scandir(directory) as entries:
            for entry in entries:
                if len(paths) >= MAX_UPDATES:
                    raise NeedsRevalidation('subscription history bound')
                paths.append(directory / entry.name)
    expected = [directory / f'{i:010d}.json' for i in range(1, current['revision'])]
    if sorted(paths) != expected:
        raise NeedsRevalidation('subscription history incomplete or publication unresolved')
    previous = None
    for number, value in enumerate([*(_document(host, p) for p in expected), current], 1):
        if value['revision'] != number or not value['enabled']:
            raise NeedsRevalidation('subscription history revision invalid')
        if previous is None:
            if value['format'] not in ('read-subscription-v1', 'read-subscription-slot-v1'):
                raise NeedsRevalidation('subscription original history missing')
        else:
            if (value['format'] not in ('read-subscription-v2', 'read-subscription-slot-v1')
                    or value.get('slot_id') != previous.get('slot_id') or value['previous_sha256'] != digest(previous)):
                raise NeedsRevalidation('subscription history chain changed')
            _same_package(host, previous, value)
        # Revoking an earlier source cannot be laundered by an update.
        original, _ = host.archive.load(value['source_context_ref'])
        if os.path.lexists(host.issuer.directory / ('revoked-' + digest(original['context_id']))):
            raise NeedsRevalidation('subscription history source revoked')
        previous = value


def _create_history_directory(directory):
    from .local_operation_adapter import _private_permissions, _windows_security
    from .feedback_coverage import _ancestors
    _ancestors(directory)
    if not directory.parent.exists():
        _create_history_directory(directory.parent)
    if os.name == 'nt':
        # Use the issuer's explicit owner/SYSTEM/admin ACL, not Python's
        # platform-specific mkdir(0700) ACL interpretation.
        _windows_security(directory, create=True)
    else:
        directory.mkdir(mode=0o700, exist_ok=True)
    _private_permissions(directory, directory=True)


def _selected_packages(catalog, selection):
    from .task_operations import binding_reference
    selected = [p for p in catalog['packages'] if binding_reference(p['workstream_id'], p['binding']) in selection]
    if len(selected) != len(selection) or not selected:
        raise NeedsRevalidation('selection does not name canonical source bindings')
    return selected


def _same_package(host, old, new):
    """Compare signed source catalogs, never caller-supplied package claims."""
    if (not old['enabled'] or not new['enabled'] or
            any(old[k] != new[k] for k in ('identity', 'actor_ref', 'host_ref')) or
            not old['include_future'] and new['include_future']):
        raise NeedsRevalidation('subscription identity or future range expansion')
    old_record, old_catalog = host.archive.load(old['source_context_ref'])
    new_record, new_catalog = host.archive.load(new['source_context_ref'])
    for value, record, catalog in ((old, old_record, old_catalog), (new, new_record, new_catalog)):
        if digest(record) != value['source_sha256'] or digest(catalog) != value['catalog_sha256']:
            raise NeedsRevalidation('subscription historical source changed')
    if (any(old_record[k] != new_record[k] for k in ('project_ref', 'worktree_ref', 'actor_ref', 'host_ref', 'issuer_key_id')) or
            any(old_record['author_source'][k] != new_record['author_source'][k] for k in
                ('anchor_ref', 'anchor_id', 'anchor_revision', 'anchor_sha256', 'author_ref'))):
        raise NeedsRevalidation('subscription trust source changed')
    old_packages = _selected_packages(old_catalog, old['selection'])
    new_packages = _selected_packages(new_catalog, new['selection'])
    def identity(package):
        return (package['binding']['plan_id'], package['binding']['package_id'], package['workstream_id'])
    identities = {identity(p) for p in old_packages}
    if len(identities) != 1 or {identity(p) for p in new_packages} != identities:
        raise NeedsRevalidation('subscription update must retain the same single package/workstream')
    allowed = set.intersection(*(set(p['required_scopes']) for p in old_packages))
    if any(not set(p['required_scopes']) <= allowed for p in new_packages):
        raise NeedsRevalidation('subscription required scope expansion')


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
        from .read_authority_continuation import verify_continuation
        verify_continuation(host, subscription, original, catalog, source)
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
            if count > 1024 or entry.name.startswith((".prepared-", ".fence-")):
                raise NeedsRevalidation("unresolved subscription publication or storage bound")


def _save(host, value, *, disabled=False, slot_id=None):
    value = {k: v for k, v in value.items() if k != "signature"}
    value["issuer_key_id"] = host.issuer.key_id
    value["signature"] = host.issuer.sign(value)
    path = _paths(host.root, slot_id)[2]
    if slot_id is not None:
        _create_history_directory(path.parent)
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
                        expected_revision=0, slot_id=None):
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
    _, _, path, lock = _paths(host.root, slot_id)
    if slot_id is not None:
        _create_history_directory(path.parent)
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
        if slot_id is not None:
            value.update(schema_version=1, format='read-subscription-slot-v1', slot_id=slot_id, previous_sha256=None)
        from .task_operations import binding_reference
        completed = {binding_reference(e['workstream_id'], e['payload']) for e in current['events']
                     if e['kind'] == 'bind' and e['revision'] <= current['cursor']['revision']}
        if not set(selection) <= completed:
            raise NeedsRevalidation('subscription selection lacks completed binding')
        _source(host, value)
        require_context(context)
        try:
            _save(host, value, slot_id=slot_id)
        except (OSError, ValueError, KeyboardInterrupt):
            return {"status": "indeterminate", "writes_performed": None, "execution_capability": False}
    return {"status": "enabled", "revision": 1, "selection": selection, "include_future": include_future,
            "execution_capability": False}


def update_subscription(root, *, context_ref, selection, expected_revision, include_future=None, slot_id=None):
    """Explicit same-package replacement with exact revision and current reader.

    v1 bytes are retained as history; the current v2 format makes old readers
    fail closed rather than silently keep consuming the pre-update selection.
    """
    from .local_operation_adapter import resume_local_context, _bounded_bytes
    from .task_operations import query_operations, binding_reference
    context = resume_local_context(root, context_ref)
    state = require_context(context)
    host, record = state['host'], state['record']
    if record['mode'] != 'read':
        raise OperationError('subscription update requires current read context')
    root, common, path, lock = _paths(root, slot_id)
    with domain_lock(lock):
        old = _read(host, slot_id)
        if type(expected_revision) is not int or old['revision'] != expected_revision:
            raise OperationError('subscription revision changed')
        if old['revision'] > MAX_UPDATES:
            raise OperationError('subscription update count limit')
        _source(host, old)
        future = old['include_future'] if include_future is None else include_future
        if type(future) is not bool:
            raise OperationError('explicit boolean future selection required')
        current = query_operations(context)
        if current['pending_operations']:
            raise NeedsRevalidation('subscription update source incomplete')
        value = dict(format='read-subscription-v2', revision=old['revision'] + 1, enabled=True,
            source_context_ref=record['context_id'], source_sha256=digest(record), catalog_sha256=digest(host.catalog),
            identity=_identity(host), actor_ref=record['actor_ref'], host_ref=record['host_ref'],
            selection=copy.deepcopy(selection), include_future=future, initial_cursor=current['cursor'],
            created_at=_now().isoformat(), previous_sha256=digest(old))
        if slot_id is not None:
            value.update(schema_version=1, format='read-subscription-slot-v1', slot_id=slot_id)
        _source(host, value)
        _same_package(host, old, value)
        # Catalog membership alone is not a completed canonical binding.
        completed = {binding_reference(e['workstream_id'], e['payload']) for e in current['events']
                     if e['kind'] == 'bind' and e['revision'] <= current['cursor']['revision']}
        if not set(selection) <= completed:
            raise NeedsRevalidation('subscription selection lacks completed binding')
        require_context(context)
        if _read(host, slot_id) != old:
            raise NeedsRevalidation('subscription update raced')
        value['issuer_key_id'] = host.issuer.key_id
        value['signature'] = host.issuer.sign(value)
        payload = canonical(value)
        if len(payload) > 128 * 1024:
            raise OperationError('subscription byte limit')
        history = path.with_suffix('.history')
        try:
            _create_history_directory(history)
            # Save exact prior bytes before conditional atomic publication.
            publish_record(history / f"{old['revision']:010d}.json", _bounded_bytes(path))
            if _document(host, path) != old or os.path.lexists(path.with_suffix('.disabled.json')):
                raise NeedsRevalidation('subscription changed during publication')
            require_context(context)
            replace_fence(path, payload)
            if _read(host, slot_id) != value:
                raise NeedsRevalidation('subscription publication not confirmed')
        except (OSError, ValueError, KeyboardInterrupt):
            return {'status': 'indeterminate', 'writes_performed': None, 'execution_capability': False}
    return {'status': 'updated', 'revision': value['revision'], 'selection': value['selection'],
            'include_future': value['include_future'], 'writes_performed': True, 'execution_capability': False}


def inspect_subscription(root, slot_id=None):
    from .local_operation_adapter import _LocalHost
    try:
        _, _, path, _ = _paths(root, slot_id)
        if not os.path.lexists(path) and not os.path.lexists(path.with_suffix(".disabled.json")):
            return {"status": "not-configured", "enabled": False, "revision": 0, "execution_capability": False}
        host = _LocalHost(root)  # create=False, including after key loss.
        value = _read(host, slot_id)
        if value["enabled"]:
            _source(host, value)
        return {"status": "enabled" if value["enabled"] else "disabled", "enabled": value["enabled"],
                "revision": value["revision"], "sha256": digest(value), "selection": value["selection"],
                "include_future": value["include_future"], "execution_capability": False}
    except (OSError, ValueError, KeyError, TypeError):
        return {"status": "unavailable", "enabled": False, "fresh": False, "execution_capability": False}


def disable_subscription(root, *, expected_revision, slot_id=None):
    from .local_operation_adapter import _LocalHost
    host = _LocalHost(root)
    with domain_lock(_paths(root, slot_id)[3]):
        value = _read(host, slot_id)
        if type(expected_revision) is not int or value["revision"] != expected_revision:
            raise OperationError("subscription revision changed")
        if value["enabled"]:
            try:
                stopped = {**value, 'enabled': False, 'revision': value['revision'] + 1}
                if slot_id is not None:
                    stopped['previous_sha256'] = digest(value)
                _save(host, stopped, disabled=True, slot_id=slot_id)
            except (OSError, ValueError, KeyboardInterrupt):
                return {"status": "indeterminate", "writes_performed": None, "execution_capability": False}
        return {"status": "disabled", "revision": value["revision"] + int(value["enabled"]),
                "execution_capability": False}


def _validate_lease(host, state):
    """Called at each ordinary Core read, not only at lease construction."""
    lease = state["read_subscription"]
    current = _read(host, lease['slot_id']) if lease.get('slot_id') is not None else _read(host)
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
    def __init__(self, root, slot_id=None):
        self.root = Path(root)
        self.slot_id = slot_id
        self._lock = threading.Lock()
        self._context = None
        self._last = None
        self._retry_at = 0.0
        self._failures = 0
        self._technical_observation = None

    def _read_context(self):
        """Private background proof seam; never serialize this capability."""
        with self._lock:
            require_context(self._context)
            return self._context

    def check_current(self):
        """Request-side validation only: no renewal, publication or Git."""
        try:
            # Do not wait for a slow background query holding _lock.
            context = self._context
            require_context(context)
            observation = getattr(self, '_technical_observation', None)
            if observation is not None:
                from .task_operations import technical_source_currentness
                observed_context, events, stamp = observation
                if observed_context is not context or technical_source_currentness(context, events) != stamp:
                    return False
            if context is not self._context:
                return False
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
                _, _, path, _ = _paths(self.root, self.slot_id)
                if not os.path.lexists(path) and not os.path.lexists(path.with_suffix(".disabled.json")):
                    # A formerly enabled reader must not conceal lost settings.
                    return {"status": "not-configured" if self._last is None else "unavailable",
                            "fresh": False, "snapshot": copy.deepcopy(self._last), "execution_capability": False}
                host = _LocalHost(self.root)
                value = _read(host, self.slot_id) if self.slot_id is not None else _read(host)
                original, catalog, snapshot = _source(host, value)
                now = _now()
                if (self._context is None or now >= timestamp(_CAPABILITIES[self._context]["read_subscription"]["expires_at"])
                        or _CAPABILITIES[self._context]['read_subscription']['subscription_sha256'] != digest(value)):
                    lease = {"subscription_sha256": digest(value), "created_at": now.isoformat(),
                             "expires_at": (now + dt.timedelta(seconds=LEASE_SECONDS)).isoformat()}
                    if self.slot_id is not None:
                        lease['slot_id'] = self.slot_id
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
                from .task_operations import technical_source_currentness
                technical_events = [e for e in events if e['kind'] == 'technical-acceptance']
                stamp = technical_source_currentness(context, technical_events)
                # A changed evidence source during reduction needs another
                # bounded refresh, not an old closure with a new dependency stamp.
                if technical_events:
                    checked = query_operations(context)
                    if checked != result or technical_source_currentness(context, technical_events) != stamp:
                        raise NeedsRevalidation('technical evidence changed during projection')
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
                self._technical_observation = (context, copy.deepcopy(technical_events), stamp)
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
