"""Isolated real local issuance/records; no live project or fabricated ready source."""
from __future__ import annotations

import json
import copy
import os
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'packages/project-orrery-observatory/src'))
from tests.test_local_operation_adapter import LocalProject
from project_orrery_core import operation_context as oc, task_operations as op
from project_orrery_core.operation_source_evidence import record_source
from project_orrery_observatory.task_operation_projection import TaskOperationReader, attach_operation_records


class CollectionGraphTests(unittest.TestCase):
    """Public bundle seams; these are projection tests, not issued permissions."""

    def inputs(self):
        from tests.test_graph_operation_http import CurrentBindingSelectionTests
        nodes, works, view = CurrentBindingSelectionTests().equivalent_inputs((2,))
        view.update(cursor={'revision': 7, 'event_sha256': 'a' * 64}, fresh=True)
        view['packages'][0]['delivery'].update(completeness='complete', remaining_scope=[])
        proof = view.pop('bound_plan_proofs')
        ref = view['packages'][0]['binding_ref']
        subscription = {'revision': 3, 'sha256': 'b' * 64}
        source = {'slot_id': 'legacy-default', 'subscription': subscription, 'selection': {'binding_refs': [ref]},
                  'ledger_id': 'opaque-ledger', 'cursor': view['cursor'], 'status': 'ready', 'fresh': True,
                  'reasons': [], 'snapshot': view}
        token = 'same-publication'
        current = {'snapshot_token': token, 'collection_current': True, 'fresh': True, 'status': 'ready',
                   'sources': [{'slot_id': 'legacy-default', 'current': True, 'status': 'ready', 'reasons': []}]}
        bundle = {'snapshot': {'kind': 'operation-read-collection', 'snapshot_token': token,
                  'collection': {'id': 'active', 'revision': 1, 'sha256': 'c' * 64}, 'sources': [source],
                  'consistency': {'status': 'common-prefix', 'ledger_id': source['ledger_id'], 'common_cursor': view['cursor']},
                  'snapshot': view}, 'currentness': current, 'consumer_proof': None,
                  'plan_proofs': {'snapshot_token': token, 'status': 'ready', 'sources': [{
                      'slot_id': source['slot_id'], 'subscription_revision': 3, 'subscription_sha256': 'b' * 64,
                      'ledger_id': source['ledger_id'], 'cursor': view['cursor'], 'status': 'ready',
                      'bindings': proof['bindings'], 'proof': proof}]}, 'budget_exhausted': False}
        return nodes, works, bundle, current

    def project(self, bundle, current):
        from project_orrery_observatory.task_operation_projection import collection_projection
        return collection_projection(bundle, current, (1, 'graph', 'a' * 40))

    def test_partial_preserves_qualified_source_and_never_invents_global_cursor(self):
        nodes, works, bundle, current = self.inputs()
        bad = {'slot_id': 'other', 'subscription': {'revision': 1, 'sha256': 'd' * 64},
               'selection': {'binding_refs': ['other-binding']}, 'ledger_id': None, 'cursor': None,
               'status': 'revoked', 'fresh': False, 'reasons': ['revoked'], 'snapshot': None}
        bundle['snapshot']['sources'].append(bad)
        current['fresh'] = False
        current['sources'].append({'slot_id': 'other', 'current': False})
        original = copy.deepcopy(bundle)
        view = self.project(bundle, current)
        attach_operation_records(nodes, works, view)
        self.assertEqual(view['status'], 'partial')
        self.assertIsNone(view['cursor'])
        self.assertEqual(len(view['sources']), 2)
        self.assertTrue(nodes[works[0]['id']]['operation_progress']['eligible'])
        self.assertFalse(nodes[works[0]['id']]['operation_visibility']['can_collapse'])
        self.assertEqual(nodes[works[0]['id']]['operation_records'][0]['read_source']['cursor']['revision'], 7)
        self.assertEqual(bundle, original)

    def test_token_source_proof_and_global_fence_mismatch_are_not_eligible(self):
        for change in ('token', 'subscription', 'cursor', 'ledger', 'global', 'plan'):
            nodes, works, bundle, current = self.inputs()
            proof = bundle['plan_proofs']['sources'][0]
            if change == 'token': current['snapshot_token'] = 'old'
            elif change == 'subscription': proof['subscription_revision'] = 2
            elif change == 'cursor': proof['cursor'] = {'revision': 6}
            elif change == 'ledger': proof['ledger_id'] = 'another'
            elif change == 'global': current['collection_current'] = False
            else: current['sources'][0]['current'] = False
            view = self.project(bundle, current)
            attach_operation_records(nodes, works, view)
            self.assertFalse(nodes[works[0]['id']]['operation_progress']['eligible'], change)
            self.assertEqual(view['consumer_domain']['completeness'], 'unknown')

    def test_duplicate_binding_is_conflict_not_last_source_wins(self):
        nodes, works, bundle, current = self.inputs()
        view = self.project(bundle, current)
        duplicate = copy.deepcopy(view['sources'][0]); duplicate['slot_id'] = 'duplicate'
        view['sources'].append(duplicate)
        attach_operation_records(nodes, works, view)
        node = nodes[works[0]['id']]
        self.assertFalse(node['operation_progress']['eligible'])
        self.assertEqual(len(node['operation_records']), 2)
        self.assertTrue(all('conflicting-collection-selection' in e['conflicts'] for e in node['operation_records']))

    def test_common_prefix_does_not_imply_complete_consumer_domain(self):
        _, _, bundle, current = self.inputs()
        view = self.project(bundle, current)
        self.assertEqual(view['cursor']['revision'], 7)
        self.assertEqual(view['consumer_domain']['completeness'], 'unknown')
        bundle['consumer_proof'] = {'snapshot_token': 'wrong', 'completeness': 'complete', 'cursor': view['cursor']}
        self.assertEqual(self.project(bundle, current)['consumer_domain']['completeness'], 'unknown')

    def test_independent_package_cursors_are_not_sorted_into_a_global_cursor(self):
        from project_orrery_core.task_operations import binding_reference
        nodes, works, bundle, current = self.inputs()
        other = copy.deepcopy(bundle['snapshot']['sources'][0])
        other.update(slot_id='second', ledger_id='other-ledger', cursor={'revision': 19, 'event_sha256': 'd' * 64})
        view = other['snapshot']
        view['cursor'] = other['cursor']
        record = view['packages'][0]
        record['package_id'] = 'other-package'
        binding = next(e['payload'] for e in view['events'] if e['kind'] == 'bind')
        binding['package_id'] = record['package_id']
        record['binding_ref'] = binding_reference(record['workstream_id'], binding)
        other['selection']['binding_refs'] = [record['binding_ref']]
        bundle['snapshot']['sources'].append(other)
        bundle['snapshot'].update(snapshot=None, consistency={'status': 'independent', 'common_cursor': None})
        proof = copy.deepcopy(bundle['plan_proofs']['sources'][0])
        proof.update(slot_id='second', ledger_id=other['ledger_id'], cursor=other['cursor'])
        bundle['plan_proofs']['sources'].append(proof)
        current['sources'].append({'slot_id': 'second', 'current': True})
        projected = self.project(bundle, current)
        attach_operation_records(nodes, works, projected)
        self.assertIsNone(projected['cursor'])
        self.assertEqual([r['cursor']['revision'] for r in projected['sources']], [7, 19])
        self.assertIn('planned:' + record['plan_id'] + ':other-package', nodes)
        self.assertTrue(nodes[works[0]['id']]['operation_progress']['eligible'])
        self.assertTrue(all(not n['operation_visibility']['can_collapse'] for n in nodes.values()))

    def test_http_uses_one_public_check_and_shared_budget_above_50ms(self):
        from unittest.mock import Mock
        _, _, bundle, current = self.inputs()
        reader = TaskOperationReader(ROOT, ROOT)
        reader._collection = Mock()
        reader._collection_bundle, reader._collection_target = bundle, (1, 'graph', 'a' * 40)
        def check(**kwargs):
            self.assertGreater(kwargs['budget_ms'], 50)
            self.assertLessEqual(kwargs['budget_ms'], 8000)
            time.sleep(0.08)
            return copy.deepcopy(current)
        reader._collection.check_current.side_effect = check
        with patch('subprocess.Popen', side_effect=AssertionError('HTTP launched Git')):
            value = reader.response_snapshot(reader._collection_target)
            self.assertEqual(value['status'], 'ready')
            current['collection_current'] = False
            self.assertEqual(reader.response_snapshot(reader._collection_target)['status'], 'unavailable')
        self.assertEqual(reader._collection.check_current.call_count, 2)
        reader._collection.query_plan_proofs.assert_not_called()
        reader._collection.refresh.assert_not_called()

    def test_http_does_not_wait_for_background_refresh_or_old_generation(self):
        from unittest.mock import Mock
        _, _, bundle, current = self.inputs()
        reader = TaskOperationReader(ROOT, ROOT)
        reader._collection = Mock()
        reader._collection_bundle, reader._collection_target = bundle, (1, 'graph', 'a' * 40)
        reader._collection.check_current.return_value = current
        reader._read_gate.acquire()
        try:
            self.assertEqual(reader.response_snapshot(reader._collection_target)['status'], 'ready')
            value = reader.response_snapshot((2, 'new', 'b' * 40))
            self.assertEqual(value['status'], 'checking')
            self.assertFalse(value['sources'][0]['fresh'])
        finally:
            reader._read_gate.release()

    def test_active_selection_and_one_shot_priority(self):
        from unittest.mock import Mock
        _, _, bundle, _ = self.inputs()
        fake = Mock(); fake.refresh.return_value = bundle
        module = 'project_orrery_core.read_source_collection.'
        with patch(module + 'selected_read_collection_id', return_value='active') as selected, patch(module + 'ReadSourceCollectionReader', return_value=fake):
            reader = TaskOperationReader(ROOT, ROOT)
            reader.refresh_subscription((1, 'graph', 'a' * 40))
            fake.refresh.assert_called_once_with(budget_ms=60000, prepare_plans=True, consumer_domain_path=None)
            selected.reset_mock()
            one_shot = TaskOperationReader(ROOT, ROOT, 'opaque-one-shot')
            one_shot.refresh_subscription()
            selected.assert_not_called()

    def test_refresh_is_single_flight_across_graph_generations(self):
        from unittest.mock import Mock
        _, _, bundle, current = self.inputs()
        fake = Mock(); entered, release = threading.Event(), threading.Event()
        def refresh(**kwargs):
            entered.set()
            self.assertTrue(release.wait(3))
            return bundle
        fake.refresh.side_effect = refresh
        fake.check_current.return_value = current
        reader = TaskOperationReader(ROOT, ROOT)
        reader._collection = fake
        target = (1, 'graph', 'a' * 40)
        with patch('project_orrery_core.read_source_collection.selected_read_collection_id', return_value='active'):
            worker = threading.Thread(target=reader.refresh_subscription, args=(target,))
            worker.start()
            try:
                self.assertTrue(entered.wait(1))
                reader.refresh_subscription((2, 'next', 'b' * 40))
                self.assertEqual(fake.refresh.call_count, 1)
                self.assertEqual(reader.response_snapshot(target)['status'], 'checking')
            finally:
                release.set(); worker.join(3)
            self.assertFalse(worker.is_alive())
            self.assertEqual(reader.response_snapshot((2, 'next', 'b' * 40))['status'], 'checking')
            reader.refresh_subscription((2, 'next', 'b' * 40))
            self.assertEqual(fake.refresh.call_count, 2)

    def test_disabled_source_retains_only_same_subscription_history(self):
        from unittest.mock import Mock
        nodes, works, bundle, current = self.inputs()
        fake = Mock(); fake.refresh.return_value = bundle
        fake.check_current.side_effect = lambda **kwargs: copy.deepcopy(current)
        reader = TaskOperationReader(ROOT, ROOT)
        target = (1, 'graph', 'a' * 40)
        with patch('project_orrery_core.read_source_collection.selected_read_collection_id', return_value='active'), \
                patch('project_orrery_core.read_source_collection.ReadSourceCollectionReader', return_value=fake):
            reader.refresh_subscription(target)
            disabled = copy.deepcopy(bundle)
            source = disabled['snapshot']['sources'][0]
            source.update(status='disabled', fresh=False, snapshot=None)
            current['sources'][0]['current'] = False
            fake.refresh.return_value = disabled
            # Different generation triggers a real refresh, not a timing edit.
            target = (2, 'next', 'a' * 40)
            reader.refresh_subscription(target)
            view = reader.response_snapshot(target)
            self.assertTrue(view['sources'][0]['history_only'])
            attach_operation_records(nodes, works, view)
            card = nodes[works[0]['id']]
            self.assertTrue(card['operation_records'])
            self.assertFalse(card['operation_progress']['eligible'])
            self.assertFalse(card['operation_visibility']['can_collapse'])
            self.assertIsNone(disabled['snapshot']['sources'][0]['snapshot'])
            source['subscription'] = {**source['subscription'], 'revision': 4}
            target = (3, 'replacement', 'a' * 40)
            reader.refresh_subscription(target)
            self.assertIsNone(reader.response_snapshot(target)['sources'][0]['snapshot'])


