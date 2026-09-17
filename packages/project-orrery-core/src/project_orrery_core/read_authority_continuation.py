"""Explicit, author-approved read-only continuity across whitelist-only anchor additions."""
from __future__ import annotations

import hashlib
import json
import os
import re
from contextlib import ExitStack
from pathlib import Path

from .operation_context import OperationError, NeedsRevalidation, canonical, digest, read_json, shape
from .schema import _read_schema

SCHEMA = _read_schema('read-authority-continuation-v1.json')
MAX_CONTINUATIONS = 16


def _directory(host):
    return host.common / 'orrery/read-authority-continuations-v1'


def _preserved(value, original, catalog):
    return dict(source_context_ref=original['context_id'], source_sha256=digest(original),
                catalog_sha256=digest(catalog), grant_sha256=original['grant_sha256'],
                policy_sha256=original['policy_sha256'], subscription_revision=value['revision'],
                subscription_sha256=digest(value), binding_refs=value['selection'])


def validate_anchor_addition(old, new):
    from .local_operation_adapter import _schema_shape, _relative
    _schema_shape(old, _read_schema('task-operation-authority-anchor-v1.json'))
    _schema_shape(new, _read_schema('task-operation-authority-anchor-v1.json'))
    for path in new['review_policy_paths']:
        _relative(path)
    changed = {'revision', 'review_policy_paths'}
    if (old['status'] != 'active' or new['status'] != 'active' or new['revision'] != old['revision'] + 1
            or {k: v for k, v in old.items() if k not in changed} != {k: v for k, v in new.items() if k not in changed}
            or not set(old['review_policy_paths']) < set(new['review_policy_paths'])):
        raise OperationError('continuation only permits strict whitelist addition, never identity or rights replacement')


def _records(host):
    from .local_operation_adapter import _entries, _verify, _private_permissions
    directory = _directory(host)
    if not directory.exists():
        return []
    _private_permissions(directory, directory=True)
    records = []
    for path in _entries(directory, MAX_CONTINUATIONS + 1):
        if path.name == '.writer.lock':
            from .exclusive_resource_platform import checked_stat
            checked_stat(path)
            continue  # Persistent kernel-lock file is not an unfinished receipt.
        if not re.fullmatch(r'[0-9a-f]{64}\.json', path.name):
            raise NeedsRevalidation('unexpected continuation entry')
        _private_permissions(path, directory=False)
        record = _verify(host.issuer, read_json(path), schema=SCHEMA, hash_field='record_sha256')
        if path.name != digest(record['continuation_id']) + '.json':
            raise NeedsRevalidation('continuation identity redirected')
        records.append(record)
    if len(records) > MAX_CONTINUATIONS:
        raise NeedsRevalidation('continuation history bound')
    return records


def _new_anchor(path):
    from .local_operation_adapter import _bounded_bytes
    from .feedback_coverage import _no_duplicates
    raw = _bounded_bytes(Path(path).absolute())
    return raw, json.loads(raw, object_pairs_hook=_no_duplicates)


def _selected_sources(host, slot_ids, actor_ref, host_ref):
    from . import read_subscription as sub
    if (not isinstance(slot_ids, list) or not 1 <= len(slot_ids) <= 32
            or any(x is not None and not isinstance(x, str) for x in slot_ids)
            or len(set(slot_ids)) != len(slot_ids)):
        raise OperationError('explicit bounded preserved subscriptions required')
    preserved = []
    for slot in slot_ids:
        value = sub._read(host, slot)
        original, catalog, _ = sub._source(host, value)
        if (original['actor_ref'], original['host_ref']) != (actor_ref, host_ref):
            raise OperationError('preservation requires exact source owner')
        if os.path.lexists(host.issuer.directory / ('revoked-' + digest(original['context_id']))):
            raise NeedsRevalidation('preserved source revoked')
        preserved.append(_preserved(value, original, catalog))
    return preserved


