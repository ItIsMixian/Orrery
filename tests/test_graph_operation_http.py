"""Bounded real HTTP evidence, not browser or production-startup acceptance."""
from __future__ import annotations

from contextlib import ExitStack, contextmanager
import copy
import hashlib
import http.client
import json
import logging
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/docsite'))
from tests.test_task_operation_projection import PipelineRun
from project_orrery_observatory.workstream_graph_cache import WorkstreamGraphDelivery
from project_orrery_observatory.workstream_relation_graph import project_core_relation_graph
from build_workstream_relation_graph import core_relation_provider
import serve_orrery as service
from serve_team_observatory import TeamUIState


@contextmanager
def isolated_io():
    """Fail before external I/O; count actual children, including background Git."""
    original_popen, original_run = subprocess.Popen, subprocess.run
    original_connect, original_bind = socket.socket.connect, socket.socket.bind
    original_getaddrinfo = socket.getaddrinfo
    original_handle = service.UnifiedHandler.handle
    request_thread = threading.local()
    lock = threading.Lock()
    audit = {'children': 0, 'request_children': 0, 'violations': [], 'ports': set()}
    children = []
    temporary_root = Path(tempfile.gettempdir()).resolve()

    def refuse(reason):
        audit['violations'].append(reason)
        raise AssertionError(reason)

    def popen(args, *positional, **kwargs):
        with lock:
            if getattr(request_thread, 'active', False):
                audit['request_children'] += 1
                refuse('HTTP request attempted a subprocess')
            if not isinstance(args, (list, tuple)) or not args or Path(str(args[0])).stem.lower() != 'git':
                refuse('only bounded local Git children are permitted')
            if kwargs.get('shell'):
                refuse('shell subprocess is forbidden')
            cwd = kwargs.get('cwd')
            if '-C' in args:
                cwd = args[args.index('-C') + 1]
            if cwd is None or not Path(cwd).resolve().is_relative_to(temporary_root):
                refuse('Git target is outside the disposable project')
            if audit['children'] >= 500:
                refuse('shared two-scenario subprocess ceiling reached')
            audit['children'] += 1
        # No global/system Git hooks, transports, prompts or credentials.
        kwargs['env'] = {**kwargs.get('env', os.environ), 'GIT_CONFIG_NOSYSTEM': '1',
                         'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_ALLOW_PROTOCOL': 'file',
                         'GIT_TERMINAL_PROMPT': '0'}
        if os.name == 'nt':
            kwargs['creationflags'] = kwargs.get('creationflags', 0) | subprocess.CREATE_NO_WINDOW
        child = original_popen(args, *positional, **kwargs)
        children.append(child)
        return child

    def run(*args, **kwargs):
        kwargs.setdefault('timeout', 20)
        return original_run(*args, **kwargs)

    def connect(sock, address):
        if not isinstance(address, tuple) or address[0] != '127.0.0.1' or address[1] not in audit['ports']:
            refuse('connection outside the owned HTTP listener')
        return original_connect(sock, address)

    def bind(sock, address):
        if address != ('127.0.0.1', 0):
            refuse('only an ephemeral loopback listener is permitted')
        return original_bind(sock, address)

    def getaddrinfo(host, *args, **kwargs):
        if host != '127.0.0.1':
            refuse('external DNS is forbidden')
        return original_getaddrinfo(host, *args, **kwargs)

    def handle(handler):
        request_thread.active = True
        try:
            return original_handle(handler)
        finally:
            request_thread.active = False

    with ExitStack() as stack:
        stack.enter_context(patch('subprocess.Popen', side_effect=popen))
        stack.enter_context(patch('subprocess.run', side_effect=run))
        stack.enter_context(patch.object(socket.socket, 'connect', connect))
        stack.enter_context(patch.object(socket.socket, 'connect_ex', lambda *_: refuse('connect_ex forbidden')))
        stack.enter_context(patch.object(socket.socket, 'bind', bind))
        stack.enter_context(patch.object(socket.socket, 'sendto', lambda *_: refuse('datagram forbidden')))
        stack.enter_context(patch('socket.getaddrinfo', side_effect=getaddrinfo))
        stack.enter_context(patch('socket.getfqdn', return_value='127.0.0.1'))
        stack.enter_context(patch.object(service.UnifiedHandler, 'handle', handle))
        try:
            yield audit
        finally:
            # Only handles actually created by this fixture, never discovered PIDs.
            for child in children:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=5)


