from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "packages/project-orrery-core/src"
sys.path.insert(0, str(CORE))

from project_orrery_core.local_operation_adapter import _LocalIssuer
from project_orrery_core.operation_context import OperationError
from project_orrery_core import collaboration as c, operation_context as oc, task_operations as op
from project_orrery_core.worktree_participation import declare_worktree_participation
from project_orrery_core.local_operation_adapter import prepare_local_context, resume_local_context
from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture
from tests import test_metadata_sync_concurrency as peer_fixtures


class NativeSessionReadCompatibilityTests(unittest.TestCase):
    def setUp(self):
        from project_orrery_core import local_operation_adapter as local
        self.local = local
        self.enterContext(mock.patch('subprocess.Popen', side_effect=AssertionError('no processes')))
        self.enterContext(mock.patch('socket.socket', side_effect=AssertionError('no network')))
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.path = self.root / 'orrery/worktree.json'
        self.path.parent.mkdir()
        self.record = dict(schema_version=1, contract_type='workstream-session', project_mode='personal',
            workstream_id='task', worktree_id='tree', member_id='owner', host_id='host', active_host_id='host',
            branch='refs/heads/task', head='a' * 40, integration_ref='refs/heads/main', integration_oid='a' * 40,
            merge_base='a' * 40, lifecycle_phase='implementing', runtime_condition='active', scope_revision=1,
            primary_subsystem_id='core', affected_subsystem_ids=[], expected_writes=[], governing_docs=[],
            validation_surfaces=[], visibility='worktree-local', observability='local', captured_at='2026-09-10T00:00:00Z')
        c.validate_collaboration_contract(self.record)

    def write(self, value=None, size=None):
        raw = json.dumps(self.record if value is None else value).encode()
        if size is not None:
            raw += b' ' * (size - len(raw))
        self.path.write_bytes(raw)
        return raw

    def test_large_native_record_and_exact_one_mib_preserve_bytes(self):
        self.record['expected_writes'] = ['docs/' + str(i) + '-' + 'x' * 100 for i in range(1600)]
        for size in (220000, 1024 * 1024):
            with self.subTest(size=size):
                raw = self.write(size=size)
                self.assertEqual(self.local._read_native_session(self.path), self.record)
                self.assertEqual(self.path.read_bytes(), raw)
                with self.assertRaises(OperationError): oc.read_json(self.path)
        self.assertEqual(oc.MAX_BYTES, 128 * 1024)

    def test_over_one_mib_refused_without_truncating(self):
        raw = self.write(size=1024 * 1024 + 1)
        with self.assertRaises(OperationError): self.local._read_native_session(self.path)
        self.assertEqual(self.path.read_bytes(), raw)

    def test_malformed_duplicate_wrong_type_and_invalid_schema_refused(self):
        for value in ([], {}, {**self.record, 'contract_type': 'other'},
                      {**self.record, 'scope_revision': 0}, {**self.record, 'unexpected': True}):
            self.write(value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.local._read_native_session(self.path)
        for raw in (b'{', b'{"contract_type":"workstream-session","contract_type":"workstream-session"}', b'\xff'):
            self.path.write_bytes(raw)
            with self.assertRaises(ValueError): self.local._read_native_session(self.path)

    def test_wrong_path_directory_and_changed_file_identity_refused(self):
        self.write()
        with self.assertRaises(ValueError): self.local._read_native_session(self.root / 'other.json')
        folder = self.root / 'nested/orrery/worktree.json'
        folder.mkdir(parents=True)
        with self.assertRaises(ValueError): self.local._read_native_session(folder)
        original = os.stat(self.path)
        from types import SimpleNamespace
        changed = SimpleNamespace(st_dev=original.st_dev, st_ino=original.st_ino + 1,
                                  st_size=original.st_size, st_mtime_ns=original.st_mtime_ns)
        with mock.patch.object(self.local.os, 'fstat', return_value=changed), self.assertRaises(ValueError):
            self.local._read_native_session(self.path)

    def test_reparse_file_rejected(self):
        self.write()
        real_lstat = Path.lstat
        from types import SimpleNamespace
        def reparse(path, *args, **kwargs):
            info = real_lstat(path, *args, **kwargs)
            if path == self.path:
                return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=1024)
            return info
        with mock.patch.object(Path, 'lstat', reparse), self.assertRaises(ValueError):
            self.local._read_native_session(self.path)

    def test_coordination_collection_uses_native_contract_without_git(self):
        self.write(size=220000)
        with mock.patch.object(self.local, '_members', return_value=[(self.root, self.root)]), \
             mock.patch.object(self.local, '_input_hash', return_value='a' * 64):
            inputs = self.local._coordination_inputs(self.root, self.root)
        self.assertIn('git/orrery/worktree.json', {item['ref'] for item in inputs})

    def test_native_fingerprint_keeps_exact_bytes_and_native_limit(self):
        import hashlib
        raw = self.write(size=220000)
        self.assertEqual(self.local._input_hash(self.root, self.root, 'git/orrery/worktree.json'),
                         hashlib.sha256(raw).hexdigest())
        self.write(size=1024 * 1024 + 1)
        with self.assertRaises(ValueError):
            self.local._input_hash(self.root, self.root, 'git/orrery/worktree.json')


