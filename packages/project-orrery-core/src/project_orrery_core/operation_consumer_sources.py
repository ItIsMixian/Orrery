"""Explicit committed consumer domains; read-only evidence, never execution authority.

Preparation may use targeted Git reads. Queries accept only an in-process prepared
object and a genuine same-project Local read capability, and launch no Git.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import threading
import weakref
from pathlib import Path

from . import local_operation_adapter as local
from . import task_operations
from .collaboration import CollaborationConfig
from .feedback_coverage import _ancestors, _no_duplicates, _safe
from .operation_context import NeedsRevalidation, OperationError, digest, require_context
from .planning_context import _parse_annotation, _plan_blocks, planning_input_paths
from .schema import _read_schema

MAX_DOCUMENT_BYTES = 256 * 1024
MAX_DOCUMENTS = 130
MAX_PACKAGES = 128
MAX_INPUTS = 1024
MAX_HISTORICAL_PLAN_VERSIONS = 128
MAX_BOUND_PLAN_DOCUMENTS = 128
DOMAIN_MARKER = '<!-- orrery:consumer-domain:v1 -->'
COVERAGE_MARKER = '<!-- orrery:consumer-input-coverage:v1 -->'
INPUTS_MARKER = '<!-- orrery:package-inputs:v1 -->'
_PREPARED = weakref.WeakKeyDictionary()
_PREPARED_PLANS = weakref.WeakKeyDictionary()
_LOCK = threading.RLock()


class PreparedConsumerDomain:
    __slots__ = ('__weakref__',)


class PreparedBindingPlans:
    """Content consistency only; deliberately not a consumer-domain capability."""
    __slots__ = ('__weakref__',)


def _bytes(path, limit=MAX_DOCUMENT_BYTES):
    _ancestors(path.parent)
    _safe(path, directory=False)
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    _ancestors(path.parent)
    _safe(path, directory=False)
    current = path.stat()
    if (len(raw) > limit or (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
            != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
            or (after.st_dev, after.st_ino) != (current.st_dev, current.st_ino)):
        raise NeedsRevalidation('source-size-or-read-race')
    return raw


def _hash(raw):
    return hashlib.sha256(raw).hexdigest()


def _document_path(value):
    local._relative(value)
    if (not value.startswith('docs/') or not value.endswith('.md')
            or not re.fullmatch(r'docs/[A-Za-z0-9_./-]+\.md', value)):
        raise OperationError('consumer-source-must-be-project-docs')
    return value


def _ref_oid(common, reference):
    local._relative(reference)
    if (not reference.startswith('refs/heads/') or '..' in reference
            or any(p.startswith('.') or p.endswith(('.', '.lock')) for p in reference.split('/'))):
        raise NeedsRevalidation('unsupported-integration-ref')
    raw = _bytes(common / reference, 128)
    if not re.fullmatch(rb'(?:[0-9a-f]{40}|[0-9a-f]{64})\n?', raw):
        raise NeedsRevalidation('direct-loose-integration-ref-required')
    return raw.decode().strip()


def _committed_document(root, sha, path, *, content_hash=False):
    """Size and regular-tree-entry checks precede reading any blob body."""
    entry = local._git(root, 'ls-tree', '-z', sha, '--', path)
    match = re.fullmatch(rb'(100644|100755) blob ([0-9a-f]{40}|[0-9a-f]{64})\t([^\x00]+)\x00', entry)
    if not match or match[3].decode() != path:
        raise NeedsRevalidation('committed-regular-document-unavailable')
    blob = match[2].decode()
    size = int(local._git(root, 'cat-file', '-s', blob).strip())
    if not 0 <= size <= MAX_DOCUMENT_BYTES:
        raise NeedsRevalidation('committed-document-byte-limit')
    raw = local._git(root, 'cat-file', 'blob', blob)
    working = _bytes(root / path)
    if len(raw) != size or raw.replace(b'\r\n', b'\n') != working.replace(b'\r\n', b'\n'):
        raise NeedsRevalidation('working-source-differs-from-commit')
    result = (raw.decode('utf-8').replace('\r\n', '\n'), _hash(working), blob)
    # Keep the committed byte hash distinct from the checkout's CRLF/LF hash.
    return (*result, _hash(raw)) if content_hash else result


def _annotation(raw, marker, resource):
    return local._annotation(raw, marker, _read_schema(resource))


def _read_operations(root, common, project_ref, context):
    capability = require_context(context)
    host, record = capability['host'], capability['record']
    if (type(host) is not local._LocalHost or record['mode'] != 'read'
            or (host.root, host.common) != (root, common) or record['project_ref'] != project_ref):
        raise NeedsRevalidation('same-project-local-read-required')
    return task_operations.query_operations(context)


def _historical_plan_blob(root, sha, path):
    """Only explicit preparation reads immutable bound-version Git metadata."""
    _document_path(path)
    if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', sha):
        raise NeedsRevalidation('invalid-bound-plan-version')
    if local._git(root, 'cat-file', '-t', sha).strip() != b'commit':
        raise NeedsRevalidation('bound-plan-commit-unavailable')
    entry = local._git(root, 'ls-tree', '-z', sha, '--', path)
    match = re.fullmatch(rb'(100644|100755) blob ([0-9a-f]{40}|[0-9a-f]{64})\t([^\x00]+)\x00', entry)
    if not match or match[3].decode() != path:
        raise NeedsRevalidation('bound-regular-plan-unavailable')
    blob = match[2].decode()
    if not 0 <= int(local._git(root, 'cat-file', '-s', blob).strip()) <= MAX_DOCUMENT_BYTES:
        raise NeedsRevalidation('bound-plan-byte-limit')
    return blob


def _mapped_binding(state, event):
    binding = event['payload']
    package = state['packages'].get(binding['package_id'])
    return bool(package and binding['plan_id'] == state['registry']['plan_id']
                and binding['registry_revision'] == state['registry']['revision']
                and event['workstream_id'] in package['task_ids']
                and binding['plan_path'] == package['scope_ref'])


def _plan_anchor_valid(raw, binding):
    try:
        block = _plan_blocks(raw).get(binding['package_id'])
    except ValueError:
        return False
    return bool(block and block['anchor'] == binding['anchor']
                and raw.count('<a id="' + binding['anchor'] + '"></a>') == 1)


def _binding_versions(root, events, documents):
    """Shared bounded proof, from already verified complete bind receipts only."""
    versions, proofs = {}, {}
    for event in events:
        binding = event['payload']
        version = (binding['authority_sha'], binding['plan_path'])
        if version not in versions:
            if len(versions) >= MAX_HISTORICAL_PLAN_VERSIONS:
                raise NeedsRevalidation('historical-plan-version-count-limit')
            try:
                versions[version] = _historical_plan_blob(root, *version)
            except (ValueError, OSError):
                versions[version] = None  # Missing proof cannot clear this consumer.
        anchor_valid = _plan_anchor_valid(documents[binding['plan_path']], binding)
        ref = task_operations.binding_reference(event['workstream_id'], binding)
        proofs[ref] = {'authority_sha': version[0], 'plan_path': version[1],
                       'anchor': binding['anchor'], 'anchor_valid': anchor_valid,
                       'blob': versions[version]}
    return proofs


def _prepare_binding_versions(state, documents, read_context):
    records = _read_operations(state['root'], state['common'], state['domain']['project_ref'], read_context)
    events = [e for e in records['events'][:records['cursor']['revision']]
              if e['kind'] == 'bind' and (_mapped_binding(state, e) or
                  (e['payload']['plan_id'] == state['registry']['plan_id'] and
                   e['payload']['package_id'] in state['packages'] and
                   e['payload']['plan_path'] == state['packages'][e['payload']['package_id']]['scope_ref'] and
                   e['workstream_id'] in state['packages'][e['payload']['package_id']]['task_ids']))]
    state['binding_versions'] = _binding_versions(state['root'], events, documents)
    state['prepared_operation_cursor'] = copy.deepcopy(records['cursor'])
    # Revalidate the supplied capability after all potentially slow Git reads.
    require_context(read_context)


def _current(state):
    if state['invalidated']:
        raise NeedsRevalidation('prepared-domain-invalidated')
    try:
        if 'planning_paths' in state and tuple(planning_input_paths()) != state['planning_paths']:
            raise NeedsRevalidation('planning-source-selection-changed')
        root, common = local._layout(state['root'])
        if (root, common) != (state['root'], state['common']):
            raise NeedsRevalidation('project-layout-changed')
        if tuple(local._file_identity(p) for p in (root, common)) != state['identities']:
            raise NeedsRevalidation('project-identity-changed')
        if _hash(_bytes(root / '.project-orrery.json')) != state['config_hash']:
            raise NeedsRevalidation('project-config-changed')
        if _ref_oid(common, state['integration_ref']) != state['authority_sha']:
            raise NeedsRevalidation('integration-version-changed')
        for path, record in state['sources'].items():
            if _hash(_bytes(root / path)) != record['sha256']:
                raise NeedsRevalidation('consumer-source-changed')
    except (OSError, ValueError) as exc:
        state['invalidated'] = True
        raise NeedsRevalidation('consumer-sources-need-revalidation') from exc


def _delivery_equivalence(binding, workstream_id, old_registry, registry, old_inputs, inputs,
                          old_document, current_document):
    """Compare one package's explicit sources, not revision age or delivery authority.

    Document callbacks are internal bounded committed readers, never HTTP input.
    Equality does not prove input readiness, consumers, acceptance or execution.
    """
    def packages(document):
        rows = document['packages']
        if len(rows) > MAX_PACKAGES or len({p['package_id'] for p in rows}) != len(rows):
            raise NeedsRevalidation('ambiguous-package-registry')
        return {p['package_id']: p for p in rows}

    if (old_registry['plan_id'] != binding['plan_id'] or registry['plan_id'] != binding['plan_id']
            or old_registry['revision'] != binding['registry_revision']
            or not old_registry['revision'] < registry['revision']):
        raise NeedsRevalidation('registry-version-not-historical')
    before, after = packages(old_registry), packages(registry)
    key = binding['package_id']
    package = after.get(key)
    if (not package or before.get(key) != package or workstream_id not in package['task_ids']
            or package['scope_ref'] != binding['plan_path']):
        raise NeedsRevalidation('package-scope-or-mapping-changed')

    def groups(document, registration, known):
        if (document['plan_id'], document['registry_revision']) != (registration['plan_id'], registration['revision']):
            raise NeedsRevalidation('input-registry-version-mismatch')
        ids, group_ids, count = set(), set(), 0
        selected = []
        for group in document['groups']:
            if group['group_id'] in group_ids or group['consumer_package_id'] not in known:
                raise NeedsRevalidation('ambiguous-input-group')
            group_ids.add(group['group_id'])
            for item in group['inputs']:
                count += 1
                if count > MAX_INPUTS or item['input_id'] in ids or item['producer_package_id'] not in known:
                    raise NeedsRevalidation('ambiguous-or-unbounded-input')
                ids.add(item['input_id'])
            if group['consumer_package_id'] == key:
                selected.append(group)
        return selected

    old_groups, new_groups = groups(old_inputs, old_registry, before), groups(inputs, registry, after)
    def requirements(selected):
        # Only the availability observation is not a delivery requirement. Keep
        # every other field, membership and ordering strict, including evidence.
        # Do not alter the source groups: current input gates and their source
        # fingerprint must still consume the actual current observations.
        return [{**group, 'inputs': [
            {field: value for field, value in item.items() if field != 'observation'}
            for item in group['inputs']]} for group in selected]

    if requirements(old_groups) != requirements(new_groups):
        raise NeedsRevalidation('related-inputs-changed')
    producers = {item['producer_package_id'] for g in new_groups for item in g['inputs']}
    if any(d['package_id'] not in producers for d in package['depends_on']):
        raise NeedsRevalidation('related-input-evidence-incomplete')
    if any(before.get(p) != after.get(p) for p in producers):
        raise NeedsRevalidation('related-producer-mapping-changed')
    evidence = {}
    for group in new_groups:
        for item in group['inputs']:
            if not item['evidence_refs']:
                raise NeedsRevalidation('related-input-evidence-missing')
            for path in item['evidence_refs']:
                path = _document_path(path)
                old_blob, current_blob = old_document(path), current_document(path)
                if not old_blob or old_blob != current_blob:
                    raise NeedsRevalidation('related-input-content-changed')
                evidence[path] = {'bound_blob': old_blob, 'current_blob': current_blob}
    return {'status': 'matched', 'basis': 'unchanged-package-delivery-only',
            'bound_registry_revision': old_registry['revision'], 'registry_revision': registry['revision'],
            'package': copy.deepcopy(package), 'input_groups_sha256': digest(new_groups),
            'input_evidence': evidence, 'acceptance_carried': False, 'execution_capability': False,
            'consumer_status': 'unknown'}


def _prepare_delivery_versions(state, events, records, read_context=None):
    """Optional evidence using the service's existing explicit planning selection.

    Missing/ambiguous selections fail only this additional display permission.
    Never discover files or accept caller-provided equality/proof dictionaries.
    """
    proofs, documents = {}, {}
    state['delivery_versions'] = proofs
    state['migration_versions'] = {}
    operation_states = (task_operations._states(read_context, records['events'][:records['cursor']['revision']])
        if read_context and any((p.get('task_review_requirement') or {}).get('migration_id') for p in records.get('packages', [])) else {})
    state['relations_fingerprint'] = digest(records.get('relations', []))
    try:
        paths = tuple(planning_input_paths())
        state['planning_paths'] = paths
    except ValueError:
        return

    def read(sha, path):
        path = _document_path(path)
        pair = (sha, path)
        if pair not in documents:
            if len(documents) >= MAX_DOCUMENTS:
                raise NeedsRevalidation('delivery-proof-document-count-limit')
            # Reserve failed reads too: malformed records cannot evade the budget.
            documents[pair] = None
            if sha == state['authority_sha']:
                raw, working_hash, blob, content_hash = _committed_document(state['root'], sha, path, content_hash=True)
                state['sources'][path] = {'sha256': working_hash, 'blob': blob, 'content_sha256': content_hash}
            else:
                blob = _historical_plan_blob(state['root'], sha, path)
                data = local._git(state['root'], 'cat-file', 'blob', blob)
                if len(data) > MAX_DOCUMENT_BYTES:
                    raise NeedsRevalidation('delivery-proof-document-byte-limit')
                raw, content_hash = data.decode('utf-8'), _hash(data)
            documents[pair] = (raw, blob, content_hash)
        if documents[pair] is None:
            raise NeedsRevalidation('delivery-proof-document-unavailable')
        return documents[pair]

    def registry_at(sha, plan_id):
        registries, inputs = [], []
        for path in paths:
            raw, blob, content_hash = read(sha, path)
            registry = _parse_annotation(raw)
            if registry and registry['plan_id'] == plan_id:
                registries.append((registry, path, content_hash))
            if INPUTS_MARKER in raw:
                doc = _annotation(raw, INPUTS_MARKER, 'workstream-package-inputs-v1.json')
                if doc['plan_id'] == plan_id:
                    inputs.append(doc)
        if len(registries) != 1 or len(inputs) != 1:
            raise NeedsRevalidation('unique-registry-and-input-source-required')
        return (*registries[0], inputs[0])

    for event in events:
        binding = event['payload']
        ref = task_operations.binding_reference(event['workstream_id'], binding)
        try:
            old, old_path, _, old_inputs = registry_at(binding['authority_sha'], binding['plan_id'])
            current, path, content_hash, inputs = registry_at(state['authority_sha'], binding['plan_id'])
            if old_path != path:
                raise NeedsRevalidation('registry-source-mapping-changed')
            proof = _delivery_equivalence(binding, event['workstream_id'], old, current, old_inputs, inputs,
                lambda p: read(binding['authority_sha'], p)[1], lambda p: read(state['authority_sha'], p)[1])
            proofs[ref] = {**proof, 'registry_path': path, 'registry_sha256': content_hash}
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            proofs[ref] = {'status': 'unknown', 'reason': 'package-equivalence-not-proven'}
        bound = operation_states.get(ref)
        migration = ((bound or {}).get('acceptance_policy') or {}).get('task_review_migration')
        target = (migration or {}).get('scope_applicability_target')
        if not target:
            continue
        try:
            old, old_path, _, old_inputs = registry_at(binding['authority_sha'], binding['plan_id'])
            current, path, content_hash, inputs = registry_at(state['authority_sha'], binding['plan_id'])
            if old_path != path:
                raise NeedsRevalidation('migration registry source mapping changed')
            old_plan = read(binding['authority_sha'], binding['plan_path'])[1]
            current_plan = read(state['authority_sha'], binding['plan_path'])[1]
            groups = [x for x in inputs['groups'] if x['consumer_package_id'] == binding['package_id']]
            requirements = [{**g, 'inputs': [{k: v for k, v in x.items() if k != 'observation'} for x in g['inputs']]} for g in groups]
            producers = {x['producer_package_id'] for g in groups for x in g['inputs']}
            packages = {x['package_id']: x for x in current['packages']}
            evidence = []
            for evidence_path in sorted({_document_path(p) for g in groups for x in g['inputs'] for p in x['evidence_refs']}):
                evidence.append(dict(path=evidence_path, bound_blob=read(binding['authority_sha'], evidence_path)[1],
                    current_blob=read(state['authority_sha'], evidence_path)[1]))
            changes = [x for x in evidence if x['bound_blob'] != x['current_blob']]
            actual = dict(plan_id=binding['plan_id'], package_id=binding['package_id'], workstream_id=event['workstream_id'],
                registry_path=path, registry_revision=current['revision'], registry_sha256=digest(current),
                package_sha256=digest(packages[binding['package_id']]), input_requirements_sha256=digest(requirements),
                producer_mappings_sha256=digest([packages[p] for p in sorted(producers)]),
                plan=dict(path=binding['plan_path'], anchor=binding['anchor'], bound_blob=old_plan, current_blob=current_plan),
                input_evidence=evidence, reviewed_changes=changes)
            normalized = copy.deepcopy(target)
            for key in ('input_evidence', 'reviewed_changes'):
                if len({x['path'] for x in target[key]}) != len(target[key]):
                    raise NeedsRevalidation('migration evidence duplicates')
                normalized[key] = sorted(target[key], key=lambda x: x['path'])
            if actual != normalized or old_plan != current_plan:
                raise NeedsRevalidation('migration applicability source differs from approved target')
            allowed_pairs = {x['path']: x for x in changes}
            # Reuse every strict package/input/producer comparison. Only the
            # already exactly matched, author-reviewed blob pairs are substituted
            # in this separate proof; ordinary delivery equivalence is untouched.
            _delivery_equivalence(binding, event['workstream_id'], old, current, old_inputs, inputs,
                lambda p: allowed_pairs[p]['current_blob'] if p in allowed_pairs else read(binding['authority_sha'], p)[1],
                lambda p: read(state['authority_sha'], p)[1])
            state['migration_versions'][ref] = dict(status='matched', reasons=[], **actual,
                applicability_target_sha256=digest(target),
                current_registry=dict(plan_id=current['plan_id'], revision=current['revision'], path=path,
                    blob=read(state['authority_sha'], path)[1], sha256=content_hash, canonical_sha256=digest(current)))
        except (OSError, ValueError, KeyError, TypeError, RecursionError):
            state['migration_versions'][ref] = dict(status='unknown', reasons=['migration-current-sources-not-proven'])


def _migration_applicability(prepared_state, bound, context, cursor):
    from .acceptance_responsibility import applicability_decision
    policy = bound.get('acceptance_policy') or {}
    migration = policy.get('task_review_migration') or {}
    target = migration.get('scope_applicability_target')
    result = dict(status='unknown', reasons=['migration-not-configured'], migration_id=migration.get('migration_id'),
        historical_target_sha256=migration.get('historical_target_sha256'),
        applicability_target_sha256=digest(target) if target else None, policy_sha256=policy.get('sha256'),
        coverage=copy.deepcopy(migration.get('coverage', [])), assessment_id=None, decision_source_ref=None,
        decision_source_sha256=None, cursor=copy.deepcopy(cursor), current_registry=None,
        plan=copy.deepcopy(target.get('plan')) if target else None,
        package_sha256=target.get('package_sha256') if target else None,
        input_requirements_sha256=target.get('input_requirements_sha256') if target else None,
        producer_mappings_sha256=target.get('producer_mappings_sha256') if target else None,
        input_evidence=copy.deepcopy(target.get('input_evidence', [])) if target else [],
        reviewed_changes=copy.deepcopy(target.get('reviewed_changes', [])) if target else [],
        acceptance_carried=False, execution_capability=False, consumer_status='unknown')
    if not target:
        return result
    decision = applicability_decision(bound, invalid_sources=task_operations._invalid_technical_sources(context, bound))
    result.update(status=decision['status'], reasons=decision['reasons'])
    if decision['status'] != 'matched':
        return result
    proof = prepared_state.get('migration_versions', {}).get(bound['binding_ref'], {})
    if proof.get('status') != 'matched' or proof.get('applicability_target_sha256') != digest(target):
        return {**result, 'status': 'unknown', 'reasons': ['migration-current-sources-not-proven']}
    result.update({k: copy.deepcopy(proof[k]) for k in ('current_registry', 'plan', 'package_sha256',
        'input_requirements_sha256', 'producer_mappings_sha256', 'input_evidence', 'reviewed_changes')})
    source = decision['payload']['decision_provenance']['decision_source']
    result.update(assessment_id=decision['assessment_id'], decision_source_ref=source['ref'], decision_source_sha256=source['sha256'])
    return result


def prepare_binding_plans(project_root, *, read_context):
    """Background-only Git preparation; no consumer-domain declaration required.

    All paths/old versions come from genuine same-project completed receipts.
    Current versions come solely from the configured integration ref.
    """
    root, common = local._layout(Path(project_root))
    config_raw = _bytes(root / '.project-orrery.json')
    config = json.loads(config_raw, object_pairs_hook=_no_duplicates)
    records = _read_operations(root, common, config.get('name'), read_context)
    reference = CollaborationConfig.from_manifest(config).integration_ref
    sha = _ref_oid(common, reference)
    if local._git(root, 'rev-parse', '--verify', reference + '^{commit}').decode().strip() != sha:
        raise NeedsRevalidation('integration-ref-raced')
    events = [e for e in records['events'][:records['cursor']['revision']] if e['kind'] == 'bind']
    paths = list(dict.fromkeys(_document_path(e['payload']['plan_path']) for e in events))
    if len(paths) > MAX_BOUND_PLAN_DOCUMENTS:
        raise NeedsRevalidation('bound-plan-document-count-limit')
    state = {'root': root, 'common': common, 'project_ref': config.get('name'),
             'integration_ref': reference, 'authority_sha': sha, 'config_hash': _hash(config_raw),
             'identities': tuple(local._file_identity(p) for p in (root, common)),
             'invalidated': False, 'sources': {}, 'prepared_operation_cursor': copy.deepcopy(records['cursor'])}
    documents = {}
    for path in paths:
        raw, working_hash, blob, committed_hash = _committed_document(root, sha, path, content_hash=True)
        documents[path] = raw
        state['sources'][path] = {'sha256': working_hash, 'blob': blob, 'content_sha256': committed_hash}
    state['binding_versions'] = _binding_versions(root, events, documents)
    _prepare_delivery_versions(state, events, records, read_context)
    state['source_fingerprint'] = digest({k: state[k] for k in (
        'authority_sha', 'config_hash', 'sources', 'binding_versions', 'prepared_operation_cursor',
        'delivery_versions', 'migration_versions', 'relations_fingerprint')})
    _current(state)
    require_context(read_context)
    prepared = PreparedBindingPlans()
    with _LOCK:
        _PREPARED_PLANS[prepared] = state
    return prepared


def check_binding_plans_current(prepared):
    """Git0 currentness without waiting on the slow prepare/query global lock."""
    state = _PREPARED_PLANS.get(prepared) if type(prepared) is PreparedBindingPlans else None
    if state is None:
        return False
    try:
        _current(state)
        return True
    except (OSError, ValueError):
        return False


def collection_consumer_proof(project_root, domain_path, *, read_context, retain_prepared=None):
    """Internal reader bridge. Every member must supply an actual local read capability."""
    from . import read_subscription as subscriptions
    from .read_source_collection import _collection_inputs
    collection = _collection_inputs(read_context, project_root)
    contexts, binding_refs, expected_cursor = (collection[k] for k in ('contexts', 'binding_refs', 'expected_cursor'))
    if not isinstance(contexts, list) or not 1 <= len(contexts) <= 16:
        raise OperationError('bounded independent read contexts required')
    authorized = set()
    snapshots = []
    project = None
    identity = None
    for context in contexts:
        capability = require_context(context)
        host, record = capability['host'], capability['record']
        if type(host) is not local._LocalHost or record['mode'] != 'read' or 'read_subscription' not in capability:
            raise NeedsRevalidation('independent subscribed local reader required')
        value = subscriptions._read(host, capability['read_subscription'].get('slot_id'))
        subscriptions._source(host, value)
        observed = (record['project_ref'], local._file_identity(host.common), local._file_identity(host.store))
        if identity is not None and observed != identity:
            raise NeedsRevalidation('collection ledger mismatch')
        identity, project = observed, record['project_ref']
        authorized.update(value['selection'])
        snapshot = _read_operations(host.root, host.common, project, context)
        if snapshot['cursor'] != expected_cursor or snapshot['pending_operations']:
            raise NeedsRevalidation('collection complete prefix changed')
        snapshots.append(snapshot)
    if set(binding_refs) != authorized:
        raise NeedsRevalidation('collection membership is not independent read authorization')
    prepared = prepare_consumer_domain(project_root, domain_path, read_context=contexts[0])
    if retain_prepared is not None:
        retain_prepared(prepared)
    domain = _PREPARED.get(prepared)
    # All declared packages need authorized exact bindings, not only packages
    # with currently visible records. Missing subscriptions never mean none.
    packages = snapshots[0]['packages']
    if any(not any(row['package_id'] == key and row['binding_ref'] in authorized
                   and row['plan_id'] == domain['registry']['plan_id'] for row in packages)
           for key in domain['packages']):
        return _result(domain, reasons=['consumer-domain-read-coverage-incomplete'])
    result = query_consumer_domain(prepared, contexts[0])
    for context in contexts:
        record = task_operations.query_operations(context)
        if record['cursor'] != expected_cursor or record['pending_operations']:
            raise NeedsRevalidation('collection consumer prefix raced')
    return result


def check_consumer_domain_current(prepared):
    """Revalidate a prepared domain's exact files without Git or a slow lock."""
    state = _PREPARED.get(prepared) if type(prepared) is PreparedConsumerDomain else None
    if state is None:
        return False
    try:
        _current(state)
        return True
    except (OSError, ValueError):
        return False


