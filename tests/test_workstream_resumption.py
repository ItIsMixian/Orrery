"""Bounded refusal/CLI checks and isolated native resumption integration."""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for package in ("core", "cli"):
    sys.path.insert(0, str(ROOT / f"packages/project-orrery-{package}/src"))
from project_orrery_core import workstream_resumption as core
from project_orrery_cli import resumption as cli


class ControlledNativeHost:
    """Disposable host journal; never accepts a user/managed execution directory."""
    supports_restore = True

    def __init__(self, root, journal):
        self.root, self.journal = root, journal
        journal.mkdir()
        self.create_calls = 0

    def inspect_restore(self, operation_id):
        outcome = self.journal / (operation_id + ".result.json")
        intent = self.journal / (operation_id + ".intent.json")
        if outcome.exists():
            return json.loads(outcome.read_text(encoding="utf-8"))
        if intent.exists():
            request = json.loads(intent.read_text(encoding="utf-8"))
            return {"operation_id": operation_id, "preview_sha256": request["preview_sha256"], "status": "unknown"}
        return None

    def restore_once(self, request):
        self.create_calls += 1
        # Exclusive publication serializes this fixture identity. A retained
        # intent/lock is unknown, never stolen or used for another create.
        with (self.journal / "identity.lock").open("x", encoding="utf-8") as lock:
            lock.write(request["workstream_id"])
            lock.flush()
            os.fsync(lock.fileno())
        with (self.journal / (request["operation_id"] + ".intent.json")).open("x", encoding="utf-8") as stream:
            json.dump(request, stream)
            stream.flush()
            os.fsync(stream.fileno())
        outcome = core.create_resumption_environment(self.root, request,
            confirmed_preview_sha256=request["preview_sha256"])
        outcome["evidence_ref"] = "fixture:resumption:" + request["operation_id"]
        with (self.journal / (request["operation_id"] + ".result.json")).open("x", encoding="utf-8") as stream:
            json.dump(outcome, stream)
            stream.flush()
            os.fsync(stream.fileno())
        return outcome


