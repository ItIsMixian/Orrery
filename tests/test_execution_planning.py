"""Focused planning projection and real isolated operation-replay checks."""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for name in ("core", "cli"):
    sys.path.insert(0, str(ROOT / f"packages/project-orrery-{name}/src"))
from project_orrery_core import execution_planning as ep
from project_orrery_core import task_operations as operations
from project_orrery_core import worktree_participation
from project_orrery_core import workstream_relation_capture
from tests.test_task_operations import FixtureRun


class LocalExecutionSyncTests(unittest.TestCase):
    def setUp(self):
        from tests.test_metadata_sync_concurrency import MetadataSyncConcurrencyTests
        self.fixture = f = MetadataSyncConcurrencyTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        c = ep.collaboration
        old = f.read()
        c._write_private_session(f.root, {**old, "platform_session": {"adapter": "fixture", "session_id": "binding-one"}},
                                 expected_session=old)
        f.declare()
        initial_status = f.status
        def status():
            result = initial_status()
            result["session"]["state"] = "current" if all(
                result["session"]["record"][k] == f.identity[k] for k in c._SESSION_IDENTITY_FIELDS) else "stale"
            return result
        f.status = status
        f.mock(c, "evaluate_scope_expansion", return_value={"level": "l0", "allowed": True, "reason": "fixture-unchanged-scope"})
        f.mock(workstream_relation_capture, "relation_gate_eligibility", return_value={"eligible": True})
        self.old = f.read()
        f.identity["head"] = "f" * 40
        self.arguments = dict(expected_session_version=c.workstream_session_version(self.old),
            expected_scope_revision=self.old["scope_revision"], expected_identity=copy.deepcopy(f.identity), reason="local fixture commit")

    def sync(self, **kwargs):
        return ep.sync_local_execution(self.fixture.root, **self.arguments, **kwargs)

    def test_preview_no_writes_and_apply_preserves_history_then_noop(self):
        f = self.fixture
        before = {str(p): p.read_bytes() for p in f.root.rglob("*") if p.is_file()}
        preview = self.sync()
        self.assertEqual(preview["status"], "preview")
        self.assertEqual(before, {str(p): p.read_bytes() for p in f.root.rglob("*") if p.is_file()})
        applied = self.sync(apply=True)
        self.assertEqual(applied["status"], "synchronized", applied)
        self.assertEqual(applied["steps_completed"], ["scope", "participation", "fresh"])
        for key in ("expected_writes", "platform_session", "lifecycle_phase", "finding_history", "validation_surfaces"):
            self.assertEqual(f.read()[key], self.old[key])
        repeated = ep.sync_local_execution(f.root, **{**self.arguments,
            "expected_session_version": ep.collaboration.workstream_session_version(f.read()),
            "expected_scope_revision": f.read()["scope_revision"]}, apply=True)
        self.assertEqual(repeated["status"], "synchronized", repeated)
        self.assertFalse(repeated["writes_performed"])

    def test_scope_success_participation_failure_resumes_only_remaining_step(self):
        with patch.object(worktree_participation, "transition_worktree_participation", side_effect=OSError("fixture failure")):
            failed = self.sync(apply=True)
        self.assertEqual(failed["status"], "indeterminate", failed)
        self.assertIsNone(failed["writes_performed"])
        self.assertEqual(failed["steps_completed"], ["scope"])
        with patch.object(ep.collaboration, "refresh_workstream_scope", side_effect=AssertionError("Scope replay")):
            resumed = self.sync(apply=True, resume=failed["resume"])
            replayed = self.sync(apply=True, resume=failed["resume"])
        self.assertEqual(resumed["status"], "synchronized", resumed)
        self.assertEqual(replayed["status"], "synchronized", replayed)
        self.assertFalse(replayed["writes_performed"])
        self.assertEqual(replayed["final_participation_revision"], resumed["final_participation_revision"])

    def test_unknown_and_l2_do_not_write_or_confirm(self):
        c, f = ep.collaboration, self.fixture
        before = f.path.read_bytes()
        with patch.object(c, "evaluate_scope_expansion", return_value={"level": "l2", "allowed": False}), \
             patch.object(c, "refresh_workstream_scope", side_effect=AssertionError("unauthorized refresh")):
            self.assertEqual(self.sync(apply=True)["status"], "needs-review")
        overlap = f.overlap()
        overlap["findings"] = [{"kind": "unknown", "severity": "l2"}]
        with patch.object(c, "inspect_worktree_overlap", return_value=overlap):
            self.assertEqual(self.sync(apply=True)["status"], "needs-review")
        self.assertEqual(f.path.read_bytes(), before)

    def test_owner_identity_and_changed_resume_refuse(self):
        f = self.fixture
        with patch.dict(f.identity, member_id="foreign"):
            self.assertEqual(self.sync(apply=True)["status"], "refused")
        changed = {**self.arguments, "expected_identity": {}}
        self.assertEqual(ep.sync_local_execution(f.root, **changed, apply=True)["status"], "refused")
        self.assertEqual(self.sync(apply=True, resume={"owner": True})["status"], "refused")
        with patch.object(worktree_participation, "transition_worktree_participation", side_effect=OSError("fixture failure")):
            failed = self.sync(apply=True)
        old = f.read()
        ep.collaboration._write_private_session(f.root, {**old, "platform_session": {
            "adapter": "fixture", "session_id": "changed"}}, expected_session=old)
        self.assertEqual(self.sync(apply=True, resume=failed["resume"])["status"], "refused")

    def test_final_dependency_gate_cannot_claim_product_allow(self):
        with patch.object(workstream_relation_capture, "relation_gate_eligibility", return_value={"eligible": False}):
            result = self.sync(apply=True)
        self.assertEqual(result["status"], "needs-review")
        self.assertFalse(result["local_work_allowed"])
        self.assertTrue(result["writes_performed"])

    def test_lost_participation_receipt_rechecks_without_duplicate_or_scope_replay(self):
        append = worktree_participation.transition_worktree_participation
        def lost(*args, **kwargs):
            append(*args, **kwargs)
            raise OSError("receipt lost after durable event")
        with patch.object(worktree_participation, "transition_worktree_participation", side_effect=lost):
            failed = self.sync(apply=True)
        self.assertEqual(failed["status"], "indeterminate")
        with patch.object(ep.collaboration, "refresh_workstream_scope", side_effect=AssertionError("Scope replay")), \
             patch.object(worktree_participation, "transition_worktree_participation", side_effect=AssertionError("duplicate event")):
            result = self.sync(apply=True, resume=failed["resume"])
        self.assertEqual(result["status"], "synchronized", result)
        self.assertFalse(result["writes_performed"])
        self.assertEqual(result["final_participation_revision"], 2)

    def test_scope_helper_publishes_then_raises_reports_unknown_not_unwritten(self):
        c, f = ep.collaboration, self.fixture
        writer = c._write_private_session
        def lost(*args, **kwargs):
            writer(*args, **kwargs)
            raise ValueError("scope receipt lost after atomic publication")
        with patch.object(c, "_write_private_session", side_effect=lost) as write:
            result = self.sync(apply=True)
        write.assert_called_once()
        self.assertNotEqual(c.workstream_session_version(f.read()), self.arguments["expected_session_version"])
        self.assertEqual(result["status"], "indeterminate")
        self.assertIsNone(result["writes_performed"])
        self.assertFalse(result["local_work_allowed"])
        self.assertFalse(result["automatic_retry_allowed"])
        self.assertEqual(result["steps_completed"], [])
        self.assertIsNone(result["resume"])
        self.assertEqual(result["pending_write"]["step"], "scope")
        self.assertEqual(result["pending_write"]["expected_session_version"], self.arguments["expected_session_version"])
        self.assertEqual(result["pending_write"]["session_path"], str(f.path))
        self.assertEqual(result["original_conditions"], {**self.arguments, "expected_identity": {
            key: self.arguments["expected_identity"][key] for key in c._SESSION_IDENTITY_FIELDS}})

    def test_resumed_participation_publishes_then_raises_reports_unknown(self):
        with patch.object(worktree_participation, "transition_worktree_participation", side_effect=OSError("before append")):
            first = self.sync(apply=True)
        append = worktree_participation.transition_worktree_participation
        def lost(*args, **kwargs):
            append(*args, **kwargs)
            raise OSError("resumed receipt lost after durable append")
        with patch.object(ep.collaboration, "refresh_workstream_scope", side_effect=AssertionError("Scope replay")), \
             patch.object(worktree_participation, "transition_worktree_participation", side_effect=lost):
            result = self.sync(apply=True, resume=first["resume"])
        self.assertEqual(result["status"], "indeterminate")
        self.assertIsNone(result["writes_performed"])
        self.assertFalse(result["local_work_allowed"])
        self.assertEqual(result["pending_write"]["step"], "participation")
        self.assertEqual(result["pending_write"]["expected_participation_revision"], 1)
        self.assertEqual(result["resume"], first["resume"])
        self.assertEqual(result["original_conditions"], {**self.arguments, "expected_identity": {
            key: self.arguments["expected_identity"][key] for key in ep.collaboration._SESSION_IDENTITY_FIELDS}})
        with patch.object(ep.collaboration, "refresh_workstream_scope", side_effect=AssertionError("Scope replay")), \
             patch.object(worktree_participation, "transition_worktree_participation", side_effect=AssertionError("duplicate")):
            checked = self.sync(apply=True, resume=result["resume"])
        self.assertEqual(checked["status"], "synchronized", checked)
        self.assertEqual(checked["final_participation_revision"], 2)
        self.assertFalse(checked["writes_performed"])