def query_binding_plans(prepared, read_context):
    """Revalidate opaque content evidence with Git0; never prove consumers absent."""
    result = {'evidence_kind': 'bound-plan-content-consistency', 'status': 'unknown',
              'bindings': {}, 'consumer_status': 'unknown', 'execution_capability': False,
              'source_write_authority': 'not-granted', 'writes_performed': False,
              'git_calls': 0, 'model_calls': 0}
    with _LOCK:
        state = _PREPARED_PLANS.get(prepared) if type(prepared) is PreparedBindingPlans else None
        if state is None:
            return {**result, 'reason': 'opaque-prepared-binding-plans-required'}
        try:
            _current(state)
            records = _read_operations(state['root'], state['common'], state['project_ref'], read_context)
            prefix = state['prepared_operation_cursor']
            completed = records['events'][:records['cursor']['revision']]
            if (len(completed) < prefix['revision'] or prefix['revision'] and
                    completed[prefix['revision'] - 1]['event_sha256'] != prefix['event_sha256']):
                raise NeedsRevalidation('prepared-prefix-changed')
            _current(state)
            require_context(read_context)
        except (OSError, ValueError, RecursionError):
            return {**result, 'reason': 'source-or-read-context-needs-revalidation'}
        bindings = {}
        operation_states = (task_operations._states(read_context, completed)
            if any((p.get('task_review_requirement') or {}).get('migration_id') for p in records.get('packages', [])) else {})
        for event in completed:
            if event['kind'] != 'bind':
                continue
            binding = event['payload']
            ref = task_operations.binding_reference(event['workstream_id'], binding)
            proof = state['binding_versions'].get(ref)
            source = state['sources'].get(binding['plan_path'])
            matched = bool(proof and source and proof['anchor_valid'] and proof['blob']
                           and proof['blob'] == source['blob'])
            bindings[ref] = {'status': 'matched' if matched else 'unknown',
                             'authority_sha': binding['authority_sha'], 'current_sha': state['authority_sha'],
                             'plan_path': binding['plan_path'], 'anchor': binding['anchor'],
                             'sha256': source['content_sha256'] if source else None,
                             'bound_blob': proof['blob'] if proof else None,
                             'current_blob': source['blob'] if source else None}
            equivalent = state.get('delivery_versions', {}).get(ref, {})
            bindings[ref]['delivery_equivalence'] = (copy.deepcopy(equivalent) if matched and
                state.get('relations_fingerprint') == digest(records.get('relations', [])) else
                {'status': 'unknown', 'reason': 'plan-or-related-receipt-evidence-changed'})
            bound = operation_states.get(ref)
            if bound:
                migration_proof = _migration_applicability(state, bound, read_context, records['cursor'])
                if not matched or records['pending_operations'] or state.get('relations_fingerprint') != digest(records.get('relations', [])):
                    migration_proof.update(status='unknown', reasons=['plan-or-receipt-prefix-not-current'])
                bindings[ref]['migration_applicability'] = migration_proof
        return {**result, 'status': 'ready', 'bindings': bindings, 'authority_sha': state['authority_sha'],
                'source_fingerprint': state['source_fingerprint'],
                'prepared_operation_cursor': copy.deepcopy(prefix), 'cursor': copy.deepcopy(records['cursor'])}


