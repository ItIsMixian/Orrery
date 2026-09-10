"""Git0 rule/fault tests; native evidence is explicitly selected separately."""
import copy
import datetime as dt
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
for package in ('core', 'cli', 'observatory'):
    sys.path.insert(0, str(ROOT / ('packages/project-orrery-' + package + '/src')))
from project_orrery_core import read_subscription as sub, operation_context as oc
from project_orrery_core import local_operation_adapter as local, task_operations as op


class SubscriptionRulesTests(unittest.TestCase):
    """Rule seams substitute source validation; not native trust evidence."""
    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('pure test process')))
        self.enterContext(patch('socket.socket', side_effect=AssertionError('pure test network')))
        self.tmp = self.enterContext(tempfile.TemporaryDirectory(prefix='orrery-sub-rules-'))
        self.root = Path(self.tmp)
        self.common = self.root / '.git'
        self.common.mkdir()
        self.path = self.common / 'subscription.json'
        self.path.write_text('{}')
        self.now = dt.datetime(2030, 1, 1, tzinfo=dt.timezone.utc)
        self.enterContext(patch.object(sub, '_now', side_effect=lambda: self.now))
        self.enterContext(patch.object(sub, '_paths', return_value=(self.root, self.common, self.path, self.common / 'lock')))
        self.binding = {'package_id': 'one'}
        self.ref = op.binding_reference('task', self.binding)
        self.value = {'enabled': True, 'selection': [self.ref], 'include_future': True,
                      'initial_cursor': {'revision': 0, 'event_sha256': None}}
        self.original = {'mode': 'read', 'adapter': 'local', 'expires_at': (self.now - dt.timedelta(hours=1)).isoformat()}
        self.catalog = {'packages': []}
        self.source = self.enterContext(patch.object(sub, '_source', side_effect=lambda h, v:
            (copy.deepcopy(self.original), copy.deepcopy(self.catalog), {}) if v['enabled'] else
            (_ for _ in ()).throw(oc.NeedsRevalidation('disabled'))))
        self.enterContext(patch.object(sub, '_read', side_effect=lambda h: copy.deepcopy(self.value)))
        root, common = self.root, self.common
        def initialize(host, target):
            host.root, host.common, host.catalog = root, common, copy.deepcopy(self.catalog)
        self.enterContext(patch.object(local._LocalHost, '__init__', initialize))
        self.result = {'events': [], 'packages': [], 'history': [], 'relations': [], 'pending_operations': [],
                       'cursor': {'revision': 0, 'event_sha256': None}, 'execution_capability': False,
                       'writes_performed': False, 'context_mode': 'read', 'source_write_authority': 'not-granted'}
        self.query = self.enterContext(patch.object(op, 'query_operations', side_effect=lambda c:
            (oc.require_context(c), copy.deepcopy(self.result))[1]))
        self.reader = sub.SubscriptionReader(self.root)

    def test_renewal_keeps_signed_original_and_no_archive_writes(self):
        with patch.object(sub, '_save', side_effect=AssertionError('renewal wrote archive')):
            self.assertTrue(self.reader.query()['fresh'])
            first = self.reader._context
            self.assertEqual(oc.require_context(first)['record'], self.original)
            for _ in range(20):
                self.now += dt.timedelta(seconds=sub.LEASE_SECONDS + 1)
                self.assertTrue(self.reader.query()['fresh'])
                self.assertIsNot(self.reader._context, first)
            self.assertFalse(self.reader.query()['execution_capability'])

    def test_expiry_check_never_renews_on_request(self):
        self.reader.query()
        context = self.reader._context
        self.now += dt.timedelta(seconds=sub.LEASE_SECONDS)
        self.assertFalse(self.reader.check_current())
        self.assertIs(self.reader._context, context)
        self.assertTrue(self.reader.query()['fresh'])

    def test_disable_during_query_retains_stale_and_never_revives(self):
        self.reader.query()
        def disable(context):
            self.value['enabled'] = False
            return copy.deepcopy(self.result)
        self.query.side_effect = disable
        result = self.reader.query()
        self.assertFalse(result['fresh'])
        self.assertIsNotNone(result['snapshot'])
        self.assertFalse(self.reader.check_current())

    def test_failure_backoff_skips_repeat_source_query(self):
        self.source.side_effect = oc.NeedsRevalidation('unavailable')
        self.assertFalse(self.reader.query()['fresh'])
        count = self.source.call_count
        self.reader.query()
        self.assertEqual(self.source.call_count, count)

    def test_exact_binding_filter_preserves_history_without_binding_field(self):
        events = [dict(kind='bind', workstream_id='task', payload=self.binding, operation_id='one', context_ref='private'),
                  dict(kind='delivery', binding_ref=self.ref, operation_id='two', context_ref='private'),
                  dict(kind='delivery', binding_ref='outside', operation_id='three', context_ref='private')]
        self.result.update(events=events, packages=[{'binding_ref': self.ref}, {'binding_ref': 'outside'}],
            history=[{'kind': 'reopened', 'operation_ref': 'two'}, {'operation_ref': 'three'}])
        result = self.reader.query()['snapshot']
        self.assertEqual([e['operation_id'] for e in result['events']], ['one', 'two'])
        self.assertEqual(result['history'], [{'kind': 'reopened', 'operation_ref': 'two'}])
        self.assertNotIn('context_ref', json.dumps(result))
        self.assertEqual(len(result['packages']), 1)

    def test_pending_stops_fresh_instead_of_hiding_incomplete_global_prefix(self):
        self.result['pending_operations'] = ['outside']
        self.assertFalse(self.reader.query()['fresh'])

    def test_future_disabled_fails_closed_on_new_cursor(self):
        self.value['include_future'] = False
        self.result['cursor'] = {'revision': 1, 'event_sha256': 'new'}
        self.assertFalse(self.reader.query()['fresh'])

    def test_clock_rollback_invalidates_existing_lease(self):
        self.reader.query()
        self.now -= dt.timedelta(seconds=1)
        self.assertFalse(self.reader.check_current())

    def test_missing_configuration_never_opens_formal_source(self):
        self.path.unlink()
        self.assertEqual(self.reader.query()['status'], 'not-configured')
        self.source.assert_not_called()
        self.query.assert_not_called()

    def test_write_context_cannot_enable(self):
        context = object()
        with patch.object(local, 'resume_local_context', return_value=context), \
             patch.object(sub, 'require_context', return_value={'host': None, 'record': {'mode': 'write'}}):
            with self.assertRaises(oc.OperationError):
                sub.enable_subscription(self.root, context_ref='ref', actor_ref='actor', host_ref='host',
                                        selection=[self.ref], include_future=True)

    def test_cli_explicit_inspect_and_bad_enable_arguments(self):
        from project_orrery_cli.operations import main
        with patch('project_orrery_cli.operations.inspect_subscription', return_value={'status': 'not-configured'}) as inspect:
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(['subscription-inspect', '--project', str(self.root)]), 0)
            inspect.assert_called_once()
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(['subscription-enable', '--project', str(self.root)]), 2)


