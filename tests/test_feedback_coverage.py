from __future__ import annotations

import copy
import io
import json
import os
import sys
import threading
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for package in ("project-orrery-core", "project-orrery-cli"):
    sys.path.insert(0, str(ROOT / "packages" / package / "src"))
from project_orrery_core import feedback_coverage as f
from project_orrery_cli.feedback import main

DELIVERIES = json.loads((ROOT / "tests/fixtures/feedback-coverage/deliveries.json").read_text())


class FeedbackCoverageTests(unittest.TestCase):
    def setUp(self):
        self.context = f.isolated_feedback_fixture(DELIVERIES)
        self.addCleanup(self.context.close)
        self.root = self.context.root

    def record(self, identity="feedback-a", *, coverage=None, revision=1, previous=None, supersedes=None, member="fixture-user"):
        return f.build_feedback(feedback_id=identity, revision=revision, previous_event_sha256=previous,
            idempotency_key=f"{identity}-{revision}", recorded_at="2026-09-08T00:00:00Z",
            source={"kind": "fixture-confirmed", "evidence_ref": f"fixture:evidence-{identity}", "member_id": member},
            coverage=coverage if coverage is not None else [{**d, "decision": "accepted"} for d in DELIVERIES],
            supersedes=supersedes or [], note="Fixture review of exact delivery scopes.")

    def append(self, record, *, confirm=True, expected=None):
        if confirm:
            self.context.confirm_feedback(record)
        return f.append_feedback(self.root, record, expected_revision=record["revision"]-1 if expected is None else expected,
                                 fixture=self.context)

    def inspect(self, **kwargs):
        return f.inspect_feedback(self.root, fixture=self.context, **kwargs)

    def test_one_atomic_record_covers_multiple_deliveries_without_side_effects(self):
        record = self.record()
        result = self.append(record)
        view = self.inspect()
        self.assertTrue(result["writes_performed"])
        self.assertEqual(view["record_count"], 1)
        self.assertEqual([r["status"] for r in view["coverage"]], ["accepted", "accepted"])
        self.assertFalse(view["execution_capability"])
        self.assertFalse(view["network_performed"])
        self.assertFalse(view["task_lifecycle_written"])
        private = self.root / ".git/orrery"
        self.assertEqual([p.name for p in private.iterdir()], ["feedback-coverage-v1"])
        self.assertEqual(len(list((private / "feedback-coverage-v1").iterdir())), 1)

    def test_idempotency_ignores_retry_time_and_order_but_rejects_semantic_conflict(self):
        record = self.record()
        self.append(record)
        retry = copy.deepcopy(record)
        retry["recorded_at"] = "2026-09-08T01:00:00Z"
        retry["coverage"].reverse()
        retry["event_sha256"] = f.feedback_sha256(retry)
        result = self.append(retry, expected=0)
        self.assertTrue(result["deduplicated"])
        self.assertEqual(result["record"], record)
        retry["note"] = "Changed intent"
        retry["event_sha256"] = f.feedback_sha256(retry)
        with self.assertRaisesRegex(f.FeedbackCoverageError, "idempotency"):
            self.append(retry)
        self.assertEqual(self.inspect()["record_count"], 1)

    def test_cas_rejects_stale_revision_hash_and_source_member_change(self):
        first = self.record()
        self.append(first)
        next_record = self.record(revision=2, previous=first["event_sha256"])
        with self.assertRaisesRegex(f.FeedbackCoverageError, "CAS"):
            self.append(next_record, expected=0)
        bad = self.record(revision=2, previous="0" * 64)
        with self.assertRaisesRegex(f.FeedbackCoverageError, "previous hash"):
            self.append(bad)
        bad = self.record(revision=2, previous=first["event_sha256"], member="other-user")
        with self.assertRaisesRegex(f.FeedbackCoverageError, "source member"):
            self.append(bad)
        self.append(next_record)
        self.assertEqual(self.inspect()["record_count"], 2)

    def test_partial_changes_and_supersedes_preserve_unrelated_coverage(self):
        first = self.record()
        self.append(first)
        correction = self.record("feedback-b", coverage=[{**DELIVERIES[0], "decision": "changes-requested"}],
                                 supersedes=[{"feedback_id": first["feedback_id"], "revision": 1}])
        self.append(correction)
        view = self.inspect()
        self.assertEqual([r["status"] for r in view["coverage"]], ["changes-requested", "accepted"])
        self.assertEqual(len(view["records"]), 2)
        self.assertFalse(view["coverage"][0]["claims"][0]["active"])
        self.assertTrue(view["coverage"][1]["claims"][0]["active"])
        later_revision = self.record(revision=2, previous=first["event_sha256"])
        self.append(later_revision)
        view = self.inspect()
        self.assertEqual(view["coverage"][0]["status"], "conflicted")
        later_claim = next(c for c in view["coverage"][0]["claims"] if c["revision"] == 2)
        self.assertTrue(later_claim["active"])

    def test_conflicts_do_not_use_arrival_time_or_latest_revision(self):
        self.append(self.record("z-first"))
        self.append(self.record("a-last", coverage=[{**DELIVERIES[0], "decision": "rejected"}]))
        view = self.inspect()
        self.assertEqual(view["coverage"][0]["status"], "conflicted")
        self.assertEqual(view["coverage"][1]["status"], "accepted")
        old = self.record("z-first")
        newer = self.record("z-first", revision=2, previous=old["event_sha256"],
                            coverage=[{**DELIVERIES[1], "decision": "changes-requested"}])
        self.append(newer)
        self.assertEqual(self.inspect()["coverage"][1]["status"], "conflicted")

    def test_new_version_and_wrong_identity_never_inherit_acceptance(self):
        self.append(self.record())
        new = {**DELIVERIES[0], "head_oid": "c" * 40}
        self.assertEqual(self.inspect(coverage=[new])["coverage"][0]["status"], "pending")
        self.assertFalse(self.inspect(coverage=[new])["coverage_complete"])
        with f.isolated_feedback_fixture([*DELIVERIES, new]) as updated_context:
            old = self.record()
            updated_context.confirm_feedback(old)
            f.append_feedback(updated_context.root, old, expected_revision=0, fixture=updated_context)
            view = f.inspect_feedback(updated_context.root, fixture=updated_context, coverage=[new])
            self.assertEqual(view["coverage"][0]["status"], "pending")
            self.assertFalse(view["coverage_complete"])
        for field, value in (("workstream_id", "other"), ("delivery_ref", "fixture:absent"),
                             ("scope_ref", "fixture:other"), ("head_oid", "d" * 40)):
            changed = {**DELIVERIES[0], field: value}
            record = self.record(f"mismatch-{field}", coverage=[{**changed, "decision": "accepted"}])
            self.append(record)
            view = self.inspect(coverage=[changed])
            self.assertEqual(view["coverage"][0]["status"], "unverified")
            self.assertTrue(view["unresolved_references"])

    def test_source_kind_cannot_authenticate_or_supersede_verified_feedback(self):
        self.append(self.record())
        forged = self.record("forged", coverage=[{**DELIVERIES[0], "decision": "rejected"}],
                             supersedes=[{"feedback_id": "feedback-a", "revision": 1}])
        self.append(forged, confirm=False)
        view = self.inspect()
        self.assertEqual(view["coverage"][0]["status"], "accepted")
        self.assertEqual(view["coverage"][0]["claims"][1]["source_status"], "unverified")
        self.assertTrue(view["coverage"][0]["reported_conflict"])
        self.assertTrue(view["coverage"][0]["requires_reconciliation"])
        self.assertFalse(view["coverage_complete"])
        ordinary = f.inspect_feedback(self.root)
        self.assertEqual(ordinary["source_capability"], "unsupported")
        self.assertTrue(all(row["status"] == "unverified" for row in ordinary["coverage"]))
        changed = self.record("changed")
        self.context.confirm_feedback(changed)
        changed["note"] = "Changed after confirmation"
        changed["event_sha256"] = f.feedback_sha256(changed)
        self.append(changed, confirm=False)
        claim = next(r for r in self.inspect()["coverage"][0]["claims"] if r["feedback_id"] == "changed")
        self.assertEqual(claim["source_status"], "unverified")

    def test_real_writes_and_foreign_fixture_context_are_refused(self):
        with self.assertRaisesRegex(f.FeedbackCoverageError, "isolated fixtures"):
            f.append_feedback(self.root, self.record(), expected_revision=0)
        with f.isolated_feedback_fixture([]) as other:
            with self.assertRaisesRegex(f.FeedbackCoverageError, "does not own"):
                f.append_feedback(other.root, self.record(), expected_revision=0, fixture=self.context)
        with self.assertRaises(f.FeedbackCoverageError):
            f.FeedbackFixture(object(), [])
        self.assertFalse((self.root / ".git/orrery").exists())

    def test_task_identifiers_are_valid_but_credential_tokens_are_rejected(self):
        record = self.record("task-one")
        record["source"].update(member_id="task-reviewer", evidence_ref="task:evidence/task-one")
        record["coverage"] = [{"workstream_id": "task-one", "delivery_ref": "task-delivery:task-one",
                               "head_oid": "a" * 40, "scope_ref": "task-scope:task-one"} | {"decision": "accepted"}]
        record["note"] = "Review task-one; ask-owner about task-two."
        record["event_sha256"] = f.feedback_sha256(record)
        f.validate_feedback(record)
        self.assertEqual(f.build_feedback(**record), record)
        for path in (("feedback_id",), ("idempotency_key",), ("source", "member_id"),
                     ("source", "evidence_ref"), ("coverage", 0, "workstream_id"),
                     ("coverage", 0, "delivery_ref"), ("coverage", 0, "scope_ref"), ("note",)):
            for credential in ("sk-fixtureSecret123", "ghp_fixtureSecret123", "github_pat_fixtureSecret123",
                               "route:sk-fixtureSecret123", "route:ghp_fixtureSecret123",
                               "route:github_pat_fixtureSecret123"):
                with self.subTest(path=path, credential=credential):
                    rejected = copy.deepcopy(record)
                    target = rejected
                    for part in path[:-1]:
                        target = target[part]
                    target[path[-1]] = credential
                    rejected["event_sha256"] = f.feedback_sha256(rejected)
                    with self.assertRaisesRegex(f.FeedbackCoverageError, "private content"):
                        f.validate_feedback(rejected)
        for note in ("Authorization: Bearer fixtureSecret123", "prompt content", "transcript content"):
            rejected = {**record, "note": note}
            rejected["event_sha256"] = f.feedback_sha256(rejected)
            with self.assertRaisesRegex(f.FeedbackCoverageError, "private content"):
                f.validate_feedback(rejected)

    def test_strict_shape_bounds_privacy_and_duplicate_coverage(self):
        mutations = [lambda r: r.update(schema_version=True), lambda r: r.update(revision=True),
            lambda r: r.update(extra="bad"), lambda r: r["source"].update(kind="human"),
            lambda r: r["coverage"][0].update(head_oid="not-a-head"),
            lambda r: r["coverage"][0].update(delivery_ref="../escape"),
            lambda r: r["coverage"][0].update(workstream_id=None),
            lambda r: r.update(recorded_at="2026-99-08T00:00:00Z"),
            lambda r: r.update(note="transcript content"), lambda r: r.update(note="x" * 513),
            lambda r: r.update(coverage=[r["coverage"][0]] * 65),
            lambda r: r["coverage"].append({**r["coverage"][0], "decision": "rejected"})]
        for mutate in mutations:
            record = self.record()
            mutate(record)
            record["event_sha256"] = f.feedback_sha256(record)
            with self.subTest(record=record["feedback_id"]), self.assertRaises(f.FeedbackCoverageError):
                f.validate_feedback(record)
        record = self.record()
        record["event_sha256"] = "0" * 64
        with self.assertRaisesRegex(f.FeedbackCoverageError, "hash"):
            f.validate_feedback(record)

    def test_unknown_supersedes_and_cycle_are_refused(self):
        record = self.record(supersedes=[{"feedback_id": "absent", "revision": 1}])
        with self.assertRaisesRegex(f.FeedbackCoverageError, "stored revision"):
            self.append(record)
        a = self.record("a", supersedes=[{"feedback_id": "b", "revision": 1}])
        b = self.record("b", supersedes=[{"feedback_id": "a", "revision": 1}])
        with self.assertRaisesRegex(f.FeedbackCoverageError, "cycle"):
            f._validate_history([a, b])

    def test_atomic_failure_leaves_old_history_and_retry_recovers(self):
        self.append(self.record())
        next_record = self.record("next")
        with patch.object(f.os, "replace", side_effect=OSError("fixture publication failure")):
            with self.assertRaisesRegex(f.FeedbackCoverageError, "atomic publication"):
                self.append(next_record)
        self.assertEqual(self.inspect()["record_count"], 1)
        self.assertEqual(len(list(f.feedback_storage_root(self.root).iterdir())), 1)
        self.append(next_record)
        self.assertEqual(self.inspect()["record_count"], 2)
        final = self.record("fsync-failure")
        with patch.object(f.os, "fsync", side_effect=OSError("fixture fsync failure")):
            with self.assertRaises(f.FeedbackCoverageError):
                self.append(final)
        self.assertEqual(self.inspect()["record_count"], 2)

    def test_interrupted_temporary_and_lock_never_become_effective(self):
        self.append(self.record())
        store = f.feedback_storage_root(self.root)
        (store / (".pending-" + "a" * 32 + ".tmp")).write_text('{"partial":')
        (store / ".writer.lock").touch()
        self.assertEqual(self.inspect()["record_count"], 1)
        with self.assertRaisesRegex(f.FeedbackCoverageError, "locked"):
            self.append(self.record("next"))
        self.assertTrue((store / ".writer.lock").exists())

    def test_lost_publication_receipt_replays_without_duplicate(self):
        record = self.record()
        original = f.os.replace
        def publish_then_fail(source, target):
            original(source, target)
            raise OSError("fixture response lost after publication")
        with patch.object(f.os, "replace", publish_then_fail):
            with self.assertRaisesRegex(f.FeedbackCoverageError, "atomic publication"):
                self.append(record)
        self.assertEqual(self.inspect()["record_count"], 1)
        result = self.append(record)
        self.assertTrue(result["deduplicated"])
        self.assertFalse(result["writes_performed"])

    def test_concurrent_writer_cannot_race_global_idempotency_key(self):
        first = self.record("first")
        second = self.record("second")
        second["idempotency_key"] = first["idempotency_key"]
        second["event_sha256"] = f.feedback_sha256(second)
        entered, release = threading.Event(), threading.Event()
        errors = []
        original = f.os.replace
        def blocked_publish(source, target):
            entered.set()
            if not release.wait(10):
                raise OSError("fixture synchronization timeout")
            original(source, target)
        def writer():
            try:
                self.append(first)
            except Exception as exc:
                errors.append(exc)
        with patch.object(f.os, "replace", blocked_publish):
            thread = threading.Thread(target=writer)
            thread.start()
            try:
                self.assertTrue(entered.wait(10))
                self.assertEqual(self.inspect()["record_count"], 0)
                with self.assertRaisesRegex(f.FeedbackCoverageError, "locked"):
                    self.append(second)
            finally:
                release.set()
                thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertEqual(errors, [])
        with self.assertRaisesRegex(f.FeedbackCoverageError, "idempotency"):
            self.append(second)
        self.assertEqual(self.inspect()["record_count"], 1)

    def test_fixture_initialization_does_not_inherit_git_directory_override(self):
        before = sorted(p.name for p in (self.root / ".git").iterdir())
        with patch.dict(os.environ, {"GIT_DIR": str(self.root / ".git")}):
            with f.isolated_feedback_fixture([]) as isolated:
                self.assertTrue((isolated.root / ".git").is_dir())
                with self.assertRaisesRegex(f.FeedbackCoverageError, "redirected"):
                    f.append_feedback(isolated.root, self.record(), expected_revision=0, fixture=isolated)
        self.assertEqual(before, sorted(p.name for p in (self.root / ".git").iterdir()))

    def test_corrupt_committed_record_and_missing_revision_fail_closed(self):
        first = self.record()
        self.append(first)
        second = self.record(revision=2, previous=first["event_sha256"])
        self.append(second)
        store = f.feedback_storage_root(self.root)
        first_path = store / f._filename(first)
        first_path.unlink()
        with self.assertRaisesRegex(f.FeedbackCoverageError, "gap"):
            self.inspect()
        first_path.write_text('{"broken":')
        with self.assertRaisesRegex(f.FeedbackCoverageError, "JSON"):
            self.inspect()

    def test_bounded_storage_rejects_depth_reparse_and_count(self):
        self.append(self.record())
        store = f.feedback_storage_root(self.root)
        with patch.object(f, "MAX_RECORDS", 0):
            with self.assertRaisesRegex(f.FeedbackCoverageError, "record limit"):
                self.inspect()
        nested = store / "nested"
        nested.mkdir()
        with self.assertRaisesRegex(f.FeedbackCoverageError, "unsafe"):
            self.inspect()
        nested.rmdir()
        original = Path.lstat
        def reparse(path, *args, **kwargs):
            result = original(path, *args, **kwargs)
            if path == store.parent:
                from types import SimpleNamespace
                return SimpleNamespace(st_mode=result.st_mode, st_file_attributes=1024)
            return result
        with patch.object(Path, "lstat", reparse):
            with self.assertRaisesRegex(f.FeedbackCoverageError, "unsafe"):
                self.inspect()

    def test_dry_run_and_input_limits_leave_no_effective_record(self):
        result = f.append_feedback(self.root, self.record(), expected_revision=0, fixture=self.context, apply=False)
        self.assertFalse(result["writes_performed"])
        self.assertFalse((self.root / ".git/orrery").exists())
        path = self.root / "oversized.json"
        path.write_bytes(b" " * (f.MAX_RECORD_BYTES + 1))
        with self.assertRaises(f.FeedbackCoverageError):
            f.read_feedback_input(path)
        store = f.feedback_storage_root(self.root)
        store.mkdir(parents=True)
        for index in range(4):
            (store / f".pending-{index:032x}.tmp").touch()
        with patch.object(f, "MAX_RECORDS", 1):
            with self.assertRaisesRegex(f.FeedbackCoverageError, "entry limit"):
                self.inspect()

    def test_cli_validate_inspect_fixture_and_invalid_input(self):
        path = self.root / "input.json"
        path.write_text(json.dumps(self.record()), encoding="utf-8")
        for args in (["validate", str(path), "--json"], ["fixture-run", str(path), "--json"],
                     ["inspect", "--target", str(self.root), "--json"]):
            with redirect_stdout(io.StringIO()) as output:
                code = main(args)
            self.assertEqual(code, 0)
            data = json.loads(output.getvalue())["data"]
            self.assertFalse(data["execution_capability"])
            if "coverage" in data:
                self.assertTrue(all(row["status"] == "unverified" for row in data["coverage"]))
        path.write_text('{"schema_version":1,"schema_version":2}')
        with redirect_stdout(io.StringIO()):
            self.assertNotEqual(main(["validate", str(path), "--json"]), 0)


if __name__ == "__main__":
    unittest.main()