class ResponsibilityProjectionTests(unittest.TestCase):
    def record(self, responsibility='technical'):
        coverage = {'workstream_id': 'task-one', 'delivery_ref': 'delivery:one', 'version': 'a' * 40,
                    'artifact_sha256': None, 'scope_ref': 'scope-one'}
        return {'delivery': {'completeness': 'complete', 'coverage': [coverage], 'remaining_scope': []},
                'acceptance': [{'coverage': coverage, 'decision': 'unverified'}], 'closed': True,
                'acceptance_state': [{'coverage': coverage, 'responsibility': responsibility,
                    'policy': {'policy_id': 'one', 'revision': 1, 'sha256': 'p', 'authority_sha': 'a' * 40},
                    'technical': {'status': 'passed', 'assessment_refs': ['technical-one']},
                    'user': {'status': 'unverified', 'feedback_refs': []}, 'status': 'satisfied', 'reasons': []}],
                'close_eligibility': {'eligible': True}, 'closure_current': {'status': 'valid'}}

    def progress(self, record):
        from project_orrery_observatory.task_operation_projection import _recorded_progress
        return _recorded_progress(record, [])

    def test_technical_acceptance_is_not_fabricated_user_feedback(self):
        record = self.record()
        before = copy.deepcopy(record)
        value = self.progress(record)
        self.assertEqual(value['acceptance'], 'accepted')
        self.assertEqual(value['responsibility_display']['rows'][0]['user']['status'], 'unverified')
        self.assertEqual(value['closure'], 'closed')
        self.assertEqual(record, before)

    def test_missing_user_mixed_scope_old_version_and_revoke_do_not_turn_green(self):
        for case in ('user', 'both', 'old-version', 'missing-policy', 'revoked', 'conflict', 'partial'):
            record = self.record(case if case in ('user', 'both') else 'technical')
            row = record['acceptance_state'][0]
            if case in ('user', 'both'): row['status'] = 'pending'
            elif case == 'old-version': row['coverage'] = {**row['coverage'], 'version': 'b' * 40}
            elif case == 'missing-policy': row.update(policy=None, status='legacy-unconfigured')
            elif case == 'revoked': row['technical']['status'] = 'revoked'
            elif case == 'conflict': row['user']['status'] = 'conflict'
            else: record['delivery'].update(completeness='partial', remaining_scope=['another'])
            self.assertNotEqual(self.progress(record)['acceptance'], 'accepted', case)

    def test_invalidated_close_stays_historical_not_current_closed(self):
        record = self.record()
        record['closure_current']['status'] = 'invalidated'
        value = self.progress(record)
        self.assertEqual(value['closure'], 'unverified')
        self.assertTrue(record['closed'])

    def test_mixed_responsibility_requires_each_exact_scope(self):
        record = self.record()
        user = copy.deepcopy(record['acceptance_state'][0])
        user['coverage']['scope_ref'] = 'scope-two'
        user.update(responsibility='both', status='pending')
        record['delivery']['coverage'].append(copy.deepcopy(user['coverage']))
        record['acceptance_state'].append(user)
        self.assertEqual(self.progress(record)['acceptance'], 'partial')
        user.update(status='satisfied')
        user['user'] = {'status': 'accepted', 'feedback_refs': ['actual-user-feedback']}
        self.assertEqual(self.progress(record)['acceptance'], 'accepted')
        user['coverage']['version'] = 'b' * 40
        self.assertEqual(self.progress(record)['acceptance'], 'unknown')


