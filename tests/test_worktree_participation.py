from __future__ import annotations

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
CLI_SOURCE = REPOSITORY_ROOT / "packages" / "project-orrery-cli" / "src"
sys.path.insert(0, str(CORE_SOURCE))
sys.path.insert(0, str(CLI_SOURCE))

from project_orrery_cli.worktree import main as worktree_main  # noqa: E402
from project_orrery_core import collaboration as collaboration_module  # noqa: E402
from project_orrery_core.collaboration import (  # noqa: E402
    inspect_worktree_overlap,
    inspect_worktree_status,
    transition_workstream_session,
    write_workstream_session,
)
from project_orrery_core.schema import WORKTREE_PARTICIPATION_SCHEMA  # noqa: E402
from project_orrery_core.workstream_relations import load_legacy_session_projection  # noqa: E402
from project_orrery_core.worktree_participation import (  # noqa: E402
    CAPABILITIES,
    WorktreeParticipationError,
    declare_worktree_participation,
    inspect_all_worktree_participation,
    inspect_worktree_participation,
    normalize_worktree_participation_event,
    participation_event_sha256,
    transition_worktree_participation,
    validate_worktree_participation_event,
)
from tests.fixtures.collaboration.git_fixture import CollaborationGitFixture  # noqa: E402


def _valid_event() -> dict[str, object]:
    return {
        "schema_version": 1,
        "contract_type": "worktree-participation-event",
        "participation_id": "participant-1",
        "event_id": "event-1",
        "revision": 1,
        "previous_event_sha256": None,
        "recorded_at": "2026-09-02T20:00:00Z",
        "worktree_id": "local-fixture",
        "head_oid": "a" * 40,
        "branch": "refs/heads/codex/fixture",
        "dirty_fingerprint": "b" * 64,
        "participant_kind": "operational",
        "workstream_id": None,
        "workstream_role": None,
        "parent_workstream_id": None,
        "operational_role": "execution-coordination",
        "capabilities": list(CAPABILITIES),
        "participation_state": "active",
        "claim_state": "released",
        "visibility": "git-private-local-only",
        "writes_author_documents": False,
        "network_performed": False,
    }


