"""Isolated real local issuance/records; no live project or fabricated ready source."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'packages/project-orrery-observatory/src'))
from tests.test_local_operation_adapter import LocalProject
from project_orrery_core import operation_context as oc, task_operations as op
from project_orrery_core.operation_source_evidence import record_source
from project_orrery_observatory.task_operation_projection import TaskOperationReader, attach_operation_records


class PipelineRun:
    def __init__(self):
        self.project = LocalProject()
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

    def snapshot(self):
        # Advance only the reader's polling budget, not any source fact or readiness.
        self.reader._next_read = 0
        return self.reader.snapshot()


class TaskOperationProjectionTests(unittest.TestCase):
    def run_fixture(self):
        run = PipelineRun()
        self.addCleanup(run.close)
        return run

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
        r = self.run_fixture()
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
        self.assertTrue(r.call('delivery', payload, 'pending-delivery')['deduplicated'])
        finished = r.snapshot()
        self.assertEqual(finished['cursor']['revision'], 2)
        self.assertEqual(finished['pending_operations'], [])
        self.assertEqual(finished['packages'][0]['delivery'], payload)
        self.assertTrue(r.call('delivery', payload, 'pending-delivery')['deduplicated'])
        self.assertEqual(r.snapshot()['fingerprint'], finished['fingerprint'])

    def test_revoked_read_source_retains_stale_snapshot(self):
        r = self.run_fixture()
        r.bind()
        before = r.snapshot()
        marker = r.host.issuer.directory / ('revoked-' + oc.digest(r.ref))
        marker.write_text('revoked isolated read locator', encoding='utf-8')
        after = r.snapshot()
        self.assertEqual(after['status'], 'stale')
        self.assertEqual(after['packages'], before['packages'])
        self.assertEqual(after['events'], before['events'])
        self.assertNotEqual(after['fingerprint'], before['fingerprint'])
        self.assertFalse(after['execution_capability'])

    def test_multiple_real_bindings_keep_exact_provenance_and_unknown_anchors(self):
        r = self.run_fixture()
        r.bind()
        first = r.binding_ref
        r.project.grant['scope_revision'] = 2
        r.project.author_update()
        from project_orrery_core import collaboration as c
        from project_orrery_core.worktree_participation import declare_worktree_participation
        c.write_workstream_session(r.project.root, workstream_id='task-one', primary_subsystem_id='project-structure',
            expected_writes=['feature.txt'], member_id='agent-one', host_id='host-one', scope_revision=2,
            evidence_freshness='current', lifecycle_phase='implementing')
        status = c.inspect_worktree_status(r.project.root)
        session = status['session']['record']
        observation = c.collect_scope_observation(r.project.root, session=session, worktree_status=status)
        session.update(scope_observation=observation, scope_fingerprint=observation['scope_fingerprint'])
        c._write_private_session(r.project.root, session)
        declare_worktree_participation(r.project.root, participant_kind='workstream', workstream_id='task-one',
            workstream_role='primary', expected_revision=r.project.participation_revision)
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


if __name__ == '__main__':
    unittest.main()
