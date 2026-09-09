"""Core -> real local read locator -> cache -> Graph API/browser delivery data."""
from __future__ import annotations

import json
import os
import sys
import subprocess
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/docsite'))
from tests.test_task_operation_projection import PipelineRun
from project_orrery_observatory.workstream_graph_cache import WorkstreamGraphDelivery
from project_orrery_observatory.workstream_relation_graph import project_core_relation_graph
from project_orrery_observatory.workstream_experience import build_experience_model
from build_workstream_relation_graph import core_relation_provider
from serve_orrery import UnifiedState


class GraphOperationPipelineTests(unittest.TestCase):
    def test_native_dependencies_veto_only_uncovered_current_consumers(self):
        # Pure display-source association, not native relation issuance/currentness.
        import copy
        from project_orrery_observatory.task_operation_projection import retain_uncovered_native_consumers
        producer = {'id': 'producer', 'plan_id': 'plan', 'package_id': 'p', 'task_ids': ['host-p'],
                    'operation_visibility': {'can_collapse': True, 'consumer_status': 'none', 'history_preserved': True}}
        consumer = {'id': 'consumer', 'plan_id': 'plan', 'package_id': 'c', 'task_ids': ['host-c']}
        native = {'relation_id': 'native', 'relation_type': 'depends_on', 'lifecycle': 'active',
                  'source_workstream_id': 'host-c', 'target_workstream_id': 'host-p', 'required_for': 'validation',
                  'effective_active_succession': False,
                  'evidence': {'status': 'confirmed', 'dependency_status': 'confirmed', 'scope_status': 'current',
                               'source_head_status': 'current', 'target_head_status': 'current',
                               'source_head_oid': 'head-c', 'target_head_oid': 'head-p'}}
        source = {'sha': 'sha', 'path': 'inputs', 'blob': 'blob'}
        document = {'plan_id': 'plan', 'registry_revision': 1, 'source': source,
                    'groups': [{'stage': 'validation', 'consumer_package_id': 'c',
                                'inputs': [{'input_id': 'input', 'producer_package_id': 'p'}]}]}
        projection = {'nodes': [{'workstream_id': task, 'head_oid': head, 'session_state': 'current',
                       'evidence_freshness': 'current', 'scope_status': 'current'}
                       for task, head in [('host-p', 'head-p'), ('host-c', 'head-c')]],
                      'edges': [native], 'planning_context': {'planning': {'package_inputs': [document]}}}
        snapshot = {'consumer_domain': {'authority_sha': 'sha', 'registry_revision': 1,
            'source_versions': {'inputs': {'blob': 'blob'}}, 'packages': [{'plan_id': 'plan', 'package_id': 'p',
                'consumer_status': 'none', 'consumers': [{'input_id': 'input', 'producer_package_id': 'p',
                    'consumer_package_id': 'c', 'status': 'none'}]}]}}
        for case in ('covered', 'unmapped', 'input-missing', 'wrong-stage', 'wrong-source', 'ambiguous',
                     'derived', 'cancelled', 'completed', 'stale', 'unconfirmed', 'head-drift',
                     'uncovered-unconfirmed', 'uncovered-head-drift'):
            works, value, operations = copy.deepcopy(([producer, consumer], projection, snapshot))
            if case == 'unmapped': works.pop()
            elif case == 'input-missing': operations['consumer_domain']['packages'][0]['consumers'] = []
            elif case == 'wrong-stage': value['planning_context']['planning']['package_inputs'][0]['groups'][0]['stage'] = 'delivery'
            elif case == 'wrong-source': value['planning_context']['planning']['package_inputs'][0]['source']['blob'] = 'other'
            elif case == 'ambiguous': works.append({**consumer, 'id': 'other', 'package_id': 'other'})
            elif case == 'derived': value['edges'][0]['relation_type'] = 'derived_from'
            elif case in ('cancelled', 'completed', 'stale'): value['edges'][0]['lifecycle'] = case
            elif case in ('unconfirmed', 'uncovered-unconfirmed'):
                value['edges'][0]['evidence']['dependency_status'] = 'unknown'
            elif case in ('head-drift', 'uncovered-head-drift'): value['nodes'][0]['head_oid'] = 'new'
            if case.startswith('uncovered-'):
                operations['consumer_domain']['packages'][0]['consumers'] = []
            nodes = {'producer': {'id': 'producer', 'operation_visibility': copy.deepcopy(producer['operation_visibility'])}}
            before = copy.deepcopy((value, operations))
            with self.subTest(case=case), patch('subprocess.run', side_effect=AssertionError('display guard launched Git')):
                retain_uncovered_native_consumers(nodes, works, operations, value)
                blocked = case in ('unmapped', 'input-missing', 'wrong-stage', 'wrong-source', 'ambiguous',
                                   'uncovered-unconfirmed', 'uncovered-head-drift')
                self.assertEqual(nodes['producer']['operation_visibility']['can_collapse'], not blocked)
                self.assertEqual(works[0]['operation_visibility'], nodes['producer']['operation_visibility'])
                if blocked:
                    self.assertEqual(nodes['producer']['operation_anchor'], 'unknown')
                self.assertEqual((value, operations), before)
                self.assertTrue(nodes['producer']['operation_visibility']['history_preserved'])

    def test_consumer_close_reason_display_gate(self):
        # Pure post-query display branch, not evidence of a signed close/domain.
        import copy
        from project_orrery_observatory.task_operation_projection import _consumer_visibility
        work = {'plan_id': 'p', 'package_id': 'a',
                'source': {'revision': 1, 'declaration': {'sha': 'current', 'path': 'registry', 'blob': 'r'}},
                'plan_source': {'sha': 'current', 'path': 'plan', 'anchor': 'a'}}
        coverage = [{'scope': 'whole'}]
        entry = {'record': {'binding_ref': 'b', 'authority_sha': 'old', 'closed': True,
                           'closed_coverage': coverage,
                           'delivery': {'completeness': 'complete', 'coverage': coverage, 'remaining_scope': []}},
                 'binding': {'plan_path': 'plan'}, 'events': [{'kind': 'close', 'payload': {'reason': 'completed'}}]}
        node = {'operation_records': [entry], 'operation_progress': {'eligible': True, 'acceptance': 'pending'}}
        snapshot = {'status': 'ready', 'cursor': {'revision': 4}, 'pending_operations': [],
                    'consumer_domain': {'completeness': 'complete', 'currentness_scope': 'current-consumer-domain',
                        'cursor': {'revision': 4}, 'authority_sha': 'current', 'registry_revision': 1,
                        'source_versions': {'registry': {'blob': 'r'}, 'plan': {'blob': 'same'}},
                        'packages': [{'plan_id': 'p', 'package_id': 'a', 'consumer_status': 'none'}],
                        'binding_plan_versions': {'b': {'anchor_valid': True, 'blob': 'same',
                                                       'authority_sha': 'old', 'anchor': 'a', 'plan_path': 'plan'}}}}
        with patch('subprocess.run', side_effect=AssertionError('pure display branch launched Git')):
            for reason in ('closed', 'open', 'unknown'):
                snapshot['consumer_domain']['packages'][0]['current_closure'] = {'status': reason}
                before = copy.deepcopy((work, node, snapshot))
                with self.subTest(reason=reason):
                    self.assertEqual(_consumer_visibility(work, node, snapshot)['can_collapse'],
                                     reason == 'closed')
                    self.assertEqual((work, node, snapshot), before)
                if reason != 'closed':
                    continue
                for gap in ('closure-missing', 'pending', 'cursor', 'version', 'present'):
                    n, s = copy.deepcopy(node), copy.deepcopy(snapshot)
                    record = n['operation_records'][0]['record']
                    if gap == 'closure-missing': s['consumer_domain']['packages'][0].pop('current_closure')
                    elif gap == 'pending': s['pending_operations'] = ['pending']
                    elif gap == 'cursor': s['cursor'] = {'revision': 3}
                    elif gap == 'version': s['consumer_domain']['source_versions']['plan']['blob'] = 'changed'
                    else: s['consumer_domain']['packages'][0]['consumer_status'] = 'present'
                    with self.subTest(reason=reason, gap=gap):
                        self.assertFalse(_consumer_visibility(work, n, s)['can_collapse'])
            snapshot['consumer_domain']['packages'][0]['current_closure'] = {'status': 'closed'}
            self.assertTrue(_consumer_visibility(work, node, snapshot)['can_collapse'])

    def test_consumer_domain_option_requires_owner_restart_of_healthy_service(self):
        from unittest.mock import Mock
        import serve_orrery as service
        identity = Mock()
        identity.reusable_url.return_value = 'http://127.0.0.1:12345/'
        with patch.dict(os.environ), patch.object(service, 'RuntimeIdentity', return_value=identity), \
             patch.object(service, '_logger', return_value=Mock()), patch.object(service, 'legacy_serve', None), \
             patch.object(service, '_bind_server', side_effect=AssertionError('test started a service')), \
             patch.object(service.webbrowser, 'open', side_effect=AssertionError('test opened a browser')):
            self.assertEqual(service.main(['--no-browser', '--consumer-domain-path', 'docs/domain.md']), 1)
            identity.recover.assert_not_called()
            self.assertEqual(service.main(['--no-browser']), 0)

    def test_consumer_folding_requires_complete_close_and_matching_current_evidence(self):
        import copy
        from project_orrery_core import operation_context as oc
        r = PipelineRun(card_sources=True, consumer_domain=True)
        self.addCleanup(r.close)
        r.bind()
        partial = {'delivery_ref': 'delivery:partial', 'head_oid': r.project.version, 'artifact_sha256': None,
            'coverage': [{**r.project.coverage[0], 'delivery_ref': 'delivery:partial'}],
            'remaining_scope': ['scope-b'], 'validation_refs': ['validation:partial'], 'review_refs': [], 'completeness': 'partial'}
        r.source('validation', 'validation:partial', {**r.partial_validation, 'evidence_ref': 'docs/partial-validation-input.json'})
        r.call('delivery', partial)
        main_thread, original_run = threading.get_ident(), subprocess.run
        def no_request_git(*args, **kwargs):
            if threading.get_ident() == main_thread:
                raise AssertionError('consumer data/API request launched Git')
            return original_run(*args, **kwargs)
        with patch.dict(os.environ, {'ORRERY_PLANNING_INPUTS': r.registry_path + ';docs/consumer-inputs.md',
                                     'ORRERY_PLANNING_AUTHORITY_SHA': ''}):
            delivery = WorkstreamGraphDelivery(r.project.root, operation_context_ref=r.ref,
                                               consumer_domain_path=r.domain_path)
            self.addCleanup(delivery.close)
            delivery.start(provider=lambda: core_relation_provider(r.project.root), projector=project_core_relation_graph)
            deadline = time.monotonic() + 90
            while delivery._worker.is_alive() and time.monotonic() < deadline:
                time.sleep(.05)
            self.assertFalse(delivery._worker.is_alive())
            def data():
                delivery._operation_reader._next_read = 0
                with patch('subprocess.run', side_effect=no_request_git):
                    return UnifiedState.graph_delivery_payload(SimpleNamespace(graph_delivery=delivery))
            def model(value):
                return build_experience_model(value['projection'])
            def card(value):
                return next(n for n in model(value)['nodes'] if n['id'] == 'planned:plan-one:package-a')
            initial = data()
            self.assertEqual(initial['consumer_domain_status'], 'complete')
            self.assertEqual(card(initial)['operation_progress']['delivery'], 'partial')
            self.assertFalse(card(initial)['operation_visibility']['can_collapse'])
            full = r.delivery()
            r.call('delivery', full)
            r.source('delivery', 'delivery-proof:consumer', full)
            self.assertFalse(card(data())['operation_visibility']['can_collapse'])
            r.accept(r.project.coverage)
            closed_event = r.call('close', {'coverage': r.project.coverage, 'reason': 'completed',
                                           'evidence_refs': ['delivery-proof:consumer']})['event']
            closed = data()
            self.assertTrue(card(closed)['operation_visibility']['can_collapse'])
            self.assertEqual(card(closed)['operation_anchor'], 'none')
            self.assertEqual(card(closed)['operation_visibility']['cursor'], closed['projection']['task_operations']['cursor'])
            self.assertEqual({n['id'] for n in model(closed)['nodes']}, {n['id'] for n in model(initial)['nodes']})
            self.assertEqual(model(closed)['edges'], model(initial)['edges'])
            self.assertTrue(card(closed)['operation_records'][0]['history'])
            self.assertEqual(closed['provider_runs_since_start'], 1)
            # Negative data probes retain the real source, corrupt only association.
            for mismatch in ('cursor', 'domain-source', 'multiple-bindings', 'domain-missing'):
                value = copy.deepcopy(closed)
                records = value['projection']['task_operations']
                if mismatch == 'cursor': records['consumer_domain']['cursor']['revision'] += 1
                elif mismatch == 'domain-source': records['consumer_domain']['authority_sha'] = '0' * 40
                elif mismatch == 'multiple-bindings': records['packages'].append(copy.deepcopy(records['packages'][0]))
                else: records.pop('consumer_domain')
                with self.subTest(mismatch=mismatch):
                    self.assertFalse(card(value)['operation_visibility']['can_collapse'])
            reader = delivery._operation_reader
            target = delivery._plan_proof_target()
            with patch('subprocess.run', side_effect=no_request_git):
                self.assertEqual(reader.snapshot((target[0] + 1, *target[1:]))['consumer_domain']['completeness'], 'unknown')
                self.assertEqual(reader.snapshot(None)['consumer_domain']['completeness'], 'unknown')
            request = {'close_event_sha256': closed_event['event_sha256'], 'coverage': r.project.coverage,
                       'reason': 'Explicit isolated reopen'}
            r.source('reopen-request', 'reopen:consumer-graph', request, 'user:isolated')
            reopen = {**request, 'close_operation_id': closed_event['operation_id'],
                      'close_revision': closed_event['revision'], 'evidence_refs': ['reopen:consumer-graph']}
            original_replace = oc.os.replace
            def interrupted(source, target):
                original_replace(source, target)
                if Path(target).parent.name == 'events':
                    raise OSError('isolated pending reopen')
            with patch.object(oc.os, 'replace', side_effect=interrupted), self.assertRaises(OSError):
                r.call('reopen', reopen)
            pending = data()
            self.assertTrue(pending['projection']['task_operations']['pending_operations'])
            self.assertFalse(card(pending)['operation_visibility']['can_collapse'])
            r.call('reopen', reopen)
            reopened = data()
            self.assertFalse(card(reopened)['operation_visibility']['can_collapse'])
            self.assertEqual(card(reopened)['operation_progress']['closure'], 'reopened')
            # Source content mutation is independent of the historic close/reopen.
            plan = r.project.root / r.project.plan_path
            plan.write_text(plan.read_text(encoding='utf-8') + '\nChanged scope\n', encoding='utf-8', newline='\n')
            invalid = data()
            self.assertEqual(invalid['consumer_domain_status'], 'unknown')
            self.assertFalse(card(invalid)['operation_visibility']['can_collapse'])
            marker = r.host.issuer.directory / ('revoked-' + oc.digest(r.ref))
            marker.write_text('revoked isolated reader', encoding='utf-8')
            expired = data()
            self.assertEqual(expired['operation_reader_status'], 'stale')
            self.assertFalse(card(expired)['operation_visibility']['can_collapse'])
            self.assertEqual({n['id'] for n in model(expired)['nodes']}, {n['id'] for n in model(closed)['nodes']})
            cached = json.loads((delivery.cache_root / 'current.json').read_text(encoding='utf-8'))
            self.assertNotIn('task_operations', cached['projection'])

    def test_normal_current_source_keeps_progress_across_unrelated_commit(self):
        from project_orrery_core import operation_consumer_sources as sources
        r = PipelineRun(card_sources=True)
        self.addCleanup(r.close)
        r.bind()
        r.call('delivery', r.delivery())
        # Advance the configured integration ref, not a fixed preview SHA.
        r.project.write('unrelated.txt', 'Unrelated source change\n')
        r.project.commit('Unrelated change after recorded delivery')
        current = r.project.git('rev-parse', 'HEAD').strip()
        r.project.git('update-ref', 'refs/heads/main', current)
        self.assertNotEqual(current, r.binding['authority_sha'])
        with patch.dict(os.environ, {'ORRERY_PLANNING_INPUTS': r.registry_path,
                                     'ORRERY_PLANNING_AUTHORITY_SHA': ''}):
            delivery = WorkstreamGraphDelivery(r.project.root, operation_context_ref=r.ref)
            self.addCleanup(delivery.close)
            entered, release = threading.Event(), threading.Event()
            self.addCleanup(release.set)
            original_document = sources._committed_document
            first = []
            def delayed_failure(*args, **kwargs):
                result = original_document(*args, **kwargs)
                if not first:
                    first.append(True)
                    entered.set()
                    if not release.wait(30):
                        raise AssertionError('test failed to release background preparation')
                    raise OSError('isolated background source-read failure')
                return result

            def wait_for(predicate):
                deadline = time.monotonic() + 90
                while time.monotonic() < deadline:
                    value = delivery.snapshot()
                    if predicate(value):
                        return value
                    time.sleep(.05)
                self.fail('bounded background result not observed: ' + str(value['reason_codes']))

            main_thread = threading.get_ident()
            original_run = subprocess.run
            def no_request_git(*args, **kwargs):
                if threading.get_ident() == main_thread:
                    raise AssertionError('snapshot/API launched Git')
                return original_run(*args, **kwargs)

            def card(value):
                return next(n for n in build_experience_model(value['projection'])['nodes']
                            if n['id'] == 'planned:plan-one:package-a')

            with patch.object(sources, '_committed_document', side_effect=delayed_failure):
                delivery.start(provider=lambda: core_relation_provider(r.project.root),
                               projector=project_core_relation_graph)
                self.assertTrue(entered.wait(90), 'real background preparation was not entered')
                try:
                    with patch('subprocess.run', side_effect=no_request_git):
                        delivery._operation_reader._next_read = 0
                        started = time.monotonic()
                        inflight = delivery.snapshot()
                        self.assertLess(time.monotonic() - started, 5, 'preparation held snapshot lock')
                        self.assertEqual(inflight['operation_reader_status'], 'ready')
                        self.assertEqual(card(inflight)['status'], '记录：待核对')
                        self.assertIsNotNone(card(inflight)['operation_records'][0]['record']['delivery'])
                finally:
                    release.set()
                wait_for(lambda v: not delivery._worker.is_alive())
                failed = delivery.snapshot()
                self.assertEqual(card(failed)['status'], '记录：待核对')
                # Advance only the retry budget; the source is still genuinely read.
                delivery._operation_reader._proof_retry_at = 0
                value = wait_for(lambda v: card(v)['status'] == '记录：已交付 · 验收未核实')
            value = delivery.snapshot()
            self.assertEqual(value['status'], 'ready', value['reason_codes'])
            context = value['projection']['planning_context']
            self.assertEqual(context['source_mode'], 'committed-integration-ref')
            self.assertEqual(context['planning']['authority_sha'], current)
            node = card(value)
            self.assertEqual(node['status'], '记录：已交付 · 验收未核实')
            self.assertEqual(node['visual'], 'ready')
            self.assertFalse(node['current'])
            self.assertEqual(node['operation_anchor'], 'unknown')
            self.assertEqual(value['provider_runs_since_start'], 1, 'proof retry rebuilt the entire provider')
            proof = value['projection']['task_operations']['bound_plan_proofs']['bindings'][r.binding_ref]
            self.assertEqual(proof['authority_sha'], r.binding['authority_sha'])
            self.assertEqual(proof['current_sha'], current)
            self.assertEqual(proof['bound_blob'], proof['current_blob'])
            with patch('subprocess.run', side_effect=no_request_git):
                delivery._operation_reader._next_read = 0
                api = UnifiedState.graph_delivery_payload(SimpleNamespace(graph_delivery=delivery))
                self.assertEqual(card(api)['visual'], 'ready')
                self.assertIn('记录：已交付 · 验收未核实', api['browser_delivery']['panel_html'])
                # Simulate a publication between reader snapshot and delivery merge.
                original_snapshot = delivery._operation_reader.snapshot
                generation = delivery._generation
                def raced_snapshot(*args):
                    result = original_snapshot(*args)
                    if threading.get_ident() == main_thread:
                        with delivery._lock:
                            delivery._generation += 1
                    return result
                try:
                    with patch.object(delivery._operation_reader, 'snapshot', side_effect=raced_snapshot):
                        raced = delivery.snapshot()
                    self.assertNotIn('bound_plan_proofs', raced['projection']['task_operations'])
                    self.assertEqual(card(raced)['status'], '记录：待核对')
                finally:
                    with delivery._lock:
                        delivery._generation = generation

            # Reopening a validated disk cache still prepares proofs in background,
            # without rerunning the provider or persisting the read capability.
            delivery.close()
            delivery = WorkstreamGraphDelivery(r.project.root, operation_context_ref=r.ref)
            self.addCleanup(delivery.close)
            cached_start = delivery.start(provider=lambda: core_relation_provider(r.project.root),
                                          projector=project_core_relation_graph)
            self.assertEqual(cached_start['status'], 'cached-current')
            cached_ready = wait_for(lambda v: card(v)['status'] == '记录：已交付 · 验收未核实')
            self.assertEqual(cached_ready['provider_runs_since_start'], 0)
            # The content fingerprint is required as well as the current SHA.
            import copy
            wrong_hash = copy.deepcopy(cached_ready)
            wrong_hash['projection']['planning_context']['planning']['plan_purposes'][0]['sha256'] = '0' * 64
            self.assertEqual(card(wrong_hash)['status'], '记录：待核对')

            # Same registry/IDs, genuinely different committed Plan content.
            path = r.project.root / r.project.plan_path
            path.write_text(path.read_text(encoding='utf-8').replace('bounded feature', 'changed feature'),
                            encoding='utf-8', newline='\n')
            r.project.commit('Plan content changed without changing registry identities')
            changed_sha = r.project.git('rev-parse', 'HEAD').strip()
            r.project.git('update-ref', 'refs/heads/main', changed_sha)
            changed = wait_for(lambda v: v['status'] == 'ready'
                and v['projection']['planning_context']['planning']['authority_sha'] == changed_sha
                and (delivery._worker is None or not delivery._worker.is_alive()))
            delivery._operation_reader._next_read = 0
            changed = delivery.snapshot()
            self.assertEqual(card(changed)['status'], '记录：待核对')
            changed_proof = changed['projection']['task_operations']['bound_plan_proofs']['bindings'][r.binding_ref]
            self.assertEqual(changed_proof['status'], 'unknown')
            self.assertNotEqual(changed_proof['bound_blob'], changed_proof['current_blob'])
            self.assertIsNotNone(card(changed)['operation_records'][0]['record']['delivery'])

            # A real fixed older source is not eligible for current-source proof.
            with patch.dict(os.environ, {'ORRERY_PLANNING_AUTHORITY_SHA': current}):
                fixed = wait_for(lambda v: v['status'] == 'ready'
                    and v['projection']['planning_context']['source_mode'] == 'fixed-authority'
                    and not delivery._worker.is_alive())
                self.assertNotIn('bound_plan_proofs', fixed['projection']['task_operations'])
                self.assertEqual(card(fixed)['status'], '记录：待核对')
            cached = json.loads((delivery.cache_root / 'current.json').read_text(encoding='utf-8'))
            self.assertNotIn('task_operations', cached['projection'])

    def test_complete_lifecycle_changes_real_graph_api_data_not_cached_authority(self):
        r = PipelineRun(card_sources=True)
        self.addCleanup(r.close)
        environment = patch.dict(os.environ, {'ORRERY_PLANNING_INPUTS': r.registry_path,
                                              'ORRERY_PLANNING_AUTHORITY_SHA': r.plan_source_sha})
        environment.start()
        self.addCleanup(environment.stop)
        delivery = WorkstreamGraphDelivery(r.project.root, operation_context_ref=r.ref)
        self.addCleanup(delivery.close)
        delivery.start(provider=lambda: core_relation_provider(r.project.root), projector=project_core_relation_graph)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            value = delivery.snapshot()
            if value['status'] in ('ready', 'cached-current', 'failed'):
                break
            time.sleep(.05)
        self.assertIn(value['status'], ('ready', 'cached-current'), value['reason_codes'])
        self.assertEqual(value['projection']['status'], 'ready')

        def api():
            delivery._operation_reader._next_read = 0
            value = UnifiedState.graph_delivery_payload(SimpleNamespace(graph_delivery=delivery))
            self.assertEqual(value['operation_reader_status'], 'ready')
            self.assertIsNotNone(value['browser_delivery'], value['reason_codes'])
            self.assertFalse(value['execution_capability'])
            self.assertFalse(value['network_performed'])
            return value

        def card(value, status, visual):
            node = next(n for n in build_experience_model(value['projection'])['nodes']
                        if n['id'] == 'planned:plan-one:package-a')
            self.assertEqual(node['status'], status)
            self.assertEqual(node['visual'], visual)
            self.assertTrue(node['operation_progress']['eligible'])
            self.assertFalse(node['current'])
            self.assertEqual(node['operation_anchor'], 'unknown')
            self.assertIn(status, value['browser_delivery']['panel_html'])
            return node

        initial = api()
        r.bind()
        bound = api()
        self.assertNotEqual(initial['source_fingerprint'], bound['source_fingerprint'])
        payload = r.delivery()
        r.call('delivery', payload)
        delivered = api()
        self.assertNotEqual(bound['browser_delivery']['projection_hash'], delivered['browser_delivery']['projection_hash'])
        card(delivered, '记录：已交付 · 验收未核实', 'ready')
        r.source('delivery', 'delivery-proof:one', payload)
        first = r.accept(r.project.coverage[:1])
        partial = api()
        partial_card = card(partial, '记录：已交付 · 部分验收', 'ready')
        self.assertEqual(partial_card['operation_progress']['accepted_scope_count'], 1)
        self.assertEqual(partial_card['operation_progress']['delivery_scope_count'], 2)
        r.accept(r.project.coverage[1:], number=2, previous=first['event_sha256'])
        accepted = api()
        card(accepted, '记录：已交付 · 已验收', 'accepted')
        self.assertEqual(accepted['projection']['task_operations']['packages'][0]['acceptance'][0]['decision'], 'accepted')
        closed_event = r.call('close', {'coverage': r.project.coverage, 'reason': 'completed',
                                     'evidence_refs': ['delivery-proof:one']})['event']
        closed = api()
        card(closed, '记录：已收尾', 'accepted')
        model = build_experience_model(closed['projection'])
        node = next(n for n in model['nodes'] if n['id'] == 'planned:plan-one:package-a')
        self.assertTrue(node['operation_records'][0]['record']['closed'])
        self.assertEqual(node['operation_anchor'], 'unknown')
        self.assertIn(r.binding_ref, closed['browser_delivery']['panel_html'])
        self.assertTrue(node['operation_records'][0]['binding'])
        request = {'close_event_sha256': closed_event['event_sha256'], 'coverage': r.project.coverage,
                   'reason': 'Temporary scoped correction'}
        r.source('reopen-request', 'reopen:one', request, 'user:isolated-reopen')
        r.call('reopen', {**request, 'close_operation_id': closed_event['operation_id'],
                         'close_revision': closed_event['revision'], 'evidence_refs': ['reopen:one']})
        reopened = api()
        reopened_card = card(reopened, '记录：已重开', 'review')
        self.assertEqual(reopened_card['operation_progress']['closure'], 'reopened')
        self.assertFalse(reopened['projection']['task_operations']['packages'][0]['closed'])
        self.assertEqual(len(reopened['projection']['task_operations']['history']), 2)
        self.assertNotEqual(closed['browser_delivery']['projection_hash'], reopened['browser_delivery']['projection_hash'])
        self.assertNotIn(r.ref, reopened['browser_delivery']['panel_html'])
        self.assertNotIn('task_operations', delivery._projection)
        for path in delivery.cache_root.glob('*.json'):
            self.assertNotIn('task_operations', json.loads(path.read_text(encoding='utf-8')).get('projection', {}))
        print('pipeline: delivery -> partial/full acceptance -> close -> reopen; visible card status/visual changed; same identity and unknown anchor retained')


if __name__ == '__main__':
    unittest.main()