def _approval(continuation_id, actor_ref, host_ref, old_hash, old_revision, new_hash, new_revision, preserved):
    value = dict(continuation_id=continuation_id, member_id=actor_ref, host_id=host_ref,
        old_anchor_sha256=old_hash, old_anchor_revision=old_revision,
        new_anchor_sha256=new_hash, new_anchor_revision=new_revision, preserved_sources=preserved)
    rule = _read_schema('task-operation-authorization-v2.json')['properties']['read_authority_continuations']['items']
    shape(value, rule)
    return value


def _approved_policy(host, old, source, approval, author_sha):
    from . import local_operation_adapter as local
    if source['author_sha'] != author_sha:
        raise NeedsRevalidation('continuation author changed')
    local._git(host.root, 'merge-base', '--is-ancestor', old['minimum_authority_sha'], author_sha)
    highwater = local._highwater(host.common, host.issuer)
    if highwater:
        local._git(host.root, 'merge-base', '--is-ancestor', highwater['author_source']['author_sha'], author_sha)
    raw = local._author_blob(host.root, source, old['authorization_path'])
    policy = local._annotation(raw, '<!-- orrery:operation-authorizations:v2 -->',
                               _read_schema('task-operation-authorization-v2.json'))
    if (policy['status'] != 'active' or policy['project_ref'] != old['project_ref']
            or policy.get('read_authority_continuations', []).count(approval) != 1):
        raise OperationError('independent author did not approve exact continuation')
    return policy


def inspect_authority_continuation(root, *, continuation_id, new_anchor_path, actor_ref, host_ref, slot_ids):
    """Collect unapproved material only: no issuer creation, signing or publication."""
    from . import local_operation_adapter as local
    host = local._LocalHost(root)  # Existing issuer only; never create=True.
    old, source = local._anchor(host.common)
    raw, new = _new_anchor(new_anchor_path)
    validate_anchor_addition(old, new)
    preserved = _selected_sources(host, slot_ids, actor_ref, host_ref)
    approval = _approval(continuation_id, actor_ref, host_ref, source['anchor_sha256'], old['revision'],
                         hashlib.sha256(raw).hexdigest(), new['revision'], preserved)
    if local._anchor(host.common) != (old, source):
        raise NeedsRevalidation('anchor changed during material inspection')
    return dict(status='awaiting-author-approval', approval=approval, material_sha256=digest(approval),
                writes_performed=False, execution_capability=False)


