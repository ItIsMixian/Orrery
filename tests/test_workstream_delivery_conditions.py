"""Pure caller-supplied fixtures, not real task/approval/source evidence.

canonical_fixture() is the normative adapter example: one validation delivery,
one consumer scope/checkpoint, explicit all group, and version-bound observation.
"""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages/project-orrery-core/src"))
from project_orrery_core.workstream_delivery_conditions import (
    DeliveryConditionsError, describe_legacy_condition,
    evaluate_delivery_conditions, validate_delivery_conditions,
)


def canonical_fixture():
    scope = {"commit_oid": "a" * 40, "path": "docs/design/example.md", "clause": "Phase A"}
    delivery = {"head_oid": "b" * 40, "scope_ref": "docs/validation/example.md",
                "kind": "validation", "result": "passed"}
    requirement = {"requirement_id": "R1", "revision": 1, "producer_workstream_id": "producer",
                   "consumer_workstream_id": "consumer", "consumer_scope": scope,
                   "required_for": "implementation", "checkpoint": "phase-a",
                   "required_delivery": delivery, "source_authority": copy.deepcopy(scope),
                   "confirmation": {"status": "proposed", "reference": None,
                                    "requirement_revision": 1, "freshness": "unknown"}}
    observation = {"observation_id": "O1", "requirement_id": "R1", "requirement_revision": 1,
                   "producer_workstream_id": "producer", "consumer_scope": copy.deepcopy(scope),
                   "delivery": copy.deepcopy(delivery), "assertion": "satisfied",
                   "evidence_ref": "identity-event:fixture-event-1", "evidence_sha256": "c" * 64,
                   "event_id": "fixture-event-1", "event_revision": 1,
                   "source_class": "tool-derived", "source_resolution": "resolved", "freshness": "current",
                   "occurred_at": None, "recorded_at": "2026-09-07T00:00:00Z"}
    group = {"group_id": "G1", "consumer_workstream_id": "consumer", "consumer_scope": copy.deepcopy(scope),
             "required_for": "implementation", "checkpoint": "phase-a", "operator": "all",
             "members": ["R1"], "complete_coverage": True}
    return {"schema_version": 1, "contract_type": "workstream-delivery-conditions",
            "requirements": [requirement], "groups": [group], "observations": [observation]}