class MigrationProjectionTests(unittest.TestCase):
    """Frozen public Core output fixtures, not authorization/receipt evidence."""

    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('projection launched a child')))
        self.enterContext(patch('subprocess.run', side_effect=AssertionError('projection launched Git')))

    def inputs(self, *, mode='central'):
        from tests.test_graph_operation_http import CurrentBindingSelectionTests
        nodes, works, snapshot = CurrentBindingSelectionTests().equivalent_inputs()
        record = snapshot['packages'][0]
        record.update(ResponsibilityProjectionTests().record())
        coverage = record['delivery']['coverage']
        authority = dict(authority_id='central-review', mode=mode, assessor_ref='reviewer',
                         decision_host_ref='review-host', decision_session_ref='review-session',
                         approval_ref='docs/approval.md', approval_sha='a' * 40)
        decision = dict(assessment_id='technical-one', decision_provenance={
            'authority_id': authority['authority_id'], 'mode': mode, 'decision_host_ref': 'review-host',
            'decision_session_ref': 'review-session', 'decided_at': '2026-09-17T20:00:00Z',
            'decision_source': {'ref': 'evidence:decision', 'sha256': 'e' * 64}},
            recorder={'actor_ref': 'recording-worker', 'host_ref': 'worker-host', 'session_ref': 'worker-session'},
            trust_class='independent-author-attested')
        row = record['acceptance_state'][0]
        row['policy']['sha256'] = 'd' * 64
        row['technical'].update(technical_authority=authority, decisions=[decision])
        record['task_review_requirement'] = dict(original_requires_review=True, migration_id='migration-one',
            historical_target_sha256='f' * 64, policy_sha256='d' * 64, coverage=copy.deepcopy(coverage),
            approval_ref='docs/approval.md', approval_sha='a' * 40, status='explicitly-replaced', reasons=[])
        snapshot.update(fresh=True, cursor={'revision': 7, 'event_sha256': '1' * 64}, pending_operations=[])
        proofs = snapshot['bound_plan_proofs']
        proofs.update(cursor=copy.deepcopy(snapshot['cursor']), prepared_operation_cursor=copy.deepcopy(snapshot['cursor']),
                      source_fingerprint='2' * 64)
        proof = proofs['bindings'][record['binding_ref']]
        proof.update(bound_blob='c' * 40, current_blob='c' * 40)
        proof['delivery_equivalence'] = {'status': 'unknown', 'reason': 'related-input-content-changed'}
        work = works[0]
        work['source']['declaration'].update(sha256='3' * 64, blob='4' * 40)
        from project_orrery_observatory.task_operation_projection import _fingerprint
        evidence = dict(path='docs/upstream.md', bound_blob='5' * 40, current_blob='6' * 40)
        proof['migration_applicability'] = dict(status='matched', reasons=[], migration_id='migration-one',
            historical_target_sha256='f' * 64, applicability_target_sha256='7' * 64, policy_sha256='d' * 64,
            coverage=copy.deepcopy(coverage), assessment_id='technical-one', decision_source_ref='evidence:decision',
            decision_source_sha256='e' * 64, cursor=copy.deepcopy(snapshot['cursor']),
            current_registry=dict(plan_id='plan-one', revision=2, path='docs/registry.md', blob='4' * 40,
                                  sha256='3' * 64, canonical_sha256='8' * 64),
            plan=dict(path='docs/plan.md', anchor='package-a', bound_blob='c' * 40, current_blob='c' * 40),
            package_sha256=_fingerprint(work['source']['package']), input_requirements_sha256='9' * 64,
            producer_mappings_sha256='0' * 64, input_evidence=[evidence], reviewed_changes=[copy.deepcopy(evidence)],
            acceptance_carried=False, execution_capability=False, consumer_status='unknown')
        return nodes, works, snapshot

    def project(self, inputs):
        nodes, works, snapshot = copy.deepcopy(inputs)
        original = copy.deepcopy(snapshot)
        attach_operation_records(nodes, works, snapshot)
        self.assertEqual(snapshot, original)
        node = nodes[works[0]['id']]
        self.assertEqual(node['current'], False)
        self.assertEqual(node['runtime_status'], 'unchanged')
        return node

    def migration(self, value):
        snapshot = value[2]
        return snapshot['bound_plan_proofs']['bindings'][snapshot['packages'][0]['binding_ref']]['migration_applicability']

    def consumer(self, value):
        record = value[2]['packages'][0]
        value[2]['consumer_domain'] = dict(completeness='complete', currentness_scope='current-consumer-domain',
            cursor=copy.deepcopy(value[2]['cursor']), authority_sha='a' * 40, registry_revision=2,
            source_fingerprint='a' * 64, source_versions={'docs/registry.md': {'blob': '4' * 40},
                'docs/plan.md': {'blob': 'c' * 40}},
            binding_plan_versions={record['binding_ref']: dict(anchor_valid=True, blob='c' * 40,
                authority_sha=record['authority_sha'], anchor='package-a', plan_path='docs/plan.md',
                migration_applicability=copy.deepcopy(self.migration(value)))},
            packages=[dict(plan_id='plan-one', package_id='package-a', consumer_status='none',
                           current_closure={'status': 'closed'})])

    def test_exact_migration_preserves_original_identity_and_separate_decisions(self):
        for mode in ('central', 'solo'):
            value = self.inputs(mode=mode)
            record = copy.deepcopy(value[2]['packages'][0])
            node = self.project(value)
            entry = node['operation_records'][0]
            self.assertEqual(entry['record'], record)
            self.assertEqual(entry['record']['registry_revision'], 1)
            self.assertEqual(entry['binding']['scope_revision'], 999)
            self.assertEqual(entry['binding_role'], 'migration-applicable')
            self.assertTrue(entry['display_eligible'])
            progress = node['operation_progress']
            self.assertEqual(progress['basis'], 'core-explicit-migration-applicability')
            self.assertEqual(progress['acceptance'], 'accepted')
            row = progress['responsibility_display']['rows'][0]
            self.assertEqual(row['user']['status'], 'unverified')
            self.assertEqual(row['technical']['technical_authority']['mode'], mode)
            self.assertEqual(row['technical']['decisions'][0]['recorder']['actor_ref'], 'recording-worker')
            self.assertFalse(node['operation_visibility']['can_collapse'])

    def test_each_public_proof_identity_and_fence_is_required(self):
        paths = [('status',), ('reasons',), ('migration_id',), ('historical_target_sha256',),
                 ('applicability_target_sha256',), ('policy_sha256',), ('coverage',), ('assessment_id',),
                 ('decision_source_ref',), ('decision_source_sha256',), ('cursor',), ('acceptance_carried',),
                 ('execution_capability',), ('consumer_status',), ('current_registry', 'plan_id'),
                 ('current_registry', 'revision'), ('current_registry', 'path'), ('current_registry', 'blob'),
                 ('current_registry', 'sha256'), ('current_registry', 'canonical_sha256'),
                 ('plan', 'path'), ('plan', 'anchor'), ('plan', 'bound_blob'), ('plan', 'current_blob'),
                 ('package_sha256',), ('input_requirements_sha256',), ('producer_mappings_sha256',),
                 ('input_evidence',), ('reviewed_changes',)]
        for path in paths:
            value = self.inputs(); obj = self.migration(value)
            for key in path[:-1]: obj = obj[key]
            obj.pop(path[-1])
            with self.subTest(path=path):
                node = self.project(value)
                self.assertFalse(node['operation_progress']['eligible'])
                self.assertFalse(node['operation_visibility']['can_collapse'])
        for gap in ('stale', 'fresh', 'pending', 'proof-cursor', 'prepared', 'source-fingerprint', 'policy', 'scope', 'review', 'authority'):
            value = self.inputs(); snapshot = value[2]; record = snapshot['packages'][0]
            if gap == 'stale': snapshot['status'] = 'stale'
            elif gap == 'fresh': snapshot['fresh'] = False
            elif gap == 'pending': snapshot['pending_operations'] = ['incomplete-write']
            elif gap == 'proof-cursor': snapshot['bound_plan_proofs']['cursor'] = {'revision': 8}
            elif gap == 'prepared': snapshot['bound_plan_proofs']['prepared_operation_cursor'] = {'revision': 8}
            elif gap == 'source-fingerprint': snapshot['bound_plan_proofs'].pop('source_fingerprint')
            elif gap == 'policy': record['acceptance_state'][0]['policy']['sha256'] = 'a' * 64
            elif gap == 'scope': record['acceptance_state'][0]['coverage']['scope_ref'] = 'another-scope'
            elif gap == 'review': record['task_review_requirement']['status'] = 'missing'
            else: snapshot['bound_plan_proofs']['graph_authority_sha'] = 'd' * 40
            with self.subTest(gap=gap): self.assertFalse(self.project(value)['operation_progress']['eligible'])

    def test_revocation_conflict_and_exact_reviewed_changes_fail_closed(self):
        for gap in ('unknown', 'revoked', 'conflict', 'duplicate', 'missing-change', 'wrong-pair'):
            value = self.inputs(); proof = self.migration(value)
            if gap in ('unknown', 'revoked', 'conflict'): proof['status'] = gap
            elif gap == 'duplicate': proof['input_evidence'] *= 2
            elif gap == 'missing-change': proof['reviewed_changes'] = []
            else: proof['reviewed_changes'][0]['current_blob'] = 'a' * 40
            with self.subTest(gap=gap): self.assertFalse(self.project(value)['operation_progress']['eligible'])

    def test_applicability_does_not_satisfy_technical_or_user_conditions(self):
        for gap in ('technical-pending', 'user-missing', 'user-rejected', 'revoked', 'conflict'):
            value = self.inputs(); row = value[2]['packages'][0]['acceptance_state'][0]
            row['status'] = 'pending'
            if gap == 'technical-pending': row['technical']['status'] = 'pending'
            elif gap == 'user-missing': row['responsibility'] = 'both'
            elif gap == 'user-rejected': row['user']['status'] = 'rejected'
            else: row['technical']['status'] = gap
            value[2]['packages'][0]['closure_current']['status'] = 'invalidated'
            self.consumer(value)
            node = self.project(value)
            self.assertNotEqual(node['operation_progress']['acceptance'], 'accepted', gap)
            self.assertFalse(node['operation_visibility']['can_collapse'], gap)

    def test_consumer_needs_identical_migration_and_complete_current_domain(self):
        value = self.inputs(); self.consumer(value)
        self.assertTrue(self.project(value)['operation_visibility']['can_collapse'])
        for gap in ('migration', 'target', 'policy', 'cursor', 'domain', 'pending', 'consumer', 'registry', 'plan', 'closure'):
            case = copy.deepcopy(value); domain = case[2]['consumer_domain']
            proof = next(iter(domain['binding_plan_versions'].values()))
            if gap == 'migration': proof.pop('migration_applicability')
            elif gap == 'target': proof['migration_applicability']['applicability_target_sha256'] = 'a' * 64
            elif gap == 'policy': proof['migration_applicability']['policy_sha256'] = 'a' * 64
            elif gap == 'cursor': domain['cursor'] = {'revision': 8}
            elif gap == 'domain': domain['completeness'] = 'unknown'
            elif gap == 'pending': case[2]['pending_operations'] = ['incomplete']
            elif gap == 'consumer': domain['packages'][0]['consumer_status'] = 'present'
            elif gap == 'registry': domain['source_versions']['docs/registry.md']['blob'] = 'b' * 40
            elif gap == 'plan': proof['blob'] = 'b' * 40
            else: domain['packages'][0]['current_closure']['status'] = 'unknown'
            with self.subTest(gap=gap): self.assertFalse(self.project(case)['operation_visibility']['can_collapse'])

    def test_ordinary_equivalence_does_not_carry_migration_acceptance(self):
        from tests.test_graph_operation_http import CurrentBindingSelectionTests
        value = self.inputs()
        proof = value[2]['bound_plan_proofs']['bindings'][value[2]['packages'][0]['binding_ref']]
        old = CurrentBindingSelectionTests().equivalent_inputs()
        equivalent = next(iter(old[2]['bound_plan_proofs']['bindings'].values()))['delivery_equivalence']
        equivalent['registry_sha256'] = '3' * 64
        proof['delivery_equivalence'] = equivalent
        proof['migration_applicability']['status'] = 'revoked'
        node = self.project(value)
        self.assertEqual(node['operation_records'][0]['binding_role'], 'equivalent-delivery')
        self.assertEqual(node['operation_progress']['acceptance'], 'unknown')
        self.assertEqual(node['operation_progress']['closure'], 'unknown')
        self.assertFalse(node['operation_visibility']['can_collapse'])

    def test_ambiguous_bindings_never_choose_latest_migration(self):
        value = self.inputs()
        value[2]['packages'].append(copy.deepcopy(value[2]['packages'][0]))
        node = self.project(value)
        self.assertFalse(node['operation_progress']['eligible'])
        self.assertTrue(all(not entry['display_eligible'] for entry in node['operation_records']))

    def test_collection_pairing_and_partial_keep_scope_proof_local(self):
        nodes, works, snapshot = self.inputs()
        _, _, bundle, current = CollectionGraphTests().inputs()
        source = bundle['snapshot']['sources'][0]
        proof = snapshot.pop('bound_plan_proofs')
        source.update(snapshot=snapshot, cursor=snapshot['cursor'], selection={'binding_refs': [snapshot['packages'][0]['binding_ref']]})
        bundle['plan_proofs']['sources'][0].update(proof=proof, bindings=proof['bindings'], cursor=snapshot['cursor'])
        bundle['snapshot'].update(snapshot=snapshot)
        for mismatch in (False, True):
            check = copy.deepcopy(current)
            if mismatch: check['snapshot_token'] = 'wrong'
            view = CollectionGraphTests().project(bundle, check)
            node = self.project((nodes, works, view))
            self.assertEqual(node['operation_progress']['eligible'], not mismatch)
            self.assertFalse(node['operation_visibility']['can_collapse'])

    def test_current_binding_wins_over_migration_in_either_order(self):
        from tests.test_graph_operation_http import CurrentBindingSelectionTests
        value = self.inputs()
        _, _, current = CurrentBindingSelectionTests().equivalent_inputs((2,))
        value[2]['bound_plan_proofs']['bindings'].update(current['bound_plan_proofs']['bindings'])
        for key in ('packages', 'events', 'history'): value[2][key].extend(current[key])
        for reverse in (False, True):
            case = copy.deepcopy(value)
            if reverse:
                for key in ('packages', 'events', 'history'): case[2][key].reverse()
            node = self.project(case)
            self.assertTrue(node['operation_progress']['eligible'])
            self.assertEqual(node['operation_progress']['delivery'], 'partial')
            self.assertNotEqual(node['operation_progress']['basis'], 'core-explicit-migration-applicability')

    def test_migration_does_not_bypass_uncovered_native_consumer_veto(self):
        from project_orrery_observatory.task_operation_projection import retain_uncovered_native_consumers
        value = self.inputs(); self.consumer(value)
        nodes, works, snapshot = value
        attach_operation_records(nodes, works, snapshot)
        self.assertTrue(nodes[works[0]['id']]['operation_visibility']['can_collapse'])
        retain_uncovered_native_consumers(nodes, works, snapshot, {'edges': [{
            'relation_id': 'still-needed', 'relation_type': 'depends_on', 'lifecycle': 'active',
            'source_workstream_id': 'unsubscribed-consumer', 'target_workstream_id': 'task-one'}]})
        visibility = nodes[works[0]['id']]['operation_visibility']
        self.assertFalse(visibility['can_collapse'])
        self.assertEqual(visibility['reason'], 'native-consumer-outside-verified-inputs')

    def test_partial_collection_keeps_healthy_migration_without_global_fold(self):
        nodes, works, snapshot = self.inputs()
        _, _, bundle, current = CollectionGraphTests().inputs()
        proof = snapshot.pop('bound_plan_proofs')
        bundle['snapshot']['sources'][0].update(snapshot=snapshot, cursor=snapshot['cursor'],
            selection={'binding_refs': [snapshot['packages'][0]['binding_ref']]})
        bundle['plan_proofs']['sources'][0].update(proof=proof, bindings=proof['bindings'], cursor=snapshot['cursor'])
        bundle['snapshot']['sources'].append(dict(slot_id='other', status='revoked', fresh=False, reasons=['revoked'],
            subscription={'revision': 1, 'sha256': 'a' * 64}, selection={'binding_refs': ['other']},
            ledger_id=None, cursor=None, snapshot=None))
        current['sources'].append(dict(slot_id='other', current=False)); current['fresh'] = False
        view = CollectionGraphTests().project(bundle, current)
        node = self.project((nodes, works, view))
        self.assertTrue(node['operation_progress']['eligible'])
        self.assertEqual(node['operation_records'][0]['binding_role'], 'migration-applicable')
        self.assertIsNone(view['cursor'])
        self.assertFalse(node['operation_visibility']['can_collapse'])


