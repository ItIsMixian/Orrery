"""Pure orchestration fault injection plus one separately selected native case."""
import copy
import io
import json
from pathlib import Path
import sys
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/project-orrery-core/src"))
sys.path.insert(0, str(ROOT / "packages/project-orrery-cli/src"))
from project_orrery_core import delivery_workflow as wf
from project_orrery_core.operation_context import OperationError, digest


class DeliveryWorkflowTests(unittest.TestCase):
    """Public API seams are fake; workflow validation/recovery is real, Git0."""
    def setUp(self):
        for target in ("subprocess.Popen", "socket.socket", "socket.create_connection"):
            self.mock(target, side_effect=AssertionError("pure workflow process/network"))
        binding = dict(plan_id="plan", package_id="pkg", registry_revision=1, authority_sha="a" * 40,
                       plan_path="docs/plan.md", anchor="pkg", scope_ref="scope", scope_revision=1,
                       purpose="bounded delivery", evidence_refs=["docs/plan.md"])
        self.package = dict(workstream_id="task", binding=binding, required_scopes=["a", "b"],
                            input_refs=["docs/input.json", "docs/other.json"])
        self.state = dict(record=dict(adapter="local", mode="write", project_ref="project", worktree_ref="tree",
            actor_ref="owner", host_ref="host", context_id="context-one"), host=SimpleNamespace(catalog={"packages": [self.package]}),
            snapshot={"grant": {"permitted_operation_kinds": ["bind", "delivery"]}, "validation_heads": ["a" * 40, "b" * 40]})
        self.request = dict(intent_id="intent-one", workstream_id="task", validation=dict(delivery_ref="delivery:one",
            head_oid="a" * 40, coverage=[dict(plan_id="plan", package_id="pkg", scope_ref="a",
            delivery_ref="delivery:one", version="a" * 40)], result="passed", evidence_ref="docs/input.json"))
        self.events, self.sources, self.pending, self.calls = [], {}, [], []
        self.current = True
        self.grant_version = "grant-one"
        self.mock(wf, "require_context", side_effect=self.require)
        self.mock(wf, "query_operations", side_effect=self.query)
        self.mock(wf, "record_operation", side_effect=self.write)
        self.mock(wf, "resolve_source", side_effect=lambda ctx, ref: self.sources.get(ref, {}).get("receipt"))
        self.mock(wf, "operation_source", side_effect=self.source_read)
        self.mock(wf, "record_source", side_effect=self.source_write)

    def mock(self, target, attribute=None, **kwargs):
        item = patch(target, **kwargs) if attribute is None else patch.object(target, attribute, **kwargs)
        value = item.start()
        self.addCleanup(item.stop)
        return value

    def require(self, context):
        if not self.current:
            raise OperationError("changed authority")
        return self.state

    def source_write(self, context, *, source_type, source_ref, payload):
        self.require(context)
        self.calls.append("source")
        if source_ref in self.sources:
            raise AssertionError("must read existing source, never re-sign")
        self.sources[source_ref] = dict(receipt={"payload_sha256": digest(payload)}, payload=copy.deepcopy(payload),
                                        grant=self.grant_version)
        return {}

    def source_read(self, context, ref, kind, origin):
        self.require(context)
        value = self.sources[ref]
        if value["grant"] != self.grant_version:
            raise OperationError("source grant mismatch")
        return copy.deepcopy(value["receipt"]), copy.deepcopy(value["payload"])

    def query(self, context):
        self.require(context)
        completed = len(self.events) - len(self.pending)
        return dict(events=copy.deepcopy(self.events), pending_operations=list(self.pending),
                    intent_revision=len(self.events), packages=[],
                    cursor=dict(revision=completed, event_sha256=self.events[completed - 1]["event_sha256"] if completed else None))

    def write(self, context, **args):
        self.require(context)
        self.calls.append(args["kind"])
        for event in self.events:
            if event["idempotency_key"] == args["idempotency_key"]:
                if any(event[k] != args[k] for k in ("kind", "payload", "binding_ref", "workstream_id")):
                    raise OperationError("idempotency conflict")
                if event["operation_id"] in self.pending:
                    self.pending.remove(event["operation_id"])
                return {"event": copy.deepcopy(event)}
        if args["expected_revision"] != len(self.events):
            raise OperationError("CAS")
        event = {k: copy.deepcopy(v) for k, v in args.items() if k != "expected_revision"}
        event.update(operation_id="operation-" + digest(args["idempotency_key"])[:32], revision=len(self.events) + 1)
        event["event_sha256"] = digest(event)
        self.events.append(event)
        return {"event": copy.deepcopy(event)}

    def run_workflow(self, request=None):
        return wf.deliver_workflow(object(), **(self.request if request is None else request))

    def test_new_binding_partial_and_same_intent_no_duplicate(self):
        result = self.run_workflow()
        self.assertEqual(result["status"], "completed")
        self.assertEqual(self.calls, ["source", "bind", "delivery"])
        self.assertEqual(result["remaining_scope"], ["b"])
        self.assertEqual(result["completeness"], "partial")
        self.assertEqual(result["cursor"], self.query(None)["cursor"])
        second = self.run_workflow()
        self.assertTrue(second["deduplicated"])
        self.assertFalse(second["writes_performed"])
        self.assertEqual(len(self.events), 2)
        self.assertEqual(len(self.sources), 1)

    def test_existing_binding_and_new_intent_existing_delivery(self):
        self.write(None, workstream_id="task", kind="bind", payload=self.package["binding"],
                   binding_ref=None, idempotency_key="earlier-bind", expected_revision=0)
        first = self.run_workflow()
        self.assertEqual(first["status"], "completed")
        self.assertEqual(len(self.events), 2)
        self.request["intent_id"] = "second-intent"
        # New intent gets a real source, but keeps the original delivery event
        # and its original verified source reference immutable.
        second = self.run_workflow()
        self.assertEqual(second["status"], "completed")
        self.assertEqual(second["delivery_operation_ref"], first["delivery_operation_ref"])
        self.assertEqual(len(self.events), 2)
        self.assertEqual(len(self.sources), 2)
        self.assertEqual(self.run_workflow()["status"], "completed")

    def test_lost_source_receipt_read_back_without_resigning(self):
        def lost(*args, **kwargs):
            self.source_write(*args, **kwargs)
            raise OSError("lost reply")
        with patch.object(wf, "record_source", side_effect=lost):
            result = self.run_workflow()
        self.assertEqual(result["status"], "indeterminate")
        self.assertIsNone(result["writes_performed"])
        self.assertEqual(self.events, [])
        self.assertEqual(self.run_workflow()["status"], "completed")
        self.assertEqual(self.calls.count("source"), 1)

    def test_source_before_bind_exit_freezes_every_validation_field(self):
        with patch.object(wf, "record_operation", side_effect=KeyboardInterrupt):
            self.assertEqual(self.run_workflow()["status"], "indeterminate")
        variants = []
        for field, value in (("evidence_ref", "docs/other.json"), ("result", "failed")):
            request = copy.deepcopy(self.request)
            request["validation"][field] = value
            variants.append(request)
        request = copy.deepcopy(self.request)
        request["validation"]["head_oid"] = "b" * 40
        request["validation"]["coverage"][0]["version"] = "b" * 40
        variants.append(request)
        request = copy.deepcopy(self.request)
        request["validation"]["delivery_ref"] = "delivery:changed"
        request["validation"]["coverage"][0]["delivery_ref"] = "delivery:changed"
        variants.append(request)
        request = copy.deepcopy(self.request)
        request["validation"]["coverage"][0]["scope_ref"] = "b"
        variants.append(request)
        request = copy.deepcopy(self.request)
        request["workstream_id"] = "foreign"
        variants.append(request)
        before = copy.deepcopy(self.sources)
        for request in variants:
            with self.subTest(request=request):
                self.assertEqual(self.run_workflow(request)["status"], "rejected")
                self.assertEqual(self.sources, before)
                self.assertEqual(self.events, [])
        self.state["record"]["context_id"] = "context-new-same-grant"
        self.assertEqual(self.run_workflow(variants[2])["status"], "rejected")
        self.assertEqual(self.run_workflow()["status"], "completed")

    def test_changed_authority_and_target_refuse_original_intent(self):
        with patch.object(wf, "record_operation", side_effect=OSError):
            self.run_workflow()
        self.grant_version = "grant-two"
        self.assertEqual(self.run_workflow()["status"], "rejected")
        self.current = False
        self.assertEqual(self.run_workflow()["status"], "rejected")
        self.assertEqual(self.events, [])

    def test_existing_binding_source_exit_and_changed_package_are_preserved(self):
        self.write(None, workstream_id="task", kind="bind", payload=self.package["binding"],
                   binding_ref=None, idempotency_key="existing", expected_revision=0)
        with patch.object(wf, "record_operation", side_effect=OSError):
            self.assertEqual(self.run_workflow()["status"], "indeterminate")
        self.assertEqual(len(self.events), 1)
        self.state["record"]["context_id"] = "same-authority-new-context"
        changed = copy.deepcopy(self.request)
        changed["validation"]["coverage"][0]["scope_ref"] = "b"
        self.assertEqual(self.run_workflow(changed)["status"], "rejected")
        self.assertEqual(self.run_workflow()["status"], "completed")

    def test_source_prewrite_failure_and_unrelated_pending_do_not_create_binding(self):
        with patch.object(wf, "record_source", side_effect=OSError):
            result = self.run_workflow()
        self.assertEqual(result["status"], "indeterminate")
        self.assertEqual(self.sources, {})
        self.assertEqual(self.events, [])
        event = self.write(None, workstream_id="task", kind="bind", payload=self.package["binding"],
                           binding_ref=None, idempotency_key="unrelated", expected_revision=0)["event"]
        self.pending.append(event["operation_id"])
        self.assertEqual(self.run_workflow()["status"], "rejected")
        self.assertEqual(self.sources, {})

    def test_changed_target_under_same_owner_and_grant_revision_is_not_new_source(self):
        with patch.object(wf, "record_operation", side_effect=OSError):
            self.run_workflow()
        before = copy.deepcopy(self.sources)
        self.package["binding"]["package_id"] = "other-package"
        self.request["validation"]["coverage"][0]["package_id"] = "other-package"
        self.grant_version = "new-exact-grant"
        self.assertEqual(self.run_workflow()["status"], "rejected")
        self.assertEqual(self.sources, before)
        self.assertEqual(self.events, [])

    def test_final_readback_loss_after_delivery_is_recoverable(self):
        def lost(context):
            if len(self.events) == 2:
                raise OSError("readback unavailable")
            return self.query(context)
        with patch.object(wf, "query_operations", side_effect=lost):
            result = self.run_workflow()
        self.assertEqual(result["status"], "indeterminate")
        self.assertEqual(result["completed_steps"], ["source", "bind", "delivery"])
        self.assertEqual(self.run_workflow()["status"], "completed")
        self.assertEqual(len(self.events), 2)

    def test_read_only_retry_query_loss_remains_unknown_without_claiming_writes(self):
        self.assertEqual(self.run_workflow()["status"], "completed")
        with patch.object(wf, "query_operations", side_effect=OSError):
            result = self.run_workflow()
        self.assertEqual(result["status"], "indeterminate")
        self.assertFalse(result["writes_performed"])
        self.assertEqual(len(self.events), 2)

    def test_each_mutating_stage_failure_and_lost_reply_explicit_recovery(self):
        for kind in ("bind", "delivery"):
            for after, pending in ((False, False), (True, False), (True, True)):
                with self.subTest(kind=kind, after=after, pending=pending):
                    self.events.clear(); self.sources.clear(); self.pending.clear(); self.calls.clear()
                    def fault(context, **args):
                        if args["kind"] != kind:
                            return self.write(context, **args)
                        if after:
                            result = self.write(context, **args)
                            if pending:
                                self.pending.append(result["event"]["operation_id"])
                        raise OSError("uncertain writer")
                    with patch.object(wf, "record_operation", side_effect=fault):
                        result = self.run_workflow()
                    self.assertEqual(result["status"], "indeterminate")
                    self.assertFalse(result["automatic_retry_allowed"])
                    self.assertEqual(self.run_workflow()["status"], "completed")
                    self.assertEqual(len(self.events), 2)
                    self.assertEqual(self.pending, [])

    def test_unsupported_and_changed_derived_fields_refuse_before_source(self):
        for field, value in (("extra", True), ("remaining_scope", []), ("completeness", "complete"),
                             ("artifact_sha256", "b" * 64), ("review_refs", ["review:one"]),
                             ("validation_refs", ["different"]), ("validation", []), ("intent_id", "x" * 161)):
            with self.subTest(field=field):
                request = copy.deepcopy(self.request)
                request[field] = value
                self.assertEqual(self.run_workflow(request)["status"], "rejected")
                self.assertEqual(self.sources, {})
        self.request.update(remaining_scope=["b"], completeness="partial", artifact_sha256=None, review_refs=[])
        self.assertEqual(self.run_workflow()["status"], "completed")

    def test_final_query_mismatch_or_loss_never_reports_completed(self):
        def bad(context):
            result = self.query(context)
            if len(self.events) == 2:
                result["cursor"]["revision"] = 0
            return result
        with patch.object(wf, "query_operations", side_effect=bad):
            result = self.run_workflow()
        self.assertEqual(result["status"], "indeterminate")
        self.assertEqual(self.run_workflow()["status"], "completed")

    def test_cli_returns_nonzero_on_indeterminate_without_credentials(self):
        from project_orrery_cli import operations
        output = io.StringIO()
        with patch.object(operations, "resume_local_context", return_value=object()), \
             patch.object(operations, "read_json", return_value=self.request), redirect_stdout(output):
            code = operations.main(["delivery-workflow", "--project", ".", "--context-ref", "opaque-secret", "--request", "request.json"])
        self.assertEqual(code, 0)
        self.assertNotIn("opaque-secret", output.getvalue())
        self.assertNotIn("signature", output.getvalue())
        with patch.object(operations, "resume_local_context", return_value=object()), \
             patch.object(operations, "read_json", return_value=self.request), \
             patch.object(operations, "deliver_workflow", return_value={"status": "indeterminate"}), redirect_stdout(io.StringIO()):
            self.assertEqual(operations.main(["delivery-workflow", "--project", ".", "--context-ref", "opaque-secret", "--request", "request.json"]), 2)


