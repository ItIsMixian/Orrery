"""Pure native-writer concurrency checks with disposable files and no Git.

Git identity/overlap observations are supplied fixtures. The session CAS, lock,
backup, schema checks and participation event-chain publication are real.
"""
from __future__ import annotations

import ast
import copy
import json
import os
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/project-orrery-core/src"))
from project_orrery_core import collaboration as c, review, worktree_participation as p


class MetadataSyncConcurrencyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="orrery-session-cas-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "private/worktree.json"
        self.part = self.root / "private/participation"
        self.identity = dict(worktree_id="local-fixture", branch="refs/heads/codex/fixture",
            head="a" * 40, integration_ref="refs/heads/main", integration_oid="a" * 40,
            merge_base="a" * 40, dirty_fingerprint="b" * 64, is_primary=False, dirty=False)
        self.mock("subprocess.Popen", side_effect=AssertionError("pure test attempted subprocess"))
        self.mock(c, "worktree_session_path", return_value=self.path)
        self.mock(c, "load_collaboration_config", return_value=SimpleNamespace(project_mode="personal"))
        self.mock(c, "inspect_worktree_identity", side_effect=lambda *a, **k: copy.deepcopy(self.identity))
        self.mock(c, "load_subsystem_registry", return_value={"entries": []})
        session = c.build_workstream_session(self.root, workstream_id="task-one", primary_subsystem_id="unmapped",
            expected_writes=["code.py"], governing_docs=["docs/plan.md"],
            validation_surfaces=["docs/validation/old.md"], evidence_freshness="current")
        session.update(scope_fingerprint="c" * 64, findings=[], finding_history=[],
                       review_package_id="review-old", review_package_content_hash="d" * 64)
        c._write_private_session(self.root, session)
        self.mock(c, "inspect_worktree_status", side_effect=lambda *a, **k: self.status())
        self.mock(p, "participation_storage_root", return_value=self.part)
        self.mock(p, "_current_identity", side_effect=lambda *a: (copy.deepcopy(self.identity), self.read(), "current"))
        self.mock(c, "inspect_worktree_overlap", side_effect=lambda *a, **k: self.overlap())

    def mock(self, target, attribute=None, **kwargs):
        item = patch(target, **kwargs) if attribute is None else patch.object(target, attribute, **kwargs)
        value = item.start()
        self.addCleanup(item.stop)
        return value

    def read(self):
        return json.loads(self.path.read_bytes())

    def status(self):
        return {"identity": copy.deepcopy(self.identity), "session": {"state": "current", "record": self.read(),
                                                                      "path": str(self.path)}}

    def overlap(self):
        session = self.read()
        scope = {key: session[key] for key in ("workstream_id", "worktree_id", "member_id", "host_id", "branch",
            "head", "integration_ref", "integration_oid", "merge_base", "scope_revision", "governing_docs",
            "validation_surfaces", "scope_fingerprint", "visibility", "observability", "captured_at")}
        scope.update(schema_version=1, contract_type="scope-observation", declared_subsystem_ids=["unmapped"],
                     derived_subsystem_ids=[], path_entries=[])
        return {"current_scope": scope, "findings": [], "inherited_frozen_ancestor_ids": []}

    def test_two_native_writers_only_one_wins_without_losing_fields(self):
        old = self.read()
        barrier = threading.Barrier(2)
        def same_snapshot(*args, **kwargs):
            snapshot = self.status()
            barrier.wait(timeout=3)
            return snapshot
        def outcome(call):
            try:
                call()
                return "written"
            except c.SessionConflictError:
                return "conflict"
        with patch.object(c, "inspect_worktree_status", side_effect=same_snapshot), \
             patch.object(c, "load_adapter_capabilities", return_value={"attach": True, "adapter_id": "fixture"}):
            with ThreadPoolExecutor(max_workers=2) as executor:
                futures = [executor.submit(outcome, lambda: c.transition_workstream_session(self.root,
                               reason="fixture pause", runtime_condition="paused")),
                           executor.submit(outcome, lambda: c.attach_platform_session(self.root,
                               adapter_manifest=self.root / "unused", platform_session_id="fixture-session"))]
                self.assertCountEqual([f.result(timeout=5) for f in futures], ["written", "conflict"])
        result = self.read()
        for key in ("validation_surfaces", "review_package_id", "review_package_content_hash", "finding_history"):
            self.assertEqual(result[key], old[key])
        self.assertEqual(result["lifecycle_revision"], old["lifecycle_revision"] + 1)

    def test_review_and_scope_share_the_same_full_object_cas(self):
        old = self.read()
        decision_dir = self.root / "decisions"
        decision_dir.mkdir()
        original_writer = review._write_private_session
        winner = {}
        def scope_wins(*args, **kwargs):
            winner.update(c.refresh_workstream_scope(self.root))
            return original_writer(*args, **kwargs)
        with patch.object(review, "inspect_review_package_freshness", return_value={"fresh": True, "package": {
                "author_member_id": "local-owner", "package_id": "review-" + "d" * 24, "content_hash": "e" * 64}}), \
             patch.object(review, "_decision_directory", return_value=decision_dir), \
             patch.object(review, "_repository_root", return_value=self.root), \
             patch.object(review, "inspect_worktree_status", side_effect=lambda *a: self.status()), \
             patch.object(review, "_write_private_session", side_effect=scope_wins):
            with self.assertRaises(c.SessionConflictError):
                review.record_review_decision(self.root, package="fixture", action="hold", actor_id="local-owner",
                                              reason="fixture", evidence_refs=["fixture:review"])
        self.assertEqual(self.read(), winner["session"])
        self.assertEqual(self.read()["review_package_id"], old["review_package_id"])
        self.assertEqual(self.read()["runtime_condition"], "active")

    def test_all_existing_session_consumers_supply_the_captured_version(self):
        for module in (c, review):
            tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
            calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and
                     isinstance(node.func, ast.Name) and node.func.id == "_write_private_session"]
            self.assertEqual(len(calls), 6 if module is c else 3)
            self.assertEqual(sum("expected_session" not in {k.arg for k in call.keywords}
                                 for call in calls), 1 if module is c else 0)
            for call in calls:
                keys = {keyword.arg for keyword in call.keywords}
                self.assertIn("expected_identity", keys)
                if "expected_session" not in keys:
                    self.assertIs(module, c)  # Only the create-only entry may omit it.
            if module is review:
                self.assertTrue(all("expected_session" in {k.arg for k in call.keywords} for call in calls))

    def test_existing_session_cannot_be_rebuilt_or_blindly_overwritten(self):
        before = self.path.read_bytes()
        with self.assertRaises(c.SessionConflictError):
            c._write_private_session(self.root, self.read())
        with self.assertRaises(c.SessionConflictError):
            c.write_workstream_session(self.root, workstream_id="task-one", primary_subsystem_id="unmapped")
        self.assertEqual(self.path.read_bytes(), before)

    def test_local_fixture_readmission_preserves_history_and_captured_preimage(self):
        from tests.test_local_operation_adapter import LocalProject
        fixture = LocalProject.__new__(LocalProject)
        fixture.root = self.root
        fixture.participation_revision = 0
        old = self.read()
        def observation(*args, **kwargs):
            result = self.overlap()["current_scope"]
            result["scope_revision"] = kwargs["session"]["scope_revision"]
            return result
        with patch.object(c, "write_workstream_session", side_effect=AssertionError("rebuild")), \
             patch.object(c, "collect_scope_observation", side_effect=observation):
            fixture.admit(scope_revision=2)
            first = self.read()
            fixture.admit()
        final = self.read()
        self.assertEqual(final["scope_revision"], 2)
        self.assertEqual(fixture.participation_revision, 2)
        for key in old:
            if key not in ("scope_revision", "scope_observation", "scope_fingerprint", "captured_at"):
                self.assertEqual(final[key], old[key], key)
        backups = self.path.parent / "session-backups"
        self.assertTrue(any(json.loads(path.read_bytes()) == old for path in backups.iterdir()))
        self.assertTrue(any(json.loads(path.read_bytes()) == first for path in backups.iterdir()))

    def test_scope_rejects_stale_requested_version_before_overlap(self):
        with patch.object(c, "inspect_worktree_overlap", side_effect=AssertionError("unexpected overlap")):
            with self.assertRaises(c.SessionConflictError):
                c.refresh_workstream_scope(self.root, expected_session_version="0" * 64)

    def test_scope_unknown_is_retained_without_automatic_confirmation(self):
        overlap = self.overlap()
        scope = overlap["current_scope"]
        other = {**scope, "workstream_id": "unknown-peer", "member_id": "unknown-member"}
        overlap["findings"] = [c._finding_material("unknown", scope, other)]
        with patch.object(c, "inspect_worktree_overlap", return_value=overlap), \
             patch.object(c, "acknowledge_overlap_finding", side_effect=AssertionError("automatic confirmation")):
            result = c.refresh_workstream_scope(self.root)
        self.assertFalse(result["local_work_allowed"])
        self.assertTrue(result["review_ready_blocked"])
        self.assertEqual(result["findings"][0]["kind"], "unknown")
        self.assertEqual(result["findings"][0]["acknowledgements"], [])

    def test_identity_drift_during_scope_refuses_without_replacing_session(self):
        before = self.path.read_bytes()
        def drift(*args, **kwargs):
            result = self.overlap()
            self.identity["head"] = "f" * 40
            return result
        with patch.object(c, "inspect_worktree_overlap", side_effect=drift):
            with self.assertRaises(c.SessionConflictError):
                c.refresh_workstream_scope(self.root)
        self.assertEqual(self.path.read_bytes(), before)

    def test_backup_preserves_exact_bytes_and_failed_replace_is_retryable(self):
        old = self.read()
        before = self.path.read_bytes()
        updated = {**old, "runtime_condition": "paused"}
        with patch.object(c.os, "replace", side_effect=OSError("injected publication failure")):
            with self.assertRaises(ValueError):
                c._write_private_session(self.root, updated, expected_session=old)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertFalse((self.path.parent / ".worktree-session.lock").exists())
        result = c._write_private_session(self.root, updated, expected_session=old)
        self.assertEqual(Path(result["backup_path"]).read_bytes(), before)
        self.assertEqual(self.read(), updated)

    def test_backup_rejects_directory_and_file_reparse_attributes(self):
        old = self.read()
        before = self.path.read_bytes()
        directory = self.path.parent / "session-backups"
        directory.mkdir()
        destination = directory / (c.hashlib.sha256(before).hexdigest() + ".json")
        destination.write_bytes(before)
        original_lstat = Path.lstat
        for target in (directory, destination):
            with self.subTest(target=target.name):
                def reparse(path, *args, **kwargs):
                    metadata = original_lstat(path, *args, **kwargs)
                    if path == target:
                        return SimpleNamespace(st_mode=metadata.st_mode,
                            st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))
                    return metadata
                with patch.object(Path, "lstat", reparse), \
                     patch.object(c, "_replace_private_session", side_effect=AssertionError("unsafe publication")):
                    with self.assertRaises(c.SessionConflictError):
                        c._write_private_session(self.root, {**old, "runtime_condition": "paused"},
                                                 expected_session=old)
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(destination.read_bytes(), before)
                self.assertFalse((self.path.parent / ".worktree-session.lock").exists())

    def test_scope_keeps_nonempty_retired_findings_and_candidate_references(self):
        old = self.read()
        scope = self.overlap()["current_scope"]
        historical = c._finding_material("unknown", scope, {**scope, "workstream_id": "retired-peer"})
        historical.update(disposition="resolved", blocking=False, review_ready_blocked=False,
                          resolution_reason="overlap-condition-no-longer-present")
        retained = {**old, "finding_history": [historical]}
        c._write_private_session(self.root, retained, expected_session=old)
        result = c.refresh_workstream_scope(self.root)
        self.assertEqual(result["session"]["finding_history"], [historical])
        for key in ("review_package_id", "review_package_content_hash", "validation_surfaces"):
            self.assertEqual(result["session"][key], retained[key])

    def test_unknown_existing_lock_is_not_deleted(self):
        lock = self.path.parent / ".worktree-session.lock"
        lock.write_bytes(b"unknown owner")
        with self.assertRaises(c.SessionConflictError):
            c._write_private_session(self.root, self.read(), expected_session=self.read())
        self.assertEqual(lock.read_bytes(), b"unknown owner")

    def declare(self):
        return p.declare_worktree_participation(self.root, participant_kind="workstream", workstream_id="task-one",
                                               workstream_role="primary")

    def test_participation_rejects_session_and_identity_drift(self):
        self.declare()
        old = self.read()
        changed = {**old, "runtime_condition": "paused"}
        def drift(*args):
            c._write_private_session(self.root, changed, expected_session=old)
            return copy.deepcopy(self.identity), old, "current"
        with patch.object(p, "_current_identity", side_effect=drift):
            with self.assertRaises(c.SessionConflictError):
                p.transition_worktree_participation(self.root, expected_revision=1)
        with self.assertRaises(c.SessionConflictError):
            p.transition_worktree_participation(self.root, expected_revision=1,
                                                expected_identity={**self.identity, "head": "f" * 40})
        self.assertEqual(len(p._read_histories(self.part)["local-fixture"]), 1)

    def test_participation_rechecks_identity_inside_chain_lock(self):
        self.declare()
        original = p._validate_append_cas
        def drift(*args):
            original(*args)
            self.identity["head"] = "f" * 40
        with patch.object(p, "_validate_append_cas", side_effect=drift):
            with self.assertRaises(c.SessionConflictError):
                p.transition_worktree_participation(self.root, expected_revision=1)
        self.assertEqual(len(p._read_histories(self.part)["local-fixture"]), 1)
        self.assertFalse((self.path.parent / ".worktree-session.lock").exists())
        self.assertFalse((self.part / ".locks/local-fixture.lock").exists())

    def test_scope_success_participation_failure_resumes_only_remaining_step(self):
        self.declare()
        result = c.refresh_workstream_scope(self.root)
        before = self.path.read_bytes()
        arguments = dict(expected_revision=1, expected_session_version=result["session_version"],
                         expected_identity=self.identity)
        with patch.object(p, "_append_participation", side_effect=OSError("injected interruption")):
            with self.assertRaises(OSError):
                p.transition_worktree_participation(self.root, **arguments)
        self.assertEqual(self.path.read_bytes(), before)
        replay = p.transition_worktree_participation(self.root, **arguments)
        self.assertEqual(replay["event"]["revision"], 2)
        with self.assertRaises(p.WorktreeParticipationError):
            p.transition_worktree_participation(self.root, **arguments)
        self.assertEqual(len(p._read_histories(self.part)["local-fixture"]), 2)
        self.assertEqual(self.path.read_bytes(), before)

    def test_participation_dry_run_does_not_create_files(self):
        before = {str(path.relative_to(self.root)): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = p.declare_worktree_participation(self.root, participant_kind="workstream", workstream_id="task-one",
                                                 workstream_role="primary", apply=False)
        self.assertFalse(result["writes_performed"])
        self.assertEqual(before, {str(path.relative_to(self.root)): path.read_bytes()
                                 for path in self.root.rglob("*") if path.is_file()})

    def test_participation_lost_receipt_does_not_duplicate_event(self):
        self.declare()
        original = p._append_participation
        def lose_receipt(*args, **kwargs):
            original(*args, **kwargs)
            raise OSError("receipt lost after durable append")
        with patch.object(p, "_append_participation", side_effect=lose_receipt):
            with self.assertRaises(OSError):
                p.transition_worktree_participation(self.root, expected_revision=1)
        with self.assertRaises(p.WorktreeParticipationError):
            p.transition_worktree_participation(self.root, expected_revision=1)
        self.assertEqual(len(p._read_histories(self.part)["local-fixture"]), 2)


class NativeMetadataSyncTests(unittest.TestCase):
    def test_local_fixture_readmission_and_second_scope_use_real_prepare(self):
        from tests.test_local_operation_adapter import LocalProject
        native_popen, calls = subprocess.Popen, []
        def counted(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError("fixture migration 500-process total budget exceeded")
            calls.append(args[0])
            return native_popen(*args, **kwargs)
        with patch("subprocess.Popen", side_effect=counted):
            fixture = LocalProject()
            try:
                old = c.inspect_worktree_status(fixture.root)["session"]["record"]
                fixture.admit()
                fixture.grant["scope_revision"] = 2
                fixture.author_update()
                fixture.admit(scope_revision=2)
                final = c.inspect_worktree_status(fixture.root)["session"]["record"]
                for key in old:
                    if key not in ("scope_revision", "scope_observation", "scope_fingerprint", "captured_at"):
                        self.assertEqual(final[key], old[key], key)
                self.assertEqual(final["scope_revision"], 2)
                self.assertEqual(fixture.participation_revision, 3)
                prepared = fixture.prepare()
                self.assertIn("context", prepared)
            finally:
                fixture.close()
        print("fixture migration total subprocesses:", len(calls), flush=True)

    def test_commit_then_conditional_scope_and_participation_preserve_binding_history(self):
        with tempfile.TemporaryDirectory(prefix="orrery-native-metadata-") as temporary:
            base = Path(temporary)
            root, target = base / "project", base / "worker"
            root.mkdir()
            environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
            environment.update(GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
                GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid",
                GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            native_popen, calls = subprocess.Popen, []
            def counted(*args, **kwargs):
                if len(calls) >= 500:
                    raise AssertionError("metadata sync 500-process total budget exceeded")
                calls.append(args[0])
                return native_popen(*args, **kwargs)
            def git(directory, *args):
                return subprocess.run(["git", "-C", str(directory), *args], check=True, capture_output=True,
                    text=True, timeout=15, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()
            with patch.dict(os.environ, environment, clear=True), patch("subprocess.Popen", side_effect=counted):
                git(root, "-c", "init.templateDir=", "init", "-q", "-b", "main")
                (root / ".project-orrery.json").write_text('{"name":"fixture","manifest_format":1}', encoding="utf-8")
                (root / "docs/state").mkdir(parents=True)
                (root / "tests").mkdir()
                (root / "tests/task.py").write_text("# retained delivery\n", encoding="utf-8")
                (root / "docs/plan.md").write_text("# Authorized fixture task\n", encoding="utf-8")
                (root / "docs/state/test-coverage.md").write_text("# Fixture state\n", encoding="utf-8")
                (root / "AGENTS.md").write_text("# Fixture\n\n## tests\n\n**ID**: `test-coverage`\n\n"
                    "**Truth**: `tests/`.\n\n**Dig**: [State](docs/state/test-coverage.md).\n", encoding="utf-8")
                git(root, "add", ".")
                git(root, "-c", "core.hooksPath=", "commit", "-qm", "fixture authority")
                git(root, "worktree", "add", "-b", "codex/worker", str(target), "main")
                c.write_workstream_session(target, workstream_id="fixture-task", primary_subsystem_id="test-coverage",
                    expected_writes=["tests/task.py"], governing_docs=["docs/plan.md"],
                    validation_surfaces=["docs/validation/retained.md"])
                p.declare_worktree_participation(target, participant_kind="workstream",
                    workstream_id="fixture-task", workstream_role="primary")
                initial = c.refresh_workstream_scope(target)
                self.assertTrue(initial["local_work_allowed"], initial)
                session_path = Path(initial["session_path"])
                before = session_path.read_bytes()
                old = initial["session"]
                (target / "tests/task.py").write_text("# retained delivery\n# new authorized change\n", encoding="utf-8")
                git(target, "add", "tests/task.py")
                git(target, "-c", "core.hooksPath=", "commit", "-qm", "authorized fixture change")
                changed = c.inspect_worktree_status(target)
                self.assertEqual(changed["session"]["state"], "stale")
                synced = c.refresh_workstream_scope(target, expected_session_version=initial["session_version"],
                                                     expected_identity=changed["identity"])
                self.assertTrue(synced["local_work_allowed"], synced)
                self.assertEqual(Path(synced["backup_path"]).read_bytes(), before)
                for key in ("workstream_id", "lifecycle_phase", "lifecycle_revision", "validation_surfaces",
                            "governing_docs", "expected_writes", "finding_history"):
                    self.assertEqual(synced["session"].get(key), old.get(key))
                transitioned = p.transition_worktree_participation(target, expected_revision=1,
                    expected_session_version=synced["session_version"], expected_identity=changed["identity"])
                self.assertEqual(transitioned["event"]["revision"], 2)
                final = c.inspect_worktree_status(target)
                self.assertEqual(final["session"]["state"], "current")
                self.assertEqual(p.inspect_participation_identity(target, identity=final["identity"],
                    session=final["session"]["record"], session_state="current")["status"], "current")
                manifest = ROOT / "adapters/codex/adapter-manifest.json"
                attached = c.attach_platform_session(target, adapter_manifest=manifest,
                                                     platform_session_id="fixture-local-session")
                self.assertEqual(attached["session"]["platform_session"]["session_id"], "fixture-local-session")
                with self.assertRaises(c.SessionConflictError):
                    p.transition_worktree_participation(target, expected_revision=2,
                                                        expected_session_version=synced["session_version"])
                self.assertEqual(len(p._read_histories(p.participation_storage_root(target))[
                    transitioned["event"]["participation_id"]]), 2)
                print("native metadata commit/scope/participation/binding processes:", len(calls), flush=True)


if __name__ == "__main__":
    unittest.main()