class ResponseSnapshotTests(unittest.TestCase):
    """Bounded pure concurrency faults, never genuine Local issuance."""

    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('unexpected process')))
        self.enterContext(patch('subprocess.run', side_effect=AssertionError('unexpected Git')))

    def reader(self):
        from unittest.mock import Mock
        reader = TaskOperationReader(ROOT, ROOT)
        reader.RESPONSE_WAIT_SECONDS = 0.05
        reader._subscription = Mock()
        reader._subscription.check_current.return_value = True
        reader._view = {**reader._empty('ready'), 'fresh': True}
        reader._last = reader._view
        reader._next_read = float('inf')
        return reader

    def test_slow_check_is_bounded_single_flight_and_does_not_hold_publication_lock(self):
        reader = self.reader()
        entered, release = threading.Event(), threading.Event()
        def check():
            entered.set()
            self.assertTrue(release.wait(3))
            return True
        reader._subscription.check_current.side_effect = check
        try:
            value = reader.response_snapshot()
            self.assertEqual(value['status'], 'checking')
            self.assertEqual(value['packages'], [])
            self.assertTrue(entered.is_set())
            job = reader._response_job
            self.assertTrue(reader._lock.acquire(timeout=0.1))
            reader._lock.release()
            self.assertEqual(reader.response_snapshot()['status'], 'checking')
            self.assertIs(reader._response_job, job)
            self.assertEqual(reader._subscription.check_current.call_count, 1)
        finally:
            release.set()
            if reader._response_job:
                reader._response_job['thread'].join(3)
        self.assertTrue(job['done'].wait(3))

    def test_completed_validation_is_not_reused_after_disable_revoke_or_expiry(self):
        for failure in ('disabled', 'revoked', 'expired'):
            with self.subTest(failure=failure):
                reader = self.reader()
                self.assertEqual(reader.response_snapshot()['status'], 'ready')
                reader._subscription.check_current.return_value = False
                value = reader.response_snapshot()
                self.assertNotEqual(value['status'], 'ready')
                self.assertFalse(value['fresh'])
                self.assertEqual(value['consumer_domain']['completeness'], 'unknown')
                self.assertEqual(reader._subscription.check_current.call_count, 2)

    def test_old_validation_cannot_publish_across_generation_change_or_close(self):
        for change in ('generation', 'aba', 'close'):
            reader = self.reader()
            entered, release = threading.Event(), threading.Event()
            def check():
                entered.set()
                self.assertTrue(release.wait(3))
                return False
            reader._subscription.check_current.side_effect = check
            old, new = (1, 'a', 'a' * 40), (2, 'b', 'b' * 40)
            try:
                self.assertEqual(reader.response_snapshot(old)['status'], 'checking')
                self.assertTrue(entered.is_set())
                job = reader._response_job
                if change == 'close':
                    reader.close()
                else:
                    reader.response_snapshot(new)
                    if change == 'aba':
                        reader.response_snapshot(old)
            finally:
                release.set()
                job['thread'].join(3)
            self.assertFalse(job['thread'].is_alive())
            self.assertEqual(job['result']['reason'], 'operation-read-superseded')
            self.assertEqual(reader._view['status'], 'ready')  # stale candidate did not publish
            if change == 'close':
                self.assertEqual(reader.response_snapshot()['status'], 'checking')

    def test_background_subscription_work_does_not_hold_reader_lock(self):
        from types import SimpleNamespace
        reader = self.reader()
        reader._next_read = 0.0
        entered, release = threading.Event(), threading.Event()
        view = {**reader._empty('ready'), 'fresh': True}
        def query():
            entered.set()
            self.assertTrue(release.wait(3))
            return {'fresh': True, 'status': 'ready', 'snapshot': view}
        reader._subscription.query.side_effect = query
        errors = []
        def refresh():
            try:
                reader.refresh_subscription()
            except BaseException as error:
                errors.append(error)
        with patch('project_orrery_core.operation_context.require_context', return_value={
                'host': SimpleNamespace(root=ROOT, common=ROOT)}):
            thread = threading.Thread(target=refresh)
            thread.start()
            job = None
            try:
                self.assertTrue(entered.wait(3))
                self.assertTrue(reader._lock.acquire(timeout=0.1))
                reader._lock.release()
                self.assertEqual(reader.response_snapshot()['status'], 'ready')
                reader._subscription.check_current.assert_called_once()
                job = reader._response_job
            finally:
                release.set()
                thread.join(3)
                if job:
                    job['thread'].join(3)
        self.assertFalse(thread.is_alive())
        self.assertEqual(errors, [])

    def test_explicit_locator_response_rechecks_currentness_without_reusing_ready(self):
        reader = self.reader()
        reader._subscription = None
        reader._context_ref = 'isolated-read-locator'
        with patch('project_orrery_core.local_operation_adapter.resume_local_context',
                   side_effect=oc.NeedsRevalidation('expired')):
            value = reader.response_snapshot()
        self.assertEqual(value['status'], 'checking')
        self.assertEqual(value['packages'], [])
        self.assertEqual(reader._view['status'], 'stale')

    def test_revocation_during_slow_check_is_not_published_ready(self):
        reader = self.reader()
        entered, release = threading.Event(), threading.Event()
        current = [True]
        def check():
            entered.set()
            self.assertTrue(release.wait(3))
            return current[0]
        reader._subscription.check_current.side_effect = check
        job = None
        try:
            self.assertEqual(reader.response_snapshot()['status'], 'checking')
            self.assertTrue(entered.is_set())
            job = reader._response_job
            current[0] = False
        finally:
            release.set()
            if job:
                job['thread'].join(3)
        self.assertFalse(job['thread'].is_alive())
        self.assertEqual(job['result']['status'], 'stale')
        self.assertFalse(job['result']['fresh'])
        self.assertEqual(reader._view['status'], 'stale')

    def test_replaced_source_rejects_old_candidate_and_worker_start_failure_is_bounded(self):
        reader = self.reader()
        entered, release = threading.Event(), threading.Event()
        def check():
            entered.set()
            self.assertTrue(release.wait(3))
            return False
        reader._subscription.check_current.side_effect = check
        job = None
        try:
            reader.response_snapshot()
            self.assertTrue(entered.is_set())
            job = reader._response_job
            with reader._lock:
                reader._subscription = self.reader()._subscription
        finally:
            release.set()
            if job:
                job['thread'].join(3)
        self.assertEqual(job['result']['reason'], 'operation-read-superseded')
        self.assertEqual(reader._view['status'], 'ready')
        with patch('threading.Thread.start', side_effect=RuntimeError('thread unavailable')):
            result = reader.response_snapshot()
        self.assertEqual(result['status'], 'checking')
        self.assertIsNone(reader._response_job)


class ResponseReachabilityTests(ResponseSnapshotTests):
    """Same-request slow checks and bounded background queue recovery."""

    def test_sparse_slow_checks_deliver_each_requests_own_result(self):
        reader = self.reader()
        reader.RESPONSE_WAIT_SECONDS = 0.8
        def slow():
            time.sleep(0.12)  # Beyond the old 50ms response window.
            return True
        reader._subscription.check_current.side_effect = slow
        for count in (1, 2):
            start = time.monotonic()
            self.assertEqual(reader.response_snapshot()['status'], 'ready')
            self.assertGreaterEqual(time.monotonic() - start, 0.1)
            self.assertLess(time.monotonic() - start, 0.8)
            self.assertEqual(reader._subscription.check_current.call_count, count)
            time.sleep(0.06)  # Completed job cannot bridge to the next request.

    def test_queue_timeout_is_bounded_and_next_sparse_request_recovers(self):
        from types import SimpleNamespace
        reader = self.reader()
        # One-shot reads still serialize their potentially full ledger read.
        reader._context_ref, reader._subscription = 'one-shot', None
        reader.RESPONSE_WAIT_SECONDS, reader.RESPONSE_QUEUE_SECONDS = 0.5, 0.08
        reader._read_gate.acquire()
        try:
            start = time.monotonic()
            result = reader.response_snapshot()
            self.assertEqual(result['reason'], 'operation-source-busy')
            self.assertLess(time.monotonic() - start, 0.4)
        finally:
            reader._read_gate.release()
        time.sleep(0.06)
        with patch('project_orrery_core.operation_context.require_context', return_value={
                'record': {'mode': 'read'}, 'host': SimpleNamespace(root=ROOT, common=ROOT)}), \
                patch.object(reader, '_proof_context'):
            self.assertEqual(reader.response_snapshot()['status'], 'ready')
            self.assertFalse(reader._response_pending)

    def test_background_queue_then_slow_validation_can_finish_same_request(self):
        reader = self.reader()
        reader.RESPONSE_WAIT_SECONDS, reader.RESPONSE_QUEUE_SECONDS = 0.8, 0.5
        reader._subscription.check_current.side_effect = lambda: (time.sleep(0.12) or True)
        reader._read_gate.acquire()
        timer = threading.Timer(0.15, reader._read_gate.release)
        timer.start()
        try:
            self.assertEqual(reader.response_snapshot()['status'], 'ready')
        finally:
            timer.join(1)

    def test_validation_timeout_discards_late_result_and_remains_single_flight(self):
        reader = self.reader()
        release = threading.Event()
        reader._subscription.check_current.side_effect = lambda: (release.wait(2) or True)
        try:
            self.assertEqual(reader.response_snapshot()['reason'], 'operation-validation-delayed')
            job = reader._response_job
            self.assertEqual(reader.response_snapshot()['status'], 'checking')
            self.assertIs(reader._response_job, job)
            self.assertEqual(reader._subscription.check_current.call_count, 1)
        finally:
            release.set()
            job['thread'].join(2)
        self.assertEqual(job['result']['reason'], 'operation-validation-delayed')
        reader._subscription.check_current.side_effect = None
        reader._subscription.check_current.return_value = False
        self.assertNotEqual(reader.response_snapshot()['status'], 'ready')

    def test_slow_query_cadence_starts_after_completion(self):
        reader = self.reader()
        reader._next_read = 0
        def completed():
            # Isolated candidate emulates an expensive query outliving its budget.
            self.assertIsNotNone(reader)
        with patch.object(TaskOperationReader, '_refresh_subscription_unpublished',
                          autospec=True) as refresh:
            def query(candidate):
                candidate._next_read = time.monotonic() - 8
                completed()
            refresh.side_effect = query
            reader.refresh_subscription()
        self.assertGreater(reader._next_read - time.monotonic(), 4.5)


class SubscriptionPublicationTests(unittest.TestCase):
    """A long reduction cannot starve independently validated publication reads."""

    def test_refresh_uses_isolated_subscription_and_requests_do_not_cancel_it(self):
        from types import SimpleNamespace
        entered, release = threading.Event(), threading.Event()
        checked = []
        reader = TaskOperationReader(ROOT, ROOT)
        reader._response_target = None
        reader._view = {**reader._empty('ready'), 'fresh': True, 'cursor': {'revision': 1}}
        reader._last = reader._view
        class Subscription:
            version = 1
            _lock = threading.Lock()
            def query(self):
                self.version = 2
                entered.set()
                if not release.wait(3):
                    raise AssertionError('refresh did not release')
                return {'status': 'ready', 'fresh': True, 'snapshot': {
                    **reader._empty('ready'), 'fresh': True, 'cursor': {'revision': 2}}}
            def check_current(self):
                checked.append(self.version)
                return True
            def _read_context(self):
                return object()
        published = reader._subscription = Subscription()
        errors = []
        def refresh():
            try:
                reader.refresh_subscription()
            except BaseException as exc:
                errors.append(exc)
        with patch('subprocess.Popen', side_effect=AssertionError('unexpected process')), \
                patch('project_orrery_core.read_source_collection.selected_read_collection_id', return_value=None), \
                patch('project_orrery_core.operation_context.require_context', return_value={
                    'host': SimpleNamespace(root=ROOT, common=ROOT)}):
            worker = threading.Thread(target=refresh)
            worker.start()
            try:
                self.assertTrue(entered.wait(3))
                self.assertIs(reader._subscription, published)
                self.assertEqual(published.version, 1)
                for _ in range(3):
                    result = reader.response_snapshot()
                    self.assertEqual(result['status'], 'ready')
                    self.assertEqual(result['cursor'], {'revision': 1})
                self.assertEqual(reader._read_revision, 0)
            finally:
                release.set()
                worker.join(3)
            self.assertFalse(worker.is_alive())
            self.assertEqual(errors, [])
            self.assertIsNot(reader._subscription, published)
            self.assertEqual(reader.response_snapshot()['cursor'], {'revision': 2})
            revision = reader._read_revision
            reader.refresh_subscription()  # cadence no-op must not supersede HTTP
            self.assertEqual(reader._read_revision, revision)
            self.assertEqual(checked, [1, 1, 1, 2])

    def test_unchanged_prepared_target_skips_background_snapshot_not_http_check(self):
        from project_orrery_observatory.task_operation_projection import _fingerprint
        reader = ResponseSnapshotTests.reader(self)
        target = (1, 'graph', 'a' * 40)
        reader._proof_attempt = (target, _fingerprint([]))
        reader._proof_retry_at = float('inf')
        with patch.object(reader, 'snapshot', side_effect=AssertionError('duplicate background validation')):
            reader.prepare_plan_proofs(target)
            reader.prepare_plan_proofs(target)
        reader._subscription.check_current.assert_not_called()
        self.assertEqual(reader.response_snapshot(target)['status'], 'ready')
        reader._subscription.check_current.assert_called_once()

    def test_new_publication_during_request_validation_rejects_old_cursor(self):
        reader = ResponseSnapshotTests.reader(self)
        reader._response_target = None
        entered, release = threading.Event(), threading.Event()
        reader._subscription.check_current.side_effect = lambda: (entered.set(), release.wait(3), True)[-1]
        result = []
        worker = threading.Thread(target=lambda: result.append(reader.response_snapshot()))
        worker.start()
        try:
            self.assertTrue(entered.wait(3))
            with reader._lock:
                reader._subscription = ResponseSnapshotTests.reader(self)._subscription
                reader._view = {**reader._view, 'cursor': {'revision': 10}}
                reader._read_revision += 1
        finally:
            release.set()
            worker.join(3)
        self.assertFalse(worker.is_alive())
        self.assertEqual(result[0]['status'], 'checking')
        self.assertEqual(result[0]['reason'], 'operation-read-superseded')
        self.assertEqual(reader.response_snapshot()['cursor'], {'revision': 10})