def apply_authority_continuation(root, *, continuation_id, receipt_sha256, author_sha,
        expected_old_anchor_sha256, expected_old_anchor_revision, new_anchor_path,
        new_anchor_sha256, actor_ref, host_ref, slot_ids, apply=False):
    """Apply one published author-approved receipt; apply=False is a readback/preview."""
    from . import local_operation_adapter as local, read_subscription as sub
    from .exclusive_resource_platform import domain_lock, publish_record, apply_file, snapshot
    if type(apply) is not bool or type(expected_old_anchor_revision) is not int:
        raise OperationError('explicit apply boolean and integer expected revision required')
    for value in (receipt_sha256, expected_old_anchor_sha256, new_anchor_sha256):
        if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{64}', value):
            raise OperationError('exact SHA256 required')
    host = local._LocalHost(root)
    new_raw, new = _new_anchor(new_anchor_path)
    if hashlib.sha256(new_raw).hexdigest() != new_anchor_sha256:
        raise NeedsRevalidation('new anchor file changed')
    backup_dir = host.common / 'orrery/read-authority-anchor-backups-v1'
    backup = backup_dir / (expected_old_anchor_sha256 + '.json')
    readback = dict(continuation_id=continuation_id, receipt_sha256=receipt_sha256,
                   old_anchor_sha256=expected_old_anchor_sha256, new_anchor_sha256=new_anchor_sha256)

    def verify():
        rows = [r for r in _records(host) if r['continuation_id'] == continuation_id]
        if len(rows) != 1 or digest(rows[0]) != receipt_sha256:
            raise NeedsRevalidation('exact published receipt required')
        receipt = rows[0]
        current, source = local._anchor(host.common)
        already = (source['anchor_sha256'] == new_anchor_sha256 and current == new)
        if not already and (source['anchor_sha256'] != expected_old_anchor_sha256
                            or current['revision'] != expected_old_anchor_revision):
            raise NeedsRevalidation('old anchor CAS changed')
        old_raw = local._bounded_bytes(backup if already else host.common / local.ANCHOR_REF)
        if hashlib.sha256(old_raw).hexdigest() != expected_old_anchor_sha256:
            raise NeedsRevalidation('old anchor backup/content changed')
        from .feedback_coverage import _no_duplicates
        old = json.loads(old_raw, object_pairs_hook=_no_duplicates)
        validate_anchor_addition(old, new)
        if old['revision'] != expected_old_anchor_revision:
            raise NeedsRevalidation('old anchor revision changed')
        preserved = _selected_sources(host, slot_ids, actor_ref, host_ref)
        approval = _approval(continuation_id, actor_ref, host_ref, expected_old_anchor_sha256,
                             old['revision'], new_anchor_sha256, new['revision'], preserved)
        expected = dict(project_ref=old['project_ref'], identity=sub._identity(host), anchor_id=old['anchor_id'],
            anchor_ref=local.ANCHOR_REF, author_ref=old['author_ref'], authorization_path=old['authorization_path'],
            old_anchor_revision=old['revision'], old_anchor_sha256=expected_old_anchor_sha256,
            new_anchor_revision=new['revision'], new_anchor_sha256=new_anchor_sha256,
            old_review_policy_paths=old['review_policy_paths'], new_review_policy_paths=new['review_policy_paths'],
            preserved_sources=preserved, author_sha=author_sha, policy_ref=old['authorization_path'],
            actor_ref=actor_ref, host_ref=host_ref)
        if any(receipt[k] != value for k, value in expected.items()):
            raise NeedsRevalidation('receipt identity, source or target changed')
        policy = _approved_policy(host, old, source, approval, author_sha)
        if receipt['policy_sha256'] != digest(policy):
            raise NeedsRevalidation('receipt author policy changed')
        fence = snapshot(host.common, local.ANCHOR_REF)
        if (fence['hash'] != source['anchor_sha256'] or local._anchor(host.common) != (current, source)
                or _new_anchor(new_anchor_path)[0] != new_raw):
            raise NeedsRevalidation('authority changed during apply verification')
        return already, old_raw, fence

    already, old_raw, fence = verify()
    if already or not apply:
        return dict(status='applied' if already else 'ready', writes_performed=False, readback=readback)
    # The receipt directory/lock must already exist from successful publication.
    with ExitStack() as stack:
        stack.enter_context(domain_lock(_directory(host) / '.writer.lock'))
        for slot in sorted(slot_ids, key=lambda x: '' if x is None else x):
            stack.enter_context(domain_lock(sub._paths(root, slot)[3]))
        already, old_raw, fence = verify()
        if already:
            return dict(status='applied', writes_performed=False, readback=readback)
        try:
            sub._create_history_directory(backup_dir)
            sub._publication_clear(backup_dir)
            if os.path.lexists(backup):
                if local._bounded_bytes(backup) != old_raw:
                    raise NeedsRevalidation('old anchor backup conflict')
            else:
                publish_record(backup, old_raw)
            # Revalidate all authority/source inputs after backup and immediately
            # before the platform's identity/hash-fenced atomic replacement.
            repeated = verify()
            if repeated != (False, old_raw, fence):
                raise NeedsRevalidation('anchor changed before replacement')
            apply_file(host.common, local.ANCHOR_REF, new_raw, fence)
            if not verify()[0]:
                raise NeedsRevalidation('anchor post-write verification failed')
        except (OSError, ValueError, KeyboardInterrupt):
            return dict(status='indeterminate', writes_performed=None, readback=readback)
    return dict(status='applied', writes_performed=True, readback=readback)


