from __future__ import annotations

import builtins
import copy
import hashlib
import json
import socket
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CORE_SOURCE = REPOSITORY_ROOT / "packages" / "project-orrery-core" / "src"
FIXTURE_ROOT = REPOSITORY_ROOT / "tests" / "fixtures" / "platform-session-binding" / "v1"
sys.path.insert(0, str(CORE_SOURCE))

from project_orrery_core.platform_session_binding import (  # noqa: E402
    PlatformSessionBindingError,
    inspect_platform_session_bindings,
    normalize_platform_session_binding,
    validate_platform_session_binding,
)
from project_orrery_core.schema import PLATFORM_SESSION_BINDING_SCHEMA  # noqa: E402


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

    def test_normalization_is_deterministic_and_does_not_mutate_input(self) -> None:
        value = _fixture("minimal-valid.json")
        original = copy.deepcopy(value)
        expected = normalize_platform_session_binding(value)
        self.assertEqual(value, original)
        self.assertEqual(expected["capabilities"], ["status", "open", "message"])
        self.assertEqual(expected["observed_at"], "2026-09-02T16:00:00Z")
        self.assertEqual(expected, normalize_platform_session_binding(dict(reversed(list(value.items())))))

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

    def test_candidate_frozen_binding_is_historical_not_active_ownership(self) -> None:
        report = self._inspect([_fixture("minimal-valid.json")], candidate_frozen=True)
        self.assertEqual(report["platform_channel_status"], "historical-bound")
        self.assertEqual([item["code"] for item in report["findings"]], ["platform-session-historical-binding"])
        self.assertFalse(report["active_write_owner_inferred"])

    def test_duplicate_primary_active_is_stably_ambiguous(self) -> None:
        bindings = _fixture("duplicate-primary-active.json")
        first = self._inspect(bindings, source_references=("source:b", "source:a"))
        second = self._inspect(reversed(bindings), source_references=("source:a", "source:b"))
        self.assertEqual(first, second)
        self.assertEqual(first["platform_channel_status"], "ambiguous")
        self.assertEqual(first["findings"][0]["code"], "platform-session-primary-ambiguous")
        self.assertEqual(first["findings"][0]["source_references"], ["source:a", "source:b"])
        self.assertFalse(first["writes_performed"])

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

    def test_stale_or_missing_source_evidence_never_claims_availability(self) -> None:
        stale = self._inspect([_fixture("stale-channel.json")])
        self.assertEqual(stale["platform_channel_status"], "stale")
        self.assertEqual(stale["findings"][0]["code"], "platform-session-observation-stale")
        absent = self._inspect([_fixture("minimal-valid.json")], source_evidence_present=False)
        self.assertEqual(absent["platform_channel_status"], "Unknown")
        self.assertEqual(absent["findings"][0]["code"], "platform-session-source-evidence-missing")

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
        self.assertEqual(bindings, original)
        self.assertFalse(report["writes_performed"])
        self.assertFalse(report["subprocesses_performed"])
        self.assertFalse(report["network_performed"])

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