class NativeResumptionTests(unittest.TestCase):
    def test_new_environment_preserves_identity_and_enters_real_planning(self):
        from project_orrery_core import execution_planning as ep
        with tempfile.TemporaryDirectory(prefix="orrery-native-resumption-") as temporary:
            base = Path(temporary)
            root, old, destination = base / "project", base / "old", base / "resumed"
            root.mkdir()
            environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
            environment.update(GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
                               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid",
                               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            isolated_environment = mock.patch.dict(os.environ, environment, clear=True)
            isolated_environment.start()
            self.addCleanup(isolated_environment.stop)

            def git(*args):
                return subprocess.run(["git", "-C", str(root), *args], env=environment,
                    check=True, capture_output=True, text=True, timeout=15,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()

            git("-c", "init.templateDir=", "init", "-q", "-b", "main")
            (root / "docs/state").mkdir(parents=True)
            (root / "tests").mkdir()
            (root / "tests/task.py").write_text("# retained fixture delivery\n", encoding="utf-8")
            (root / "docs/state/test-coverage.md").write_text("# Fixture state\n", encoding="utf-8")
            (root / "AGENTS.md").write_text("# Fixture\n\n## test coverage\n\n**ID**: `test-coverage`\n\n"
                "**Truth**: `tests/`.\n\n**Dig**: [State](docs/state/test-coverage.md).\n", encoding="utf-8")
            (root / ".project-orrery.json").write_text('{"name":"fixture","manifest_format":1}', encoding="utf-8")
            plan_document = {"schema_version": 1, "plan_id": "one", "revision": 1, "packages": [{
                "package_id": "A", "label": "继续原目标", "line": "实施", "scope_ref": "docs/plan.md",
                "depends_on": [], "task_ids": ["task-one"]}]}
            (root / "docs/plan.md").write_text("<!-- orrery:plan-packages:v1 -->\n```json\n" +
                json.dumps(plan_document, ensure_ascii=False) + "\n```\n", encoding="utf-8")
            git("add", ".")
            git("-c", "core.hooksPath=", "commit", "-q", "-m", "controlled retained delivery and current authority")
            head = git("rev-parse", "HEAD")
            manifest = base / "adapter.json"
            definition = json.loads((ROOT / "adapters/codex/adapter-manifest.json").read_text(encoding="utf-8"))
            definition["workstream_capabilities"]["adapter_id"] = "controlled-fixture"
            manifest.write_text(json.dumps(definition), encoding="utf-8")
            first = core.history.append_workstream_identity_event(root, workstream_id="task-one",
                expected_revision=0, expected_previous_event_sha256=None, idempotency_key="register",
                occurred_at="2026-09-09T00:00:00Z", event_type="registration", source_class="tool-derived",
                evidence_refs=["docs/plan.md"], payload={"label": "继续原目标", "authority_ref": "authority:" + head,
                    "primary_subsystem_id": "test-coverage", "organization_refs": [],
                    "organization_absence_reason": "classification-pending"})
            core.collaboration.create_worktree(root, workstream_id="task-one", branch="codex/old",
                primary_subsystem_id="test-coverage", path=old, expected_writes=["tests/task.py"],
                governing_docs=["docs/plan.md"])
            attached = core.collaboration.attach_platform_session(old, adapter_manifest=manifest,
                                                                  platform_session_id="old-session")
            core.history.append_workstream_identity_event(root, workstream_id="task-one",
                expected_revision=1, expected_previous_event_sha256=first["event_sha256"], idempotency_key="old-binding",
                occurred_at="2026-09-09T00:00:01Z", event_type="binding-observed", source_class="tool-derived",
                evidence_refs=["fixture:old-environment"], payload={"adapter": "controlled-fixture",
                    "host_id": "local-host", "session_id": "old-session",
                    "worktree_id": attached["session"]["worktree_id"], "binding_state": "active"})
            closed = core.collaboration.transition_workstream_session(old, lifecycle_phase="closed",
                closure_reason="abandoned", runtime_condition="offline", reason="fixture environment retired; goal retained",
                occurred_at="2026-09-09T00:00:02Z")
            self.assertTrue(closed["preservation"]["history_snapshot_ready"])
            # Controlled reclamation stimulus only; this is not a Maintenance or
            # Codex host cleanup receipt. The original native preservation stays.
            git("worktree", "remove", str(old))
            retained = core.inspect_resumption(root, "task-one")
            preservation = retained["preservations"][-1]
            preview = core.plan_resumption(root, workstream_id="task-one",
                preservation_ref=preservation["event_sha256"], operation_id="resume-one", target=destination,
                authority_sha=head, governing_docs=["docs/plan.md"], expected_writes=["tests/task.py"],
                adapter_manifest=manifest, platform_session_id="new-session", recovery_baseline=head, branch="codex/resumed")
            host = ControlledNativeHost(root, base / "host-journal")
            native_popen, calls = subprocess.Popen, []
            def counted(*args, **kwargs):
                calls.append(args[0])
                if len(calls) > 600:
                    raise AssertionError("native resumption process budget exceeded")
                return native_popen(*args, **kwargs)
            with mock.patch("subprocess.Popen", side_effect=counted), mock.patch.dict(os.environ,
                    {"ORRERY_PLANNING_INPUTS": "docs/plan.md", "ORRERY_PLANNING_AUTHORITY_SHA": head}):
                result = core.execute_resumption(root, preview, confirmed_preview_sha256=preview["preview_sha256"], host=host)
                print("restore outcome:", result["status"], "processes:", len(calls), flush=True)
                self.assertEqual(result["status"], "ready", result)
                # Reinstantiate the host to prove the restore receipt was durable.
                restarted = object.__new__(ControlledNativeHost)
                restarted.root, restarted.journal, restarted.create_calls = root, host.journal, 0
                replay = core.execute_resumption(root, preview, confirmed_preview_sha256=preview["preview_sha256"], host=restarted)
                print("replay outcome:", replay["status"], "processes:", len(calls), flush=True)
                self.assertEqual(replay["status"], "ready", replay)
                self.assertEqual(restarted.create_calls, 0)
                planning = ep.collect_execution_planning(destination, workstream_ids=["task-one"])
                print("planning outcome:", planning["arrangements"][0]["arrangement"], "processes:", len(calls), flush=True)
                self.assertEqual(planning["selected_workstream_ids"], ["task-one"])
                self.assertEqual(planning["arrangements"][0]["arrangement"], "reuse", planning)
            self.assertEqual(host.create_calls, 1)
            self.assertFalse(result["old_authority_restored"])
            self.assertFalse(old.exists())
            self.assertEqual((destination / "tests/task.py").read_bytes(), (root / "tests/task.py").read_bytes())
            self.assertEqual(retained["preservations"], core.inspect_resumption(root, "task-one")["preservations"])
            events = core.history.inspect_workstream_identity(root, "task-one")["events"]
            self.assertEqual(sum(e["event_type"] == "registration" for e in events), 1)
            self.assertEqual([e["payload"]["binding_state"] for e in events if e["event_type"] == "binding-observed"],
                             ["active", "released", "active"])
            print("native resumption subprocesses:", len(calls))


class ResumptionRefusalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="orrery-resumption-refusal-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.no_process = mock.patch("subprocess.Popen", side_effect=AssertionError("unexpected subprocess"))
        self.no_process.start()
        self.addCleanup(self.no_process.stop)

    def preview(self):
        manifest = self.root / "adapter.json"
        manifest.write_text("{}", encoding="utf-8")
        value = {"contract_type": "workstream-resumption-preview", "operation_id": "resume-one",
            "workstream_id": "task-one", "preservation_ref": "b" * 64,
            "source_fingerprint": "source-one", "source_head": "a" * 40,
            "target": str(self.root / "restored"), "authority_sha": "c" * 40,
            "governing_docs": ["docs/plan.md"], "expected_writes": ["code.py"],
            "adapter_manifest": str(manifest),
            "adapter_manifest_sha256": core.hashlib.sha256(manifest.read_bytes()).hexdigest(),
            "platform_session_id": "same-session", "adapter_id": "controlled-fixture",
            "result_refs": ["docs/validation/task.md"]}
        value["preview_sha256"] = core._digest(value)
        return value

    def execute(self, plan, host=None):
        return core.execute_resumption(self.root, plan,
            confirmed_preview_sha256=plan["preview_sha256"], host=host)

    def test_default_host_is_unsupported_without_reading_or_writing_source(self):
        with mock.patch.object(core, "inspect_resumption", side_effect=AssertionError("source read")):
            result = self.execute(self.preview())
        self.assertEqual(result["status"], "unsupported")
        self.assertFalse(result["writes_performed"])
        self.assertFalse(result["old_authority_restored"])
        self.assertFalse(result["execution_capability"])
        self.assertFalse(result["native_codex_restore_supported"])
        self.assertEqual(result["capability_scope"], "existing-core-local-session-route")

    def test_modified_preview_is_rejected_before_host_call(self):
        plan = self.preview()
        plan["expected_writes"] = ["other.py"]
        host = mock.Mock(supports_restore=True)
        with self.assertRaisesRegex(ValueError, "confirmation"):
            self.execute(plan, host)
        host.inspect_restore.assert_not_called()
        host.restore_once.assert_not_called()

    def test_native_create_rejects_tampered_request_before_source_reads(self):
        plan = self.preview()
        plan["branch"] = "codex/different"
        with self.assertRaisesRegex(ValueError, "confirmation"):
            core.create_resumption_environment(self.root, plan,
                confirmed_preview_sha256=plan["preview_sha256"])

    def test_real_fixture_journal_keeps_interrupted_intent_without_recreate(self):
        plan = self.preview()
        host = ControlledNativeHost(self.root, self.root / "journal")
        with mock.patch.object(core, "inspect_resumption", return_value={"status": "retained", "source_fingerprint": "source-one"}), \
             mock.patch.object(core, "create_resumption_environment", side_effect=TimeoutError("after intent")) as create:
            first = self.execute(plan, host)
            restarted = object.__new__(ControlledNativeHost)
            restarted.root, restarted.journal, restarted.create_calls = self.root, host.journal, 0
            second = self.execute(plan, restarted)
        self.assertEqual(first["status"], "unknown")
        self.assertEqual(second["status"], "unknown")
        self.assertEqual(restarted.create_calls, 0)
        create.assert_called_once()
        self.assertTrue((host.journal / "identity.lock").is_file())
        self.assertTrue((host.journal / "resume-one.intent.json").is_file())

    def test_new_scope_needing_confirmation_is_not_automatically_acknowledged(self):
        plan = self.preview()
        plan["recovery_baseline"] = "c" * 40
        plan.update(branch="codex/restored", prior_bindings=[], identity_prefix_count=0)
        plan.pop("preview_sha256")
        plan["preview_sha256"] = core._digest(plan)
        host = mock.Mock(supports_restore=True)
        host.inspect_restore.return_value = {"operation_id": "resume-one", "preview_sha256": plan["preview_sha256"],
            "status": "restored", "target": plan["target"], "evidence_ref": "fixture:restored", "worktree_id": "new-tree"}
        session = {"workstream_id": "task-one", "lifecycle_phase": "created", "expected_writes": ["code.py"],
                   "governing_docs": ["docs/plan.md"], "worktree_id": "new-tree", "host_id": "local"}
        with mock.patch.object(core, "inspect_resumption", return_value={"status": "retained", "source_fingerprint": "source-one",
                 "identity": {"v2": {"events": []}}}), \
             mock.patch.object(core.history, "history_storage_root", return_value=self.root), \
             mock.patch.object(core.collaboration, "inspect_worktree_status", return_value={
                 "identity": {"is_primary": False, "dirty": False, "head": "c" * 40,
                              "worktree_id": "new-tree", "branch": "refs/heads/codex/restored"},
                 "session": {"state": "current", "record": session}}), \
             mock.patch.object(core.collaboration, "_git_succeeds", return_value=True), \
             mock.patch.object(core, "_check_recovery_baseline"), \
             mock.patch.object(core.collaboration, "refresh_workstream_scope", return_value={
                 "local_work_allowed": False, "review_ready_blocked": False, "findings": [],
                 "session": {"last_scope_expansion": {"level": "l2"}}}) as refresh, \
             mock.patch.object(core.collaboration, "attach_platform_session") as attach:
            result = self.execute(plan, host)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "native-scope-admission-required")
        refresh.assert_called_once_with(Path(plan["target"]))
        attach.assert_not_called()

    def test_binding_replay_only_allows_this_attempts_exact_suffix(self):
        prefix = [{"event_type": "registration", "payload": {"label": "retained"}}]
        plan = {"identity_prefix_count": 1, "identity_prefix_sha256": core._digest(prefix),
                "v1_sha256": core._digest(None), "preservations_sha256": core._digest([]),
                "prior_bindings": [], "adapter_id": "fixture", "platform_session_id": "new"}
        key, payload = next(iter(core._binding_requests(plan, "new-tree", "local").items()))
        current = {"identity": {"v2": {"status": "ready", "events": prefix + [
            {"event_type": "binding-observed", "idempotency_key": key, "payload": payload}]}},
            "preservations": []}
        self.assertTrue(core._own_binding_extension(current, plan))
        current["identity"]["v2"]["events"][-1]["idempotency_key"] = "unrelated"
        self.assertFalse(core._own_binding_extension(current, plan))

    def test_retained_binding_writer_uses_strict_native_schema_without_git(self):
        prefix = [{"event_type": "registration", "idempotency_key": "registration", "payload": {}}]
        plan = {"identity_prefix_count": 1, "identity_prefix_sha256": core._digest(prefix),
                "prior_bindings": [], "adapter_id": "fixture", "platform_session_id": "new",
                "workstream_id": "task-one", "preservation_ref": "a" * 64}
        def validate(root, **request):
            event = {"schema_version": 2, "contract_type": "workstream-identity-event",
                "workstream_id": request["workstream_id"], "revision": request["expected_revision"] + 1,
                "previous_event_sha256": request["expected_previous_event_sha256"],
                **{k: request[k] for k in ("idempotency_key", "occurred_at", "event_type", "source_class", "evidence_refs", "payload")}}
            event["event_id"] = "identity-event-" + core.history._digest(event)[:24]
            core.history.validate_identity_event(event)
        with mock.patch.object(core.history, "inspect_workstream_identity", return_value={"status": "ready",
                "events": prefix, "revision": 1, "last_event_sha256": "b" * 64}), \
             mock.patch.object(core.history, "append_workstream_identity_event", side_effect=validate) as writer:
            core._record_resumption_bindings(self.root, plan, {"worktree_id": "new-tree", "host_id": "local"})
        writer.assert_called_once()

    def test_changed_retained_source_blocks_before_restore(self):
        host = mock.Mock(supports_restore=True)
        with mock.patch.object(core, "inspect_resumption", return_value={
                "source_fingerprint": "changed", "status": "retained"}):
            result = self.execute(self.preview(), host)
        self.assertEqual(result["reason"], "retained-source-changed")
        host.restore_once.assert_not_called()

    def test_prior_unknown_outcome_is_not_retried(self):
        plan = self.preview()
        host = mock.Mock(supports_restore=True)
        host.inspect_restore.return_value = {"operation_id": plan["operation_id"],
            "preview_sha256": plan["preview_sha256"], "status": "unknown"}
        with mock.patch.object(core, "inspect_resumption", return_value={
                "source_fingerprint": "source-one", "status": "retained"}):
            result = self.execute(plan, host)
        self.assertEqual(result["status"], "unknown")
        self.assertFalse(result["retry_automatically"])
        self.assertEqual(result["result_refs"], ["docs/validation/task.md"])
        host.restore_once.assert_not_called()

    def test_timeout_retains_refs_without_retry_or_cleanup(self):
        host = mock.Mock(supports_restore=True)
        host.inspect_restore.return_value = None
        host.restore_once.side_effect = TimeoutError("fixture-only timeout")
        with mock.patch.object(core, "inspect_resumption", return_value={
                "source_fingerprint": "source-one", "status": "retained"}):
            result = self.execute(self.preview(), host)
        self.assertEqual(result["status"], "unknown")
        self.assertIsNone(result["writes_performed"])
        self.assertEqual(result["error_type"], "TimeoutError")
        self.assertEqual(result["result_refs"], ["docs/validation/task.md"])
        host.restore_once.assert_called_once()

    def test_query_routes_existing_readers_and_preserves_delivery_refs(self):
        identity = {"workstream_id": "task-one", "v2": {"events": [
            {"event_type": "delivery-referenced", "payload": {"reference": "docs/validation/one.md"}}]}}
        record = {"workstream_id": "task-one", "snapshot": {"validation_refs": ["docs/validation/two.md"]}}
        with mock.patch.object(core.history, "inspect_workstream_catalog", return_value={
                "status": "ready", "items": [identity]}) as catalog, \
             mock.patch.object(core.history, "inspect_preservations", return_value={"records": [record]}) as preserved:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = cli.main(["query", "--target", str(self.root), "--workstream-id", "task-one", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(output.getvalue())["data"]
        self.assertEqual(data["result_refs"], ["docs/validation/one.md", "docs/validation/two.md"])
        self.assertFalse(data["execution_capability"])
        catalog.assert_called_once()
        preserved.assert_called_once()

    def test_preview_rejects_scope_patterns_before_any_git_read(self):
        base = {"workstream_id": "task-one", "preservation_ref": "b" * 64,
            "operation_id": "resume-one", "target": self.root / "restore",
            "authority_sha": "a" * 40, "governing_docs": ["docs/plan.md"],
            "expected_writes": ["code.py"], "adapter_manifest": self.root / "adapter.json",
            "platform_session_id": "same-session"}
        for bad in (["../code.py"], ["*.py"], ["code\n.py"], "code.py", []):
            with self.subTest(expected_writes=bad), self.assertRaises(ValueError):
                core.plan_resumption(self.root, **{**base, "expected_writes": bad})

    def test_cli_execute_reports_unsupported_and_rejects_duplicate_or_oversized_input(self):
        plan = self.preview()
        path = self.root / "preview.json"
        path.write_text(json.dumps(plan), encoding="utf-8")
        output = io.StringIO()
        args = ["execute", "--preview", str(path), "--confirm-preview-sha256", plan["preview_sha256"], "--json"]
        with contextlib.redirect_stdout(output):
            code = cli.main(args)
        self.assertEqual(code, 3)
        self.assertEqual(json.loads(output.getvalue())["data"]["status"], "unsupported")
        for content in ('{"a":1,"a":2}', ' ' * 65537, '[]'):
            path.write_text(content, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(args), 2)


if __name__ == "__main__":
    unittest.main()
