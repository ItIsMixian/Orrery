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
    def progress(self, **changes):
        row = dict(plan_id="one", registry_revision=1, package_id="A", observation_revision=1,
                   delivery_state="delivered", integration_state="integrated", acceptance_state="pending",
                   source_class="author-recorded", evidence_refs=["docs/validation/result.md"],
                   candidate_oid="b" * 40, integration_oid="c" * 40, recorded_at="2026-09-08T07:33:15Z",
                   current_note="已本地整合，等待体验。", primary_subsystem_id="documentation-system", affected_subsystem_ids=[])
        row.update(changes)
        return {"schema_version": 1, "contract_type": "workstream-package-progress", "observations": [row]}

    def progress_text(self, value):
        return reader.PROGRESS_MARKER + "\n```json\n" + json.dumps(value, ensure_ascii=False) + "\n```"

    def test_progress_is_independent_committed_source_and_not_approval(self):
        value = self.read({"docs/plan.md": self.text(plan()), "docs/progress.md": self.progress_text(self.progress())})
        self.assertEqual(value["status"], "ready")
        progress = value["package_progress"][0]
        self.assertEqual(progress["observation"]["acceptance_state"], "pending")
        self.assertEqual(progress["observation"]["source"]["sha"], "a" * 40)
        self.assertFalse(progress["execution_capability"])
        self.assertNotIn("delivery_state", value["plans"][0]["packages"][0])

    def test_progress_conflicting_revision_keeps_both_without_winner(self):
        for change in ({"registry_revision": 2}, {"delivery_state": "not-started"}):
            original = self.progress()
            original["observations"].append(self.progress(**change)["observations"][0])
            value = self.read({"docs/plan.md": self.text(plan()), "docs/progress.md": self.progress_text(original)})
            progress = value["package_progress"][0]
            self.assertEqual(value["status"], "degraded")
            self.assertIsNone(progress["observation"])
            self.assertEqual(len(progress["observations"]), 2)
            self.assertEqual(progress["observations"][0]["delivery_state"], "delivered")

    def test_progress_revision_is_ordered_only_within_exact_binding(self):
        value = self.progress()
        value["observations"].insert(0, self.progress(observation_revision=2, acceptance_state="accepted")["observations"][0])
        result = self.read({"docs/plan.md": self.text(plan()), "docs/progress.md": self.progress_text(value)})
        self.assertEqual(result["package_progress"][0]["observation"]["observation_revision"], 2)
        self.assertEqual(len(result["package_progress"][0]["observations"]), 2)

    def test_progress_rejects_fixture_injection_unsafe_refs_unknown_fields_and_bad_axes(self):
        for changes in ({"source_class": "fixture"}, {"execution_allowed": True}, {"candidate_oid": "abc"},
                        {"evidence_refs": ["docs/../secret.md"]}, {"acceptance_state": "approved"},
                        {"recorded_at": "yesterday"}, {"registry_revision": True}):
            with self.subTest(changes=changes):
                value = self.read({"docs/plan.md": self.text(plan()), "docs/progress.md": self.progress_text(self.progress(**changes))})
                self.assertEqual(value["status"], "degraded")
                self.assertEqual(value["package_progress"], [])
                self.assertEqual(len(value["plans"]), 1)
                self.assertTrue(value["package_progress_diagnostics"])

    def test_progress_missing_package_and_future_registry_not_promoted(self):
        for changes in ({"package_id": "missing"}, {"registry_revision": 8}):
            value = self.read({"docs/plan.md": self.text(plan()), "docs/progress.md": self.progress_text(self.progress(**changes))})
            self.assertIsNone(value["package_progress"][0]["observation"])
            self.assertEqual(value["status"], "degraded")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def read(self, documents, inputs=None):
        blobs = {str(i + 1) * 40: raw for i, raw in enumerate(documents.values())}
        paths = dict(zip(documents, blobs))

        def git(root, *args):
            if args[:2] == ('ls-tree', '-z'):
                path = args[-1]
                return ('100644 blob ' + paths[path] + '\t' + path + '\0') if path in paths else ''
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
            result = reader.read_planning_inputs(self.root, inputs=list(documents) if inputs is None else inputs, authority_sha="a" * 40)
        self.assertEqual(list(self.root.iterdir()), [])
        return result

    def test_explicit_manual_close_reads_only_committed_bound_scope_and_authority(self):
        import hashlib
        registry = plan()
        raw = self.text(registry)
        batch = dict(schema_version=1, contract_type='legacy-manual-closeout', batch_id='legacy',
            authority_ref='docs/decision.md', closed_at='2026-09-18T12:00:00Z', reason='explicit-user-legacy-closeout',
            records=[dict(plan_id='one', package_id='A', accepted_version='b' * 40,
                package_sha256=reader._manual_digest(registry['packages'][0]), scope_sha256=hashlib.sha256(raw.encode()).hexdigest())])
        progress = self.progress_text(self.progress(acceptance_state='accepted'))
        progress += '\n' + reader.MANUAL_CLOSE_MARKER + '\n```json\n' + json.dumps(batch) + '\n```'
        documents = {'docs/plan.md': raw, 'docs/progress.md': progress, 'docs/decision.md': '# Explicit legacy permission'}
        result = self.read(documents, inputs=['docs/plan.md', 'docs/progress.md'])
        self.assertEqual(result['manual_closures'][0]['status'], 'closed')
        self.assertFalse(result['execution_capability'])
        del documents['docs/decision.md']
        result = self.read(documents, inputs=['docs/plan.md', 'docs/progress.md'])
        self.assertEqual(result['manual_closures'], [])
        self.assertTrue(result['manual_closeout_diagnostics'])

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

    def test_relation_endpoint_is_not_a_task_observation(self):
        joined = self.join(self.read({}), nodes=[{"workstream_id": "endpoint", "origin": "relation-only"},
            {"workstream_id": "observed", "origin": "legacy-session-projection", "runtime_condition": "unknown"}])
        actual = {item["workstream_id"]: item for item in joined["actual_tasks"]}
        self.assertTrue(actual["endpoint"]["record_present"])
        self.assertFalse(actual["endpoint"]["task_observation_present"])
        self.assertTrue(actual["observed"]["task_observation_present"])
        self.assertFalse(reader.has_task_observation({"origin": "workstream-identity-catalog"}))
        self.assertTrue(reader.has_task_observation({"origin": "relation-only"}, history={"record_kind": "retired-session"}))

    def test_delivery_source_version_preserved_separately_from_runtime(self):
        event = {"event_type": "delivery-referenced", "event_id": "event-2", "revision": 2,
                 "occurred_at": "2026-09-07T00:00:00Z", "source_class": "human-confirmed",
                 "evidence_refs": ["fixture:delivery"], "payload": {"candidate_sha": "b" * 40}}
        joined = self.join(self.read({}), nodes=[{"workstream_id": "task", "origin": "legacy-session-projection",
            "runtime_condition": "paused", "head_oid": "a" * 40}], items=[{"workstream_id": "task",
            "v2": {"registered_v2": True, "events": [event]},
            "v1": {"historical_state": {"record_kind": "retired-session", "runtime_condition": "active"}}}])
        task = joined["actual_tasks"][0]
        self.assertEqual(task["deliveries"][0], {key: event[key] for key in event if key != "event_type"})
        self.assertEqual(task["graph_observation"]["runtime_condition"], "paused")
        self.assertEqual(task["history_observation"]["runtime_condition"], "active")
        self.assertEqual(task["graph_observation"]["head_oid"], "a" * 40)
        self.assertNotIn("accepted", task)

    def test_history_and_status_versions_remain_accessible(self):
        events = [{"event_type": "status-observed", "event_id": "e" + str(revision),
                   "revision": revision, "occurred_at": "2026-09-07T00:00:00Z",
                   "source_class": "tool-observed", "evidence_refs": ["fixture:status"],
                   "payload": {"runtime_condition": runtime}}
                  for revision, runtime in [(1, "active"), (2, "paused")]]
        history = {"revision": 3, "git": {"head_oid": "c" * 40},
                   "references": ["fixture:history"], "historical_state": {"runtime_condition": "active"}}
        task = self.join(self.read({}), items=[{"workstream_id": "task", "v1": history,
            "v2": {"registered_v2": True, "events": events}}])["actual_tasks"][0]
        self.assertEqual([o["revision"] for o in task["identity_observations"]], [1, 2])
        self.assertEqual(task["history_observation_source"], {key: history[key] for key in ("revision", "git", "references")})
        self.assertTrue(task["task_observation_present"])


if __name__ == "__main__":
    unittest.main()