class CurrentBindingSelectionTests(unittest.TestCase):
    """Pure projection inputs only; not new Local/HTTP issuance evidence."""

    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('pure input test launched a child')))
        self.enterContext(patch('subprocess.run', side_effect=AssertionError('pure input test launched Git')))

    def inputs(self, revisions=(1, 2)):
        from project_orrery_core.task_operations import binding_reference
        identity = 'planned:plan-one:package-a'
        work = {'id': identity, 'plan_id': 'plan-one', 'package_id': 'package-a',
                'task_ids': ['task-one'], 'source': {'revision': 2},
                'plan_source': {'sha': 'a' * 40, 'path': 'docs/plan.md',
                                'anchor': 'package-a', 'status': 'available', 'sha256': 'content'},
                'status': '作者状态', 'visual': 'recorded'}
        nodes = {identity: {'id': identity, 'status': '作者状态', 'visual': 'recorded',
                            'current': False, 'historical': False, 'runtime_status': 'unchanged'}}
        snapshot = {'status': 'ready', 'packages': [], 'events': [], 'history': [],
                    'currentness_scope': 'historical-not-revalidated', 'source_write_authority': 'not-granted',
                    'relation_scope': 'bounded-grant-only'}
        for number, revision in enumerate(revisions):
            binding = {'plan_id': 'plan-one', 'package_id': 'package-a', 'registry_revision': revision,
                       'authority_sha': ('a' if revision == 2 else 'b') * 40,
                       'plan_path': 'docs/plan.md', 'anchor': 'package-a',
                       'scope_ref': 'scope', 'scope_revision': 999 - number, 'purpose': 'Bound purpose'}
            ref = binding_reference('task-one', binding)
            record = {**{k: binding[k] for k in ('plan_id', 'package_id', 'registry_revision', 'authority_sha', 'purpose')},
                      'workstream_id': 'task-one', 'binding_ref': ref, 'closed': False,
                      'delivery': {'completeness': 'partial' if revision == 2 else 'complete',
                                   'coverage': [{'scope_ref': 'delivered'}],
                                   'remaining_scope': ['pending'] if revision == 2 else []},
                      'acceptance': []}
            event = {'kind': 'bind', 'workstream_id': 'task-one', 'binding_ref': ref,
                     'operation_id': f'bind-{number}', 'payload': binding}
            snapshot['packages'].append(record)
            snapshot['events'].append(event)
            snapshot['history'].append({'operation_ref': event['operation_id'], 'kind': 'bound'})
        return nodes, [work], snapshot

    def project(self, inputs):
        from project_orrery_observatory.task_operation_projection import attach_operation_records
        nodes, works, snapshot = copy.deepcopy(inputs)
        original = copy.deepcopy(snapshot)
        attach_operation_records(nodes, works, snapshot)
        self.assertEqual(snapshot, original)
        node = nodes[works[0]['id']]
        self.assertEqual(len(node['operation_records']), len(snapshot['packages']))
        self.assertEqual([e['record'] for e in node['operation_records']], snapshot['packages'])
        self.assertEqual(sorted(h['operation_ref'] for e in node['operation_records'] for h in e['history']),
                         sorted(h['operation_ref'] for h in snapshot['history']))
        self.assertEqual(node['current'], False)
        self.assertEqual(node['runtime_status'], 'unchanged')
        self.assertFalse(node['operation_visibility']['can_collapse'])
        return node

    def test_verified_old_and_unique_current_are_order_independent(self):
        inputs = self.inputs()
        summaries = []
        for reverse in (False, True):
            value = copy.deepcopy(inputs)
            if reverse:
                for key in ('packages', 'events', 'history'):
                    value[2][key].reverse()
            node = self.project(value)
            self.assertTrue(node['operation_progress']['eligible'])
            self.assertEqual(node['operation_progress']['delivery'], 'partial')
            self.assertEqual(sorted(e['binding_role'] for e in node['operation_records']), ['current', 'historical'])
            summaries.append((node['status'], node['visual'], node['operation_progress'], node['current_note']))
        self.assertEqual(*summaries)

    def equivalent_inputs(self, revisions=(1,)):
        value = self.inputs(revisions)
        work = value[1][0]
        work.update(depends_on=[], scope_ref='docs/plan.md')
        package = {'package_id': 'package-a', 'task_ids': ['task-one'],
                   'depends_on': [], 'scope_ref': 'docs/plan.md'}
        work['source'].update(package=package, declaration={'sha': 'a' * 40,
                             'path': 'docs/registry.md', 'sha256': 'registry-content'})
        proofs = value[2]['bound_plan_proofs'] = {'evidence_kind': 'bound-plan-content-consistency',
            'status': 'ready', 'authority_sha': 'a' * 40, 'bindings': {}}
        for record in value[2]['packages']:
            proofs['bindings'][record['binding_ref']] = {'status': 'matched',
                'authority_sha': record['authority_sha'], 'current_sha': 'a' * 40,
                'sha256': 'content', 'plan_path': 'docs/plan.md', 'anchor': 'package-a',
                'delivery_equivalence': {'status': 'matched', 'basis': 'unchanged-package-delivery-only',
                    'bound_registry_revision': record['registry_revision'], 'registry_revision': 2,
                    'registry_path': 'docs/registry.md', 'registry_sha256': 'registry-content',
                    'package': copy.deepcopy(package)}}
        return value

    def test_equivalent_delivery_has_source_version_but_no_acceptance_or_close(self):
        value = self.equivalent_inputs()
        record = value[2]['packages'][0]
        record['closed'] = True
        record['acceptance'] = [{'coverage': record['delivery']['coverage'][0], 'decision': 'accepted'}]
        node = self.project(value)
        progress = node['operation_progress']
        self.assertTrue(progress['eligible'])
        self.assertEqual((progress['delivery'], progress['acceptance'], progress['closure']),
                         ('delivered', 'unknown', 'unknown'))
        self.assertIn('沿用登记 v1', node['status'])
        self.assertTrue(node['operation_records'][0]['record']['closed'])
        self.assertEqual(node['operation_records'][0]['progress']['acceptance'], 'accepted')
        self.assertEqual(progress['accepted_scope_count'], 0)

    def test_equivalence_never_overrides_unique_current_and_is_order_independent(self):
        for revisions in ((1,), (1, 2), (1, 1), (1, 3)):
            summaries = []
            for reverse in (False, True):
                value = self.equivalent_inputs(revisions)
                if reverse:
                    for key in ('packages', 'events', 'history'):
                        value[2][key].reverse()
                node = self.project(value)
                self.assertEqual(node['operation_progress']['eligible'], revisions in ((1,), (1, 2)))
                if revisions == (1, 2):
                    self.assertEqual(node['operation_progress']['delivery'], 'partial')
                    self.assertNotIn('沿用', node['status'])
                summaries.append(node['operation_progress'])
            self.assertEqual(*summaries)

    def test_equivalence_requires_all_live_proof_and_projection_joins(self):
        for gap in ('proof', 'status', 'basis', 'revision', 'registry-path', 'registry-hash',
                    'package', 'tasks', 'dependencies', 'scope', 'plan-hash', 'current-sha',
                    'stale', 'fresh', 'negative-feedback'):
            value = self.equivalent_inputs()
            work, snapshot = value[1][0], value[2]
            record = snapshot['packages'][0]
            proof = snapshot['bound_plan_proofs']['bindings'][record['binding_ref']]
            equiv = proof['delivery_equivalence']
            if gap == 'proof': snapshot.pop('bound_plan_proofs')
            elif gap == 'status': equiv['status'] = 'unknown'
            elif gap == 'basis': equiv['basis'] = 'caller-says-identical'
            elif gap == 'revision': equiv['registry_revision'] = 99
            elif gap == 'registry-path': equiv['registry_path'] = 'docs/other.md'
            elif gap == 'registry-hash': equiv['registry_sha256'] = 'wrong'
            elif gap == 'package': equiv['package']['scope_ref'] = 'docs/other.md'
            elif gap == 'tasks': work['task_ids'] = ['task-one', 'another-task']
            elif gap == 'dependencies': work['depends_on'] = [{'package_id': 'other'}]
            elif gap == 'scope': work['scope_ref'] = 'docs/other.md'
            elif gap == 'plan-hash': proof['sha256'] = 'wrong'
            elif gap == 'current-sha': proof['current_sha'] = 'c' * 40
            elif gap == 'stale': snapshot['status'] = 'stale'
            elif gap == 'fresh': snapshot['fresh'] = False
            elif gap == 'negative-feedback':
                record['acceptance'] = [{'coverage': record['delivery']['coverage'][0], 'decision': 'rejected'}]
            with self.subTest(gap=gap):
                self.assertFalse(self.project(value)['operation_progress']['eligible'])

    def test_ambiguous_future_all_old_and_missing_evidence_stay_unknown(self):
        for revisions in ((2, 2), (1, 2, 3), (1,), (1, 1)):
            with self.subTest(revisions=revisions):
                node = self.project(self.inputs(revisions))
                self.assertFalse(node['operation_progress']['eligible'])
                self.assertEqual(node['visual'], 'unknown')
        for gap in ('bind', 'revision', 'plan-status', 'plan-sha', 'path', 'anchor', 'mapping', 'old-bind'):
            value = self.inputs()
            if gap == 'bind': value[2]['events'].pop()
            elif gap == 'old-bind': value[2]['events'].pop(0)
            elif gap == 'revision': value[1][0]['source'].clear()
            elif gap == 'plan-status': value[1][0]['plan_source'].pop('status')
            elif gap == 'plan-sha': value[1][0]['plan_source'].pop('sha')
            elif gap in ('path', 'anchor'): value[1][0]['plan_source'][gap] = 'other'
            elif gap == 'mapping': value[1][0]['task_ids'] = []
            # Missing bind evidence also means its history cannot be associated;
            # retain the original records and the global history, not invented links.
            if gap in ('bind', 'old-bind'):
                remaining = {e['operation_id'] for e in value[2]['events']}
                value[2]['history'] = [h for h in value[2]['history'] if h['operation_ref'] in remaining]
            with self.subTest(gap=gap):
                self.assertFalse(self.project(value)['operation_progress']['eligible'])

    def test_current_cross_commit_content_proof_must_match(self):
        value = self.inputs()
        source = value[1][0]['plan_source']
        source['sha'] = 'c' * 40
        current = value[2]['packages'][1]
        value[2]['bound_plan_proofs'] = {
            'evidence_kind': 'bound-plan-content-consistency', 'status': 'ready', 'authority_sha': source['sha'],
            'bindings': {current['binding_ref']: {'status': 'matched', 'authority_sha': current['authority_sha'],
                'current_sha': source['sha'], 'sha256': source['sha256'],
                'plan_path': source['path'], 'anchor': source['anchor']}}}
        self.assertTrue(self.project(value)['operation_progress']['eligible'])
        for gap in ('sha256', 'anchor', 'current_sha'):
            bad = copy.deepcopy(value)
            bad[2]['bound_plan_proofs']['bindings'][current['binding_ref']][gap] = 'wrong'
            with self.subTest(gap=gap):
                self.assertFalse(self.project(bad)['operation_progress']['eligible'])

    def test_single_current_and_compatible_author_keep_partial_progress(self):
        for revisions in ((2,), (1, 2)):
            value = self.inputs(revisions)
            value[1][0]['progress'] = {'status': 'recorded', 'observation': {'delivery_state': 'partial'}}
            with self.subTest(revisions=revisions):
                node = self.project(value)
                self.assertTrue(node['operation_progress']['eligible'])
                self.assertEqual(node['operation_progress']['delivery'], 'partial')
                self.assertEqual(node['authored_display']['status'], '作者状态')
                for entry in node['operation_records']:
                    self.assertEqual(entry['source_write_authority'], 'not-granted')
                    self.assertEqual(entry['currentness_scope'], 'historical-not-revalidated')
                    if entry['binding_role'] == 'historical':
                        self.assertEqual(entry['progress']['delivery'], 'delivered')
                        self.assertNotIn('author-delivery-observation-differs', entry['conflicts'])

    def test_future_and_duplicate_current_summaries_are_order_independent(self):
        for revisions in ((1, 2, 3), (2, 2), (1, 1)):
            value = self.inputs(revisions)
            first = self.project(value)
            for key in ('packages', 'events', 'history'):
                value[2][key].reverse()
            second = self.project(value)
            with self.subTest(revisions=revisions):
                self.assertFalse(first['operation_progress']['eligible'])
                self.assertEqual(first['operation_progress'], second['operation_progress'])
                self.assertEqual(first['current_note'], second['current_note'])

    def test_current_author_and_acceptance_conflicts_and_stale_stay_unknown(self):
        for case in ('author-acceptance', 'formal-conflict', 'stale', 'author-unresolved'):
            value = self.inputs()
            work, current = value[1][0], value[2]['packages'][1]
            if case == 'stale': value[2]['status'] = 'stale'
            elif case == 'author-unresolved': work['progress'] = {'status': 'unknown'}
            else:
                current['acceptance'] = [{'coverage': current['delivery']['coverage'][0],
                                         'decision': 'conflicted' if case == 'formal-conflict' else 'changes-requested'}]
                if case == 'author-acceptance':
                    work['progress'] = {'status': 'recorded', 'observation': {'acceptance_state': 'accepted'}}
            with self.subTest(case=case):
                node = self.project(value)
                self.assertFalse(node['operation_progress']['eligible'])
                self.assertEqual(node['visual'], 'unknown')

    def test_current_formal_delivery_overrides_only_delivery_observation(self):
        for authored, completeness, expected in (('partial', 'complete', 'delivered'),
                                                  ('delivered', 'partial', 'partial')):
            value = self.inputs((2,))
            progress = {'status': 'recorded', 'source': {'path': 'docs/old-observation.md', 'sha': 'old'},
                        'observation': {'delivery_state': authored, 'acceptance_state': 'unknown'}}
            value[1][0]['progress'] = progress
            value[2]['fresh'] = True
            value[2]['packages'][0]['delivery']['completeness'] = completeness
            value[2]['packages'][0]['delivery']['remaining_scope'] = [] if completeness == 'complete' else ['pending']
            node = self.project(value)
            self.assertTrue(node['operation_progress']['eligible'])
            self.assertEqual(node['operation_progress']['delivery'], expected)
            self.assertEqual(node['operation_progress']['acceptance'], 'unknown')
            entry = node['operation_records'][0]
            self.assertIn('author-delivery-observation-differs', entry['conflicts'])
            self.assertEqual(entry['blocking_conflicts'], [])
            self.assertEqual(entry['source_differences'][0]['author_progress'], progress)
            self.assertEqual(entry['source_differences'][0]['formal_delivery'], value[2]['packages'][0]['delivery'])
            self.assertIn('作者交付观察差异', node['current_note'])
            self.assertEqual(node['authored_display']['status'], '作者状态')

    def test_delivery_difference_does_not_bypass_other_rejection_gates(self):
        for case in ('stale', 'not-fresh', 'proof', 'ambiguous', 'author-unresolved', 'acceptance'):
            value = self.inputs((2, 2) if case == 'ambiguous' else (2,))
            value[1][0]['progress'] = {'status': 'recorded', 'observation': {'delivery_state': 'delivered'}}
            if case == 'stale': value[2]['status'] = 'stale'
            elif case == 'not-fresh': value[2]['fresh'] = False
            elif case == 'proof': value[1][0]['plan_source']['sha'] = 'wrong'
            elif case == 'author-unresolved': value[1][0]['progress']['status'] = 'unknown'
            elif case == 'acceptance':
                value[1][0]['progress']['observation']['acceptance_state'] = 'accepted'
                current = value[2]['packages'][0]
                current['acceptance'] = [{'coverage': current['delivery']['coverage'][0], 'decision': 'changes-requested'}]
            with self.subTest(case=case):
                node = self.project(value)
                self.assertFalse(node['operation_progress']['eligible'])
                self.assertTrue(node['operation_records'][0]['source_differences'])

    def test_absent_formal_source_keeps_authored_fallback(self):
        value = self.inputs(())
        value[2]['status'] = 'unavailable'
        from project_orrery_observatory.task_operation_projection import attach_operation_records
        attach_operation_records(*value)
        node = value[0][value[1][0]['id']]
        self.assertEqual(node['status'], '作者状态')
        self.assertNotIn('operation_progress', node)