class LocalDeliveryWorkflowTests(unittest.TestCase):
    """Real CLI/composition/workflow; native/record IO seams forbid processes."""
    def setUp(self):
        from tests.test_operation_prepare_sync import OperationPrepareFastPathTests
        self.records = DeliveryWorkflowTests()
        self.records.setUp()
        self.addCleanup(self.records.doCleanups)
        self.native = OperationPrepareFastPathTests()
        self.native.setUp()
        self.addCleanup(self.native.doCleanups)
        self.records.package['workstream_id'] = 'task-one'
        self.records.request['workstream_id'] = 'task-one'
        self.arguments = {**self.native.arguments, 'request': self.records.request}

    def run_local(self, **changes):
        return wf.deliver_local_workflow(self.native.root, **{**self.arguments, **changes})

    def test_current_once_prepare_real_workflow_and_partial_is_not_closed(self):
        result = self.run_local()
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(result['completed_steps'], ['native-sync', 'prepare', 'delivery', 'readback'])
        self.assertEqual(result['delivery']['remaining_scope'], ['b'])
        self.assertEqual(result['delivery']['completeness'], 'partial')
        self.assertEqual(self.records.calls, ['source', 'bind', 'delivery'])
        self.native.sync.assert_not_called()
        self.native.prepare.assert_called_once()
        self.assertFalse(result['execution_capability'])

    def test_stale_once_sync_then_prepare_and_original_recording(self):
        self.native.status['session']['state'] = 'stale'
        order = []
        self.native.sync.side_effect = lambda *a, **k: (order.append('sync') or self.native.synced)
        self.native.prepare.side_effect = lambda **k: (order.append('prepare') or self.native.prepared)
        result = self.run_local()
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(order, ['sync', 'prepare'])
        self.native.sync.assert_called_once()
        self.assertEqual(self.records.calls, ['source', 'bind', 'delivery'])

    def test_wrong_local_identity_and_scope_refuse_before_maintenance(self):
        cases = [('identity', 'is_primary', True), ('identity', 'worktree_path', str(self.native.root.parent)),
                 ('session', 'project_mode', 'team'), ('session', 'active_host_id', 'foreign'),
                 ('session', 'branch', 'other'), ('session', 'worktree_id', 'other'),
                 ('session', 'lifecycle_phase', 'closed'), ('session', 'runtime_condition', 'idle'),
                 ('session', 'platform_session', {}), ('session', 'expected_writes', []),
                 ('session', 'last_scope_expansion', {'decision': 'blocked', 'level': 'l2'})]
        for container, key, value in cases:
            mapping = self.native.identity if container == 'identity' else self.native.session
            with self.subTest(key=key), patch.dict(mapping, {key: value}):
                self.assertEqual(self.run_local()['status'], 'rejected')
        for key in ('actor_ref', 'host_ref'):
            self.assertEqual(self.run_local(**{key: 'foreign'})['status'], 'rejected')
        with patch.object(wf.collaboration, 'load_collaboration_config', return_value=SimpleNamespace(project_mode='team')):
            self.assertEqual(self.run_local()['status'], 'rejected')
        self.native.sync.assert_not_called()
        self.native.prepare.assert_not_called()
        self.assertEqual(self.records.calls, [])

    def test_missing_or_unsafe_participation_refuses(self):
        for value in ({}, {'event': {}}, {'event': {**self.native.part['event'], 'claim_state': 'released'}},
                      {**self.native.part, 'findings': [{'code': 'malformed-chain'}]}):
            with self.subTest(value=value), patch.object(wf.worktree_participation,
                    'inspect_participation_identity', return_value=value):
                self.assertEqual(self.run_local()['status'], 'rejected')
        self.native.sync.assert_not_called()
        self.native.prepare.assert_not_called()

    def test_malformed_request_and_missing_author_reject_before_observation(self):
        for change in ({'request': {}}, {'request': {**self.records.request, 'owner': True}},
                       {'request': {**self.records.request, 'validation': []}}, {'author_sha': None},
                       {'request': {**self.records.request, 'remaining_scope': 'malformed'}},
                       {'request': {**self.records.request, 'review_refs': [True]}}):
            with self.subTest(change=change):
                self.assertEqual(self.run_local(**change)['status'], 'rejected')
        self.native.observe.assert_not_called()

    def test_native_risk_or_indeterminate_never_prepare_or_record(self):
        self.native.status['session']['state'] = 'stale'
        for state in ('refused', 'partial', 'needs-review', 'indeterminate'):
            self.native.sync.return_value = {'status': state, 'local_work_allowed': False,
                'writes_performed': None if state == 'indeterminate' else state == 'partial'}
            result = self.run_local()
            self.assertNotEqual(result['status'], 'completed')
            self.assertEqual(result['failed_stage'], 'native-sync')
            self.assertFalse(result['automatic_retry_allowed'])
        self.native.prepare.assert_not_called()
        self.assertEqual(self.records.calls, [])

    def test_native_target_drift_between_local_gate_and_sync_is_refused(self):
        after = copy.deepcopy(self.native.status)
        after['session']['record']['active_host_id'] = 'other'
        self.native.observe.side_effect = [self.native.status, after]
        result = self.run_local()
        self.assertEqual(result['status'], 'needs-revalidation')
        self.native.sync.assert_not_called()
        self.native.prepare.assert_not_called()

    def test_maintenance_success_prepare_failure_keeps_known_native_result(self):
        self.native.status['session']['state'] = 'stale'
        self.native.prepare.side_effect = OperationError('revoked grant, never maintenance authority')
        result = self.run_local()
        self.assertEqual(result['failed_stage'], 'prepare')
        self.assertTrue(result['native_sync']['writes_performed'])
        self.assertEqual(self.records.calls, [])
        self.assertNotEqual(result['status'], 'completed')

    def test_delivery_lost_reply_reprepare_same_intent_without_duplicate(self):
        original = self.records.source_write
        def lost(*args, **kwargs):
            original(*args, **kwargs)
            raise OSError('lost source acknowledgement')
        with patch.object(wf, 'record_source', side_effect=lost):
            first = self.run_local()
        self.assertEqual(first['status'], 'indeterminate')
        self.assertIsNone(first['writes_performed'])
        again = self.run_local()
        self.assertEqual(again['status'], 'completed', again)
        self.assertEqual(self.native.prepare.call_count, 2)
        self.assertEqual(self.records.calls, ['source', 'bind', 'delivery'])
        third = self.run_local()
        self.assertEqual(third['delivery']['cursor'], again['delivery']['cursor'])
        self.assertTrue(third['delivery']['deduplicated'])

    def test_cancellation_stops_native_or_prepare_without_delivery(self):
        self.native.status['session']['state'] = 'stale'
        self.native.sync.side_effect = KeyboardInterrupt
        result = self.run_local()
        self.assertEqual(result['status'], 'indeterminate')
        self.native.prepare.assert_not_called()
        self.assertEqual(self.records.calls, [])
        self.native.sync.side_effect = None
        self.native.prepare.side_effect = KeyboardInterrupt
        result = self.run_local()
        self.assertNotEqual(result['status'], 'completed')
        self.assertIsNone(result['writes_performed'])
        self.assertEqual(self.records.calls, [])

    def test_cli_once_complete_path_and_output_allowlist(self):
        from project_orrery_cli import operations
        self.native.prepared.update(context_ref='SECRET-LOCATOR', descriptor={'secret': 'SECRET-GRANT'})
        arguments = ['delivery-workflow', '--resume-local', '--project', str(self.native.root),
            '--policy-path', 'docs/policy.md', '--grant-id', 'grant-one', '--actor-ref', 'actor',
            '--host-ref', 'host', '--author-sha', 'e' * 40, '--request', 'intent.json']
        output = io.StringIO()
        with patch.object(operations, 'read_json', return_value=self.records.request), redirect_stdout(output):
            self.assertEqual(operations.main(arguments), 0)
        result = json.loads(output.getvalue())
        self.assertEqual(result['status'], 'completed', result)
        self.assertNotIn('SECRET', output.getvalue())
        self.native.prepare.assert_called_once()
        for extra in (['--context-ref', 'old'], ['--history-ref', 'old'], ['--mode', 'read'], ['--sync-native']):
            with patch.object(operations, 'deliver_local_workflow', side_effect=AssertionError('invalid route')), \
                 redirect_stdout(io.StringIO()):
                self.assertEqual(operations.main(arguments + extra), 2)

    def test_cli_query_recovery_and_old_record_route_do_not_gain_maintenance(self):
        from project_orrery_cli import operations
        with patch.object(operations, 'deliver_local_workflow', side_effect=AssertionError('implicit maintenance')), \
             redirect_stdout(io.StringIO()):
            self.assertEqual(operations.main(['query', '--resume-local', '--project', str(self.native.root)]), 2)
            self.assertEqual(operations.main(['query', '--native-recovery', 'checkpoint.json']), 2)
            with patch.object(operations, 'resume_local_context', return_value=object()), \
                 patch.object(operations, 'read_json', return_value=self.records.request):
                self.assertEqual(operations.main(['delivery-workflow', '--project', str(self.native.root),
                    '--context-ref', 'existing-record-only', '--request', 'intent.json']), 0)
        self.native.observe.assert_not_called()
        self.native.sync.assert_not_called()
        self.native.prepare.assert_not_called()