class DeliveryConditionsTests(unittest.TestCase):
    def state(self, value):
        return evaluate_delivery_conditions(value)["requirements"][0]["state"]

    def test_reject_structural_negatives(self):
        mutations = [
            lambda x: x.update(schema_version=True),
            lambda x: x.update(schema_version=2),
            lambda x: x.update(extra=True),
            lambda x: x["requirements"][0].update(revision=True),
            lambda x: x["requirements"][0].update(extra="no"),
            lambda x: x["requirements"][0]["source_authority"].update(path="docs/../secret.md"),
            lambda x: x["requirements"][0]["source_authority"].update(commit_oid="latest"),
            lambda x: x["requirements"][0]["source_authority"].update(clause="bad\nclause"),
            lambda x: x["observations"][0].update(evidence_ref="https://example.com/key"),
            lambda x: x["observations"][0].update(recorded_at="yesterday"),
            lambda x: x["observations"][0].update(recorded_at="2026-02-30T00:00:00Z"),
            lambda x: x["observations"][0].update(event_id=None),
            lambda x: x["requirements"][0]["required_delivery"].update(kind="preview", result="passed"),
            lambda x: x["requirements"][0]["confirmation"].update(status="confirmed"),
            lambda x: x["groups"][0].update(operator="any"),
            lambda x: x["groups"][0].update(members=[]),
        ]
        for mutate in mutations:
            value = canonical_fixture(); mutate(value)
            with self.subTest(value=value), self.assertRaises(DeliveryConditionsError):
                validate_delivery_conditions(value)

    def test_duplicate_json_keys_and_non_json_inputs_rejected(self):
        for value in ['{"schema_version":1,"schema_version":1}', "[NaN]", [], {"bad": object()}, "[" * 100]:
            with self.subTest(value=str(value)), self.assertRaises(DeliveryConditionsError):
                validate_delivery_conditions(value)

    def test_collection_limits(self):
        for key, count in [("requirements", 129), ("groups", 65), ("observations", 257)]:
            value = canonical_fixture(); value[key] *= count
            with self.subTest(key=key), self.assertRaises(DeliveryConditionsError):
                validate_delivery_conditions(value)
        with self.assertRaises(DeliveryConditionsError):
            validate_delivery_conditions(" " * (1024 * 1024 + 1))

    def test_nested_input_has_total_value_and_depth_limits(self):
        with self.assertRaisesRegex(DeliveryConditionsError, "input-value-limit"):
            validate_delivery_conditions([[1] * 256] * 256)
        nested = 1
        for _ in range(22):
            nested = [nested]
        with self.assertRaisesRegex(DeliveryConditionsError, "input-depth-limit"):
            validate_delivery_conditions(nested)

    def test_unknown_members_and_duplicate_ids_rejected(self):
        for key in ("requirements", "groups"):
            value = canonical_fixture(); value[key].append(copy.deepcopy(value[key][0]))
            with self.assertRaises(DeliveryConditionsError):
                validate_delivery_conditions(value)
        for key, field in [("groups", "members"), ("observations", "requirement_id")]:
            value = canonical_fixture(); value[key][0][field] = ["missing"] if key == "groups" else "missing"
            with self.assertRaises(DeliveryConditionsError):
                validate_delivery_conditions(value)
        value = canonical_fixture(); value["groups"][0]["members"] *= 2
        with self.assertRaises(DeliveryConditionsError):
            validate_delivery_conditions(value)

    def test_cross_scope_stage_checkpoint_rejected(self):
        for field, bad in [("required_for", "integration"), ("checkpoint", "phase-b"),
                           ("consumer_workstream_id", "other"),
                           ("consumer_scope", {"commit_oid": "d" * 40, "path": "docs/plan.md", "clause": "B"})]:
            value = canonical_fixture(); value["groups"][0][field] = bad
            with self.subTest(field=field), self.assertRaises(DeliveryConditionsError):
                validate_delivery_conditions(value)

    def test_complete_group_cannot_omit_supplied_peer(self):
        value = canonical_fixture(); other = copy.deepcopy(value["requirements"][0]); other["requirement_id"] = "R2"
        value["requirements"].append(other)
        with self.assertRaises(DeliveryConditionsError):
            validate_delivery_conditions(value)
        value["groups"][0]["complete_coverage"] = False
        self.assertEqual(evaluate_delivery_conditions(value)["groups"][0]["state"], "not-all-satisfied")

    def test_normal_positive_is_not_confirmation_or_execution(self):
        result = evaluate_delivery_conditions(json.dumps(canonical_fixture()))
        self.assertEqual(result["requirements"][0]["state"], "satisfied")
        self.assertEqual(result["groups"][0]["state"], "all-satisfied")
        self.assertFalse(result["groups"][0]["relation_confirmation_complete"])
        self.assertEqual(result["requirements"][0]["confirmation"]["status"], "proposed")
        self.assertFalse(result["execution_capability"])
        self.assertFalse(result["sources_independently_verified"])
        self.assertEqual(result["input_provenance"], "caller-supplied")

    def test_missing_or_unknown_evidence_is_not_unsatisfied(self):
        value = canonical_fixture(); value["observations"] = []
        self.assertEqual(self.state(value), "unknown")
        for field, item in [("assertion", "unknown"), ("freshness", "unknown"), ("source_resolution", "unresolved")]:
            value = canonical_fixture(); value["observations"][0][field] = item
            self.assertEqual(self.state(value), "unknown")
        value = canonical_fixture(); value["observations"][0]["delivery"]["result"] = "unknown"
        self.assertEqual(self.state(value), "unknown")
        value["observations"][0]["assertion"] = "unsatisfied"
        self.assertEqual(self.state(value), "unknown")

    def test_explicit_matching_negative_and_contradiction(self):
        value = canonical_fixture(); value["observations"][0].update(assertion="unsatisfied")
        value["observations"][0]["delivery"]["result"] = "failed"
        self.assertEqual(self.state(value), "unsatisfied")
        positive = canonical_fixture()["observations"][0]; positive["observation_id"] = "O2"
        positive["recorded_at"] = "2026-09-08T00:00:00Z"
        value["observations"].append(positive)
        self.assertEqual(self.state(value), "conflicting")
        value["observations"].reverse()
        self.assertEqual(self.state(value), "conflicting")
        value = canonical_fixture(); value["observations"][0]["delivery"]["result"] = "failed"
        self.assertEqual(self.state(value), "conflicting")

    def test_version_drift_not_satisfied(self):
        for field, bad in [("requirement_revision", 2), ("producer_workstream_id", "other")]:
            value = canonical_fixture(); value["observations"][0][field] = bad
            self.assertEqual(self.state(value), "stale")
        for field, bad in [("head_oid", "d" * 40), ("scope_ref", "docs/other.md")]:
            value = canonical_fixture(); value["observations"][0]["delivery"][field] = bad
            self.assertEqual(self.state(value), "stale")
        value = canonical_fixture(); value["observations"][0]["consumer_scope"]["commit_oid"] = "e" * 40
        self.assertEqual(self.state(value), "stale")

    def test_same_delivery_different_consumer_stage(self):
        value = canonical_fixture(); second = copy.deepcopy(value["requirements"][0])
        second.update(requirement_id="R2", required_for="integration", checkpoint="phase-b")
        value["requirements"].append(second)
        other = copy.deepcopy(value["groups"][0]); other.update(group_id="G2", required_for="integration", checkpoint="phase-b", members=["R2"])
        value["groups"].append(other)
        result = evaluate_delivery_conditions(value)
        self.assertEqual([r["state"] for r in result["requirements"]], ["satisfied", "unknown"])
        self.assertEqual(result["groups"][1]["members_by_state"]["unknown"], ["R2"])

    def test_partial_and_and_empty_coverage(self):
        value = canonical_fixture(); second = copy.deepcopy(value["requirements"][0]); second["requirement_id"] = "R2"
        value["requirements"].append(second); value["groups"][0]["members"].append("R2")
        group = evaluate_delivery_conditions(value)["groups"][0]
        self.assertEqual(group["state"], "not-all-satisfied")
        self.assertEqual(group["members_by_state"]["unknown"], ["R2"])
        result = evaluate_delivery_conditions({"schema_version": 1, "contract_type": "workstream-delivery-conditions", "requirements": [], "groups": [], "observations": []})
        self.assertEqual(result["groups"], [])
        self.assertFalse(result["coverage"]["all_requirements_discovered"])

    def test_confirmation_drift_and_revocation_remain_separate(self):
        for change in [{"status": "revoked"}, {"status": "confirmed", "reference": "fixture:confirmation", "freshness": "stale"},
                       {"status": "confirmed", "reference": "fixture:confirmation", "freshness": "current", "requirement_revision": 2}]:
            value = canonical_fixture(); value["requirements"][0]["confirmation"].update(change)
            result = evaluate_delivery_conditions(value)
            self.assertEqual(result["requirements"][0]["state"], "satisfied")
            self.assertFalse(result["groups"][0]["relation_confirmation_complete"])
            self.assertFalse(result["execution_capability"])

    def test_duplicate_observation_idempotent_but_collision_rejected(self):
        value = canonical_fixture(); value["observations"].append(copy.deepcopy(value["observations"][0]))
        self.assertEqual(len(validate_delivery_conditions(value)["observations"]), 1)
        value["observations"][1]["assertion"] = "unsatisfied"
        with self.assertRaises(DeliveryConditionsError):
            validate_delivery_conditions(value)

    def test_source_freshness_and_resolution(self):
        for field, item, expected in [("freshness", "stale", "stale"), ("source_resolution", "conflicting", "conflicting")]:
            value = canonical_fixture(); value["observations"][0][field] = item
            self.assertEqual(self.state(value), expected)

    def test_same_event_version_different_hashes_conflict(self):
        value = canonical_fixture(); other = copy.deepcopy(value["observations"][0])
        other.update(observation_id="O2", evidence_sha256="d" * 64)
        value["observations"].append(other)
        result = evaluate_delivery_conditions(value)["requirements"][0]
        self.assertEqual(result["state"], "conflicting")
        self.assertIn("same-event-version-hash-conflict", result["reasons"])

    def test_original_time_unknown_is_preserved(self):
        value = canonical_fixture()
        self.assertIsNone(evaluate_delivery_conditions(value)["requirements"][0]["observations"][0]["occurred_at"])
        value["observations"][0]["occurred_at"] = "2026-09-08T00:00:00Z"
        with self.assertRaises(DeliveryConditionsError):
            validate_delivery_conditions(value)

    def test_legacy_is_explicitly_unknown(self):
        result = describe_legacy_condition("implementation")
        self.assertEqual(result["reason"], "legacy-unspecified")
        self.assertEqual(result["state"], "unknown")
        self.assertFalse(result["execution_capability"])
        with self.assertRaises(DeliveryConditionsError):
            describe_legacy_condition("guess-phase")

    def test_no_mutation_or_io_during_evaluation(self):
        value = canonical_fixture(); before = copy.deepcopy(value)
        with patch("builtins.open", side_effect=AssertionError("file IO")), patch("subprocess.run", side_effect=AssertionError("process IO")), patch("socket.socket", side_effect=AssertionError("network IO")):
            result = evaluate_delivery_conditions(value)
        self.assertEqual(value, before)
        result["requirements"][0]["requirement"]["revision"] = 99
        self.assertEqual(value, before)


if __name__ == "__main__":
    unittest.main()
