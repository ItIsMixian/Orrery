from __future__ import annotations

import builtins
import copy
import hashlib
import importlib.util
import json
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CORE_SOURCE = REPOSITORY_ROOT / "packages" / "project-orrery-core" / "src"
FIXTURE_ROOT = REPOSITORY_ROOT / "tests" / "fixtures" / "platform-session-binding" / "v1"
COORDINATION_FIXTURE_ROOT = REPOSITORY_ROOT / "tests" / "fixtures" / "coordination-events" / "v1"
CODEX_RUNTIME_PATH = REPOSITORY_ROOT / "adapters" / "codex" / "scripts" / "coordination_runtime.py"
sys.path.insert(0, str(CORE_SOURCE))

from project_orrery_core.platform_session_binding import (  # noqa: E402
    PlatformSessionBindingError,
    inspect_platform_session_bindings,
    normalize_platform_session_binding,
    validate_platform_session_binding,
)
from project_orrery_core.schema import PLATFORM_SESSION_BINDING_SCHEMA  # noqa: E402
from project_orrery_core.coordination_events import (  # noqa: E402
    CoordinationEventError,
    acknowledge_coordination_delivery,
    acquire_focus_lease,
    append_coordination_event,
    build_coordination_event,
    coordination_event_sha256,
    load_coordination_inbox,
    normalize_coordination_event,
    plan_coordination_delivery,
    plan_execution_lifecycle,
    reconcile_coordination_transition,
    release_focus_lease,
    validate_coordination_event,
)
from project_orrery_core.schema import COORDINATION_EVENT_SCHEMA  # noqa: E402

_CODEX_SPEC = importlib.util.spec_from_file_location("orrery_coordination_runtime", CODEX_RUNTIME_PATH)
assert _CODEX_SPEC and _CODEX_SPEC.loader
_CODEX_RUNTIME = importlib.util.module_from_spec(_CODEX_SPEC)
_CODEX_SPEC.loader.exec_module(_CODEX_RUNTIME)


def _fixture(name: str):  # type: ignore[no-untyped-def]
    return json.loads((FIXTURE_ROOT / name).read_text(encoding="utf-8"))