class RecordingPeerAdmissionTests(unittest.TestCase):
    """Pure adapter seams; not a substitute for native collector verification."""
    class ReachedAuthorCheck(Exception):
        pass

    def setUp(self):
        from project_orrery_core import local_operation_adapter as local, worktree_participation as p
        self.local, self.p = local, p
        self.native_collector = c.inspect_worktree_overlap
        self.native_participation = p.inspect_participation_identity
        self.enterContext(mock.patch('subprocess.Popen', side_effect=AssertionError('no processes')))
        self.enterContext(mock.patch('socket.socket', side_effect=AssertionError('no network')))
        self.temp = self.enterContext(tempfile.TemporaryDirectory(prefix='orrery-recording-peer-'))
        self.root = Path(self.temp) / 'worker'
        self.common = Path(self.temp) / '.git'
        peer_dir = self.common / 'worktrees/peer'
        import hashlib
        self.peer_id = 'local-' + hashlib.sha256(c._normalized_path(peer_dir).encode()).hexdigest()[:24]
        self.identity = dict(worktree_id='executor', head='b' * 40, integration_oid='b' * 40,
                             integration_ref='refs/heads/main')
        self.scope = dict(worktree_id='executor', workstream_id='own', scope_fingerprint='c' * 64)
        self.session = dict(workstream_id='own', scope_revision=1, scope_fingerprint='c' * 64,
                            runtime_condition='active', lifecycle_phase='implementing', findings=[])
        self.status = dict(identity=self.identity, session=dict(state='current', record=self.session))
        self.evidence = dict(status='available', use='peer-conflict-observation-only', execution_authority=False,
            session_state='stale', stale_reasons=['integration-oid-changed'], old_integration_oid='a' * 40,
            observed_integration_oid='b' * 40)
        self.row = dict(worktree_id=self.peer_id, status='unknown', participant_effect='unknown-safety-participant',
            conflict_observation=self.evidence, source_links=['git-private:worktree-participation:peer:1'],
            findings=[dict(code='workstream-participation-session-unavailable', severity='blocking-unknown', reason_codes=[])])
        self.overlap = dict(current_scope=self.scope, scopes=[self.scope, dict(worktree_id=self.peer_id,
            workstream_id='peer', integration_oid='b' * 40, integration_ref='refs/heads/main')],
            participation_diagnostics=[self.row], unavailable_peers=[], findings=[], inherited_frozen_ancestor_ids=[])
        self.enterContext(mock.patch.object(local, '_layout', return_value=(self.root, self.common)))
        self.enterContext(mock.patch.object(local, '_coordination_inputs', return_value=[]))
        self.enterContext(mock.patch.object(local, '_members', return_value=[(self.root, self.common / 'worktrees/own'),
                                                                          (Path(self.temp) / 'peer', peer_dir)]))
        self.enterContext(mock.patch.object(c, 'inspect_worktree_status', return_value=self.status))
        self.collect = self.enterContext(mock.patch.object(c, 'inspect_worktree_overlap', return_value=self.overlap))
        self.enterContext(mock.patch.object(c, '_scope_refresh_findings', side_effect=lambda findings, **k: findings))
        self.expansion = self.enterContext(mock.patch.object(c, 'evaluate_scope_expansion', return_value={'allowed': True}))
        self.participation = self.enterContext(mock.patch.object(p, 'inspect_participation_identity', return_value={
            'status': 'current', 'participant_effect': 'workstream-peer'}))
        self.author = self.enterContext(mock.patch.object(local, '_anchor', side_effect=self.ReachedAuthorCheck))
        self.issue = self.enterContext(mock.patch.object(local, '_issue_context', side_effect=AssertionError('no issuance')))

    def prepare(self):
        return self.local._source_recording_admission(self.root, self.common, self.status)

    def admitted(self):
        scope, overlap, _ = self.prepare()
        self.assertEqual(scope, self.scope)
        self.assertEqual(overlap, self.overlap)
        self.author.assert_not_called()
        self.issue.assert_not_called()

    def refused(self, reason='fresh native overlap'):
        with self.assertRaisesRegex(oc.NeedsRevalidation, reason):
            self.prepare()
        self.author.assert_not_called()
        self.issue.assert_not_called()

    def test_current_peer_remains_compatible(self):
        self.row.update(status='current', participant_effect='workstream-peer', findings=[])
        self.row.pop('conflict_observation')
        self.admitted()

    def test_observation_is_used_only_from_native_collect_call_and_not_mutated(self):
        before = copy.deepcopy(self.overlap)
        self.admitted()
        self.collect.assert_called_once_with(self.root, peer_scopes=[])
        self.assertEqual(self.overlap, before)
        self.assertEqual(self.row['status'], 'unknown')
        self.assertIs(self.evidence['execution_authority'], False)

    def test_missing_duplicate_and_foreign_diagnostics_refused(self):
        for rows in ([], [self.row, self.row], [{**self.row, 'worktree_id': 'foreign'}]):
            with self.subTest(rows=len(rows)):
                self.overlap['participation_diagnostics'] = rows
                self.refused()

    def test_malformed_inventory_is_not_an_empty_valid_inventory(self):
        original = copy.deepcopy(self.overlap)
        for key in ('participation_diagnostics', 'scopes', 'unavailable_peers'):
            for value in (None, False, {}):
                self.overlap.clear()
                self.overlap.update(copy.deepcopy(original))
                self.overlap[key] = value
                self.refused()

    def test_absent_boolean_incomplete_or_wrong_purpose_evidence_refused(self):
        variants = [None, True, {}, {'status': 'available'},
                    *[{**self.evidence, key: value} for key, value in (
                        ('status', 'unknown'), ('use', 'execution'), ('execution_authority', True),
                        ('execution_authority', 0), ('session_state', 'current'),
                        ('stale_reasons', ['head-changed']), ('old_integration_oid', 'b' * 40),
                        ('old_integration_oid', 'not-an-oid'), ('observed_integration_oid', 'd' * 40))]]
        for value in variants:
            with self.subTest(evidence=value):
                self.row['conflict_observation'] = value
                self.refused()

    def test_unavailable_or_raced_scope_cannot_be_hidden_by_evidence(self):
        self.overlap['unavailable_peers'] = [{'reason': 'local-worktree-scope-unavailable'}]
        self.refused()
        self.overlap['unavailable_peers'] = []
        scopes = copy.deepcopy(self.overlap['scopes'])
        for variant in ([self.scope], scopes + [scopes[1]],
                        [self.scope, {**scopes[1], 'integration_oid': 'd' * 40}],
                        [self.scope, {**scopes[1], 'integration_ref': 'refs/heads/foreign'}],
                        [self.scope, {**scopes[1], 'workstream_id': 'own'}]):
            self.overlap['scopes'] = variant
            self.refused()

    def test_wrong_diagnostic_provenance_and_role_refused(self):
        original = copy.deepcopy(self.row)
        for key, value in (('status', 'stale'), ('participant_effect', 'operational-non-workstream'),
                           ('source_links', []), ('source_links', ['caller:assertion']), ('findings', []),
                           ('findings', [dict(code='participation-identity-stale')])):
            self.row.clear()
            self.row.update(copy.deepcopy(original))
            self.row[key] = value
            self.refused()

    def test_archived_parent_cannot_change_observation_purpose(self):
        self.evidence['archived_parent'] = {'use': 'execution', 'execution_authority': False}
        self.refused()
        self.evidence['archived_parent'] = {'use': 'peer-conflict-observation-only', 'execution_authority': True}
        self.refused()

    def test_real_conflict_or_expansion_block_remains_rejected(self):
        for finding in ({'kind': 'unknown'}, {'kind': 'direct', 'severity': 'l3', 'review_ready_blocked': True},
                        {'kind': 'direct', 'review_ready_blocked': False}, {'severity': 'l3', 'review_ready_blocked': False},
                        {'kind': 'authority', 'severity': 'l2', 'review_ready_blocked': True}):
            self.overlap['findings'] = [finding]
            self.refused()
        self.overlap['findings'] = []
        self.expansion.return_value = {'allowed': False}
        self.refused()

    def test_stale_executor_is_not_admitted_by_peer_evidence(self):
        self.status['session']['state'] = 'stale'
        self.refused('current Workstream session')
        self.collect.assert_not_called()

    def test_executor_participation_role_and_scope_still_required(self):
        for value in ({'status': 'unknown', 'participant_effect': 'workstream-peer'},
                      {'status': 'current', 'participant_effect': 'auxiliary-folded'}):
            self.participation.return_value = value
            self.refused('participation or Scope')
        self.participation.return_value = {'status': 'current', 'participant_effect': 'workstream-peer'}
        self.session['last_scope_expansion'] = {'level': 'l2', 'decision': 'blocked'}
        self.refused('participation or Scope')
        self.session.pop('last_scope_expansion')
        self.session['scope_fingerprint'] = 'different'
        self.refused('participation or Scope')

    def test_executor_runtime_and_lifecycle_still_required(self):
        self.session['runtime_condition'] = 'paused'
        self.refused('participation or Scope')

        self.session['runtime_condition'] = 'active'
        self.session['lifecycle_phase'] = 'closed'
        self.refused('participation or Scope')

    def test_new_delivery_stale_session_still_refused(self):
        self.status['session']['state'] = 'stale'
        self.refused('current Workstream session required')

    def test_primary_unknown_still_blocks_before_peer_observation(self):
        self.participation.return_value = {'status': 'unknown'}
        with mock.patch.object(self.local.os.path, 'lexists', return_value=True):
            self.refused('primary participation unknown')
        self.collect.assert_not_called()

    def test_caller_cannot_supply_observation_json(self):
        with self.assertRaises(TypeError):
            prepare_local_context(self.root, policy_path='docs/policy.md', grant_id='grant', actor_ref='owner',
                                  host_ref='host', overlap=self.overlap)
        self.issue.assert_not_called()

    def test_real_core_collector_evidence_is_consumable_without_git(self):
        fixture = peer_fixtures.PeerConflictObservationTests()
        self.addCleanup(fixture.doCleanups)
        self.enterContext(mock.patch.object(self.p, 'inspect_participation_identity', self.native_participation))
        fixture.setUp()
        fixture.collector = self.native_collector
        result = fixture.collect(disjoint=True)
        self.assertEqual(result['participation_diagnostics'][0]['status'], 'unknown')
        self.assertEqual(result['participation_diagnostics'][0]['conflict_observation']['status'], 'available')
        before = copy.deepcopy(result)
        expected = {row['worktree_id'] for row in result['participation_diagnostics']}
        self.assertTrue(self.local._recording_peers_admitted(result, expected, fixture.observer))
        self.assertEqual(result, before)
        raced = fixture.collect(disjoint=True, race='identity')
        self.assertFalse(self.local._recording_peers_admitted(raced, expected, fixture.observer))

    def test_real_archived_parent_collector_evidence_is_consumable(self):
        fixture = peer_fixtures.ArchivedParentConflictObservationTests()
        self.addCleanup(fixture.doCleanups)
        self.enterContext(mock.patch.object(self.p, 'inspect_participation_identity', self.native_participation))
        fixture.setUp()
        fixture.collector = self.native_collector
        result = fixture.collect(disjoint=True)
        evidence = result['participation_diagnostics'][0]['conflict_observation']
        self.assertEqual(evidence['archived_parent']['use'], 'peer-conflict-observation-only')
        expected = {row['worktree_id'] for row in result['participation_diagnostics']}
        self.assertTrue(self.local._recording_peers_admitted(result, expected, fixture.observer))


class LocalProject:
    """Author-controlled disposable repository, using the real local adapter."""
    def __init__(self, *, admit=True):
        self.fixture = CollaborationGitFixture()
        self.root = self.fixture.clone
        self.policy_path = "docs/operation-authorizations.md"
        self.plan_path = "docs/plan.md"
        self.write(self.plan_path, '<a id="package-a"></a>\n### Package A\n\nPackage ID: package-a\nPurpose: Build the bounded feature\n')
        self.write("docs/decision.md", "# Accepted temporary-project policy\n")
        self.commit("Plan and decision")
        self.version = self.git("rev-parse", "HEAD").strip()
        self.coverage = [{"plan_id": "plan-one", "package_id": "package-a", "scope_ref": "scope-a",
                          "delivery_ref": "delivery:one", "version": self.version}]
        self.validation = {"delivery_ref": "delivery:one", "head_oid": self.version, "coverage": self.coverage, "result": "passed"}
        self.write("docs/validation-input.json", json.dumps(self.validation))
        self.grant = {"grant_id": "grant-one", "revision": 1, "status": "active", "actor_kind": "project-authorized-agent",
            "member_id": "agent-one", "host_id": "host-one", "workstream_id": "task-one", "platform_session_ref": None,
            "plan_id": "plan-one", "package_id": "package-a", "registry_revision": 1, "plan_sha": self.version,
            "plan_path": self.plan_path, "anchor": "package-a", "scope_ref": "scope-a", "scope_revision": 1,
            "permitted_operation_kinds": ["bind", "delivery", "technical-review", "feedback", "rework", "acceptance-carry-forward", "close", "reopen"],
            "required_scope_refs": ["scope-a"], "review_policy_ref": "docs/review-policy.md#review-policy",
            "input_source_refs": ["docs/validation-input.json"]}
        self.policy = {"schema_version": 1, "contract_type": "task-operation-authorization", "policy_id": "local-policy", "revision": 1,
            "status": "active", "project_ref": "project-orrery", "decision_ref": "docs/decision.md", "decision_sha": self.version, "grants": [self.grant]}
        self.review = {"schema_version": 1, "contract_type": "task-operation-review-policy", "policy_id": "review-policy", "revision": 1,
            **{k: self.grant[k] for k in ("plan_id", "package_id", "plan_sha", "plan_path", "anchor")}, "mode": "not-required", "mappings": []}
        self.author_documents()
        self.commit("Explicit temporary project grants")
        self.author_ref = "refs/heads/operation-authors"
        self.git("update-ref", self.author_ref, self.git("rev-parse", "HEAD").strip())
        self.anchor = {"schema_version": 1, "contract_type": "task-operation-authority-anchor", "anchor_id": "authority-one",
            "revision": 1, "status": "active", "project_ref": "project-orrery", "author_ref": self.author_ref,
            "minimum_authority_sha": self.git("rev-parse", self.author_ref).strip(), "authorization_path": self.policy_path,
            "review_policy_paths": ["docs/review-policy.md"]}
        self.participation_revision = 0
        if admit:
            self.admit()
        self.write_anchor()

    def write(self, ref, text):
        path = self.root / ref
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def git(self, *args):
        return self.fixture.git(self.root, *args).stdout

    def commit(self, message):
        self.git("add", ".")
        self.git("commit", "-m", message)

    def author_documents(self):
        self.write(self.policy_path, '<!-- orrery:operation-authorizations:v1 -->\n```json\n' + json.dumps(self.policy) + '\n```\n')
        self.write("docs/review-policy.md", '<!-- orrery:task-operation-review-policy:v1 -->\n```json\n' + json.dumps(self.review) + '\n```\n')

    def write_anchor(self):
        self.write(".git/orrery/operation-authority-anchor-v1.json", json.dumps(self.anchor))

    def author_update(self, *, review_raw=None):
        """Commit author blobs without moving candidate/target or checking out."""
        index = self.fixture.root / "author-index"
        environment = {**self.fixture.environment, "GIT_INDEX_FILE": str(index)}
        def git(*args, data=None):
            result = subprocess.run(["git", "-C", str(self.root), *args], input=data, capture_output=True,
                                    text=True, env=environment, check=True)
            return result.stdout.strip()
        previous = git("rev-parse", self.author_ref)
        git("read-tree", previous)
        documents = {self.policy_path: '<!-- orrery:operation-authorizations:v1 -->\n```json\n' + json.dumps(self.policy) + '\n```\n',
                     "docs/review-policy.md": review_raw or '<!-- orrery:task-operation-review-policy:v1 -->\n```json\n' + json.dumps(self.review) + '\n```\n'}
        for path, raw in documents.items():
            oid = git("hash-object", "-w", "--stdin", data=raw)
            git("update-index", "--add", "--cacheinfo", "100644", oid, path)
        tree = git("write-tree")
        revision = git("commit-tree", tree, "-p", previous, "-m", "Explicit independent author revision")
        git("update-ref", self.author_ref, revision, previous)
        return revision

    def admit(self, *, native=False, workstream=None, writes=None, scope_revision=None, platform_session=None):
        workstream = workstream or ("native-task" if native else "task-one")
        status = c.inspect_worktree_status(self.root)
        if status["session"]["record"] is None:
            c.write_workstream_session(self.root, workstream_id=workstream, primary_subsystem_id="project-structure",
                expected_writes=writes or (["README.md"] if native else ["feature.txt"]), member_id="agent-one", host_id="host-one", evidence_freshness="current",
                lifecycle_phase="validating" if native else "implementing", validation_surfaces=['python -c "print(123)"'] if native else [])
            status = c.inspect_worktree_status(self.root)
        old = copy.deepcopy(status["session"]["record"])
        if old["workstream_id"] != workstream:
            raise ValueError("fixture cannot replace an existing Workstream identity")
        session = copy.deepcopy(old)
        # Disposable fixture setup only: preserve all histories and use the real
        # captured preimage/identity, never rebuild an existing session or fake a gate.
        for key in c._SESSION_IDENTITY_FIELDS:
            session[key] = status["identity"][key]
        session["captured_at"] = c._utc_timestamp(None)
        if platform_session is not None:
            session['platform_session'] = copy.deepcopy(platform_session)
        if scope_revision is not None:
            if scope_revision <= old["scope_revision"]:
                raise ValueError("fixture Scope revision must advance")
            session["scope_revision"] = scope_revision
        observation = c.collect_scope_observation(self.root, session=session, worktree_status=status)
        session.update(scope_observation=observation, scope_fingerprint=observation["scope_fingerprint"])
        c._write_private_session(self.root, session, expected_session=old, expected_identity=status["identity"])
        declare_worktree_participation(self.root, participant_kind="workstream", workstream_id=workstream, workstream_role="primary",
                                      expected_revision=self.participation_revision)
        self.participation_revision += 1

    def prepare(self, **kwargs):
        return prepare_local_context(self.root, policy_path=self.policy_path, grant_id="grant-one", actor_ref="agent-one", host_ref="host-one", **kwargs)

    def close(self):
        self.fixture.close()