def prepare_authority_continuation(root, *, continuation_id, new_anchor_path, actor_ref, host_ref,
                                   author_sha, slot_ids, idempotency_key, apply=False):
    """No anchor mutation. Apply publishes only a checked preservation receipt."""
    if type(apply) is not bool:
        raise OperationError('continuation apply must be explicit boolean')
    from . import local_operation_adapter as local, read_subscription as sub
    from .exclusive_resource_platform import domain_lock, publish_record
    host = local._LocalHost(root)
    old, source = local._anchor(host.common)
    if source['author_sha'] != author_sha:
        raise NeedsRevalidation('continuation author changed')
    # A moved loose ref alone is not author authority. No high-water writes here.
    local._git(host.root, 'merge-base', '--is-ancestor', old['minimum_authority_sha'], author_sha)
    highwater = local._highwater(host.common, host.issuer)
    if highwater:
        local._git(host.root, 'merge-base', '--is-ancestor', highwater['author_source']['author_sha'], author_sha)
    new_raw = local._bounded_bytes(Path(new_anchor_path).absolute())
    from .feedback_coverage import _no_duplicates
    import json
    new = json.loads(new_raw, object_pairs_hook=_no_duplicates)
    validate_anchor_addition(old, new)
    new_hash = hashlib.sha256(new_raw).hexdigest()
    raw = local._author_blob(host.root, source, old['authorization_path'])
    policy = local._annotation(raw, '<!-- orrery:operation-authorizations:v2 -->',
                               _read_schema('task-operation-authorization-v2.json'))
    if policy['status'] != 'active' or policy['project_ref'] != old['project_ref']:
        raise OperationError('continuation author policy inactive')
    if not isinstance(slot_ids, list) or not 1 <= len(slot_ids) <= 32 or len(set(slot_ids)) != len(slot_ids):
        raise OperationError('explicit bounded preserved subscriptions required')
    preserved = []
    for slot in slot_ids:
        value = sub._read(host, slot)
        original, catalog, _ = sub._source(host, value)
        if (original['actor_ref'], original['host_ref']) != (actor_ref, host_ref):
            raise OperationError('preservation requires exact source owner')
        preserved.append(_preserved(value, original, catalog))
    approval = dict(continuation_id=continuation_id, member_id=actor_ref, host_id=host_ref,
                    old_anchor_sha256=source['anchor_sha256'], old_anchor_revision=old['revision'],
                    new_anchor_sha256=new_hash, new_anchor_revision=new['revision'], preserved_sources=preserved)
    if policy.get('read_authority_continuations', []).count(approval) != 1:
        raise OperationError('independent author did not approve exact continuation')
    material = dict(schema_version=1, format='read-authority-continuation-v1', continuation_id=continuation_id,
        idempotency_key=idempotency_key, project_ref=old['project_ref'], identity=sub._identity(host),
        anchor_id=old['anchor_id'], anchor_ref=local.ANCHOR_REF, author_ref=old['author_ref'],
        authorization_path=old['authorization_path'], old_anchor_revision=old['revision'],
        old_anchor_sha256=source['anchor_sha256'], new_anchor_revision=new['revision'], new_anchor_sha256=new_hash,
        old_review_policy_paths=old['review_policy_paths'], new_review_policy_paths=new['review_policy_paths'],
        preserved_sources=preserved, author_sha=author_sha, policy_ref=old['authorization_path'],
        policy_sha256=digest(policy), actor_ref=actor_ref, host_ref=host_ref, created_at=sub._now().isoformat())
    receipt = local._seal(host.issuer, material, schema=SCHEMA, hash_field='record_sha256')
    previous = _records(host)
    for row in previous:
        if row['continuation_id'] == continuation_id or row['idempotency_key'] == idempotency_key:
            ignored = {'created_at', 'record_sha256', 'signature'}
            if {k: v for k, v in row.items() if k not in ignored} != {k: v for k, v in receipt.items() if k not in ignored}:
                raise OperationError('continuation idempotency conflict')
            return dict(status='preserved', receipt_sha256=digest(row), writes_performed=False)
    if len(previous) >= MAX_CONTINUATIONS:
        raise OperationError('continuation count bound')
    if not apply:
        return dict(status='prepared', receipt_sha256=digest(receipt), writes_performed=False)
    directory = _directory(host)
    sub._create_history_directory(directory)
    with domain_lock(directory / '.writer.lock'):
        # No recursive _records under our own publication lock.
        if local._anchor(host.common) != (old, source):
            raise NeedsRevalidation('anchor changed before preservation')
        if _records(host) != previous:
            raise NeedsRevalidation('continuation history changed')
        for slot, expected in zip(slot_ids, preserved):
            value = sub._read(host, slot)
            original, catalog = host.archive.load(value['source_context_ref'])
            if os.path.lexists(host.issuer.directory / ('revoked-' + digest(original['context_id']))):
                raise NeedsRevalidation('preserved source revoked before publication')
            if _preserved(value, original, catalog) != expected:
                raise NeedsRevalidation('subscription changed before preservation')
        path = directory / (digest(continuation_id) + '.json')
        if os.path.lexists(path):
            raise NeedsRevalidation('continuation raced; inspect before retry')
        try:
            publish_record(path, canonical(receipt))
        except (OSError, ValueError, KeyboardInterrupt):
            return dict(status='indeterminate', writes_performed=None)
    return dict(status='preserved', receipt_sha256=digest(receipt), writes_performed=True)


