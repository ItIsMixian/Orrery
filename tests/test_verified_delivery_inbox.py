"""Q3 source seams plus real local event/queue storage; one bounded native case."""
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'packages/project-orrery-core/src'))
sys.path.insert(0, str(ROOT / 'packages/project-orrery-cli/src'))
from project_orrery_core import verified_delivery_inbox as v, coordination_events as e, coordination_delivery as q
from project_orrery_core.task_operations import binding_reference, event_hash
from project_orrery_cli import delivery as cli


class VerifiedDeliveryInboxTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('pure test process forbidden')))
        self.enterContext(patch('socket.socket', side_effect=AssertionError('network forbidden')))
        self.temp = self.enterContext(tempfile.TemporaryDirectory(prefix='orrery-verified-inbox-'))
        self.root = Path(self.temp)
        (self.root / '.project-orrery.json').write_text('{"name":"project-one"}', encoding='utf-8')
        self.storage = self.root / 'coordination'
        self.enterContext(patch.object(e, 'coordination_storage_root', return_value=self.storage))
        self.enterContext(patch.object(q, 'coordination_storage_root', return_value=self.storage))
        self.identity = dict(worktree_id='worker-one', member_id='owner', host_id='host', worktree_path=str(self.root))
        self.identify = self.enterContext(patch.object(v.c, 'inspect_worktree_identity', return_value=self.identity))
        self.config = self.enterContext(patch.object(v.c, 'load_collaboration_config', return_value=SimpleNamespace(project_mode='personal')))
        self.descriptor = dict(adapter='local', mode='read', project_ref='project-one', worktree_ref='worker-one',
                               actor_ref='owner', host_ref='host')
        self.state = dict(record=self.descriptor, host=SimpleNamespace(root=self.root))
        self.enterContext(patch.object(v, 'resume_local_context', return_value=object()))
        self.enterContext(patch.object(v, 'require_context', return_value=self.state))
        self.binding = dict(plan_id='plan-one', package_id='package-one', registry_revision=2)
        self.package = dict(workstream_id='task-one', binding=self.binding, required_scopes=['scope-a', 'scope-b'])
        self.origin = copy.deepcopy(self.descriptor)
        self.origin['mode'] = 'write'
        self.enterContext(patch.object(v, 'issuance', side_effect=lambda *a: (self.origin, {'packages': [self.package]})))
        self.rows = [dict(operation_id='bind-one', kind='bind', revision=1, previous_event_sha256=None,
            workstream_id='task-one', context_ref='original-issuer', payload=self.binding)]
        self.rows[0]['event_sha256'] = event_hash(self.rows[0])
        self.sources = {}
        self.add_delivery('one', 'a' * 40)
        self.pending = []
        self.query = self.enterContext(patch.object(v, 'query_operations', side_effect=self.snapshot))
        self.source = self.enterContext(patch.object(v, 'operation_source', side_effect=lambda context, ref, *a: self.sources[ref]))
        self.arguments = dict(context_ref='PRIVATE-READ-LOCATOR', operation_id='delivery-one', member_id='owner', host_id='host')

    def add_delivery(self, suffix, version):
        ref = 'delivery:' + suffix
        coverage = [dict(plan_id='plan-one', package_id='package-one', scope_ref='scope-a', delivery_ref=ref, version=version)]
        source_ref = 'validation:' + suffix
        self.sources[source_ref] = (dict(source_type='validation', source_ref=source_ref,
            recorded_at='2026-09-16T12:00:00Z'), dict(result='passed', head_oid=version, delivery_ref=ref, coverage=coverage))
        self.rows.append(dict(operation_id='delivery-' + suffix, kind='delivery', revision=len(self.rows) + 1,
            previous_event_sha256=self.rows[-1]['event_sha256'], workstream_id='task-one', context_ref='original-issuer',
            binding_ref=binding_reference('task-one', self.binding), payload=dict(head_oid=version, delivery_ref=ref,
                coverage=coverage, remaining_scope=['scope-b'], completeness='partial', validation_refs=[source_ref])))
        self.rows[-1]['event_sha256'] = event_hash(self.rows[-1])

    def snapshot(self, *args, **kwargs):
        return dict(events=copy.deepcopy(self.rows), pending_operations=self.pending, intent_revision=len(self.rows),
                    cursor=dict(revision=len(self.rows), event_sha256=self.rows[-1]['event_sha256']))

    def run_queue(self, **changes):
        return v.queue_verified_delivery(self.root, **{**self.arguments, **changes})

    def test_preview_is_read_only_and_partial_is_preserved(self):
        result = self.run_queue()
        self.assertEqual(result['status'], 'preview', result)
        self.assertEqual(result['summary']['remaining_scope'], ['scope-b'])
        self.assertEqual(result['summary']['completeness'], 'partial')
        self.assertEqual(result['route_target'], 'execution-coordination')
        self.assertFalse(result['writes_performed'])
        self.assertFalse(self.storage.exists())
        self.assertNotIn('PRIVATE-READ-LOCATOR', json.dumps(result))

    def test_apply_and_repeat_use_real_storage_without_notifying_or_viewing(self):
        first = self.run_queue(apply=True)
        self.assertEqual(first['status'], 'queued', first)
        before = q.load_coordination_deliveries(self.root)
        again = self.run_queue(apply=True)
        self.assertTrue(again['deduplicated'], again)
        self.assertFalse(again['writes_performed'])
        self.assertEqual(q.load_coordination_deliveries(self.root), before)
        self.assertEqual(before['record_count'], 1)
        self.assertEqual(before['pending_records'][0]['action'], 'queued')
        self.assertFalse(first['notification_sent'])
        self.assertFalse(first['acceptance_written'])
        event = e.load_coordination_inbox(self.root)['current_events'][0]
        self.assertIn(first['summary']['binding_ref'], event['source_references'])
        self.assertEqual(event['binding_ref'], first['source_identity_sha256'])
        self.assertEqual(first['source_identity_use'], 'package-source-association-only')

    def test_new_version_supersedes_and_old_version_cannot_replace_new(self):
        self.assertEqual(self.run_queue(apply=True)['status'], 'queued')
        self.add_delivery('two', 'b' * 40)
        newer = self.run_queue(operation_id='delivery-two', apply=True)
        self.assertEqual(newer['status'], 'queued', newer)
        state = q.load_coordination_deliveries(self.root)
        self.assertEqual(state['item_count'], 1)
        self.assertEqual([row['action'] for row in state['histories'][0]['records']], ['queued', 'superseded', 'queued'])
        self.assertEqual(e.load_coordination_inbox(self.root)['event_count'], 2)
        self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.assertEqual(q.load_coordination_deliveries(self.root), state)

    def test_false_validation_and_wrong_exact_coverage_refuse(self):
        receipt, source = self.sources['validation:one']
        for key, value in [('result', 'failed'), ('head_oid', 'b' * 40), ('delivery_ref', 'other'), ('coverage', [])]:
            with self.subTest(key=key), patch.dict(source, {key: value}):
                self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.source.side_effect = v.OperationError('signature invalid')
        self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.assertFalse(self.storage.exists())

    def test_foreign_original_project_worktree_or_grant_binding_refuses(self):
        for key in ('project_ref', 'worktree_ref', 'actor_ref', 'host_ref'):
            with self.subTest(key=key), patch.dict(self.origin, {key: 'foreign'}):
                self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        with patch.dict(self.package, {'binding': {'package_id': 'other'}}):
            self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.assertFalse(self.storage.exists())

    def test_pending_hash_gap_wrong_kind_and_missing_binding_refuse(self):
        self.pending = ['delivery-one']
        self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.pending = []
        for key, value in [('event_sha256', '0' * 64), ('previous_event_sha256', '0' * 64), ('revision', 7)]:
            with patch.dict(self.rows[-1], {key: value}):
                self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.assertEqual(self.run_queue(operation_id='bind-one', apply=True)['status'], 'rejected')
        self.assertEqual(self.run_queue(operation_id='missing', apply=True)['status'], 'rejected')
        self.rows[-1]['binding_ref'] = 'binding:' + '0' * 32
        self.rows[-1]['event_sha256'] = event_hash(self.rows[-1])
        self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.assertFalse(self.storage.exists())

    def test_personal_owner_and_source_root_are_real_conditions(self):
        for args in ({'member_id': 'other'}, {'host_id': 'other'}, {'apply': 'true'}):
            self.assertEqual(self.run_queue(**args)['status'], 'rejected')
        self.config.return_value.project_mode = 'team'
        self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.config.return_value.project_mode = 'personal'
        with patch.dict(self.descriptor, {'project_ref': 'other'}):
            self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.state['host'].root = self.root / 'foreign'
        self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.assertFalse(self.storage.exists())

    def test_event_success_queue_failure_recovers_only_missing_step(self):
        with patch.object(q, 'queue_coordination_delivery', side_effect=OSError('queue unavailable')):
            failed = self.run_queue(apply=True)
        self.assertEqual(failed['status'], 'indeterminate')
        self.assertEqual(failed['completed_steps'], ['event'])
        self.assertFalse(failed['automatic_retry_allowed'])
        self.assertEqual(e.load_coordination_inbox(self.root)['event_count'], 1)
        with patch.object(e, 'append_coordination_event', side_effect=AssertionError('duplicate event')):
            recovered = self.run_queue(apply=True)
        self.assertEqual(recovered['status'], 'queued', recovered)
        self.assertEqual(q.load_coordination_deliveries(self.root)['record_count'], 1)

    def test_lost_event_ack_and_cas_error_do_not_blind_retry(self):
        original = e.append_coordination_event
        def lost(*args, **kwargs):
            original(*args, **kwargs)
            raise KeyboardInterrupt
        with patch.object(e, 'append_coordination_event', side_effect=lost) as call:
            failed = self.run_queue(apply=True)
        call.assert_called_once()
        self.assertEqual(failed['status'], 'indeterminate')
        self.assertIsNone(failed['writes_performed'])
        self.assertEqual(self.run_queue(apply=True)['status'], 'queued')
        self.add_delivery('two', 'b' * 40)
        with patch.object(e, 'append_coordination_event', side_effect=e.CoordinationEventError('CAS mismatch')) as call:
            self.assertEqual(self.run_queue(operation_id='delivery-two', apply=True)['status'], 'indeterminate')
        call.assert_called_once()
        self.assertEqual(e.load_coordination_inbox(self.root)['event_count'], 1)

    def test_package_playbook_waits_but_ordinary_validation_still_requests_integration(self):
        self.run_queue(apply=True)
        event = e.load_coordination_inbox(self.root)['current_events'][0]
        result = e.plan_execution_lifecycle(event)
        self.assertEqual(result['next_action'], 'await-delivery-inspection')
        self.assertEqual(result['normal_sequence'], ['await-delivery-inspection'])
        self.assertFalse(any(result['grants'].values()))
        self.assertEqual(result['source_verification'], 'not-performed-by-projection')
        ordinary = {**event, 'event_key': 'ordinary-validation'}
        self.assertEqual(e.plan_execution_lifecycle(ordinary)['next_action'], 'request-integration')
        for key, value in [('source_references', ['docs/validation.md']), ('binding_ref', '0' * 64)]:
            with self.subTest(key=key):
                self.assertFalse(v.is_package_query_event({**event, key: value}))

    def _advance_event(self):
        previous = e.load_coordination_inbox(self.root)['current_events'][0]
        fields = {k: previous[k] for k in ('event_key', 'workstream_id', 'worktree_id', 'binding_ref',
            'event_type', 'occurred_at', 'source_references')}
        later = e.build_coordination_event(**fields, facts={**previous['facts'], 'candidate_sha': 'b' * 40},
            revision=previous['revision'] + 1, previous_event_sha256=e.coordination_event_sha256(previous))
        e.append_coordination_event(self.root, later, expected_revision=previous['revision'])

    def test_concurrent_event_after_queue_is_not_reported_as_current_success(self):
        original = q.queue_coordination_delivery
        def race(*args, **kwargs):
            result = original(*args, **kwargs)
            self._advance_event()
            return result
        with patch.object(q, 'queue_coordination_delivery', side_effect=race):
            result = self.run_queue(apply=True)
        self.assertEqual(result['status'], 'indeterminate')
        self.assertEqual(result['failed_stage'], 'readback')
        self.assertEqual(q.load_coordination_deliveries(self.root)['record_count'], 1)
        self.assertEqual(e.load_coordination_inbox(self.root)['event_count'], 2)

    def test_incomplete_cursor_remaining_scope_and_caller_verified_flags_refuse(self):
        snapshot = self.snapshot()
        snapshot['cursor']['revision'] = 1
        with patch.object(v, 'query_operations', return_value=snapshot):
            self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        self.rows[-1]['payload']['remaining_scope'] = []
        self.rows[-1]['event_sha256'] = event_hash(self.rows[-1])
        self.assertEqual(self.run_queue(apply=True)['status'], 'rejected')
        with self.assertRaises(TypeError):
            self.run_queue(verified=True)
        with self.assertRaises(TypeError):
            self.run_queue(route_target='arbitrary-chat')
        self.assertFalse(self.storage.exists())

    def test_cli_default_preview_apply_error_and_old_inspect_are_read_only(self):
        args = ['queue-verified', '--target', str(self.root), '--context-ref', 'PRIVATE-READ-LOCATOR',
                '--operation-id', 'delivery-one', '--member-id', 'owner', '--host-id', 'host', '--json']
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(cli.main(args), 0)
        self.assertFalse(self.storage.exists())
        self.assertNotIn('PRIVATE-READ-LOCATOR', output.getvalue())
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(args + ['--apply']), 0)
        before = q.load_coordination_deliveries(self.root)
        with patch.object(cli, 'queue_verified_delivery', side_effect=AssertionError('inspect cannot enqueue')), redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(['inspect', '--target', str(self.root), '--json']), 0)
        self.assertEqual(q.load_coordination_deliveries(self.root), before)
        self.pending = ['delivery-one']
        with redirect_stdout(io.StringIO()):
            self.assertNotEqual(cli.main(args + ['--apply']), 0)