class PublicationRulesTests(unittest.TestCase):
    def test_live_reader_rejects_redirected_common_locator(self):
        root, common = Path('project'), Path('common')
        host = SimpleNamespace(root=root, common=common)
        with patch.object(sub, '_paths', return_value=(root, Path('different'), Path('unused'), Path('unused'))):
            with self.assertRaisesRegex(oc.NeedsRevalidation, 'locator changed'):
                sub._read(host)

    def test_interrupted_temp_is_preserved_and_blocks_further_writes(self):
        with tempfile.TemporaryDirectory(prefix='orrery-sub-interrupt-') as tmp:
            directory = Path(tmp)
            evidence = directory / '.prepared-evidence'
            evidence.write_bytes(b'partial')
            with self.assertRaises(oc.NeedsRevalidation):
                sub._publication_clear(directory)
            self.assertEqual(evidence.read_bytes(), b'partial')


class SubscriptionSourceRulesTests(unittest.TestCase):
    """Identity/range decisions with verified-source seams, no native admission."""
    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('source rule process')))
        self.tmp = self.enterContext(tempfile.TemporaryDirectory(prefix='orrery-sub-source-'))
        self.root = Path(self.tmp)
        self.identity = {'root': [1, 1], 'common': [1, 2], 'store': [1, 3]}
        self.source = dict(anchor_ref='anchor', anchor_id='a', anchor_revision=1,
                           anchor_sha256='sha', author_ref='refs/heads/author', author_sha='old')
        self.snapshot = {'root_identity': [1, 1], 'store_identity': [1, 3]}
        self.catalog = {'packages': [{'workstream_id': 'task', 'binding': {'package_id': 'package'}}]}
        self.original = {'mode': 'read', 'schema_version': 3, 'context_id': 'context',
            'actor_ref': 'actor', 'host_ref': 'host', 'author_source': self.source,
            'source_fingerprints': [{'ref': 'git/orrery/operation-inputs-v1/source.json', 'sha256': oc.digest(self.snapshot)}]}
        self.host = SimpleNamespace(root=self.root, common=self.root, issuer=SimpleNamespace(directory=self.root),
            archive=SimpleNamespace(load=lambda ref: (self.original, self.catalog)))
        self.value = {'enabled': True, 'identity': copy.deepcopy(self.identity), 'source_context_ref': 'context',
            'source_sha256': oc.digest(self.original), 'catalog_sha256': oc.digest(self.catalog),
            'actor_ref': 'actor', 'host_ref': 'host', 'created_at': '2020-01-01T00:00:00Z',
            'selection': [op.binding_reference('task', self.catalog['packages'][0]['binding'])]}
        self.enterContext(patch.object(sub, '_identity', return_value=self.identity))
        self.enterContext(patch.object(sub, 'read_json', return_value=self.snapshot))
        self.anchor = self.enterContext(patch.object(local, '_anchor', return_value=({}, self.source)))
        self.highwater = self.enterContext(patch.object(local, '_highwater', return_value={}))

    def test_source_ref_advancement_does_not_expand_binding_selection(self):
        self.anchor.return_value = ({}, {**self.source, 'author_sha': 'new'})
        self.assertEqual(sub._source(self.host, self.value)[1], self.catalog)

    def test_identity_actor_catalog_selection_or_source_changes_reject(self):
        for key, value in [('identity', {'root': [2, 1]}), ('actor_ref', 'other'), ('host_ref', 'other'),
                           ('catalog_sha256', 'other'), ('source_sha256', 'other'),
                           ('selection', ['outside']), ('selection', []), ('selection', self.value['selection'] * 2)]:
            with self.subTest(field=key), self.assertRaises(oc.NeedsRevalidation):
                sub._source(self.host, {**self.value, key: value})

    def test_anchor_replacement_revocation_and_missing_trust_fail_closed(self):
        for key in ('anchor_id', 'anchor_revision', 'anchor_sha256', 'author_ref'):
            self.anchor.return_value = ({}, {**self.source, key: 'changed'})
            with self.subTest(field=key), self.assertRaises(oc.NeedsRevalidation):
                sub._source(self.host, self.value)
        self.anchor.side_effect = oc.NeedsRevalidation('revoked')
        with self.assertRaises(oc.NeedsRevalidation):
            sub._source(self.host, self.value)
        self.anchor.side_effect = None
        self.anchor.return_value = ({}, self.source)
        self.highwater.side_effect = oc.NeedsRevalidation('missing signed history')
        with self.assertRaises(oc.NeedsRevalidation):
            sub._source(self.host, self.value)

    def test_signed_snapshot_identity_and_hash_are_both_required(self):
        self.snapshot['store_identity'] = [9, 9]
        with self.assertRaises(oc.NeedsRevalidation):
            sub._source(self.host, self.value)


class SubscriptionUpdateRulesTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('pure update process')))
        self.enterContext(patch('socket.socket', side_effect=AssertionError('pure update network')))
        self.old_record = dict(project_ref='project', worktree_ref='tree', actor_ref='actor', host_ref='host',
            issuer_key_id='issuer', author_source=dict(anchor_ref='anchor', anchor_id='one', anchor_revision=1,
                anchor_sha256='hash', author_ref='refs/heads/author', author_sha='old'))
        self.new_record = copy.deepcopy(self.old_record)
        self.new_record['author_source']['author_sha'] = 'new'
        self.old_package = dict(workstream_id='task', binding=dict(plan_id='plan', package_id='pkg', scope_revision=1),
                                required_scopes=['capacity', 'normal', 'read'])
        self.new_package = copy.deepcopy(self.old_package)
        self.new_package['binding']['scope_revision'] = 2
        self.old = dict(enabled=True, identity='same', actor_ref='actor', host_ref='host', include_future=False,
                        source_context_ref='old')
        self.new = {**self.old, 'source_context_ref': 'new'}
        self.host = SimpleNamespace(archive=SimpleNamespace(load=lambda ref:
            (self.old_record, {'packages': [self.old_package]}) if ref == 'old' else
            (self.new_record, {'packages': [self.new_package]})))

    def compare(self):
        for value, record, package in ((self.old, self.old_record, self.old_package), (self.new, self.new_record, self.new_package)):
            value.update(source_sha256=oc.digest(record), catalog_sha256=oc.digest({'packages': [package]}),
                         selection=[op.binding_reference(package['workstream_id'], package['binding'])])
        sub._same_package(self.host, self.old, self.new)

    def test_same_package_new_binding_and_narrower_required_scopes(self):
        self.compare()
        self.new_package['required_scopes'] = ['normal']
        self.compare()

    def test_different_package_plan_workstream_or_required_expansion_refused(self):
        for field in ('package_id', 'plan_id'):
            saved = copy.deepcopy(self.new_package)
            self.new_package['binding'][field] = 'outside'
            with self.assertRaises(oc.NeedsRevalidation): self.compare()
            self.new_package = saved
        self.new_package['workstream_id'] = 'outside'
        with self.assertRaises(oc.NeedsRevalidation): self.compare()
        self.new_package['workstream_id'] = 'task'
        self.new_package['required_scopes'].append('outside')
        with self.assertRaises(oc.NeedsRevalidation): self.compare()

    def test_stop_identity_and_future_expansion_refused(self):
        for field, value in (('enabled', False), ('identity', 'other'), ('actor_ref', 'other'),
                             ('host_ref', 'other'), ('include_future', True)):
            original = self.new[field]
            self.new[field] = value
            with self.subTest(field=field), self.assertRaises(oc.NeedsRevalidation): self.compare()
            self.new[field] = original
        self.old['enabled'] = False
        with self.assertRaises(oc.NeedsRevalidation): self.compare()

    def test_project_worktree_and_trust_boundary_changes_refused(self):
        for field in ('project_ref', 'worktree_ref', 'actor_ref', 'host_ref', 'issuer_key_id'):
            original = self.new_record[field]
            self.new_record[field] = 'other'
            with self.subTest(field=field), self.assertRaises(oc.NeedsRevalidation): self.compare()
            self.new_record[field] = original
        self.new_record['author_source']['anchor_id'] = 'other'
        with self.assertRaises(oc.NeedsRevalidation): self.compare()

    def test_history_requires_all_predecessors_and_exact_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'subscription.json'
            directory = path.with_suffix('.history')
            directory.mkdir(mode=0o700)
            old = {**self.old, 'format': 'read-subscription-v1', 'revision': 1}
            old['source_context_ref'] = 'old'
            new = {**self.new, 'format': 'read-subscription-v2', 'revision': 2, 'previous_sha256': oc.digest(old)}
            self.host.issuer = SimpleNamespace(directory=Path(tmp))
            self.old_record['context_id'] = 'old'
            self.new_record['context_id'] = 'new'
            with patch.object(local, '_private_permissions'), patch.object(sub, '_same_package'), \
                 patch.object(sub, '_document', return_value=old):
                with self.assertRaises(oc.NeedsRevalidation): sub._history(self.host, path, new)
                (directory / '0000000001.json').write_text('retained')
                sub._history(self.host, path, new)
                with self.assertRaises(oc.NeedsRevalidation):
                    sub._history(self.host, path, {**new, 'previous_sha256': 'wrong'})
                with self.assertRaises(oc.NeedsRevalidation): sub._history(self.host, path, old)

    def test_cli_update_routes_explicit_arguments_only(self):
        from project_orrery_cli.operations import main
        with patch('project_orrery_cli.operations.read_json', return_value={'selection': ['binding'], 'expected_revision': 1}), \
             patch('project_orrery_cli.operations.update_subscription', return_value={'status': 'updated'}) as update, \
             redirect_stdout(io.StringIO()):
            self.assertEqual(main(['subscription-update', '--project', str(ROOT), '--context-ref', 'read', '--request', 'request.json']), 0)
            self.assertEqual(update.call_args.kwargs, {'context_ref': 'read', 'selection': ['binding'], 'expected_revision': 1})