class NativeExecutionPreflightTests(unittest.TestCase):
    def test_explicit_sync_after_local_commit_preserves_native_history(self):
        c, p = ep.collaboration, worktree_participation
        with tempfile.TemporaryDirectory(prefix="orrery-native-sync-") as temporary:
            root, target = Path(temporary) / "project", Path(temporary) / "worker"
            root.mkdir()
            environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
            environment.update(GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
                GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid",
                GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            native_popen, calls = subprocess.Popen, []
            def counted(*args, **kwargs):
                if len(calls) >= 500:
                    raise AssertionError("explicit sync 500 total subprocess budget exceeded")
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
                (root / "tests/task.py").write_text("# fixture\n", encoding="utf-8")
                (root / "docs/plan.md").write_text("# Fixture scope\n", encoding="utf-8")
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
                self.assertTrue(c.refresh_workstream_scope(target)["local_work_allowed"])
                old = c.attach_platform_session(target, adapter_manifest=ROOT / "adapters/codex/adapter-manifest.json",
                                                platform_session_id="fixture-binding")["session"]
                (target / "tests/task.py").write_text("# authorized fixture commit\n", encoding="utf-8")
                git(target, "add", "tests/task.py")
                git(target, "-c", "core.hooksPath=", "commit", "-qm", "fixture change")
                changed = c.inspect_worktree_status(target)
                result = ep.sync_local_execution(target, expected_session_version=c.workstream_session_version(old),
                    expected_scope_revision=old["scope_revision"], expected_identity=changed["identity"],
                    reason="explicit maintenance after fixture commit", apply=True)
                self.assertEqual(result["status"], "synchronized", result)
                self.assertTrue(result["local_work_allowed"])
                self.assertEqual(result["steps_completed"], ["scope", "participation", "fresh"])
                final = c.inspect_worktree_status(target)
                for key in ("expected_writes", "platform_session", "lifecycle_phase", "validation_surfaces", "finding_history"):
                    self.assertEqual(final["session"]["record"].get(key), old.get(key))
                self.assertEqual(final["session"]["state"], "current")
                print("explicit sync total subprocesses:", len(calls), flush=True)

    def test_actual_allowed_binding_is_refused_after_a_peer_claims_the_same_path(self):
        from project_orrery_core import workstream_history as history
        with tempfile.TemporaryDirectory(prefix="orrery-native-preflight-") as temporary:
            base = Path(temporary)
            root, target, peer = base / "project", base / "target", base / "peer"
            root.mkdir()
            environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
            environment.update(GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
                GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid",
                GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            isolated = patch.dict(os.environ, environment, clear=True)
            isolated.start()
            self.addCleanup(isolated.stop)
            native_popen, calls = subprocess.Popen, []
            def counted(*args, **kwargs):
                calls.append(args[0])
                if len(calls) > 500:
                    raise AssertionError("native preflight process budget exceeded")
                return native_popen(*args, **kwargs)
            processes = patch("subprocess.Popen", side_effect=counted)
            processes.start()
            self.addCleanup(processes.stop)
            def git(*args):
                return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True,
                    text=True, timeout=15, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()
            git("-c", "init.templateDir=", "init", "-q", "-b", "main")
            (root / "docs/state").mkdir(parents=True)
            (root / "tests").mkdir()
            (root / "tests/task.py").write_text("# fixture\n", encoding="utf-8")
            (root / ".project-orrery.json").write_text('{"name":"fixture","manifest_format":1}', encoding="utf-8")
            (root / "docs/state/test-coverage.md").write_text("# Fixture state\n", encoding="utf-8")
            (root / "AGENTS.md").write_text("# Fixture\n\n## test coverage\n\n**ID**: `test-coverage`\n\n"
                "**Truth**: `tests/`.\n\n**Dig**: [State](docs/state/test-coverage.md).\n", encoding="utf-8")
            plan = {"schema_version": 1, "plan_id": "one", "revision": 1, "packages": [{"package_id": "A",
                "label": "原任务", "line": "实施", "scope_ref": "docs/plan.md", "depends_on": [], "task_ids": ["task-one"]}]}
            (root / "docs/plan.md").write_text("<!-- orrery:plan-packages:v1 -->\n```json\n" +
                json.dumps(plan, ensure_ascii=False) + "\n```\n", encoding="utf-8")
            git("add", ".")
            git("-c", "core.hooksPath=", "commit", "-q", "-m", "native preflight fixture")
            head = git("rev-parse", "HEAD")
            history.append_workstream_identity_event(root, workstream_id="task-one", expected_revision=0,
                expected_previous_event_sha256=None, idempotency_key="register", occurred_at="2026-09-09T00:00:00Z",
                event_type="registration", source_class="tool-derived", evidence_refs=["docs/plan.md"],
                payload={"label": "原任务", "authority_ref": "authority:" + head, "primary_subsystem_id": "test-coverage",
                         "organization_refs": [], "organization_absence_reason": "classification-pending"})
            # E tests admission, not the create orchestration already exercised
            # by D. Bootstrap only new temporary directories, then use every
            # original session/participation/Scope check without stubbing it.
            git("worktree", "add", "-b", "codex/target", str(target), "main")
            ep.collaboration.write_workstream_session(target, workstream_id="task-one",
                primary_subsystem_id="test-coverage", expected_writes=["tests/task.py"], governing_docs=["docs/plan.md"])
            worktree_participation.declare_worktree_participation(target, participant_kind="workstream",
                workstream_id="task-one", workstream_role="primary")
            fresh = ep.collaboration.refresh_workstream_scope(target)
            self.assertTrue(fresh["local_work_allowed"], fresh)
            self.assertEqual(fresh["findings"], [])
            manifest = base / "adapter.json"
            definition = json.loads((ROOT / "adapters/codex/adapter-manifest.json").read_text(encoding="utf-8"))
            definition["workstream_capabilities"]["adapter_id"] = "controlled-fixture"
            manifest.write_text(json.dumps(definition), encoding="utf-8")
            ep.collaboration.attach_platform_session(target, adapter_manifest=manifest, platform_session_id="same-session")
            ep.collaboration.transition_workstream_session(target, evidence_freshness="current",
                                                          reason="fixture baseline and native scope verified")
            worktree_participation.transition_worktree_participation(target, expected_revision=1)
            with patch.dict(os.environ, {"ORRERY_PLANNING_INPUTS": "docs/plan.md", "ORRERY_PLANNING_AUTHORITY_SHA": head}):
                planner = ep.ExecutionPlanner()
                planning = planner.collect(target, workstream_ids=["task-one"])
                arguments = dict(workstream_id="task-one", previous_source_fingerprint=planning["source_fingerprint"],
                    expected_head=head, expected_scope_revision=fresh["session"]["scope_revision"], planner=planner)
                first = ep.preflight_execution(target, **arguments)
                print("native initial preflight:", first["status"], "processes:", len(calls), flush=True)
                self.assertEqual(first["status"], "checked-within-scope", first)
                session_file = ep.collaboration.worktree_session_path(target)
                before = session_file.read_bytes()
                git("worktree", "add", "-b", "codex/peer", str(peer), "main")
                ep.collaboration.write_workstream_session(peer, workstream_id="peer-task",
                    primary_subsystem_id="test-coverage", expected_writes=["tests/task.py"])
                worktree_participation.declare_worktree_participation(peer, participant_kind="workstream",
                    workstream_id="peer-task", workstream_role="primary")
                blocked = ep.preflight_execution(target, **arguments)
                print("native conflicting preflight:", blocked["status"], "processes:", len(calls), flush=True)
                self.assertEqual(blocked["status"], "needs-review", blocked)
                self.assertFalse(blocked["native_gate"]["allowed"], blocked)
                self.assertIn("native-overlap-not-cleared", blocked["reason_codes"])
                self.assertFalse(blocked["native_checks_complete"])
                self.assertFalse(blocked["dispatch_performed"])
                self.assertEqual(before, session_file.read_bytes())


def source():
    return {"planning": {"status": "ready", "authority_sha": "a" * 40, "sources": [],
        "plans": [{"plan_id": "one", "packages": [{"package_id": "A", "task_ids": ["task-one"], "depends_on": []}]}]},
        "actual_tasks": [{"workstream_id": "task-one", "record_present": True,
            "graph_observation": {"lifecycle_phase": "implementing", "evidence_freshness": "current"},
            "candidate_bindings": [{"session_id": "old-session", "binding_state": "released"}]}],
        "blocking_dependencies": [], "source_statuses": {"graph": "ready"}, "diagnostics": []}


class ExecutionPlanningTests(unittest.TestCase):
    def setUp(self):
        self.no_process = patch("subprocess.Popen", side_effect=AssertionError("unexpected subprocess"))
        self.no_process.start()
        self.addCleanup(self.no_process.stop)

    def fixture_run(self):
        # The existing isolated fixture initializes Git and resolves its private
        # store during preparation. Operations below must not spawn processes.
        self.no_process.stop()
        try:
            run = FixtureRun()
            self.addCleanup(run.host.close)
            return run
        finally:
            self.no_process.start()

    def test_reuse_and_unchanged_projection_do_not_create_identity(self):
        planner = ep.ExecutionPlanner()
        with patch.object(ep.planning_context, "collect_project_planning_context", return_value=source()) as reader:
            first = planner.collect(ROOT, workstream_ids=["task-one"])
            first["arrangements"][0]["arrangement"] = "tampered"
            second = planner.collect(ROOT, workstream_ids=["task-one"])
        self.assertTrue(second["projection_reused"])
        self.assertEqual(second["arrangements"][0]["arrangement"], "reuse")
        self.assertFalse(second["execution_capability"])
        self.assertEqual(reader.call_count, 2)  # Reuse is not stale-source permission.

    def test_explicit_dependency_expands_endpoint_and_waits(self):
        facts = source()
        packages = facts["planning"]["plans"][0]["packages"]
        packages[0]["depends_on"] = [{"package_id": "B", "condition": "interface-ready"}]
        packages.append({"package_id": "B", "task_ids": ["upstream"], "depends_on": []})
        facts["actual_tasks"].append({"workstream_id": "upstream", "record_present": True})
        with patch.object(ep.planning_context, "collect_project_planning_context", return_value=facts):
            result = ep.collect_execution_planning(ROOT, workstream_ids=["task-one"])
        self.assertEqual(result["arrangements"][0]["arrangement"], "wait-for-input")
        self.assertIn("upstream", result["related_workstream_ids"])
        self.assertEqual(result["coverage"]["consumer_completeness"], "unknown")

    def two_plan_source(self):
        facts = source()
        facts["planning"]["plans"][0]["packages"].append(
            {"package_id": "X", "task_ids": ["upstream-one"], "depends_on": []})
        facts["planning"]["plans"].append({"plan_id": "two", "packages": [
            {"package_id": "A", "task_ids": ["task-two"],
             "depends_on": [{"package_id": "X", "condition": "interface-ready"}]},
            {"package_id": "X", "task_ids": ["upstream-two"], "depends_on": []}]})
        facts["actual_tasks"].extend({"workstream_id": identifier, "record_present": True}
                                    for identifier in ("task-two", "upstream-one", "upstream-two"))
        return facts

    def test_same_package_ids_in_unrelated_plans_do_not_expand_selection(self):
        facts = self.two_plan_source()
        with patch.object(ep.planning_context, "collect_project_planning_context", return_value=facts):
            result = ep.collect_execution_planning(ROOT, workstream_ids=["task-one"])
        self.assertEqual(result["related_workstream_ids"], ["task-one"])
        row = result["arrangements"][0]
        self.assertEqual(row["arrangement"], "reuse")
        self.assertEqual(row["package_refs"], [{"plan_id": "one", "package_id": "A"}])
        self.assertEqual(row["plan_prerequisites"], [])

    def test_dependency_expansion_uses_its_own_plan_package(self):
        facts = self.two_plan_source()
        facts["planning"]["plans"][0]["packages"][0]["depends_on"] = [
            {"package_id": "X", "condition": "interface-ready"}]
        with patch.object(ep.planning_context, "collect_project_planning_context", return_value=facts):
            result = ep.collect_execution_planning(ROOT, workstream_ids=["task-one"])
        self.assertEqual(result["related_workstream_ids"], ["task-one", "upstream-one"])
        row = result["arrangements"][0]
        self.assertEqual(row["arrangement"], "wait-for-input")
        self.assertEqual(row["package_refs"], [{"plan_id": "one", "package_id": "A"}])
        self.assertEqual(row["plan_prerequisites"], [
            {"plan_id": "one", "package_id": "X", "condition": "interface-ready"}])

    def test_multiple_plans_selected_keep_each_dependency_and_package_reference(self):
        facts = self.two_plan_source()
        facts["planning"]["plans"][0]["packages"][0]["depends_on"] = [
            {"package_id": "X", "condition": "interface-ready"}]
        with patch.object(ep.planning_context, "collect_project_planning_context", return_value=facts):
            result = ep.collect_execution_planning(ROOT, workstream_ids=["task-two", "task-one"])
        self.assertEqual(result["related_workstream_ids"], ["task-one", "task-two", "upstream-one", "upstream-two"])
        self.assertEqual(len(result["arrangements"]), 2)
        for row, plan_id in zip(result["arrangements"], ("one", "two")):
            self.assertEqual(row["workstream_id"], "task-" + plan_id)
            self.assertEqual(row["arrangement"], "wait-for-input")
            self.assertEqual(row["package_refs"], [{"plan_id": plan_id, "package_id": "A"}])
            self.assertEqual(row["plan_prerequisites"], [
                {"plan_id": plan_id, "package_id": "X", "condition": "interface-ready"}])

    def test_proposed_dependency_and_unknown_shared_source_stay_conditional(self):
        facts = source()
        facts["blocking_dependencies"] = [{"relation_id": "proposed", "source_workstream_id": "task-one",
            "target_workstream_id": "upstream", "evidence_status": "unknown"}]
        with patch.object(ep.planning_context, "collect_project_planning_context", return_value=facts):
            result = ep.collect_execution_planning(ROOT, workstream_ids=["task-one"])
        row = result["arrangements"][0]
        self.assertEqual(row["arrangement"], "conditional")
        self.assertIn("native-dependency-confirmation-required", row["reason_codes"])
        self.assertIn("related-task-source-incomplete", row["reason_codes"])

    def test_missing_inputs_only_allow_conditional_arrangement(self):
        for change in ("identity", "planning", "shared"):
            facts = source()
            if change == "identity":
                facts["actual_tasks"] = []
            elif change == "planning":
                facts["planning"]["status"] = "unavailable"
            else:
                facts["diagnostics"] = ["catalog-source-unavailable"]
            with self.subTest(change=change), patch.object(ep.planning_context, "collect_project_planning_context", return_value=facts):
                result = ep.collect_execution_planning(ROOT, workstream_ids=["task-one"])
            self.assertEqual(result["arrangements"][0]["arrangement"], "conditional")

    def test_unrelated_task_change_reuses_but_relevant_change_invalidates(self):
        facts = source()
        planner = ep.ExecutionPlanner()
        with patch.object(ep.planning_context, "collect_project_planning_context", side_effect=lambda _: facts):
            planner.collect(ROOT, workstream_ids=["task-one"])
            facts["actual_tasks"].append({"workstream_id": "other", "record_present": True})
            self.assertTrue(planner.collect(ROOT, workstream_ids=["task-one"])["projection_reused"])
            facts["actual_tasks"][0]["candidate_bindings"].append({"session_id": "new-session", "binding_state": "active"})
            result = planner.collect(ROOT, workstream_ids=["task-one"])
            self.assertFalse(result["projection_reused"])
            self.assertEqual(result["selected_workstream_ids"], ["task-one"])

    def test_native_conflict_before_dispatch_is_not_hidden_by_cached_planning(self):
        facts = source()
        session = {"workstream_id": "task-one", "scope_revision": 2, "lifecycle_phase": "implementing",
                   "expected_writes": ["file.py"], "platform_session": {"session_id": "same-session"}}
        status = {"identity": {"is_primary": False, "head": "b" * 40},
                  "session": {"state": "current", "record": session}}
        with patch.object(ep.planning_context, "collect_project_planning_context", return_value=facts), \
             patch.object(ep.collaboration, "inspect_worktree_status", return_value=status), \
             patch.object(ep.collaboration, "_session_scope_gate", return_value={"allowed": True}), \
             patch.object(ep.collaboration, "inspect_worktree_overlap", return_value={"current_scope": {},
                 "findings": [{"kind": "direct", "severity": "l3"}]}), \
             patch.object(ep.collaboration, "evaluate_scope_expansion", return_value={"allowed": False, "reason": "direct-conflict"}), \
             patch.object(worktree_participation, "inspect_participation_identity", return_value={"status": "current",
                 "event": {"claim_state": "active", "participation_state": "active"}}), \
             patch.object(workstream_relation_capture, "relation_gate_eligibility", return_value={"eligible": True}):
            planner = ep.ExecutionPlanner()
            plan = planner.collect(ROOT, workstream_ids=["task-one"])
            result = ep.preflight_execution(ROOT, workstream_id="task-one", expected_head="b" * 40,
                expected_scope_revision=2, previous_source_fingerprint=plan["source_fingerprint"], planner=planner)
        self.assertTrue(result["current"]["projection_reused"])
        self.assertEqual(result["status"], "needs-review")
        self.assertIn("native-overlap-not-cleared", result["reason_codes"])
        self.assertFalse(result["dispatch_performed"])

    def test_real_pending_replay_uses_original_writer_and_cursor(self):
        run = self.fixture_run()
        original = operations._finish
        with patch.object(operations, "_finish", side_effect=OSError("isolated receipt interruption")):
            with self.assertRaises(OSError):
                run.bind()
        pending = operations.query_operations(run.context)
        self.assertEqual(pending["cursor"]["revision"], 0)
        event = pending["events"][0]
        request = {key: copy.deepcopy(event[key]) for key in
                   ("workstream_id", "kind", "payload", "idempotency_key", "binding_ref")}
        request["expected_revision"] = 0
        preview = ep.reconcile_execution_records(run.context, requests=[request])
        self.assertEqual(preview["planned_replay_count"], 1)
        self.assertFalse(preview["writes_performed"])
        for requests in ([request, request], [{**request, "expected_revision": False}],
                         [{**request, "idempotency_key": []}], None):
            with self.assertRaises(ValueError):
                ep.reconcile_execution_records(run.context, requests=requests, apply=True)
        self.assertEqual(operations.query_operations(run.context)["cursor"]["revision"], 0)
        with patch.object(operations, "_finish", wraps=original) as writer:
            result = ep.reconcile_execution_records(run.context, requests=[request], apply=True)
        self.assertEqual(result["status"], "caught-up")
        self.assertEqual(result["cursor"]["revision"], 1)
        self.assertEqual(writer.call_count, 1)
        self.assertEqual(ep.reconcile_execution_records(run.context, cursor=result["cursor"])["status"], "caught-up")
        self.assertEqual(operations.query_operations(run.context)["packages"][0]["workstream_id"], "task-one")

    def test_pending_replay_does_not_infer_authority_after_grant_removal(self):
        run = self.fixture_run()
        with patch.object(operations, "_finish", side_effect=OSError("isolated interruption")):
            with self.assertRaises(OSError):
                run.bind()
        event = operations.query_operations(run.context)["events"][0]
        request = {key: event[key] for key in ("workstream_id", "kind", "payload", "idempotency_key", "binding_ref")}
        request["expected_revision"] = 0
        run.host.catalog["packages"].pop(0)
        from project_orrery_core.operation_context import prepare_operation_context
        self.no_process.stop()
        try:
            context = prepare_operation_context(fixture=run.host, actor_ref="agent-one")["context"]
        finally:
            self.no_process.start()
        with self.assertRaises(ValueError):
            ep.reconcile_execution_records(context, requests=[request], apply=True)

    def test_limits_and_unknown_operations_fail_without_writes(self):
        for ids in ([], "task", ["../task"], ["same", "same"], [str(i) for i in range(33)]):
            with self.assertRaises(ValueError):
                ep.collect_execution_planning(ROOT, workstream_ids=ids)
        run = self.fixture_run()
        with self.assertRaises(ValueError):
            ep.reconcile_execution_records(run.context, requests=[{"kind": "bind"}], apply=True)


if __name__ == "__main__":
    unittest.main()