class CachedPlanProofRulesTests(unittest.TestCase):
    """Cache/proof joins only; source/issuance seams are not native evidence."""
    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('pure proof test process')))
        self.enterContext(patch('socket.socket', side_effect=AssertionError('pure proof test network')))
        self.source = {'status': 'available', 'sha': 'a' * 40, 'sha256': 'content',
                       'path': 'docs/plan.md', 'anchor': 'package-a'}
        self.record = {'authority_sha': 'a' * 40, 'binding_ref': 'binding:one'}
        self.proof = {'evidence_kind': 'bound-plan-content-consistency', 'status': 'ready',
            'authority_sha': 'b' * 40, 'graph_authority_sha': 'a' * 40,
            'bindings': {'binding:one': {'status': 'matched', 'authority_sha': 'a' * 40,
                'current_sha': 'b' * 40, 'sha256': 'content', 'plan_path': 'docs/plan.md',
                'anchor': 'package-a', 'bound_blob': 'blob', 'current_blob': 'blob'}}}

    def matches(self, proof):
        from project_orrery_observatory.task_operation_projection import _plan_version_matches
        return _plan_version_matches(self.source, self.record, {'bound_plan_proofs': proof})

    def test_current_proof_allows_unchanged_cached_plan_without_retagging_current_sha(self):
        self.source['sha'] = self.proof['graph_authority_sha'] = 'c' * 40
        self.assertTrue(self.matches(self.proof))
        self.assertEqual(self.proof['authority_sha'], 'b' * 40)

    def test_old_exact_sha_cannot_override_unknown_or_changed_current_proof(self):
        self.assertEqual(self.source['sha'], self.record['authority_sha'])
        for key, value in [('status', 'unknown'), ('graph_authority_sha', 'other')]:
            with self.subTest(field=key):
                self.assertFalse(self.matches({**self.proof, key: value}))
        for key in ('status', 'authority_sha', 'current_sha', 'sha256', 'plan_path', 'anchor', 'bound_blob', 'current_blob'):
            changed = copy.deepcopy(self.proof)
            changed['bindings']['binding:one'][key] = 'changed'
            with self.subTest(binding_field=key):
                self.assertFalse(self.matches(changed))

    def test_background_accepts_current_proof_for_older_cache_generation(self):
        from project_orrery_observatory.task_operation_projection import TaskOperationReader
        reader = TaskOperationReader(ROOT, ROOT, 'unit-read-locator')
        reader._view = reader._empty('ready')
        reader._next_read = float('inf')
        target = (1, 'cached-fingerprint', 'a' * 40)
        raw = {k: copy.deepcopy(v) for k, v in self.proof.items() if k != 'graph_authority_sha'}
        with patch('project_orrery_core.local_operation_adapter.resume_local_context', return_value=object()), \
             patch('project_orrery_core.operation_consumer_sources.prepare_binding_plans', return_value=object()), \
             patch('project_orrery_core.operation_consumer_sources.query_binding_plans', return_value=raw):
            reader.prepare_plan_proofs(target)
        reader._next_read = float('inf')
        proof = reader.snapshot(target)['bound_plan_proofs']
        self.assertEqual(proof['authority_sha'], 'b' * 40)
        self.assertEqual(proof['graph_authority_sha'], target[2])
        self.assertEqual(raw['authority_sha'], 'b' * 40)
        self.assertNotIn('graph_authority_sha', raw)

    def test_cache_target_requires_proof_even_when_cold_preparation_fails(self):
        from project_orrery_observatory.task_operation_projection import TaskOperationReader
        reader = TaskOperationReader(ROOT, ROOT, 'unit-read-locator')
        reader._view = reader._empty('ready')
        reader._next_read = float('inf')
        target = (1, 'cached-fingerprint', 'a' * 40)
        value = reader.snapshot(target)
        self.assertIn('bound_plan_proofs', value)
        self.assertFalse(self.matches(value['bound_plan_proofs']))

    def test_concurrent_graph_generation_change_keeps_unknown_not_legacy_fallback(self):
        from project_orrery_observatory import workstream_graph_cache as cache
        from project_orrery_observatory.task_operation_projection import TaskOperationReader
        with patch.object(cache, '_ensure_private_root', return_value=ROOT / 'fake/common/orrery/cache/graph'):
            delivery = cache.WorkstreamGraphDelivery(ROOT)
        operation_view = {**TaskOperationReader._empty('ready'), 'bound_plan_proofs': self.proof,
                          'consumer_domain': TaskOperationReader._unknown_consumers('test')}
        with patch.object(delivery, '_plan_proof_target', side_effect=[(1, 'old', 'a' * 40), (2, 'new', 'b' * 40)]), \
             patch.object(delivery._operation_reader, 'snapshot', return_value=operation_view):
            delivery.snapshot()
        self.assertEqual(operation_view['bound_plan_proofs']['status'], 'unknown')
        self.assertFalse(self.matches(operation_view['bound_plan_proofs']))


