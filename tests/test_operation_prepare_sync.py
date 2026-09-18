"""Opt-in composition tests; pure checks forbid subprocesses, native is capped."""
from __future__ import annotations

import copy
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/project-orrery-core/src"))
sys.path.insert(0, str(ROOT / "packages/project-orrery-cli/src"))
from project_orrery_core import execution_planning as ep, operation_context as oc
from project_orrery_core import collaboration as c, worktree_participation as p
from project_orrery_cli import operations as cli


class OperationPrepareSyncTests(unittest.TestCase):
    def setUp(self):
        blocker = patch("subprocess.Popen", side_effect=AssertionError("pure test attempted subprocess"))
        blocker.start()
        self.addCleanup(blocker.stop)
        self.root = ROOT
        self.identity = dict(worktree_id="actual-worker", branch="refs/heads/codex/worker", head="a" * 40,
            integration_ref="refs/heads/main", integration_oid="b" * 40, merge_base="b" * 40,
            dirty_fingerprint="c" * 64, extra_display_field="not a condition")
        self.session = {**self.identity, "head": "d" * 40, "scope_revision": 7,
                        "expected_writes": ["tests/task.py"], "finding_history": [{"retained": True}]}
        self.status = {"identity": self.identity, "session": {"state": "stale", "record": self.session}}
        self.synced = {"status": "synchronized", "local_work_allowed": True, "writes_performed": True,
            "steps_completed": ["scope", "participation", "fresh"], "resume": {"retained": "native checkpoint"},
            "execution_capability": False}
        self.arguments = dict(policy_path="docs/policy.md", grant_id="grant-one", actor_ref="actor", host_ref="host",
                              author_sha="e" * 40)

    def run_cli(self, arguments):
        output = io.StringIO()
        with redirect_stdout(output):
            code = cli.main(arguments)
        return code, json.loads(output.getvalue())

    def test_default_prepare_and_query_never_call_native_sync(self):
        with patch.object(cli, "prepare_operation_with_native_sync", side_effect=AssertionError("implicit maintenance")), \
             patch.object(c, "inspect_worktree_status", side_effect=AssertionError("implicit native observation")), \
             patch.object(cli, "prepare_operation_context", return_value={"status": "ready", "context": object()}) as prepare:
            code, result = self.run_cli(["prepare", "--project", str(self.root)])
            self.assertEqual(code, 0)
            self.assertNotIn("context", result)
            self.assertNotIn("native_sync", result)
            self.assertEqual(prepare.call_args.kwargs["mode"], "write")
            prepare.return_value = {"status": "unsupported"}
            self.assertEqual(self.run_cli(["prepare"])[0], 2)
        with patch.object(cli, "prepare_operation_with_native_sync", side_effect=AssertionError("query maintenance")), \
             patch.object(cli, "resume_local_context", return_value="opaque"), \
             patch.object(cli, "execute", return_value={"status": "ok"}) as execute:
            for action in ("query", "bind"):
                self.assertEqual(self.run_cli([action, "--project", str(self.root), "--context-ref", "controlled"])[0], 0)
                execute.assert_called_with("opaque", action)

    def test_cli_rejects_read_fixture_context_request_and_nonprepare_before_maintenance(self):
        bad = [["prepare"], ["query", "--project", str(self.root), "--context-ref", "existing"],
               ["source", "--project", str(self.root)], ["prepare", "--project", str(self.root), "--mode", "read"],
               ["prepare", "--project", str(self.root), "--history-ref", "archived"],
               ["prepare", "--project", str(self.root), "--context-ref", "fixture-descriptor"],
               ["prepare", "--project", str(self.root), "--request", "caller.json"]]
        with patch.object(cli, "prepare_operation_with_native_sync", side_effect=AssertionError("invalid maintenance")):
            for arguments in bad:
                with self.subTest(arguments=arguments):
                    code, result = self.run_cli([*arguments, "--sync-native"])
                    self.assertEqual(code, 2)
                    self.assertEqual(result["status"], "rejected")

    def test_required_native_inputs_reject_before_observation(self):
        with patch.object(c, "inspect_worktree_status", side_effect=AssertionError("invalid observation")):
            for name in self.arguments:
                with self.subTest(name=name), self.assertRaises(oc.OperationError):
                    ep.prepare_operation_with_native_sync(self.root, **{**self.arguments, name: " "})
            with self.assertRaises(oc.OperationError):
                ep.prepare_operation_with_native_sync(None, **self.arguments)
        with patch.object(c, "inspect_worktree_status", side_effect=AssertionError("missing grant observed")):
            code, result = self.run_cli(["prepare", "--project", str(self.root), "--sync-native"])
            self.assertEqual(code, 2)
            self.assertEqual(result["status"], "rejected")

    def test_actual_conditions_and_call_order_preserve_existing_prepare_arguments(self):
        order = []
        def inspect(root):
            order.append("inspect")
            self.assertEqual(root, self.root)
            return copy.deepcopy(self.status)
        def sync(root, **arguments):
            order.append("sync")
            self.assertEqual(root, self.root)
            self.assertEqual(arguments["expected_session_version"], c.workstream_session_version(self.session))
            self.assertEqual(arguments["expected_scope_revision"], 7)
            self.assertEqual(arguments["expected_identity"], {k: self.identity[k] for k in c._SESSION_IDENTITY_FIELDS})
            self.assertTrue(arguments["apply"])
            self.assertNotIn("confirm_l2", arguments)
            self.assertNotIn("resume", arguments)
            return copy.deepcopy(self.synced)
        context = object()
        def prepare(**arguments):
            order.append("prepare")
            self.assertEqual(arguments, {**self.arguments, "project_root": self.root, "mode": "write"})
            return {"status": "ready", "context": context, "execution_capability": False}
        with patch.object(c, "inspect_worktree_status", side_effect=inspect), \
             patch.object(ep, "sync_local_execution", side_effect=sync), \
             patch.object(oc, "prepare_operation_context", side_effect=prepare):
            result = ep.prepare_operation_with_native_sync(self.root, **self.arguments)
        self.assertEqual(order, ["inspect", "sync", "prepare"])
        self.assertIs(result["context"], context)
        self.assertTrue(result["prepare_completed"])
        self.assertEqual(result["native_sync"], self.synced)

    def test_sync_refusal_partial_unknown_and_uncleared_never_prepare(self):
        with patch.object(c, "inspect_worktree_status", return_value=self.status), \
             patch.object(oc, "prepare_operation_context", side_effect=AssertionError("uncleared prepare")):
            for status in ("refused", "needs-review", "partial", "indeterminate", "synchronized"):
                sync = {**self.synced, "status": status, "local_work_allowed": False,
                        "writes_performed": None if status == "indeterminate" else True}
                with self.subTest(status=status), patch.object(ep, "sync_local_execution", return_value=sync) as call:
                    result = ep.prepare_operation_with_native_sync(self.root, **self.arguments)
                    self.assertEqual(result["native_sync"], sync)
                    self.assertFalse(result["prepare_attempted"])
                    self.assertFalse(result["prepare_completed"])
                    self.assertEqual(result["status"], "needs-revalidation")
                    self.assertFalse(result["automatic_retry_allowed"])
                    call.assert_called_once()

    def test_prepare_errors_or_refusal_retain_successful_maintenance(self):
        with patch.object(c, "inspect_worktree_status", return_value=self.status), \
             patch.object(ep, "sync_local_execution", return_value=self.synced):
            for error in (oc.NeedsRevalidation("grant is stale"), oc.OperationError("no exact grant"), OSError("lost receipt")):
                with self.subTest(error=type(error).__name__), patch.object(oc, "prepare_operation_context", side_effect=error):
                    result = ep.prepare_operation_with_native_sync(self.root, **self.arguments)
                    self.assertEqual(result["native_sync"], self.synced)
                    self.assertTrue(result["prepare_attempted"])
                    self.assertFalse(result["prepare_completed"])
                    self.assertEqual(result["prepare_outcome"], "unconfirmed")
                    self.assertNotIn("context", result)
            with patch.object(oc, "prepare_operation_context", return_value={"status": "unsupported", "reason": "refused"}):
                result = ep.prepare_operation_with_native_sync(self.root, **self.arguments)
                self.assertEqual(result["status"], "unsupported")
                self.assertFalse(result["prepare_completed"])
                self.assertEqual(result["native_sync"], self.synced)

    def test_condition_failure_does_not_sync_and_native_exception_is_not_no_write(self):
        with patch.object(c, "inspect_worktree_status", side_effect=OSError("no target")), \
             patch.object(ep, "sync_local_execution", side_effect=AssertionError("no conditions")):
            result = ep.prepare_operation_with_native_sync(self.root, **self.arguments)
            self.assertFalse(result["native_sync"]["writes_performed"])
        with patch.object(c, "inspect_worktree_status", return_value=self.status), \
             patch.object(ep, "sync_local_execution", side_effect=OSError("lost native receipt")) as sync, \
             patch.object(oc, "prepare_operation_context", side_effect=AssertionError("unknown outcome")):
            result = ep.prepare_operation_with_native_sync(self.root, **self.arguments)
            self.assertEqual(result["native_sync"]["status"], "indeterminate")
            self.assertIsNone(result["native_sync"]["writes_performed"])
            self.assertEqual(result["native_sync"]["original_conditions"]["expected_session_version"],
                             c.workstream_session_version(self.session))
            sync.assert_called_once()

    def test_cli_opt_in_serializes_receipt_without_context_and_returns_failure(self):
        arguments = ["prepare", "--sync-native", "--project", str(self.root), "--policy-path", "docs/policy.md",
                     "--grant-id", "grant-one", "--actor-ref", "actor", "--host-ref", "host", "--author-sha", "e" * 40]
        with patch.object(c, "inspect_worktree_status", return_value=self.status), \
             patch.object(ep, "sync_local_execution", return_value=self.synced), \
             patch.object(oc, "prepare_operation_context", return_value={"status": "ready", "context": object()}):
            code, result = self.run_cli(arguments)
            self.assertEqual(code, 0)
            self.assertTrue(result["prepare_completed"])
            self.assertNotIn("context", result)
        with patch.object(c, "inspect_worktree_status", return_value=self.status), \
             patch.object(ep, "sync_local_execution", return_value={**self.synced, "status": "indeterminate"}), \
             patch.object(oc, "prepare_operation_context", side_effect=AssertionError("unexpected prepare")):
            code, result = self.run_cli(arguments)
            self.assertEqual(code, 2)
            self.assertEqual(result["native_sync"]["status"], "indeterminate")

    def test_current_native_state_is_noop_through_real_sync_and_repeated_prepare(self):
        from tests.test_execution_planning import LocalExecutionSyncTests
        fixture = LocalExecutionSyncTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.fixture.identity["head"] = "a" * 40
        before = fixture.fixture.path.read_bytes()
        with patch.object(c, "refresh_workstream_scope", side_effect=AssertionError("unnecessary Scope write")), \
             patch.object(p, "transition_worktree_participation", side_effect=AssertionError("unnecessary participation")), \
             patch.object(oc, "prepare_operation_context", return_value={"status": "ready"}) as prepare:
            for _ in range(2):
                result = ep.prepare_operation_with_native_sync(fixture.fixture.root, **self.arguments)
                self.assertTrue(result["prepare_completed"], result)
                self.assertFalse(result["native_sync"]["writes_performed"])
            self.assertEqual(prepare.call_count, 2)  # Prepare keeps its own existing issuance semantics.
        self.assertEqual(fixture.fixture.path.read_bytes(), before)