class PackageColorDisplayTests(unittest.TestCase):
    """Pure display inputs; no native records, processes or network."""

    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('unexpected process')))
        self.enterContext(patch('socket.socket.connect', side_effect=AssertionError('unexpected network')))

    def display(self, acceptance='not-requested', delivery='partial', runtime='active',
                phase='implementing', shared=False, freshness='current', formal=None,
                conflict=False, candidate='a' * 40):
        from project_orrery_observatory.workstream_experience import apply_runtime_display, _progress_display
        row = dict(delivery_state=delivery, acceptance_state=acceptance, integration_state='unknown',
                   primary_subsystem_id='documentation-system', affected_subsystem_ids=[],
                   current_note='An observation, not an activity signal', candidate_oid=candidate)
        progress = {'status': 'recorded', 'observation': row}
        work = {'id': 'package', 'progress': progress}
        node = dict(id='package', planned_work=True, execution_task_ids=['host'], **_progress_display(progress))
        if formal is not None:
            node['operation_progress'] = copy.deepcopy(formal)
        nodes = {'package': node, 'host': {
            'current': True, 'hosted_work_items': ['package'] + (['other'] if shared else []),
            'source': dict(session_state='current', scope_status='current', evidence_freshness=freshness,
                           lifecycle_phase=phase, runtime_condition=runtime),
            'observations': {'source_conflicts': ['conflict'] if conflict else []}}}
        source = copy.deepcopy(nodes['host']['source'])
        original = copy.deepcopy(progress)
        apply_runtime_display(nodes, [work])
        self.assertEqual(source, nodes['host']['source'])
        self.assertEqual(progress, original)
        self.assertEqual(node['acceptance_display'], work['acceptance_display'])
        return node

    def test_running_partial_keeps_blue_and_delivery_axis(self):
        for phase in ('implementing', 'investigating', 'validating'):
            node = self.display(phase=phase)
            self.assertEqual(node['visual'], 'running')
            self.assertIn('部分交付', node['status'])

    def test_shared_actor_never_colors_all_packages_blue(self):
        node = self.display(shared=True)
        self.assertEqual(node['visual'], 'unknown')
        self.assertIn('多个工作包', node['runtime_display']['reason'])

    def test_legacy_pending_is_not_a_user_request(self):
        for candidate in (None, 'a' * 40):
            node = self.display('pending', 'delivered', runtime='idle', candidate=candidate)
            self.assertNotEqual(node['visual'], 'review')
            self.assertIn('验收安排待核对', node['status'])
            self.assertIn('不代表等待你验收', node['acceptance_display']['reason'])
        for state in ('not-requested', 'unknown'):
            node = self.display(state, 'delivered', phase='review-ready')
            self.assertEqual(node['visual'], 'review-wait')
            self.assertIn('技术审阅', node['status'])
        self.assertIn('尚未提请验收', self.display(delivery='delivered')['status'])

    def test_delivered_without_request_or_runtime_retains_solid_delivery(self):
        node = self.display('not-requested', 'delivered', shared=True, candidate=None)
        self.assertEqual(node['visual'], 'delivered')
        self.assertTrue(node['status'].startswith('已交付'))
        self.assertIn('运行待核对', node['status'])
        self.assertIn('尚未提请验收', node['status'])
        self.assertEqual(node['acceptance_display']['state'], 'not-requested')
        self.assertNotEqual(node['visual'], self.display(phase='created')['visual'])

    def test_fresh_formal_delivery_retained_but_stale_receipt_not_colored(self):
        for eligible, expected in ((True, 'delivered'), (False, 'unknown')):
            node = self.display(shared=True, formal={
                'eligible': eligible, 'delivery': 'delivered', 'acceptance': 'unknown',
                'axes': {'delivery': '已交付'}})
            self.assertEqual(node['visual'], expected)

    def test_known_block_vs_paused_idle_and_not_started(self):
        for runtime in ('blocked-by-conflict', 'waiting-for-user', 'failed'):
            node = self.display(runtime=runtime)
            self.assertEqual(node['visual'], 'waiting')
            self.assertTrue(node['runtime_display']['reason'])
        for runtime in ('paused', 'idle', 'offline'):
            self.assertEqual(self.display(runtime=runtime)['visual'], 'paused')
        self.assertEqual(self.display(phase='created')['visual'], 'planned')

    def test_stale_and_conflicted_runtime_have_specific_reasons(self):
        for args, reason in (({'freshness': 'stale'}, '证据'), ({'conflict': True}, '冲突')):
            node = self.display(**args)
            self.assertEqual(node['visual'], 'unknown')
            self.assertIn(reason, node['runtime_display']['reason'])

    def test_accepted_author_requires_version_and_complete_delivery(self):
        self.assertEqual(self.display('accepted', 'delivered', runtime='idle')['visual'], 'accepted')
        self.assertNotEqual(self.display('accepted', 'delivered', runtime='idle', candidate=None)['visual'], 'accepted')
        self.assertNotEqual(self.display('accepted', 'partial', runtime='idle')['visual'], 'accepted')
        running = self.display('accepted', 'delivered')
        self.assertEqual(running['visual'], 'running')
        self.assertEqual(running['acceptance_display']['state'], 'accepted')

    def test_old_acceptance_never_follows_equivalent_delivery(self):
        formal = dict(eligible=True, acceptance='unknown', basis='unchanged-package-delivery-only',
                      axes={'delivery': '已交付', 'acceptance': '当前验收未核实；原版本验收仅保留历史'})
        node = self.display('accepted', 'delivered', runtime='idle', formal=formal)
        self.assertNotEqual(node['visual'], 'accepted')
        self.assertIn('原版本', node['acceptance_display']['label'])

    def test_formal_conflict_and_rework_do_not_keep_old_green(self):
        for state, eligible in (('conflicted', False), ('rework-requested', True)):
            node = self.display('accepted', 'delivered', runtime='idle', formal={
                'eligible': eligible, 'acceptance': state, 'axes': {'delivery': '已交付', 'acceptance': '待返工'}})
            self.assertNotEqual(node['visual'], 'accepted')

    def test_new_receipt_does_not_inherit_unmatched_author_pending(self):
        node = self.display('pending', 'delivered', runtime='idle', formal={
            'eligible': True, 'acceptance': 'unknown', 'axes': {'delivery': '已交付'}})
        self.assertNotEqual(node['visual'], 'review')
        self.assertIn('版本尚未对应', node['acceptance_display']['label'])

    def test_reopened_does_not_keep_accepted_color(self):
        node = self.display('accepted', 'delivered', runtime='idle', formal={
            'eligible': True, 'acceptance': 'accepted', 'closure': 'reopened',
            'axes': {'delivery': '已交付', 'acceptance': '已验收'}})
        self.assertNotEqual(node['visual'], 'accepted')
        self.assertIn('已重开', node['acceptance_display']['label'])

    def test_current_formal_acceptance_green_but_active_work_remains_blue(self):
        formal = {'eligible': True, 'acceptance': 'accepted',
                  'axes': {'delivery': '已交付', 'acceptance': '已验收'}}
        self.assertEqual(self.display(runtime='idle', formal=formal)['visual'], 'accepted')
        node = self.display(formal=formal)
        self.assertEqual(node['visual'], 'running')
        self.assertIn('已验收', node['status'])


class PipelineRun:
    def __init__(self, *, card_sources=False, consumer_domain=False, proof_inputs=False, technical_responsibility=False):
        self.project = LocalProject()
        if card_sources:
            p = self.project
            def source_document(path, raw):
                # Match the repository's LF author documents. Windows text-mode
                # CRLF changes the strict anchored Package ID in the Plan reader.
                target = p.root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(raw, encoding='utf-8', newline='\n')
            self.registry_path = 'docs/card-registry.md'
            source_document(p.plan_path, '<a id="package-package-a"></a>\n### Package package-a: 临时卡片\n\nPackage ID: package-a\nPurpose: Build the bounded feature\n')
            registry = {'schema_version': 1, 'plan_id': 'plan-one', 'revision': 1, 'packages': [
                {'package_id': 'package-a', 'label': '临时卡片', 'line': '隔离工作线',
                 'scope_ref': p.plan_path, 'depends_on': [], 'task_ids': ['task-one']}]}
            for name, revision in (('card-registry', 1), ('wrong-registry', 2)):
                source_document('docs/' + name + '.md', '<!-- orrery:plan-packages:v1 -->\n```json\n' +
                        json.dumps({**registry, 'revision': revision}) + '\n```\n')
            if proof_inputs:
                source_document('docs/card-inputs.md', '<!-- orrery:package-inputs:v1 -->\n```json\n' +
                    json.dumps({'schema_version': 1, 'contract_type': 'workstream-package-inputs',
                                'plan_id': 'plan-one', 'registry_revision': 1,
                                'source_class': 'author-recorded', 'groups': []}) + '\n```\n')
            for name, delivery in (('compatible', 'delivered'), ('conflicting', 'not-started'), ('accepted', 'delivered')):
                row = {'plan_id': 'plan-one', 'package_id': 'package-a', 'registry_revision': 1,
                       'observation_revision': 1, 'delivery_state': delivery, 'integration_state': 'not-integrated',
                       'acceptance_state': 'accepted' if name == 'accepted' else 'pending' if delivery == 'delivered' else 'not-requested',
                       'source_class': 'author-recorded', 'evidence_refs': [p.plan_path], 'candidate_oid': None,
                       'integration_oid': None, 'recorded_at': '2026-09-08T00:00:00Z',
                       'current_note': '独立作者观察', 'primary_subsystem_id': 'project-structure',
                       'affected_subsystem_ids': []}
                source_document('docs/' + name + '.md', '<!-- orrery:package-progress:v1 -->\n```json\n' +
                        json.dumps({'schema_version': 1, 'contract_type': 'workstream-package-progress',
                                    'observations': [row]}) + '\n```\n')
            if consumer_domain:
                from tests.test_operation_consumer_sources import annotation
                self.domain_path = 'docs/consumer-domain.md'
                source_document(self.domain_path, annotation('<!-- orrery:consumer-domain:v1 -->', {
                    'schema_version': 1, 'contract_type': 'consumer-domain', 'project_ref': 'project-orrery',
                    'domain_id': 'graph-consumers', 'revision': 1, 'registry_path': self.registry_path,
                    'input_groups_path': 'docs/consumer-inputs.md'}))
                source_document('docs/consumer-inputs.md', annotation('<!-- orrery:package-inputs:v1 -->', {
                    'schema_version': 1, 'contract_type': 'workstream-package-inputs', 'plan_id': 'plan-one',
                    'registry_revision': 1, 'source_class': 'author-recorded', 'groups': []}))
                source_document(p.plan_path, (p.root / p.plan_path).read_text(encoding='utf-8') +
                    annotation('<!-- orrery:consumer-input-coverage:v1 -->', {'schema_version': 1,
                    'contract_type': 'consumer-input-coverage', 'declarations': [{'plan_id': 'plan-one',
                    'package_id': 'package-a', 'registry_revision': 1, 'input_ids': []}]}))
            p.commit('Temporary exact card sources and independent observations')
            self.plan_source_sha = p.git('rev-parse', 'HEAD').strip()
            if consumer_domain:
                p.git('update-ref', 'refs/heads/main', self.plan_source_sha)
            p.grant.update(plan_sha=self.plan_source_sha, anchor='package-package-a',
                           required_scope_refs=['scope-a', 'scope-b'])
            p.review.update(plan_sha=self.plan_source_sha, anchor='package-package-a')
            p.coverage.append({**p.coverage[0], 'scope_ref': 'scope-b'})
            p.validation['coverage'] = p.coverage
            p.write('docs/validation-input.json', json.dumps(p.validation))
            if consumer_domain:
                self.partial_validation = {**p.validation, 'delivery_ref': 'delivery:partial',
                    'coverage': [{**p.coverage[0], 'delivery_ref': 'delivery:partial'}]}
                p.grant['input_source_refs'].append('docs/partial-validation-input.json')
                p.write('docs/partial-validation-input.json', json.dumps(self.partial_validation))
            p.author_documents()
            p.author_update()
            p.admit()
        if technical_responsibility:
            p = self.project
            paths = ['docs/technical-' + scope + '.json' for scope in p.grant['required_scope_refs']]
            p.grant['input_source_refs'].extend(paths)
            policy = dict(policy_id='graph-technical', revision=1,
                **{k: p.grant[k] for k in ('plan_id', 'package_id', 'plan_sha', 'plan_path', 'anchor')},
                requirements_sha256=oc.digest(dict(required_scopes=p.grant['required_scope_refs'],
                    requires_review=False, input_refs=p.grant['input_source_refs'])),
                scopes=[dict(scope_ref=scope, responsibility='technical', technical=dict(
                    assessor_refs=['agent-one'], condition_ids=['quality'], evidence_modes=['author-verified-input']))
                    for scope in p.grant['required_scope_refs']])
            policy['sha256'] = oc.digest(policy)
            p.grant['acceptance_policy'] = policy
            p.grant['permitted_operation_kinds'] += ['technical-acceptance', 'acceptance-policy']
            p.policy['schema_version'] = 2
            binding = {k: p.grant[k] for k in ('plan_id', 'package_id', 'registry_revision', 'plan_path',
                                               'anchor', 'scope_ref', 'scope_revision')}
            binding.update(authority_sha=p.grant['plan_sha'], purpose='Build the bounded feature', evidence_refs=[p.plan_path])
            self.technical_inputs = []
            for path, scope in zip(paths, p.grant['required_scope_refs']):
                assertion = dict(delivery_ref='delivery:one', version=p.version, scope_ref=scope,
                    condition_id='quality', decision='passed', evidence_mode='author-verified-input', supersedes=[])
                frozen = dict(assessment_id='graph-quality', assessor_ref='agent-one',
                    binding_ref=op.binding_reference('task-one', binding), acceptance_policy_sha256=policy['sha256'],
                    assertion=assertion)
                p.write(path, json.dumps(frozen))
                self.technical_inputs.append((path, frozen))
            p.write(p.policy_path, '<!-- orrery:operation-authorizations:v2 -->\n```json\n' + json.dumps(p.policy) + '\n```\n')
            p.commit('Isolated author responsibility and frozen technical evidence')
            p.git('update-ref', p.author_ref, p.git('rev-parse', 'HEAD').strip())
            p.admit()
        self.prepared = self.project.prepare()
        self.context = self.prepared['context']
        self.host = oc.require_context(self.context)['host']
        self.binding = self.host.catalog['packages'][0]['binding']
        self.read_prepared = self.project.prepare(mode='read', history_ref=self.prepared['descriptor']['context_id'])
        self.ref = self.read_prepared['descriptor']['context_id']
        self.reader = TaskOperationReader(self.project.root, self.host.common, self.ref)
        self.revision = 0
        self.binding_ref = None

    def close(self):
        self.project.close()

    def call(self, kind, payload, key=None):
        value = op.record_operation(self.context, workstream_id='task-one', kind=kind, payload=payload,
            binding_ref=None if kind == 'bind' else self.binding_ref, expected_revision=self.revision, idempotency_key=key or f'op-{self.revision+1}')
        self.revision = value['event']['revision']
        if kind == 'bind':
            self.binding_ref = value['result']['binding_ref']
        return value

    def bind(self):
        return self.call('bind', self.binding)

    def source(self, kind, ref, payload, user=None):
        return record_source(self.context, source_type=kind, source_ref=ref, payload=payload, user_feedback_ref=user)

    def delivery(self):
        p = self.project
        self.source('validation', 'validation:one', {**p.validation, 'evidence_ref': 'docs/validation-input.json'})
        return {'delivery_ref': 'delivery:one', 'head_oid': p.version, 'artifact_sha256': None,
                'coverage': p.coverage, 'remaining_scope': [], 'validation_refs': ['validation:one'],
                'review_refs': [], 'completeness': 'complete'}

    def technical_close(self):
        policy = self.project.grant['acceptance_policy']
        payload = {k: v for k, v in self.technical_inputs[0][1].items() if k != 'assertion'}
        payload['assertions'] = [{**frozen['assertion'], 'evidence_refs': [dict(ref=path, sha256=oc.digest(frozen))]}
                                 for path, frozen in self.technical_inputs]
        receipt = self.source('technical-acceptance', 'assessment:graph', payload)
        self.call('technical-acceptance', dict(assessment_id='graph-quality', source_ref='assessment:graph',
            source_sha256=receipt['source_sha256'], policy_sha256=policy['sha256'], coverage=self.project.coverage))
        record = op.query_operations(self.context)['packages'][0]
        if not record['close_eligibility']['eligible']:
            raise AssertionError(record['close_eligibility'])
        self.call('close', dict(reason='completed', coverage=self.project.coverage, evidence_refs=['assessment:graph'],
            acceptance_policy_sha256=policy['sha256'], acceptance_evidence_digest=record['close_eligibility']['evidence_digest']))

    def snapshot(self):
        # Advance only the reader's polling budget, not any source fact or readiness.
        self.reader._next_read = 0
        return self.reader.snapshot()

    def card_model(self, *, snapshot=None, observation=None, registry=None):
        from project_orrery_core.planning_context import read_planning_inputs
        from project_orrery_observatory.workstream_experience import build_experience_model
        inputs = [registry or self.registry_path]
        if observation:
            inputs.append('docs/' + observation + '.md')
        planning = read_planning_inputs(self.project.root, inputs=inputs, authority_sha=self.plan_source_sha)
        if planning['status'] != 'ready':
            raise AssertionError(planning)
        return build_experience_model({'nodes': [], 'edges': [], 'planning_context': {'planning': planning},
                                       'task_operations': snapshot if snapshot is not None else self.snapshot()})

    def card(self, **kwargs):
        return next(n for n in self.card_model(**kwargs)['nodes'] if n['id'] == 'planned:plan-one:package-a')

    def accept(self, coverage, number=1, previous=None, decision='accepted'):
        from project_orrery_core import feedback_coverage as fb
        ref = 'acceptance:' + str(number)
        feedback = fb.build_feedback(feedback_id='card-feedback', revision=number,
            previous_event_sha256=previous, idempotency_key=ref, recorded_at='2026-09-08T00:00:00Z',
            source={'kind': 'unverified-external', 'member_id': 'agent-one', 'evidence_ref': 'user:isolated'},
            coverage=[{'workstream_id': 'task-one', 'delivery_ref': x['delivery_ref'], 'head_oid': x['version'],
                       'scope_ref': x['scope_ref'], 'decision': decision} for x in coverage], supersedes=[], note='')
        receipt = self.source('user-feedback', ref, {'feedback': feedback, 'coverage': coverage}, 'user:isolated')
        self.call('feedback', {'feedback_ref': ref + '#feedback', 'feedback_sha256': oc.digest(feedback),
            'source_receipt_ref': ref, 'source_receipt_sha256': receipt['source_sha256'],
            'policy_ref': self.project.policy_path, 'actor_ref': 'agent-one', 'user_feedback_ref': 'user:isolated',
            'coverage': coverage})
        return feedback


