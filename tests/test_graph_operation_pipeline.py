"""Core -> real local read locator -> cache -> Graph API/browser delivery data."""
from __future__ import annotations

import json
import sys
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/docsite'))
from tests.test_task_operation_projection import PipelineRun
from project_orrery_core import feedback_coverage as fb, operation_context as oc
from project_orrery_observatory.workstream_graph_cache import WorkstreamGraphDelivery
from project_orrery_observatory.workstream_relation_graph import project_core_relation_graph
from project_orrery_observatory.workstream_experience import build_experience_model
from build_workstream_relation_graph import core_relation_provider
from serve_orrery import UnifiedState


class GraphOperationPipelineTests(unittest.TestCase):
    def test_complete_lifecycle_changes_real_graph_api_data_not_cached_authority(self):
        r = PipelineRun()
        self.addCleanup(r.close)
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

        initial = api()
        r.bind()
        bound = api()
        self.assertNotEqual(initial['source_fingerprint'], bound['source_fingerprint'])
        payload = r.delivery()
        r.call('delivery', payload)
        delivered = api()
        self.assertNotEqual(bound['browser_delivery']['projection_hash'], delivered['browser_delivery']['projection_hash'])
        r.source('delivery', 'delivery-proof:one', payload)
        feedback = fb.build_feedback(feedback_id='pipeline-feedback', revision=1, previous_event_sha256=None,
            idempotency_key='pipeline-feedback', recorded_at='2026-09-08T00:00:00Z',
            source={'kind': 'unverified-external', 'member_id': 'agent-one', 'evidence_ref': 'user:isolated'},
            coverage=[{'workstream_id': 'task-one', 'delivery_ref': x['delivery_ref'], 'head_oid': x['version'],
                       'scope_ref': x['scope_ref'], 'decision': 'accepted'} for x in r.project.coverage],
            supersedes=[], note='')
        receipt = r.source('user-feedback', 'acceptance:one', {'feedback': feedback, 'coverage': r.project.coverage}, 'user:isolated')
        r.call('feedback', {'feedback_ref': 'acceptance:one#feedback', 'feedback_sha256': oc.digest(feedback),
            'source_receipt_ref': 'acceptance:one', 'source_receipt_sha256': receipt['source_sha256'],
            'policy_ref': r.project.policy_path, 'actor_ref': 'agent-one', 'user_feedback_ref': 'user:isolated',
            'coverage': r.project.coverage})
        accepted = api()
        self.assertEqual(accepted['projection']['task_operations']['packages'][0]['acceptance'][0]['decision'], 'accepted')
        closed_event = r.call('close', {'coverage': r.project.coverage, 'reason': 'completed',
                                     'evidence_refs': ['delivery-proof:one']})['event']
        closed = api()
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
        self.assertFalse(reopened['projection']['task_operations']['packages'][0]['closed'])
        self.assertEqual(len(reopened['projection']['task_operations']['history']), 2)
        self.assertNotEqual(closed['browser_delivery']['projection_hash'], reopened['browser_delivery']['projection_hash'])
        self.assertNotIn(r.ref, reopened['browser_delivery']['panel_html'])
        self.assertNotIn('task_operations', delivery._projection)
        for path in delivery.cache_root.glob('*.json'):
            self.assertNotIn('task_operations', json.loads(path.read_text(encoding='utf-8')).get('projection', {}))
        print('pipeline: bind -> delivery -> accepted feedback -> close -> reopen; real API/browser hashes changed; unknown anchor retained')


if __name__ == '__main__':
    unittest.main()