class OperationPrepareFastPathTests(unittest.TestCase):
    run_cli = OperationPrepareSyncTests.run_cli

    def setUp(self):
        from types import SimpleNamespace
        from project_orrery_core import workstream_relation_capture as relations
        OperationPrepareSyncTests.setUp(self)
        self.enterContext(patch('socket.socket', side_effect=AssertionError('pure test attempted network')))
        self.identity.update(is_primary=False, worktree_path=str(self.root), member_id='actor', host_id='host')
        self.session.update(self.identity)
        self.session.update(project_mode='personal', active_host_id='host', observability='local',
            workstream_id='task-one', lifecycle_phase='implementing', runtime_condition='active',
            platform_session={'adapter': 'fixture', 'session_id': 'bound'}, scope_fingerprint='f' * 64,
            scope_observation={'scope_revision': 7, 'scope_fingerprint': 'f' * 64}, findings=[])
        self.status['session']['state'] = 'current'
        self.part = dict(status='current', participant_effect='workstream-peer', event=dict(
            participant_kind='workstream', workstream_role='primary', worktree_id=self.identity['worktree_id'],
            workstream_id='task-one', claim_state='active', participation_state='active'))
        self.observe = self.enterContext(patch.object(c, 'inspect_worktree_status', return_value=self.status))
        self.config = self.enterContext(patch.object(c, 'load_collaboration_config', return_value=SimpleNamespace(project_mode='personal')))
        self.part_reader = self.enterContext(patch.object(p, 'inspect_participation_identity', return_value=self.part))
        self.dependencies = self.enterContext(patch.object(relations, 'relation_gate_eligibility', return_value={'eligible': True}))
        self.sync = self.enterContext(patch.object(ep, 'sync_local_execution', return_value=self.synced))
        self.prepared = {'status': 'ready', 'context': object(), 'execution_capability': False,
                         'source_write_authority': 'not-granted'}
        self.original_prepare = oc.prepare_operation_context
        self.prepare = self.enterContext(patch.object(oc, 'prepare_operation_context', return_value=self.prepared))
        self.enterContext(patch.object(c, 'inspect_worktree_overlap', side_effect=AssertionError('redundant overlap before prepare')))

    def run_prepare(self):
        return ep.prepare_operation_with_native_sync(self.root, **self.arguments)

    def fallback_refused(self):
        self.sync.return_value = {'status': 'refused', 'local_work_allowed': False, 'writes_performed': False}
        self.sync.reset_mock()
        result = self.run_prepare()
        self.sync.assert_called_once()
        self.prepare.assert_not_called()
        self.assertFalse(result['prepare_attempted'])

    def test_current_state_skips_sync_but_runs_complete_prepare_once(self):
        before = copy.deepcopy(self.status)
        result = self.run_prepare()
        self.sync.assert_not_called()
        self.observe.assert_called_once_with(self.root)
        self.prepare.assert_called_once_with(**self.arguments, project_root=self.root, mode='write')
        self.assertIs(result['context'], self.prepared['context'])
        self.assertEqual(result['native_sync']['status'], 'not-needed')
        self.assertFalse(result['native_sync']['performed'])
        self.assertFalse(result['native_sync']['writes_performed'])
        self.assertFalse(result['native_sync']['local_work_allowed'])
        self.assertEqual(result['native_sync']['steps_completed'], [])
        self.assertFalse(result['execution_capability'])
        self.assertEqual(result['source_write_authority'], 'not-granted')
        self.assertEqual(self.status, before)

    def test_repeated_calls_reobserve_and_prepare_without_reusing_authority(self):
        for _ in range(2):
            self.assertTrue(self.run_prepare()['prepare_completed'])
        self.assertEqual(self.observe.call_count, 2)
        self.assertEqual(self.part_reader.call_count, 2)
        self.assertEqual(self.dependencies.call_count, 2)
        self.assertEqual(self.prepare.call_count, 2)
        self.sync.assert_not_called()

    def test_stale_state_syncs_once_then_prepares_once(self):
        self.status['session']['state'] = 'stale'
        result = self.run_prepare()
        self.sync.assert_called_once()
        self.prepare.assert_called_once()
        self.part_reader.assert_not_called()
        self.assertEqual(result['native_sync'], self.synced)

    def test_stale_or_wrong_participation_never_selects_fast_path(self):
        original = copy.deepcopy(self.part)
        for key, value in (('status', 'unknown'), ('participant_effect', 'auxiliary-folded')):
            self.part[key] = value
            self.fallback_refused()
            self.part.clear()
            self.part.update(copy.deepcopy(original))
        for key, value in (('participant_kind', 'operational'), ('workstream_role', 'auxiliary'),
                           ('worktree_id', 'foreign'), ('workstream_id', 'foreign'),
                           ('claim_state', 'released'), ('participation_state', 'retired')):
            self.part['event'][key] = value
            self.fallback_refused()
            self.part.clear()
            self.part.update(copy.deepcopy(original))

    def test_scope_revision_fingerprint_and_unadmitted_gates_keep_sync_path(self):
        original = copy.deepcopy(self.session)
        mutations = [dict(scope_fingerprint=None), dict(scope_fingerprint='e' * 64),
            dict(scope_observation={}), dict(scope_revision=8),
            dict(last_scope_expansion={'level': 'l2', 'decision': 'blocked'}),
            dict(findings=[{'kind': 'unknown', 'severity': 'l2', 'disposition': 'open'}]),
            dict(findings=[{'kind': 'direct', 'severity': 'l3', 'disposition': 'open'}]),
            dict(findings=[{'kind': 'authority', 'severity': 'l2', 'disposition': 'acknowledged',
                            'acknowledgements': [{'member_id': 'actor'}]}])]
        for mutation in mutations:
            self.session.update(mutation)
            self.fallback_refused()
            self.session.clear()
            self.session.update(copy.deepcopy(original))

    def test_owner_lifecycle_binding_and_identity_conditions_not_bypassed(self):
        original = copy.deepcopy(self.session)
        for key, value in (('project_mode', 'team'), ('member_id', 'foreign'), ('host_id', 'foreign'),
                           ('active_host_id', 'foreign'), ('observability', 'unavailable'),
                           ('runtime_condition', 'paused'), ('lifecycle_phase', 'integrated'),
                           ('platform_session', None), ('head', 'e' * 40)):
            self.session[key] = value
            self.fallback_refused()
            self.session.clear()
            self.session.update(copy.deepcopy(original))
        self.identity['is_primary'] = True
        self.fallback_refused()
        self.identity['is_primary'] = False
        self.identity['worktree_path'] = str(self.root.parent)
        self.fallback_refused()

    def test_dependency_gate_is_retained_not_replaced_by_prepare(self):
        self.dependencies.return_value = {'eligible': False}
        self.fallback_refused()
        self.dependencies.assert_called_once_with(self.root, source_workstream_id='task-one', required_for='implementation')

    def test_observation_failure_does_not_sync_or_prepare(self):
        for seam in (self.config, self.part_reader, self.dependencies):
            seam.side_effect = OSError('unavailable local evidence')
            result = self.run_prepare()
            self.assertEqual(result['status'], 'needs-revalidation')
            self.assertFalse(result['prepare_attempted'])
            self.assertFalse(result['native_sync']['writes_performed'])
            self.sync.assert_not_called()
            self.prepare.assert_not_called()
            seam.side_effect = None

    def test_prepare_drift_rejection_and_unknown_outcome_do_not_retry_or_sync(self):
        for error in (oc.NeedsRevalidation('changed since observation'), oc.OperationError('grant revoked'),
                      OSError('receipt unavailable')):
            self.prepare.reset_mock()
            self.prepare.side_effect = error
            result = self.run_prepare()
            self.prepare.assert_called_once()
            self.sync.assert_not_called()
            self.assertFalse(result['prepare_completed'])
            self.assertFalse(result['automatic_retry_allowed'])
            self.assertNotIn('context', result)
        self.prepare.side_effect = None
        for status in ('rejected', 'needs-revalidation', 'indeterminate'):
            self.prepare.reset_mock()
            self.prepare.return_value = {'status': status, 'writes_performed': None}
            result = self.run_prepare()
            self.assertEqual(result['status'], status)
            self.assertFalse(result['prepare_completed'])
            self.prepare.assert_called_once()
            self.sync.assert_not_called()

    def test_cli_explicit_sync_reports_not_needed_and_strips_context(self):
        code, result = self.run_cli(['prepare', '--sync-native', '--project', str(self.root),
            '--policy-path', 'docs/policy.md', '--grant-id', 'grant-one', '--actor-ref', 'actor', '--host-ref', 'host'])
        self.assertEqual(code, 0)
        self.assertEqual(result['native_sync']['status'], 'not-needed')
        self.assertNotIn('context', result)
        self.sync.assert_not_called()
        self.prepare.assert_called_once()

    def test_actual_prepare_does_not_reuse_fast_path_authority(self):
        from project_orrery_core import local_operation_adapter as local
        changed = copy.deepcopy(self.status)
        changed['session']['state'] = 'stale'
        self.observe.side_effect = [self.status, changed]
        self.prepare.side_effect = self.original_prepare
        with patch.object(local, '_layout', return_value=(self.root, self.root / '.git')), \
             patch.object(local, '_coordination_inputs', return_value=[]), \
             patch.object(local, '_anchor', side_effect=oc.NeedsRevalidation('needs-revalidation: explicit authority anchor unavailable')), \
             patch.object(local, '_issue_context', side_effect=AssertionError('stale issuance')):
            result = self.run_prepare()
        self.assertEqual(self.observe.call_count, 2)
        self.assertEqual(result['status'], 'needs-revalidation')
        # Operation-specific admission now resolves authority first, since a
        # stale source observation may still permit an exact historical record.
        # Missing authority still refuses; fast-path observation is not a grant.
        self.assertIn('explicit authority anchor unavailable', result['reason'])
        self.assertEqual(result['native_sync']['status'], 'not-needed')
        self.assertFalse(result['prepare_completed'])
        self.sync.assert_not_called()
        self.prepare.assert_called_once()


class OperationPrepareRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.fixture = OperationPrepareSyncTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.checkpoint = {'scope_session_version': '1' * 64, 'backup_digest': '2' * 64,
                           'participation_revision': 4}
        self.original = {'expected_session_version': '3' * 64, 'expected_scope_revision': 6,
            'expected_identity': {k: self.fixture.identity[k] for k in c._SESSION_IDENTITY_FIELDS},
            'reason': 'Original authorized local intent'}
        self.recovery = {'original_conditions': self.original, 'resume': self.checkpoint}
        self.enterContext(patch.object(c, 'inspect_worktree_status', return_value=self.fixture.status))
        self.prepare = self.enterContext(patch.object(oc, 'prepare_operation_context', return_value={'status': 'ready'}))

    def run_prepare(self, recovery):
        return ep.prepare_operation_with_native_sync(self.fixture.root, **self.fixture.arguments,
                                                     native_recovery=recovery)

    def test_checkpoint_passes_original_conditions_without_fast_path(self):
        with patch.object(ep, '_native_sync_unnecessary', side_effect=AssertionError('checkpoint bypass')), \
             patch.object(ep, 'sync_local_execution', return_value=self.fixture.synced) as sync:
            result = self.run_prepare(self.recovery)
        sync.assert_called_once_with(self.fixture.root, **self.original, apply=True, resume=self.checkpoint)
        self.assertTrue(result['prepare_completed'])
        self.assertEqual(result['native_recovery']['original_conditions'], self.original)
        self.prepare.assert_called_once()

    def test_bad_checkpoint_or_foreign_target_never_calls_writer(self):
        for value in ({}, {'owner': True}, {**self.recovery, 'resume': None},
                      {**self.recovery, 'original_conditions': {**self.original, 'owner': True}},
                      {**self.recovery, 'original_conditions': {**self.original, 'expected_identity': {}}}):
            with self.subTest(value=value), patch.object(ep, 'sync_local_execution', side_effect=AssertionError('bad recovery')):
                self.assertFalse(self.run_prepare(value)['prepare_attempted'])
        self.prepare.assert_not_called()

    def test_native_backup_refusal_preserved_and_no_automatic_replay(self):
        outcome = {'status': 'refused', 'writes_performed': False, 'local_work_allowed': False,
                   'reason_codes': ['resume no longer matches original intent']}
        with patch.object(ep, 'sync_local_execution', return_value=outcome) as sync:
            result = self.run_prepare(self.recovery)
        self.assertEqual(result['native_sync'], outcome)
        sync.assert_called_once()
        self.prepare.assert_not_called()

    def test_partial_receipt_preserves_original_checkpoint_for_next_call(self):
        outcome = {**self.fixture.synced, 'status': 'partial', 'local_work_allowed': False,
                   'resume': self.checkpoint, 'steps_completed': ['scope']}
        with patch.object(ep, 'sync_local_execution', return_value=outcome) as sync:
            result = self.run_prepare(self.recovery)
        self.assertEqual(result['native_recovery'], self.recovery)
        self.assertFalse(result['prepare_attempted'])
        sync.assert_called_once()