class DeliveryEquivalenceProofTests(unittest.TestCase):
    """Pure source/opaque-query seams; not real Local issuance evidence."""

    def setUp(self):
        from project_orrery_core import operation_consumer_sources as sources
        self.s = sources
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('pure test spawned process')))
        self.enterContext(patch('subprocess.run', side_effect=AssertionError('pure test spawned Git')))
        package = {'package_id': 'package-a', 'label': '临时任务', 'line': '工作线', 'scope_ref': 'docs/plan.md',
                   'task_ids': ['task-one'], 'depends_on': [{'package_id': 'producer', 'condition': 'interface-ready'}]}
        producer = {**package, 'package_id': 'producer', 'task_ids': [], 'depends_on': []}
        self.old = {'schema_version': 1, 'plan_id': 'plan-one', 'revision': 1, 'packages': [package, producer]}
        self.new = copy.deepcopy(self.old); self.new['revision'] = 2
        self.new['packages'].append({**producer, 'package_id': 'unrelated'})
        self.inputs = {'schema_version': 1, 'contract_type': 'workstream-package-inputs',
            'plan_id': 'plan-one', 'registry_revision': 1, 'source_class': 'author-recorded', 'groups': [
                {'group_id': 'input-a', 'consumer_package_id': 'package-a', 'operator': 'all',
                 'stage': 'before', 'coverage': 'listed-only', 'inputs': [
                     {'input_id': 'p-a', 'producer_package_id': 'producer', 'label': 'interface',
                      'observation': 'unknown', 'evidence_refs': ['docs/evidence.md']}]}]}
        self.current_inputs = copy.deepcopy(self.inputs); self.current_inputs['registry_revision'] = 2
        self.binding = {'plan_id': 'plan-one', 'package_id': 'package-a', 'registry_revision': 1,
            'plan_path': 'docs/plan.md', 'authority_sha': 'a' * 40, 'anchor': 'package-package-a',
            'scope_ref': 'scope-a', 'scope_revision': 1, 'purpose': 'purpose'}

    def compare(self, document=lambda p: 'blob'):
        return self.s._delivery_equivalence(self.binding, 'task-one', self.old, self.new,
            self.inputs, self.current_inputs, lambda p: 'blob', document)

    def test_unrelated_package_keeps_exact_single_package_and_unknown_axes(self):
        proof = self.compare()
        self.assertEqual(proof['status'], 'matched')
        self.assertFalse(proof['acceptance_carried'])
        self.assertFalse(proof['execution_capability'])
        self.assertEqual(proof['consumer_status'], 'unknown')
        self.assertEqual(proof['bound_registry_revision'], 1)
        self.assertEqual(proof['registry_revision'], 2)

    def test_observation_changes_preserve_delivery_not_current_input_readiness(self):
        observations = ('unknown', 'recorded-available', 'recorded-unavailable', 'recorded-rejected')
        for old in observations:
            for current in observations:
                with self.subTest(old=old, current=current):
                    self.inputs['groups'][0]['inputs'][0]['observation'] = old
                    self.current_inputs['groups'][0]['inputs'][0]['observation'] = current
                    untouched = copy.deepcopy((self.inputs, self.current_inputs))
                    proof = self.compare()
                    self.assertEqual(proof['status'], 'matched')
                    self.assertEqual(proof['input_groups_sha256'], self.s.digest(self.current_inputs['groups']))
                    self.assertFalse(proof['acceptance_carried'])
                    self.assertFalse(proof['execution_capability'])
                    self.assertEqual(proof['consumer_status'], 'unknown')
                    self.assertEqual((self.inputs, self.current_inputs), untouched)

    def test_observation_change_cannot_hide_input_definition_or_evidence_changes(self):
        pristine = copy.deepcopy(self.current_inputs)
        changes = (('group_id', 'changed'), ('consumer_package_id', 'producer'),
                   ('operator', 'any'), ('stage', 'after'), ('coverage', 'complete'),
                   ('input_id', 'other-input'), ('producer_package_id', 'unrelated'),
                   ('label', 'different requirement'), ('evidence_refs', ['docs/other.md']),
                   ('inputs', []))
        for field, value in changes:
            self.current_inputs = copy.deepcopy(pristine)
            group = self.current_inputs['groups'][0]
            group['inputs'][0]['observation'] = 'recorded-available'
            target = group if field in group else group['inputs'][0]
            target[field] = value
            with self.subTest(field=field), self.assertRaises(oc.NeedsRevalidation):
                self.compare()
        self.current_inputs = copy.deepcopy(pristine)
        self.current_inputs['groups'][0]['inputs'][0]['observation'] = 'recorded-available'
        with self.assertRaisesRegex(oc.NeedsRevalidation, 'related-input-content-changed'):
            self.compare(lambda p: 'changed-evidence-blob')

    def test_preparation_keeps_current_observation_source_and_proof(self):
        self.current_inputs['groups'][0]['inputs'][0]['observation'] = 'recorded-unavailable'
        state, event = self.prepared_sources()
        proof = state['delivery_versions'][op.binding_reference('task-one', self.binding)]
        self.assertEqual(proof['status'], 'matched')
        self.assertEqual(proof['input_groups_sha256'], self.s.digest(self.current_inputs['groups']))
        self.assertIn('docs/inputs.md', state['sources'])
        self.assertEqual(self.current_inputs['groups'][0]['inputs'][0]['observation'], 'recorded-unavailable')

    def test_current_input_gates_still_project_current_observation(self):
        from project_orrery_observatory.workstream_experience import build_experience_model
        plan = {**self.new, 'source': {'sha': 'b' * 40}}
        for observation, readiness, status in (
                ('unknown', 'unknown', '输入待核对'),
                ('recorded-available', 'recorded-available', '已有可用记录'),
                ('recorded-unavailable', 'waiting', '等待交付'),
                ('recorded-rejected', 'rejected', '体验未通过')):
            with self.subTest(observation=observation):
                self.current_inputs['groups'][0]['inputs'][0]['observation'] = observation
                self.assertEqual(self.compare()['status'], 'matched')
                model = build_experience_model({'planning_context': {'planning': {
                    'plans': [plan], 'package_inputs': [{**self.current_inputs,
                        'source': {'sha': 'b' * 40, 'path': 'docs/inputs.md'}}]}}})
                edge, = [edge for edge in model['edges'] if edge.get('authored_input')]
                self.assertEqual((edge['readiness'], edge['status']), (readiness, status))

    def test_scope_mapping_dependencies_groups_evidence_changes_reject(self):
        pristine = copy.deepcopy((self.new, self.current_inputs))
        for change in ('scope_ref', 'task_ids', 'depends_on', 'producer', 'group', 'evidence', 'missing',
                       'duplicate', 'future', 'input-version'):
            self.new, self.current_inputs = copy.deepcopy(pristine)
            package = self.new['packages'][0]
            if change == 'scope_ref': package['scope_ref'] = 'docs/other.md'
            elif change == 'task_ids': package['task_ids'] = ['other']
            elif change == 'depends_on': package['depends_on'] = []
            elif change == 'producer': self.new['packages'][1]['task_ids'] = ['other']
            elif change == 'group': self.current_inputs['groups'][0]['operator'] = 'any'
            elif change == 'missing': self.current_inputs['groups'] = []
            elif change == 'duplicate': self.current_inputs['groups'] *= 2
            elif change == 'future': self.new['revision'] = 1
            elif change == 'input-version': self.current_inputs['registry_revision'] = 1
            with self.subTest(change=change), self.assertRaises(oc.NeedsRevalidation):
                self.compare((lambda p: 'changed') if change == 'evidence' else (lambda p: 'blob'))

    def prepared_sources(self):
        s = self.s
        def annotation(marker, doc): return marker + '\n```json\n' + json.dumps(doc) + '\n```\n'
        data = {}
        for sha, registry, inputs in (('a' * 40, self.old, self.inputs), ('b' * 40, self.new, self.current_inputs)):
            data[sha, 'docs/registry.md'] = annotation('<!-- orrery:plan-packages:v1 -->', registry)
            data[sha, 'docs/inputs.md'] = annotation(s.INPUTS_MARKER, inputs)
            data[sha, 'docs/evidence.md'] = 'Evidence unchanged'
        blobs = {s._hash(raw.encode()): raw.encode() for raw in data.values()}
        self.enterContext(patch.dict(os.environ, {'ORRERY_PLANNING_INPUTS': 'docs/registry.md;docs/inputs.md'}))
        def document(root, sha, path, **kwargs):
            raw = data[sha, path]; digest = s._hash(raw.encode())
            return raw, digest, digest, digest
        self.enterContext(patch.object(s, '_committed_document', side_effect=document))
        self.enterContext(patch.object(s, '_historical_plan_blob', side_effect=lambda root, sha, path: s._hash(data[sha, path].encode())))
        self.enterContext(patch.object(s.local, '_git', side_effect=lambda root, command, kind, blob: blobs[blob]))
        state = {'root': Path('unused'), 'authority_sha': 'b' * 40, 'sources': {}}
        event = {'kind': 'bind', 'workstream_id': 'task-one', 'payload': self.binding}
        s._prepare_delivery_versions(state, [event], {'relations': []})
        return state, event

    def test_preparation_reads_configured_committed_sources_and_produces_no_authority(self):
        state, event = self.prepared_sources()
        ref = op.binding_reference('task-one', self.binding)
        proof = state['delivery_versions'][ref]
        self.assertEqual(proof['status'], 'matched')
        self.assertEqual(proof['registry_path'], 'docs/registry.md')
        self.assertIn('docs/evidence.md', state['sources'])
        # Adding a second same-plan declaration cannot select the first one.
        with patch.dict(os.environ, {'ORRERY_PLANNING_INPUTS': 'docs/registry.md;docs/inputs.md;docs/registry.md'}):
            self.s._prepare_delivery_versions(state, [event], {'relations': []})
            self.assertEqual(state['delivery_versions'], {})

    def test_preparation_document_budget_fails_closed(self):
        state, event = self.prepared_sources()
        with patch.object(self.s, 'MAX_DOCUMENTS', 0):
            self.s._prepare_delivery_versions(state, [event], {'relations': []})
        self.assertEqual(next(iter(state['delivery_versions'].values()))['status'], 'unknown')

    def test_opaque_query_revalidates_relations_and_does_not_leak_mutable_proof(self):
        s = self.s
        state, event = self.prepared_sources()
        ref = op.binding_reference('task-one', self.binding)
        event['event_sha256'] = 'event-hash'
        state.update(common=Path('unused-common'), project_ref='project',
            prepared_operation_cursor={'revision': 1, 'event_sha256': 'event-hash'},
            source_fingerprint='fingerprint', binding_versions={ref: {'anchor_valid': True, 'blob': 'plan-blob'}})
        state['sources']['docs/plan.md'] = {'blob': 'plan-blob', 'content_sha256': 'plan-content'}
        records = {'events': [event], 'cursor': state['prepared_operation_cursor'], 'relations': []}
        prepared = s.PreparedBindingPlans()
        s._PREPARED_PLANS[prepared] = state
        with patch.object(s, '_current'), patch.object(s, '_read_operations', return_value=records), patch.object(s, 'require_context'):
            self.assertEqual(s.query_binding_plans({}, None)['status'], 'unknown')
            value = s.query_binding_plans(prepared, None)
            self.assertEqual(value['bindings'][ref]['delivery_equivalence']['status'], 'matched')
            value['bindings'][ref]['delivery_equivalence']['package'].clear()
            self.assertTrue(s.query_binding_plans(prepared, None)['bindings'][ref]['delivery_equivalence']['package'])
            records['relations'] = [{'changed': True}]
            self.assertEqual(s.query_binding_plans(prepared, None)['bindings'][ref]['delivery_equivalence']['status'], 'unknown')
        with patch.object(s, '_current', side_effect=oc.NeedsRevalidation('changed')):
            self.assertEqual(s.query_binding_plans(prepared, None)['status'], 'unknown')

    def test_source_configuration_drift_invalidates_without_git(self):
        state = {'invalidated': False, 'planning_paths': ('docs/old.md',)}
        with patch.dict(os.environ, {'ORRERY_PLANNING_INPUTS': 'docs/new.md'}), self.assertRaises(oc.NeedsRevalidation):
            self.s._current(state)
        self.assertTrue(state['invalidated'])


