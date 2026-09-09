"""Coordination CLI wiring checks; no host actions or subprocesses."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for name in ("core", "cli"):
    sys.path.insert(0, str(ROOT / f"packages/project-orrery-{name}/src"))
from project_orrery_core import execution_planning, coordination_transport
from project_orrery_cli import coordination
from tests.test_execution_planning import source


class ExecutionTransportTests(unittest.TestCase):
    def setUp(self):
        guard = patch("subprocess.Popen", side_effect=AssertionError("unexpected process"))
        guard.start()
        self.addCleanup(guard.stop)

    def invoke(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = coordination.main([*args, "--json"])
        return code, json.loads(output.getvalue())

    def test_planning_cli_routes_through_shared_collector(self):
        with patch.object(execution_planning.planning_context, "collect_project_planning_context",
                          return_value=source()) as reader:
            code, payload = self.invoke("planning", "--target", str(ROOT), "--workstream-id", "task-one")
        self.assertEqual(code, 0)
        self.assertFalse(payload["data"]["execution_capability"])
        reader.assert_called_once_with(ROOT)

    def test_preflight_wrapper_and_cli_keep_refusal_nonzero(self):
        refused = {"status": "needs-review", "reason_codes": ["native-source-unavailable"],
                   "dispatch_performed": False}
        with patch.object(execution_planning, "preflight_execution", return_value=refused) as native:
            code, payload = self.invoke("execution-preflight", "--target", str(ROOT),
                "--workstream-id", "task-one", "--source-fingerprint", "a" * 64,
                "--expected-head", "b" * 40, "--expected-scope-revision", "2")
        self.assertNotEqual(code, 0)
        self.assertFalse(payload["data"]["dispatch_performed"])
        self.assertEqual(native.call_args.kwargs["expected_scope_revision"], 2)

    def test_duplicate_reconcile_input_rejected_before_context_resume(self):
        from project_orrery_core import local_operation_adapter
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            path.write_text('{"requests": [], "requests": []}', encoding="utf-8")
            with patch.object(local_operation_adapter, "resume_local_context") as resume:
                code, payload = self.invoke("reconcile", "--context-ref", "unused",
                                            "--request", str(path), "--apply")
            self.assertNotEqual(code, 0)
            resume.assert_not_called()

    def test_sync_cli_preview_apply_and_refusal_are_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            request = {"expected_session_version": "a" * 64, "expected_scope_revision": 1,
                       "expected_identity": {"head": "b" * 40}, "reason": "explicit fixture"}
            path.write_text(json.dumps(request), encoding="utf-8")
            with patch.object(coordination, "sync_local_execution", return_value={"status": "preview"}) as sync:
                code, _ = self.invoke("sync", "--request", str(path))
                self.assertEqual(code, 0)
                self.assertFalse(sync.call_args.kwargs["apply"])
            with patch.object(coordination, "sync_local_execution", return_value={"status": "partial"}) as sync:
                code, _ = self.invoke("sync", "--request", str(path), "--apply")
                self.assertNotEqual(code, 0)
                self.assertTrue(sync.call_args.kwargs["apply"])
            path.write_text(json.dumps({**request, "owner": True}), encoding="utf-8")
            with patch.object(coordination, "sync_local_execution") as sync:
                code, _ = self.invoke("sync", "--request", str(path), "--apply")
                self.assertNotEqual(code, 0)
                sync.assert_not_called()


if __name__ == "__main__":
    unittest.main()