class NativeOperationPrepareSyncTests(unittest.TestCase):
    def test_valid_grant_sync_prepare_ready_and_original_reader(self):
        import time
        from tests.test_local_operation_adapter import LocalProject
        from project_orrery_core.local_operation_adapter import resume_local_context
        native_popen, calls, phase_counts = subprocess.Popen, [], {}
        started = time.monotonic()
        phase = "fixture"
        def counted(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError(f"native success 500-process budget exceeded during {phase}")
            calls.append(args[0])
            phase_counts[phase] = phase_counts.get(phase, 0) + 1
            return native_popen(*args, **kwargs)
        environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        environment.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_COUNT="2", GIT_CONFIG_KEY_0="core.hooksPath", GIT_CONFIG_VALUE_0="",
            GIT_CONFIG_KEY_1="init.templateDir", GIT_CONFIG_VALUE_1="")
        with patch.dict(os.environ, environment, clear=True), patch("subprocess.Popen", side_effect=counted), \
             patch('socket.socket', side_effect=AssertionError('native fixture attempted network')):
            project = None
            try:
                project = LocalProject(admit=False)
                phase = "linked-target-and-author-grant"
                primary = project.root
                target = project.fixture.root / "prepared-worker"
                project.git("worktree", "add", "-b", "codex/prepared-worker", str(target), "HEAD")
                # Independent temporary author update, not a user grant or a
                # substituted native gate. The initial explicit L2 below yields 2.
                project.grant.update(member_id="local-owner", host_id="local-host", scope_revision=2)
                project.author_update()
                phase = "initial-native-admission"
                c.write_workstream_session(target, workstream_id="task-one", primary_subsystem_id="project-structure",
                    expected_writes=["feature.txt"], governing_docs=[project.plan_path], lifecycle_phase="implementing",
                    platform_session={"adapter": "codex", "session_id": "temporary-native-binding"})
                initial = c.refresh_workstream_scope(target, confirm_l2=True,
                    reason="Explicit temporary fixture authority and approved scope")
                self.assertTrue(initial["local_work_allowed"], initial)
                self.assertEqual(initial["findings"], [])
                self.assertEqual(initial["session"]["scope_revision"], project.grant["scope_revision"])
                p.declare_worktree_participation(target, participant_kind="workstream", workstream_id="task-one",
                                                workstream_role="primary")
                session_path = Path(initial["session_path"])
                before = session_path.read_bytes()
                phase = "actual-current-prepare"
                with patch.object(ep, 'sync_local_execution', side_effect=AssertionError('redundant sync')) as sync, \
                     patch.object(oc, 'prepare_operation_context', wraps=oc.prepare_operation_context) as prepare, \
                     patch.object(c, 'inspect_worktree_overlap', wraps=c.inspect_worktree_overlap) as overlap:
                    result = ep.prepare_operation_with_native_sync(target, policy_path=project.policy_path,
                        grant_id="grant-one", actor_ref="local-owner", host_ref="local-host")
                sync.assert_not_called()
                prepare.assert_called_once()
                overlap.assert_called_once()  # Full prepare keeps its real overlap; no duplicate sync scans.
                self.assertEqual(result["native_sync"]["status"], "not-needed", result)
                self.assertFalse(result["native_sync"]["performed"])
                self.assertFalse(result["native_sync"]["writes_performed"])
                self.assertFalse(result["native_sync"]["local_work_allowed"])
                self.assertEqual(result["status"], "ready", result)
                self.assertTrue(result["prepare_completed"])
                self.assertEqual(session_path.read_bytes(), before)
                descriptor = result["descriptor"]
                self.assertEqual(descriptor["mode"], "write")
                self.assertFalse(result["execution_capability"])
                self.assertTrue((primary / ".git/orrery/operation-issuer-v1/issuer.key").is_file())
                phase = "original-reader"
                count_before_read = len(calls)
                restored = resume_local_context(target, descriptor["context_id"])
                state = oc.require_context(restored)
                self.assertEqual(state["record"], descriptor)
                self.assertEqual(len(calls), count_before_read)
            finally:
                if project is not None:
                    project.close()
                print("native success subprocesses:", len(calls), "phases:", phase_counts,
                      "elapsed_seconds:", round(time.monotonic() - started, 3), flush=True)

    def test_sync_then_real_prepare_refusal_keeps_native_maintenance(self):
        native_popen, calls = subprocess.Popen, []
        def counted(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError("native prepare composition 500-process total budget exceeded")
            calls.append(args[0])
            return native_popen(*args, **kwargs)
        environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        environment.update(GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
            GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid",
            GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        def git(directory, *args):
            return subprocess.run(["git", "-C", str(directory), *args], check=True, capture_output=True,
                text=True, timeout=15, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        with tempfile.TemporaryDirectory(prefix="orrery-native-prepare-sync-") as temporary, \
             patch.dict(os.environ, environment, clear=True), patch("subprocess.Popen", side_effect=counted):
            root, target = Path(temporary) / "project", Path(temporary) / "worker"
            root.mkdir()
            git(root, "-c", "init.templateDir=", "init", "-q", "-b", "main")
            (root / ".project-orrery.json").write_text('{"name":"fixture","manifest_format":1}', encoding="utf-8")
            (root / "docs/state").mkdir(parents=True)
            (root / "tests").mkdir()
            (root / "tests/task.py").write_text("# fixture\n", encoding="utf-8")
            (root / "docs/plan.md").write_text("# Fixture scope\n", encoding="utf-8")
            (root / "docs/state/test-coverage.md").write_text("# Fixture state\n", encoding="utf-8")
            (root / "AGENTS.md").write_text("# Fixture\n\n## tests\n\n**ID**: `test-coverage`\n\n"
                "**Truth**: `tests/`.\n\n**Dig**: [State](docs/state/test-coverage.md).\n", encoding="utf-8")
            git(root, "add", ".")
            git(root, "-c", "core.hooksPath=", "commit", "-qm", "fixture authority")
            git(root, "worktree", "add", "-b", "codex/worker", str(target), "main")
            c.write_workstream_session(target, workstream_id="fixture-task", primary_subsystem_id="test-coverage",
                expected_writes=["tests/task.py"], governing_docs=["docs/plan.md"], lifecycle_phase="implementing")
            p.declare_worktree_participation(target, participant_kind="workstream", workstream_id="fixture-task", workstream_role="primary")
            self.assertTrue(c.refresh_workstream_scope(target)["local_work_allowed"])
            old = c.attach_platform_session(target, adapter_manifest=ROOT / "adapters/codex/adapter-manifest.json",
                                            platform_session_id="fixture-binding")["session"]
            (target / "tests/task.py").write_text("# authorized fixture dirty change\n", encoding="utf-8")
            result = ep.prepare_operation_with_native_sync(target, policy_path="docs/policy.md",
                grant_id="not-issued", actor_ref="local-owner", host_ref="local-host")
            self.assertEqual(result["native_sync"]["status"], "synchronized", result)
            self.assertTrue(result["native_sync"]["writes_performed"])
            self.assertEqual(result["native_sync"]["steps_completed"], ["scope", "participation", "fresh"])
            self.assertTrue(result["prepare_attempted"])
            self.assertFalse(result["prepare_completed"])
            self.assertNotIn("context", result)
            self.assertIn(result["status"], {"rejected", "needs-revalidation"})
            session = json.loads(c.worktree_session_path(target).read_bytes())
            self.assertEqual(session["scope_revision"], old["scope_revision"] + 1)
            for key in ("expected_writes", "platform_session", "lifecycle_phase", "finding_history"):
                self.assertEqual(session.get(key), old.get(key))
            self.assertFalse((root / ".git/orrery/operation-issuer-v1/issuer.key").exists())
        print("native prepare composition total subprocesses:", len(calls), flush=True)


if __name__ == "__main__":
    unittest.main()