class NativeDeliveryWorkflowTests(unittest.TestCase):
    def test_local_resumption_cli_syncs_committed_drift_and_delivers(self):
        import os
        import subprocess
        import time
        from tests.test_local_operation_adapter import LocalProject
        from project_orrery_core import collaboration as c, worktree_participation as p, operation_context as oc
        from project_orrery_core.local_operation_adapter import resume_local_context
        from project_orrery_cli import operations
        calls, phases, prepared = [], {}, []
        popen, original_prepare = subprocess.Popen, oc.prepare_operation_context
        phase = 'fixture'
        started = time.monotonic()
        def bounded(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError('native local workflow 500-process limit during ' + phase)
            calls.append(1)
            phases[phase] = phases.get(phase, 0) + 1
            return popen(*args, **kwargs)
        def capture(**kwargs):
            result = original_prepare(**kwargs)
            prepared.append(result)
            return result
        environment = {k: v for k, v in os.environ.items() if not k.upper().startswith('GIT_')}
        environment.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_COUNT='2',
            GIT_CONFIG_KEY_0='core.hooksPath', GIT_CONFIG_VALUE_0='',
            GIT_CONFIG_KEY_1='init.templateDir', GIT_CONFIG_VALUE_1='')
        project = None
        with patch.dict(os.environ, environment, clear=True), patch('subprocess.Popen', side_effect=bounded), \
             patch('socket.socket', side_effect=AssertionError('network forbidden')), \
             patch('socket.create_connection', side_effect=AssertionError('network forbidden')):
            try:
                project = LocalProject(admit=False)
                target = project.fixture.root / 'local-delivery-worker'
                project.git('worktree', 'add', '-b', 'codex/local-delivery-worker', str(target), 'HEAD')
                # Existing author grant independently permits the post-commit
                # Scope revision. It never supplies native maintenance authority.
                project.grant.update(member_id='local-owner', host_id='local-host', scope_revision=3)
                author_sha = project.author_update()
                phase = 'initial-admission'
                c.write_workstream_session(target, workstream_id='task-one', primary_subsystem_id='project-structure',
                    expected_writes=['feature.txt'], governing_docs=[project.plan_path], lifecycle_phase='implementing',
                    platform_session={'adapter': 'codex', 'session_id': 'temporary-local-delivery'})
                initial = c.refresh_workstream_scope(target, confirm_l2=True,
                    reason='Explicit temporary fixture initial scope, not an operation auto-confirmation')
                self.assertTrue(initial['local_work_allowed'], initial['expansion'])
                self.assertEqual(initial['session']['scope_revision'], 2)
                p.declare_worktree_participation(target, participant_kind='workstream', workstream_id='task-one',
                                                workstream_role='primary')
                before = copy.deepcopy(initial['session'])
                phase = 'authorized-commit'
                (target / 'feature.txt').write_text('authorized fixture change\n', encoding='utf-8')
                project.fixture.git(target, 'add', 'feature.txt')
                project.fixture.git(target, 'commit', '-m', 'Authorized bounded feature change')
                head = project.fixture.git(target, 'rev-parse', 'HEAD').stdout.strip()
                request = dict(intent_id='local-native-one', workstream_id='task-one',
                    validation={**project.validation, 'evidence_ref': 'docs/validation-input.json'})
                request_path = project.fixture.root / 'local-intent.json'
                request_path.write_text(json.dumps(request), encoding='utf-8')
                phase = 'one-cli-resumption'
                output = io.StringIO()
                with patch.object(oc, 'prepare_operation_context', side_effect=capture), redirect_stdout(output):
                    code = operations.main(['delivery-workflow', '--resume-local', '--project', str(target),
                        '--policy-path', project.policy_path, '--grant-id', 'grant-one', '--actor-ref', 'local-owner',
                        '--host-ref', 'local-host', '--author-sha', author_sha, '--request', str(request_path)])
                result = json.loads(output.getvalue())
                self.assertEqual(code, 0, result)
                self.assertEqual(result['status'], 'completed', result)
                self.assertEqual(result['native_sync']['status'], 'synchronized')
                self.assertTrue(result['native_sync']['writes_performed'])
                self.assertEqual(len(prepared), 1)
                self.assertNotIn(prepared[0]['descriptor']['context_id'], output.getvalue())
                after = json.loads(c.worktree_session_path(target).read_bytes())
                self.assertEqual(after['head'], head)
                self.assertEqual(after['scope_revision'], project.grant['scope_revision'])
                for key in ('expected_writes', 'platform_session', 'lifecycle_phase', 'finding_history',
                            'validation_surfaces', 'scope_release_history'):
                    self.assertEqual(after.get(key), before.get(key))
                phase = 'original-reader-and-replay'
                read_start = len(calls)
                context = resume_local_context(target, prepared[0]['descriptor']['context_id'])
                again = wf.deliver_workflow(context, **request)
                self.assertEqual(again['status'], 'completed', again)
                self.assertEqual(again['cursor'], result['delivery']['cursor'])
                self.assertTrue(again['deduplicated'])
                self.assertEqual(again['coverage'], project.coverage)
                self.assertEqual(again['remaining_scope'], [])
                self.assertEqual(len(calls), read_start)
            finally:
                if project is not None:
                    project.close()
                print('native local workflow:', len(calls), phases, 'elapsed:',
                      round(time.monotonic() - started, 3), flush=True)

    def test_one_temporary_real_complete_delivery(self):
        import subprocess
        from tests.test_local_operation_adapter import LocalProject
        from project_orrery_core.local_operation_adapter import resume_local_context
        calls = []
        popen = subprocess.Popen
        def bounded(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError("native workflow process budget exceeded")
            calls.append(1)
            return popen(*args, **kwargs)
        with patch("subprocess.Popen", side_effect=bounded), \
             patch("socket.socket", side_effect=AssertionError("network forbidden")), \
             patch("socket.create_connection", side_effect=AssertionError("network forbidden")):
            project = LocalProject()
            try:
                prepared = project.prepare()
                context = prepared["context"]
                request = dict(intent_id="native-workflow-one", workstream_id="task-one",
                               validation={**project.validation, "evidence_ref": "docs/validation-input.json"})
                result = wf.deliver_workflow(context, **request)
                self.assertEqual(result["status"], "completed", result)
                self.assertEqual(result["completeness"], "complete")
                self.assertEqual(result["remaining_scope"], [])
                restored = resume_local_context(project.root, prepared["descriptor"]["context_id"])
                again = wf.deliver_workflow(restored, **request)
                self.assertEqual(again["status"], "completed", again)
                self.assertEqual(again["cursor"], result["cursor"])
                self.assertTrue(again["deduplicated"])
            finally:
                project.close()
                print("native workflow subprocess count:", len(calls))


if __name__ == "__main__":
    unittest.main()
