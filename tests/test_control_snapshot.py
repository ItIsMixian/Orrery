"""Real temporary Git/identity sources through the planning snapshot wrapper."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/project-orrery-core/src"))
from project_orrery_core import control_snapshot, execution_planning, workstream_history


class PlanningSnapshotSourceTests(unittest.TestCase):
    def test_committed_plan_and_real_identity_sources_are_read_without_writes(self):
        with tempfile.TemporaryDirectory(prefix="orrery-planning-source-") as temporary:
            root = Path(temporary)
            environment = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
            environment.update(GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
                               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid")

            def git(*args):
                return subprocess.run(["git", "-C", str(root), *args], env=environment,
                    check=True, capture_output=True, text=True, timeout=15,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()

            git("-c", "init.templateDir=", "init", "-q", "-b", "main")
            (root / "docs").mkdir()
            (root / ".project-orrery.json").write_text('{"name":"fixture","manifest_format":1}', encoding="utf-8")
            document = {"schema_version": 1, "plan_id": "one", "revision": 1, "packages": [{
                "package_id": "A", "label": "已有工作", "line": "实施",
                "scope_ref": "docs/plan.md", "depends_on": [], "task_ids": ["task-one"]}]}
            (root / "docs/plan.md").write_text("<!-- orrery:plan-packages:v1 -->\n```json\n" +
                json.dumps(document, ensure_ascii=False) + "\n```\n", encoding="utf-8")
            git("add", ".")
            git("-c", "core.hooksPath=", "commit", "-q", "-m", "isolated planning input")
            head = git("rev-parse", "HEAD")
            workstream_history.append_workstream_identity_event(root, workstream_id="task-one",
                expected_revision=0, expected_previous_event_sha256=None, idempotency_key="register",
                occurred_at="2026-09-09T00:00:00Z", event_type="registration", source_class="agent-reported",
                evidence_refs=["docs/plan.md"], payload={"label": "已有工作", "authority_ref": "authority:" + head,
                    "primary_subsystem_id": "project-structure", "organization_refs": [],
                    "organization_absence_reason": "classification-pending"})
            before = {str(p.relative_to(root / ".git")): p.read_bytes()
                      for p in (root / ".git/orrery").rglob("*") if p.is_file()}
            # Keep every original source reader. Instrument only process count;
            # a bounded regression cannot turn into an unbounded Git workload.
            native_popen = subprocess.Popen
            calls = []

            def counted(*args, **kwargs):
                calls.append(args[0])
                if len(calls) > 160:
                    raise AssertionError("planning source process budget exceeded")
                return native_popen(*args, **kwargs)

            with patch.dict(os.environ, {"ORRERY_PLANNING_INPUTS": "docs/plan.md",
                                         "ORRERY_PLANNING_AUTHORITY_SHA": head}), \
                 patch("subprocess.Popen", side_effect=counted):
                result = control_snapshot.collect_planning_snapshot(root, workstream_ids=["task-one"])
                planner = execution_planning.ExecutionPlanner()
                first = planner.collect(root, workstream_ids=["task-one"])
                second = planner.collect(root, workstream_ids=["task-one"])
            self.assertEqual(result["selected_workstream_ids"], ["task-one"])
            self.assertEqual(result["authority_sha"], head)
            self.assertEqual(result["arrangements"][0]["arrangement"], "conditional", result)
            self.assertIn("task-observation-stale", result["arrangements"][0]["reason_codes"])
            self.assertTrue(second["projection_reused"])
            self.assertEqual(first["source_fingerprint"], second["source_fingerprint"])
            self.assertFalse(result["execution_capability"])
            self.assertEqual(before, {str(p.relative_to(root / ".git")): p.read_bytes()
                for p in (root / ".git/orrery").rglob("*") if p.is_file()})
            print("planning source subprocesses:", len(calls))


if __name__ == "__main__":
    unittest.main()