class SubscriptionProjectionRulesTests(unittest.TestCase):
    def test_changed_selection_cannot_appear_fresh_before_background_consumes_it(self):
        from project_orrery_observatory.task_operation_projection import TaskOperationReader
        with patch('subprocess.Popen', side_effect=AssertionError('request process')), \
             patch('project_orrery_core.read_subscription.SubscriptionReader') as factory:
            subscription = factory.return_value
            reader = TaskOperationReader(ROOT, ROOT)
            reader._view = {**reader._empty('ready'), 'fresh': True, 'packages': [{'binding_ref': 'old'}]}
            subscription.check_current.return_value = False  # Signed revision changed externally.
            value = reader.snapshot()
            self.assertEqual(value['packages'], [{'binding_ref': 'old'}])
            self.assertEqual(value['status'], 'stale')
            self.assertFalse(value['fresh'])
            subscription.query.assert_not_called()
            subscription.query.return_value = {'status': 'ready', 'fresh': True,
                'snapshot': {**reader._empty('ready'), 'packages': [{'binding_ref': 'new'}], 'cursor': {'revision': 2}}}
            subscription.check_current.return_value = True
            with patch('project_orrery_core.operation_context.require_context',
                       return_value={'host': SimpleNamespace(root=reader.root, common=reader.common)}):
                reader.refresh_subscription()
            value = reader.snapshot()
            self.assertTrue(value['fresh'])
            self.assertEqual(value['packages'], [{'binding_ref': 'new'}])
            subscription.query.assert_called_once()

    def test_http_snapshot_does_not_renew_and_invalidates_immediately(self):
        from project_orrery_observatory.task_operation_projection import TaskOperationReader
        with patch('subprocess.Popen', side_effect=AssertionError('request process')), \
             patch('project_orrery_core.read_subscription.SubscriptionReader') as factory:
            subscription = factory.return_value
            subscription.check_current.return_value = True
            reader = TaskOperationReader(Path('C:/fixture'), Path('C:/fixture/.git'))
            # Pure projection input, not native-ready evidence.
            reader._view = {**reader._empty('ready'), 'fresh': True}
            self.assertEqual(reader.snapshot()['status'], 'ready')
            subscription.query.assert_not_called()
            subscription.check_current.return_value = False
            self.assertEqual(reader.snapshot()['status'], 'stale')
            self.assertFalse(reader.snapshot()['fresh'])
            subscription.query.assert_not_called()

    def test_explicit_locator_never_becomes_subscription(self):
        from project_orrery_observatory.task_operation_projection import TaskOperationReader
        with patch('project_orrery_core.read_subscription.SubscriptionReader') as factory:
            reader = TaskOperationReader(Path('C:/fixture'), Path('C:/fixture/.git'), 'one-shot')
            reader.refresh_subscription()
            factory.assert_not_called()
            self.assertIsNone(reader._subscription)


class CachedPlanProofNativeTests(unittest.TestCase):
    def test_real_cached_plan_reuse_after_unrelated_commit_but_not_plan_change(self):
        from project_orrery_core import read_subscription as subscription
        from project_orrery_core.planning_context import read_planning_inputs
        from project_orrery_observatory.task_operation_projection import TaskOperationReader
        from project_orrery_observatory.workstream_experience import build_experience_model
        started = time.monotonic()
        with isolated_io() as audit, ExitStack() as stack:
            run = PipelineRun(card_sources=True)
            stack.callback(run.close)
            run.bind()
            run.call('delivery', run.delivery())
            run.project.git('update-ref', 'refs/heads/main', run.plan_source_sha)
            self.assertEqual(subscription.enable_subscription(run.project.root, context_ref=run.ref,
                actor_ref='agent-one', host_ref='host-one', selection=[run.binding_ref], include_future=True)['status'], 'enabled')
            # Retain the genuine committed planning input verbatim. This tests
            # a cache/reader join, not a fabricated provider-ready response or
            # the cache daemon's independent invalidation/rebuild policy.
            cached = read_planning_inputs(run.project.root, inputs=[run.registry_path])
            self.assertEqual(cached['status'], 'ready')
            self.assertEqual(cached['authority_sha'], run.plan_source_sha)
            frozen = json.dumps(cached, sort_keys=True)
            target = (1, hashlib.sha256(frozen.encode()).hexdigest(), cached['authority_sha'])
            reader = TaskOperationReader(run.project.root, run.host.common)

            def card(snapshot):
                with patch('subprocess.Popen', side_effect=AssertionError('cache projection launched a process')):
                    model = build_experience_model({'nodes': [], 'edges': [],
                        'planning_context': {'planning': cached}, 'task_operations': snapshot})
                self.assertEqual(json.dumps(cached, sort_keys=True), frozen)
                return next(node for node in model['nodes'] if node['id'] == 'planned:plan-one:package-a')

            def prepare():
                # Scheduling seams only: no lease/source/authority/receipt fact
                # is patched. Avoid waiting thirty seconds for a known retry.
                reader._next_read = 0
                reader.refresh_subscription()
                reader._proof_retry_at = 0
                reader.prepare_plan_proofs(target)
                with patch('subprocess.Popen', side_effect=AssertionError('snapshot launched a process')):
                    return reader.snapshot(target)

            before = prepare()
            self.assertEqual(before['bound_plan_proofs']['authority_sha'], target[2])
            self.assertTrue(card(before)['operation_progress']['eligible'])
            self.assertEqual(card(before)['operation_progress']['delivery'], 'delivered')

            run.project.write('docs/state/irrelevant-proof-test.md', '# Unrelated temporary State change\n')
            run.project.commit('Unrelated temporary non-planning change')
            unrelated = run.project.git('rev-parse', 'HEAD').strip()
            run.project.git('update-ref', 'refs/heads/main', unrelated)
            self.assertNotEqual(unrelated, target[2])
            after = prepare()
            proof = after['bound_plan_proofs']
            self.assertEqual(proof['authority_sha'], unrelated)
            self.assertEqual(proof['graph_authority_sha'], target[2])
            self.assertEqual(proof['bindings'][run.binding_ref]['status'], 'matched')
            self.assertTrue(card(after)['operation_progress']['eligible'])
            self.assertEqual(card(after)['operation_progress']['delivery'], 'delivered')
            self.assertEqual(after['consumer_domain']['completeness'], 'unknown')

            path = run.project.root / run.project.plan_path
            path.write_text(path.read_text(encoding='utf-8') + '\nA genuinely changed temporary Plan.\n',
                            encoding='utf-8', newline='\n')
            run.project.commit('Actual temporary Plan content change')
            changed = run.project.git('rev-parse', 'HEAD').strip()
            run.project.git('update-ref', 'refs/heads/main', changed)
            rejected = prepare()
            proof = rejected['bound_plan_proofs']
            self.assertEqual(proof['authority_sha'], changed)
            self.assertEqual(proof['graph_authority_sha'], run.plan_source_sha)
            self.assertEqual(proof['bindings'][run.binding_ref]['status'], 'unknown')
            # Cached Plan SHA equals the original binding SHA: the old exact
            # shortcut must not trump the real current content mismatch.
            self.assertEqual(run.binding['authority_sha'], target[2])
            self.assertFalse(card(rejected)['operation_progress']['eligible'])
            self.assertEqual(rejected['cursor'], after['cursor'])
            self.assertFalse(rejected['execution_capability'])
            self.assertEqual(audit['violations'], [])
            print(json.dumps({'cached_plan_proof_git_children': audit['children'],
                'elapsed_seconds': round(time.monotonic() - started, 3), 'snapshot_children': 0,
                'unchanged_plan_eligible': True, 'changed_plan_eligible': False}), flush=True)