class DeliveryEquivalenceNativeTests(unittest.TestCase):
    def test_real_binding_survives_unrelated_registration_but_not_plan_change(self):
        import subprocess
        import tempfile
        from project_orrery_core import operation_consumer_sources as sources
        original = subprocess.Popen
        calls = []
        temporary = Path(tempfile.gettempdir()).resolve()

        def bounded(args, *rest, **kwargs):
            self.assertIsInstance(args, (list, tuple))
            self.assertIn(Path(str(args[0])).name.lower(), ('git', 'git.exe'))
            directory = args[args.index('-C') + 1] if '-C' in args else kwargs.get('cwd')
            self.assertIsNotNone(directory)
            self.assertTrue(Path(directory).resolve().is_relative_to(temporary))
            calls.append(1)
            self.assertLessEqual(len(calls), 500)
            return original(args, *rest, **kwargs)

        with patch('subprocess.Popen', side_effect=bounded), \
             patch('socket.socket.connect', side_effect=AssertionError('network prohibited')), \
             patch.dict(os.environ, {'ORRERY_PLANNING_INPUTS': 'docs/card-registry.md;docs/card-inputs.md'}):
            r = PipelineRun(card_sources=True, proof_inputs=True)
            try:
                r.bind(); r.call('delivery', r.delivery())
                registry_path = r.project.root / r.registry_path
                raw = registry_path.read_text(encoding='utf-8')
                registry = json.loads(raw.split('```json\n')[1].split('```')[0])
                registry['revision'] = 2
                registry['packages'].append({**registry['packages'][0], 'package_id': 'unrelated', 'task_ids': []})
                registry_path.write_text('<!-- orrery:plan-packages:v1 -->\n```json\n' + json.dumps(registry) + '\n```\n',
                                         encoding='utf-8', newline='\n')
                input_path = r.project.root / 'docs/card-inputs.md'
                input_path.write_text(input_path.read_text(encoding='utf-8').replace('"registry_revision": 1', '"registry_revision": 2'),
                                      encoding='utf-8', newline='\n')
                r.project.commit('Only add unrelated package')
                r.plan_source_sha = r.project.git('rev-parse', 'HEAD').strip()
                r.project.git('update-ref', 'refs/heads/main', r.plan_source_sha)
                target = (1, 'native-current-source', r.plan_source_sha)
                r.reader.prepare_plan_proofs(target)
                with patch('subprocess.Popen', side_effect=AssertionError('query launched Git')):
                    snapshot = r.reader.snapshot(target)
                    self.assertEqual(snapshot['bound_plan_proofs']['bindings'][r.binding_ref]['delivery_equivalence']['status'], 'matched')
                node = r.card(snapshot=snapshot)
                self.assertTrue(node['operation_progress']['eligible'])
                self.assertIn('沿用登记 v1', node['status'])
                self.assertEqual(node['operation_progress']['acceptance'], 'unknown')
                self.assertFalse(node['operation_visibility']['can_collapse'])
                # Same identity/registry, actual content change invalidates the proof.
                plan = r.project.root / r.project.plan_path
                plan.write_text(plan.read_text(encoding='utf-8') + '\nChanged scope requirements.\n', encoding='utf-8', newline='\n')
                with patch('subprocess.Popen', side_effect=AssertionError('invalidation launched Git')):
                    self.assertEqual(sources.query_binding_plans(r.reader._prepared_plans, r.read_prepared['context'])['status'], 'unknown')
                r.project.commit('Change package Plan')
                r.plan_source_sha = r.project.git('rev-parse', 'HEAD').strip()
                r.project.git('update-ref', 'refs/heads/main', r.plan_source_sha)
                target = (2, 'changed-source', r.plan_source_sha)
                r.reader.prepare_plan_proofs(target)
                self.assertFalse(r.card(snapshot=r.reader.snapshot(target))['operation_progress']['eligible'])
            finally:
                r.close()
        print('Bounded native equivalence Git subprocesses:', len(calls))


