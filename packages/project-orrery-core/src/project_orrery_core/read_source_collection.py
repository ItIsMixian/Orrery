"""Explicit independent read sources. A signed collection is never write authority."""
from __future__ import annotations

import copy
import os
import re
import threading
import time
import weakref
from pathlib import Path

from .operation_context import OperationError, NeedsRevalidation, canonical, digest, read_json, shape
from .schema import _read_schema
from . import read_subscription as sub

MAX_SOURCES, MAX_BINDINGS, MAX_OUTPUT_BYTES = 16, 32, 2 * 1024 * 1024
SCHEMA = _read_schema('read-source-collection-v1.json')
_COLLECTION_CONTEXTS = weakref.WeakKeyDictionary()


class ReadCollectionContext:
    """Opaque ephemeral read union; construction alone grants no capability."""
    __slots__ = ('__weakref__',)


def _collection_inputs(context, root):
    value = _COLLECTION_CONTEXTS.get(context) if type(context) is ReadCollectionContext else None
    if value is None or value['root'] != Path(root).absolute():
        raise NeedsRevalidation('genuine current collection read capability required')
    return value


def _slot(value):
    return None if value == 'legacy-default' else value


def _path(root, collection_id):
    if not isinstance(collection_id, str) or not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', collection_id):
        raise OperationError('invalid collection id')
    root, common, _, _ = sub._paths(root)
    return common / 'orrery/read-source-collections-v1' / digest(os.path.normcase(str(root))) / (collection_id + '.json')


def _document(host, path):
    from .local_operation_adapter import _private_permissions
    _private_permissions(path, directory=False)
    value = read_json(path)
    shape(value, SCHEMA)
    if value['issuer_key_id'] != host.issuer.key_id or value['identity'] != sub._identity(host):
        raise NeedsRevalidation('collection issuer or identity changed')
    host.issuer.verify({k: v for k, v in value.items() if k != 'signature'}, value['signature'])
    _validate_members(value['members'])
    return value


def _validate_members(members):
    if not isinstance(members, list) or not 1 <= len(members) <= MAX_SOURCES:
        raise OperationError('collection source bound')
    slots, bindings = set(), set()
    for member in members:
        shape(member, SCHEMA['properties']['members']['items'])
        if member['slot_id'] in slots or member['slot_id'] == 'default':
            raise OperationError('duplicate or reserved source slot')
        if bindings.intersection(member['binding_refs']):
            raise OperationError('duplicate-binding-selection')
        slots.add(member['slot_id'])
        bindings.update(member['binding_refs'])
    if len(bindings) > MAX_BINDINGS:
        raise OperationError('collection binding bound')


def _read(host, collection_id):
    from .local_operation_adapter import _entries
    from .exclusive_resource_platform import checked_stat
    path = _path(host.root, collection_id)
    checked_stat(path.with_suffix('.lock'))
    sub._publication_clear(path.parent)
    value = _document(host, path)
    if value['collection_id'] != collection_id or value['revision'] > 33:
        raise NeedsRevalidation('collection identity or history bound')
    history = path.with_suffix('.history')
    paths = _entries(history, 32) if history.exists() else []
    expected = [history / f'{i:010d}.json' for i in range(1, value['revision'])]
    if sorted(paths) != expected:
        raise NeedsRevalidation('collection history incomplete')
    prior = None
    for index, row in enumerate([*(_document(host, p) for p in expected), value], 1):
        if (row['revision'] != index or row['collection_id'] != collection_id
                or row['previous_sha256'] != (digest(prior) if prior else None)
                or prior and (not prior['enabled'] or row['project_ref'] != prior['project_ref'])):
            raise NeedsRevalidation('collection history changed or disabled configuration revived')
        prior = row
    return value


def _member(host, member):
    value = sub._read(host, _slot(member['slot_id']))
    if not value['enabled']:
        raise NeedsRevalidation('source-disabled')
    if (value['revision'] != member['subscription_revision'] or digest(value) != member['subscription_sha256']
            or value['selection'] != member['binding_refs']):
        raise NeedsRevalidation('source-changed')
    original, catalog, snapshot = sub._source(host, value)
    return value, original, catalog, snapshot


