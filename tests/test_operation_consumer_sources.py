"""Real committed sources and Local receipts; no real project admission or services."""
from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'packages/project-orrery-core/src'))
from project_orrery_core import operation_consumer_sources as consumer
from project_orrery_core import operation_context as oc, task_operations as op, feedback_coverage as fb
from project_orrery_core.operation_source_evidence import record_source
from tests.test_local_operation_adapter import LocalProject


def annotation(marker, value):
    return marker + '\n```json\n' + json.dumps(value, ensure_ascii=False) + '\n```\n'


class DomainProject(LocalProject):
    def __init__(self):
        super().__init__()
        self.data = json.loads((ROOT / 'tests/fixtures/task-operations/consumer-domain.json').read_text(encoding='utf-8'))
        self.plan_body = (self.root / self.plan_path).read_text(encoding='utf-8')
        self.plan_body = self.plan_body.replace('id="package-a"', 'id="package-package-a"').replace(
            '### Package A', '### Package package-a: 消费者工作')
        self.grant['anchor'] = self.review['anchor'] = 'package-package-a'
        self.domain_path = 'docs/consumer-domain.md'
        self.source_ref = 'refs/heads/consumer-sources'
        config = json.loads((self.root / '.project-orrery.json').read_text())
        config.setdefault('collaboration', {})['integration_ref'] = self.source_ref
        self.write('.project-orrery.json', json.dumps(config))
        self.write_sources()
        self.commit('Explicit temporary consumer source declarations')
        self.source_sha = self.git('rev-parse', 'HEAD').strip()
        self.git('update-ref', self.source_ref, self.source_sha)
        self.grant['plan_sha'] = self.source_sha
        self.review['plan_sha'] = self.source_sha
        self.author_documents()
        self.author_update()
        self.admit()
        issued = self.prepare()
        self.context = issued['context']
        self.binding = oc.require_context(self.context)['host'].catalog['packages'][0]['binding']
        self.read = self.prepare(mode='read', history_ref=issued['descriptor']['context_id'])['context']
        self.revision = 0
        self.binding_ref = None

    def write_sources(self):
        self.write(self.domain_path, annotation(consumer.DOMAIN_MARKER, self.data['domain']))
        self.write(self.data['domain']['registry_path'], annotation('<!-- orrery:plan-packages:v1 -->', self.data['registry']))
        self.write(self.data['domain']['input_groups_path'], annotation(consumer.INPUTS_MARKER, self.data['inputs']))
        self.write(self.plan_path, self.plan_body + annotation(consumer.COVERAGE_MARKER, self.data['coverage']))

    def publish_sources(self):
        self.write_sources()
        self.commit('Change temporary consumer declarations')
        self.git('update-ref', self.source_ref, self.git('rev-parse', 'HEAD').strip())

    def prepared_domain(self):
        return consumer.prepare_consumer_domain(self.root, self.domain_path, read_context=self.read)

    def call(self, kind, payload):
        result = op.record_operation(self.context, workstream_id='task-one', kind=kind, payload=payload,
            binding_ref=None if kind == 'bind' else self.binding_ref,
            expected_revision=self.revision, idempotency_key='consumer-op-' + str(self.revision + 1))
        self.revision = result['event']['revision']
        if kind == 'bind':
            self.binding_ref = result['result']['binding_ref']
        return result

    def accepted_close(self):
        record_source(self.context, source_type='validation', source_ref='validation:consumer',
                      payload={**self.validation, 'evidence_ref': 'docs/validation-input.json'})
        delivery = {'delivery_ref': 'delivery:one', 'head_oid': self.version, 'artifact_sha256': None,
                    'coverage': self.coverage, 'remaining_scope': [], 'validation_refs': ['validation:consumer'],
                    'review_refs': [], 'completeness': 'complete'}
        self.call('delivery', delivery)
        record_source(self.context, source_type='delivery', source_ref='delivery:consumer', payload=delivery)
        feedback = fb.build_feedback(feedback_id='consumer-feedback', revision=1, previous_event_sha256=None,
            idempotency_key='consumer-feedback', recorded_at='2026-09-09T00:00:00Z',
            source={'kind': 'unverified-external', 'member_id': 'agent-one', 'evidence_ref': 'user:consumer'},
            coverage=[{'workstream_id': 'task-one', 'delivery_ref': x['delivery_ref'], 'head_oid': x['version'],
                       'scope_ref': x['scope_ref'], 'decision': 'accepted'} for x in self.coverage], supersedes=[], note='')
        receipt = record_source(self.context, source_type='user-feedback', source_ref='acceptance:consumer',
            payload={'feedback': feedback, 'coverage': self.coverage}, user_feedback_ref='user:consumer')
        self.call('feedback', {'feedback_ref': 'acceptance:consumer#feedback', 'feedback_sha256': oc.digest(feedback),
            'source_receipt_ref': 'acceptance:consumer', 'source_receipt_sha256': receipt['source_sha256'],
            'policy_ref': self.policy_path, 'actor_ref': 'agent-one', 'user_feedback_ref': 'user:consumer', 'coverage': self.coverage})
        return self.call('close', {'coverage': self.coverage, 'reason': 'completed', 'evidence_refs': ['delivery:consumer']})['event']