class SubscriptionBusyHTTPTests(unittest.TestCase):
    """Actual HTTP transport with pure currentness inputs, not native issuance."""

    def test_busy_background_gate_does_not_hide_current_publication_over_http(self):
        from unittest.mock import Mock
        from project_orrery_observatory import workstream_graph_cache as cache
        with isolated_io() as audit, ExitStack() as stack:
            stack.enter_context(patch.object(service, 'legacy_serve', SimpleNamespace(
                inject_qa=lambda page: page, _stop_managed_broker=lambda: None)))
            stack.enter_context(patch.object(service, 'TeamUIState', TeamUIState))
            stack.enter_context(patch.object(cache, '_ensure_private_root', return_value=ROOT / 'unused-cache'))
            stack.enter_context(patch.object(service, '_git_common_private_path', return_value=None))
            state = service.UnifiedState(identity=SimpleNamespace(cleanup=lambda: None),
                logger=logging.getLogger('orrery-busy-http'), page='<title>Isolated transport</title>')
            delivery = WorkstreamGraphDelivery(ROOT)
            stack.callback(delivery.close)
            state.graph_delivery = delivery
            delivery._state, delivery._projection = 'ready', {}
            reader = delivery._operation_reader
            reader._subscription = Mock()
            reader._subscription.check_current.return_value = True
            reader._view = {**reader._empty('ready'), 'fresh': True, 'cursor': {'revision': 10}}
            reader._read_gate.acquire()
            stack.callback(reader._read_gate.release)
            server = service.UnifiedServer(('127.0.0.1', 0), state)
            port = server.server_address[1]
            audit['ports'].add(port)
            listener = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05})
            listener.start()
            def close_server():
                server.shutdown()
                listener.join(3)
                server.server_close()
                self.assertFalse(listener.is_alive())
            stack.callback(close_server)
            def get():
                connection = http.client.HTTPConnection('127.0.0.1', port, timeout=3)
                try:
                    connection.request('GET', '/api/v1/workstreams/graph')
                    response = connection.getresponse()
                    self.assertEqual(response.status, 200)
                    return json.loads(response.read())['projection']['task_operations']
                finally:
                    connection.close()
            value = get()
            self.assertEqual(value['status'], 'ready')
            self.assertEqual(value['cursor'], {'revision': 10})
            reader._subscription.check_current.return_value = False
            value = get()
            self.assertEqual(value['status'], 'stale')
            self.assertFalse(value['fresh'])
            self.assertEqual(reader._subscription.check_current.call_count, 2)
            self.assertEqual(audit['children'], 0)
            self.assertEqual(audit['request_children'], 0)


class SubscriptionHTTPTests(unittest.TestCase):
    def test_existing_background_subscription_increment_expiry_disable(self):
        self.subscription_chain(collection=False)

    def test_active_collection_background_increment_and_disable(self):
        self.subscription_chain(collection=True)

    def test_active_collection_technical_close_and_consumer_fold(self):
        self.subscription_chain(collection=True, technical=True)

    def subscription_chain(self, *, collection, technical=False):
        from project_orrery_core import read_subscription as subscription
        import datetime as dt
        started = time.monotonic()
        with isolated_io() as audit, ExitStack() as stack:
            run = PipelineRun(card_sources=True, consumer_domain=collection, technical_responsibility=technical)
            stack.callback(run.close)
            run.bind()
            if technical:
                run.call('delivery', run.delivery())
                run.technical_close()
            enabled = subscription.enable_subscription(run.project.root, context_ref=run.ref,
                actor_ref='agent-one', host_ref='host-one', selection=[run.binding_ref], include_future=True)
            self.assertEqual(enabled['status'], 'enabled', enabled)
            if collection:
                from project_orrery_core.read_source_collection import configure_read_collection
                selected = subscription.inspect_subscription(run.project.root)
                member = {'slot_id': 'legacy-default', 'subscription_revision': selected['revision'],
                          'subscription_sha256': selected['sha256'], 'binding_refs': [run.binding_ref]}
                configured = configure_read_collection(run.project.root, 'active', [member], 0, None, 'graph-native')
                self.assertEqual(configured['status'], 'configured', configured)
            clock = [dt.datetime.now(dt.timezone.utc)]
            stack.enter_context(patch.object(subscription, '_now', side_effect=lambda: clock[0]))
            stack.enter_context(patch.dict(os.environ, {'ORRERY_PLANNING_INPUTS': run.registry_path,
                'ORRERY_PLANNING_AUTHORITY_SHA': '' if collection else run.plan_source_sha}))
            stack.enter_context(patch.object(service, 'ROOT', run.project.root))
            stack.enter_context(patch.object(service, 'legacy_serve', SimpleNamespace(
                inject_qa=lambda page: page, _stop_managed_broker=lambda: None)))
            stack.enter_context(patch.object(service, 'TeamUIState', TeamUIState))
            state = service.UnifiedState(identity=SimpleNamespace(cleanup=lambda: None),
                logger=logging.getLogger('orrery-sub-http'), page='<title>Temporary subscription</title>')
            server = service.UnifiedServer(('127.0.0.1', 0), state)
            port = server.server_address[1]
            audit['ports'].add(port)
            listener = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05})
            listener.start()
            def close_server():
                server.shutdown()
                listener.join(timeout=5)
                server.server_close()
                audit['ports'].discard(port)
                self.assertFalse(listener.is_alive())
            stack.callback(close_server)
            delivery = WorkstreamGraphDelivery(run.project.root,
                consumer_domain_path=run.domain_path if technical else None)  # No one-shot locator.
            stack.callback(lambda: self.assertTrue(delivery.close(timeout=30)))
            state.graph_delivery = delivery
            delivery.start(provider=lambda: core_relation_provider(run.project.root), projector=project_core_relation_graph)
            if delivery._worker is not None:
                delivery._worker.join(timeout=60)
                self.assertFalse(delivery._worker.is_alive())
            def get_graph():
                connection = http.client.HTTPConnection('127.0.0.1', port, timeout=15)
                try:
                    connection.request('GET', '/api/v1/workstreams/graph')
                    response = connection.getresponse()
                    raw = response.read(16 * 1024 * 1024 + 1)
                    self.assertEqual(response.status, 200)
                    self.assertLessEqual(len(raw), 16 * 1024 * 1024)
                    self.assertNotIn(run.ref, raw.decode())
                    value = json.loads(raw)
                    self.assertFalse(value['execution_capability'])
                    return value
                finally:
                    connection.close()
            def await_revision(revision):
                deadline = time.monotonic() + 20
                while True:
                    value = get_graph()
                    operations = (value.get('projection') or {}).get('task_operations') or {}
                    if operations.get('status') == 'ready' and (operations.get('cursor') or {}).get('revision') == revision:
                        return value
                    self.assertLess(time.monotonic(), deadline, {
                        'status': value.get('operation_reader_status'), 'reason': operations.get('reason'),
                        'sources': [{k: s.get(k) for k in ('slot_id', 'status', 'fresh', 'reasons')}
                                    for s in operations.get('sources', [])],
                        'plan_proofs': (delivery._operation_reader._collection_bundle or {}).get('plan_proofs')
                            if collection else None})
                    time.sleep(.5)
            initial = await_revision(4 if technical else 1)
            if technical:
                updated = initial
            else:
                run.call('delivery', run.delivery())
                # Expire the existing short lease; the background, not this GET,
                # must renew and consume the new signed operation receipt.
                clock[0] += dt.timedelta(seconds=subscription.LEASE_SECONDS + 1)
                updated = await_revision(2)
            operations = updated['projection']['task_operations']
            source_operations = operations['sources'][0]['snapshot'] if collection else operations
            self.assertEqual([e['kind'] for e in source_operations['events']],
                ['bind', 'delivery', 'technical-acceptance', 'close'] if technical else ['bind', 'delivery'])
            self.assertEqual(source_operations['packages'][0]['delivery']['completeness'], 'complete')
            self.assertEqual(operations['consumer_domain']['completeness'], 'complete' if technical else 'unknown')
            if collection:
                self.assertEqual(operations['kind'], 'operation-read-collection')
                self.assertTrue(operations['sources'][0]['fresh'])
                self.assertEqual(operations['sources'][0]['cursor'], source_operations['cursor'])
                from project_orrery_observatory.workstream_experience import build_experience_model
                model = build_experience_model(updated['projection'])
                card = next(n for n in model['nodes'] if n['id'] == 'planned:plan-one:package-a')
                self.assertTrue(card['operation_progress']['eligible'], {
                    'plan_source': card.get('source'), 'proof': source_operations.get('bound_plan_proofs'),
                    'role': card['operation_records'][0]['binding_role']})
                self.assertEqual(card['operation_records'][0]['read_source']['slot_id'], 'legacy-default')
                if not technical:
                    self.assertFalse(card['operation_visibility']['can_collapse'])
            if technical:
                closed = updated
                closed_model = build_experience_model(closed['projection'])
                card = next(n for n in closed_model['nodes'] if n['id'] == 'planned:plan-one:package-a')
                record = card['operation_records'][0]['record']
                self.assertTrue(record['closed'])
                self.assertEqual(record['closure_current']['status'], 'valid')
                self.assertTrue(all(row['decision'] == 'unverified' for row in record['acceptance']))
                self.assertEqual(card['operation_progress']['acceptance'], 'accepted')
                self.assertTrue(card['operation_visibility']['can_collapse'], card['operation_visibility'])
                self.assertIn('"responsibility": "technical"', closed['browser_delivery']['panel_html'])
                self.assertEqual(card['acceptance_display']['rows'][0]['user']['status'], 'unverified')
            if not technical:
                self.assertNotEqual(initial['source_fingerprint'], updated['source_fingerprint'])
            self.assertEqual(subscription.disable_subscription(run.project.root, expected_revision=1)['status'], 'disabled')
            denied = get_graph()
            self.assertEqual(denied['operation_reader_status'], 'unavailable' if collection else 'stale')
            self.assertFalse(denied['projection']['task_operations']['fresh'])
            self.assertEqual(audit['request_children'], 0)
            self.assertEqual(audit['violations'], [])
            print(json.dumps({'subscription_http_git_children': audit['children'], 'request_children': 0,
                'elapsed_seconds': round(time.monotonic() - started, 3), 'cursor': 4 if technical else 2,
                'explicit_collection': collection}), flush=True)


