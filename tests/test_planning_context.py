"""Bounded reader-only cases; no real project events or UI suite."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages/project-orrery-core/src"))
from project_orrery_core import planning_context as reader


def plan(plan_id="one", package_id="A", task_ids=None):
    return {"schema_version": 1, "plan_id": plan_id, "revision": 1, "packages": [{
        "package_id": package_id, "label": "已确定工作", "line": "已有计划",
        "scope_ref": "docs/plan.md", "depends_on": [], "task_ids": task_ids or []}]}


class PlanningContextReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def read(self, documents):
        blobs = {str(i + 1) * 40: raw for i, raw in enumerate(documents.values())}
        paths = dict(zip(documents, blobs))

        def git(root, *args):
            if args == ("cat-file", "-t", "a" * 40):
                return "commit"
            if args[:2] == ("rev-parse", "--verify"):
                return paths[args[2].split(":", 1)[1]]
            if args[:2] == ("cat-file", "-t"):
                return "blob"
            if args[:2] == ("cat-file", "-s"):
                return str(len(blobs[args[2]].encode()))
            return blobs[args[2]]

        with patch.object(reader, "_git", side_effect=git):
            result = reader.read_planning_inputs(self.root, inputs=list(documents), authority_sha="a" * 40)
        self.assertEqual(list(self.root.iterdir()), [])
        return result

    @staticmethod
    def text(value):
        return reader.MARKER + "\n```json\n" + json.dumps(value, ensure_ascii=False) + "\n```"

    def join(self, planning, nodes=None, items=None):
        with patch.object(reader, "read_planning_inputs", return_value=planning):
            return reader.collect_planning_context(self.root, graph={"nodes": nodes or []},
                catalog={"items": items or [], "status": "ready"}, participation={}, succession_plan={})

    def test_multiple_explicit_plans_keep_one_task_and_each_source(self):
        result = self.read({"docs/one.md": self.text(plan(task_ids=["T1"])),
                            "docs/two.md": self.text(plan("two", "B", ["T1"]))})
        joined = self.join(result, nodes=[{"workstream_id": "T1", "origin": "session"}])
        self.assertEqual(result["status"], "ready")
        self.assertEqual(len(result["plans"]), 2)
        self.assertEqual(len(joined["actual_tasks"]), 1)
        self.assertEqual(joined["coverage"]["mapped_task_count"], 1)
        self.assertFalse(result["all_effective_plans_discovered"])

    def test_missing_annotation_does_not_erase_readable_identity(self):
        result = self.read({"docs/one.md": "No annotation"})
        joined = self.join(result, items=[{"workstream_id": "T1", "sources": ["v1"]}])
        self.assertEqual(joined["coverage"]["actual_identity_count"], 1)
        self.assertEqual(result["source_coverage"][0]["status"], "annotation-missing")
        self.assertEqual(result["status"], "unavailable")

    def test_missing_mapping_and_unmapped_package_are_not_tasks(self):
        value = plan(task_ids=["missing"])
        value["packages"].append(plan("x", "B")["packages"][0])
        joined = self.join(self.read({"docs/one.md": self.text(value)}))
        self.assertEqual(joined["coverage"]["actual_identity_count"], 0)
        self.assertEqual(joined["coverage"]["missing_mapped_task_count"], 1)
        self.assertEqual(len(joined["coverage"]["unmapped_packages"]), 1)
        self.assertFalse(joined["actual_tasks"][0]["record_present"])

    def test_duplicate_identity_conflicts_are_retained(self):
        node = {"workstream_id": "T1", "runtime_condition": "active"}
        other = {**node, "runtime_condition": "paused"}
        joined = self.join(self.read({}), nodes=[node, copy.deepcopy(node), other])
        self.assertEqual(len(joined["actual_tasks"]), 1)
        self.assertIn("graph-duplicate-observation", joined["actual_tasks"][0]["source_conflicts"])
        self.assertEqual(joined["actual_tasks"][0]["graph_observation"]["runtime_condition"], "active")

    def test_version_type_and_unknown_fields_rejected(self):
        invalid = []
        for version in [True, 2, "1"]:
            invalid.append({**plan(), "schema_version": version})
        invalid.append({**plan(), "approved": True})
        for value in invalid:
            with self.subTest(value=value):
                result = self.read({"docs/one.md": self.text(value)})
                self.assertEqual(result["status"], "degraded")
                self.assertEqual(result["plans"], [])

    def test_cross_plan_duplicate_package_still_rejected(self):
        result = self.read({"docs/one.md": self.text(plan()), "docs/two.md": self.text(plan("two"))})
        self.assertEqual(result["status"], "degraded")
        self.assertIn("planning-duplicate-package", result["diagnostics"])

    def test_invalid_source_does_not_clear_catalog_identity(self):
        result = self.read({"docs/one.md": reader.MARKER + "\nnot-json"})
        joined = self.join(result, items=[{"workstream_id": "saved"}])
        self.assertEqual(joined["coverage"]["actual_identity_count"], 1)
        self.assertEqual(result["source_coverage"][0]["status"], "rejected-or-unread")


if __name__ == "__main__":
    unittest.main()