class ConsumerDomainTests(unittest.TestCase):
    def test_current_closure_stop_and_feedback_rules(self):
        coverage = {'plan_id': 'p', 'package_id': 'a', 'scope_ref': 's', 'delivery_ref': 'd', 'version': 'v'}
        key = op._coverage_key(coverage)
        state = {'closed': True, 'closed_coverage': [coverage], 'current_delivery': 'd',
                 'deliveries': {'d': {'completeness': 'complete', 'coverage': [coverage], 'remaining_scope': []}},
                 'last_close': {'revision': 3, 'operation_id': 'close', 'payload': {'reason': 'completed', 'coverage': [coverage]}},
                 'binding_ref': 'binding', 'workstream_id': 'task', 'feedback': {},
                 'acceptance': {key: [{'feedback_id': 'accepted', 'revision': 1, 'decision': 'accepted', 'active': True}]}}
        def feedback(reason, *, old=False, verified=True, supersedes=False):
            item = {**coverage, **({'version': 'old'} if old else {})}
            state['feedback']['f'] = {'source': 'agent-transcribed' if verified else 'unverified', 'coverage': [item],
                'feedback': {'coverage': [{'workstream_id': 'task', 'delivery_ref': item['delivery_ref'],
                    'head_oid': item['version'], 'scope_ref': item['scope_ref'], 'decision': reason}],
                    'supersedes': [{'feedback_id': 'accepted', 'revision': 1}] if supersedes else []}}
            return [{'kind': 'feedback', 'binding_ref': 'binding', 'revision': 4, 'payload': {'feedback_ref': 'f'}}]
        for close_reason in ('completed', 'cancelled', 'superseded'):
            state['last_close']['payload']['reason'] = close_reason
            with self.subTest(close_reason=close_reason):
                self.assertEqual(consumer.current_closure(state, [])['status'], 'closed')
                for decision in ('rejected', 'changes-requested'):
                    events = feedback(decision)
                    self.assertEqual(consumer.current_closure(state, events)['status'], 'unknown')
                    state['last_close']['revision'] = 5
                    self.assertEqual(consumer.current_closure(state, events)['status'], 'closed')
                    state['last_close']['revision'] = 3
                self.assertEqual(consumer.current_closure(state, feedback('rejected', old=True))['status'], 'closed')
                self.assertEqual(consumer.current_closure(state, feedback('rejected', verified=False))['status'], 'closed')
                self.assertEqual(consumer.current_closure(state, feedback('accepted', supersedes=True))['status'],
                                 'unknown' if close_reason == 'completed' else 'closed')
                for gap in ('partial', 'remaining', 'coverage'):
                    invalid = copy.deepcopy(state)
                    if gap == 'partial': invalid['deliveries']['d']['completeness'] = 'partial'
                    elif gap == 'remaining': invalid['deliveries']['d']['remaining_scope'] = ['s']
                    else: invalid['closed_coverage'] = []
                    self.assertEqual(consumer.current_closure(invalid, [])['status'], 'open')
                state['acceptance'][key][0]['decision'] = 'conflicted'
                self.assertEqual(consumer.current_closure(state, [])['status'], 'unknown' if close_reason == 'completed' else 'closed')
                state['acceptance'][key][0]['decision'] = 'accepted'

    def test_post_close_negative_feedback_requires_new_valid_closure(self):
        p = self.project()
        p.call('bind', p.binding)
        prepared = p.prepared_domain()
        close = p.accepted_close()
        self.assertEqual(self.statuses(self.query(prepared, p.read))['package-b'], 'none')
        feedback = fb.build_feedback(feedback_id='consumer-negative', revision=1, previous_event_sha256=None,
            idempotency_key='consumer-negative', recorded_at='2026-09-09T00:00:01Z',
            source={'kind': 'unverified-external', 'member_id': 'agent-one', 'evidence_ref': 'user:negative'},
            coverage=[{'workstream_id': 'task-one', 'delivery_ref': x['delivery_ref'], 'head_oid': x['version'],
                       'scope_ref': x['scope_ref'], 'decision': 'changes-requested'} for x in p.coverage],
            supersedes=[{'feedback_id': 'consumer-feedback', 'revision': 1}], note='')
        receipt = record_source(p.context, source_type='user-feedback', source_ref='feedback:negative',
            payload={'feedback': feedback, 'coverage': p.coverage}, user_feedback_ref='user:negative')
        p.call('feedback', {'feedback_ref': 'feedback:negative#feedback', 'feedback_sha256': oc.digest(feedback),
            'source_receipt_ref': 'feedback:negative', 'source_receipt_sha256': receipt['source_sha256'],
            'policy_ref': p.policy_path, 'actor_ref': 'agent-one', 'user_feedback_ref': 'user:negative', 'coverage': p.coverage})
        raw = op.query_operations(p.read)
        self.assertTrue(raw['packages'][0]['closed'])
        invalid = self.query(prepared, p.read)
        self.assertEqual(self.statuses(invalid)['package-b'], 'unknown')
        producer = next(row for row in invalid['packages'] if row['package_id'] == 'package-a')
        self.assertEqual(producer['current_closure']['status'], 'unknown')
        self.assertEqual(producer['consumer_status'], 'none')
        request = {'close_event_sha256': close['event_sha256'], 'coverage': p.coverage, 'reason': 'Explicit new stop decision'}
        record_source(p.context, source_type='reopen-request', source_ref='reopen:negative', payload=request, user_feedback_ref='user:reopen')
        p.call('reopen', {**request, 'close_operation_id': close['operation_id'], 'close_revision': close['revision'],
                          'evidence_refs': ['reopen:negative']})
        p.call('close', {'coverage': p.coverage, 'reason': 'cancelled', 'evidence_refs': ['delivery:consumer']})
        stopped = self.query(prepared, p.read)
        self.assertEqual(self.statuses(stopped)['package-b'], 'none')
        stopped_producer = next(row for row in stopped['packages'] if row['package_id'] == 'package-a')
        self.assertEqual(stopped_producer['current_closure']['reason'], 'cancelled')
        self.assertEqual(op.query_operations(p.read)['packages'][0]['acceptance'][0]['decision'], 'changes-requested')

    def test_formal_plan_anchor_rejects_fenced_and_headingless_blocks(self):
        binding = {'package_id': 'package-a', 'anchor': 'package-package-a'}
        raw = '<a id="package-package-a"></a>\n### Package package-a: 工作\n\nPackage ID: package-a\nPurpose: Bounded work\n'
        self.assertTrue(consumer._plan_anchor_valid(raw, binding))
        self.assertFalse(consumer._plan_anchor_valid('```markdown\n' + raw + '```\n', binding))
        self.assertFalse(consumer._plan_anchor_valid(raw.replace('### Package package-a: 工作\n', ''), binding))
        self.assertFalse(consumer._plan_anchor_valid(raw.replace('### Package package-a: 工作', '### Package A'), binding))
        self.assertFalse(consumer._plan_anchor_valid(raw + raw, binding))
        self.assertFalse(consumer._plan_anchor_valid(raw, {**binding, 'anchor': 'other-anchor'}))

    def project(self):
        project = DomainProject()
        self.addCleanup(project.close)
        return project

    def query(self, prepared, read):
        with patch('subprocess.run', side_effect=AssertionError('ordinary consumer query launched Git')):
            return consumer.query_consumer_domain(prepared, read)

    def statuses(self, value):
        return {item['package_id']: item['consumer_status'] for item in value['packages']}

    def test_current_prefix_close_reopen_and_opaque_context_boundaries(self):
        p = self.project()
        prepared = p.prepared_domain()
        value = self.query(prepared, p.read)
        self.assertEqual(value['completeness'], 'complete')
        self.assertEqual(self.statuses(value), {'package-a': 'none', 'package-b': 'unknown'})
        self.assertEqual(value['operation_authority_currentness'], 'historical-not-revalidated')
        p.call('bind', p.binding)
        self.assertEqual(self.statuses(self.query(prepared, p.read))['package-b'], 'unknown')
        prepared = p.prepared_domain()
        active = self.query(prepared, p.read)
        self.assertEqual(self.statuses(active)['package-b'], 'present')
        close = p.accepted_close()
        closed = self.query(prepared, p.read)
        self.assertEqual(self.statuses(closed)['package-b'], 'none')
        self.assertGreater(closed['cursor']['revision'], active['cursor']['revision'])
        request = {'close_event_sha256': close['event_sha256'], 'coverage': p.coverage, 'reason': 'Explicit temporary reopen'}
        record_source(p.context, source_type='reopen-request', source_ref='reopen:consumer', payload=request, user_feedback_ref='user:reopen')
        reopen = {**request, 'close_operation_id': close['operation_id'], 'close_revision': close['revision'], 'evidence_refs': ['reopen:consumer']}
        replace = oc.os.replace
        def interrupt(source, target):
            replace(source, target)
            if Path(target).parent.name == 'events':
                raise OSError('temporary interruption after durable intent')
        with patch.object(oc.os, 'replace', side_effect=interrupt), self.assertRaises(OSError):
            p.call('reopen', reopen)
        pending = self.query(prepared, p.read)
        self.assertEqual(self.statuses(pending)['package-b'], 'unknown')
        self.assertIn('operation-prefix-pending', pending['reason_codes'])
        p.call('reopen', reopen)
        self.assertEqual(self.statuses(self.query(prepared, p.read))['package-b'], 'present')
        self.assertEqual(self.query(prepared, p.context)['completeness'], 'unknown')
        self.assertEqual(self.query({'complete': True}, p.read)['completeness'], 'unknown')
        self.assertEqual(self.query(consumer.PreparedConsumerDomain(), p.read)['completeness'], 'unknown')
        value['source_versions'].clear()
        self.assertTrue(self.query(prepared, p.read)['source_versions'])
        foreign = self.project()
        self.assertEqual(self.query(prepared, foreign.read)['completeness'], 'unknown')
        self.assertFalse(closed['execution_capability'])
        self.assertFalse(closed['writes_performed'])
        self.assertEqual(closed['source_write_authority'], 'not-granted')
        # A second real binding for the same registered package is not guessed away.
        from project_orrery_core import collaboration as c
        from project_orrery_core.worktree_participation import declare_worktree_participation
        p.grant['scope_revision'] = 2
        p.author_update()
        c.write_workstream_session(p.root, workstream_id='task-one', primary_subsystem_id='project-structure',
            expected_writes=['feature.txt'], member_id='agent-one', host_id='host-one', scope_revision=2,
            evidence_freshness='current', lifecycle_phase='implementing')
        status = c.inspect_worktree_status(p.root)
        session = status['session']['record']
        scope = c.collect_scope_observation(p.root, session=session, worktree_status=status)
        session.update(scope_observation=scope, scope_fingerprint=scope['scope_fingerprint'])
        c._write_private_session(p.root, session)
        declare_worktree_participation(p.root, participant_kind='workstream', workstream_id='task-one',
            workstream_role='primary', expected_revision=p.participation_revision)
        p.context = p.prepare()['context']
        p.binding = oc.require_context(p.context)['host'].catalog['packages'][0]['binding']
        p.call('bind', p.binding)
        self.assertEqual(self.statuses(self.query(prepared, p.read))['package-b'], 'unknown')

    def test_source_and_registry_changes_invalidate_even_when_old_bytes_return(self):
        p = self.project()
        p.call('bind', p.binding)
        prepared = p.prepared_domain()
        path = p.root / p.data['domain']['input_groups_path']
        original = path.read_bytes()
        path.write_bytes(original + b'\nChanged source\n')
        self.assertEqual(self.query(prepared, p.read)['completeness'], 'unknown')
        path.write_bytes(original)
        self.assertEqual(self.query(prepared, p.read)['completeness'], 'unknown')
        fresh = p.prepared_domain()
        self.assertEqual(self.query(fresh, p.read)['completeness'], 'complete')
        p.data['registry']['revision'] = 2
        p.publish_sources()
        self.assertEqual(self.query(fresh, p.read)['completeness'], 'unknown')
        changed = self.query(p.prepared_domain(), p.read)
        self.assertEqual(changed['completeness'], 'unknown')
        self.assertIn('input-registry-version-mismatch', changed['reason_codes'])
        p.data['inputs']['registry_revision'] = 2
        for declaration in p.data['coverage']['declarations']:
            declaration['registry_revision'] = 2
        p.publish_sources()
        updated = self.query(p.prepared_domain(), p.read)
        self.assertEqual(updated['completeness'], 'complete')
        self.assertEqual(self.statuses(updated)['package-b'], 'unknown')

    def test_changed_plan_cannot_reuse_closed_binding(self):
        """Same IDs/path/revision are not proof that an old close covers new work."""
        p = self.project()
        p.call('bind', p.binding)
        p.accepted_close()
        original = self.query(p.prepared_domain(), p.read)
        original_blob = original['source_versions'][p.plan_path]['blob']
        self.assertEqual(self.statuses(original)['package-b'], 'none')
        registry = copy.deepcopy(p.data['registry'])

        # Control: unrelated repository commits do not change the bound Plan.
        p.write('docs/unrelated.md', '# Unrelated temporary note\n')
        p.commit('Unrelated commit with unchanged consumer Plan')
        p.git('update-ref', p.source_ref, p.git('rev-parse', 'HEAD').strip())
        unchanged = self.query(p.prepared_domain(), p.read)
        self.assertNotEqual(p.binding['authority_sha'], unchanged['authority_sha'])
        self.assertEqual(unchanged['source_versions'][p.plan_path]['blob'], original_blob)
        self.assertEqual(self.statuses(unchanged)['package-b'], 'none')

        # Only the scope Plan changes. Registry revision, IDs and path stay fixed.
        p.plan_body = p.plan_body.replace('Build the bounded feature', 'Build the expanded bounded feature')
        p.publish_sources()
        changed = self.query(p.prepared_domain(), p.read)
        self.assertEqual(p.data['registry'], registry)
        self.assertNotEqual(changed['source_versions'][p.plan_path]['blob'], original_blob)
        self.assertEqual(changed['cursor'], original['cursor'])
        evidence = {'binding_plan_sha': p.binding['authority_sha'], 'binding_plan_path': p.binding['plan_path'],
                    'registry_revision_unchanged': registry['revision'], 'closed_operation_cursor': changed['cursor'],
                    'original_plan_blob': original_blob, 'changed_plan_blob': changed['source_versions'][p.plan_path]['blob'],
                    'unrelated_commit_status': self.statuses(unchanged)['package-b'],
                    'changed_plan_status': self.statuses(changed)['package-b'], 'git_calls': changed['git_calls']}
        print('consumer Plan version regression: ' + json.dumps(evidence, sort_keys=True))
        self.assertEqual(self.statuses(changed)['package-b'], 'unknown', evidence)
        self.assertIn('consumer-binding-plan-needs-revalidation',
                      next(row for row in changed['packages'] if row['package_id'] == 'package-b')['reason_codes'])

    def test_prepared_binding_context_and_version_budget(self):
        p = self.project()
        no_context = consumer.prepare_consumer_domain(p.root, p.domain_path)
        before_binding = p.prepared_domain()
        p.call('bind', p.binding)
        self.assertEqual(self.statuses(self.query(before_binding, p.read))['package-b'], 'unknown')
        checked = p.prepared_domain()
        self.assertEqual(self.statuses(self.query(checked, p.read))['package-b'], 'present')
        p.accepted_close()
        self.assertEqual(self.statuses(self.query(no_context, p.read))['package-b'], 'unknown')
        self.assertEqual(self.statuses(self.query(before_binding, p.read))['package-b'], 'unknown')
        closed = self.query(checked, p.read)
        self.assertEqual(self.statuses(closed)['package-b'], 'none')
        self.assertEqual(closed['binding_plan_versions'][p.binding_ref]['blob'],
                         closed['source_versions'][p.plan_path]['blob'])
        self.assertLess(closed['prepared_operation_cursor']['revision'], closed['cursor']['revision'])
        closed['binding_plan_versions'].clear()
        self.assertTrue(self.query(checked, p.read)['binding_plan_versions'])

        with self.assertRaises(ValueError):
            consumer.prepare_consumer_domain(p.root, p.domain_path, read_context=p.context)
        foreign = self.project()
        with self.assertRaises(ValueError):
            consumer.prepare_consumer_domain(p.root, p.domain_path, read_context=foreign.read)
        self.assertEqual(consumer.MAX_HISTORICAL_PLAN_VERSIONS, 128)
        with patch.object(consumer, 'MAX_HISTORICAL_PLAN_VERSIONS', 0), \
             patch.object(consumer, '_historical_plan_blob', side_effect=AssertionError('read beyond version budget')), \
             self.assertRaisesRegex(ValueError, 'historical-plan-version-count-limit'):
            p.prepared_domain()
        with patch.object(consumer, 'MAX_HISTORICAL_PLAN_VERSIONS', 1):
            self.assertEqual(self.statuses(self.query(p.prepared_domain(), p.read))['package-b'], 'none')

        # A revoked reader cannot publish preparation after historical Git reads.
        original = consumer._historical_plan_blob
        def revoke_after_read(*args):
            blob = original(*args)
            state = oc.require_context(p.read)
            marker = state['host'].issuer.directory / ('revoked-' + oc.digest(state['record']['context_id']))
            marker.write_text('revoke isolated reader during preparation', encoding='utf-8')
            return blob
        with patch.object(consumer, '_historical_plan_blob', side_effect=revoke_after_read), self.assertRaises(ValueError):
            p.prepared_domain()

    def test_declarations_missing_duplicate_extra_and_dangling_do_not_become_complete(self):
        p = self.project()
        original = copy.deepcopy(p.data)
        changes = [
            lambda d: d['coverage']['declarations'].pop(),
            lambda d: d['coverage']['declarations'].append(copy.deepcopy(d['coverage']['declarations'][0])),
            lambda d: d['coverage']['declarations'][0].update(input_ids=[]),
            lambda d: d['inputs']['groups'][0].update(consumer_package_id='outside'),
            lambda d: d['inputs']['groups'][0]['inputs'][0].update(producer_package_id='outside'),
            lambda d: d['inputs']['groups'][0]['inputs'].append(copy.deepcopy(d['inputs']['groups'][0]['inputs'][0])),
            lambda d: d['coverage']['declarations'].append({'plan_id': 'plan-one', 'package_id': 'outside', 'registry_revision': 1, 'input_ids': []}),
        ]
        for change in changes:
            p.data = copy.deepcopy(original)
            change(p.data)
            p.publish_sources()
            value = self.query(p.prepared_domain(), p.read)
            self.assertEqual(value['completeness'], 'unknown')
            self.assertNotIn('none', self.statuses(value).values())
        p.data = copy.deepcopy(original)
        p.publish_sources()
        p.write(p.plan_path, p.plan_body)
        p.commit('Remove temporary coverage annotation')
        p.git('update-ref', p.source_ref, p.git('rev-parse', 'HEAD').strip())
        self.assertIn('coverage-missing-or-invalid', self.query(p.prepared_domain(), p.read)['reason_codes'])

    def test_unsafe_sources_duplicate_json_ref_layout_and_prepare_race(self):
        p = self.project()
        for path in ('docs/../outside.md', 'docs/./consumer-domain.md', '/tmp/consumer.md', 'docs//consumer-domain.md'):
            with self.subTest(path=path), self.assertRaises((ValueError, OSError)):
                consumer.prepare_consumer_domain(p.root, path)
        original = (p.root / p.domain_path).read_text(encoding='utf-8')
        p.write(p.domain_path, original.replace('"revision": 1', '"revision": 1, "revision": 1'))
        p.commit('Duplicate JSON key temporary source')
        p.git('update-ref', p.source_ref, p.git('rev-parse', 'HEAD').strip())
        with self.assertRaises(ValueError):
            p.prepared_domain()
        p.publish_sources()
        original_path = p.root / p.domain_path
        moved = original_path.with_suffix('.saved')
        original_path.rename(moved)
        try:
            original_path.mkdir()
            with self.assertRaises(ValueError):
                p.prepared_domain()
        finally:
            original_path.rmdir()
            moved.rename(original_path)
        read = consumer._committed_document
        raced = []
        def race(*args):
            result = read(*args)
            if not raced:
                raced.append(True)
                p.git('update-ref', p.source_ref, p.source_sha)
            return result
        with patch.object(consumer, '_committed_document', side_effect=race), self.assertRaises(ValueError):
            p.prepared_domain()
        p.git('pack-refs', '--all', '--prune')
        with self.assertRaises(ValueError):
            p.prepared_domain()

    def test_limits_stop_before_blob_or_source_enumeration(self):
        p = self.project()
        p.write(p.domain_path, 'x' * (consumer.MAX_DOCUMENT_BYTES + 1))
        p.commit('Oversized temporary source')
        p.git('update-ref', p.source_ref, p.git('rev-parse', 'HEAD').strip())
        original_git = consumer.local._git
        calls = []
        def counted(*args):
            calls.append(args[1:])
            return original_git(*args)
        with patch.object(consumer.local, '_git', side_effect=counted), self.assertRaises(ValueError):
            p.prepared_domain()
        self.assertFalse(any(args[:2] == ('cat-file', 'blob') for args in calls))
        p.publish_sources()
        with patch.object(consumer, 'MAX_DOCUMENTS', 2), self.assertRaises(ValueError):
            p.prepared_domain()
        with patch.object(consumer, 'MAX_INPUTS', 0), self.assertRaises(ValueError):
            p.prepared_domain()


if __name__ == '__main__':
    unittest.main()