class RecordingPeerNativeTests(unittest.TestCase):
    def test_prepare_uses_real_integration_only_peer_observation(self):
        """One disposable real prepare, hard process bound; no live project calls."""
        import time
        calls, native_popen = [], subprocess.Popen
        started = time.monotonic()
        self.addCleanup(lambda: print(
            f'recording peer native: {len(calls)} subprocesses, {time.monotonic() - started:.3f}s', flush=True))
        def bounded(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError('recording peer native 500-process budget exceeded')
            calls.append(args[0] if args else kwargs.get('args'))
            return native_popen(*args, **kwargs)
        with mock.patch('subprocess.Popen', side_effect=bounded), \
             mock.patch('socket.socket', side_effect=AssertionError('no network')):
            project = LocalProject(admit=False)
            self.addCleanup(project.close)
            primary = project.root
            baseline = project.git('rev-parse', 'HEAD').strip()
            project.git('update-ref', 'refs/heads/main', baseline)
            peer = project.fixture.root / 'observation-peer'
            project.git('worktree', 'add', '-b', 'codex/observation-peer', str(peer), baseline)
            # The peer observer contract checks real local identity. LocalProject's
            # agent-one/host-one synthetic executor is not that peer identity.
            c.write_workstream_session(peer, workstream_id='observed-peer', primary_subsystem_id='project-structure',
                                      expected_writes=['peer-only.txt'], evidence_freshness='current')
            declare_worktree_participation(peer, participant_kind='workstream', workstream_id='observed-peer',
                                           workstream_role='primary')
            peer_session = c.worktree_session_path(peer)
            before = peer_session.read_bytes()
            project.root = primary
            project.write('unrelated-integration.txt', 'integration advanced\n')
            project.commit('Unrelated integration advance')
            current = project.git('rev-parse', 'HEAD').strip()
            project.git('update-ref', 'refs/heads/main', current)
            worker = project.fixture.root / 'recording-worker'
            project.git('worktree', 'add', '-b', 'codex/recording-worker', str(worker), current)
            project.root, project.participation_revision = worker, 0
            project.admit()
            observed = []
            collector = c.inspect_worktree_overlap
            def capture(*args, **kwargs):
                result = collector(*args, **kwargs)
                observed.append(copy.deepcopy(result))
                print(json.dumps({'native_unavailable': result['unavailable_peers'],
                                  'native_participation': result['participation_diagnostics']}), flush=True)
                return result
            with mock.patch.object(c, 'inspect_worktree_overlap', side_effect=capture):
                prepared = project.prepare()
            self.assertEqual(len(observed), 1)
            self.assertEqual(observed[0]['unavailable_peers'], [])
            row, = observed[0]['participation_diagnostics']
            self.assertEqual(row['status'], 'unknown')
            self.assertEqual(row['conflict_observation']['status'], 'available')
            self.assertEqual(row['conflict_observation']['use'], 'peer-conflict-observation-only')
            self.assertIs(row['conflict_observation']['execution_authority'], False)
            self.assertEqual(prepared['status'], 'ready')
            self.assertEqual(prepared['source_write_authority'], 'not-granted')
            self.assertFalse(prepared['execution_capability'])
            self.assertEqual(peer_session.read_bytes(), before)
            with mock.patch('subprocess.Popen', side_effect=AssertionError('query launched Git')):
                self.assertEqual(op.query_operations(prepared['context'])['events'], [])


class InventoryCapacityTests(unittest.TestCase):
    """Pure union/serialization checks, no issuer, prepare or native subprocess."""
    def setUp(self):
        from project_orrery_core import local_operation_adapter as local
        self.local = local
        blocker = mock.patch("subprocess.Popen", side_effect=AssertionError("pure inventory test attempted process"))
        blocker.start()
        self.addCleanup(blocker.stop)

    def rows(self, start, stop):
        return [{"ref": f"project/tests/source-{index:04d}.py", "sha256": "a" * 64}
                for index in range(start, stop)]

    def test_real_299_union_is_retained_and_sorted(self):
        groups = [self.rows(0, 253), self.rows(249, 299), []]
        original = copy.deepcopy(groups)
        result = self.local._merge_input_inventory(*groups)
        self.assertEqual(result, self.rows(0, 299))
        self.assertEqual(groups, original)
        result[0]["sha256"] = "b" * 64
        self.assertEqual(groups, original)

    def test_exact_512_union_is_allowed(self):
        self.assertEqual(self.local._merge_input_inventory(self.rows(0, 256), self.rows(256, 512)), self.rows(0, 512))

    def test_513_union_is_rejected_not_truncated(self):
        with self.assertRaisesRegex(oc.NeedsRevalidation, "related source set bound"):
            self.local._merge_input_inventory(self.rows(0, 256), self.rows(256, 512), self.rows(512, 513))

    def test_same_ref_same_hash_deduplicates_across_and_within_collectors(self):
        rows = self.rows(0, 3)
        self.assertEqual(self.local._merge_input_inventory([*rows, *rows], list(reversed(rows))), rows)

    def test_same_ref_different_hash_refuses_in_either_order(self):
        row = self.rows(0, 1)[0]
        changed = {**row, "sha256": "b" * 64}
        for groups in (([row], [changed]), ([changed], [row]), ([row, changed], [])):
            with self.subTest(groups=groups), self.assertRaisesRegex(oc.NeedsRevalidation, "conflicting source fingerprint"):
                self.local._merge_input_inventory(*groups)

    def test_snapshot_original_writer_reader_preserve_all_512_rows(self):
        with tempfile.TemporaryDirectory(prefix="orrery-inventory-bytes-") as temporary:
            for count in (299, 512):
                rows = self.local._merge_input_inventory(self.rows(0, 256), self.rows(256, count))
                snapshot = {"currentness_profile": self.local._RECORDING_PROFILE, "inventory": rows}
                self.assertLess(len(oc.canonical(snapshot)), oc.MAX_BYTES)
                path = Path(temporary) / f"{count}.json"
                oc.publish(path, snapshot)
                self.assertEqual(oc.read_json(path), snapshot)

    def test_snapshot_128k_byte_bound_is_not_relaxed_by_512_count(self):
        rows = [{"ref": "project/" + "x" * 490 + f"/{index:04d}.py", "sha256": "a" * 64} for index in range(512)]
        snapshot = {"inventory": self.local._merge_input_inventory(rows[:256], rows[256:])}
        self.assertGreater(len(oc.canonical(snapshot)), oc.MAX_BYTES)
        with tempfile.TemporaryDirectory(prefix="orrery-inventory-bound-") as temporary:
            path = Path(temporary) / "oversized.json"
            with self.assertRaisesRegex(oc.OperationError, "byte limit"):
                oc.publish(path, snapshot)
            self.assertFalse(path.exists())
            self.assertEqual(list(Path(temporary).iterdir()), [])
            path.write_bytes(oc.canonical(snapshot))  # Oversized disposable reader input only.
            with self.assertRaisesRegex(oc.OperationError, "invalid stored JSON") as raised:
                oc.read_json(path)
            self.assertEqual(str(raised.exception.__cause__), "record byte limit")

    def test_prepare_wires_real_union_and_reader_has_no_256_truncation(self):
        import ast
        import inspect
        tree = ast.parse(inspect.getsource(self.local.prepare_local_context))
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                 and isinstance(node.func, ast.Name) and node.func.id == "_merge_input_inventory"]
        self.assertEqual(len(calls), 1)
        self.assertEqual([arg.id for arg in calls[0].args], ["after_inputs", "before_coordination", "review_inputs"])
        # Existing read paths use the unchanged byte-bounded JSON reader and
        # iterate snapshot inventory directly; no new snapshot/schema format.
        reader = inspect.getsource(self.local._LocalHost.validate)
        self.assertIn('read_json(path)', reader)
        self.assertIn('for row in snapshot["inventory"]', reader)
        self.assertEqual(oc.MAX_BYTES, 128 * 1024)


