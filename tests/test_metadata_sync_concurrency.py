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
            merge_base="a" * 40, dirty_fingerprint="b" * 64, is_primary=False, dirty=False,
            member_id="local-owner", host_id="local-host", worktree_path=str(self.root))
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
            self.assertEqual(len(calls), 8 if module is c else 3)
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

    def append_observations(self, *, peers=(), unavailable=(), authority=False, exclusive=False):
        def observation(*args, **kwargs):
            session = kwargs.get("session", self.read())
            scope = self.overlap()["current_scope"]
            scope["scope_revision"] = kwargs.get("scope_revision", session["scope_revision"])
            scope["path_entries"] = [dict(path=path, is_pattern=False, sources=["expected"],
                committed_last_oid=None, subsystem_ids=[], authority_surfaces=["fixture-authority"] if authority else [],
                exclusive_resource_ids=["fixture-exclusive"] if exclusive else [])
                for path in session["expected_writes"]]
            scope["scope_fingerprint"] = c._canonical_json_hash(b"fixture-scope", {
                "paths": session["expected_writes"], "revision": scope["scope_revision"]})
            return scope
        def overlap(*args, **kwargs):
            current = observation()
            scopes = [current, *peers]
            computed = c.compute_overlap_findings(scopes, unavailable_peers=unavailable)
            return {**computed, "scopes": scopes, "current_scope": current,
                    "unavailable_peers": list(unavailable), "inherited_frozen_ancestor_ids": []}
        self.mock(c, "collect_scope_observation", side_effect=observation)
        self.mock(c, "inspect_worktree_overlap", side_effect=overlap)

    def append(self, **overrides):
        old = self.read()
        arguments = dict(added_paths=["new.py"], expected_session_version=c.workstream_session_version(old),
            expected_scope_revision=old["scope_revision"], expected_identity=copy.deepcopy(self.identity),
            reason="existing approved fixture Plan: next bounded path")
        arguments.update(overrides)
        return c.append_workstream_scope(self.root, **arguments)

    def test_append_preserves_non_scope_fields_and_legacy_shape_until_fresh(self):
        from jsonschema import Draft202012Validator
        from project_orrery_core.schema import COLLABORATION_SCHEMA
        self.append_observations()
        c.refresh_workstream_scope(self.root)
        before_history = self.read()
        scope = self.overlap()["current_scope"]
        historical = c._finding_material("unknown", scope, {**scope, "workstream_id": "retired-peer"})
        historical.update(disposition="resolved", blocking=False, review_ready_blocked=False,
                          resolution_reason="overlap-condition-no-longer-present")
        c._write_private_session(self.root, {**before_history, "finding_history": [historical]},
                                 expected_session=before_history)
        with patch.object(c, "load_adapter_capabilities", return_value={"attach": True, "adapter_id": "fixture"}):
            c.attach_platform_session(self.root, adapter_manifest=self.root / "unused", platform_session_id="retained")
        c.transition_workstream_session(self.root, reason="retained pause", runtime_condition="paused")
        old, raw = self.read(), self.path.read_bytes()
        result = self.append(added_paths=["new.py", "next.py"])
        new = self.read()
        self.assertEqual(new["expected_writes"], ["code.py", "new.py", "next.py"])
        self.assertEqual(new["scope_revision"], old["scope_revision"] + 1)
        self.assertEqual(Path(result["backup_path"]).read_bytes(), raw)
        for key in old:
            if key not in ("expected_writes", "scope_revision", "captured_at", "last_scope_expansion"):
                self.assertEqual(new[key], old[key], key)
        self.assertEqual(set(new), set(old))
        self.assertNotIn("scope_release_history", new)
        legacy = copy.deepcopy(COLLABORATION_SCHEMA)
        del legacy["$defs"]["workstream_session"]["properties"]["scope_release_history"]
        self.assertTrue(Draft202012Validator(legacy).is_valid(new))
        self.assertTrue(result["writes_performed"])
        self.assertFalse(result["local_work_allowed"])
        self.assertTrue(result["fresh_required"])
        self.assertEqual(c._session_scope_gate(new), {"allowed": False, "reason": "scope-revision-requires-fresh"})
        with patch.object(c, "load_adapter_capabilities", return_value={"attach": True, "adapter_id": "fixture"}):
            route = c.plan_adapter_session_route(self.root, adapter_manifest=self.root / "unused",
                                                  platform_session_id="retained")
        self.assertEqual(route["decision"], "block")
        self.assertEqual(route["reason"], "scope-revision-requires-fresh")
        fresh = c.refresh_workstream_scope(self.root)
        self.assertTrue(fresh["local_work_allowed"])
        self.assertTrue(c._session_scope_gate(fresh["session"])["allowed"])
        self.assertEqual([item["path"] for item in fresh["scope"]["path_entries"]], new["expected_writes"])

    def test_append_rejects_unsafe_duplicate_existing_and_unbounded_paths(self):
        raw = self.path.read_bytes()
        for paths in ([], ["code.py"], ["new.py", "new.py"], ["../new.py"], ["new.py:stream"],
                      ["./new.py"], [".git/config"], ["*.py"], ["x" * 1025], ["new.py."],
                      ["NUL.txt"], ["new\x00.py"], ["x.py"] * 129, ["sub\\new.py"], ["/new.py"]):
            with self.subTest(paths=paths), self.assertRaises(ValueError):
                self.append(added_paths=paths)
            self.assertEqual(self.path.read_bytes(), raw)
        for options in ({"reason": " "}, {"reason": "x" * 513}, {"confirm_l2": "true"},
                        {"confirmation_source": "central"}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                self.append(**options)
        if os.name == "nt":
            with self.assertRaises(ValueError):
                self.append(added_paths=["NEW.py", "new.py"])
            with self.assertRaises(ValueError):
                self.append(added_paths=["CODE.py"])
        self.assertEqual(self.path.read_bytes(), raw)

    def test_append_rejects_stale_conditions_before_overlap_and_preserves_winner(self):
        raw = self.path.read_bytes()
        with patch.object(c, "inspect_worktree_overlap", side_effect=AssertionError("stale conditions read peers")):
            for options in ({"expected_session_version": "0" * 64}, {"expected_scope_revision": 99},
                            {"expected_scope_revision": True}, {"expected_identity": {}}, {"expected_identity": None}):
                with self.subTest(options=options), self.assertRaises(c.SessionConflictError):
                    self.append(**options)
        self.assertEqual(self.path.read_bytes(), raw)
        self.append_observations()
        writer, old = c._write_private_session, self.read()
        def race(*args, **kwargs):
            writer(self.root, {**old, "runtime_condition": "paused"}, expected_session=old)
            return writer(*args, **kwargs)
        with patch.object(c, "_write_private_session", side_effect=race), self.assertRaises(c.SessionConflictError):
            self.append()
        self.assertEqual(self.read(), {**old, "runtime_condition": "paused"})
        self.assertFalse((self.path.parent / ".worktree-session.lock").exists())

    def test_append_rejects_identity_drift_replay_and_foreign_targets(self):
        self.append_observations()
        raw = self.path.read_bytes()
        for fields in ({"member_id": "foreign"}, {"host_id": "foreign"}, {"is_primary": True},
                       {"worktree_path": str(self.root / "other")}):
            with self.subTest(fields=fields), patch.dict(self.identity, fields), self.assertRaises(ValueError):
                self.append()
        with patch.object(c, "load_collaboration_config", return_value=SimpleNamespace(project_mode="team")), \
             self.assertRaises(ValueError):
            self.append()
        collector = c.collect_scope_observation.side_effect
        def drift(*args, **kwargs):
            value = collector(*args, **kwargs)
            self.identity["head"] = "f" * 40
            return value
        with patch.object(c, "collect_scope_observation", side_effect=drift), self.assertRaises(c.SessionConflictError):
            self.append()
        self.assertEqual(self.path.read_bytes(), raw)
        self.identity["head"] = "a" * 40
        old_token = c.workstream_session_version(self.read())
        self.append()
        with self.assertRaises(c.SessionConflictError):
            self.append(expected_session_version=old_token)
        with self.assertRaises(ValueError):
            self.append()

    def test_append_rejects_unknown_even_with_local_confirmation(self):
        self.append_observations(unavailable=[{"workstream_id": "unknown-peer", "reason": "fixture-unavailable"}])
        raw = self.path.read_bytes()
        with patch.object(c, "acknowledge_overlap_finding", side_effect=AssertionError("Unknown confirmation")):
            for confirm in (False, True):
                result = self.append(confirm_l2=confirm)
                self.assertFalse(result["writes_performed"])
                self.assertFalse(result["local_work_allowed"])
                self.assertFalse(result["expansion"]["allowed"])
                self.assertEqual(result["findings"][0]["kind"], "unknown")
                self.assertEqual(result["findings"][0]["acknowledgements"], [])
        self.assertEqual(self.path.read_bytes(), raw)

    def test_append_evaluates_new_path_against_peer_and_exclusive_resources(self):
        peer = self.overlap()["current_scope"]
        peer.update(workstream_id="peer", worktree_id="local-peer", member_id="peer-member")
        peer["path_entries"] = [dict(path="new.py", is_pattern=False, sources=["expected"],
            committed_last_oid=None, subsystem_ids=[], authority_surfaces=[], exclusive_resource_ids=[])]
        self.append_observations(peers=[peer])
        raw = self.path.read_bytes()
        result = self.append()
        self.assertEqual(result["expansion"]["level"], "l3")
        self.assertEqual(result["findings"][0]["kind"], "direct")
        self.assertFalse(result["writes_performed"])
        self.assertEqual(self.path.read_bytes(), raw)
        self.append_observations(exclusive=True)
        result = self.append()
        self.assertEqual(result["expansion"]["level"], "l3")
        self.assertFalse(result["writes_performed"])
        self.assertEqual(self.path.read_bytes(), raw)

    def test_append_l2_is_explicit_and_does_not_preconfirm_later_fresh(self):
        self.append_observations(authority=True)
        raw = self.path.read_bytes()
        result = self.append()
        self.assertEqual(result["expansion"]["level"], "l2")
        self.assertFalse(result["writes_performed"])
        self.assertEqual(self.path.read_bytes(), raw)
        result = self.append(confirm_l2=True)
        self.assertTrue(result["writes_performed"])
        self.assertEqual(result["session"]["last_scope_expansion"]["decision"], "confirmed-local")
        self.assertFalse(c._session_scope_gate(self.read())["allowed"])
        fresh = c.refresh_workstream_scope(self.root)
        self.assertFalse(fresh["local_work_allowed"])
        self.assertTrue(c.refresh_workstream_scope(self.root, confirm_l2=True, reason="fresh local check")["local_work_allowed"])

    def test_append_reparse_and_failed_publication_preserve_exact_preimage(self):
        self.append_observations()
        raw = self.path.read_bytes()
        target = self.root / "new.py"
        target.write_text("fixture", encoding="utf-8")
        original = Path.lstat
        def reparse(path, *args, **kwargs):
            metadata = original(path, *args, **kwargs)
            return SimpleNamespace(st_mode=metadata.st_mode, st_file_attributes=0x400) if path == target else metadata
        with patch.object(Path, "lstat", reparse), self.assertRaisesRegex(ValueError, "reparse"):
            self.append()
        with patch.object(c.os, "replace", side_effect=OSError("publication failure")), self.assertRaises(ValueError):
            self.append()
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertFalse((self.path.parent / ".worktree-session.lock").exists())
        self.assertTrue(any(path.read_bytes() == raw for path in (self.path.parent / "session-backups").iterdir()))

    def release(self, **overrides):
        old = self.read()
        arguments = dict(released_paths=["code.py"], expected_session_version=c.workstream_session_version(old),
            expected_scope_revision=old["scope_revision"], expected_identity=copy.deepcopy(self.identity),
            reason="finished bounded fixture work")
        arguments.update(overrides)
        with patch.object(c, "_git_changed_paths", return_value=[]), \
             patch.object(c, "_git_untracked_paths", return_value=[]):
            return c.release_workstream_scope(self.root, **arguments)

    def test_release_preserves_bytes_history_and_requires_fresh(self):
        old, raw = self.read(), self.path.read_bytes()
        result = self.release()
        new = self.read()
        self.assertEqual(new["expected_writes"], [])
        self.assertEqual(new["scope_revision"], old["scope_revision"] + 1)
        self.assertEqual(new["scope_release_history"], [result["release"]])
        self.assertEqual(result["release"]["backup_digest"], c.hashlib.sha256(raw).hexdigest())
        self.assertEqual(Path(result["backup_path"]).read_bytes(), raw)
        for key in old:
            if key not in ("expected_writes", "scope_revision", "captured_at"):
                self.assertEqual(new[key], old[key], key)
        self.assertFalse(c._session_scope_gate(new)["allowed"])
        self.assertFalse(result["local_work_allowed"])
        self.assertTrue(result["fresh_required"])
        fresh = c.refresh_workstream_scope(self.root)
        self.assertTrue(c._session_scope_gate(fresh["session"])["allowed"])

    def test_release_refuses_addition_replay_and_unsafe_paths(self):
        raw = self.path.read_bytes()
        for paths in ([], ["new.py"], ["code.py", "code.py"], ["../code.py"], ["code.py:stream"],
                      ["./code.py"], [".git/config"], ["*.py"], ["x" * 1025], ["code.py."],
                      ["NUL.txt"], ["code\x00.py"], ["code.py"] * 129):
            with self.subTest(paths=paths), self.assertRaises(ValueError):
                self.release(released_paths=paths)
            self.assertEqual(self.path.read_bytes(), raw)
        with self.assertRaises(ValueError):
            self.release(reason="x" * 513)
        token = c.workstream_session_version(self.read())
        self.release()
        with self.assertRaises(c.SessionConflictError):
            self.release(expected_session_version=token)

    def test_release_refuses_dirty_rename_endpoints_and_unknown_owner(self):
        old = self.read()
        args = dict(released_paths=["code.py"], expected_session_version=c.workstream_session_version(old),
            expected_scope_revision=old["scope_revision"], expected_identity=self.identity, reason="fixture")
        with patch.object(c, "_git_changed_paths", return_value=["code.py"]), \
             patch.object(c, "_git_untracked_paths", return_value=[]):
            with self.assertRaisesRegex(ValueError, "dirty"):
                c.release_workstream_scope(self.root, **args)
        for key, value in (("member_id", "foreign"), ("host_id", "foreign")):
            with self.subTest(key=key), patch.dict(self.identity, {key: value}):
                with self.assertRaisesRegex(ValueError, "Personal owner"):
                    self.release()
        with patch.object(c, "load_collaboration_config", return_value=SimpleNamespace(project_mode="team")):
            with self.assertRaisesRegex(ValueError, "Personal owner"):
                self.release()
        self.assertEqual(self.read(), old)

    def test_release_cas_refuses_identity_and_byte_format_races(self):
        old = self.read()
        with self.assertRaises(c.SessionConflictError):
            self.release(expected_scope_revision=old["scope_revision"] + 1)
        with self.assertRaises(c.SessionConflictError):
            self.release(expected_identity={})
        writer = c._write_private_session
        def reformat(*args, **kwargs):
            self.path.write_text(json.dumps(old), encoding="utf-8")
            return writer(*args, **kwargs)
        with patch.object(c, "_write_private_session", side_effect=reformat):
            with self.assertRaisesRegex(c.SessionConflictError, "bytes changed"):
                self.release()
        self.assertEqual(self.read(), old)
        self.assertFalse((self.path.parent / ".worktree-session.lock").exists())

    def test_release_history_limit_and_legacy_reader_compatibility(self):
        from jsonschema import Draft202012Validator
        from project_orrery_core.schema import COLLABORATION_SCHEMA
        legacy_schema = copy.deepcopy(COLLABORATION_SCHEMA)
        del legacy_schema["$defs"]["workstream_session"]["properties"]["scope_release_history"]
        legacy = Draft202012Validator(legacy_schema)
        old = self.read()
        self.assertTrue(legacy.is_valid(old))
        c.validate_collaboration_contract(old)
        result = self.release()
        self.assertFalse(legacy.is_valid(self.read()))
        c.validate_collaboration_contract(self.read())
        # Bounded fixture input only: no history truncation or record publication.
        full = {**old, "scope_release_history": [result["release"]] * 128}
        with patch.object(c, "inspect_worktree_status", return_value={**self.status(), "session": {
                "state": "current", "record": full}}):
            with self.assertRaisesRegex(ValueError, "history limit"):
                self.release(expected_scope_revision=full["scope_revision"],
                             expected_session_version=c.workstream_session_version(full))

    def test_release_retains_ordered_remaining_paths_and_history_prefix(self):
        old = self.read()
        c._write_private_session(self.root, {**old, "expected_writes": ["code.py", "later.py", "keep.py"]},
                                 expected_session=old)
        first = self.release()
        second = self.release(released_paths=["later.py"])
        self.assertEqual(self.read()["expected_writes"], ["keep.py"])
        self.assertEqual(self.read()["scope_release_history"], [first["release"], second["release"]])
        self.assertEqual(second["release"]["old_scope_revision"], first["release"]["new_scope_revision"])

    def test_release_refuses_reparse_and_concurrent_writer(self):
        old = self.read()
        target = self.root / "code.py"
        target.write_text("fixture", encoding="utf-8")
        original = Path.lstat
        def reparse(path, *args, **kwargs):
            metadata = original(path, *args, **kwargs)
            return SimpleNamespace(st_mode=metadata.st_mode, st_file_attributes=0x400) if path == target else metadata
        with patch.object(Path, "lstat", reparse), self.assertRaisesRegex(ValueError, "reparse"):
            self.release()
        writer = c._write_private_session
        def race(*args, **kwargs):
            writer(self.root, {**old, "runtime_condition": "paused"}, expected_session=old)
            return writer(*args, **kwargs)
        with patch.object(c, "_write_private_session", side_effect=race), self.assertRaises(c.SessionConflictError):
            self.release()
        self.assertEqual(self.read()["runtime_condition"], "paused")
        self.assertEqual(self.read()["expected_writes"], ["code.py"])
        self.assertNotIn("scope_release_history", self.read())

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

    def test_confirmation_guard_refuses_initial_unsafe_findings_without_writes(self):
        for kind in ("unknown", "direct"):
            with self.subTest(kind=kind):
                overlap = self.overlap()
                scope = overlap["current_scope"]
                finding = c._finding_material(kind, scope, {**scope, "workstream_id": "peer"})
                overlap["findings"] = [finding]
                raw = self.path.read_bytes()
                with patch.object(c, "inspect_worktree_overlap", return_value=overlap), \
                     patch.object(c, "_write_private_session", side_effect=AssertionError("unexpected write")), \
                     patch.object(c, "acknowledge_overlap_finding", side_effect=AssertionError("unexpected ack")):
                    with self.assertRaisesRegex(ValueError, "prohibit scope confirmation"):
                        c.refresh_workstream_scope(self.root, confirm_l2=True, reason="explicit local check")
                self.assertEqual(self.path.read_bytes(), raw)
                self.assertEqual(finding["acknowledgements"], [])

    def test_confirmation_guard_refuses_unsafe_actual_recompute_before_any_ack(self):
        self.append_observations(authority=True)
        original = c.compute_overlap_findings
        for kind, severity in (("unknown", "l2"), ("direct", "l3"), ("authority", "l3")):
            with self.subTest(kind=kind, severity=severity):
                calls, produced = [], []
                def recompute(scopes, **kwargs):
                    result = original(scopes, **kwargs)
                    calls.append(len(result["findings"]))
                    if len(calls) == 2:
                        scope = scopes[0]
                        finding = c._finding_material(kind, scope, {**scope, "workstream_id": "late-peer"})
                        finding["severity"] = severity
                        produced.append(copy.deepcopy(finding))
                        result["findings"].append(finding)
                    return result
                raw = self.path.read_bytes()
                files = sorted(str(x) for x in self.path.parent.rglob("*"))
                with patch.object(c, "compute_overlap_findings", side_effect=recompute), \
                     patch.object(c, "_write_private_session", side_effect=AssertionError("unexpected write")), \
                     patch.object(c, "acknowledge_overlap_finding", side_effect=AssertionError("unexpected ack")):
                    with self.assertRaisesRegex(ValueError, "prohibit scope confirmation"):
                        c.refresh_workstream_scope(self.root, confirm_l2=True, reason="explicit local check")
                self.assertEqual(calls, [0, 0])
                self.assertEqual(produced[0]["acknowledgements"], [])
                self.assertEqual(self.path.read_bytes(), raw)
                self.assertEqual(sorted(str(x) for x in self.path.parent.rglob("*")), files)

    def test_confirmation_guard_public_ack_unknown_preserves_session(self):
        old = self.read()
        scope = self.overlap()["current_scope"]
        finding = c._finding_material("unknown", scope, {**scope, "workstream_id": "unknown-peer"})
        c._write_private_session(self.root, {**old, "findings": [finding]}, expected_session=old)
        raw = self.path.read_bytes()
        with patch.object(c, "_write_private_session", side_effect=AssertionError("unexpected write")):
            with self.assertRaisesRegex(ValueError, "Unknown, Direct and L3"):
                c.acknowledge_workstream_finding(self.root, finding_id=finding["finding_id"], reason="local check")
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(self.read()["findings"][0]["acknowledgements"], [])

    def test_confirmation_guard_preserves_explicit_safe_l2(self):
        self.append_observations(authority=True)
        raw = self.path.read_bytes()
        result = c.refresh_workstream_scope(self.root, confirm_l2=True, reason="safe local L2")
        self.assertTrue(result["local_work_allowed"])
        self.assertFalse(result["review_ready_blocked"])
        self.assertEqual(result["session"]["last_scope_expansion"]["decision"], "confirmed-local")
        self.assertEqual(Path(result["backup_path"]).read_bytes(), raw)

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
    def test_retired_peer_survives_integration_advance_but_not_new_work(self):
        from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture
        native_popen, calls = subprocess.Popen, []
        def counted(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError("retired peer 500-process budget exceeded")
            calls.append(args[0])
            return native_popen(*args, **kwargs)
        with patch("subprocess.Popen", side_effect=counted), CollaborationGitFixture() as fixture:
            observer, peer = fixture.worktree_a, fixture.worktree_b
            c.write_workstream_session(observer, workstream_id="observer-native",
                primary_subsystem_id="test-coverage", expected_writes=["tests/current.py"])
            c.write_workstream_session(peer, workstream_id="retired-native",
                primary_subsystem_id="project-structure", expected_writes=[], runtime_condition="paused")
            p.declare_worktree_participation(peer, participant_kind="workstream",
                workstream_id="retired-native", workstream_role="primary",
                participation_state="retired", claim_state="released")
            (fixture.repository / "unrelated.md").write_text("new central note\n", encoding="utf-8")
            fixture.git(fixture.repository, "add", "unrelated.md")
            fixture.git(fixture.repository, "commit", "-m", "unrelated central advance")
            before_session = c.worktree_session_path(peer).read_bytes()
            before_events = {f: f.read_bytes() for f in p.participation_storage_root(peer).rglob("*.json")}
            result = c.inspect_worktree_overlap(observer)
            self.assertEqual(result["unavailable_peers"], [])
            self.assertFalse(any(f["kind"] in ("unknown", "direct") for f in result["findings"]))
            diagnostic = result["participation_diagnostics"][0]
            self.assertEqual(diagnostic["status"], "unknown")
            self.assertFalse(diagnostic["conflict_observation"]["execution_authority"])
            self.assertEqual(c.inspect_worktree_status(peer)["session"]["state"], "stale")
            self.assertEqual(c.worktree_session_path(peer).read_bytes(), before_session)
            self.assertEqual({f: f.read_bytes() for f in before_events}, before_events)
            (peer / "new-work.py").write_text("# new work after retirement\n", encoding="utf-8")
            changed = c.inspect_worktree_overlap(observer)
            self.assertTrue(changed["unavailable_peers"])
            self.assertTrue(any(f["kind"] == "unknown" for f in changed["findings"]))
        print("retired peer native subprocesses:", len(calls), flush=True)

    def test_native_scope_append_preserves_session_and_requires_fresh(self):
        native_popen, calls = subprocess.Popen, []
        def counted(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError("native append 500-process total budget exceeded")
            calls.append(args[0])
            return native_popen(*args, **kwargs)
        environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        environment.update(GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
            GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid",
            GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        def git(directory, *args):
            return subprocess.run(["git", "-C", str(directory), *args], check=True, capture_output=True,
                text=True, timeout=15, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        with tempfile.TemporaryDirectory(prefix="orrery-native-append-") as temporary, \
             patch.dict(os.environ, environment, clear=True), patch("subprocess.Popen", side_effect=counted):
            base = Path(temporary)
            root, target = base / "project", base / "worker"
            root.mkdir()
            git(root, "-c", "init.templateDir=", "init", "-q", "-b", "main")
            (root / ".project-orrery.json").write_text('{"name":"fixture","manifest_format":1}', encoding="utf-8")
            (root / "docs/state").mkdir(parents=True)
            (root / "tests").mkdir()
            (root / "tests/old.py").write_text("# retained fixture\n", encoding="utf-8")
            (root / "docs/plan.md").write_text("# Authorized fixture expected-path append\n", encoding="utf-8")
            (root / "docs/state/test-coverage.md").write_text("# Fixture state\n", encoding="utf-8")
            (root / "AGENTS.md").write_text("# Fixture\n\n## tests\n\n**ID**: `test-coverage`\n\n"
                "**Truth**: `tests/`.\n\n**Dig**: [State](docs/state/test-coverage.md).\n", encoding="utf-8")
            git(root, "add", ".")
            git(root, "-c", "core.hooksPath=", "commit", "-qm", "fixture authority")
            git(root, "worktree", "add", "-b", "codex/worker", str(target), "main")
            c.write_workstream_session(target, workstream_id="append-fixture", primary_subsystem_id="test-coverage",
                expected_writes=["tests/old.py"], governing_docs=["docs/plan.md"], lifecycle_phase="implementing")
            c.attach_platform_session(target, adapter_manifest=ROOT / "adapters/codex/adapter-manifest.json",
                                      platform_session_id="fixture-retained-binding")
            initial = c.refresh_workstream_scope(target)
            self.assertTrue(initial["local_work_allowed"], initial)
            status = c.inspect_worktree_status(target)
            old, raw = status["session"]["record"], c.worktree_session_path(target).read_bytes()
            result = c.append_workstream_scope(target, added_paths=["tests/new.py"],
                expected_session_version=c.workstream_session_version(old), expected_scope_revision=old["scope_revision"],
                expected_identity=status["identity"], reason="committed fixture docs/plan.md: exact additional test")
            self.assertTrue(result["writes_performed"], result)
            self.assertFalse(result["local_work_allowed"])
            self.assertEqual(Path(result["backup_path"]).read_bytes(), raw)
            self.assertFalse(c._session_scope_gate(result["session"])["allowed"])
            for key in old:
                if key not in ("expected_writes", "scope_revision", "captured_at", "last_scope_expansion"):
                    self.assertEqual(result["session"][key], old[key], key)
            self.assertNotIn("scope_release_history", result["session"])
            fresh = c.refresh_workstream_scope(target)
            self.assertTrue(fresh["local_work_allowed"], fresh)
            self.assertTrue(c._session_scope_gate(fresh["session"])["allowed"])
            self.assertEqual(fresh["session"]["expected_writes"], ["tests/old.py", "tests/new.py"])
            self.assertTrue(any(entry["path"] == "tests/new.py" and "expected" in entry["sources"]
                                for entry in fresh["scope"]["path_entries"]))
        print("native append total subprocesses:", len(calls), flush=True)

    def test_native_scope_release_is_backed_up_and_removed_from_observation(self):
        from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture
        native_popen, calls = subprocess.Popen, []
        def counted(*args, **kwargs):
            if len(calls) >= 500:
                raise AssertionError("native release 500-process total budget exceeded")
            calls.append(args[0])
            return native_popen(*args, **kwargs)
        with patch("subprocess.Popen", side_effect=counted), CollaborationGitFixture() as fixture:
            root = fixture.worktree_a
            c.write_workstream_session(root, workstream_id="release-native", primary_subsystem_id="project-structure",
                                       expected_writes=["README.md", "keep.py"], lifecycle_phase="implementing")
            status = c.inspect_worktree_status(root)
            old = status["session"]["record"]
            raw = c.worktree_session_path(root).read_bytes()
            result = c.release_workstream_scope(root, released_paths=["README.md"],
                expected_session_version=c.workstream_session_version(old), expected_scope_revision=old["scope_revision"],
                expected_identity=status["identity"], reason="temporary completed path")
            self.assertEqual(Path(result["backup_path"]).read_bytes(), raw)
            self.assertFalse(c._session_scope_gate(result["session"])["allowed"])
            observation = c.collect_scope_observation(root)
            self.assertFalse(any(entry["path"] == "README.md" and "expected" in entry["sources"]
                                 for entry in observation["path_entries"]))
            self.assertTrue(any(entry["path"] == "keep.py" and "expected" in entry["sources"]
                                for entry in observation["path_entries"]))
            fresh = c.refresh_workstream_scope(root, include_local_worktrees=False)
            self.assertTrue(fresh["local_work_allowed"])
            self.assertEqual(fresh["session"]["scope_release_history"], [result["release"]])
        print("native release total subprocesses:", len(calls), flush=True)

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


class PeerConflictObservationTests(unittest.TestCase):
    """Real session/schema/participation files; controlled Git observation seams."""
    collector = staticmethod(c.inspect_worktree_overlap)
    mock = MetadataSyncConcurrencyTests.mock
    read = MetadataSyncConcurrencyTests.read
    status = MetadataSyncConcurrencyTests.status
    overlap = MetadataSyncConcurrencyTests.overlap

    def setUp(self):
        MetadataSyncConcurrencyTests.setUp(self)
        self.mock(c, 'load_collaboration_config', return_value=SimpleNamespace(
            project_mode='personal', exclusive_resources=()))
        p.declare_worktree_participation(self.root, participant_kind='workstream',
                                        workstream_id='task-one', workstream_role='primary')
        self.candidate = self.root
        self.observer_root = self.root / 'observer'
        self.observer_root.mkdir()
        self.identity.update(integration_oid='e' * 40, git_common_dir=str(self.root / 'common'))
        self.peer = self.status()
        self.peer['session'].update(state='stale', stale_reasons=['integration-oid-changed'])
        self.observer = {**self.identity, 'worktree_id': 'observer', 'worktree_path': str(self.observer_root)}
        self.observer['primary_worktree_path'] = str(self.root / 'primary')
        self.observed = p.inspect_participation_identity(self.root, identity=self.identity,
            session=self.peer['session']['record'], session_state='stale')
        self.peers = [(self.candidate, 'peer-hint', self.peer)]
        self.mock(c, 'resolve_integration_oid', return_value='e' * 40)
        self.git = self.mock(c, '_git_succeeds', return_value=True)

    def evidence(self):
        return c._peer_integration_conflict_observation(self.observer_root, self.candidate,
            self.observer, self.peer, self.observed, self.peers)

    def retire_peer(self):
        record = self.read()
        before = copy.deepcopy(record)
        record.update(expected_writes=[], runtime_condition="paused")
        c._write_private_session(self.root, record, expected_session=before)
        p.transition_worktree_participation(self.root, expected_revision=1,
            participation_state="retired", claim_state="released")
        self.peer = self.status()
        self.peer['session'].update(state='stale', stale_reasons=['integration-oid-changed'])
        self.observed = p.inspect_participation_identity(self.root, identity=self.identity,
            session=self.read(), session_state='stale')
        self.peers = [(self.candidate, 'peer-hint', self.peer)]

    def test_retired_empty_clean_peer_is_read_only_observation(self):
        self.retire_peer()
        before = {f: f.read_bytes() for f in self.root.rglob('*.json')}
        evidence = self.evidence()
        self.assertIsNotNone(evidence)
        self.assertFalse(evidence['execution_authority'])
        self.assertEqual(self.observed['status'], 'unknown')
        result = self.collect(disjoint=True)
        self.assertEqual(result['unavailable_peers'], [])
        self.assertEqual(len(result['scopes']), 2)  # Not silently omitted.
        self.assertFalse(any(f['kind'] in ('unknown', 'direct') for f in result['findings']))
        self.assertEqual({f: f.read_bytes() for f in before}, before)

    def test_retired_peer_with_claims_runtime_dirty_or_bad_proof_refused(self):
        self.retire_peer()
        original = copy.deepcopy(self.peer)
        for field, value in (('expected_writes', ['code.py']), ('runtime_condition', 'active')):
            self.peer['session']['record'][field] = value
            with self.subTest(field=field):
                self.assertIsNone(self.evidence())
            self.peer = copy.deepcopy(original)
        self.peer['identity']['dirty'] = True
        self.assertIsNone(self.evidence())
        self.peer = copy.deepcopy(original)
        self.git.return_value = False
        self.assertIsNone(self.evidence())
        self.git.return_value = True
        self.observed['event_sha256'] = 'bad'
        self.assertIsNone(self.evidence())

    def test_retired_peer_collector_still_checks_paths_and_races(self):
        self.retire_peer()
        result = self.collect()
        peer = next(s for s in result['scopes'] if s['workstream_id'] == 'task-one')
        self.assertTrue({'dirty.py', 'staged.py', 'new.py'}.issubset(
            {e['path'] for e in peer['path_entries']}))
        self.assertTrue(any(f['kind'] == 'direct' for f in result['findings']))
        for race in ('identity', 'participation'):
            with self.subTest(race=race):
                result = self.collect(race=race)
                self.assertTrue(result['unavailable_peers'])
                self.assertTrue(result['review_ready_blocked'])

    def test_forward_integration_only_is_observation_not_current_or_grant(self):
        before = {f: f.read_bytes() for f in self.root.rglob('*.json')}
        self.assertEqual(self.observed['status'], 'unknown')
        result = self.evidence()
        self.assertEqual(result['use'], 'peer-conflict-observation-only')
        self.assertFalse(result['execution_authority'])
        self.assertEqual(result['session_state'], 'stale')
        self.assertEqual(self.peer['session']['state'], 'stale')
        self.assertEqual(p.inspect_participation_identity(self.root, identity=self.identity,
            session=self.read(), session_state='stale')['status'], 'unknown')
        self.assertEqual({f: f.read_bytes() for f in before}, before)

    def test_identity_scope_and_supported_roles_are_not_relaxed(self):
        original = copy.deepcopy(self.peer)
        for key in ('worktree_id', 'head', 'branch', 'integration_ref', 'dirty_fingerprint', 'member_id', 'host_id', 'git_common_dir'):
            self.peer['identity'][key] = 'different'
            with self.subTest(identity=key): self.assertIsNone(self.evidence())
            self.peer = copy.deepcopy(original)
        for key, value in (('project_mode', 'team'), ('active_host_id', 'foreign'),
                           ('observability', 'unavailable'), ('workstream_id', 'foreign'), ('scope_revision', 0)):
            self.peer['session']['record'][key] = value
            with self.subTest(session=key): self.assertIsNone(self.evidence())
            self.peer = copy.deepcopy(original)
        original_event = copy.deepcopy(self.observed)
        for key, value in (('participant_kind', 'operational'), ('workstream_role', 'auxiliary'),
                           ('claim_state', 'released'), ('participation_state', 'retired')):
            self.observed['event'][key] = value
            try:
                self.observed['event_sha256'] = p.participation_event_sha256(self.observed['event'])
            except p.WorktreeParticipationError:
                pass  # Malformed combinations must also be refused by the helper.
            with self.subTest(event=key): self.assertIsNone(self.evidence())
            self.observed = copy.deepcopy(original_event)

    def test_missing_ambiguous_malformed_and_lineage_evidence_stay_unknown(self):
        original = copy.deepcopy(self.observed)
        for status in ('absent', 'malformed'):
            self.observed['evidence_status'] = status
            self.assertIsNone(self.evidence())
        self.observed = original
        self.observed['event_sha256'] = 'wrong'
        self.assertIsNone(self.evidence())
        self.observed = p.inspect_participation_identity(self.root, identity=self.identity,
            session=self.read(), session_state='stale')
        for reason in ('head-changed', 'task-base-invalid-or-not-ancestor'):
            self.peer['session']['stale_reasons'] = ['integration-oid-changed', reason]
            self.assertIsNone(self.evidence())
        self.peer['session']['stale_reasons'] = ['integration-oid-changed']
        lineage = self.peer['session']['record']['lineage']
        lineage.update(status='parent-unverified-unknown', base_workstream_id='orphan',
                       task_base_oid='a' * 40, validated_head='a' * 40)
        self.assertIsNone(self.evidence())
        lineage['status'] = 'current'
        self.assertIsNone(self.evidence())  # No exact parent in actual enumeration.

    def test_ref_replacement_rollback_and_self_observation_refused(self):
        self.git.return_value = False
        self.assertIsNone(self.evidence())
        self.git.return_value = True
        with patch.object(c, 'resolve_integration_oid', return_value='f' * 40):
            self.assertIsNone(self.evidence())
        self.observer_root = self.candidate
        self.assertIsNone(self.evidence())

    def test_observation_does_not_admit_stale_executor_or_duplicate_peer(self):
        self.assertIsNotNone(self.evidence())
        with patch.object(c, 'inspect_worktree_status', return_value=self.peer), \
             patch.object(c, 'load_adapter_capabilities', return_value={}):
            route = c.plan_adapter_session_route(self.root, adapter_manifest=self.root / 'unused')
        self.assertFalse(route['allowed'])
        self.assertEqual(route['reason'], 'stale-workstream-session')
        self.peers.append((self.candidate, 'duplicate', copy.deepcopy(self.peer)))
        self.assertIsNone(self.evidence())

    def test_real_invalid_or_duplicate_participation_chain_not_adopted(self):
        event_file = next(self.part.rglob('*.json'))
        raw = event_file.read_bytes()
        event_file.write_bytes(b'{')
        self.observed = p.inspect_participation_identity(self.root, identity=self.identity,
            session=self.read(), session_state='stale')
        self.assertIsNone(self.evidence())
        event_file.write_bytes(raw)
        event = json.loads(raw)
        event['participation_id'] = 'duplicate-chain'
        duplicate = self.part / 'duplicate-chain'
        duplicate.mkdir()
        (duplicate / event_file.name).write_text(json.dumps(event), encoding='utf-8')
        self.observed = p.inspect_participation_identity(self.root, identity=self.identity,
            session=self.read(), session_state='stale')
        self.assertEqual(self.observed['evidence_status'], 'malformed')
        self.assertIsNone(self.evidence())

    def collect(self, *, race=None, disjoint=False):
        own = copy.deepcopy(self.peer)
        own['identity'] = self.observer
        own['session'].update(state='current', stale_reasons=[])
        own['session']['record']['workstream_id'] = 'observer-task'
        own['session']['record']['worktree_id'] = 'observer'
        own['session']['record']['lineage'] = dict(lineage_schema_version=1, status='legacy-unknown',
            base_workstream_id=None, task_base_oid=None, validated_head=None)
        if disjoint:
            own['session']['record']['expected_writes'] = ['observer.txt']
        records = [{'worktree': str(self.observer_root)}, {'worktree': str(self.candidate)}]
        reads = 0
        def status(root, **kwargs):
            nonlocal reads
            if root == self.observer_root:
                return copy.deepcopy(own)
            reads += 1
            value = copy.deepcopy(self.peer)
            if reads == 2 and race == 'identity':
                value['identity']['dirty_fingerprint'] = 'f' * 64
            if reads == 2 and race == 'participation':
                next(self.part.rglob('*.json')).write_bytes(b'{')
            return value
        def changed(root, *args):
            if disjoint and root == self.observer_root:
                return []
            return (['dirty.py'] if args == ('diff',) else
                    ['staged.py'] if args == ('diff', '--cached') else ['committed.py'])
        own_path = self.root / 'private/observer.json'
        own_path.write_text(json.dumps(own['session']['record']), encoding='utf-8')
        with patch.object(c, '_worktree_records', return_value=records), \
             patch.object(c, 'worktree_session_path', side_effect=lambda root:
                          own_path if root == self.observer_root else self.path), \
             patch.object(c, 'inspect_worktree_status', side_effect=status), \
             patch.object(c, '_git_changed_paths', side_effect=changed), \
             patch.object(c, '_git_last_change_oid', return_value='a' * 40), \
             patch.object(c, '_git_untracked_paths', side_effect=lambda root:
                          [] if disjoint and root == self.observer_root else ['new.py']), \
             patch.object(c, '_has_exact_candidate_freeze_receipt', return_value=False):
            return self.collector(self.observer_root)

    def test_collector_retains_expected_dirty_untracked_and_direct_conflict(self):
        before = {f: f.read_bytes() for f in self.root.rglob('*.json')}
        result = self.collect()
        self.assertEqual(result['unavailable_peers'], [])
        self.assertTrue(any(f['kind'] == 'direct' and f['severity'] == 'l3' for f in result['findings']))
        peer_scope = next(s for s in result['scopes'] if s['workstream_id'] == 'task-one')
        entries = {entry['path']: entry['sources'] for entry in peer_scope['path_entries']}
        self.assertIn('expected', entries['code.py'])
        self.assertIn('unstaged', entries['dirty.py'])
        self.assertIn('untracked', entries['new.py'])
        self.assertIn('staged', entries['staged.py'])
        self.assertIn('committed', entries['committed.py'])
        gate = c.evaluate_scope_expansion(result['current_scope'], self.read(), result['findings'])
        self.assertFalse(gate['allowed'])
        self.assertEqual(gate['level'], 'l3')
        diagnostic = result['participation_diagnostics'][0]
        self.assertEqual(diagnostic['status'], 'unknown')
        self.assertFalse(diagnostic['conflict_observation']['execution_authority'])
        self.assertEqual({f: f.read_bytes() for f in before}, before)

    def test_collector_refuses_identity_and_participation_race(self):
        for race in ('identity', 'participation'):
            with self.subTest(race=race):
                result = self.collect(race=race)
                self.assertTrue(result['unavailable_peers'])
                self.assertEqual(len(result['scopes']), 1)
                self.assertTrue(result['review_ready_blocked'])

    def test_collector_missing_participation_stays_unknown(self):
        with patch.object(p, 'participation_storage_root', return_value=self.root / 'missing'):
            result = self.collect()
        self.assertTrue(result['unavailable_peers'])
        self.assertEqual(len(result['scopes']), 1)
        self.assertTrue(result['review_ready_blocked'])

    def test_collector_disjoint_stale_peer_is_observed_without_unknown_block(self):
        result = self.collect(disjoint=True)
        self.assertEqual(result['unavailable_peers'], [])
        self.assertFalse(any(f['kind'] in ('unknown', 'direct') for f in result['findings']))
        self.assertEqual(len(result['scopes']), 2)
        self.assertEqual(result['participation_diagnostics'][0]['status'], 'unknown')


class ArchivedParentConflictObservationTests(unittest.TestCase):
    """Strict real temporary historical readers; Git facts alone are seams."""
    mock = MetadataSyncConcurrencyTests.mock
    read = MetadataSyncConcurrencyTests.read
    status = MetadataSyncConcurrencyTests.status
    overlap = MetadataSyncConcurrencyTests.overlap
    collector = staticmethod(PeerConflictObservationTests.collector)
    collect = PeerConflictObservationTests.collect

    def setUp(self):
        PeerConflictObservationTests.setUp(self)
        from project_orrery_core import workstream_history as h, workstream_relations as relations
        self.h = h
        self.mock(h, 'history_storage_root', return_value=self.root / 'private/orrery/workstream-history-index-v1')
        self.mock(relations, 'relation_storage_root', return_value=self.root / 'private/orrery/workstream-relations')
        (self.root / 'private/orrery').mkdir()
        self.mock(c, '_resolve_commit_oid', side_effect=lambda root, oid, label: oid)
        self.mock(c, 'collect_lineage_ancestry_proofs', return_value={})
        self.parent_id = 'archived-parent'
        self.peer['session']['record']['lineage'].update(status='current',
            base_workstream_id=self.parent_id, task_base_oid='a' * 40, validated_head='a' * 40)
        self.path.write_text(json.dumps(self.peer['session']['record']), encoding='utf-8')
        self.archived = p._build_event(participation_id='archived-tree', revision=1, previous=None,
            identity={**self.identity, 'worktree_id': 'archived-tree', 'branch': 'refs/heads/codex/archived'},
            participant_kind='workstream', workstream_id=self.parent_id, workstream_role='auxiliary',
            parent_workstream_id='task-one', operational_role=None, participation_state='retired',
            claim_state='released', recorded_at='2026-09-15T00:00:00Z')
        self.archive_file = self.part / 'archived-tree' / ('1-' + self.archived['event_id'] + '.json')
        self.archive_file.parent.mkdir()
        self.archive_file.write_text(json.dumps(self.archived), encoding='utf-8')

    def save_parent(self, **changes):
        value = {**self.archived, **changes}
        self.archive_file.write_text(json.dumps(value), encoding='utf-8')

    def assert_refused(self):
        result = self.collect(disjoint=True)
        self.assertTrue(result['unavailable_peers'], result)
        self.assertEqual(len(result['scopes']), 1)
        return result

    def test_complete_retired_chain_preserves_paths_and_no_execution_or_writes(self):
        before = {f: f.read_bytes() for f in self.part.rglob('*.json')}
        result = self.collect()
        self.assertEqual(result['unavailable_peers'], [])
        entries = {e['path']: e['sources'] for e in result['scopes'][1]['path_entries']}
        for name, source in [('code.py', 'expected'), ('committed.py', 'committed'),
                             ('staged.py', 'staged'), ('dirty.py', 'unstaged'), ('new.py', 'untracked')]:
            self.assertIn(source, entries[name])
        self.assertTrue(any(f['kind'] == 'direct' and f['severity'] == 'l3' for f in result['findings']))
        diagnostic = result['participation_diagnostics'][0]
        self.assertEqual(diagnostic['status'], 'unknown')
        historical = diagnostic['conflict_observation']['archived_parent']
        self.assertFalse(historical['execution_authority'])
        self.assertEqual(historical['current_parent_session'], 'missing')
        self.assertEqual(result['lineage_summaries'][1]['status'], 'parent-unavailable-unknown')
        self.assertEqual({f: f.read_bytes() for f in self.part.rglob('*.json')}, before)
        with patch.object(c, 'inspect_worktree_status', return_value=self.peer), \
             patch.object(c, 'load_adapter_capabilities', return_value={}):
            self.assertFalse(c.plan_adapter_session_route(self.root, adapter_manifest=self.root / 'unused')['allowed'])

    def test_absent_truncated_unreleased_wrong_base_and_multilevel_refuse(self):
        for changes in ({'revision': 2}, {'head_oid': 'f' * 40}, {'claim_state': 'active'},
                        {'participation_state': 'active'}, {'parent_workstream_id': 'another-parent'}):
            with self.subTest(changes=changes):
                self.save_parent(**changes)
                self.assert_refused()
        self.archive_file.unlink()
        self.assert_refused()

    def test_duplicate_or_reused_identity_refuses(self):
        duplicate = self.part / 'another-chain'
        duplicate.mkdir()
        value = {**self.archived, 'participation_id': 'another-chain'}
        (duplicate / self.archive_file.name).write_text(json.dumps(value), encoding='utf-8')
        self.assert_refused()
        value['workstream_id'] = 'rebound-task'
        (duplicate / self.archive_file.name).write_text(json.dumps(value), encoding='utf-8')
        self.assert_refused()

    def test_inventory_failure_parent_reappearance_and_object_failure_refuse(self):
        # A listed but unreadable tree cannot be interpreted as no parent.
        with patch.object(c, '_archived_parent_conflict_observation', side_effect=OSError('inventory unreadable')):
            self.assert_refused()
        old = self.peer['session']['record']['lineage']['base_workstream_id']
        self.peer['session']['record']['lineage']['base_workstream_id'] = 'observer-task'
        self.path.write_text(json.dumps(self.peer['session']['record']), encoding='utf-8')
        self.assert_refused()  # Actual observer session is included in the absence check.
        self.peer['session']['record']['lineage']['base_workstream_id'] = old
        self.path.write_text(json.dumps(self.peer['session']['record']), encoding='utf-8')
        with patch.object(c, '_resolve_commit_oid', side_effect=ValueError('missing object')):
            self.assert_refused()

    def preservation(self, head=None, pending=False):
        h = self.h
        binding = dict(trigger='integration', operation_id='archive-op', operation_evidence_sha256='b' * 64,
                       session_sha256='c' * 64, head_oid=head or 'a' * 40)
        event = dict(schema_version=1, contract_type='workstream-preservation-event',
            workstream_id=self.parent_id, operation_key=h._digest({'workstream_id': self.parent_id, 'binding': binding}),
            phase='prepared', recorded_at='2026-09-15T00:00:00Z', binding=binding,
            snapshot=dict(lifecycle_phase='integrated', runtime_condition='offline', closure_reason=None,
                task_code=None, label='archived parent', primary_subsystem_id='unmapped',
                branch_ref='refs/heads/codex/archived', validation_refs=[], mechanical_lineage=[], native_relation_refs=[]))
        prepared = h._append_preservation(self.root, event, expected_revision=0, expected_previous=None)
        if pending:
            return
        h._append_preservation(self.root, {**prepared, 'phase': 'committed'},
                              expected_revision=1, expected_previous=prepared['event_sha256'])

    def test_preservation_only_and_consistent_chain_are_accepted(self):
        self.preservation()
        self.assertFalse(self.collect(disjoint=True)['unavailable_peers'])
        self.archive_file.unlink()
        self.assertFalse(self.collect(disjoint=True)['unavailable_peers'])

    def test_preservation_contradiction_cannot_fall_back_to_good_chain(self):
        self.preservation(head='f' * 40)
        self.assert_refused()

    def test_pending_preservation_cannot_be_hidden_by_committed_only_reader(self):
        self.preservation(pending=True)
        self.assertEqual(self.h.inspect_preservations(self.root)['records'], [])
        self.assert_refused()

    def test_archive_evidence_race_is_not_adopted(self):
        original = self.h.inspect_preservations
        reads = 0
        def read(root):
            nonlocal reads
            reads += 1
            if reads == 1:
                self.save_parent(claim_state='active')
            return original(root)
        with patch.object(self.h, 'inspect_preservations', side_effect=read):
            self.assert_refused()

    def test_new_active_binding_and_conflicting_status_refuse(self):
        h = self.h
        def append(event_type, payload):
            current = h.inspect_workstream_identity(self.root, self.parent_id)
            return h.append_workstream_identity_event(self.root, workstream_id=self.parent_id,
                expected_revision=current['revision'], expected_previous_event_sha256=current['last_event_sha256'],
                idempotency_key='event-' + str(current['revision']), occurred_at='2026-09-15T00:00:00Z',
                event_type=event_type, source_class='tool-derived', evidence_refs=['fixture:verified'], payload=payload)
        append('registration', dict(label='parent', authority_ref='docs/plan.md', primary_subsystem_id='unmapped',
            organization_refs=[], organization_absence_reason='standalone-task'))
        binding = dict(adapter='fixture', host_id='local-host', session_id='one',
                       worktree_id='archived-tree', binding_state='active')
        append('binding-observed', binding)
        self.assert_refused()
        append('binding-observed', {**binding, 'binding_state': 'released'})
        self.assertFalse(self.collect(disjoint=True)['unavailable_peers'])
        append('status-observed', dict(lifecycle_phase='implementing', runtime_condition='active',
                                      evidence_freshness='current', head_oid='f' * 40))
        self.assert_refused()

    def test_self_lineage_and_damaged_preservation_do_not_fall_back(self):
        self.peer['session']['record']['lineage']['base_workstream_id'] = 'task-one'
        self.path.write_text(json.dumps(self.peer['session']['record']), encoding='utf-8')
        self.assert_refused()
        self.peer['session']['record']['lineage']['base_workstream_id'] = self.parent_id
        self.path.write_text(json.dumps(self.peer['session']['record']), encoding='utf-8')
        self.preservation()
        next(self.h.preservation_storage_root(self.root).rglob('*.json')).write_bytes(b'{')
        self.assert_refused()

    def other_binding(self, *, worktree_id='archived-tree', binding_state='active'):
        h = self.h
        identifier = 'other-workstream'
        def append(event_type, payload):
            current = h.inspect_workstream_identity(self.root, identifier)
            h.append_workstream_identity_event(self.root, workstream_id=identifier,
                expected_revision=current['revision'], expected_previous_event_sha256=current['last_event_sha256'],
                idempotency_key='other-' + str(current['revision']), occurred_at='2026-09-16T00:00:00Z',
                event_type=event_type, source_class='tool-derived', evidence_refs=['fixture:other-binding'], payload=payload)
        if not h.inspect_workstream_identity(self.root, identifier)['events']:
            append('registration', dict(label='other', authority_ref='docs/plan.md', primary_subsystem_id='unmapped',
                organization_refs=[], organization_absence_reason='standalone-task'))
        append('binding-observed', dict(adapter='fixture', host_id='local-host', session_id='other-session',
            worktree_id=worktree_id, binding_state=binding_state))

    def test_cross_workstream_binding_without_live_tree_or_participation_refuses(self):
        before = {f: f.read_bytes() for f in self.part.rglob('*.json')}
        self.assertFalse(self.collect(disjoint=True)['unavailable_peers'])
        self.other_binding()
        self.assert_refused()
        self.other_binding(binding_state='released')
        self.assert_refused()  # Historical identity reuse remains ambiguous.
        self.assertEqual({f: f.read_bytes() for f in self.part.rglob('*.json')}, before)

    def test_unrelated_binding_is_not_a_false_match_but_enters_snapshot(self):
        first = self.collect(disjoint=True)['participation_diagnostics'][0]['conflict_observation']['archived_parent']
        self.other_binding(worktree_id='different-tree')
        result = self.collect(disjoint=True)
        self.assertFalse(result['unavailable_peers'])
        second = result['participation_diagnostics'][0]['conflict_observation']['archived_parent']
        self.assertNotEqual(first['evidence_sha256'], second['evidence_sha256'])

    def test_cross_identity_catalog_race_discards_observation(self):
        original = self.h.inspect_workstream_catalog
        calls = 0
        def read(root):
            nonlocal calls
            calls += 1
            result = original(root)
            if calls == 1:
                self.other_binding()
            return result
        with patch.object(self.h, 'inspect_workstream_catalog', side_effect=read):
            self.assert_refused()
        self.assertEqual(calls, 2)

    def test_incomplete_catalog_and_unbound_preservation_stay_unknown(self):
        self.other_binding(worktree_id='different-tree')
        self.preservation()
        self.archive_file.unlink()
        self.assert_refused()  # New-style preservation alone cannot locate this binding.
        self.save_parent()
        directory = self.h.history_storage_root(self.root) / 'identity-events/other-workstream'
        next(directory.glob('*.json')).write_bytes(b'{')
        self.assertEqual(self.h.inspect_workstream_catalog(self.root)['status'], 'degraded')
        self.assert_refused()
        for catalog in ({'status': 'degraded', 'diagnostics': ['catalog-entry-limit'], 'items': []},
                        {'status': 'unavailable', 'diagnostics': ['identity-catalog-degraded'], 'items': []}):
            with patch.object(self.h, 'inspect_workstream_catalog', return_value=catalog):
                self.assert_refused()


if __name__ == "__main__":
    unittest.main()