def prepare_consumer_domain(project_root, domain_path, *, read_context=None):
    """Prepare an explicit domain; no grants, journals, caches or services written.

    Unsupported/unsafe source locators fail closed. Well-formed but incomplete
    declarations produce an opaque domain whose negative results remain unknown.
    """
    root, common = local._layout(Path(project_root))
    config_raw = _bytes(root / '.project-orrery.json')
    config = json.loads(config_raw, object_pairs_hook=_no_duplicates)
    reference = CollaborationConfig.from_manifest(config).integration_ref
    sha = _ref_oid(common, reference)
    if local._git(root, 'rev-parse', '--verify', reference + '^{commit}').decode().strip() != sha:
        raise NeedsRevalidation('integration-ref-raced')
    state = {'root': root, 'common': common, 'integration_ref': reference,
             'authority_sha': sha, 'config_hash': _hash(config_raw), 'sources': {},
             'identities': tuple(local._file_identity(p) for p in (root, common)),
             'invalidated': False, 'reasons': [], 'binding_versions': {}, 'prepared_operation_cursor': None}
    documents = {}

    def read(path):
        path = _document_path(path)
        if path not in documents:
            if len(documents) >= MAX_DOCUMENTS:
                raise NeedsRevalidation('consumer-document-count-limit')
            raw, fingerprint, blob = _committed_document(root, sha, path)
            documents[path] = raw
            state['sources'][path] = {'sha256': fingerprint, 'blob': blob}
        return documents[path]

    domain = _annotation(read(domain_path), DOMAIN_MARKER, 'consumer-domain-v1.json')
    if domain['project_ref'] != config.get('name'):
        raise OperationError('consumer-domain-project-mismatch')
    registry = _parse_annotation(read(domain['registry_path']))
    if registry is None or len(registry['packages']) > MAX_PACKAGES:
        raise OperationError('consumer-registry-missing-or-over-limit')
    inputs = _annotation(read(domain['input_groups_path']), INPUTS_MARKER, 'workstream-package-inputs-v1.json')
    packages = {p['package_id']: p for p in registry['packages']}
    reasons, edges, declared = state['reasons'], [], {}
    if (inputs['plan_id'], inputs['registry_revision']) != (registry['plan_id'], registry['revision']):
        reasons.append('input-registry-version-mismatch')
    seen_groups, seen_inputs = set(), set()
    by_consumer = {key: set() for key in packages}
    for group in inputs['groups']:
        consumer = group['consumer_package_id']
        if group['group_id'] in seen_groups or consumer not in packages:
            reasons.append('duplicate-group-or-unregistered-consumer')
        seen_groups.add(group['group_id'])
        for item in group['inputs']:
            if len(edges) >= MAX_INPUTS:
                raise NeedsRevalidation('consumer-input-count-limit')
            identifier, producer = item['input_id'], item['producer_package_id']
            if identifier in seen_inputs or producer not in packages:
                reasons.append('duplicate-input-or-unregistered-producer')
            seen_inputs.add(identifier)
            if consumer in packages:
                by_consumer[consumer].add(identifier)
            edges.append({'input_id': identifier, 'producer_package_id': producer,
                          'consumer_package_id': consumer})
    for path in dict.fromkeys(p['scope_ref'] for p in packages.values()):
        raw = read(path)
        try:
            coverage = _annotation(raw, COVERAGE_MARKER, 'consumer-input-coverage-v1.json')
        except (ValueError, RecursionError):
            reasons.append('coverage-missing-or-invalid')
            continue
        for declaration in coverage['declarations']:
            key = declaration['package_id']
            if (key not in packages or key in declared or packages[key]['scope_ref'] != path
                    or declaration['plan_id'] != registry['plan_id']
                    or declaration['registry_revision'] != registry['revision']):
                reasons.append('coverage-package-or-version-conflict')
                continue
            declared[key] = set(declaration['input_ids'])
    for key, package in packages.items():
        if key not in declared or declared[key] != by_consumer[key]:
            reasons.append('coverage-input-set-incomplete')
        producers = {e['producer_package_id'] for e in edges if e['consumer_package_id'] == key}
        if any(dep['package_id'] not in producers for dep in package['depends_on']):
            reasons.append('registry-dependency-input-missing')
    state.update(domain=domain, registry=registry, packages=packages, edges=edges,
                 reasons=sorted(set(reasons)))
    if read_context is not None:
        _prepare_binding_versions(state, documents, read_context)
        records = _read_operations(root, common, domain['project_ref'], read_context)
        _prepare_delivery_versions(state, [e for e in records['events'][:records['cursor']['revision']] if e['kind'] == 'bind'], records, read_context)
    state['source_fingerprint'] = digest({'domain': domain, 'authority_sha': sha,
                                        'sources': state['sources'], 'config_hash': state['config_hash'],
                                        'binding_versions': state['binding_versions'],
                                        'migration_versions': state.get('migration_versions', {}),
                                        'prepared_operation_cursor': state['prepared_operation_cursor']})
    _current(state)
    prepared = PreparedConsumerDomain()
    with _LOCK:
        _PREPARED[prepared] = state
    return prepared