class CoordinationReferenceBudgetTests(unittest.TestCase):
    """Real collector/files/hashes; only reciprocal member identity is supplied."""
    def setUp(self):
        from project_orrery_core import local_operation_adapter as local
        self.local = local
        for target in ("subprocess.Popen", "socket.socket", "socket.create_connection"):
            blocker = mock.patch(target, side_effect=AssertionError("pure collector attempted process/network"))
            blocker.start()
            self.addCleanup(blocker.stop)
        self.temp = tempfile.TemporaryDirectory(prefix="orrery-coordination-refs-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "primary"
        self.common = self.root / ".git"
        self.common.mkdir(parents=True)

    def fixture_members(self, count, entry_count):
        import hashlib
        members = []
        for index in range(count):
            member = self.root if index == 0 else self.base / f"worker-{index}"
            directory = self.common if index == 0 else self.common / "worktrees" / f"worker-{index}"
            member.mkdir(parents=True, exist_ok=True)
            directory.mkdir(parents=True, exist_ok=True)
            branch, integration = f"refs/heads/branch-{index}", f"refs/heads/integration-{index}"
            for ref in (branch, integration):
                path = self.common / ref
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("a" * 40 + "\n", encoding="ascii")
            (directory / "HEAD").write_text("ref: " + branch + "\n", encoding="ascii")
            (directory / "orrery").mkdir(exist_ok=True)
            identity = "local-" + hashlib.sha256(c._normalized_path(directory).encode()).hexdigest()[:24]
            session = dict(schema_version=1, contract_type='workstream-session', project_mode='personal',
                workstream_id=f'task-{index}', worktree_id=identity, member_id='owner', host_id='host', active_host_id='host',
                branch=branch, head='a' * 40, integration_ref=integration, integration_oid='a' * 40,
                merge_base='a' * 40, lifecycle_phase='implementing', runtime_condition='active', scope_revision=1,
                primary_subsystem_id='core', affected_subsystem_ids=[], expected_writes=[], governing_docs=[],
                validation_surfaces=[], visibility='worktree-local', observability='local', captured_at='2026-09-18T00:00:00Z')
            c.validate_collaboration_contract(session)
            (directory / "orrery/worktree.json").write_text(json.dumps(session), encoding="utf-8")
            chain = self.common / "orrery/worktree-participation-v1" / identity
            chain.mkdir(parents=True)
            if index == 0:
                for revision in range(entry_count - count):
                    (chain / f"{revision:010d}.json").write_text("{}", encoding="ascii")
            members.append((member, directory))
        return members

    def collect(self, members):
        with mock.patch.object(self.local, "_members", return_value=members):
            return self.local._coordination_inputs(self.root, self.common)

    def test_real_collector_retains_259_refs_without_enlarging_enumeration(self):
        members = self.fixture_members(19, 162)
        rows = self.collect(members)
        self.assertEqual(len(rows), 2 + 162 + 5 * 19)
        self.assertEqual(len(rows), 259)
        self.assertEqual(len({row["ref"] for row in rows}), 259)
        self.assertTrue(all(len(row["sha256"]) == 64 for row in rows))
        with mock.patch.object(self.local, "_members", return_value=members):
            self.assertEqual(rows, [{"ref": row["ref"], "sha256": self.local._input_hash(
                self.root, self.common, row["ref"])} for row in rows])

    def test_33_members_plus_256_entries_reach_exact_423_derived_bound(self):
        members = self.fixture_members(33, 256)
        rows = self.collect(members)
        self.assertEqual(self.local._MAX_LINKED, 32)
        self.assertEqual(self.local._MAX_PARTICIPATION_ENTRIES, 512)
        self.assertEqual(self.local._MAX_COORDINATION_REFS, 2 + 512 + 5 * 33)
        self.assertEqual(len(rows), 423)
        # Same unchanged JSON publisher/reader preserves the full collector
        # result; no 256-row slice, new schema, issuer or signed-context fixture.
        snapshot = {"currentness_profile": self.local._RECORDING_PROFILE, "inventory": rows}
        path = self.base / "snapshot.json"
        self.assertLess(len(oc.canonical(snapshot)), oc.MAX_BYTES)
        oc.publish(path, snapshot)
        self.assertEqual(oc.read_json(path), snapshot)

    def test_observed_280_layout_old_rejection_and_full_current_collection(self):
        # Reproduce the observed entry counts, not production identities or
        # credentials: 24 chain directories and all 256 history children.
        members = self.fixture_members(24, 280)
        with mock.patch.object(self.local, "_MAX_PARTICIPATION_ENTRIES", 256):
            with self.assertRaisesRegex(oc.NeedsRevalidation, "directory entry bound"):
                self.collect(members)
        rows = self.collect(members)
        self.assertEqual(len(rows), 2 + 280 + 5 * 24)
        self.assertEqual(len({row['ref'] for row in rows}), 402)
        history = [row for row in rows if '/worktree-participation-v1/' in row['ref'] and row['ref'].endswith('.json')]
        self.assertEqual(len(history), 256)  # No latest-only selection or truncation.
        with mock.patch.object(self.local, "_members", return_value=members):
            self.assertEqual(rows, [{'ref': row['ref'], 'sha256': self.local._input_hash(
                self.root, self.common, row['ref'])} for row in rows])
        extra = [{'ref': f'project/tests/fixed-{i}.py', 'sha256': 'b' * 64} for i in range(111)]
        merged = self.local._merge_input_inventory(rows, extra[:-1])
        self.assertEqual(len(merged), 512)
        self.assertTrue(all(row in merged for row in [*rows, *extra[:-1]]))
        with self.assertRaisesRegex(oc.NeedsRevalidation, 'related source set bound'):
            self.local._merge_input_inventory(rows, extra)
        with self.assertRaisesRegex(oc.NeedsRevalidation, 'conflicting source fingerprint'):
            self.local._merge_input_inventory(rows, [{**rows[0], 'sha256': 'f' * 64}])

    def test_real_collector_512_513_enumeration_boundary(self):
        members = self.fixture_members(33, 512)
        rows = self.collect(members)
        self.assertEqual(self.local._MAX_LINKED, 32)
        self.assertEqual(len(rows), 679)
        self.assertEqual(len({row['ref'] for row in rows}), 679)
        self.assertEqual(len([row for row in rows if '/worktree-participation-v1/' in row['ref']
                             and row['ref'].endswith('.json')]), 479)
        with self.assertRaisesRegex(oc.NeedsRevalidation, 'related source set bound'):
            self.local._merge_input_inventory(rows)
        # One extra child, not another member: the enumeration itself rejects
        # 513 even though the derived-reference allowance is larger.
        parent = self.common / 'orrery/worktree-participation-v1'
        chain = next(parent.iterdir())
        (chain / 'extra.json').write_text('{}', encoding='ascii')
        with self.assertRaisesRegex(oc.NeedsRevalidation, "directory entry bound"):
            self.collect(members)

    def test_real_collector_remains_subject_to_final_512_union(self):
        members = self.fixture_members(19, 162)
        rows = self.collect(members)
        extra = [{"ref": f"project/tests/extra-{i}.py", "sha256": "b" * 64} for i in range(254)]
        self.assertEqual(len(self.local._merge_input_inventory(rows, extra[:-1])), 512)
        with self.assertRaisesRegex(oc.NeedsRevalidation, "related source set bound"):
            self.local._merge_input_inventory(rows, extra)


class LocalAdapterTests(unittest.TestCase):
    def test_author_anchor_and_observed_rollback_matrix(self):
        project = LocalProject()
        self.addCleanup(project.close)
        anchor_path = project.root / ".git/orrery/operation-authority-anchor-v1.json"
        original = anchor_path.read_bytes()
        anchor_path.unlink()
        with self.assertRaises(oc.NeedsRevalidation):
            project.prepare()
        self.assertFalse((project.root / ".git/orrery/operation-issuer-v1").exists())
        anchor_path.write_bytes(original)
        for update in ({"project_ref": "foreign-project"}, {"authorization_path": "docs/../outside.md"},
                       {"author_ref": "refs/heads/codex/unpushed"}, {"author_ref": "refs/heads/main"},
                       {"status": "revoked"}, {"review_policy_paths": []}):
            project.anchor.update(update)
            project.write_anchor()
            with self.subTest(update=update), self.assertRaises(OperationError):
                project.prepare()
            project.anchor = json.loads(original)
            project.write_anchor()
        with self.assertRaises(OperationError):
            project.prepare(author_sha="f" * 40)
        prepared = project.prepare()
        first_author = prepared["descriptor"]["author_source"]["author_sha"]
        project.author_update()
        with mock.patch("subprocess.run", side_effect=AssertionError("ordinary authority check launched Git")):
            with self.assertRaises(oc.NeedsRevalidation):
                resume_local_context(project.root, prepared["descriptor"]["context_id"])
        advanced = project.prepare()
        second_author = advanced["descriptor"]["author_source"]["author_sha"]
        project.git("update-ref", project.author_ref, first_author)
        with self.assertRaisesRegex(oc.NeedsRevalidation, "rollback"):
            project.prepare()
        project.git("update-ref", project.author_ref, second_author)
        anchor_path.write_bytes(original + b"\n")
        with self.assertRaisesRegex(oc.NeedsRevalidation, "conflict"):
            project.prepare()
        anchor_path.write_bytes(original)
        project.policy["status"] = "revoked"
        revoked_author = project.author_update()
        with self.assertRaises(OperationError):
            project.prepare()
        project.git("update-ref", project.author_ref, second_author)
        with self.assertRaisesRegex(oc.NeedsRevalidation, "rollback"):
            project.prepare()
        project.git("update-ref", project.author_ref, revoked_author)
        project.anchor.update(revision=2, status="revoked")
        project.write_anchor()
        with self.assertRaises(oc.NeedsRevalidation):
            project.prepare()
        project.anchor = json.loads(original)
        project.write_anchor()
        with self.assertRaisesRegex(oc.NeedsRevalidation, "rollback"):
            project.prepare()

    def test_author_ref_layout_and_race_fail_closed(self):
        from project_orrery_core import local_operation_adapter as local
        project = LocalProject()
        self.addCleanup(project.close)
        ref = project.root / ".git" / project.author_ref
        original = ref.read_bytes()
        ref.write_text("ref: refs/heads/main\n", encoding="ascii")
        with self.assertRaises(oc.NeedsRevalidation):
            project.prepare()

        ref.write_bytes(original)
        blob = local._author_blob
        changed = []
        def racing(*args):
            result = blob(*args)
            if not changed:
                changed.append(True)
                project.author_update()
            return result
        with mock.patch.object(local, "_author_blob", side_effect=racing), self.assertRaises(oc.NeedsRevalidation):
            project.prepare()
        resume = local.resume_local_context
        orphan = []
        def late_race(*args):
            context = resume(*args)
            orphan.append(args[1])
            project.author_update()
            return context
        before = project.git("rev-parse", project.author_ref).strip()
        with mock.patch.object(local, "resume_local_context", side_effect=late_race), self.assertRaises(oc.NeedsRevalidation):
            project.prepare()
        project.git("update-ref", project.author_ref, before)
        self.assertEqual(len(orphan), 1)
        with self.assertRaisesRegex(oc.NeedsRevalidation, "revoked"):
            resume_local_context(project.root, orphan[0])
        project.git("pack-refs", "--all", "--prune")
        self.assertFalse(ref.exists())
        with self.assertRaises(oc.NeedsRevalidation):
            project.prepare()

    def test_related_input_race_cannot_be_signed_as_current(self):
        from project_orrery_core import local_operation_adapter as local
        project = LocalProject()
        self.addCleanup(project.close)
        check = local._review_policy
        def changed_input(*args):
            result = check(*args)
            project.write("docs/validation-input.json", json.dumps({**project.validation, "result": "failed"}))
            return result
        with mock.patch.object(local, "_review_policy", side_effect=changed_input), self.assertRaisesRegex(oc.NeedsRevalidation, "source set raced"):
            project.prepare()

    def test_native_required_review_from_independent_author_ref(self):
        from project_orrery_core import review
        from project_orrery_core import feedback_coverage as fb
        from project_orrery_core.operation_source_evidence import record_source
        project = LocalProject()
        self.addCleanup(project.close)
        common = project.root / ".git"
        baseline = project.git("rev-parse", "HEAD").strip()
        project.git("update-ref", "refs/heads/main", baseline)
        project.admit()  # The primary's explicit claims must also be current.
        linked = project.fixture.root / "native-candidate"
        project.git("worktree", "add", "-b", "codex/native-candidate", str(linked), baseline)
        project.root = linked
        project.write("README.md", "# Bounded native review candidate\n")
        project.commit("Native candidate")
        project.participation_revision = 0
        project.admit(native=True)
        generated = review.generate_review_package(project.root)
        package = generated["review_package"]
        self.assertEqual(package["evidence"]["speculative_integration"]["result"], "ready-for-human-integration", generated)
        decision = review.record_review_decision(project.root, package=package["package_id"], action="approve", actor_id="reviewer-one",
            actor_kind="human", actor_capabilities=["reviewer", "integrator"], reason="Temporary project native review",
            evidence_refs=["fixture:native-review"])["decision"]
        candidate = project.git("rev-parse", "HEAD").strip()
        target = project.git("rev-parse", "refs/heads/main").strip()
        project.coverage[0]["version"] = candidate
        project.validation.update(head_oid=candidate, coverage=project.coverage)
        private_input = common / "orrery/operation-validation-inputs/native.json"
        private_input.parent.mkdir(parents=True)
        private_input.write_text(json.dumps(project.validation), encoding="utf-8")
        input_ref = "git-private/orrery/operation-validation-inputs/native.json"
        project.grant["input_source_refs"] = [input_ref]
        project.grant["workstream_id"] = "native-task"
        mapping = {"delivery_ref": "delivery:one", "candidate_head": candidate, "coverage": ["scope-a"],
            "review_package_id": package["package_id"], "review_package_content_hash": package["content_hash"], "decision_ids": [decision["decision_id"]]}
        project.review.update(mode="required", mappings=[mapping])
        author = project.author_update()
        prepared = project.prepare(author_sha=author)
        self.assertEqual(project.git("rev-parse", "HEAD").strip(), candidate)
        self.assertEqual(project.git("rev-parse", "refs/heads/main").strip(), target)
        context = prepared["context"]
        with mock.patch("subprocess.run", side_effect=AssertionError("native ordinary Git")):
            for path in (common / "refs/heads/main", common / "refs/heads/codex/native-candidate",
                         common / "orrery/reviews/packages" / (package["package_id"] + ".json")):
                original = path.read_bytes()
                try:
                    path.write_bytes((b"0" * 40 + b"\n") if "refs" in path.relative_to(common).parts else original + b" ")
                    with self.assertRaises(oc.NeedsRevalidation):
                        resume_local_context(project.root, prepared["descriptor"]["context_id"])
                finally:
                    path.write_bytes(original)
            binding = oc.require_context(context)["host"].catalog["packages"][0]["binding"]
            bound = op.record_operation(context, workstream_id="native-task", kind="bind", payload=binding, idempotency_key="native-bind", expected_revision=0)
            record_source(context, source_type="validation", source_ref="native-validation", payload={**project.validation, "evidence_ref": input_ref})
            delivery = {"delivery_ref": "delivery:one", "head_oid": candidate, "artifact_sha256": None, "coverage": project.coverage,
                "remaining_scope": [], "validation_refs": ["native-validation"], "review_refs": [], "completeness": "complete"}
            op.record_operation(context, workstream_id="native-task", kind="delivery", payload=delivery, idempotency_key="native-delivery", expected_revision=1,
                                binding_ref=bound["result"]["binding_ref"])
            payload = {"delivery_ref": "delivery:one", "coverage": project.coverage, "review_ref": package["package_id"],
                       "review_sha256": package["content_hash"], "decision_ids": [decision["decision_id"]]}
            for bad in ({**payload, "review_sha256": "0" * 64}, {**payload, "decision_ids": ["decision-" + "0" * 24]},
                        {**payload, "coverage": [{**project.coverage[0], "version": project.version}]},
                        {**payload, "coverage": [{**project.coverage[0], "scope_ref": "outside-grant"}]}):
                with self.assertRaises(OperationError):
                    record_source(context, source_type="technical-review", source_ref="native-invalid-review", payload=bad)
            receipt = record_source(context, source_type="technical-review", source_ref="native-review", payload=payload)
            op.record_operation(context, workstream_id="native-task", kind="technical-review", idempotency_key="native-review-op", expected_revision=2,
                binding_ref=bound["result"]["binding_ref"], payload={"delivery_ref": "delivery:one", "coverage": project.coverage,
                "review_ref": "native-review", "review_sha256": receipt["source_sha256"]})
            feedback = fb.build_feedback(feedback_id="native-feedback", revision=1, previous_event_sha256=None, idempotency_key="native-feedback",
                recorded_at="2026-09-08T00:00:00Z", source={"kind": "unverified-external", "member_id": "agent-one", "evidence_ref": "user:native"},
                coverage=[{"workstream_id": "native-task", "delivery_ref": "delivery:one", "head_oid": candidate, "scope_ref": "scope-a", "decision": "accepted"}],
                supersedes=[], note="")
            accepted = record_source(context, source_type="user-feedback", source_ref="native-acceptance",
                payload={"feedback": feedback, "coverage": project.coverage}, user_feedback_ref="user:native")
            op.record_operation(context, workstream_id="native-task", kind="feedback", idempotency_key="native-feedback-op", expected_revision=3,
                binding_ref=bound["result"]["binding_ref"], payload={"feedback_ref": "native-acceptance#feedback", "feedback_sha256": oc.digest(feedback),
                "source_receipt_ref": "native-acceptance", "source_receipt_sha256": accepted["source_sha256"], "policy_ref": project.policy_path,
                "actor_ref": "agent-one", "user_feedback_ref": "user:native", "coverage": project.coverage})
            record_source(context, source_type="delivery", source_ref="native-delivery-proof", payload=delivery)
            op.record_operation(context, workstream_id="native-task", kind="close", idempotency_key="native-close", expected_revision=4,
                binding_ref=bound["result"]["binding_ref"], payload={"coverage": project.coverage, "reason": "completed", "evidence_refs": ["native-delivery-proof"]})
            self.assertTrue(op.query_operations(context)["packages"][0]["closed"])
        reader = project.prepare(mode="read", history_ref=prepared["descriptor"]["context_id"])
        runner = "from unittest import mock; mock.patch('subprocess.run',side_effect=AssertionError('ordinary Git')).start(); from project_orrery_cli.operations import main; import sys; raise SystemExit(main(sys.argv[1:]))"
        result = subprocess.run([sys.executable, "-c", runner, "query", "--project", str(project.root), "--context-ref", reader["descriptor"]["context_id"]],
            capture_output=True, text=True, env={**os.environ, "PYTHONPATH": os.pathsep.join([str(CORE), str(ROOT / 'packages/project-orrery-cli/src')])})
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(json.loads(result.stdout)["cursor"]["revision"], 5)
        review.record_review_decision(project.root, package=package["package_id"], action="reject", actor_id="reviewer-one",
            actor_capabilities=["reviewer", "integrator"], reason="Temporary later rejection", evidence_refs=["fixture:rejection"])
        with self.assertRaises(oc.NeedsRevalidation):
            resume_local_context(project.root, prepared["descriptor"]["context_id"])
        with self.assertRaises(OperationError):
            project.prepare()
        self.assertTrue(op.query_operations(reader["context"])["packages"][0]["closed"])

    def test_descriptor_store_revocation_and_layout_fail_closed(self):
        project = LocalProject()
        self.addCleanup(project.close)
        with self.assertRaises(OperationError):
            prepare_local_context(project.root, policy_path=project.policy_path, grant_id="grant-one", actor_ref="intruder", host_ref="host-one")
        self.assertFalse((project.root / ".git/orrery/operation-issuer-v1").exists())
        prepared = project.prepare()
        ref = prepared["descriptor"]["context_id"]
        host = oc.require_context(prepared["context"])["host"]
        path = host.archive._path(ref)
        original = path.read_bytes()
        forged = {**prepared["descriptor"], "actor_ref": "intruder"}
        forged["context_sha256"] = oc.digest({k: v for k, v in forged.items() if k not in {"context_sha256", "signature"}})
        path.write_text(json.dumps(forged), encoding="utf-8")
        with self.assertRaises(OperationError):
            resume_local_context(project.root, ref)
        path.write_bytes(original)
        material = {k: v for k, v in prepared["descriptor"].items() if k not in {"signature", "context_sha256"}}
        material.update(context_id="context-expired", expires_at="2000-01-01T00:00:00Z")
        host.archive.store(material, host.catalog)
        with self.assertRaises(oc.NeedsRevalidation):
            resume_local_context(project.root, "context-expired")
        legacy = {k: v for k, v in prepared["descriptor"].items() if k not in {"signature", "context_sha256", "author_source"}}
        legacy.update(schema_version=2, context_id="legacy-reader", mode="read")
        host.archive.store(legacy, host.catalog)
        self.assertEqual(op.query_operations(resume_local_context(project.root, "legacy-reader"))["cursor"]["revision"], 0)
        legacy.update(context_id="legacy-writer", mode="write")
        host.archive.store(legacy, host.catalog)
        with self.assertRaises(oc.NeedsRevalidation):
            resume_local_context(project.root, "legacy-writer")
        highwater = host.common / "orrery/operation-authority-v1/0000000001.json"
        preserved = project.fixture.root / "preserved-highwater.json"
        highwater.rename(preserved)
        with self.assertRaises(oc.NeedsRevalidation):
            project.prepare()
        preserved.rename(highwater)
        marker = host.issuer.directory / ("revoked-" + oc.digest(ref))
        marker.write_text("revoked", encoding="utf-8")
        with self.assertRaises(oc.NeedsRevalidation):
            resume_local_context(project.root, ref)
        marker.unlink()
        peer_layout = project.root / ".git/worktrees"
        peer_layout.mkdir()
        with self.assertRaises(oc.NeedsRevalidation):
            resume_local_context(project.root, ref)
        peer_layout.rmdir()
        old_store = host.store.with_name("preserved-operation-store")
        host.store.rename(old_store)
        host.store.mkdir()
        with self.assertRaises(oc.NeedsRevalidation):
            resume_local_context(project.root, ref)

    def test_pending_intent_requires_current_authority_and_recovers_once(self):
        project = LocalProject()
        self.addCleanup(project.close)
        prepared = project.prepare()
        context = prepared["context"]
        reader = project.prepare(mode="read", history_ref=prepared["descriptor"]["context_id"])["context"]
        binding = oc.require_context(context)["host"].catalog["packages"][0]["binding"]
        args = {"workstream_id": "task-one", "kind": "bind", "payload": binding, "idempotency_key": "pending-bind", "expected_revision": 0}
        original_replace = oc.os.replace
        interrupted = []
        def fail_after_intent(source, target):
            original_replace(source, target)
            if target.parent.name == "events" and not interrupted:
                interrupted.append(True)
                raise OSError("temporary-project simulated interruption")
        with mock.patch.object(oc.os, "replace", fail_after_intent), self.assertRaises(OSError):
            op.record_operation(context, **args)
        self.assertEqual(op.query_operations(reader)["cursor"]["revision"], 0)
        with self.assertRaises(OperationError):
            op.record_operation(reader, **args)
        project.policy["status"] = "revoked"
        project.author_update()
        with self.assertRaises(oc.NeedsRevalidation):
            resume_local_context(project.root, prepared["descriptor"]["context_id"])
        project.git("update-ref", project.author_ref, prepared["descriptor"]["author_source"]["author_sha"])
        with mock.patch("subprocess.run", side_effect=AssertionError("recovery launched process")):
            restored = resume_local_context(project.root, prepared["descriptor"]["context_id"])
            done = op.record_operation(restored, **args)
            self.assertTrue(done["deduplicated"])
            replay = op.record_operation(reader, **args)
            self.assertEqual(replay, done)
        self.assertEqual(op.query_operations(reader)["cursor"]["revision"], 1)

    def test_review_policy_strict_missing_changed_and_required_empty(self):
        project = LocalProject()
        self.addCleanup(project.close)
        project.review["mode"] = "required"
        project.author_update()
        prepared = project.prepare()
        context = prepared["context"]
        self.assertTrue(oc.require_context(context)["host"].catalog["packages"][0]["requires_review"])
        from project_orrery_core.operation_source_evidence import record_source
        with self.assertRaises(OperationError):
            record_source(context, source_type="technical-review", source_ref="review:missing", payload={"authorized": True})
        project.author_update(review_raw="# No policy annotation\n")
        with self.assertRaises(oc.NeedsRevalidation):
            resume_local_context(project.root, prepared["descriptor"]["context_id"])
        with self.assertRaises(OperationError):
            project.prepare()

    def test_independent_cli_complete_lifecycle_and_revoked_writer(self):
        from project_orrery_core import feedback_coverage as fb
        project = LocalProject()
        self.addCleanup(project.close)
        cli_source = ROOT / "packages/project-orrery-cli/src"
        sequence = 0
        def cli(action, arguments=None, extra=(), *, ordinary=True, success=True, interrupt_owner=False):
            nonlocal sequence
            sequence += 1
            command = [action, "--project", str(project.root), *extra]
            if arguments is not None:
                request = project.fixture.root / f"request-{sequence}.json"
                request.write_text(json.dumps(arguments), encoding="utf-8")
                command += ["--request", str(request)]
            runner = "from project_orrery_cli.operations import main; import sys; "
            if ordinary:
                runner += "from unittest import mock; mock.patch('subprocess.run',side_effect=AssertionError('ordinary Git')).start(); "
            if interrupt_owner:
                runner += "import os; original_replace=os.replace; "
                runner += "exec(\"def interrupted(source,target):\\n original_replace(source,target)\\n if target.parent.name=='feedback-coverage-v1': raise OSError('temporary owner interruption')\\n\"); os.replace=interrupted; "
            runner += "raise SystemExit(main(sys.argv[1:]))"
            result = subprocess.run([sys.executable, "-c", runner, *command], capture_output=True, text=True,
                env={**os.environ, "PYTHONPATH": os.pathsep.join([str(CORE), str(cli_source)])})
            self.assertEqual(result.returncode, 0 if success else 2, result.stderr + result.stdout)
            return json.loads(result.stdout)
        prepared = cli("prepare", extra=["--policy-path", project.policy_path, "--grant-id", "grant-one", "--actor-ref", "agent-one", "--host-ref", "host-one"], ordinary=False)
        ref = prepared["descriptor"]["context_id"]
        context_args = ["--context-ref", ref]
        context = resume_local_context(project.root, ref)
        binding = oc.require_context(context)["host"].catalog["packages"][0]["binding"]
        revision = 0
        binding_ref = None
        def operation(kind, payload, *, interrupt_owner=False):
            nonlocal revision, binding_ref
            arguments = {"workstream_id": "task-one", "payload": payload,
                "idempotency_key": f"operation-{revision+1}", "expected_revision": revision, "binding_ref": binding_ref}
            if interrupt_owner:
                cli(kind, arguments, extra=context_args, interrupt_owner=True, success=False)
                pending = cli("query", extra=context_args)
                self.assertEqual(pending["cursor"]["revision"], revision)
                self.assertEqual(len(pending["pending_operations"]), 1)
            value = cli(kind, arguments, extra=context_args)
            if interrupt_owner:
                self.assertTrue(value["deduplicated"])
            revision = value["event"]["revision"]
            if kind == "bind":
                binding_ref = value["result"]["binding_ref"]
            return value
        def source(kind, ref, payload, user=None):
            return cli("source", {"source_type": kind, "source_ref": ref, "payload": payload, "user_feedback_ref": user}, extra=context_args)
        operation("bind", binding)
        source("validation", "validation:one", {**project.validation, "evidence_ref": "docs/validation-input.json"})
        delivery = {"delivery_ref": "delivery:one", "head_oid": project.version, "artifact_sha256": None, "coverage": project.coverage,
                    "remaining_scope": [], "validation_refs": ["validation:one"], "review_refs": [], "completeness": "complete"}
        operation("delivery", delivery)
        source("delivery", "delivery-proof:one", delivery)
        feedback = fb.build_feedback(feedback_id="feedback-one", revision=1, previous_event_sha256=None, idempotency_key="feedback-one",
            recorded_at="2026-09-08T00:00:00Z", source={"kind": "unverified-external", "member_id": "agent-one", "evidence_ref": "user:one"},
            coverage=[{"workstream_id": "task-one", "delivery_ref": x["delivery_ref"], "head_oid": x["version"], "scope_ref": x["scope_ref"], "decision": "accepted"} for x in project.coverage],
            supersedes=[], note="")
        receipt = source("user-feedback", "acceptance:one", {"feedback": feedback, "coverage": project.coverage}, "user:one")
        operation("feedback", {"feedback_ref": "acceptance:one#feedback", "feedback_sha256": oc.digest(feedback), "source_receipt_ref": "acceptance:one",
            "source_receipt_sha256": receipt["source_sha256"], "policy_ref": project.policy_path, "actor_ref": "agent-one", "user_feedback_ref": "user:one", "coverage": project.coverage}, interrupt_owner=True)
        closed = operation("close", {"coverage": project.coverage, "reason": "completed", "evidence_refs": ["delivery-proof:one"]})
        request = {"close_event_sha256": closed["event"]["event_sha256"], "coverage": project.coverage, "reason": "New scoped correction"}
        source("reopen-request", "reopen:one", request, "user:two")
        operation("reopen", {**request, "close_operation_id": closed["event"]["operation_id"], "close_revision": closed["event"]["revision"], "evidence_refs": ["reopen:one"]})
        read_prepared = cli("prepare", extra=["--mode", "read", "--history-ref", ref, "--actor-ref", "agent-one", "--host-ref", "host-one"], ordinary=False)
        view = cli("query", extra=["--context-ref", read_prepared["descriptor"]["context_id"]])
        self.assertEqual(view["cursor"]["revision"], 5)
        self.assertFalse(view["packages"][0]["closed"])
        self.assertEqual(len(view["history"]), 2)
        project.policy["status"] = "revoked"
        project.author_update()
        failure = cli("query", extra=context_args, success=False)
        self.assertEqual(failure["status"], "needs-revalidation")
        historical = cli("query", extra=["--context-ref", read_prepared["descriptor"]["context_id"]])
        self.assertEqual(historical["history"], view["history"])
        reader = resume_local_context(project.root, read_prepared["descriptor"]["context_id"])
        with mock.patch("os.open", side_effect=AssertionError("reader created a lock")):
            replay = fb.append_feedback(project.root, feedback, expected_revision=0, operation_context=reader)
            self.assertTrue(replay["deduplicated"])

    def test_real_prepare_resume_bind_query_and_read_mode(self):
        project = LocalProject()
        self.addCleanup(project.close)
        prepared = project.prepare()
        self.assertEqual(prepared["descriptor"]["schema_version"], 3)
        with mock.patch("subprocess.run", side_effect=AssertionError("ordinary path launched process")):
            context = resume_local_context(project.root, prepared["descriptor"]["context_id"])
            binding = oc.require_context(context)["host"].catalog["packages"][0]["binding"]
            result = op.record_operation(context, workstream_id="task-one", kind="bind", payload=binding,
                                         idempotency_key="bind-one", expected_revision=0)
            self.assertEqual(op.query_operations(context)["cursor"]["revision"], 1)
        reader = project.prepare(mode="read", history_ref=prepared["descriptor"]["context_id"])["context"]
        with mock.patch("subprocess.run", side_effect=AssertionError("ordinary path launched process")):
            self.assertEqual(op.query_operations(reader)["events"][0], result["event"])
            self.assertEqual(op.query_operations(reader)["authority_currentness"], "historical-not-revalidated")
            self.assertEqual(op.query_operations(reader)["author_source"], prepared["descriptor"]["author_source"])
            with self.assertRaisesRegex(OperationError, "read context"):
                op.record_operation(reader, workstream_id="task-one", kind="bind", payload=binding,
                                    idempotency_key="new-bind", expected_revision=1)
            replay = op.record_operation(reader, workstream_id="task-one", kind="bind", payload=binding,
                                         idempotency_key="bind-one", expected_revision=0)
            self.assertTrue(replay["deduplicated"])
        project.write("new-source.txt", "new path invalidates writer")
        with self.assertRaises(oc.NeedsRevalidation):
            resume_local_context(project.root, prepared["descriptor"]["context_id"])
        self.assertEqual(op.query_operations(reader)["cursor"]["revision"], 1)


class MultiWorktreeTests(unittest.TestCase):
    def test_legacy_reader_requires_explicit_multiworktree_prepare(self):
        from project_orrery_core import local_operation_adapter as local
        project = LocalProject()
        self.addCleanup(project.close)
        prepared = project.prepare()
        state = oc.require_context(prepared["context"])
        host = state["host"]
        snapshot = dict(state["snapshot"])
        snapshot.pop("currentness_profile")
        snapshot_ref = "orrery/operation-inputs-v1/" + oc.digest(snapshot) + ".json"
        oc.publish(host.common / snapshot_ref, snapshot)
        material = local._signed_material(prepared["descriptor"], "context_sha256")
        material.update(context_id="legacy-history", mode="read",
            source_fingerprints=[{"ref": "git/" + snapshot_ref, "sha256": oc.digest(snapshot)}])
        host.archive.store(material, host.catalog)
        # The historical narrow reader still works before adding linked trees.
        self.assertEqual(op.query_operations(resume_local_context(project.root, "legacy-history"))["currentness_scope"],
                         "historical-not-revalidated")
        for index in range(2):
            project.git("worktree", "add", "-b", "codex/history-" + str(index),
                        str(project.fixture.root / ("history-" + str(index))))
        with mock.patch("subprocess.run", side_effect=AssertionError("historical Git")):
            with self.assertRaisesRegex(oc.NeedsRevalidation, "legacy currentness"):
                resume_local_context(project.root, "legacy-history")
            reader = project.prepare(mode="read", history_ref="legacy-history")
            query = op.query_operations(reader["context"])
            self.assertEqual(reader["source_write_authority"], "not-granted")
            self.assertEqual(query["currentness_scope"], "historical-not-revalidated")
            self.assertFalse(query["execution_capability"])

    def test_real_multiworktree_metadata_and_fresh_native_rejection(self):
        from project_orrery_core import local_operation_adapter as local
        project = LocalProject(admit=False)
        self.addCleanup(project.close)
        primary = project.root
        common = primary / ".git"
        with self.assertRaisesRegex(oc.NeedsRevalidation, "current Workstream"):
            project.prepare()  # A primary local-owner is not an admitted worker.
        baseline = project.git("rev-parse", "HEAD").strip()
        project.git("update-ref", "refs/heads/main", baseline)
        linked = [project.fixture.root / ("multi-" + str(i)) for i in range(3)]
        for i, member in enumerate(linked):
            project.fixture.git(primary, "worktree", "add", "-b", "codex/multi-" + str(i), str(member), baseline)
            project.root = member
            project.participation_revision = 0
            project.admit(workstream="task-one" if i == 2 else "peer-" + str(i),
                          writes=["feature.txt"] if i == 2 else ["peer-" + str(i) + ".txt"])
        prepared = project.prepare()
        ref = prepared["descriptor"]["context_id"]
        self.assertEqual(prepared["currentness_scope"], "metadata-recording-v1")
        self.assertEqual(prepared["source_write_authority"], "not-granted")
        state = oc.require_context(prepared["context"])
        host = state["host"]
        inventory = {row["ref"] for row in state["snapshot"]["inventory"]}
        self.assertNotIn("git/refs/", inventory)
        self.assertNotIn("git/orrery/reviews/", inventory)
        peer_git = next(directory for member, directory in local._members(common) if member == linked[0])
        with mock.patch("subprocess.run", side_effect=AssertionError("ordinary multiworktree Git")):
            (linked[0] / "unregistered-unrelated.txt").write_text("No source-write authority implied", encoding="utf-8")
            unrelated = common / "orrery/reviews/packages/unrelated.json"
            unrelated.parent.mkdir(parents=True, exist_ok=True)
            unrelated.write_text("{}", encoding="utf-8")
            context = resume_local_context(project.root, ref)
            binding = host.catalog["packages"][0]["binding"]
            op.record_operation(context, workstream_id="task-one", kind="bind", payload=binding,
                                idempotency_key="multi-bind", expected_revision=0)
            query = op.query_operations(context)
            self.assertEqual(query["currentness_scope"], "metadata-recording-v1")
            self.assertEqual(query["source_write_authority"], "not-granted")
            self.assertFalse(query["execution_capability"])
            self.assertEqual(query["relation_scope"], "bounded-grant-only")
            self.assertEqual(query["packages"][0]["consumer_status"], "unknown")
            # Exact input, claims, candidate and participation changes fail closed.
            peer_id = "local-" + __import__("hashlib").sha256(c._normalized_path(peer_git).encode()).hexdigest()[:24]
            event = next((common / "orrery/worktree-participation-v1" / peer_id).glob("*.json"))
            for path in (project.root / "docs/validation-input.json", peer_git / "orrery/worktree.json", event):
                with self.subTest(related=path.name):
                    original = path.read_bytes()
                    try:
                        path.write_bytes(original + b"\n")
                        with self.assertRaises(oc.NeedsRevalidation):
                            resume_local_context(project.root, ref)
                    finally:
                        path.write_bytes(original)
            for path in (peer_git / "commondir", peer_git / "gitdir"):
                original = path.read_bytes()
                try:
                    path.write_text("invalid", encoding="utf-8")
                    with self.assertRaises((oc.NeedsRevalidation, OperationError, OSError)):
                        resume_local_context(project.root, ref)
                finally:
                    path.write_bytes(original)
            # Correctly signed legacy material must not silently gain the profile.
            snapshot = dict(state["snapshot"])
            snapshot.pop("currentness_profile")
            snapshot_ref = "orrery/operation-inputs-v1/" + oc.digest(snapshot) + ".json"
            oc.publish(common / snapshot_ref, snapshot)
            material = local._signed_material(prepared["descriptor"], "context_sha256")
            material.update(context_id="legacy-profile", source_fingerprints=[{"ref": "git/" + snapshot_ref, "sha256": oc.digest(snapshot)}])
            host.archive.store(material, host.catalog)
            with self.assertRaisesRegex(oc.NeedsRevalidation, "legacy currentness"):
                resume_local_context(project.root, "legacy-profile")
        # A genuinely separate process resumes and queries with Git prohibited.
        runner = "from unittest import mock; mock.patch('subprocess.run',side_effect=AssertionError('ordinary Git')).start(); from project_orrery_cli.operations import main; import sys; raise SystemExit(main(sys.argv[1:]))"
        result = subprocess.run([sys.executable, "-c", runner, "query", "--project", str(project.root), "--context-ref", ref],
            capture_output=True, text=True, timeout=30,
            env={**os.environ, "PYTHONPATH": os.pathsep.join([str(CORE), str(ROOT / 'packages/project-orrery-cli/src')])})
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertEqual(json.loads(result.stdout)["source_write_authority"], "not-granted")
        extra = project.fixture.root / "multi-extra"
        project.git("worktree", "add", "-b", "codex/multi-extra", str(extra), baseline)
        with mock.patch("subprocess.run", side_effect=AssertionError("ordinary membership Git")):
            with self.assertRaises(oc.NeedsRevalidation):
                resume_local_context(project.root, ref)
        project.git("worktree", "remove", str(extra))
        self.assertEqual(op.query_operations(resume_local_context(project.root, ref))["cursor"]["revision"], 1)
        project.git("worktree", "remove", str(linked[1]))
        with mock.patch("subprocess.run", side_effect=AssertionError("ordinary removed-member Git")):
            with self.assertRaises(oc.NeedsRevalidation):
                resume_local_context(project.root, ref)
        # Fresh prepare does not reuse the earlier absence of conflicts. First
        # stale participation is Unknown; after native registration it is Direct.
        (linked[0] / "feature.txt").write_text("actual conflicting untracked path", encoding="utf-8")
        with self.assertRaisesRegex(oc.NeedsRevalidation, "fresh native"):
            project.prepare()
        candidate = project.root
        project.root = linked[0]
        project.participation_revision = 1
        project.admit(workstream="peer-0", writes=["peer-0.txt"])
        project.root = candidate
        with self.assertRaisesRegex(oc.NeedsRevalidation, "fresh native"):
            project.prepare()


class DirectoryBoundTests(unittest.TestCase):
    """Lazy synthetic entries test enumeration only, not project admission."""

    def assert_stops(self, directory, rejecting_entry, action):
        from types import SimpleNamespace
        consumed = []
        def entries():
            for index in range(rejecting_entry):
                consumed.append(index)
                # Non-receipts still count toward the total directory bound.
                name = (".hidden-", "unknown-", ".writer.lock-")[index % 3] + str(index)
                yield SimpleNamespace(path=str(directory / name))
            raise AssertionError("enumeration continued after the rejecting entry")
        scan = mock.MagicMock()
        scan.__enter__.return_value = entries()
        with mock.patch("os.scandir", return_value=scan) as scandir, \
                mock.patch("subprocess.run", side_effect=AssertionError("directory check launched process")), \
                self.assertRaisesRegex(oc.NeedsRevalidation, "directory entry bound"):
            action()
        self.assertEqual(len(consumed), rejecting_entry)
        scandir.assert_called_once_with(directory)
        scan.__exit__.assert_called_once()

    def test_layout_stops_at_33rd_linked_peer(self):
        from project_orrery_core import local_operation_adapter as local
        with tempfile.TemporaryDirectory(prefix="orrery-bound-layout-") as directory:
            root = Path(directory)
            peers = root / ".git/worktrees"
            peers.mkdir(parents=True)
            self.assertEqual(local._layout(root), (root, root / ".git"))
            self.assert_stops(peers, 33, lambda: local._layout(root))

    def test_linked_layout_accepts_one_peer_and_stops_at_33rd(self):
        from project_orrery_core import local_operation_adapter as local
        with tempfile.TemporaryDirectory(prefix="orrery-bound-linked-") as directory:
            base = Path(directory)
            root, common = base / "candidate", base / "primary/.git"
            gitdir = common / "worktrees/candidate"
            root.mkdir()
            gitdir.mkdir(parents=True)
            (root / ".git").write_text("gitdir: " + str(gitdir), encoding="utf-8")
            (gitdir / "commondir").write_text("../..", encoding="utf-8")
            (gitdir / "gitdir").write_text(str(root / ".git"), encoding="utf-8")
            self.assertEqual(local._layout(root), (root, common))
            self.assert_stops(gitdir.parent, 33, lambda: local._layout(root))

    def linked_layout(self, base, count):
        primary = base / "primary"
        common = primary / ".git"
        (common / "worktrees").mkdir(parents=True)
        members = []
        for index in range(count):
            root = base / f"member-{index:02d}"
            gitdir = common / "worktrees" / root.name
            root.mkdir()
            gitdir.mkdir()
            (root / ".git").write_text("gitdir: " + str(gitdir), encoding="utf-8")
            (gitdir / "commondir").write_text("../..", encoding="utf-8")
            (gitdir / "gitdir").write_text(str(root / ".git"), encoding="utf-8")
            members.append((root, gitdir))
        return primary, common, members

    def test_primary_and_every_linked_member_accept_18_and_32(self):
        from project_orrery_core import local_operation_adapter as local
        for count in (18, 32):
            with self.subTest(count=count), tempfile.TemporaryDirectory(prefix="orrery-capacity-") as directory:
                primary, common, members = self.linked_layout(Path(directory), count)
                with mock.patch("subprocess.run", side_effect=AssertionError("layout launched process")):
                    self.assertEqual(local._members(common), [(primary, common), *members])
                    for root in (primary, *(root for root, _ in members)):
                        self.assertEqual(local._layout(root), (root, common))

    def test_real_33_member_directory_rejects_primary_and_linked(self):
        from project_orrery_core import local_operation_adapter as local
        with tempfile.TemporaryDirectory(prefix="orrery-capacity-") as directory:
            primary, _, members = self.linked_layout(Path(directory), 33)
            with mock.patch("subprocess.run", side_effect=AssertionError("layout launched process")):
                for root in (primary, members[-1][0]):
                    with self.subTest(root=root.name), self.assertRaisesRegex(oc.NeedsRevalidation, "directory entry bound"):
                        local._layout(root)

    def test_invalid_last_member_is_not_filtered_or_redirected(self):
        from project_orrery_core import local_operation_adapter as local
        with tempfile.TemporaryDirectory(prefix="orrery-capacity-") as directory:
            primary, common, members = self.linked_layout(Path(directory), 18)
            root, gitdir = members[-1]
            mutations = ((gitdir / "commondir", "../../elsewhere"),
                         (gitdir / "gitdir", str(members[0][0] / ".git")),
                         (root / ".git", "gitdir: " + str(members[0][1])))
            with mock.patch("subprocess.run", side_effect=AssertionError("layout launched process")):
                for path, changed in mutations:
                    original = path.read_bytes()
                    path.write_text(changed, encoding="utf-8")
                    try:
                        for target in (primary, members[0][0]):
                            with self.subTest(path=path, target=target), self.assertRaisesRegex(oc.NeedsRevalidation, "locator"):
                                local._layout(target)
                    finally:
                        path.write_bytes(original)
                self.assertEqual(local._layout(root), (root, common))

    def test_reparse_member_metadata_fails_closed(self):
        from types import SimpleNamespace
        from project_orrery_core import local_operation_adapter as local
        from project_orrery_core.feedback_coverage import FeedbackCoverageError
        with tempfile.TemporaryDirectory(prefix="orrery-capacity-") as directory:
            primary, _, members = self.linked_layout(Path(directory), 18)
            unsafe = members[-1][1]
            original_lstat = Path.lstat
            def lstat(path, *args, **kwargs):
                info = original_lstat(path, *args, **kwargs)
                if path == unsafe:
                    # Inject the OS reparse flag, retaining the actual directory mode.
                    return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=1024)
                return info
            with mock.patch.object(Path, "lstat", lstat), \
                    mock.patch("subprocess.run", side_effect=AssertionError("layout launched process")):
                for target in (primary, members[0][0]):
                    with self.subTest(target=target), self.assertRaisesRegex(FeedbackCoverageError, "unsafe"):
                        local._layout(target)

    def test_participation_preflight_stops_before_native_scan(self):
        from project_orrery_core import local_operation_adapter as local
        with tempfile.TemporaryDirectory(prefix="orrery-bound-participation-") as directory:
            root = Path(directory)
            common = root / ".git"
            parent = common / "orrery/worktree-participation-v1"
            parent.mkdir(parents=True)
            self.assert_stops(parent, local._MAX_PARTICIPATION_ENTRIES + 1,
                              lambda: local._coordination_inputs(root, common))

    def test_context_archive_stops_at_512th_entry(self):
        from project_orrery_core import local_operation_adapter as local
        with tempfile.TemporaryDirectory(prefix="orrery-bound-context-") as directory:
            issuer = mock.Mock(directory=Path(directory) / "issuer")
            archive = local._ContextArchive(issuer)
            archive.directory.mkdir()
            catalog = {}
            record = {"context_id": "context-" + "1" * 32}
            with mock.patch.object(op, "validate_catalog"), mock.patch.object(local, "_seal", return_value=record), \
                    mock.patch.object(local, "publish", side_effect=AssertionError("overfull archive wrote")):
                self.assert_stops(archive.directory, 512,
                    lambda: archive.store({"registry_sha256": oc.digest(catalog)}, catalog))

    def test_feedback_source_stops_before_filtering_non_receipts(self):
        with tempfile.TemporaryDirectory(prefix="orrery-bound-feedback-") as directory:
            archive = mock.Mock(directory=Path(directory))
            current = {"record": {"adapter": "local", "mode": "write"},
                       "snapshot": {"grant": {"permitted_operation_kinds": ["feedback"]}},
                       "host": mock.Mock(sources_archive=archive)}
            with mock.patch.object(op, "require_context", return_value=current):
                self.assert_stops(archive.directory, 257, lambda: op.authorize_feedback_append(None, {}))
            archive.load.assert_not_called()