def configure_read_collection(root, collection_id, members, expected_revision, expected_sha256,
                              idempotency_key, enabled=True):
    from .local_operation_adapter import _LocalHost, _bounded_bytes
    from .exclusive_resource_platform import domain_lock, publish_record, replace_fence
    _validate_members(members)
    shape(idempotency_key, SCHEMA['properties']['idempotency_key'])
    if expected_sha256 is not None and (not isinstance(expected_sha256,str) or not re.fullmatch(r'[0-9a-f]{64}',expected_sha256)):
        raise OperationError('explicit collection predecessor digest required')
    if type(expected_revision) is not int or expected_revision < 0 or type(enabled) is not bool:
        raise OperationError('explicit collection CAS required')
    host = _LocalHost(root)  # No issuer creation or grant issuance.
    path = _path(root, collection_id)
    sub._create_history_directory(path.parent)
    with domain_lock(path.with_suffix('.lock')):
        # _read checks lock existence only for unresolved filesystem entries;
        # the OS lock is held by this writer and does not become a read capability.
        old = _read(host, collection_id) if path.exists() else None
        intent = dict(collection_id=collection_id, members=members, enabled=enabled, idempotency_key=idempotency_key)
        if old and old['idempotency_key'] == idempotency_key:
            if any(old[k] != v for k, v in intent.items()):
                raise OperationError('collection idempotency conflict')
            return dict(status='configured' if old['enabled'] else 'disabled', revision=old['revision'],
                        sha256=digest(old), writes_performed=False, execution_capability=False)
        if old:
            for revision in range(1, old['revision']):
                prior = _document(host, path.with_suffix('.history') / f'{revision:010d}.json')
                if prior['idempotency_key'] == idempotency_key:
                    raise OperationError('collection idempotency key belongs to historical configuration; inspect current state')
        if (expected_revision != (old['revision'] if old else 0)
                or expected_sha256 != (digest(old) if old else None) or old and not old['enabled']):
            raise NeedsRevalidation('collection CAS changed or disabled')
        if expected_revision >= 33:
            raise OperationError('collection update bound')
        disabling = not enabled and old is not None and members == old['members']
        if not enabled and not disabling:
            raise OperationError('disable requires the exact existing collection members')
        sources = [] if disabling else [_member(host, member) for member in members]
        projects = {old['project_ref']} if disabling else {x[1]['project_ref'] for x in sources}
        if len(projects) != 1:
            raise OperationError('collection sources must belong to one project')
        value = dict(schema_version=1, format='read-source-collection-v1', **intent,
            revision=expected_revision + 1, previous_sha256=expected_sha256, project_ref=next(iter(projects)),
            identity=sub._identity(host), created_at=sub._now().isoformat(), issuer_key_id=host.issuer.key_id)
        value['signature'] = host.issuer.sign(value)
        shape(value, SCHEMA)
        if len(canonical(value)) > 128 * 1024:
            raise OperationError('collection configuration byte bound')
        for member, before in zip(members, sources):
            if _member(host, member) != before:
                raise NeedsRevalidation('collection source raced')
        try:
            if old:
                history = path.with_suffix('.history')
                sub._create_history_directory(history)
                publish_record(history / f'{old["revision"]:010d}.json', _bounded_bytes(path))
                if _document(host, path) != old:
                    raise NeedsRevalidation('collection publication raced')
                replace_fence(path, canonical(value))
            else:
                publish_record(path, canonical(value))
            if _read(host, collection_id) != value:
                raise NeedsRevalidation('collection publication unconfirmed')
        except (OSError, ValueError, KeyboardInterrupt):
            return dict(status='indeterminate', writes_performed=None, execution_capability=False)
    return dict(status='configured' if enabled else 'disabled', revision=value['revision'], sha256=digest(value),
                writes_performed=True, execution_capability=False)


