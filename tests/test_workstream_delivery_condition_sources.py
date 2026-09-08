"""Isolated committed-source fixtures, never real history or approval writes."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages/project-orrery-core/src"))
from project_orrery_core import planning_context as planning
from project_orrery_core import workstream_delivery_condition_sources as sources
from test_workstream_delivery_conditions import canonical_fixture


class FakeGit:
    def __init__(self, documents):
        self.documents = documents
        self.blobs = {hashlib.sha1(raw.encode()).hexdigest(): raw for raw in documents.values()}
        self.calls = []
        self.missing_commits = set()

    def __call__(self, *args):
        self.calls.append(args)
        if args[:2] == ("cat-file", "-t"):
            if args[2] in self.missing_commits:
                raise ValueError("planning-source-unavailable")
            return "blob" if args[2] in self.blobs else "commit"
        if args[:2] == ("rev-parse", "--verify"):
            sha, path = args[2].split(":", 1)
            if (sha, path) not in self.documents:
                raise ValueError("planning-source-unavailable")
            return hashlib.sha1(self.documents[sha, path].encode()).hexdigest()
        if args[:2] == ("cat-file", "-s"):
            return str(len(self.blobs[args[2]].encode()))
        if args[:2] == ("cat-file", "blob"):
            return self.blobs[args[2]]
        raise AssertionError(args)


def text(value):
    return sources.MARKER + "\n```json\n" + json.dumps(value) + "\n```\n"


class DeliverySourceTests(unittest.TestCase):
    def setUp(self):
        self.document = "# Plan\n\n## Phase A\n\nFixture delivery record.\n"
        self.value = canonical_fixture()
        self.value["requirements"][0]["required_delivery"]["scope_ref"] = "git:" + "b" * 40
        observation = self.value["observations"][0]
        observation["delivery"]["scope_ref"] = "git:" + "b" * 40
        observation.update(evidence_ref="git:" + "a" * 40 + ":docs/design/example.md",
                           evidence_sha256=hashlib.sha256(self.document.encode()).hexdigest())
        self.git = FakeGit({("a" * 40, "docs/design/example.md"): self.document})
        self.reader = sources.CommittedSources(self.git, planning.normalize_plan_path, [])

    def result(self):
        return sources.resolve_conditions(self.value, {"path": "docs/input.md", "sha": "a" * 40}, self.reader)

    def test_located_bytes_preserve_raw_but_never_authenticate_current(self):
        before = copy.deepcopy(self.value)
        result = self.result()
        item = result["evaluation"]["requirements"][0]
        self.assertEqual(result["raw_input"], before)
        self.assertEqual(self.value, before)
        self.assertTrue(item["historical_delivery_recorded"])
        self.assertEqual(item["state"], "unknown")
        self.assertFalse(item["source_resolution"]["claims_authenticated"])
        self.assertEqual(item["source_resolution"]["authority"]["line"], 3)
        self.assertEqual(len([c for c in self.git.calls if c[:2] == ("cat-file", "blob")]), 1)

    def test_bad_hash_preserves_observation_and_reports_mismatch(self):
        self.value["observations"][0]["evidence_sha256"] = "0" * 64
        item = self.result()["evaluation"]["requirements"][0]
        self.assertFalse(item["historical_delivery_recorded"])
        self.assertEqual(item["source_resolution"]["observations"][0]["resolution"]["status"], "hash-mismatch")
        self.assertEqual(item["state"], "unknown")

    def test_missing_blob_or_delivery_commit_not_satisfied(self):
        self.git.documents.clear()
        self.git.missing_commits.add("b" * 40)
        item = self.result()["evaluation"]["requirements"][0]
        self.assertEqual(item["source_resolution"]["authority"]["status"], "unresolved")
        self.assertEqual(item["source_resolution"]["delivery"]["status"], "unresolved")
        self.assertFalse(item["historical_delivery_recorded"])

    def test_missing_or_ambiguous_clause_not_located(self):
        for raw in ["Phase A is merely prose", "## Phase A\n## Phase A\n"]:
            git = FakeGit({("a" * 40, "docs/design/example.md"): raw})
            reader = sources.CommittedSources(git, planning.normalize_plan_path, [])
            result = reader.locate(self.value["requirements"][0]["source_authority"])
            self.assertEqual(result["status"], "clause-missing-or-ambiguous")

    def test_failed_references_are_deduplicated_too(self):
        self.git.documents.clear()
        ref = self.value["requirements"][0]["source_authority"]
        for _ in range(8):
            self.assertEqual(self.reader.locate(ref)["status"], "unresolved")
        queries = [call for call in self.git.calls if call[:2] == ("rev-parse", "--verify")]
        self.assertEqual(len(queries), 1)

    def test_version_drift_not_historical_positive(self):
        self.value["observations"][0]["requirement_revision"] = 2
        item = self.result()["evaluation"]["requirements"][0]
        self.assertEqual(item["state"], "stale")
        self.assertFalse(item["historical_delivery_recorded"])

    def test_authored_confirmation_does_not_authenticate_itself(self):
        self.value["requirements"][0]["confirmation"].update(status="confirmed", freshness="current", reference="fixture:approval")
        result = self.result()
        self.assertEqual(result["raw_input"]["requirements"][0]["confirmation"]["freshness"], "current")
        self.assertEqual(result["evaluation"]["requirements"][0]["confirmation"]["effective_status"], "unconfirmed")

    def test_same_pair_stages_remain_distinct_and_absence_is_unknown(self):
        other = copy.deepcopy(self.value["requirements"][0])
        other.update(requirement_id="R2", required_for="integration", checkpoint="phase-b")
        self.value["requirements"].append(other)
        self.value["groups"][0]["complete_coverage"] = False
        result = self.result()["evaluation"]
        self.assertEqual(len(result["requirements"]), 2)
        self.assertEqual(result["requirements"][1]["state"], "unknown")
        self.assertFalse(result["requirements"][1]["historical_delivery_recorded"])
        self.assertEqual(result["groups"][0]["state"], "not-all-satisfied")

    def test_marker_absence_duplicate_and_fence_are_independent(self):
        self.assertIsNone(sources.parse_annotation(planning.MARKER + "\nnot a delivery"))
        self.assertEqual(sources.parse_annotation(text(self.value)), self.value)
        for raw in [text(self.value) + sources.MARKER, sources.MARKER + "\nnot json"]:
            with self.assertRaises(ValueError):
                sources.parse_annotation(raw)

    def test_paths_and_commit_refs_never_escape_exact_docs(self):
        for path in ["docs/../secret.md", "C:/secret.md", "/secret.md", "docs\\secret.md"]:
            self.assertEqual(self.reader.locate({"commit_oid": "a" * 40, "path": path})["status"], "unresolved")
        self.assertEqual(self.reader.locate({"commit_oid": "main", "path": "docs/a.md"})["status"], "unresolved")
        self.assertEqual(self.git.calls, [])

    def test_reference_budget_counts_unique_reads(self):
        for i in range(16):
            self.reader.commit(format(i, "040x"))
            self.reader.commit(format(i, "040x"))
        with self.assertRaisesRegex(ValueError, "reference-limit"):
            self.reader.commit(format(16, "040x"))

    def test_blob_and_total_byte_limits(self):
        with patch.object(sources, "MAX_BLOB_BYTES", 3):
            self.assertEqual(self.reader.locate(self.value["requirements"][0]["source_authority"])["reason"], "delivery-source-blob-limit")
        with patch.object(sources, "MAX_TOTAL_BYTES", 3):
            self.assertEqual(self.reader.locate(self.value["requirements"][0]["source_authority"])["reason"], "delivery-source-total-byte-limit")

    def test_four_explicit_plans_share_bytes_and_keep_coverage(self):
        package = {"schema_version": 1, "plan_id": "P", "revision": 1, "packages": [{"package_id": "A", "label": "计划工作", "line": "本轮", "scope_ref": "docs/one.md", "depends_on": [], "task_ids": ["producer"]}]}
        docs = {("a" * 40, "docs/one.md"): planning.MARKER + "\n```json\n" + json.dumps(package) + "\n```\n",
                ("a" * 40, "docs/two.md"): "No annotation", ("a" * 40, "docs/three.md"): "No annotation either",
                ("a" * 40, "docs/four.md"): text(self.value), **self.git.documents}
        git = FakeGit(docs)
        with patch.object(planning, "_git", side_effect=lambda root, *args: git(*args)):
            result = planning.read_planning_inputs(Path("unused"), inputs=["docs/one.md", "docs/two.md", "docs/three.md", "docs/four.md"], authority_sha="a" * 40)
        self.assertEqual(result["configured_input_count"], 4)
        self.assertEqual([row["status"] for row in result["source_coverage"]], ["loaded", "annotation-missing", "annotation-missing", "loaded"])
        self.assertEqual(len(result["delivery_conditions"]), 1)
        blob_reads = [call for call in git.calls if call[:2] == ("cat-file", "blob")]
        self.assertEqual(len(blob_reads), len(set(blob_reads)))

    def test_missing_identity_and_catalog_gap_do_not_create_tasks_or_evidence(self):
        context = planning.delivery_condition_context({"delivery_conditions": [self.result()]}, [{"workstream_id": "producer", "record_present": True, "deliveries": [{"payload": {"candidate_sha": "b" * 40}}]}])
        self.assertEqual(context["requirements"][0]["missing_endpoint_ids"], ["consumer"])
        self.assertEqual(context["requirements"][0]["state"], "unknown")
        self.assertEqual(len(context["catalog_delivery_gaps"]), 1)

    def test_duplicate_cross_document_requirement_not_selected(self):
        doc = self.result()
        context = planning.delivery_condition_context({"delivery_conditions": [doc, doc]}, [])
        self.assertEqual(context["requirements"], [])
        self.assertEqual(context["groups"], [])
        self.assertEqual(context["diagnostics"][0]["reason"], "duplicate-cross-document-requirement")

    def test_cross_document_group_id_cannot_merge_distinct_ports(self):
        first = self.result()
        self.value["requirements"][0]["requirement_id"] = "R2"
        self.value["observations"][0]["requirement_id"] = "R2"
        self.value["groups"][0]["members"] = ["R2"]
        second = self.result()
        context = planning.delivery_condition_context({"delivery_conditions": [first, second]}, [])
        self.assertEqual(len(context["requirements"]), 2)
        self.assertEqual(context["groups"], [])
        self.assertEqual(context["diagnostics"][0]["reason"], "duplicate-cross-document-group")

    def test_folded_auxiliary_is_real_endpoint_not_new_primary_task(self):
        actual = [{"workstream_id": key, "record_present": True} for key in ("parent", "consumer")]
        auxiliary = {"auxiliary_workstream_id": "producer", "parent_workstream_id": "parent",
                     "participation_id": "saved", "worktree_id": "saved-worktree", "head_oid": "b" * 40,
                     "participation_state": "retired", "claim_state": "released", "source_links": []}
        before = copy.deepcopy(actual)
        context = planning.delivery_condition_context({"delivery_conditions": [self.result()]}, actual,
                                                      auxiliary_sessions=[auxiliary, copy.deepcopy(auxiliary)])
        self.assertEqual(actual, before)
        self.assertEqual(context["requirements"][0]["missing_endpoint_ids"], [])
        self.assertEqual(context["auxiliary_endpoints"], [auxiliary])
        self.assertEqual(context["requirements"][0]["state"], "unknown")

    def test_auxiliary_requires_real_parent_and_nonconflicting_identity(self):
        actual = [{"workstream_id": key, "record_present": True} for key in ("parent", "consumer")]
        auxiliary = {"auxiliary_workstream_id": "producer", "parent_workstream_id": "parent",
                     "participation_state": "retired", "claim_state": "released", "head_oid": "b" * 40}
        for records in [[{**auxiliary, "parent_workstream_id": "missing"}],
                        [auxiliary, {**auxiliary, "head_oid": "c" * 40}]]:
            context = planning.delivery_condition_context({"delivery_conditions": [self.result()]}, actual,
                                                          auxiliary_sessions=records)
            self.assertEqual(context["requirements"][0]["missing_endpoint_ids"], ["producer"])
            self.assertEqual(context["auxiliary_endpoints"], [])

    def test_auxiliary_without_condition_stays_folded(self):
        context = planning.delivery_condition_context({}, [{"workstream_id": "parent", "record_present": True}],
            auxiliary_sessions=[{"auxiliary_workstream_id": "not-required", "parent_workstream_id": "parent",
                                 "participation_state": "retired", "claim_state": "released"}])
        self.assertEqual(context["auxiliary_endpoints"], [])


if __name__ == "__main__":
    unittest.main()