class SubscriptionUpdatePublicationTests(unittest.TestCase):
    """Actual lock/history publication with explicit source/admission seams."""
    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('publication process')))
        self.tmp = self.enterContext(tempfile.TemporaryDirectory(prefix='orrery-update-publish-'))
        self.root = Path(self.tmp)
        self.path = self.root / 'subscription.json'
        self.old = dict(revision=1, include_future=True, enabled=True)
        self.original_bytes = json.dumps(self.old, indent=2).encode()
        self.path.write_bytes(self.original_bytes)
        self.host = SimpleNamespace(root=self.root, common=self.root, catalog={},
            issuer=SimpleNamespace(key_id='issuer', sign=lambda _: 'signature'))
        self.record = dict(mode='read', context_id='read', actor_ref='actor', host_ref='host')
        self.state = {'host': self.host, 'record': self.record}
        self.binding = {'package_id': 'one'}
        self.ref = op.binding_reference('task', self.binding)
        self.enterContext(patch.object(local, 'resume_local_context', return_value=object()))
        self.enterContext(patch.object(sub, 'require_context', return_value=self.state))
        self.enterContext(patch.object(sub, '_paths', return_value=(self.root, self.root, self.path, self.root / 'lock')))
        self.enterContext(patch.object(sub, '_read', return_value=self.old))
        self.enterContext(patch.object(sub, '_document', return_value=self.old))
        self.enterContext(patch.object(sub, '_source'))
        self.enterContext(patch.object(sub, '_same_package'))
        self.enterContext(patch.object(sub, '_identity', return_value='identity'))
        self.enterContext(patch.object(op, 'query_operations', return_value={'pending_operations': [],
            'cursor': {'revision': 1}, 'events': [{'kind': 'bind', 'revision': 1, 'workstream_id': 'task', 'payload': self.binding}]}))

    def update(self, expected=1):
        return sub.update_subscription(self.root, context_ref='read', selection=[self.ref], expected_revision=expected)

    def test_interrupted_update_keeps_original_and_exact_history_bytes(self):
        with patch.object(sub, 'replace_fence', side_effect=OSError('interrupted')):
            result = self.update()
        self.assertEqual(result['status'], 'indeterminate')
        self.assertIsNone(result['writes_performed'])
        self.assertEqual(self.path.read_bytes(), self.original_bytes)
        self.assertEqual((self.path.with_suffix('.history') / '0000000001.json').read_bytes(), self.original_bytes)
        # Repeating the unconfirmed publication must not overwrite its evidence.
        with patch.object(sub, 'replace_fence') as replacement:
            self.assertEqual(self.update()['status'], 'indeterminate')
            replacement.assert_not_called()

    def test_old_revision_count_limit_and_busy_lock_publish_nothing(self):
        with patch.object(sub, 'publish_record') as publish:
            with self.assertRaises(oc.OperationError): self.update(expected=0)
            with patch.object(sub, 'MAX_UPDATES', 0), self.assertRaises(oc.OperationError): self.update()
            with sub.domain_lock(self.root / 'lock'), self.assertRaises(ValueError): self.update()
            publish.assert_not_called()
        self.assertEqual(self.path.read_bytes(), self.original_bytes)

    def test_oversized_update_is_rejected_before_history_publication(self):
        self.record['context_id'] = 'x' * (128 * 1024)
        with patch.object(sub, 'publish_record') as publish:
            with self.assertRaisesRegex(oc.OperationError, 'byte limit'): self.update()
            publish.assert_not_called()