def inspect_read_collection(root, collection_id='active'):
    from .local_operation_adapter import _LocalHost
    try:
        path = _path(root, collection_id)
        if not os.path.lexists(path):
            return dict(status='not-configured', execution_capability=False)
        value = _read(_LocalHost(root), collection_id)
        return dict(status='configured' if value['enabled'] else 'disabled', id=collection_id,
                    revision=value['revision'], sha256=digest(value), members=value['members'], execution_capability=False)
    except (OSError, ValueError, KeyError, TypeError):
        return dict(status='unavailable', execution_capability=False)


def select_read_source(root, *, one_shot_reader=None, collection_id=None):
    """Public selector: explicit one-shot wins; configured broken active never falls back."""
    if one_shot_reader is not None:
        return one_shot_reader
    chosen = collection_id or 'active'
    if collection_id is not None or selected_read_collection_id(root) is not None:
        return ReadSourceCollectionReader(root, chosen)
    return sub.SubscriptionReader(root)


def selected_read_collection_id(project_root):
    """Presence selects active explicitly; malformed/disabled is still selected."""
    path = _path(project_root, 'active')
    return 'active' if any(os.path.lexists(p) for p in (path, path.with_suffix('.history'), path.with_suffix('.lock'))) else None


def _ledger_stamp(host):
    from .local_operation_adapter import _entries, _file_identity
    result = []
    for directory in (host.store / 'events', host.store / 'receipts'):
        if not directory.exists():
            result.append((directory.name, None))
            continue
        entries = _entries(directory, 512)
        result.append((directory.name, _file_identity(directory), sorted(
            (p.name, p.stat().st_size, p.stat().st_mtime_ns, _file_identity(p)) for p in entries)))
    return digest(result)