class GraphOperationHTTPTests(unittest.TestCase):
    def test_real_http_increment_and_rejected_locators(self):
        # Two scenarios share one real Local fixture and one listener; 500 total
        # children is stricter than the approved 500-per-scenario ceiling.
        with isolated_io() as audit, ExitStack() as stack:
            run = PipelineRun(card_sources=True)
            stack.callback(run.close)
            bound = run.bind()
            stack.enter_context(patch.dict(os.environ, {
                'ORRERY_PLANNING_INPUTS': run.registry_path,
                'ORRERY_PLANNING_AUTHORITY_SHA': run.plan_source_sha,
            }))
            stack.enter_context(patch.object(service, 'ROOT', run.project.root))
            # Deliberately exclude the unrelated legacy AI shell: importing it
            # bootstraps a configured broker. This adapter only injects fixture
            # HTML; the HTTP handler/state, Graph provider/reader and receipts
            # below remain real. No claim about normal launch or shell rendering.
            stack.enter_context(patch.object(service, 'legacy_serve', SimpleNamespace(
                inject_qa=lambda page: page, _stop_managed_broker=lambda: None)))
            stack.enter_context(patch.object(service, 'TeamUIState', TeamUIState))
            identity = SimpleNamespace(cleanup=lambda: None)
            state = service.UnifiedState(identity=identity, logger=logging.getLogger('orrery-http-fixture'),
                page='<!doctype html><title>Isolated HTTP fixture</title>', operation_context_ref=run.ref)
            server = service.UnifiedServer(('127.0.0.1', 0), state)
            port = server.server_address[1]
            self.assertNotIn(port, (8765, 43871, 43872))
            audit['ports'].add(port)
            listener = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05},
                                        name='orrery-isolated-http')
            listener.start()

            def close_server():
                server.shutdown()
                listener.join(timeout=5)
                try:
                    self.assertFalse(listener.is_alive())
                finally:
                    server.server_close()
                    audit['ports'].discard(port)
                self.assertEqual(server.fileno(), -1)
            stack.callback(close_server)

            def delivery_for(locator):
                delivery = WorkstreamGraphDelivery(run.project.root, operation_context_ref=locator)
                def close_delivery():
                    self.assertTrue(delivery.close(timeout=30), 'owned Graph workers did not terminate')
                stack.callback(close_delivery)
                state.graph_delivery = delivery
                delivery.start(provider=lambda: core_relation_provider(run.project.root),
                               projector=project_core_relation_graph)
                if delivery._worker is not None:
                    delivery._worker.join(timeout=120)
                    self.assertFalse(delivery._worker.is_alive(), 'bounded Graph preparation timed out')
                return delivery

            requests = []
            def get_graph(query=''):
                connection = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
                try:
                    connection.request('GET', '/api/v1/workstreams/graph' + query)
                    response = connection.getresponse()
                    raw = response.read(16 * 1024 * 1024 + 1)
                    self.assertEqual(response.status, 200)
                    self.assertLessEqual(len(raw), 16 * 1024 * 1024)
                    self.assertIn('application/json', response.getheader('Content-Type'))
                    self.assertEqual(response.getheader('Cache-Control'), 'no-store')
                    value = json.loads(raw)
                    self.assertEqual(value['contract_type'], 'workstream-graph-delivery-v1')
                    self.assertTrue(value['read_only'])
                    self.assertFalse(value['execution_capability'])
                    for locator in (run.ref, run.prepared['descriptor']['context_id']):
                        self.assertNotIn(locator, raw.decode('utf-8'))
                    requests.append({'status': response.status, 'bytes': len(raw),
                                     'sha256': hashlib.sha256(raw).hexdigest(),
                                     'reader_status': value['operation_reader_status']})
                    return value
                finally:
                    connection.close()

            with self.subTest(scenario='actual-delivery-increment'):
                delivery = delivery_for(run.ref)
                initial = get_graph()
                self.assertEqual(initial['operation_reader_status'], 'ready')
                initial_operations = initial['projection']['task_operations']
                self.assertEqual(initial_operations['cursor']['revision'], bound['event']['revision'])
                self.assertEqual([event['kind'] for event in initial_operations['events']], ['bind'])
                delivered = run.call('delivery', run.delivery())
                # Let the real five-second reader budget elapse; do not mutate
                # its cursor, timing, proof, provider or ready state.
                deadline = time.monotonic() + 15
                while True:
                    updated = get_graph()
                    operations = updated['projection']['task_operations']
                    if operations['cursor']['revision'] == delivered['event']['revision']:
                        break
                    self.assertLess(time.monotonic(), deadline, 'HTTP delivery increment never appeared')
                    time.sleep(.5)
                self.assertEqual([event['kind'] for event in operations['events']], ['bind', 'delivery'])
                self.assertEqual(operations['events'][-1]['operation_id'], delivered['event']['operation_id'])
                self.assertEqual(operations['packages'][0]['binding_ref'], run.binding_ref)
                self.assertEqual(operations['packages'][0]['delivery']['completeness'], 'complete')
                self.assertEqual(operations['pending_operations'], [])
                self.assertNotEqual(initial['source_fingerprint'], updated['source_fingerprint'])
                self.assertNotEqual(initial['browser_delivery']['projection_hash'],
                                    updated['browser_delivery']['projection_hash'])
                self.assertIn('记录：已交付', updated['browser_delivery']['panel_html'])
                self.assertEqual(updated['provider_runs_since_start'], initial['provider_runs_since_start'])
                self.assertEqual(updated['generation'], initial['generation'])
                cached = json.loads((delivery.cache_root / 'current.json').read_text(encoding='utf-8'))
                self.assertNotIn('task_operations', cached['projection'])
                self.assertTrue(delivery.close(timeout=30))

            with self.subTest(scenario='invalid-and-write-locators'):
                for label, locator in (('missing', 'nonexistent-http-read-context'),
                                       ('write', run.prepared['descriptor']['context_id'])):
                    with self.subTest(locator=label):
                        denied_delivery = delivery_for(locator)
                        # A URL cannot replace the service owner's refused source
                        # with the valid read locator, nor select another root.
                        denied = get_graph('?operation_context_ref=' + run.ref + '&project=outside')
                        self.assertEqual(denied['operation_reader_status'], 'unavailable')
                        operations = denied['projection']['task_operations']
                        self.assertEqual(operations['packages'], [])
                        self.assertEqual(operations['events'], [])
                        self.assertIsNone(operations['cursor'])
                        self.assertFalse(operations['execution_capability'])
                        self.assertTrue(denied_delivery.close(timeout=30))

            self.assertEqual(audit['request_children'], 0)
            self.assertEqual(audit['violations'], [])
            self.assertLessEqual(audit['children'], 500)
            print(json.dumps({'http_evidence': requests, 'git_children': audit['children'],
                              'http_request_children': audit['request_children'],
                              'scenarios': 2, 'external_connections': 0}, sort_keys=True), flush=True)