class NativeVerifiedDeliveryInboxTests(unittest.TestCase):
    def test_verified_delivery_preview_apply_and_new_process_inspect(self):
        import os
        import subprocess
        import time
        from tests.test_local_operation_adapter import LocalProject
        from project_orrery_core import collaboration as c, worktree_participation as p, operation_context as oc
        from project_orrery_core.delivery_workflow import deliver_workflow
        calls, phases = [], {}
        native_popen = subprocess.Popen
        phase = 'fixture'
        started = time.monotonic()
        def counted(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError('Q3 native 500-process budget exceeded during ' + phase)
            calls.append(1)
            phases[phase] = phases.get(phase, 0) + 1
            return native_popen(*args, **kwargs)
        environment = {k: value for k, value in os.environ.items() if not k.upper().startswith('GIT_')}
        environment.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_COUNT='2',
            GIT_CONFIG_KEY_0='core.hooksPath', GIT_CONFIG_VALUE_0='',
            GIT_CONFIG_KEY_1='init.templateDir', GIT_CONFIG_VALUE_1='',
            PYTHONPATH=os.pathsep.join(str(ROOT / 'packages' / name / 'src') for name in
                ('project-orrery-core', 'project-orrery-cli', 'project-orrery-observatory')))
        project = None
        with patch.dict(os.environ, environment, clear=True), patch('subprocess.Popen', side_effect=counted), \
             patch('socket.socket', side_effect=AssertionError('no network')):
            try:
                project = LocalProject(admit=False)
                target = project.fixture.root / 'verified-inbox-worker'
                project.git('worktree', 'add', '-b', 'codex/verified-inbox-worker', str(target), 'HEAD')
                project.grant.update(member_id='local-owner', host_id='local-host', scope_revision=2)
                project.author_update()
                phase = 'fixture-native-admission'
                c.write_workstream_session(target, workstream_id='task-one', primary_subsystem_id='project-structure',
                    expected_writes=['feature.txt'], governing_docs=[project.plan_path], lifecycle_phase='implementing',
                    platform_session={'adapter': 'codex', 'session_id': 'temporary-inbox-worker'})
                initial = c.refresh_workstream_scope(target, confirm_l2=True,
                    reason='Explicit temporary fixture initial scope, not Q3 maintenance')
                self.assertTrue(initial['local_work_allowed'], initial['expansion'])
                p.declare_worktree_participation(target, participant_kind='workstream', workstream_id='task-one',
                                                workstream_role='primary')
                phase = 'real-delivery-source'
                prepared = oc.prepare_operation_context(project_root=target, policy_path=project.policy_path,
                    grant_id='grant-one', actor_ref='local-owner', host_ref='local-host')
                delivered = deliver_workflow(prepared['context'], intent_id='q3-native-source', workstream_id='task-one',
                    validation={**project.validation, 'evidence_ref': 'docs/validation-input.json'})
                self.assertEqual(delivered['status'], 'completed', delivered)
                read = oc.prepare_operation_context(project_root=target, actor_ref='local-owner', host_ref='local-host',
                    policy_path=project.policy_path, grant_id='grant-one',
                    mode='read', history_ref=prepared['descriptor']['context_id'])
                locator = read['descriptor']['context_id']
                native_session = c.worktree_session_path(target).read_bytes()
                original_operations = v.query_operations(read['context'])
                arguments = ['queue-verified', '--target', str(target), '--context-ref', locator,
                    '--operation-id', delivered['delivery_operation_ref'], '--member-id', 'local-owner',
                    '--host-id', 'local-host', '--json']
                def invoke(extra):
                    output = io.StringIO()
                    with redirect_stdout(output):
                        code = cli.main(arguments + extra)
                    result = json.loads(output.getvalue())
                    self.assertEqual(code, 0, result)
                    self.assertNotIn(locator, output.getvalue())
                    return result['data']
                phase = 'preview-apply'
                before = e.load_coordination_inbox(target)
                preview = invoke([])
                self.assertEqual(preview['status'], 'preview')
                self.assertEqual(e.load_coordination_inbox(target), before)
                applied = invoke(['--apply'])
                self.assertEqual(applied['status'], 'queued', applied)
                self.assertEqual(applied['summary']['coverage'], project.coverage)
                self.assertEqual(applied['summary']['remaining_scope'], [])
                phase = 'new-process-inspect'
                # Count descendants in the independent interpreter too; they
                # consume the same 500-process allowance, not a fresh budget.
                program = '''import io,json,sys,subprocess
from contextlib import redirect_stdout
from unittest.mock import patch
from project_orrery_cli.delivery import main
count=[0]
original=subprocess.Popen
def bounded(*a,**k):
 if count[0]>=int(sys.argv[2]): raise AssertionError("child process budget")
 count[0]+=1
 return original(*a,**k)
output=io.StringIO()
with patch("subprocess.Popen",side_effect=bounded), patch("socket.socket",side_effect=AssertionError("network forbidden")), redirect_stdout(output):
 code=main(["inspect","--target",sys.argv[1],"--json"])
print(json.dumps({"result":json.loads(output.getvalue()),"child_processes":count[0]}))
sys.exit(code)
'''
                child = subprocess.run([sys.executable, '-c', program, str(target), str(499 - len(calls))],
                    capture_output=True, text=True, check=False, timeout=30, env=environment,
                    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                self.assertEqual(child.returncode, 0, child.stderr)
                child_result = json.loads(child.stdout)
                calls.extend([1] * child_result['child_processes'])
                phases['new-process-descendants'] = child_result['child_processes']
                inspected = child_result['result']['data']
                self.assertEqual(inspected['item_count'], 1)
                self.assertEqual(inspected['record_count'], 1)
                self.assertEqual(inspected['pending_records'][0]['action'], 'queued')
                self.assertEqual(inspected['pending_records'][0]['route_target'], 'execution-coordination')
                phase = 'replay-and-unchanged-source'
                replay = invoke(['--apply'])
                self.assertTrue(replay['deduplicated'], replay)
                self.assertFalse(replay['writes_performed'])
                self.assertEqual(e.load_coordination_inbox(target)['event_count'], 1)
                self.assertEqual(q.load_coordination_deliveries(target)['record_count'], 1)
                self.assertEqual(v.query_operations(read['context']), original_operations)
                self.assertFalse(original_operations['packages'][0]['closed'])
                self.assertEqual(c.worktree_session_path(target).read_bytes(), native_session)
                self.assertFalse(replay['notification_sent'])
                self.assertFalse(replay['acceptance_written'])
                self.assertLessEqual(len(calls), 500)
            finally:
                if project is not None:
                    project.close()
                print('Q3 native processes:', len(calls), phases, 'elapsed:', round(time.monotonic() - started, 3), flush=True)


if __name__ == '__main__':
    unittest.main()