class WorktreeParticipationTests(unittest.TestCase):
    def test_registered_schema_and_bootstrap_bytes_are_exact(self) -> None:
        from jsonschema import Draft202012Validator, FormatChecker

        Draft202012Validator.check_schema(WORKTREE_PARTICIPATION_SCHEMA)
        value = _valid_event()
        Draft202012Validator(WORKTREE_PARTICIPATION_SCHEMA, format_checker=FormatChecker()).validate(value)
        validate_worktree_participation_event(value)
        schema_relative = Path(
            "packages/project-orrery-core/src/project_orrery_core/schema/worktree-participation-v1.json"
        )
        schema_path = REPOSITORY_ROOT / schema_relative
        committed_bytes = subprocess.run(
            ["git", "cat-file", "blob", f"HEAD:{schema_relative.as_posix()}"],
            cwd=REPOSITORY_ROOT,
            check=True,
            stdout=subprocess.PIPE,
        ).stdout
        self.assertEqual(
            hashlib.sha256(committed_bytes).hexdigest(),
            "eac91a6a5a9462aad4e99d6085be96bcd94aaf9fd837e2f8d585f830471eb559",
        )
        working_bytes = schema_path.read_bytes()
        self.assertNotIn(b"\r", working_bytes.replace(b"\r\n", b""))
        self.assertEqual(
            working_bytes.replace(b"\r\n", b"\n"),
            committed_bytes.replace(b"\r\n", b"\n"),
        )

    def test_strict_cross_field_and_lifecycle_rejection_matrix(self) -> None:
        valid = _valid_event()
        cases: list[tuple[str, dict[str, object], str]] = []
        for field in valid:
            changed = copy.deepcopy(valid)
            del changed[field]
            cases.append((f"missing-{field}", changed, "missing required field"))
        changed = copy.deepcopy(valid); changed["prompt"] = "private"; cases.append(("unknown", changed, "forbidden field"))
        changed = copy.deepcopy(valid); changed["schema_version"] = 2; cases.append(("version", changed, "unsupported"))
        changed = copy.deepcopy(valid); changed["capabilities"] = ["claim-release"]; cases.append(("capability", changed, "exact supported"))
        changed = copy.deepcopy(valid); changed["workstream_id"] = "W8"; cases.append(("operational-workstream", changed, "cannot claim"))
        changed = copy.deepcopy(valid); changed["participation_state"] = "retired"; changed["claim_state"] = "active"; cases.append(("retired-active", changed, "released claims"))
        auxiliary = copy.deepcopy(valid)
        auxiliary.update({"participant_kind": "workstream", "workstream_id": "W8-AUX", "workstream_role": "auxiliary", "operational_role": None, "parent_workstream_id": None})
        cases.append(("missing-parent", auxiliary, "parent_workstream_id"))
        primary = copy.deepcopy(auxiliary); primary["workstream_role"] = "primary"; primary["parent_workstream_id"] = "W8"
        cases.append(("primary-parent", primary, "cannot have"))
        for label, value, message in cases:
            with self.subTest(label=label), self.assertRaisesRegex(WorktreeParticipationError, message):
                validate_worktree_participation_event(value)

    def test_normalization_and_hash_are_deterministic_without_input_mutation(self) -> None:
        value = _valid_event()
        original = copy.deepcopy(value)
        normalized = normalize_worktree_participation_event(value)
        self.assertEqual(value, original)
        self.assertEqual(normalized, normalize_worktree_participation_event(dict(reversed(list(value.items())))))
        self.assertEqual(participation_event_sha256(value), participation_event_sha256(normalized))

    def test_append_only_cas_dry_run_and_transition_round_trip(self) -> None:
        with CollaborationGitFixture() as fixture:
            root = fixture.worktree_b
            dry = declare_worktree_participation(
                root, participant_kind="operational", operational_role="execution-coordination",
                claim_state="released", recorded_at="2026-09-02T20:00:00Z", apply=False,
            )
            self.assertFalse(dry["writes_performed"])
            self.assertEqual(inspect_all_worktree_participation(root)["event_count"], 0)
            first = declare_worktree_participation(
                root, participant_kind="operational", operational_role="execution-coordination",
                claim_state="released", recorded_at="2026-09-02T20:00:00Z",
            )
            self.assertTrue(first["writes_performed"])
            with self.assertRaisesRegex(WorktreeParticipationError, "CAS revision"):
                declare_worktree_participation(
                    root, participant_kind="operational", operational_role="execution-coordination",
                    claim_state="released", expected_revision=0,
                )
            second = transition_worktree_participation(
                root, expected_revision=1, participation_state="retired",
                recorded_at="2026-09-02T20:01:00Z",
            )
            self.assertEqual(second["event"]["revision"], 2)
            self.assertEqual(second["event"]["previous_event_sha256"], first["event_sha256"])
            inspected = inspect_worktree_participation(root)
            self.assertEqual(inspected["status"], "current")
            self.assertEqual(inspected["participant_effect"], "operational-non-workstream")
            self.assertEqual(inspect_all_worktree_participation(root)["event_count"], 2)

    def test_clean_released_operational_is_not_unknown_but_drift_fails_closed(self) -> None:
        with CollaborationGitFixture() as fixture:
            write_workstream_session(
                fixture.worktree_a, workstream_id="W8-current", primary_subsystem_id="project-structure",
                expected_writes=["current-only.txt"], captured_at="2026-09-02T20:00:00Z",
            )
            declare_worktree_participation(
                fixture.worktree_b, participant_kind="operational", operational_role="product-decision",
                claim_state="released", recorded_at="2026-09-02T20:00:00Z",
            )
            clean = inspect_worktree_overlap(fixture.worktree_a)
            self.assertFalse(any(item["reason"] == "local-worktree-session-unavailable" for item in clean["unavailable_peers"]))
            self.assertIn("operational-non-workstream", {item["participant_effect"] for item in clean["participation_diagnostics"]})
            (fixture.worktree_b / "drift.txt").write_text("drift", encoding="utf-8")
            stale = inspect_worktree_overlap(fixture.worktree_a)
            self.assertIn("local-worktree-participation-unknown", {item["reason"] for item in stale["unavailable_peers"]})
            self.assertTrue(stale["review_ready_blocked"])

    def test_retired_auxiliary_requires_released_empty_inactive_and_folds_under_parent(self) -> None:
        with CollaborationGitFixture() as fixture:
            write_workstream_session(
                fixture.worktree_a, workstream_id="W8-parent", primary_subsystem_id="project-structure",
                expected_writes=["parent-only.txt"], captured_at="2026-09-02T20:00:00Z",
            )
            write_workstream_session(
                fixture.worktree_b, workstream_id="W8-aux", primary_subsystem_id="project-structure",
                expected_writes=[], captured_at="2026-09-02T20:00:00Z",
            )
            transition_workstream_session(
                fixture.worktree_b, reason="output consumed by parent", runtime_condition="offline",
                evidence_freshness="current", occurred_at="2026-09-02T20:01:00Z",
            )
            result = declare_worktree_participation(
                fixture.worktree_b, participant_kind="workstream", workstream_id="W8-aux",
                workstream_role="auxiliary", parent_workstream_id="W8-parent",
                participation_state="retired", claim_state="released", recorded_at="2026-09-02T20:02:00Z",
            )
            self.assertTrue(result["writes_performed"])
            inspected = inspect_worktree_participation(fixture.worktree_b)
            self.assertEqual(inspected["participant_effect"], "auxiliary-folded")

            write_workstream_session(
                fixture.worktree_a, workstream_id="W8-parent", primary_subsystem_id="project-structure",
                expected_writes=[], captured_at="2026-09-02T20:03:00Z",
            )
            transition_workstream_session(
                fixture.worktree_a, reason="parent implementation integrated", runtime_condition="offline",
                evidence_freshness="current", occurred_at="2026-09-02T20:04:00Z",
            )
            (fixture.repository / "integration-advanced.txt").write_text(
                "integration advanced after auxiliary retirement\n", encoding="utf-8"
            )
            fixture.git(fixture.repository, "add", "integration-advanced.txt")
            fixture.git(fixture.repository, "commit", "-m", "advance integration")
            stale_parent = inspect_worktree_status(fixture.worktree_a)
            self.assertEqual(stale_parent["session"]["stale_reasons"], ["integration-oid-changed"])
            stale_auxiliary = inspect_worktree_status(fixture.worktree_b)
            self.assertEqual(stale_auxiliary["session"]["state"], "stale")
            self.assertEqual(stale_auxiliary["session"]["stale_reasons"], ["integration-oid-changed"])
            inspected_after_integration = inspect_worktree_participation(fixture.worktree_b)
            self.assertEqual(inspected_after_integration["status"], "current")
            self.assertEqual(inspected_after_integration["participant_effect"], "auxiliary-folded")

            expected_status_reads = len(collaboration_module._worktree_records(fixture.worktree_a))
            with mock.patch.object(
                collaboration_module, "inspect_worktree_status", wraps=inspect_worktree_status
            ) as legacy_status_spy:
                projection = load_legacy_session_projection(
                    fixture.worktree_a,
                    additional_referenced_workstream_ids=["W8-aux"],
                    include_archived=False,
                )
            self.assertEqual(legacy_status_spy.call_count, expected_status_reads)
            self.assertNotIn("W8-aux", {node["workstream_id"] for node in projection["nodes"]})
            self.assertEqual(projection["auxiliary_sessions"][0]["parent_workstream_id"], "W8-parent")
            self.assertEqual(projection["records"], [])

            operational = fixture.root / "worktree-operational"
            unrelated = fixture.root / "worktree-unrelated-auxiliary"
            fixture.git(
                fixture.repository, "worktree", "add", "-b", "codex/fixture-operational",
                str(operational), "main",
            )
            fixture.git(
                fixture.repository, "worktree", "add", "-b", "codex/fixture-unrelated-auxiliary",
                str(unrelated), "main",
            )
            declare_worktree_participation(
                operational, participant_kind="operational", operational_role="execution-coordination",
                claim_state="released", recorded_at="2026-09-02T20:03:00Z",
            )
            write_workstream_session(
                unrelated, workstream_id="W8-unrelated-aux", primary_subsystem_id="project-structure",
                expected_writes=[], captured_at="2026-09-02T20:03:00Z",
            )
            transition_workstream_session(
                unrelated, reason="unrelated auxiliary retired", runtime_condition="offline",
                evidence_freshness="current", occurred_at="2026-09-02T20:04:00Z",
            )
            declare_worktree_participation(
                unrelated, participant_kind="workstream", workstream_id="W8-unrelated-aux",
                workstream_role="auxiliary", parent_workstream_id="W8-missing-parent",
                participation_state="retired", claim_state="released", recorded_at="2026-09-02T20:05:00Z",
            )
            (fixture.worktree_a / "parent-head-refresh.txt").write_text("new parent head\n", encoding="utf-8")
            self.assertEqual(inspect_worktree_status(fixture.worktree_a)["session"]["state"], "stale")

            with mock.patch.object(
                collaboration_module, "_worktree_records", wraps=collaboration_module._worktree_records
            ) as inventory_spy, mock.patch.object(
                collaboration_module, "inspect_worktree_status", wraps=inspect_worktree_status
            ) as status_spy:
                single_pass = inspect_worktree_overlap(fixture.worktree_a)

            self.assertEqual(inventory_spy.call_count, 1)
            inspected_paths = [Path(call.args[0]).resolve() for call in status_spy.call_args_list]
            self.assertEqual(len(inspected_paths), len(set(inspected_paths)))
            self.assertEqual(
                set(inspected_paths),
                {fixture.worktree_a.resolve(), fixture.worktree_b.resolve(), operational.resolve(), unrelated.resolve()},
            )
            diagnostics = {
                item["worktree_id"]: item for item in single_pass["participation_diagnostics"]
            }
            auxiliary_id = inspect_worktree_status(fixture.worktree_b)["identity"]["worktree_id"]
            operational_id = inspect_worktree_status(operational)["identity"]["worktree_id"]
            unrelated_id = inspect_worktree_status(unrelated)["identity"]["worktree_id"]
            self.assertEqual(diagnostics[auxiliary_id]["participant_effect"], "auxiliary-folded")
            self.assertEqual(diagnostics[operational_id]["participant_effect"], "operational-non-workstream")
            self.assertEqual(diagnostics[unrelated_id]["status"], "unknown")
            self.assertEqual(
                diagnostics[unrelated_id]["findings"][0]["code"], "auxiliary-parent-evidence-missing"
            )
            self.assertNotIn(
                operational_id,
                {scope["worktree_id"] for scope in single_pass["scopes"]},
            )
            self.assertIn(
                "local-worktree-participation-unknown",
                {item["reason"] for item in single_pass["unavailable_peers"]},
            )
            self.assertTrue(single_pass["review_ready_blocked"])

    def test_auxiliary_parent_missing_and_active_expected_writes_remain_unknown(self) -> None:
        with CollaborationGitFixture() as fixture:
            write_workstream_session(
                fixture.worktree_b, workstream_id="W8-aux", primary_subsystem_id="project-structure",
                expected_writes=["active.py"], captured_at="2026-09-02T20:00:00Z",
            )
            with self.assertRaisesRegex(WorktreeParticipationError, "empty active expected writes"):
                declare_worktree_participation(
                    fixture.worktree_b, participant_kind="workstream", workstream_id="W8-aux",
                    workstream_role="auxiliary", parent_workstream_id="missing-parent",
                    participation_state="retired", claim_state="released",
                )
            active = declare_worktree_participation(
                fixture.worktree_b, participant_kind="workstream", workstream_id="W8-aux",
                workstream_role="auxiliary", parent_workstream_id="missing-parent",
                participation_state="active", claim_state="active",
            )
            self.assertTrue(active["writes_performed"])
            inspected = inspect_worktree_participation(fixture.worktree_b)
            self.assertEqual(inspected["status"], "unknown")
            self.assertEqual(inspected["findings"][0]["code"], "auxiliary-parent-evidence-missing")

    def test_cli_dry_run_is_zero_network_and_does_not_write(self) -> None:
        with CollaborationGitFixture() as fixture, mock.patch.object(
            socket, "socket", side_effect=AssertionError("network socket opened")
        ):
            code = worktree_main([
                "participation", "declare", "--target", str(fixture.worktree_b),
                "--participant-kind", "operational", "--operational-role", "integration",
                "--claim-state", "released", "--dry-run", "--json",
            ])
            self.assertEqual(code, 0)
            self.assertEqual(inspect_all_worktree_participation(fixture.worktree_b)["event_count"], 0)


if __name__ == "__main__":
    unittest.main()