class VisibleSessionMappingTests(unittest.TestCase):
    """Pure mapping/local fixture reads only; not the HTTP suite above."""

    def setUp(self):
        self.addCleanup(patch.stopall)
        patch('subprocess.Popen', side_effect=AssertionError('No child processes')).start()
        patch('subprocess.run', side_effect=AssertionError('No Git or commands')).start()
        patch('socket.socket.connect', side_effect=AssertionError('No network')).start()

    def fixture(self, root, name='one', identity='W8.4-old', session_id='real-session-one'):
        admin = root / 'worktrees' / name
        path = admin / 'orrery' / 'worktree.json'
        path.parent.mkdir(parents=True)
        normalized = os.path.normcase(os.path.realpath(os.path.abspath(admin)))
        session = {'contract_type': 'workstream-session', 'workstream_id': identity,
                   'worktree_id': 'local-' + hashlib.sha256(normalized.encode()).hexdigest()[:24],
                   'head': 'a' * 40, 'branch': 'refs/heads/member', 'lifecycle_phase': 'implementing',
                   'platform_session': {'adapter': 'codex', 'session_id': session_id}}
        path.write_text(json.dumps(session), encoding='utf-8')
        return {'worktree': str(root / name), 'worktree_exists': True, 'HEAD': 'a' * 40,
                'branch': 'refs/heads/member', 'session_path': str(path)}, session

    def test_one_and_multiple_real_sessions_without_legacy_titles(self):
        from project_orrery_observatory.active_task_projection import graph_session_associations
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            record, _ = self.fixture(root)
            registry = {'common_dir': root, 'records': [record]}
            rows = graph_session_associations(registry)['W8.4-old']
            self.assertEqual(rows, [{'workstream_id': 'W8.4-old', 'status': 'available',
                                    'adapter': 'codex', 'session_id': 'real-session-one', 'navigation': 'unsupported'}])
            other, _ = self.fixture(root, 'two', session_id='real-session-two')
            registry['records'].append(other)
            self.assertEqual(len(graph_session_associations(registry)['W8.4-old']), 2)
            self.assertNotIn('title', rows[0])

    def test_missing_stale_wrong_identity_and_malformed_binding(self):
        from project_orrery_observatory.active_task_projection import graph_session_associations
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            record, original = self.fixture(root)
            registry = {'common_dir': root, 'records': [record]}
            for change, expected in [({'platform_session': None}, 'missing'),
                                     ({'head': 'b' * 40}, 'stale'),
                                     ({'branch': 'refs/heads/other'}, 'stale'),
                                     ({'lifecycle_phase': 'closed'}, 'stale'),
                                     ({'worktree_id': 'wrong'}, 'wrong-identity'),
                                     ({'platform_session': {'adapter': 'codex', 'session_id': 'real', 'title': 'W8.4'}}, 'ambiguous')]:
                with self.subTest(change=change):
                    Path(record['session_path']).write_text(json.dumps({**original, **change}), encoding='utf-8')
                    self.assertEqual(graph_session_associations(registry)['W8.4-old'][0]['status'], expected)
            registry['records'] = [{**record, 'session_path': str(root.parent / 'outside.json')}]
            self.assertEqual(graph_session_associations(registry), {})

    def test_shared_session_across_identities_is_ambiguous(self):
        from project_orrery_observatory.active_task_projection import graph_session_associations
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            first, _ = self.fixture(root)
            second, _ = self.fixture(root, 'two', identity='different-workstream')
            mapped = graph_session_associations({'common_dir': root, 'records': [first, second]})
            self.assertTrue(all(row['status'] == 'ambiguous' for rows in mapped.values() for row in rows))

    def test_background_reuses_bounded_registry_without_extra_git(self):
        from project_orrery_observatory import workstream_graph_cache as cache
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            text = 'worktree ' + str(root) + '\0HEAD ' + 'a' * 40 + '\0branch refs/heads/member\0\0'
            with patch.object(cache, '_git', return_value=text) as read:
                value = cache._live_worktree_identity(root, root / '.git')
            read.assert_called_once_with(root, 'worktree', 'list', '--porcelain', '-z')
            self.assertEqual(value['count'], 1)
            self.assertEqual(value['session_associations'], {})

    def test_lines_use_author_fields_without_new_nodes_or_edges(self):
        from tests.test_workstream_experience import registry_source
        from project_orrery_observatory.workstream_experience import build_experience_model
        source = registry_source()
        source['planning_context']['planning']['plans'][0]['source'] = {
            'path': 'docs/implementation/plans/2026-09-08-global-execution-registry.md', 'sha': 'a' * 40}
        original = copy.deepcopy(source)
        model = build_experience_model(source)
        self.assertEqual(source, original)
        line = next(line for line in model['work_lines'] if line['label'] == '自动记录与Graph进度')
        plan = source['planning_context']['planning']['plans'][0]
        expected = [p['package_id'] for p in plan['packages'] if p.get('line') == line['label']]
        self.assertEqual(line['package_ids'], expected)
        self.assertTrue(set(line['ids']) <= {n['id'] for n in model['nodes']})
        for package in source['planning_context']['planning']['plans'][0]['packages']:
            package.pop('line', None)
        no_lines = build_experience_model(source)
        self.assertEqual(no_lines['work_lines'], [])
        self.assertEqual({n['id'] for n in model['nodes']}, {n['id'] for n in no_lines['nodes']})
        self.assertEqual(model['edges'], no_lines['edges'])
        for package in source['planning_context']['planning']['plans'][0]['packages'][:2]:
            package['line'] = '另一个真实工作线名称'
        renamed = build_experience_model(source)
        self.assertEqual([line['label'] for line in renamed['work_lines']], ['另一个真实工作线名称'])