def verify_continuation(host, subscription, original, catalog, current_source):
    """Read-only bounded chain; never renew a grant or modify legacy bytes."""
    from . import read_subscription as sub, local_operation_adapter as local
    records = _records(host)
    if not records:
        raise NeedsRevalidation('explicit read authority continuation unavailable')
    wanted = _preserved(subscription, original, catalog)
    prior = original['author_source']
    old_hash, old_revision = prior['anchor_sha256'], prior['anchor_revision']
    anchor, _ = local._anchor(host.common)
    if anchor['status'] != 'active':
        raise NeedsRevalidation('continuation cannot revive revoked anchor')
    previous_paths = None
    for _ in range(MAX_CONTINUATIONS):
        choices = [row for row in records if row['old_anchor_sha256'] == old_hash
                   and row['old_anchor_revision'] == old_revision and wanted in row['preserved_sources']]
        if len(choices) != 1:
            raise NeedsRevalidation('unique exact read authority continuation unavailable')
        row = choices[0]
        if (row['identity'] != sub._identity(host) or row['project_ref'] != original['project_ref']
                or row['anchor_id'] != prior['anchor_id'] or row['anchor_ref'] != prior['anchor_ref']
                or row['author_ref'] != prior['author_ref'] or row['authorization_path'] != anchor['authorization_path']
                or (row['actor_ref'], row['host_ref']) != (original['actor_ref'], original['host_ref'])
                or row['new_anchor_revision'] != old_revision + 1
                or previous_paths is not None and row['old_review_policy_paths'] != previous_paths
                or not set(row['old_review_policy_paths']) < set(row['new_review_policy_paths'])):
            raise NeedsRevalidation('read preservation identity/whitelist mismatch')
        old_hash, old_revision = row['new_anchor_sha256'], row['new_anchor_revision']
        previous_paths = row['new_review_policy_paths']
        if (old_hash, old_revision) == (current_source['anchor_sha256'], current_source['anchor_revision']):
            if row['new_review_policy_paths'] != anchor['review_policy_paths']:
                raise NeedsRevalidation('preserved anchor whitelist mismatch')
            return
    raise NeedsRevalidation('read preservation chain bound')