class SignedSubscriptionHistoryTests(unittest.TestCase):
    def test_real_private_codec_and_v2_history_without_git(self):
        with tempfile.TemporaryDirectory(prefix='orrery-signed-history-') as tmp, \
             patch('subprocess.Popen', side_effect=AssertionError('codec process')):
            root = Path(tmp)
            common = root / '.git'
            common.mkdir()
            issuer = local._LocalIssuer(common, create=True)
            path = issuer.directory / 'subscription.json'
            record = dict(context_id='source', project_ref='project', worktree_ref='tree', actor_ref='actor',
                host_ref='host', issuer_key_id=issuer.key_id, author_source=dict(anchor_ref='anchor', anchor_id='one',
                    anchor_revision=1, anchor_sha256='hash', author_ref='refs/heads/author'))
            package = dict(workstream_id='task', binding=dict(plan_id='plan', package_id='pkg'), required_scopes=['one'])
            catalog = {'packages': [package]}
            host = SimpleNamespace(root=root, common=common, issuer=issuer,
                                   archive=SimpleNamespace(load=lambda _: (record, catalog)))
            with patch.object(sub, '_paths', return_value=(root, common, path, path.with_suffix('.lock'))):
                old = dict(format='read-subscription-v1', revision=1, enabled=True, source_context_ref='source',
                    source_sha256=oc.digest(record), catalog_sha256=oc.digest(catalog), identity='same',
                    actor_ref='actor', host_ref='host', selection=[op.binding_reference('task', package['binding'])],
                    include_future=True, initial_cursor={'revision': 0}, created_at=sub._now().isoformat())
                with sub.domain_lock(path.with_suffix('.lock')):
                    old = sub._save(host, old)
                self.assertEqual(sub._read(host), old)
                original = path.read_bytes()
                history = path.with_suffix('.history')
                sub._create_history_directory(history)
                sub.publish_record(history / '0000000001.json', original)
                value = {**old, 'format': 'read-subscription-v2', 'revision': 2, 'previous_sha256': oc.digest(old)}
                value.pop('signature')
                value['signature'] = issuer.sign(value)
                sub.replace_fence(path, oc.canonical(value))
                self.assertEqual(sub._read(host), value)
                self.assertEqual((history / '0000000001.json').read_bytes(), original)