class RuntimeDeliverySummaryTests(unittest.TestCase):
    """New runtime/partial regressions only; no HTTP or previous-suite rerun."""

    def setUp(self):
        self.addCleanup(patch.stopall)
        patch('subprocess.Popen', side_effect=AssertionError('No processes')).start()
        patch('subprocess.run', side_effect=AssertionError('No commands')).start()
        patch('socket.socket.connect', side_effect=AssertionError('No network')).start()

    def project(self, runtime='active', freshness='current', complete=False, shared=False):
        from project_orrery_observatory.task_operation_projection import attach_operation_records
        from project_orrery_observatory.workstream_experience import apply_runtime_display
        nodes, works, snapshot = CurrentBindingSelectionTests.inputs(self, (2,))
        work = works[0]
        work['plan_source']['scope_labels'] = {
            'delivered': {'label': '明确已交名称', 'sha': 'a' * 40, 'path': 'docs/plan.md'},
            'pending': {'label': '明确剩余名称', 'sha': 'a' * 40, 'path': 'docs/plan.md'}}
        node = nodes[work['id']]
        node.update(planned_work=True, execution_task_ids=['task-one'], work_items=[work['id']])
        nodes['task-one'] = {'id': 'task-one', 'current': True, 'historical': False,
                             'hosted_work_items': [work['id']] + (['another-package'] if shared else []),
                             'source': {'session_state': 'current', 'scope_status': 'current',
                                        'evidence_freshness': freshness, 'runtime_condition': runtime,
                                        'lifecycle_phase': 'implementing'}, 'status': 'original', 'visual': 'running'}
        if complete:
            snapshot['packages'][0]['delivery'].update(completeness='complete', remaining_scope=[])
        before = copy.deepcopy(snapshot)
        native = copy.deepcopy(nodes['task-one']['source'])
        attach_operation_records(nodes, works, snapshot)
        apply_runtime_display(nodes, works)
        self.assertEqual(snapshot, before)
        self.assertEqual(nodes['task-one']['source'], native)
        self.assertEqual(nodes[work['id']]['runtime_status'], 'unchanged')
        return nodes[work['id']]

    def test_implementation_and_partial_stay_blue(self):
        node = self.project()
        self.assertEqual(node['status'], '正在实现 · 部分交付')
        self.assertEqual(node['visual'], 'running')
        self.assertEqual(node['delivery_summary']['delivered'][0]['label'], '明确已交名称')
        self.assertEqual(node['delivery_summary']['remaining'][0]['label'], '明确剩余名称')

    def test_paused_partial_and_blocked_partial_are_distinct(self):
        for runtime, label, visual in [('paused', '已暂停', 'paused'),
                                       ('blocked-by-conflict', '受阻', 'waiting')]:
            with self.subTest(runtime=runtime):
                node = self.project(runtime)
                self.assertEqual(node['status'], label + ' · 部分交付')
                self.assertEqual(node['visual'], visual)

    def test_stale_idle_and_shared_actor_do_not_imply_active_package(self):
        for kwargs in ({'freshness': 'stale'}, {'runtime': 'idle'}, {'shared': True}):
            with self.subTest(kwargs=kwargs):
                node = self.project(**kwargs)
                self.assertNotEqual(node['visual'], 'running')
                self.assertNotIn('正在实现', node['status'])
                self.assertEqual(node['operation_progress']['delivery'], 'partial')

    def test_complete_delivery_does_not_replace_runtime(self):
        for runtime, visual in [('active', 'running'), ('paused', 'paused'), ('blocked-by-conflict', 'waiting')]:
            with self.subTest(runtime=runtime):
                node = self.project(runtime, complete=True)
                self.assertEqual(node['visual'], visual)
                self.assertEqual(node['operation_progress']['delivery'], 'delivered')
                self.assertIn('已交付', node['status'])

    def test_two_remaining_scopes_never_become_complete(self):
        from project_orrery_observatory.task_operation_projection import _recorded_progress, _delivery_summary
        record = {'delivery': {'completeness': 'complete', 'coverage': [{'scope_ref': 'one'}],
                               'remaining_scope': ['two', 'three']}, 'acceptance': []}
        self.assertEqual(_recorded_progress(record, [])['delivery'], 'partial')
        summary = _delivery_summary({}, record, True)
        self.assertEqual(len(summary['remaining']), 2)
        self.assertTrue(all(row['label'] is None for row in summary['remaining']))

    def test_downstream_delivery_does_not_complete_upstream(self):
        from project_orrery_observatory.task_operation_projection import attach_operation_records
        from project_orrery_observatory.workstream_experience import apply_runtime_display
        nodes, works, snapshot = CurrentBindingSelectionTests.inputs(self, (2,))
        nodes['downstream'] = {'id': 'downstream', 'current': False, 'historical': False,
                               'source': {}, 'status': '已交付', 'visual': 'accepted',
                               'axes': {'delivery': '已交付'}, 'depends_on': [works[0]['id']]}
        before = copy.deepcopy(snapshot)
        attach_operation_records(nodes, works, snapshot)
        apply_runtime_display(nodes, works)
        self.assertEqual(snapshot, before)
        self.assertEqual(nodes[works[0]['id']]['operation_progress']['delivery'], 'partial')
        self.assertEqual(len(nodes[works[0]['id']]['delivery_summary']['remaining']), 1)
        self.assertIn('已交付', nodes['downstream']['status'])

    def test_only_explicit_plan_names_are_used(self):
        from project_orrery_observatory.task_operation_projection import _explicit_scope_labels
        raw = 'scope-a（正常登记）及scope-b（长期读取）。\n已交：scope-c，对应' + 'a' * 40 + '的容量修复。'
        self.assertEqual(_explicit_scope_labels(raw), {'scope-a': '正常登记', 'scope-b': '长期读取', 'scope-c': '容量修复'})
        self.assertEqual(_explicit_scope_labels('scope-guess-normal-recording'), {})
        self.assertEqual(_explicit_scope_labels('scope-a（名称一）\nscope-a（名称二）'), {})

    def test_plan_name_preparation_is_exact_version_and_bounded_reader_only(self):
        from project_orrery_observatory.task_operation_projection import prepare_delivery_scope_labels
        plan = {'path': 'docs/implementation/plans/one.md', 'sha': 'a' * 40, 'sha256': 'hash',
                'markdown': '<a id="package-A"></a>\n### Package A\nPackage ID: A\nscope-a（已交名称） [范围](two.md)'}
        linked = {'path': 'docs/implementation/plans/two.md', 'sha256': 'second',
                  'markdown': '<a id="package-A"></a>\n### Package A\nPackage ID: A\nscope-b（未交名称）'}
        class Reader:
            def __init__(self, root):
                pass
            def document(self, sha, path):
                self_test.assertEqual(sha, 'a' * 40)
                return plan if path == plan['path'] else linked
        self_test = self
        source = {k: plan[k] for k in ('path', 'sha', 'sha256')}
        source.update(status='available', anchor='package-A', package_id='A')
        projection = {'planning_context': {'planning': {'plan_purposes': [source]}}}
        with patch('project_orrery_core.planning_context.PlanDocumentReader', Reader):
            prepare_delivery_scope_labels(ROOT, projection)
            self.assertEqual(set(source['scope_labels']), {'scope-a', 'scope-b'})
            source['sha256'] = 'wrong'
            prepare_delivery_scope_labels(ROOT, projection)
            self.assertNotIn('scope_labels', source)

    def test_prepare_preserves_local_conflicts_across_documents_in_both_orders(self):
        from project_orrery_observatory.task_operation_projection import prepare_delivery_scope_labels
        conflicting = 'scope-a（名称一）\nscope-a（名称二）'
        single = 'scope-a（名称三）'
        for first, second in ((conflicting, single), (single, conflicting)):
            with self.subTest(first=first):
                main = {'path': 'docs/implementation/plans/one.md', 'sha256': 'first-hash',
                        'markdown': '<a id="package-A"></a>\n### Package A\nPackage ID: A\n' + first +
                                    '\nscope-a [范围](two.md)\nscope-safe（无歧义范围）'}
                linked = {'path': 'docs/implementation/plans/two.md', 'sha256': 'second-hash',
                          'markdown': '<a id="package-A"></a>\n### Package A\nPackage ID: A\n' + second}
                documents = {main['path']: main, linked['path']: linked}
                source = {'path': main['path'], 'sha': 'a' * 40, 'sha256': main['sha256'],
                          'status': 'available', 'anchor': 'package-A', 'package_id': 'A'}
                projection = {'planning_context': {'planning': {'plan_purposes': [source]}}}
                reads = []
                class Reader:
                    def __init__(self, root):
                        pass
                    def document(self, sha, path):
                        reads.append((sha, path))
                        return documents[path]
                with patch('project_orrery_core.planning_context.PlanDocumentReader', Reader):
                    prepare_delivery_scope_labels(ROOT, projection)
                self.assertEqual(reads, [('a' * 40, main['path']), ('a' * 40, linked['path'])])
                self.assertNotIn('scope-a', source['scope_labels'])
                self.assertEqual(source['scope_labels']['scope-safe']['label'], '无歧义范围')

    def test_prepare_isolates_package_local_tokens_in_the_same_plan(self):
        from project_orrery_observatory.task_operation_projection import prepare_delivery_scope_labels
        a = '<a id="package-A"></a>\n### Package A\nPackage ID: A\nscope-shared（A-only）\n'
        for b_label in ('', 'scope-shared（B-only）\n'):
            b = '<a id="package-B"></a>\n### Package B\nPackage ID: B\n' + b_label
            for markdown in (a + b, b + a):
                with self.subTest(b_label=b_label, first=markdown[:20]):
                    doc = {'path': 'docs/implementation/plans/shared.md', 'sha256': 'hash',
                           'markdown': markdown + '\n## Unscoped\nscope-shared（global-only）'}
                    sources = [{'path': doc['path'], 'sha': 'a' * 40, 'sha256': 'hash', 'status': 'available',
                                'anchor': 'package-' + key, 'package_id': key} for key in ('A', 'B')]
                    class Reader:
                        def __init__(self, root):
                            pass
                        def document(self, sha, path):
                            return doc
                    with patch('project_orrery_core.planning_context.PlanDocumentReader', Reader):
                        prepare_delivery_scope_labels(ROOT, {'planning_context': {'planning': {'plan_purposes': sources}}})
                    self.assertEqual(sources[0]['scope_labels']['scope-shared']['label'], 'A-only')
                    if b_label:
                        self.assertEqual(sources[1]['scope_labels']['scope-shared']['label'], 'B-only')
                    else:
                        self.assertNotIn('scope-shared', sources[1]['scope_labels'])

    def test_linked_plan_requires_matching_package_ownership(self):
        from project_orrery_observatory.task_operation_projection import prepare_delivery_scope_labels
        root_body = '<a id="package-B"></a>\n### Package B\nPackage ID: B\nscope-shared [范围](two.md{anchor})\n'
        cases = [('', 'scope-shared（Unowned）', None),
                 ('', '<a id="package-A"></a>\n### Package A\nPackage ID: A\nscope-shared（A-only）', None),
                 ('#package-A', '<a id="package-B"></a>\n### Package B\nPackage ID: B\nscope-shared（Wrong-link）', None),
                 ('', '<a id="package-B"></a>\n### Package B\nPackage ID: B\nscope-shared（Ambiguous）\n<a id="package-B"></a>', None),
                 ('#package-B', '<a id="package-B"></a>\n### Package B\nPackage ID: B\nscope-shared（B-owned）', 'B-owned')]
        for anchor, linked_body, expected in cases:
            with self.subTest(anchor=anchor, expected=expected):
                source = {'path': 'docs/implementation/plans/one.md', 'sha': 'a' * 40, 'sha256': 'first',
                          'status': 'available', 'anchor': 'package-B', 'package_id': 'B'}
                class Reader:
                    def __init__(self, root):
                        pass
                    def document(self, sha, path):
                        return {'path': path, 'sha256': 'first' if path == source['path'] else 'second',
                                'markdown': root_body.format(anchor=anchor) if path == source['path'] else linked_body}
                with patch('project_orrery_core.planning_context.PlanDocumentReader', Reader):
                    prepare_delivery_scope_labels(ROOT, {'planning_context': {'planning': {'plan_purposes': [source]}}})
                self.assertEqual(source['scope_labels'].get('scope-shared', {}).get('label'), expected)


if __name__ == '__main__':
    unittest.main()
