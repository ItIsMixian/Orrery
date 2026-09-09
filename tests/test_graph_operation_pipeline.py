"""Core -> real local read locator -> cache -> Graph API/browser delivery data."""
from __future__ import annotations

import json
import os
import sys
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