def _result(state=None, *, reasons=(), records=None, packages=()):
    return {'domain_id': state['domain']['domain_id'] if state else None,
            'revision': state['domain']['revision'] if state else None,
            'registry_revision': state['registry']['revision'] if state else None,
            'authority_sha': state['authority_sha'] if state else None,
            'source_fingerprint': state['source_fingerprint'] if state else None,
            'source_versions': copy.deepcopy(state['sources']) if state else {},
            'binding_plan_versions': copy.deepcopy(state['binding_versions']) if state else {},
            'prepared_operation_cursor': copy.deepcopy(state['prepared_operation_cursor']) if state else None,
            'cursor': records['cursor'] if records else None,
            'completeness': 'unknown' if reasons else 'complete',
            'currentness_scope': 'needs-revalidation' if records is None else 'current-consumer-domain',
            'operation_authority_currentness': records.get('authority_currentness') if records else None,
            'reason_codes': sorted(set(reasons)), 'packages': list(packages),
            'execution_capability': False, 'source_write_authority': 'not-granted',
            'writes_performed': False, 'git_calls': 0, 'model_calls': 0}


def current_closure(state, events):
    """Pure rule over Core-replayed state, not an authority or a lifecycle writer.

    Its result is carried in domain evidence for both consumer and producer use.
    A later receipt cannot silently renew an earlier close decision.
    """
    delivery = state['deliveries'].get(state['current_delivery'])
    if (not state['closed'] or not delivery or delivery['completeness'] != 'complete'
            or not delivery['coverage'] or delivery['remaining_scope']
            or state['closed_coverage'] != delivery['coverage']):
        return {'status': 'open', 'reason_codes': ['closure-incomplete-or-open']}
    close = state['last_close']
    if close and close.get('schema_version') == 2:
        from .acceptance_responsibility import closure_current
        current = closure_current(state)
        if current['status'] != 'valid':
            return {'status': 'unknown', 'reason_codes': current['reasons'] or ['closure-responsibility-invalidated']}
        return {'status': 'closed', 'reason_codes': [], 'reason': 'completed',
                'operation_ref': close['operation_id'], 'revision': close['revision']}
    if not close or close['payload']['coverage'] != delivery['coverage']:
        return {'status': 'unknown', 'reason_codes': ['closure-record-unverified']}
    reason = close['payload']['reason']
    if reason not in ('completed', 'cancelled', 'superseded'):
        return {'status': 'unknown', 'reason_codes': ['closure-reason-unverified']}
    if reason == 'completed' and any(task_operations._decision(state, item) != 'accepted'
                                     for item in delivery['coverage']):
        return {'status': 'unknown', 'reason_codes': ['closure-acceptance-no-longer-valid']}
    for event in events:
        if (event['kind'] != 'feedback' or event.get('binding_ref') != state['binding_ref']
                or event['revision'] <= close['revision']):
            continue
        source = state['feedback'].get(event['payload']['feedback_ref']) or {}
        if source.get('source') != 'agent-transcribed':
            continue
        affected = [item for item in source['coverage'] if item in delivery['coverage']]
        record = source['feedback']
        decisions = [item['decision'] for item in record['coverage'] if any(
            (item['workstream_id'], item['delivery_ref'], item['head_oid'], item['scope_ref']) ==
            (state['workstream_id'], x['delivery_ref'], x['version'], x['scope_ref']) for x in affected)]
        if any(decision in ('rejected', 'changes-requested') for decision in decisions):
            return {'status': 'unknown', 'reason_codes': ['closure-subsequent-negative-feedback']}
        if reason == 'completed' and affected and record['supersedes']:
            replaced = {(item['feedback_id'], item['revision']) for item in record['supersedes']}
            # Only superseded acceptance for this exact current coverage counts.
            if any(row['decision'] == 'accepted' and (row['feedback_id'], row['revision']) in replaced
                   for item in affected for row in state['acceptance'].get(task_operations._coverage_key(item), [])):
                return {'status': 'unknown', 'reason_codes': ['closure-acceptance-evidence-replaced']}
    return {'status': 'closed', 'reason_codes': [], 'reason': reason,
            'operation_ref': close['operation_id'], 'revision': close['revision']}