class LocalIssuerTests(unittest.TestCase):
    def test_private_persistent_issuer_and_independent_process(self):
        with tempfile.TemporaryDirectory(prefix="orrery-local-issuer-") as directory:
            common = Path(directory) / ".git"
            common.mkdir()
            with mock.patch("subprocess.run", side_effect=AssertionError("ordinary path launched process")):
                issuer = _LocalIssuer(common, create=True)
                key_id = issuer.key_id
                signature = issuer.sign({"mode": "read", "revision": 1})
                second = _LocalIssuer(common)
                self.assertEqual(second.key_id, key_id)
                second.verify({"revision": 1, "mode": "read"}, signature)
                with self.assertRaises(OperationError):
                    second.verify({"revision": 1, "mode": "write"}, signature)
                self.assertEqual(_LocalIssuer(common, create=True).key_id, key_id)
            script = (
                "import json,sys; from pathlib import Path; from unittest import mock; "
                "from project_orrery_core.local_operation_adapter import _LocalIssuer; "
                "guard=mock.patch('subprocess.run',side_effect=AssertionError('unexpected process')); guard.start(); "
                "issuer=_LocalIssuer(Path(sys.argv[1])); "
                "issuer.verify({'mode':'read','revision':1},sys.argv[2]); "
                "print(json.dumps({'key_id':issuer.key_id,'git_calls':0}))"
            )
            result = subprocess.run([sys.executable, "-c", script, str(common), signature],
                                    env={**os.environ, "PYTHONPATH": str(CORE)},
                                    capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(result.stdout), {"key_id": key_id, "git_calls": 0})
            self.assertEqual(len(issuer.path.read_bytes()), 32)

    def test_key_length_replacement_and_public_permissions_fail_closed(self):
        with tempfile.TemporaryDirectory(prefix="orrery-local-issuer-") as directory:
            common = Path(directory) / ".git"
            common.mkdir()
            issuer = _LocalIssuer(common, create=True)
            original = issuer.path.read_bytes()
            issuer.path.write_bytes(b"short")
            with self.assertRaises(OperationError):
                issuer.sign({})
            issuer.path.write_bytes(original)
            if os.name != "nt":
                issuer.path.chmod(0o644)
                with self.assertRaisesRegex(OperationError, "permissions"):
                    _LocalIssuer(common)
                issuer.path.chmod(0o600)
            old = issuer.path.with_name("preserved.key")
            issuer.path.rename(old)
            with self.assertRaises((OperationError, ValueError, OSError)):
                issuer.sign({})
            replacement = _LocalIssuer(common, create=True)
            with self.assertRaisesRegex(OperationError, "identity"):
                issuer.sign({})
            self.assertNotEqual(replacement.path.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
