"""Durable identity development checks; writes stay in disposable Git fixtures."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/project-orrery-core/src"))
from project_orrery_core import workstream_history as history


class DurableIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="orrery-identity-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, capture_output=True)
        self.storage = history.history_storage_root(self.root)
        self.request = dict(
            workstream_id="W7.4", expected_revision=0, expected_previous_event_sha256=None,
            idempotency_key="register", occurred_at="2026-09-06T12:00:00Z",
            event_type="registration", source_class="agent-reported",
            evidence_refs=["docs/implementation/task.md"],
            payload={"label": "持久任务", "authority_ref": "authority:abc123",
                     "primary_subsystem_id": "multi-worktree-collaboration",
                     "organization_refs": [], "organization_absence_reason": "classification-pending"},
        )

    def append(self, **changes):
        return history.append_workstream_identity_event(self.root, **{**self.request, **changes})

    def next_request(self, previous, kind, payload, key="next"):
        return {**self.request, "expected_revision": previous["event"]["revision"],
                "expected_previous_event_sha256": previous["event_sha256"],
                "event_type": kind, "payload": payload, "idempotency_key": key}

    def snapshot(self):
        return {p.relative_to(self.storage).as_posix(): p.read_bytes()
                for p in self.storage.rglob("*") if p.is_file()} if self.storage.exists() else {}

    def test_absent_readers_have_no_side_effects(self):
        self.assertEqual(history.inspect_workstream_identity(self.root, "W7.4")["status"], "unavailable")
        self.assertEqual(history.inspect_workstream_catalog(self.root)["status"], "unavailable")
        self.assertFalse(self.storage.exists())

    def test_catalog_retains_lock_suffix_identities(self):
        identifiers = ["review-task", "review-task.lock", "review-task.lock.lock"]
        for identifier in identifiers:
            self.assertTrue(self.append(workstream_id=identifier)["writes_performed"])
            self.assertEqual(history.inspect_workstream_identity(self.root, identifier)["status"], "ready")
        before = self.snapshot()
        catalog = history.inspect_workstream_catalog(self.root)
        self.assertEqual(catalog["status"], "ready")
        self.assertEqual(catalog["diagnostics"], [])
        self.assertEqual([item["workstream_id"] for item in catalog["items"]], identifiers)
        self.assertEqual(before, self.snapshot())

    def test_lock_suffix_identity_does_not_block_original_writer(self):
        first = self.append(workstream_id="review-task")
        self.append(workstream_id="review-task.lock")
        request = self.next_request(first, "status-observed", {
            "lifecycle_phase": "implementing", "runtime_condition": "active",
            "evidence_freshness": "unknown", "head_oid": None})
        self.append(**{**request, "workstream_id": "review-task"})
        self.assertEqual(history.inspect_workstream_identity(self.root, "review-task")["revision"], 2)

    def test_all_event_types_are_observations_not_authority(self):
        first = self.append()
        status = self.next_request(first, "status-observed", {
            "lifecycle_phase": "closed", "runtime_condition": "offline",
            "evidence_freshness": "current", "head_oid": "a" * 40})
        second = self.append(**status)
        delivery = self.next_request(second, "delivery-referenced", {
            "kind": "validation", "result": "passed", "reference": "docs/validation/task.md",
            "head_oid": "a" * 40}, "delivery")
        third = self.append(**delivery)
        binding = self.next_request(third, "binding-observed", {
            "adapter": "codex", "host_id": "local", "session_id": "original-session",
            "worktree_id": "fixture-tree", "binding_state": "released"}, "binding")
        self.append(**binding)
        before = self.snapshot()
        result = history.inspect_workstream_identity(self.root, "W7.4")
        self.assertEqual(result["revision"], 4)
        self.assertTrue(result["registered_v2"])
        self.assertFalse(result["evidence_verified"])
        item = history.inspect_workstream_catalog(self.root)["items"][0]
        self.assertFalse(item["closure_authorized"])
        self.assertFalse(item["execution_capability"])
        self.assertEqual(before, self.snapshot())

    def test_identity_survives_fixture_worktree_exit_and_cache_loss(self):
        # A linked-worktree-shaped .git points at the shared repository metadata.
        linked = self.root / "execution"
        linked.mkdir()
        metadata = self.root / ".git/worktrees/execution"
        metadata.mkdir(parents=True)
        (metadata / "commondir").write_text("../..", encoding="utf-8")
        (metadata / "HEAD").write_text("ref: refs/heads/fixture\n", encoding="utf-8")
        (metadata / "gitdir").write_text(str(linked / ".git"), encoding="utf-8")
        (linked / ".git").write_text("gitdir: " + str(metadata), encoding="utf-8")
        history.append_workstream_identity_event(linked, **self.request)
        cache = self.root / ".git/orrery/cache"
        cache.mkdir()
        (cache / "obsolete.json").write_text("{}", encoding="utf-8")
        shutil.rmtree(linked)
        shutil.rmtree(metadata)
        shutil.rmtree(cache)
        result = history.inspect_workstream_catalog(self.root)
        self.assertEqual([item["workstream_id"] for item in result["items"]], ["W7.4"])
        self.assertTrue(result["items"][0]["registered_v2"])

    def test_idempotency_and_cas_do_not_change_bytes(self):
        first = self.append()
        before = self.snapshot()
        retry = self.append()
        self.assertEqual(first["event"], retry["event"])
        self.assertFalse(retry["writes_performed"])
        with self.assertRaisesRegex(ValueError, "idempotency"):
            self.append(occurred_at="2026-09-06T13:00:00Z")
        with self.assertRaisesRegex(ValueError, "CAS"):
            self.append(idempotency_key="other")
        request = self.next_request(first, "status-observed", {
            "lifecycle_phase": "unknown", "runtime_condition": "unknown",
            "evidence_freshness": "unknown", "head_oid": None})
        with self.assertRaisesRegex(ValueError, "CAS"):
            self.append(**{**request, "expected_previous_event_sha256": "0" * 64})
        self.assertEqual(before, self.snapshot())

    def test_failed_publication_retry_and_unpublished_temporary(self):
        with mock.patch.object(history.os, "link", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                self.append()
        directory = self.storage / "identity-events/W7.4"
        self.assertEqual(list(directory.iterdir()), [])
        (directory / ".pending-aborted.tmp").write_text('{"partial":', encoding="utf-8")
        self.assertEqual(history.inspect_workstream_identity(self.root, "W7.4")["status"], "unavailable")
        self.append()
        self.assertEqual(history.inspect_workstream_identity(self.root, "W7.4")["revision"], 1)

    def test_lost_acknowledgement_returns_same_committed_event(self):
        real_link = history.os.link
        def publish_then_fail(*args):
            real_link(*args)
            raise OSError("acknowledgement lost")
        with mock.patch.object(history.os, "link", side_effect=publish_then_fail):
            with self.assertRaises(OSError):
                self.append()
        self.assertFalse(self.append()["writes_performed"])
        self.assertEqual(history.inspect_workstream_identity(self.root, "W7.4")["revision"], 1)

    def test_locked_writer_fails_closed(self):
        self.append()
        lock = self.storage / "identity-events/W7.4/.writer.lock"
        lock.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "locked"):
            self.append()
        self.assertTrue(lock.exists())

    def test_legacy_lock_remains_diagnostic_and_blocks_append(self):
        self.append()
        lock = self.storage / "identity-events/W7.4.lock"
        lock.write_bytes(b"")
        before = self.snapshot()
        catalog = history.inspect_workstream_catalog(self.root)
        self.assertEqual(catalog["status"], "degraded")
        self.assertIn("legacy-identity-writer-lock", catalog["diagnostics"])
        self.assertEqual([item["workstream_id"] for item in catalog["items"]], ["W7.4"])
        with self.assertRaisesRegex(ValueError, "legacy identity writer locked"):
            self.append()
        self.assertEqual(before, self.snapshot())

    def test_sibling_lock_identity_can_register_while_original_is_writing(self):
        real_link = history.os.link
        def publish_with_sibling(source, destination):
            if destination.parent.name == "review-task":
                self.append(workstream_id="review-task.lock")
                catalog = history.inspect_workstream_catalog(self.root)
                self.assertEqual(catalog["status"], "ready")
                self.assertEqual([item["workstream_id"] for item in catalog["items"]],
                                 ["review-task", "review-task.lock"])
            return real_link(source, destination)
        with mock.patch.object(history.os, "link", side_effect=publish_with_sibling):
            self.append(workstream_id="review-task")
        self.assertFalse(self.append(workstream_id="review-task")["writes_performed"])

    def test_corrupt_or_truncated_suffix_is_diagnostic_only(self):
        first = self.append()
        directory = self.storage / "identity-events/W7.4"
        bad = directory / ("2-" + "0" * 64 + ".json")
        bad.write_bytes(b'{"schema_version":')
        before = self.snapshot()
        result = history.inspect_workstream_identity(self.root, "W7.4")
        self.assertEqual(result["status"], "degraded")
        self.assertEqual(result["events"], [first["event"]])
        self.assertFalse(result["registered_v2"])
        with self.assertRaisesRegex(ValueError, "degraded"):
            self.append()
        self.assertEqual(before, self.snapshot())

    def test_valid_hash_cannot_hide_broken_predecessor(self):
        first = self.append()
        request = self.next_request(first, "binding-observed", {
            "adapter": "codex", "host_id": "local", "session_id": "s", "worktree_id": "w",
            "binding_state": "active"})
        second = self.append(**request)["event"]
        directory = self.storage / "identity-events/W7.4"
        next(directory.glob("2-*.json")).unlink()
        second["previous_event_sha256"] = "0" * 64
        second["event_id"] = "identity-event-" + history._digest({k: v for k, v in second.items() if k != "event_id"})[:24]
        (directory / f"2-{history._digest(second)}.json").write_bytes(history._canonical(second))
        self.assertEqual(history.inspect_workstream_identity(self.root, "W7.4")["status"], "degraded")

    def test_strict_privacy_and_schema_rejection_before_storage(self):
        cases = [dict(source_class="trusted"), dict(expected_revision=True),
                 dict(workstream_id="../escape"), dict(occurred_at="2026-09-06"),
                 dict(evidence_refs=[]), dict(evidence_refs=["C:/private/report"]),
                 dict(evidence_refs=["https://example.com"]), dict(evidence_refs=["a//b"])]
        for key in ("prompt", "transcript", "source_body", "diff", "secret"):
            cases.append(dict(payload={**self.request["payload"], key: "forbidden"}))
        for label in ("C:\\private\\task", "/home/private/task", "sk-123456789abcdef", "password=abc"):
            cases.append(dict(payload={**self.request["payload"], "label": label}))
        cases.append(dict(payload={**self.request["payload"], "organization_absence_reason": None}))
        for changes in cases:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.append(**changes)
        self.assertFalse(self.storage.exists())

    def test_v1_compatibility_and_catalog_conflict_preserve_both_sources(self):
        record = {"schema_version": 1, "contract_type": "workstream-history-summary", "workstream_id": "W7.4",
                  "revision": 1, "display": {"task_code": None, "label": "old label"},
                  "classification": {"primary_subsystem_id": "documentation-system", "program_path": [], "series_id": None, "series_order": None},
                  "historical_state": {"record_kind": "retired-session", "observed_lifecycle_phase": "validating",
                                       "runtime_condition": "offline", "closure_reason": None, "captured_at": "2026-09-01T00:00:00Z"},
                  "git": {"final_head_oid": "a" * 40, "branch_ref": "refs/heads/old"}, "lineage": None,
                  "references": {"validation_refs": [], "relation_ids": [], "source_evidence_ids": ["archive:old"]},
                  "visibility": "git-private-local-only"}
        history.validate_history_record(record)
        directory = self.storage / "strict-records/W7.4"
        directory.mkdir(parents=True)
        path = directory / f"1-{history._digest(record)}.json"
        path.write_bytes(history._canonical(record))
        v1_before = history.inspect_workstream_history(self.root)
        nodes_before = history.history_nodes(self.root)
        bytes_before = path.read_bytes()
        old = history.inspect_workstream_catalog(self.root)["items"][0]
        self.assertFalse(old["registered_v2"])
        self.append()
        result = history.inspect_workstream_catalog(self.root)
        self.assertEqual(result["status"], "degraded")
        self.assertEqual(len(result["items"]), 1)
        self.assertEqual(result["items"][0]["sources"], ["v1-history", "v2-identity"])
        self.assertEqual(result["items"][0]["source_conflicts"], ["label", "primary-subsystem"])
        first = self.append()
        self.append(**self.next_request(first, "status-observed", {
            "lifecycle_phase": "implementing", "runtime_condition": "active",
            "evidence_freshness": "current", "head_oid": "b" * 40}))
        conflicts = history.inspect_workstream_catalog(self.root)["items"][0]["source_conflicts"]
        self.assertIn("status-observation", conflicts)
        self.assertIn("head-observation", conflicts)
        self.assertEqual(v1_before, history.inspect_workstream_history(self.root))
        self.assertEqual(nodes_before, history.history_nodes(self.root))
        self.assertEqual(bytes_before, path.read_bytes())

    def test_source_class_never_verifies_evidence(self):
        for source in ("tool-derived", "agent-reported", "maintainer-confirmed"):
            self.append(workstream_id=source, source_class=source)
            result = history.inspect_workstream_identity(self.root, source)
            self.assertFalse(result["evidence_verified"])
            self.assertEqual(result["evidence_status"], "unknown")

    def test_concurrent_writer_cannot_publish_second_registration(self):
        real_link = history.os.link
        def competing_writer(*args):
            with self.assertRaisesRegex(ValueError, "locked"):
                self.append(idempotency_key="competing")
            return real_link(*args)
        with mock.patch.object(history.os, "link", side_effect=competing_writer):
            self.append()
        self.assertEqual(history.inspect_workstream_identity(self.root, "W7.4")["revision"], 1)

    def test_reader_bounds_and_duplicate_json_fail_closed(self):
        self.append()
        directory = self.storage / "identity-events/W7.4"
        record = next(directory.glob("1-*.json"))
        raw = record.read_bytes()
        record.write_bytes(b'{"revision":1,' + raw[1:])
        self.assertEqual(history.inspect_workstream_identity(self.root, "W7.4")["status"], "degraded")
        record.write_bytes(raw)
        with mock.patch.object(history, "MAX_RECORD_BYTES", 10):
            self.assertEqual(history.inspect_workstream_identity(self.root, "W7.4")["status"], "degraded")
        self.assertEqual(record.read_bytes(), raw)

    def test_unsafe_directory_refuses_reader_and_writer_without_leaking_path(self):
        self.append()
        before = self.snapshot()
        with mock.patch.object(history, "_unsafe", return_value=True):
            result = history.inspect_workstream_identity(self.root, "W7.4")
            self.assertEqual(result["status"], "degraded")
            self.assertNotIn(str(self.root), str(result))
            with self.assertRaises(ValueError):
                self.append()
        self.assertEqual(before, self.snapshot())


class TargetedPreservationTests(unittest.TestCase):
    def topology(self):
        root = Path(tempfile.gettempdir()) / "preservation-routing-only"
        def item(identifier, parent=None, suffix=""):
            record = {"workstream_id": identifier, "head": "1" * 40, "branch": "refs/heads/" + identifier,
                      "lineage": {"base_workstream_id": parent}}
            return {"path": root if identifier == "own" and not suffix else root.parent / (identifier + suffix),
                    "record": record, "session_sha256": history._digest(record)}
        index = {"own": [item("own", "parent")], "parent": [item("parent")],
                 "child": [item("child", "own")], "unrelated": [item("unrelated"), item("unrelated", suffix="-duplicate")],
                 "cycle-a": [item("cycle-a", "cycle-b")], "cycle-b": [item("cycle-b", "cycle-a")],
                 "bad-state": [item("bad-state")]}
        index["bad-state"][0]["record"]["runtime_condition"] = "invalid-unrelated-runtime"
        for number in range(100):
            identifier = "unrelated-" + str(number)
            index[identifier] = [item(identifier)]
        return root, index

    def actual(self, index):
        by_path = {item["path"]: item["record"] for items in index.values() for item in items}
        def inspect(path, **kwargs):
            record = by_path[path]
            return {"session": {"state": "current", "record": record},
                    "identity": {"head": record["head"], "branch": record["branch"]}}
        return inspect

    def test_only_actual_endpoints_checked_despite_unrelated_duplicates_cycles_and_bad_state(self):
        from project_orrery_core import collaboration as c
        root, index = self.topology()
        with mock.patch.object(c, "_worktree_records", return_value=[]) as registry, \
             mock.patch.object(history, "_preservation_metadata", return_value=index) as metadata, \
             mock.patch.object(c, "inspect_worktree_status", side_effect=self.actual(index)) as inspect:
            result = history._preservation_endpoints(root, "own")
        self.assertEqual(set(result), {"own", "parent", "child"})
        self.assertEqual(inspect.call_count, 3)
        self.assertEqual({call.args[0] for call in inspect.call_args_list},
                         {index[key][0]["path"] for key in ("own", "parent", "child")})
        registry.assert_called_once(); metadata.assert_called_once()

    def test_related_ambiguity_cycles_and_version_changes_are_rejected(self):
        from project_orrery_core import collaboration as c
        import copy
        for failure in ("duplicate-own", "duplicate-parent", "duplicate-child", "cycle", "version-drift", "metadata-drift"):
            with self.subTest(failure=failure):
                root, index = self.topology()
                if failure.startswith("duplicate-"):
                    key = failure.removeprefix("duplicate-")
                    index[key].append(copy.deepcopy(index[key][0]))
                if failure == "cycle":
                    index["parent"][0]["record"]["lineage"]["base_workstream_id"] = "own"
                actual = self.actual(index)
                def inspect(path, **kwargs):
                    value = copy.deepcopy(actual(path, **kwargs))
                    if failure == "version-drift":
                        value["identity"]["head"] = "2" * 40
                    if failure == "metadata-drift":
                        value["session"]["record"]["lineage"]["base_workstream_id"] = "changed"
                    return value
                with mock.patch.object(c, "_worktree_records", return_value=[]), \
                     mock.patch.object(history, "_preservation_metadata", return_value=index), \
                     mock.patch.object(c, "inspect_worktree_status", side_effect=inspect) as calls:
                    with self.assertRaisesRegex(ValueError, "ambiguous|cycle|drift"):
                        history._preservation_endpoints(root, "own")
                self.assertLessEqual(calls.call_count, 1)

    def test_metadata_discovery_uses_one_common_lookup_and_no_peer_git_status(self):
        from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture
        from project_orrery_core import collaboration as c
        with CollaborationGitFixture() as fixture:
            c.write_workstream_session(fixture.worktree_b, workstream_id="metadata-own",
                primary_subsystem_id="project-structure", expected_writes=["README.md"], lifecycle_phase="implementing")
            entries = c._worktree_records(fixture.repository)
            run = history.subprocess.run
            with mock.patch.object(c, "inspect_worktree_status", side_effect=AssertionError("full peer inspection")), \
                 mock.patch.object(history.subprocess, "run", wraps=run) as commands:
                index = history._preservation_metadata(fixture.worktree_b, entries)
            self.assertEqual(set(index), {"metadata-own"})
            self.assertEqual(index["metadata-own"][0]["path"].resolve(), fixture.worktree_b.resolve())
            self.assertEqual(set(index["metadata-own"][0]["record"]), {"workstream_id", "head", "branch", "lineage"})
            self.assertEqual(len(index["metadata-own"][0]["session_sha256"]), 64)
            self.assertEqual(commands.call_count, 1)
            self.assertEqual(commands.call_args.args[0][-2:], ["rev-parse", "--git-common-dir"])


class PreservationFlowTests(unittest.TestCase):
    def test_closed_failures_recover_without_duplicate_transition(self):
        from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture
        from project_orrery_core import collaboration as c
        with CollaborationGitFixture() as fixture:
            c.write_workstream_session(fixture.worktree_b, workstream_id="preservation-failed",
                primary_subsystem_id="project-structure", expected_writes=["README.md"], lifecycle_phase="implementing")
            request = dict(lifecycle_phase="closed", closure_reason="abandoned", runtime_condition="failed",
                           reason="isolated failure", occurred_at="2026-09-08T06:00:00Z")
            original = c.inspect_worktree_status(fixture.worktree_b)["session"]["record"]
            with mock.patch.object(history.os, "fsync", side_effect=OSError("disk unavailable")):
                with self.assertRaises(OSError):
                    c.transition_workstream_session(fixture.worktree_b, **request)
            self.assertEqual(history.inspect_preservations(fixture.repository)["records"], [])
            self.assertEqual(original, c.inspect_worktree_status(fixture.worktree_b)["session"]["record"])
            real_link = history.os.link
            def publish_then_fail(*args, **kwargs):
                real_link(*args, **kwargs)
                raise OSError("reply lost after prepare publication")
            with mock.patch.object(history.os, "link", side_effect=publish_then_fail):
                with self.assertRaises(OSError):
                    c.transition_workstream_session(fixture.worktree_b, **request)
            self.assertEqual(history.inspect_preservations(fixture.repository)["records"], [])
            self.assertEqual(original, c.inspect_worktree_status(fixture.worktree_b)["session"]["record"])
            with mock.patch.object(c, "_write_private_session", side_effect=OSError("before action")):
                partial = c.transition_workstream_session(fixture.worktree_b, **request)
            self.assertEqual(partial["preservation"]["status"], "partial")
            self.assertEqual(history.inspect_preservations(fixture.repository)["records"], [])
            with mock.patch.object(history, "commit_preservation", side_effect=OSError("after action")):
                partial = c.transition_workstream_session(fixture.worktree_b, **request)
            self.assertEqual(partial["preservation"]["status"], "partial")
            changed = c.inspect_worktree_status(fixture.worktree_b)["session"]["record"]
            self.assertEqual(changed["lifecycle_revision"], original["lifecycle_revision"] + 1)
            self.assertEqual(changed["runtime_condition"], "failed")
            completed = c.transition_workstream_session(fixture.worktree_b, **request)
            self.assertTrue(completed["preservation"]["history_snapshot_ready"])
            self.assertEqual(changed, c.inspect_worktree_status(fixture.worktree_b)["session"]["record"])
            with self.assertRaisesRegex(ValueError, "idempotency"):
                c.transition_workstream_session(fixture.worktree_b, **{**request, "occurred_at": "2026-09-08T06:01:00Z"})
            records = history.inspect_preservations(fixture.repository)["records"]
            self.assertEqual(len(records), 1)
            event = records[0]
            directory = history._preservation_directory(fixture.repository, "preservation-failed")
            pending = next(p for p in directory.iterdir() if p.name.startswith("1-"))
            clean = pending.read_bytes()
            pending.write_bytes(clean.replace(b'"prepared"', b'"committed"'))
            with self.assertRaises(ValueError):
                history.inspect_preservations(fixture.repository)
            pending.write_bytes(clean)
            with mock.patch.object(history, "_unsafe", return_value=True):
                with self.assertRaises(ValueError):
                    history.inspect_preservations(fixture.repository)
            with self.assertRaisesRegex(ValueError, "CAS"):
                history._append_preservation(fixture.repository, {**event, "phase": "failed"}, expected_revision=0, expected_previous=None)
            lock = directory / ".writer.lock"
            lock.write_bytes(b"isolated competing writer")
            with self.assertRaisesRegex(ValueError, "locked"):
                history.commit_preservation(fixture.worktree_b, event)
            lock.unlink()
            # Product semantic/strict-store checks, not a repeat of schema bootstrap.
            import copy
            bad = copy.deepcopy(event)
            del bad["snapshot"]["branch_ref"]
            bad["event_sha256"] = history._digest({k: v for k, v in bad.items() if k != "event_sha256"})
            with self.assertRaises(ValueError):
                history.validate_preservation_event(bad)
            bad = copy.deepcopy(event)
            bad["snapshot"]["label"] = "C:/private/credential.txt"
            bad["event_sha256"] = history._digest({k: v for k, v in bad.items() if k != "event_sha256"})
            with self.assertRaises(ValueError):
                history.validate_preservation_event(bad)
            with self.assertRaisesRegex(ValueError, "cycle"):
                history._preservation_acyclic([("a", "b"), ("b", "c"), ("c", "a")])
            with self.assertRaisesRegex(ValueError, "idempotency"):
                history._append_preservation(fixture.repository, {**event, "snapshot": {**event["snapshot"], "label": "conflict"}},
                    expected_revision=2, expected_previous=event["event_sha256"])
            fixture.git(fixture.worktree_b, "commit", "--allow-empty", "-m", "isolated post-close drift")
            with self.assertRaisesRegex(ValueError, "drift"):
                history.commit_preservation(fixture.worktree_b, event)

    def test_normal_integration_closed_and_exact_replay(self):
        from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture
        from tests.test_workspace_maintenance import WorkspaceMaintenanceTests
        from project_orrery_core import collaboration as c
        from project_orrery_core.review import write_closure_record
        with CollaborationGitFixture() as fixture:
            package, closure = WorkspaceMaintenanceTests()._closed(fixture)
            self.assertTrue(closure["preservation"]["history_snapshot_ready"])
            events = history.inspect_preservations(fixture.repository)["records"]
            self.assertEqual([e["snapshot"]["lifecycle_phase"] for e in events], ["integrated", "closed"])
            before = c.inspect_worktree_status(fixture.worktree_b)["session"]["record"]
            replay = c.transition_workstream_session(fixture.worktree_b, lifecycle_phase="closed",
                closure_reason="integrated", reason="maintenance fixture closes the integrated workstream",
                occurred_at="2026-08-01T12:10:01Z")
            self.assertTrue(replay["preservation"]["history_snapshot_ready"])
            self.assertEqual(before, c.inspect_worktree_status(fixture.worktree_b)["session"]["record"])
            self.assertEqual(events, history.inspect_preservations(fixture.repository)["records"])

    def test_unverified_parent_stays_unknown_and_unrelated_identity_collision_blocks_prepare(self):
        from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture
        from project_orrery_core import collaboration as c
        with CollaborationGitFixture() as fixture:
            head = fixture.git(fixture.worktree_b, "rev-parse", "HEAD").stdout.strip()
            c.write_workstream_session(fixture.worktree_b, workstream_id="unknown-child",
                primary_subsystem_id="project-structure", expected_writes=["README.md"], lifecycle_phase="implementing",
                base_workstream_id="missing-parent", task_base_oid=head)
            result = c.transition_workstream_session(fixture.worktree_b, lifecycle_phase="closed", closure_reason="abandoned",
                reason="isolated unknown", occurred_at="2026-09-08T06:02:00Z")
            edge, = result["preservation"]["event"]["snapshot"]["mechanical_lineage"]
            self.assertEqual(edge["status"], "unknown")
            self.assertIsNone(edge["target_head_oid"])
            # A trusted earlier snapshot of a different task base is still not
            # confirmation of the newly bound missing-parent reference.
            import copy
            old = copy.deepcopy(result["preservation"]["event"])
            old_edge = old["snapshot"]["mechanical_lineage"][0]
            old_edge.update(status="verified", task_base_oid="a" * 40, target_head_oid="a" * 40)
            actual = c.inspect_worktree_status(fixture.worktree_b)["session"]["record"]
            with mock.patch.object(history, "inspect_preservations", return_value={"records": [old]}):
                refreshed = history._preservation_snapshot(fixture.worktree_b, actual, [])
            self.assertEqual(refreshed["mechanical_lineage"][0]["status"], "unknown")
            self.assertEqual(refreshed["mechanical_lineage"][0]["task_base_oid"], head)
            # A second registered identity with the same key is not evidence.
            c.write_workstream_session(fixture.worktree_a, workstream_id="unknown-child",
                primary_subsystem_id="project-structure", expected_writes=["README.md"], lifecycle_phase="implementing")
            with self.assertRaisesRegex(ValueError, "ambiguous"):
                c.transition_workstream_session(fixture.worktree_a, lifecycle_phase="closed", closure_reason="abandoned",
                    reason="collision", occurred_at="2026-09-08T06:03:00Z")

    def test_both_endpoints_removed_preserve_mechanical_verification_only(self):
        from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture
        from project_orrery_core import collaboration as c
        from project_orrery_core.workstream_relations import load_relation_graph
        with CollaborationGitFixture() as fixture:
            child = fixture.root / "preservation-child"
            fixture.git(fixture.repository, "worktree", "add", "-b", "codex/preservation-child", str(child), "main")
            c.write_workstream_session(fixture.worktree_b, workstream_id="preserved-parent",
                primary_subsystem_id="project-structure", expected_writes=["README.md"], lifecycle_phase="implementing")
            base = fixture.git(child, "rev-parse", "HEAD").stdout.strip()
            # Model a legacy session predating native auto-capture. The normal
            # builder still verifies real Git and parent bindings; no confirmed
            # history is fabricated. Closing below uses the real public path.
            c._write_private_session(child, c.build_workstream_session(child, workstream_id="preserved-child",
                primary_subsystem_id="project-structure", expected_writes=["README.md"], lifecycle_phase="implementing",
                base_workstream_id="preserved-parent", task_base_oid=base))
            # Parent first: its incoming child's verification must survive and
            # be reused when the child subsequently closes without a live parent.
            for target in (fixture.worktree_b, child):
                result = c.transition_workstream_session(target, lifecycle_phase="closed", closure_reason="abandoned",
                    runtime_condition="offline", reason="isolated completed observation", occurred_at="2026-09-08T06:01:00Z")
                self.assertTrue(result["preservation"]["history_snapshot_ready"])
                self.assertEqual(target.resolve().parent, fixture.root.resolve())
                self.assertTrue(fixture.root.name.startswith("orrery-collaboration-"))
                self.assertNotEqual(target.resolve(), ROOT.resolve())
                fixture.git(fixture.repository, "worktree", "remove", "--", str(target.resolve()))
            records = history.inspect_preservations(fixture.repository)["records"]
            self.assertEqual(len(records), 2)
            self.assertTrue(all(e["snapshot"]["mechanical_lineage"][0]["status"] == "verified" for e in records))
            graph = load_relation_graph(fixture.repository, include_legacy=False)
            self.assertEqual({n["workstream_id"] for n in graph["nodes"]}, {"preserved-parent", "preserved-child"})
            self.assertEqual(graph["edges"], [])
            self.assertEqual(len(graph["historical_relation_events"]), 1)
            self.assertEqual(graph["historical_relation_events"][0]["evidence"]["status"], "confirmed")
            self.assertEqual(graph["historical_relation_events"][0]["origin"], "workstream-preservation-v1")
            self.assertFalse(any(n["session_state"] == "current" for n in graph["nodes"]))

    def test_actual_maintenance_remove_requires_committed_preservation(self):
        from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture
        from tests.test_workspace_maintenance import WorkspaceMaintenanceTests
        from project_orrery_core.maintenance import run_maintenance_scan, execute_quick_remove_item
        with CollaborationGitFixture() as fixture:
            WorkspaceMaintenanceTests()._closed(fixture)
            # Explicit disposable boundary before the real remove function.
            self.assertTrue(fixture.root.name.startswith("orrery-collaboration-"))
            self.assertEqual(fixture.worktree_b.resolve().parent, fixture.root.resolve())
            self.assertNotEqual(fixture.worktree_b.resolve(), ROOT.resolve())
            scan = run_maintenance_scan(fixture.repository, reason="manual", now="2026-08-27T12:00:00Z")
            item = next(i for i in scan["queue"] if Path(i["workspace_path"]).resolve() == fixture.worktree_b.resolve())
            result = execute_quick_remove_item(fixture.repository, item_id=item["item_id"], actor_id="maintainer",
                                              confirmed_at="2026-08-27T12:02:00Z")
            self.assertEqual(result["receipt"]["outcome"], "verified", result)
            self.assertTrue(result["receipt"]["preflight"]["preservation"]["verified"])
            self.assertFalse(fixture.worktree_b.exists())
            self.assertEqual(len(history.inspect_preservations(fixture.repository)["records"]), 3)
            fixture.git(fixture.repository, "cat-file", "-e", item["binding"]["head"] + "^{commit}")


if __name__ == "__main__":
    unittest.main()