class NativeSubscriptionUpdateTests(unittest.TestCase):
    def test_one_real_same_package_update_preserves_history_and_reads_new_delivery(self):
        from tests.test_task_operation_projection import PipelineRun
        from tests.test_graph_operation_http import isolated_io
        from project_orrery_observatory.task_operation_projection import TaskOperationReader
        started = time.monotonic()
        with isolated_io() as audit:
            run = PipelineRun()
            try:
                run.bind()
                root, old_ref = run.project.root, run.ref
                old_binding = run.binding_ref
                self.assertEqual(sub.enable_subscription(root, context_ref=old_ref, actor_ref='agent-one',
                    host_ref='host-one', selection=[old_binding], include_future=True)['status'], 'enabled')
                path = sub._paths(root)[2]
                original_bytes = path.read_bytes()
                graph = TaskOperationReader(root, run.host.common)
                graph.refresh_subscription()
                self.assertEqual(graph.snapshot()['packages'][0]['binding_ref'], old_binding)
                p = run.project
                p.policy['revision'] += 1
                p.grant.update(revision=2, registry_revision=2, scope_revision=2)
                p.author_documents()
                p.author_update()
                p.admit(scope_revision=2)
                prepared = p.prepare()
                run.context = prepared['context']
                run.binding = oc.require_context(run.context)['host'].catalog['packages'][0]['binding']
                next_read = p.prepare(mode='read', history_ref=prepared['descriptor']['context_id'])
                new_ref = next_read['descriptor']['context_id']
                run.bind()
                new_binding = run.binding_ref
                self.assertNotEqual(old_binding, new_binding)
                still_old = sub.SubscriptionReader(root).query()
                self.assertEqual([p['binding_ref'] for p in still_old['snapshot']['packages']], [old_binding])
                result = sub.update_subscription(root, context_ref=new_ref, selection=[new_binding], expected_revision=1)
                self.assertEqual(result['status'], 'updated', result)
                self.assertEqual(result['revision'], 2)
                self.assertEqual((path.with_suffix('.history') / '0000000001.json').read_bytes(), original_bytes)
                self.assertEqual(json.loads(path.read_bytes())['format'], 'read-subscription-v2')
                with patch('subprocess.Popen', side_effect=AssertionError('request child')):
                    self.assertEqual(graph.snapshot()['status'], 'stale')
                    self.assertFalse(graph.snapshot()['fresh'])
                graph._next_read = 0
                graph.refresh_subscription()
                self.assertEqual([p['binding_ref'] for p in graph.snapshot()['packages']], [new_binding])
                run.call('delivery', run.delivery())
                graph._next_read = 0
                graph.refresh_subscription()
                visible = graph.snapshot()
                self.assertEqual(visible['cursor']['revision'], 3)
                self.assertEqual([e['kind'] for e in visible['events']], ['bind', 'delivery'])
                self.assertEqual(visible['packages'][0]['delivery']['completeness'], 'complete')
                retained = path.read_bytes()
                with self.assertRaises(oc.OperationError):
                    sub.update_subscription(root, context_ref=new_ref, selection=[new_binding], expected_revision=1)
                with patch.object(sub, 'MAX_UPDATES', 1), self.assertRaises(oc.OperationError):
                    sub.update_subscription(root, context_ref=new_ref, selection=[new_binding], expected_revision=2)
                self.assertEqual(path.read_bytes(), retained)
                revoked = run.host.issuer.directory / ('revoked-' + oc.digest(old_ref))
                revoked.write_bytes(b'temporary revoked source')
                with self.assertRaises(oc.NeedsRevalidation):
                    sub.update_subscription(root, context_ref=new_ref, selection=[new_binding], expected_revision=2)
                self.assertFalse(graph._subscription.check_current())
                revoked.unlink()  # Remove only this temporary fixture injection.
                self.assertEqual(sub.disable_subscription(root, expected_revision=2)['status'], 'disabled')
                disabled_bytes = path.with_suffix('.disabled.json').read_bytes()
                with self.assertRaises(oc.NeedsRevalidation):
                    sub.update_subscription(root, context_ref=new_ref, selection=[new_binding], expected_revision=3)
                self.assertFalse(sub.SubscriptionReader(root).query()['fresh'])
                self.assertEqual(path.with_suffix('.disabled.json').read_bytes(), disabled_bytes)
                self.assertEqual((path.with_suffix('.history') / '0000000001.json').read_bytes(), original_bytes)
                self.assertEqual(audit['violations'], [])
            finally:
                run.close()
                print(json.dumps({'subscription_update_git_children': audit['children'],
                                  'elapsed_seconds': round(time.monotonic() - started, 3)}), flush=True)