def query_consumer_domain(prepared, read_context):
    """Fresh receipt-prefix query, with independent source checks on both sides."""
    with _LOCK:
        state = _PREPARED.get(prepared) if type(prepared) is PreparedConsumerDomain else None
        if state is None:
            return _result(reasons=['opaque-prepared-domain-required'])
        try:
            _current(state)
            records = _read_operations(state['root'], state['common'], state['domain']['project_ref'], read_context)
            # Reuse the writer's validated receipt replay, never reconstruct its
            # feedback trust/supersession rules in Graph or from UI labels.
            prefix = records['events'][:records['cursor']['revision']]
            operation_states = task_operations._states(read_context, prefix)
            _current(state)
            require_context(read_context)
        except (OSError, ValueError, RecursionError):
            return _result(state, reasons=['source-or-read-context-needs-revalidation'], packages=[
                {'plan_id': state['registry']['plan_id'], 'package_id': key, 'consumer_status': 'unknown',
                 'consumers': [], 'reason_codes': ['source-or-read-context-needs-revalidation']}
                for key in state['packages']])
        reasons = list(state['reasons'])
        if records['pending_operations']:
            reasons.append('operation-prefix-pending')
        plan_id, revision = state['registry']['plan_id'], state['registry']['revision']
        bindings = {}
        for event in records['events'][:records['cursor']['revision']]:
            if event['kind'] == 'bind':
                bindings[task_operations.binding_reference(event['workstream_id'], event['payload'])] = event['payload']
        consumer_state, consumer_reasons, closures = {}, {}, {}
        if any(row['plan_id'] != plan_id or row['package_id'] not in state['packages']
               for row in records['packages']):
            reasons.append('unregistered-operation-package')
        for key, package in state['packages'].items():
            rows = [row for row in records['packages'] if (row['plan_id'], row['package_id']) == (plan_id, key)]
            if len(rows) != 1:
                consumer_state[key] = 'unknown'
                continue
            row = rows[0]
            binding = bindings.get(row['binding_ref'], {})
            proof = state['binding_versions'].get(row['binding_ref'])
            migration_proof = _migration_applicability(state, operation_states[row['binding_ref']], read_context, records['cursor'])
            if reasons or state.get('relations_fingerprint') != digest(records.get('relations', [])):
                migration_proof.update(status='unknown', reasons=['consumer-domain-or-prefix-incomplete'])
            if proof is not None:
                proof['migration_applicability'] = migration_proof
            if ((row['registry_revision'] != revision and migration_proof['status'] != 'matched') or row['workstream_id'] not in package['task_ids']
                    or binding.get('plan_path') != package['scope_ref']
                    or not proof or not proof['anchor_valid'] or not proof['blob']
                    or proof['authority_sha'] != binding.get('authority_sha')
                    or proof['anchor'] != binding.get('anchor')
                    or proof['plan_path'] != package['scope_ref']
                    or proof['blob'] != state['sources'][package['scope_ref']]['blob']):
                consumer_state[key] = 'unknown'
                consumer_reasons[key] = ['consumer-binding-plan-needs-revalidation']
                continue
            closure = current_closure(operation_states[row['binding_ref']], prefix)
            if row.get('closure_current', {}).get('status') == 'invalidated':
                closure = {'status': 'unknown', 'reason_codes': row['closure_current']['reasons']}
            closures[key] = closure
            consumer_state[key] = {'closed': 'none', 'open': 'present', 'unknown': 'unknown'}[closure['status']]
            if closure['status'] == 'unknown':
                consumer_reasons[key] = closure['reason_codes']
        results = []
        for producer in state['packages']:
            consumers = [{**edge, 'status': consumer_state.get(edge['consumer_package_id'], 'unknown')}
                         for edge in state['edges'] if edge['producer_package_id'] == producer]
            binding_reasons = sorted({reason for edge in consumers
                                      for reason in consumer_reasons.get(edge['consumer_package_id'], [])})
            status = ('present' if any(c['status'] == 'present' for c in consumers) else
                      'unknown' if reasons or any(c['status'] == 'unknown' for c in consumers) else 'none')
            results.append({'plan_id': plan_id, 'package_id': producer, 'consumer_status': status,
                            'current_closure': closures.get(producer, {'status': 'unknown', 'reason_codes': ['binding-unverified']}),
                            'consumers': consumers, 'reason_codes': reasons + binding_reasons + (
                                ['consumer-binding-or-state-unknown'] if any(c['status'] == 'unknown' for c in consumers) else [])})
        return _result(state, reasons=reasons, records=records, packages=results)