class TaskOperationProjectionTests(unittest.TestCase):
    def run_fixture(self, **kwargs):
        run = PipelineRun(**kwargs)
        self.addCleanup(run.close)
        return run

    def test_consumer_reader_keeps_active_consumers_and_rejects_missing_domain(self):
        from tests.test_operation_consumer_sources import DomainProject
        from project_orrery_core.planning_context import read_planning_inputs
        from project_orrery_observatory.workstream_experience import build_experience_model
        p = DomainProject()
        self.addCleanup(p.close)
        p.call('bind', p.binding)
        state = oc.require_context(p.read)
        reader = TaskOperationReader(p.root, state['host'].common, state['record']['context_id'], p.domain_path)
        target = (1, 'isolated-source-generation', p.source_sha)
        reader.prepare_consumer_proof(target)
        planning = read_planning_inputs(p.root, inputs=[p.data['domain']['registry_path'], p.data['domain']['input_groups_path']])
        with patch('subprocess.run', side_effect=AssertionError('consumer snapshot launched Git')):
            snapshot = reader.snapshot(target)
            model = build_experience_model({'nodes': [], 'edges': [],
                'planning_context': {'planning': planning}, 'task_operations': snapshot})
        producer = next(n for n in model['nodes'] if n['id'] == 'planned:plan-one:package-b')
        self.assertEqual(producer['operation_visibility']['consumer_status'], 'present')
        self.assertFalse(producer['operation_visibility']['can_collapse'])
        self.assertTrue(model['edges'])
        default = TaskOperationReader(p.root, state['host'].common, state['record']['context_id'])
        self.assertEqual(default.snapshot(target)['consumer_domain']['completeness'], 'unknown')
        bad = TaskOperationReader(p.root, state['host'].common, state['record']['context_id'], 'docs/missing-domain.md')
        bad.prepare_consumer_proof(target)
        self.assertEqual(bad.snapshot(target)['consumer_domain']['completeness'], 'unknown')
        with patch('project_orrery_core.operation_consumer_sources.prepare_consumer_domain', side_effect=AssertionError('unconfigured reader prepared')):
            default.prepare_consumer_proof(target)

    def test_out_of_order_preparation_cannot_replace_latest_proof_or_retry(self):
        # Scheduling-only unit seam: no claim of real authority or Local issuance.
        for old_fails, return_to_old_target in ((False, False), (True, False), (False, True), (True, True)):
            with self.subTest(old_fails=old_fails, return_to_old_target=return_to_old_target):
                reader = TaskOperationReader(ROOT, ROOT, 'isolated-scheduling-seam')
                reader._view = reader._empty('ready')
                reader._next_read = float('inf')
                old_target = (1, 'old-generation', 'a' * 40)
                new_target = (2, 'new-generation', 'b' * 40)
                entered, release = threading.Event(), threading.Event()
                failures = []
                old_thread = None
                old_proof, new_proof = object(), object()
                def prepare(*args, **kwargs):
                    if threading.current_thread() is old_thread:
                        entered.set()
                        if not release.wait(5):
                            raise AssertionError('test did not release old preparation')
                        if old_fails:
                            raise OSError('older preparation failed after newer publication')
                        return old_proof
                    return new_proof
                def query(proof, context):
                    return {'status': 'ready', 'authority_sha': old_target[2] if proof is old_proof else new_target[2]}
                def old_run():
                    try:
                        reader.prepare_plan_proofs(old_target)
                    except BaseException as error:
                        failures.append(error)
                with patch('project_orrery_core.local_operation_adapter.resume_local_context', return_value=object()), \
                     patch('project_orrery_core.operation_consumer_sources.prepare_binding_plans', side_effect=prepare) as prepares, \
                     patch('project_orrery_core.operation_consumer_sources.query_binding_plans', side_effect=query), \
                     patch('subprocess.run', side_effect=AssertionError('scheduling unit test launched Git')):
                    old_thread = threading.Thread(target=old_run)
                    old_thread.start()
                    try:
                        self.assertTrue(entered.wait(5))
                        reader.prepare_plan_proofs(new_target)
                        self.assertIs(reader._prepared_plans, new_proof)
                        if return_to_old_target:
                            # A -> B -> A still denotes a new preparation, not
                            # permission for the first A to publish late.
                            new_target = old_target
                            reader._next_read = float('inf')
                            reader.prepare_plan_proofs(new_target)
                    finally:
                        release.set()
                        old_thread.join(5)
                    self.assertFalse(old_thread.is_alive())
                    self.assertEqual(failures, [])
                    self.assertIs(reader._prepared_plans, new_proof)
                    self.assertEqual(reader._proof_target, new_target)
                    self.assertEqual(reader._proof_view['authority_sha'], new_target[2])
                    self.assertEqual(reader._proof_retry_at, float('inf'))
                    reader._next_read = float('inf')
                    reader.prepare_plan_proofs(new_target)
                    self.assertEqual(prepares.call_count, 3 if return_to_old_target else 2)
                    self.assertEqual(reader.snapshot(new_target)['bound_plan_proofs']['authority_sha'], new_target[2])

    def test_binding_plan_proofs_require_real_context_and_prepared_completed_binding(self):
        from project_orrery_core import operation_consumer_sources as sources
        r = self.run_fixture(card_sources=True)
        read = r.read_prepared['context']
        empty = sources.prepare_binding_plans(r.project.root, read_context=read)
        r.bind()
        with patch('subprocess.run', side_effect=AssertionError('query launched Git')):
            value = sources.query_binding_plans(empty, read)
            self.assertEqual(value['bindings'][r.binding_ref]['status'], 'unknown')
            self.assertEqual(value['consumer_status'], 'unknown')
            self.assertEqual(sources.query_binding_plans({'bindings': value['bindings']}, read)['status'], 'unknown')
            self.assertEqual(sources.query_binding_plans(sources.PreparedConsumerDomain(), read)['status'], 'unknown')
            self.assertEqual(sources.query_binding_plans(empty, r.context)['status'], 'unknown')
            with self.assertRaises(oc.NeedsRevalidation):
                sources.prepare_binding_plans(r.project.root, read_context=r.context)
        # Publish the actual bound Plan on the normal integration ref.
        r.project.git('update-ref', 'refs/heads/main', r.plan_source_sha)
        with patch.object(sources, 'MAX_BOUND_PLAN_DOCUMENTS', 0), self.assertRaisesRegex(
                oc.NeedsRevalidation, 'document-count-limit'):
            sources.prepare_binding_plans(r.project.root, read_context=read)
        with patch.object(sources, 'MAX_HISTORICAL_PLAN_VERSIONS', 0), self.assertRaisesRegex(
                oc.NeedsRevalidation, 'version-count-limit'):
            sources.prepare_binding_plans(r.project.root, read_context=read)
        prepared = sources.prepare_binding_plans(r.project.root, read_context=read)
        with patch('subprocess.run', side_effect=AssertionError('query launched Git')):
            value = sources.query_binding_plans(prepared, read)
            self.assertEqual(value['bindings'][r.binding_ref]['status'], 'matched')
            self.assertNotIn('completeness', value)
            self.assertEqual(value['consumer_status'], 'unknown')
        # Mutating the public result does not mutate the opaque prepared source.
        value['bindings'][r.binding_ref]['sha256'] = 'f' * 64
        fresh = sources.query_binding_plans(prepared, read)
        self.assertNotEqual(fresh['bindings'][r.binding_ref]['sha256'], 'f' * 64)
        marker = r.host.issuer.directory / ('revoked-' + oc.digest(r.ref))
        marker.write_text('revoked isolated read locator', encoding='utf-8')
        with patch('subprocess.run', side_effect=AssertionError('revocation check launched Git')):
            self.assertEqual(sources.query_binding_plans(prepared, read)['status'], 'unknown')

    def test_rejects_writer_foreign_project_and_common_without_leaking_locator(self):
        r = self.run_fixture()
        writer = TaskOperationReader(r.project.root, r.host.common, r.prepared['descriptor']['context_id'])
        self.assertEqual(writer.snapshot()['status'], 'unavailable')
        foreign = TaskOperationReader(r.project.fixture.repository, r.host.common, r.ref)
        self.assertEqual(foreign.snapshot()['status'], 'unavailable')
        wrong_common = TaskOperationReader(r.project.root, r.project.fixture.repository / '.git', r.ref)
        self.assertEqual(wrong_common.snapshot()['status'], 'unavailable')
        r.bind()
        value = r.snapshot()
        self.assertEqual(value['status'], 'ready')
        self.assertNotIn(r.ref, json.dumps(value))
        self.assertTrue(all('context_ref' not in event for event in value['events']))

    def test_pending_delivery_not_projected_and_replay_does_not_duplicate(self):
        r = self.run_fixture(card_sources=True)
        r.bind()
        payload = r.delivery()
        original = oc.os.replace
        def interrupt(source, target):
            original(source, target)
            if Path(target).parent.name == 'events':
                raise OSError('isolated fault after intent publication')
        with patch.object(oc.os, 'replace', interrupt):
            with self.assertRaises(OSError):
                r.call('delivery', payload, 'pending-delivery')
        pending = r.snapshot()
        self.assertEqual(pending['status'], 'ready')
        self.assertEqual(pending['cursor']['revision'], 1)
        self.assertEqual(len(pending['pending_operations']), 1)
        self.assertIsNone(pending['packages'][0]['delivery'])
        self.assertEqual(len(pending['events']), 1)
        self.assertEqual(r.card(snapshot=pending)['operation_progress']['delivery'], 'unknown')
        self.assertNotIn('已交付', r.card(snapshot=pending)['status'])
        self.assertTrue(r.call('delivery', payload, 'pending-delivery')['deduplicated'])
        finished = r.snapshot()
        self.assertEqual(finished['cursor']['revision'], 2)
        self.assertEqual(finished['pending_operations'], [])
        self.assertEqual(finished['packages'][0]['delivery'], payload)
        self.assertIn('记录：已交付', r.card(snapshot=finished)['status'])
        self.assertTrue(r.call('delivery', payload, 'pending-delivery')['deduplicated'])
        self.assertEqual(r.snapshot()['fingerprint'], finished['fingerprint'])

    def test_revoked_read_source_retains_stale_snapshot(self):
        r = self.run_fixture(card_sources=True)
        r.bind()
        r.call('delivery', r.delivery())
        before = r.snapshot()
        marker = r.host.issuer.directory / ('revoked-' + oc.digest(r.ref))
        marker.write_text('revoked isolated read locator', encoding='utf-8')
        after = r.snapshot()
        self.assertEqual(after['status'], 'stale')
        self.assertEqual(after['packages'], before['packages'])
        self.assertEqual(after['events'], before['events'])
        self.assertNotEqual(after['fingerprint'], before['fingerprint'])
        self.assertFalse(after['execution_capability'])
        self.assertIn('已交付', r.card(snapshot=before)['status'])
        stale = r.card(snapshot=after)
        self.assertEqual((stale['status'], stale['visual']), ('记录：待核对', 'unknown'))
        self.assertFalse(stale['operation_progress']['eligible'])

    def test_card_exact_sources_missing_compatible_conflicting_and_wrong_binding(self):
        r = self.run_fixture(card_sources=True)
        r.bind()
        r.call('delivery', r.delivery())
        snapshot = r.snapshot()
        missing = r.card(snapshot=snapshot)
        self.assertEqual(missing['operation_progress']['status'], '记录：已交付 · 验收责任未配置或范围待核对', missing['operation_records'])
        self.assertEqual(missing['visual'], 'delivered')
        self.assertFalse(missing['current'])
        compatible = r.card(snapshot=snapshot, observation='compatible')
        self.assertEqual(compatible['status'], missing['status'])
        self.assertEqual(compatible['axes']['integration'], '尚未整合')
        self.assertEqual(compatible['authored_display']['status'], '已交付 · 验收安排待核对')
        conflicting = r.card(snapshot=snapshot, observation='conflicting')
        # A current signed delivery supersedes an older authored not-started
        # observation; its conflicting provenance must remain independently visible.
        self.assertTrue(conflicting['operation_progress']['eligible'])
        self.assertEqual(conflicting['delivery_display']['label'], '已交付')
        self.assertEqual(conflicting['authored_display']['status'], '尚未开始')
        self.assertEqual(conflicting['operation_progress']['delivery'], 'delivered')
        self.assertIn('author-delivery-observation-differs', conflicting['operation_records'][0]['conflicts'])
        wrong = r.card(snapshot=snapshot, registry='docs/wrong-registry.md')
        self.assertEqual((wrong['delivery_display']['label'], wrong['visual']), ('交付待核对', 'unknown'))
        self.assertFalse(wrong['operation_progress']['eligible'])
        self.assertEqual(wrong['operation_records'][0]['binding_role'], 'historical')
        first = r.accept(r.project.coverage[:1])
        r.accept(r.project.coverage[1:], number=2, previous=first['event_sha256'], decision='changes-requested')
        negative = r.snapshot()
        card = r.card(snapshot=negative)
        self.assertEqual((card['acceptance_display']['label'], card['visual']), ('要求返工', 'rejected'))
        self.assertEqual(card['operation_progress']['acceptance'], 'rework-requested')
        self.assertEqual(card['operation_progress']['accepted_scope_count'], 1)
        conflict = r.card(snapshot=negative, observation='accepted')
        self.assertFalse(conflict['operation_progress']['eligible'])
        self.assertEqual(conflict['authored_display']['status'], '已验收')
        self.assertIn('author-acceptance-observation-differs', conflict['operation_records'][0]['conflicts'])

    def test_multiple_real_bindings_keep_exact_provenance_and_unknown_anchors(self):
        r = self.run_fixture(card_sources=True)
        r.bind()
        first = r.binding_ref
        r.project.grant['scope_revision'] = 2
        r.project.author_update()
        r.project.admit(scope_revision=2)
        r.prepared = r.project.prepare()
        r.context = r.prepared['context']
        r.binding = oc.require_context(r.context)['host'].catalog['packages'][0]['binding']
        r.bind()
        value = r.snapshot()
        self.assertEqual(value['status'], 'ready')
        self.assertEqual(len(value['packages']), 2)
        nodes, works = {}, []
        attach_operation_records(nodes, works, value)
        entries = nodes['planned:plan-one:package-a']['operation_records']
        self.assertEqual({e['record']['binding_ref'] for e in entries}, {first, r.binding_ref})
        self.assertEqual({e['binding']['scope_revision'] for e in entries}, {1, 2})
        for entry in entries:
            self.assertEqual(op.binding_reference('task-one', entry['binding']), entry['record']['binding_ref'])
            self.assertIn('multiple-operation-bindings', entry['conflicts'])
        self.assertEqual(nodes['planned:plan-one:package-a']['operation_anchor'], 'unknown')
        card = r.card(snapshot=value)
        self.assertEqual((card['status'], card['visual']), ('记录：待核对', 'unknown'))
        self.assertFalse(card['operation_progress']['eligible'])


if __name__ == '__main__':
    unittest.main()