class PlatformSessionBindingTests(unittest.TestCase):
    def test_registered_schema_accepts_minimal_fixture(self) -> None:
        from jsonschema import Draft202012Validator, FormatChecker

        Draft202012Validator.check_schema(PLATFORM_SESSION_BINDING_SCHEMA)
        value = _fixture("minimal-valid.json")
        Draft202012Validator(
            PLATFORM_SESSION_BINDING_SCHEMA, format_checker=FormatChecker()
        ).validate(value)
        validate_platform_session_binding(value)
        self.assertEqual(PLATFORM_SESSION_BINDING_SCHEMA["$id"].rsplit("/", 1)[-1], "platform-session-binding-v1.json")
        coordination = json.loads((COORDINATION_FIXTURE_ROOT / "minimal-valid.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(COORDINATION_EVENT_SCHEMA)
        Draft202012Validator(COORDINATION_EVENT_SCHEMA, format_checker=FormatChecker()).validate(coordination)
        validate_coordination_event(coordination)
        self.assertEqual(COORDINATION_EVENT_SCHEMA["$id"].rsplit("/", 1)[-1], "coordination-event-v1.json")

    def test_contract_fails_closed_for_version_shape_identity_and_currentness(self) -> None:
        valid = _fixture("minimal-valid.json")
        cases: list[tuple[str, dict[str, object], str]] = []
        for field in ("workstream_id", "worktree_id", "host_id", "opaque_session_id", "observed_at"):
            value = copy.deepcopy(valid)
            del value[field]
            cases.append((f"missing-{field}", value, "missing required field"))
        for field in ("workstream_id", "worktree_id", "host_id", "opaque_session_id"):
            value = copy.deepcopy(valid)
            value[field] = "../private path"
            cases.append((f"malformed-{field}", value, "required pattern"))
        changed = copy.deepcopy(valid)
        changed["schema_version"] = 2
        cases.append(("unsupported-version", changed, "must equal"))
        changed = copy.deepcopy(valid)
        changed["prompt"] = "do not retain me"
        cases.append(("forbidden-sensitive-field", changed, "forbidden field"))
        changed = copy.deepcopy(valid)
        changed["codex_thread_id"] = "provider-specific"
        cases.append(("provider-specific-field", changed, "forbidden field"))
        changed = copy.deepcopy(valid)
        changed["capabilities"] = ["status", "codex-send-message"]
        cases.append(("undeclared-capability", changed, "allowed value"))
        changed = copy.deepcopy(valid)
        changed["visibility"] = "team"
        cases.append(("non-local-visibility", changed, "must equal"))
        changed = copy.deepcopy(valid)
        changed["observed_at"] = "2026-09-02T16:00:00"
        cases.append(("timezone-missing", changed, "timezone"))
        changed = copy.deepcopy(valid)
        changed["opaque_session_id"] = "sk-secretvalue"
        cases.append(("secret-bearing-value", changed, "secret-bearing"))
        changed = copy.deepcopy(valid)
        changed["worktree_id"] = "C:private"
        cases.append(("private-path-value", changed, "private path"))

        for label, value, error in cases:
            with self.subTest(label=label), self.assertRaisesRegex(PlatformSessionBindingError, error):
                validate_platform_session_binding(value)

        event = json.loads((COORDINATION_FIXTURE_ROOT / "minimal-valid.json").read_text(encoding="utf-8"))
        event_cases = []
        for field, replacement, error in (
            ("delivery_class", "attention", "delivery_class"),
            ("attention_required", True, "attention_required"),
            ("source_references", ["C:/private/source.py"], "private path"),
            ("source_references", ["prompt:full-copy"], "forbidden private content"),
        ):
            changed_event = copy.deepcopy(event)
            changed_event[field] = replacement
            event_cases.append((field, changed_event, error))
        changed_event = copy.deepcopy(event)
        changed_event["route"]["product_escalation"] = True
        event_cases.append(("escalation-route", changed_event, "product_escalation"))
        changed_event = copy.deepcopy(event)
        changed_event["source_references"] = ["receipt:" + "x" * 600]
        event_cases.append(("oversized-reference", changed_event, "required pattern"))
        for label, changed_event, error in event_cases:
            with self.subTest(event=label), self.assertRaisesRegex(CoordinationEventError, error):
                validate_coordination_event(changed_event)

    def test_normalization_is_deterministic_and_does_not_mutate_input(self) -> None:
        value = _fixture("minimal-valid.json")
        original = copy.deepcopy(value)
        expected = normalize_platform_session_binding(value)
        self.assertEqual(value, original)
        self.assertEqual(expected["capabilities"], ["status", "open", "message"])
        self.assertEqual(expected["observed_at"], "2026-09-02T16:00:00Z")
        self.assertEqual(expected, normalize_platform_session_binding(dict(reversed(list(value.items())))))
        event = json.loads((COORDINATION_FIXTURE_ROOT / "minimal-valid.json").read_text(encoding="utf-8"))
        original_event = copy.deepcopy(event)
        normalized_event = normalize_coordination_event(event)
        self.assertEqual(event, original_event)
        self.assertEqual(coordination_event_sha256(event), coordination_event_sha256(normalized_event))
        built = build_coordination_event(
            event_key="lifecycle:W8.4-fixture", revision=1, previous_event_sha256=None,
            workstream_id="W8.4-fixture", worktree_id="worktree:fixture-04", binding_ref="0" * 64,
            event_type="candidate-frozen", occurred_at="2026-09-03T08:00:00-04:00",
            source_references=("candidate-freeze-receipt:fixture",), facts=event["facts"],
        )
        self.assertEqual(built["occurred_at"], "2026-09-03T12:00:00Z")
        self.assertEqual(built, build_coordination_event(**{
            "event_key": "lifecycle:W8.4-fixture", "revision": 1, "previous_event_sha256": None,
            "workstream_id": "W8.4-fixture", "worktree_id": "worktree:fixture-04", "binding_ref": "0" * 64,
            "event_type": "candidate-frozen", "occurred_at": "2026-09-03T12:00:00Z",
            "source_references": ("candidate-freeze-receipt:fixture",), "facts": event["facts"],
        }))

    def test_platform_status_is_independent_from_workstream_axes(self) -> None:
        axes = {
            "lifecycle_phase": "review_ready",
            "runtime_condition": "blocked",
            "evidence_freshness": "stale",
            "validation_status": "pending",
            "cleanup_eligibility": "protected",
        }
        for status in ("active", "idle", "failed", "archived", "unavailable"):
            with self.subTest(status=status):
                binding = _fixture("minimal-valid.json")
                binding["observed_status"] = status
                report = self._inspect([binding], workstream_axes=axes)
                self.assertEqual(report["workstream_axes"], axes)
                self.assertFalse(report["active_write_owner_inferred"])
        lifecycle = plan_execution_lifecycle(
            json.loads((COORDINATION_FIXTURE_ROOT / "minimal-valid.json").read_text(encoding="utf-8"))
        )
        self.assertEqual(lifecycle["return_to"], "execution-coordination")
        self.assertEqual(lifecycle["next_action"], "immutable-focused-validation")
        self.assertEqual(set(lifecycle["grants"].values()), {False})

    def test_candidate_frozen_binding_is_historical_not_active_ownership(self) -> None:
        report = self._inspect([_fixture("minimal-valid.json")], candidate_frozen=True)
        self.assertEqual(report["platform_channel_status"], "historical-bound")
        self.assertEqual([item["code"] for item in report["findings"]], ["platform-session-historical-binding"])
        self.assertFalse(report["active_write_owner_inferred"])
        event = json.loads((COORDINATION_FIXTURE_ROOT / "minimal-valid.json").read_text(encoding="utf-8"))
        lifecycle = plan_execution_lifecycle(event)
        self.assertEqual(
            lifecycle["normal_sequence"],
            ["implementation", "candidate-freeze", "immutable-focused-validation", "in-scope-correction", "integration-request"],
        )
        self.assertFalse(lifecycle["product_attention"])
        self.assertFalse(lifecycle["turn_steer"])

    def test_duplicate_primary_active_is_stably_ambiguous(self) -> None:
        bindings = _fixture("duplicate-primary-active.json")
        first = self._inspect(bindings, source_references=("source:b", "source:a"))
        second = self._inspect(reversed(bindings), source_references=("source:a", "source:b"))
        self.assertEqual(first, second)
        self.assertEqual(first["platform_channel_status"], "ambiguous")
        self.assertEqual(first["findings"][0]["code"], "platform-session-primary-ambiguous")
        self.assertEqual(first["findings"][0]["source_references"], ["source:a", "source:b"])
        self.assertFalse(first["writes_performed"])
        event = json.loads((COORDINATION_FIXTURE_ROOT / "minimal-valid.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            appended = append_coordination_event(root, event, expected_revision=0)
            duplicate = append_coordination_event(root, event, expected_revision=0)
            self.assertTrue(appended["writes_performed"])
            self.assertTrue(duplicate["deduplicated"])
            self.assertFalse(duplicate["delivery_created"])
            self.assertEqual(load_coordination_inbox(root)["event_count"], 1)
            lease = acquire_focus_lease(
                root, lease_id="focus-fixture", turn_ref="turn-fixture", expected_revision=0,
                acquired_at="2026-09-03T12:00:00Z",
            )
            queued = plan_coordination_delivery([event], focus_active=True)
            self.assertEqual(queued["deliveries"][0]["disposition"], "queued-until-focus-release")
            with self.assertRaisesRegex(CoordinationEventError, "does not match"):
                release_focus_lease(root, lease_id="focus-fixture", turn_ref="turn-other", expected_revision=1)
            released = release_focus_lease(
                root, lease_id="focus-fixture", turn_ref="turn-fixture", expected_revision=1
            )
            self.assertIsNone(released["state"]["focus_lease"])
            acknowledged = acknowledge_coordination_delivery(
                root, event_id=event["event_id"], expected_revision=2
            )
            quiet = plan_coordination_delivery(
                [event], focus_active=False,
                acknowledged_event_ids=acknowledged["state"]["acknowledged_event_ids"],
            )
            self.assertEqual(quiet["deliveries"], [])

    def test_missing_archived_and_unavailable_are_explicit(self) -> None:
        missing = self._inspect([])
        self.assertEqual(missing["platform_channel_status"], "missing")
        self.assertEqual(missing["findings"][0]["code"], "execution-channel-missing")
        for filename, status in (("archived-channel.json", "archived"), ("unavailable-channel.json", "unavailable")):
            with self.subTest(status=status):
                value = _fixture(filename)
                report = self._inspect([value])
                self.assertEqual(report["platform_channel_status"], status)
                self.assertEqual(report["bindings"][0]["opaque_session_id"], value["opaque_session_id"])
                self.assertEqual(report["findings"][0]["code"], f"platform-session-{status}")
        binding = _fixture("minimal-valid.json")
        binding["adapter"] = "codex"
        replay = json.loads((COORDINATION_FIXTURE_ROOT / "codex-replay.json").read_text(encoding="utf-8"))
        result = _CODEX_RUNTIME.replay_fixture(binding, replay)
        self.assertEqual([item.get("unchanged") for item in result["results"][:2]], [False, True])
        self.assertEqual(result["results"][3]["event"]["event_type"], "platform-failed")
        self.assertEqual(result["results"][4]["event"]["event_type"], "platform-idle")
        self.assertFalse(result["results"][5]["supported"])
        self.assertEqual(result["task_actions_performed"], [])
        product_runtime = _CODEX_RUNTIME.CodexCoordinationRuntime(binding, plane="product-decision")
        focus_started = product_runtime.consume({
            "method": "turn/started",
            "params": {"threadId": binding["opaque_session_id"], "turn": {"id": "turn-fixture"}},
        }, occurred_at="2026-09-03T12:10:00Z")
        focus_completed = product_runtime.consume({
            "method": "turn/completed",
            "params": {"threadId": binding["opaque_session_id"], "turn": {"id": "turn-fixture"}},
        }, occurred_at="2026-09-03T12:11:00Z")
        self.assertEqual(focus_started["focus_action"]["action"], "acquire")
        self.assertEqual(focus_completed["focus_action"]["action"], "release")
        self.assertEqual(focus_started["focus_action"]["lease_id"], focus_completed["focus_action"]["lease_id"])
        self.assertEqual(focus_started["focus_action"]["turn_ref"], focus_completed["focus_action"]["turn_ref"])

    def test_stale_or_missing_source_evidence_never_claims_availability(self) -> None:
        stale = self._inspect([_fixture("stale-channel.json")])
        self.assertEqual(stale["platform_channel_status"], "stale")
        self.assertEqual(stale["findings"][0]["code"], "platform-session-observation-stale")
        absent = self._inspect([_fixture("minimal-valid.json")], source_evidence_present=False)
        self.assertEqual(absent["platform_channel_status"], "Unknown")
        self.assertEqual(absent["findings"][0]["code"], "platform-session-source-evidence-missing")
        binding = _fixture("minimal-valid.json")
        binding["adapter"] = "codex"
        runtime = _CODEX_RUNTIME.CodexCoordinationRuntime(binding)
        first = runtime.consume({
            "method": "thread/status/changed",
            "params": {"threadId": binding["opaque_session_id"], "status": {"type": "active"}},
        }, occurred_at="2026-09-03T12:00:00Z")
        reconnect = _CODEX_RUNTIME.CodexCoordinationRuntime(binding)
        reconnect.prime([first["event"]])
        unchanged = reconnect.consume({
            "method": "thread/status/changed",
            "params": {"threadId": binding["opaque_session_id"], "status": {"type": "active"}},
        }, occurred_at="2026-09-03T12:05:00Z")
        self.assertTrue(unchanged["unchanged"])
        self.assertIsNone(unchanged["event"])
        next_event = build_coordination_event(
            event_key=first["event"]["event_key"], revision=2,
            previous_event_sha256=coordination_event_sha256(first["event"]),
            workstream_id=first["event"]["workstream_id"], worktree_id=first["event"]["worktree_id"],
            binding_ref=first["event"]["binding_ref"], event_type="platform-failed",
            occurred_at="2026-09-03T12:06:00Z", source_references=("app-server:thread-status-changed",),
            facts={"platform_status": "failed"},
        )
        self.assertEqual(reconcile_coordination_transition(first["event"], next_event), next_event)

    def test_inspection_has_no_file_subprocess_network_or_input_mutation(self) -> None:
        bindings = [_fixture("minimal-valid.json")]
        original = copy.deepcopy(bindings)
        with (
            mock.patch.object(builtins, "open", side_effect=AssertionError("file access")),
            mock.patch.object(Path, "write_text", side_effect=AssertionError("file write")),
            mock.patch.object(Path, "write_bytes", side_effect=AssertionError("file write")),
            mock.patch.object(subprocess, "run", side_effect=AssertionError("subprocess")),
            mock.patch.object(subprocess, "Popen", side_effect=AssertionError("subprocess")),
            mock.patch.object(socket, "socket", side_effect=AssertionError("network")),
        ):
            report = self._inspect(bindings)
            event = json.loads((COORDINATION_FIXTURE_ROOT / "minimal-valid.json").read_text(encoding="utf-8"))
            delivery = plan_coordination_delivery([event], focus_active=False)
            initialization = _CODEX_RUNTIME.initialization_request()
        self.assertEqual(bindings, original)
        self.assertFalse(report["writes_performed"])
        self.assertFalse(report["subprocesses_performed"])
        self.assertFalse(report["network_performed"])
        self.assertEqual(delivery["deliveries"][0]["disposition"], "badge-inbox")
        self.assertFalse(delivery["deliveries"][0]["user_input"])
        self.assertFalse(delivery["deliveries"][0]["turn_steer"])
        opt_out = initialization["params"]["capabilities"]["optOutNotificationMethods"]
        self.assertIn("item/agentMessage/delta", opt_out)
        self.assertIn("turn/diff/updated", opt_out)
        self.assertFalse(initialization["params"]["capabilities"]["experimentalApi"])

    def test_bootstrap_and_existing_contracts_are_byte_identical(self) -> None:
        schema_root = CORE_SOURCE / "project_orrery_core" / "schema"
        expected = {
            "platform-session-binding-v1.json": "6510bfe56fa37f51425b1fe387ecfe16ce9f314ab09c9e4575ca139122a377b9",
            "collaboration-v1.json": "6f9fc7bcee7462fbd804cec5c06e79bec60b5d90ee5a71fd150ec8f5b58bb8d9",
            "candidate-freeze-receipt-v1.json": "a2afb1401d9a62c290cb2bfb03c024c2a338ca34f7f28577c02dcae25c4a3d33",
            "candidate-validation-receipt-v1.json": "b18e6072cdaf7e1386e74b5ca1f8dfe5ba97ba7ed805a1d6ecb19ffb22f979d5",
        }
        actual = {
            name: hashlib.sha256((schema_root / name).read_bytes()).hexdigest()
            for name in expected
        }
        self.assertEqual(actual, expected)
        schema_path = "packages/project-orrery-core/src/project_orrery_core/schema/coordination-event-v1.json"
        blob = subprocess.run(
            ["git", "-C", str(REPOSITORY_ROOT), "cat-file", "blob", f"HEAD:{schema_path}"],
            check=True, capture_output=True,
        ).stdout
        self.assertEqual(hashlib.sha256(blob).hexdigest(), "f68cd03eed312cd04d3d9591c9e0ae66ae8d372eadd740e196490359cd223eb6")

    @staticmethod
    def _inspect(bindings, **kwargs):  # type: ignore[no-untyped-def]
        return inspect_platform_session_bindings(
            bindings,
            workstream_id="W8.1-fixture",
            worktree_id="worktree:fixture-01",
            as_of="2026-09-02T16:04:00Z",
            maximum_age_seconds=300,
            **kwargs,
        )


if __name__ == "__main__":
    unittest.main()