class NativeSubscriptionTests(unittest.TestCase):
    def test_temporary_signed_restart_expiry_increment_and_fail_closed(self):
        from tests.test_task_operation_projection import PipelineRun
        children = []
        original_popen = subprocess.Popen
        started = time.monotonic()
        def bounded(args, *rest, **kwargs):
            if len(children) >= 350:
                raise AssertionError('subscription test subprocess ceiling')
            cwd = Path(kwargs.get('cwd') or (args[args.index('-C') + 1] if '-C' in args else tempfile.gettempdir())).resolve()
            if not cwd.is_relative_to(Path(tempfile.gettempdir()).resolve()):
                raise AssertionError('child target outside disposable directory')
            if kwargs.get('shell') or (Path(str(args[0])).stem.lower() != 'git' and str(args[0]) != sys.executable):
                raise AssertionError('unsupported child')
            kwargs['env'] = {**kwargs.get('env', os.environ), 'GIT_CONFIG_NOSYSTEM': '1',
                             'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_ALLOW_PROTOCOL': 'file', 'GIT_TERMINAL_PROMPT': '0'}
            if os.name == 'nt':
                kwargs['creationflags'] = kwargs.get('creationflags', 0) | subprocess.CREATE_NO_WINDOW
            process = original_popen(args, *rest, **kwargs)
            children.append(process)
            return process
        with patch('subprocess.Popen', side_effect=bounded), \
             patch('socket.socket', side_effect=AssertionError('network forbidden')):
            run = PipelineRun()
            try:
                run.bind()
                root = run.project.root
                self.assertEqual(sub.inspect_subscription(root)['status'], 'not-configured')
                enabled = sub.enable_subscription(root, context_ref=run.ref, actor_ref='agent-one', host_ref='host-one',
                    selection=[run.binding_ref], include_future=True)
                self.assertEqual(enabled['status'], 'enabled', enabled)
                reader = sub.SubscriptionReader(root)
                first = reader.query()
                self.assertTrue(first['fresh'], first)
                self.assertEqual(first['snapshot']['cursor']['revision'], 1)
                files_before = sorted(str(p.relative_to(run.host.private)) for p in run.host.private.rglob('*'))
                future = oc.timestamp(run.read_prepared['descriptor']['expires_at']) + dt.timedelta(seconds=1)
                with patch.object(sub, '_now', return_value=future), \
                     patch.object(sub, '_save', side_effect=AssertionError('renewal published')):
                    for _ in range(3):
                        restored = sub.SubscriptionReader(root).query()
                        self.assertTrue(restored['fresh'], restored)
                self.assertEqual(files_before, sorted(str(p.relative_to(run.host.private)) for p in run.host.private.rglob('*')))
                code = '''import datetime as dt,json,sys
from unittest.mock import patch
from project_orrery_core import read_subscription as s
with patch.object(s, '_now', return_value=dt.datetime.fromisoformat(sys.argv[2])), patch('subprocess.Popen', side_effect=AssertionError('child reader Git')), patch('socket.socket', side_effect=AssertionError('child reader network')):
 print(json.dumps(s.SubscriptionReader(sys.argv[1]).query()))
'''
                child = subprocess.run([sys.executable, '-B', '-c', code, str(root), future.isoformat()],
                    cwd=root, env={**os.environ, 'PYTHONPATH': str(ROOT / 'packages/project-orrery-core/src')},
                    capture_output=True, text=True, timeout=25, check=True)
                self.assertTrue(json.loads(child.stdout)['fresh'], child.stdout)
                delivered = run.call('delivery', run.delivery())
                updated = reader.query()
                self.assertTrue(updated['fresh'], updated)
                self.assertEqual(updated['snapshot']['cursor']['revision'], delivered['event']['revision'])
                self.assertEqual([e['kind'] for e in updated['snapshot']['events']], ['bind', 'delivery'])
                self.assertNotIn(run.ref, json.dumps(updated))
                # Genuine local read capability cannot create a new operation.
                with self.assertRaises(oc.OperationError):
                    op.record_operation(reader._read_context(), workstream_id='task-one', kind='bind',
                        payload=run.binding, binding_ref=None, expected_revision=2, idempotency_key='forbidden-new-write')
                path = sub._paths(root)[2]
                original = path.read_bytes()
                path.write_bytes(original.replace(b'"include_future":true', b'"include_future":false'))
                self.assertFalse(sub.SubscriptionReader(root).query()['fresh'])
                path.write_bytes(original)
                key = run.host.issuer.path
                saved_key = key.with_name('test-retained-key')
                key.rename(saved_key)
                try:
                    self.assertFalse(sub.SubscriptionReader(root).query()['fresh'])
                    self.assertFalse(key.exists())
                finally:
                    saved_key.rename(key)
                revoked = run.host.issuer.directory / ('revoked-' + oc.digest(run.ref))
                revoked.write_bytes(b'revoked')
                self.assertFalse(reader.check_current())
                revoked.unlink()  # Restore only this disposable injected condition.
                self.assertEqual(sub.disable_subscription(root, expected_revision=1)['status'], 'disabled')
                self.assertFalse(reader.check_current())
                self.assertFalse(sub.SubscriptionReader(root).query()['fresh'])
                self.assertEqual(sub.inspect_subscription(root)['status'], 'disabled')
                with self.assertRaises(oc.OperationError):
                    sub.enable_subscription(root, context_ref=run.ref, actor_ref='agent-one', host_ref='host-one',
                        selection=[run.binding_ref], include_future=True)
            finally:
                run.close()
                self.assertTrue(all(child.poll() is not None for child in children))
                print(json.dumps({'native_subscription_children': len(children),
                                  'elapsed_seconds': round(time.monotonic() - started, 3)}), flush=True)


if __name__ == '__main__':
    unittest.main()