class ReadSourceCollectionReader:
    """No spawned threads. Slow refresh never owns the HTTP/publication lock."""
    def __init__(self, project_root, collection_id='active', *, max_sources=16, max_bindings=32, max_output_bytes=MAX_OUTPUT_BYTES):
        if (max_sources, max_bindings, max_output_bytes) != (MAX_SOURCES, MAX_BINDINGS, MAX_OUTPUT_BYTES):
            raise OperationError('reader limits are fixed by the project contract')
        self.root, self.collection_id = Path(project_root), collection_id
        self._readers, self._completed, self._prepared = {}, {}, {}
        self._proof_rows = {}
        self._proof_retry_at = {}
        self._next = 0
        self._proof_next = 0
        self._refresh_lock = threading.Lock()
        self._published = None
        self._configuration = None
        self._members = []
        self._consumer_prepared = None

    def _load(self):
        from .local_operation_adapter import _LocalHost
        host = _LocalHost(self.root)
        config = _read(host, self.collection_id)
        if not config['enabled']:
            raise NeedsRevalidation('collection-disabled')
        return host, config

    def query(self, *, budget_ms=60000):
        return self.refresh(budget_ms=budget_ms, prepare_plans=False)['snapshot']

    def refresh(self, *, budget_ms=60000, prepare_plans=True, consumer_domain_path=None):
        if type(budget_ms) is not int or not 0 < budget_ms <= 60000:
            raise OperationError('invalid shared refresh budget')
        if not self._refresh_lock.acquire(blocking=False):
            return self._failure('refresh-in-progress')
        deadline = time.monotonic() + budget_ms / 1000
        try:
            host, config = self._load()
            self._consumer_prepared = None
            config_hash = digest(config)
            if self._configuration != config_hash:
                self._completed.clear()
                self._prepared.clear()
                self._proof_rows.clear()
                self._proof_retry_at.clear()
                self._next = 0
                self._proof_next = 0
                self._configuration = config_hash
            members = config['members']
            self._members = copy.deepcopy(members)
            self._readers = {slot: reader for slot, reader in self._readers.items()
                             if slot in {m['slot_id'] for m in members}}
            rows = {}
            count = len(members)
            for offset in range(count):
                index = (self._next + offset) % count
                member = members[index]
                slot = member['slot_id']
                if time.monotonic() >= deadline:
                    self._next = index
                    break
                row = self._row(member)
                try:
                    value, original, _, _ = _member(host, member)
                    if original['project_ref'] != config['project_ref']:
                        raise NeedsRevalidation('source-project-changed')
                    reader = self._readers.setdefault(slot, sub.SubscriptionReader(self.root, _slot(slot)))
                    cached = self._completed.get(slot)
                    if cached and cached[1] == _ledger_stamp(host) and reader.check_current():
                        rows[slot] = copy.deepcopy(cached[0])
                        continue
                    before_query = _ledger_stamp(host)
                    response = reader.query()
                    if response.get('status') != 'ready' or response.get('fresh') is not True:
                        raise NeedsRevalidation('source-unavailable')
                    after_query = _ledger_stamp(host)
                    if before_query != after_query:
                        raise NeedsRevalidation('source-ledger-changed-during-query')
                    row.update(status='ready', fresh=True, reasons=[],
                        ledger_id=digest([original['project_ref'], value['identity']['common'], value['identity']['store']]),
                        cursor=response['snapshot']['cursor'], snapshot=response['snapshot'],
                        intent_revision=response['snapshot'].get('intent_revision'),
                        pending_operation_count=len(response['snapshot'].get('pending_operations', [])))
                    self._completed[slot] = (copy.deepcopy(row), after_query)
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    detail = str(exc)
                    status = next((kind for kind in ('disabled', 'revoked', 'expired', 'source-changed') if kind in detail), 'unavailable')
                    row.update(status=status, reasons=['source-' + status])
                    self._completed.pop(slot, None)
                rows[slot] = row
            else:
                self._next = (self._next + 1) % count
            # Retain every configured member. Reuse only observations whose
            # actual source AND ledger are revalidated in this command, not TTL.
            stamp = _ledger_stamp(host)
            for member in members:
                slot = member['slot_id']
                if slot not in rows:
                    rows[slot] = self._row(member)
                    cached = self._completed.get(slot)
                    if cached and cached[1] == stamp and time.monotonic() < deadline:
                        try:
                            _member(host, member)
                            if self._readers[slot].check_current():
                                rows[slot] = copy.deepcopy(cached[0])
                        except (OSError, ValueError):
                            pass
            ordered = [rows[x['slot_id']] for x in members]
            for row in ordered:
                cached = self._completed.get(row['slot_id'])
                if row['fresh'] and (cached is None or cached[1] != stamp):
                    row.update(status='checking', fresh=False, snapshot=None, reasons=['ledger-changed-after-query'])
            keys = {digest([r['slot_id'], r['subscription'], r['cursor']]) for r in ordered if r['fresh']}
            self._prepared = {key: value for key, value in self._prepared.items() if key in keys}
            self._proof_rows = {key: value for key, value in self._proof_rows.items() if key in keys}
            self._proof_retry_at = {key: value for key, value in self._proof_retry_at.items() if key in keys}
            snapshot = self._compose(config, ordered)
            token = digest(snapshot)
            snapshot['snapshot_token'] = token
            bundle = dict(snapshot=snapshot, currentness=dict(snapshot_token=token, status='checking', fresh=False,
                collection_current=True, sources=[], reasons=['not-revalidated']),
                plan_proofs=dict(snapshot_token=token, status='unavailable', sources=[]), consumer_proof=None,
                budget_exhausted=time.monotonic() >= deadline)
            # Build proofs on the same background deadline. Never hold a
            # publication lock around either a member query or a Git prepare.
            if prepare_plans and time.monotonic() < deadline:
                bundle['plan_proofs'] = self._plan_proofs(bundle, deadline, prepare=True)
            if consumer_domain_path and time.monotonic() < deadline:
                bundle['consumer_proof'] = self._consumer_proof(bundle, consumer_domain_path, deadline)
            if digest(_read(host, self.collection_id)) != config_hash:
                raise NeedsRevalidation('collection-changed-during-refresh')
            bundle['budget_exhausted'] = time.monotonic() >= deadline
            if len(canonical(bundle)) > MAX_OUTPUT_BYTES:
                return self._failure('output-budget-exceeded')
            # Validate the candidate before publishing it. HTTP never sees a
            # temporary ready snapshot awaiting its final source checks.
            prepared_by_slot = {r['slot_id']: self._prepared.get(digest([r['slot_id'], r['subscription'], r['cursor']]))
                                for r in ordered}
            candidate = (bundle, config_hash, stamp, prepared_by_slot, self._consumer_prepared)
            currentness = self._check_candidate(candidate, min(deadline, time.monotonic() + 8))
            if not currentness['fresh']:
                current_slots = {r['slot_id'] for r in currentness['sources'] if r['current']}
                for row in ordered:
                    if row['fresh'] and row['slot_id'] not in current_slots:
                        row.update(status='checking', fresh=False, snapshot=None,
                                   reasons=['source-currentness-unverified'])
                bundle['snapshot'] = self._compose(config, ordered)
                if not currentness['collection_current']:
                    bundle['snapshot'].update(status='unavailable', fresh=False, snapshot=None)
                bundle['consumer_proof'] = None
            token = digest(bundle['snapshot'])
            bundle['snapshot']['snapshot_token'] = token
            currentness['snapshot_token'] = token
            bundle['currentness'] = currentness
            bundle['plan_proofs']['snapshot_token'] = token
            for row in bundle['snapshot']['sources']:
                proof = next((p for p in bundle['plan_proofs']['sources'] if p['slot_id'] == row['slot_id']), None)
                if proof and not row['fresh']:
                    self._clear_proof(proof, 'source-currentness-unverified')
                row['proof'] = copy.deepcopy(proof) if row['fresh'] else None
            if bundle['plan_proofs']['sources']:
                bundle['plan_proofs']['status'] = ('ready' if all(p['status']=='ready' for p in bundle['plan_proofs']['sources']) else 'partial')
            if bundle['consumer_proof'] is not None:
                bundle['consumer_proof']['snapshot_token'] = token
            bundle['budget_exhausted'] = time.monotonic() >= deadline
            if len(canonical(bundle)) > MAX_OUTPUT_BYTES:
                return self._failure('output-budget-exceeded')
            self._published = (copy.deepcopy(bundle), config_hash, stamp, prepared_by_slot, self._consumer_prepared)
            return bundle
        except (OSError, ValueError, KeyError, TypeError):
            return self._failure('collection-unavailable')
        finally:
            self._refresh_lock.release()

    @staticmethod
    def _row(member):
        return dict(slot_id=member['slot_id'], status='checking', fresh=False, reasons=['total-budget-exhausted'],
            subscription=dict(revision=member['subscription_revision'], sha256=member['subscription_sha256']),
            selection=dict(binding_refs=copy.deepcopy(member['binding_refs'])), ledger_id=None, cursor=None,
            intent_revision=None, pending_operation_count=None, snapshot=None, proof=None)

    def _compose(self, config, rows):
        ready = [row for row in rows if row['status'] == 'ready' and row['fresh']]
        common = (len(ready) == len(rows) and len({digest([r['ledger_id'], r['cursor']]) for r in ready}) == 1
                  and all(not r['pending_operation_count'] for r in ready))
        merged = None
        if common:
            events = {}
            for row in ready:
                for event in row['snapshot']['events']:
                    identity = event['operation_id']
                    if identity in events and events[identity] != event:
                        raise NeedsRevalidation('ledger-event-conflict')
                    events[identity] = event
            merged = {**ready[0]['snapshot'], 'events': sorted(events.values(), key=lambda x: x['revision']),
                'packages': [p for row in ready for p in row['snapshot']['packages']],
                'history': [p for row in ready for p in row['snapshot']['history']],
                'relations': [], 'relation_scope': 'collection-exact-bindings'}
        return dict(schema_version=1, kind='operation-read-collection',
            status='ready' if len(ready) == len(rows) else 'partial' if ready else 'unavailable',
            fresh=len(ready) == len(rows), collection=dict(id=config['collection_id'], revision=config['revision'], sha256=digest(config)),
            sources=rows, consistency=dict(status='common-prefix' if common else 'independent',
                ledger_id=ready[0]['ledger_id'] if common else None, common_cursor=ready[0]['cursor'] if common else None, reasons=[]),
            snapshot=merged, consumer_completeness='eligible-for-domain-check' if common else 'unknown',
            limits=dict(max_sources=16, max_bindings=32, max_output_bytes=MAX_OUTPUT_BYTES),
            execution_capability=False, git_calls=0, model_calls=0, writes_performed=False)

    def _failure(self, reason):
        token = digest([self.collection_id, reason])
        rows = []
        known = (self._published[0]['snapshot'].get('sources', []) if self._published
                 else [self._row(member) for member in self._members])
        if reason != 'refresh-in-progress':
            self._published = None
        if known:
            for source in known:
                row = copy.deepcopy(source)
                row.update(status='unavailable', fresh=False, snapshot=None, proof=None, reasons=[reason])
                rows.append(row)
        return dict(snapshot=dict(schema_version=1, kind='operation-read-collection', snapshot_token=token,
            status='unavailable', fresh=False, sources=rows, snapshot=None, reasons=[reason], execution_capability=False,
            collection=dict(id=self.collection_id, revision=None, sha256=None),
            consistency=dict(status='independent', ledger_id=None, common_cursor=None, reasons=[reason]),
            consumer_completeness='unknown', limits=dict(max_sources=16,max_bindings=32,max_output_bytes=MAX_OUTPUT_BYTES),
            git_calls=0, model_calls=0, writes_performed=False),
            currentness=dict(snapshot_token=token, status='unavailable', fresh=False, collection_current=False,
                sources=[dict(slot_id=r['slot_id'],current=False,status='unavailable',reasons=[reason]) for r in rows], reasons=[reason]),
            plan_proofs=dict(snapshot_token=token, status='unavailable', sources=[]), consumer_proof=None, budget_exhausted=False)

    def check_current(self, *, snapshot_token=None, budget_ms=8000):
        if type(budget_ms) is not int or not 0 < budget_ms <= 8000:
            raise OperationError('invalid shared currentness budget')
        published = self._published
        if published is None:
            return dict(snapshot_token=None, status='unavailable', fresh=False, collection_current=False, sources=[], reasons=['no-snapshot'])
        if snapshot_token is not None and snapshot_token != published[0]['snapshot']['snapshot_token']:
            return self._invalidate_currentness(dict(snapshot_token=snapshot_token, sources=[
                dict(slot_id=r['slot_id']) for r in published[0]['snapshot']['sources']]), 'snapshot-token-changed')
        result = self._check_candidate(published, time.monotonic() + budget_ms / 1000)
        if self._published is not published:
            self._invalidate_currentness(result, 'publication-changed')
        return result

    @staticmethod
    def _invalidate_currentness(result, reason):
        """A global fence failure revokes every row, not only the aggregate."""
        result.update(status='stale', fresh=False, collection_current=False, reasons=[reason])
        for row in result['sources']:
            row.update(current=False, status='stale', reasons=[reason])
        return result

    @staticmethod
    def _clear_proof(row, reason):
        row.update(status='unavailable', bindings={}, reasons=[reason], proof=None,
                   authority_sha=None, source_fingerprint=None, prepared_operation_cursor=None, evidence_kind=None)
        return row

    def _check_candidate(self, published, deadline):
        bundle, config_hash, stamp, prepared_by_slot, prepared_consumer = published
        token = bundle['snapshot']['snapshot_token']
        rows = [dict(slot_id=r['slot_id'], current=False, status='checking', reasons=['source-currentness-unverified'])
                for r in bundle['snapshot']['sources']]
        result = dict(snapshot_token=token, status='checking', fresh=False, collection_current=False,
                      sources=rows, reasons=['currentness-needs-revalidation'])
        try:
            from .operation_consumer_sources import check_binding_plans_current, check_consumer_domain_current
            host, config = self._load()
            config_current = digest(config) == config_hash
            ledger_current = _ledger_stamp(host) == stamp
            members = {m['slot_id']:m for m in config['members']}
            proofs = {p['slot_id']:p for p in bundle['plan_proofs']['sources']}
            for row, observed in zip(rows, bundle['snapshot']['sources']):
                slot = row['slot_id']
                current = False
                if (time.monotonic() < deadline and config_current and ledger_current
                        and slot in members and observed['fresh']):
                    try:
                        _member(host, members[slot])
                        reader = self._readers.get(slot)
                        current = reader is not None and reader.check_current() and time.monotonic() < deadline
                        # Check each healthy source's own proof even when another
                        # member is revoked or unavailable. Never share one good flag.
                        if current and slot in proofs:
                            prepared = prepared_by_slot.get(slot)
                            current = (proofs[slot]['status'] == 'ready' and prepared is not None
                                       and check_binding_plans_current(prepared) and time.monotonic() < deadline)
                    except (OSError, ValueError, KeyError, TypeError):
                        current = False
                row.update(current=current, status='ready' if current else 'checking',
                           reasons=[] if current else ['source-or-plan-currentness-unverified'])
            consumer_current = True
            if prepared_consumer is not None:
                consumer_current = time.monotonic() < deadline and check_consumer_domain_current(prepared_consumer)
            # Evaluate global fences independently of failed members/consumer;
            # a short-circuited aggregate must never skip these final checks.
            if time.monotonic() >= deadline:
                return self._invalidate_currentness(result, 'currentness-budget-exhausted')
            final_config_current = digest(_read(host, self.collection_id)) == config_hash
            final_ledger_current = _ledger_stamp(host) == stamp
            if not (config_current and ledger_current and final_config_current and final_ledger_current):
                return self._invalidate_currentness(result, 'collection-or-ledger-changed')
            if time.monotonic() >= deadline:
                return self._invalidate_currentness(result, 'currentness-budget-exhausted')
            good = config_current and ledger_current and bool(rows) and all(x['current'] for x in rows)
            good = good and consumer_current
            result.update(status='ready' if good else 'checking', fresh=good, collection_current=True,
                          reasons=[] if good else ['currentness-needs-revalidation'])
            return result
        except (OSError, ValueError, KeyError, TypeError):
            return self._invalidate_currentness(result, 'collection-currentness-unavailable')

    def _plan_proofs(self, bundle, deadline, *, prepare):
        from . import operation_consumer_sources as consumers
        rows = {}
        sources = bundle['snapshot']['sources']
        count = len(sources)
        order = [(self._proof_next + offset) % count for offset in range(count)]
        last_attempted = None
        for index in order:
            source = sources[index]
            row = {k: copy.deepcopy(source[k]) for k in ('slot_id', 'ledger_id', 'cursor')}
            row.update(subscription_revision=source['subscription']['revision'], subscription_sha256=source['subscription']['sha256'])
            row.update(status='unavailable', reasons=['proof-unavailable'], bindings={})
            key = digest([source['slot_id'], source['subscription'], source['cursor']])
            if source['fresh'] and self._proof_retry_at.get(key, 0) <= time.monotonic() < deadline:
                last_attempted = index
                failed = False
                try:
                    context = self._readers[source['slot_id']]._read_context()
                    if key in self._prepared and not consumers.check_binding_plans_current(self._prepared[key]):
                        self._prepared.pop(key)
                        self._proof_rows.pop(key, None)
                    if key in self._proof_rows and key in self._prepared:
                        rows[source['slot_id']] = copy.deepcopy(self._proof_rows[key])
                        continue
                    if prepare and key not in self._prepared:
                        from .local_operation_adapter import git_read_budget
                        with git_read_budget(deadline):
                            self._prepared[key] = consumers.prepare_binding_plans(self.root, read_context=context)
                    if key in self._prepared and time.monotonic() < deadline:
                        proof = consumers.query_binding_plans(self._prepared[key], context)
                        allowed = set(source['selection']['binding_refs'])
                        row.update(status=proof['status'], reasons=[] if proof['status'] == 'ready' else ['plan-proof-unverified'],
                                   bindings={k: v for k, v in proof.get('bindings', {}).items() if k in allowed})
                        # Keep actual Core provenance, not a Graph-made proof wrapper.
                        row.update({k:copy.deepcopy(proof.get(k)) for k in
                                    ('authority_sha','source_fingerprint','prepared_operation_cursor','evidence_kind')})
                        row['proof'] = {**copy.deepcopy(proof), 'bindings':copy.deepcopy(row['bindings'])}
                        failed = row['status'] != 'ready'
                        if row['status'] == 'ready':
                            self._proof_rows[key] = copy.deepcopy(row)
                            self._proof_retry_at.pop(key, None)
                except (OSError, ValueError, KeyError, TypeError):
                    failed = True
                if failed:
                    # Even a failure just before the deadline can leave too little
                    # time for the final currentness fence. Every actual failure
                    # yields a bounded retry window; no positive result is cached.
                    self._proof_retry_at[key] = time.monotonic() + 60
            rows[source['slot_id']] = row
        # After a failed attempt consumes the deadline, start AFTER that source.
        # The failed member stays visible but cannot monopolize every refresh.
        if last_attempted is not None:
            self._proof_next = (last_attempted + 1) % count
        ordered = [rows[source['slot_id']] for source in sources]
        return dict(snapshot_token=bundle['snapshot']['snapshot_token'],
                    status='ready' if ordered and all(x['status'] == 'ready' for x in ordered) else 'partial', sources=ordered)

    def prepare_plan_proofs(self, *, budget_ms=60000):
        return self.refresh(budget_ms=budget_ms, prepare_plans=True)['plan_proofs']

    def query_plan_proofs(self, *, snapshot_token=None, budget_ms=8000):
        published = self._published
        if not published:
            return dict(snapshot_token=snapshot_token,status='unavailable',sources=[])
        current = self.check_current(snapshot_token=snapshot_token,budget_ms=budget_ms)
        if self._published is not published:
            self._invalidate_currentness(current, 'publication-changed')
        qualified = {r['slot_id'] for r in current['sources'] if r['current']}
        prior = {r['slot_id']:r for r in published[0]['plan_proofs']['sources']}
        rows = []
        for source in published[0]['snapshot']['sources']:
            slot = source['slot_id']
            row = copy.deepcopy(prior.get(slot, dict(slot_id=slot,
                subscription_revision=source['subscription']['revision'], subscription_sha256=source['subscription']['sha256'],
                ledger_id=source['ledger_id'],cursor=source['cursor'],status='unavailable',bindings={},reasons=['proof-unavailable'])))
            if slot not in qualified or not current['collection_current'] or row['status'] != 'ready':
                self._clear_proof(row, 'source-or-plan-currentness-unverified')
            rows.append(row)
        ready = sum(r['status']=='ready' for r in rows)
        return dict(snapshot_token=snapshot_token or published[0]['snapshot']['snapshot_token'],
                    status='ready' if ready==len(rows) and rows else 'partial' if ready else 'unavailable',sources=rows)

    def _consumer_proof(self, bundle, domain_path, deadline):
        from . import operation_consumer_sources as consumers
        if bundle['snapshot']['consistency']['status'] != 'common-prefix':
            return dict(status='unknown', completeness='unknown', reason_codes=['collection-prefix-unverified'])
        sources = bundle['snapshot']['sources']
        contexts = [self._readers[row['slot_id']]._read_context() for row in sources]
        selection = {ref for row in sources for ref in row['selection']['binding_refs']}
        capability = ReadCollectionContext()
        _COLLECTION_CONTEXTS[capability] = dict(root=self.root.absolute(), contexts=contexts,
            binding_refs=selection, expected_cursor=bundle['snapshot']['consistency']['common_cursor'])
        from .local_operation_adapter import git_read_budget
        with git_read_budget(deadline):
            return consumers.collection_consumer_proof(self.root, domain_path, read_context=capability,
                retain_prepared=lambda value: setattr(self, '_consumer_prepared', value))

    def prepare_consumer_proof(self, domain_path, *, budget_ms=60000):
        return self.refresh(budget_ms=budget_ms, consumer_domain_path=domain_path)['consumer_proof']

    def query_consumer_proof(self, *, snapshot_token=None, budget_ms=8000):
        published = self._published
        if not published or not self.check_current(snapshot_token=snapshot_token,budget_ms=budget_ms)['fresh'] or self._published is not published:
            return dict(snapshot_token=snapshot_token or (published[0]['snapshot']['snapshot_token'] if published else None),
                        status='unknown', completeness='unknown', reason_codes=['collection-currentness-unverified'])
        return copy.deepcopy(published[0]['consumer_proof'])
