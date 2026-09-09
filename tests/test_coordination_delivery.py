from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CORE_SOURCE = REPOSITORY_ROOT / "packages" / "project-orrery-core" / "src"
CLI_SOURCE = REPOSITORY_ROOT / "packages" / "project-orrery-cli" / "src"
for source in (str(CORE_SOURCE), str(CLI_SOURCE)):
    if source not in sys.path:
        sys.path.insert(0, source)

from project_orrery_core.coordination_delivery import (  # noqa: E402
    CoordinationDeliveryError,
    append_coordination_delivery,
    build_coordination_delivery,
    execute_fixture_delivery_attempt,
    load_coordination_deliveries,
    mark_interrupted_attempt_unknown,
    normalize_coordination_delivery,
    queue_coordination_delivery,
    validate_coordination_delivery,
)
from project_orrery_core import coordination_delivery as delivery  # noqa: E402
from project_orrery_core.coordination_events import (  # noqa: E402
    CoordinationEventError,
    acknowledge_coordination_delivery,
    append_coordination_event,
    build_coordination_event,
    coordination_event_sha256,
)


FIXTURE = json.loads(
    (REPOSITORY_ROOT / "tests" / "fixtures" / "coordination-delivery" / "adapter-results.json").read_text(
        encoding="utf-8"
    )
)


class CoordinationDeliveryTests(unittest.TestCase):
    def test_required_identifiers_and_version_reject_schema_invalid_values(self):
        for field, invalid in [(name, None) for name in (
                "item_key", "workstream_id", "event_key", "route_target")]+[("schema_version", True)]:
            with self.subTest(field=field):
                record = self._build()
                record[field] = invalid
                record["record_id"] = "delivery-record-" + hashlib.sha256(
                    delivery._canonical(delivery._record_id_seed(record))).hexdigest()[:24]
                record["record_sha256"] = delivery.coordination_delivery_sha256(record)
                with self.assertRaises(CoordinationDeliveryError):
                    validate_coordination_delivery(record)

    def test_sender_send_then_throw_persists_unknown_and_rejects_retry(self):
        self._queue()
        sent = []
        def sender(request):
            sent.append(dict(request))
            raise RuntimeError("fixture exception after send")
        sender.orrery_fixture_sender = True
        result = execute_fixture_delivery_attempt(
            self.root, item_key="fixture.delivery", expected_revision=1, attempt_id="attempt-one",
            recorded_at="2026-09-08T00:02:00Z", completed_at="2026-09-08T00:03:00Z", sender=sender)
        self.assertEqual(result["result"]["record"]["action"], "delivery-unknown")
        self.assertEqual(result["result"]["record"]["failure_code"], "outcome-unknown")
        stored = load_coordination_deliveries(self.root)
        self.assertEqual(stored["current_records"][0]["action"], "delivery-unknown")
        with self.assertRaisesRegex(CoordinationDeliveryError, "resolved before retry"):
            execute_fixture_delivery_attempt(
                self.root, item_key="fixture.delivery", expected_revision=3, attempt_id="attempt-two",
                recorded_at="2026-09-08T00:04:00Z", completed_at="2026-09-08T00:05:00Z", sender=sender)
        self.assertEqual(len(sent), 1)

    def test_storage_enumeration_is_bounded_and_rejects_illegal_depth(self):
        root = self.root / "bounded-delivery"
        item = root / ("a" * 64)
        item.mkdir(parents=True)
        for revision in range(1, 5):
            (item / f"{revision:08d}-delivery-record-{'a' * 24}.json").touch()
        visited = []
        original = delivery._unsafe
        def checked(path):
            if path.suffix == ".json":
                visited.append(path)
            return original(path)
        with patch.object(delivery, "MAX_DELIVERY_RECORDS", 2), patch.object(delivery, "_unsafe", checked):
            with self.assertRaisesRegex(CoordinationDeliveryError, "record count"):
                delivery._read_histories(root)
        self.assertEqual(len(visited), 3)
        nested_root = self.root / "nested-delivery"
        (nested_root / ("b" * 64) / "unexpected" / "deeper").mkdir(parents=True)
        with self.assertRaisesRegex(CoordinationDeliveryError, "invalid depth"):
            delivery._read_histories(nested_root)
        with patch.object(delivery, "MAX_DELIVERY_ITEMS", 0):
            with self.assertRaisesRegex(CoordinationDeliveryError, "item count"):
                delivery._read_histories(root)
        temporary_root = self.root / "temporary-delivery"
        temporary_item = temporary_root / ("d" * 64)
        temporary_item.mkdir(parents=True)
        for process in range(4):
            (temporary_item / f".delivery-record-{'a' * 24}.{process}.tmp").touch()
        with patch.object(delivery, "MAX_DELIVERY_RECORDS", 0), patch.object(delivery, "MAX_DELIVERY_ITEMS", 1):
            with self.assertRaisesRegex(CoordinationDeliveryError, "entry count"):
                delivery._read_histories(temporary_root)

    def test_storage_rejects_unsafe_ancestors_items_and_lock_directories(self):
        root = self.root / "unsafe-delivery"
        item = root / ("c" * 64)
        locks = root / ".locks"
        item.mkdir(parents=True)
        locks.mkdir()
        original_lstat = Path.lstat
        for unsafe in (root.parent, root, item, locks):
            with self.subTest(unsafe=unsafe):
                def marked(path, *args, **kwargs):
                    result = original_lstat(path, *args, **kwargs)
                    if path == unsafe:
                        from types import SimpleNamespace
                        return SimpleNamespace(st_mode=result.st_mode, st_file_attributes=1024)
                    return result
                with patch.object(Path, "lstat", marked), patch.object(delivery.stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024, create=True):
                    with self.assertRaisesRegex(CoordinationDeliveryError, "unsafe"):
                        delivery._read_histories(root)

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self._git("init", "-q")
        self._git("config", "user.email", "fixture@example.invalid")
        self._git("config", "user.name", "Fixture")
        self._git("commit", "--allow-empty", "-m", "fixture", "-q")
        self.event = self._event(revision=1, previous=None, occurred_at="2026-09-08T00:00:00Z")
        append_coordination_event(self.root, self.event, expected_revision=0)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def _git(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(self.root), *arguments], check=True, capture_output=True, text=True,
            encoding="utf-8", errors="replace",
        )

    def _event(self, *, revision: int, previous: str | None, occurred_at: str):
        return build_coordination_event(
            event_key="delivery.fixture", revision=revision, previous_event_sha256=previous,
            workstream_id="W8.4-event-driven-execution-coordination", worktree_id="fixture-worktree",
            binding_ref="b" * 64, event_type="validation-passed", occurred_at=occurred_at,
            source_references=["docs/validation/fixture.md"], facts={"validation_status": "passed"},
        )

    def _build(
        self, *, item_key: str = "fixture.delivery", revision: int = 1,
        previous_record_sha256: str | None = None, event=None, action: str = "queued",
        route_target: str = "product-entry", attempt_id: str | None = None,
        receipt_ref: str | None = None, failure_code: str | None = None,
        recorded_at: str = "2026-09-08T00:01:00Z",
        source_event_id: str | None = None, source_event_sha256: str | None = None,
    ):
        source = event or self.event
        return build_coordination_delivery(
            item_key=item_key, revision=revision, previous_record_sha256=previous_record_sha256,
            source_event_id=source_event_id or source["event_id"], source_event_revision=source["revision"],
            source_event_sha256=source_event_sha256 or coordination_event_sha256(source), workstream_id=source["workstream_id"],
            event_key=source["event_key"], route_target=route_target, action=action,
            attempt_id=attempt_id, receipt_ref=receipt_ref, failure_code=failure_code,
            recorded_at=recorded_at,
        )

    def _queue(self, item_key: str = "fixture.delivery"):
        record = self._build(item_key=item_key)
        append_coordination_delivery(self.root, record, expected_revision=0)
        return record

    @staticmethod
    def _sender(outcome: str, calls: list[dict] | None = None):
        def sender(request):
            if calls is not None:
                calls.append(dict(request))
            return FIXTURE[outcome]

        sender.orrery_fixture_sender = True
        return sender

    def test_schema_normalization_hash_and_private_identifier_rejection(self) -> None:
        record = self._build()
        self.assertEqual(normalize_coordination_delivery(record), record)
        validate_coordination_delivery(record)
        mutated = copy.deepcopy(record)
        mutated["route_target"] = "C:\\private\\target"
        with self.assertRaisesRegex(CoordinationDeliveryError, "opaque local identifier"):
            validate_coordination_delivery(mutated)
        mutated = copy.deepcopy(record)
        mutated["record_sha256"] = "0" * 64
        with self.assertRaisesRegex(CoordinationDeliveryError, "canonical record bytes"):
            validate_coordination_delivery(mutated)
        mutated = copy.deepcopy(record)
        mutated["record_id"] = "delivery-record-aaaaaaaaaaaaaaaaaaaaaaaa"
        mutated["record_sha256"] = self._rehash(mutated)
        with self.assertRaisesRegex(CoordinationDeliveryError, "canonical record identity"):
            validate_coordination_delivery(mutated)

    def test_ack_requires_an_event_that_exists_in_the_inbox(self) -> None:
        with self.assertRaisesRegex(CoordinationEventError, "does not exist"):
            acknowledge_coordination_delivery(
                self.root, event_id="coord-event-aaaaaaaaaaaaaaaaaaaaaaaa", expected_revision=0,
            )
        result = acknowledge_coordination_delivery(
            self.root, event_id=self.event["event_id"], expected_revision=0,
        )
        self.assertEqual(result["state"]["acknowledged_event_ids"], [self.event["event_id"]])
        self.assertFalse(result["model_calls_performed"])

    def test_source_event_identity_and_hash_are_verified(self) -> None:
        missing = self._build(source_event_id="coord-event-aaaaaaaaaaaaaaaaaaaaaaaa")
        with self.assertRaisesRegex(CoordinationDeliveryError, "does not exist"):
            append_coordination_delivery(self.root, missing, expected_revision=0)
        drift = self._build(source_event_sha256="a" * 64)
        with self.assertRaisesRegex(CoordinationDeliveryError, "identity or hash"):
            append_coordination_delivery(self.root, drift, expected_revision=0)

    def test_append_is_cas_ordered_and_exact_replay_is_idempotent(self) -> None:
        queued = self._queue()
        replay = append_coordination_delivery(self.root, queued, expected_revision=0)
        self.assertTrue(replay["deduplicated"])
        divergent = self._build(recorded_at="2026-09-08T00:01:01Z")
        with self.assertRaisesRegex(CoordinationDeliveryError, "different record"):
            append_coordination_delivery(self.root, divergent, expected_revision=0)
        skipped = self._build(
            revision=3, previous_record_sha256=queued["record_sha256"], action="attempt-started",
            attempt_id="attempt-skipped", recorded_at="2026-09-08T00:02:00Z",
        )
        with self.assertRaisesRegex(CoordinationDeliveryError, "CAS revision mismatch"):
            append_coordination_delivery(self.root, skipped, expected_revision=2)

    def test_route_is_fixed_for_the_item_chain(self) -> None:
        queued = self._queue()
        changed = self._build(
            revision=2, previous_record_sha256=queued["record_sha256"], action="attempt-started",
            attempt_id="attempt-route", route_target="another-entry", recorded_at="2026-09-08T00:02:00Z",
        )
        with self.assertRaisesRegex(CoordinationDeliveryError, "another routing identity"):
            append_coordination_delivery(self.root, changed, expected_revision=1)

    def test_new_event_version_preserves_superseded_history(self) -> None:
        queued = self._queue()
        event2 = self._event(
            revision=2, previous=coordination_event_sha256(self.event), occurred_at="2026-09-08T00:03:00Z",
        )
        append_coordination_event(self.root, event2, expected_revision=1)
        update = queue_coordination_delivery(
            self.root, item_key="fixture.delivery", source_event_id=event2["event_id"],
            route_target="product-entry", expected_revision=1, recorded_at="2026-09-08T00:04:00Z",
        )
        self.assertEqual(len(update["records"]), 2)
        inspection = load_coordination_deliveries(self.root)
        self.assertEqual([item["action"] for item in inspection["histories"][0]["records"]], [
            "queued", "superseded", "queued",
        ])
        self.assertEqual(inspection["current_records"][0]["source_event_revision"], 2)

    def test_fixture_sender_persists_success_failure_and_unknown(self) -> None:
        self._queue("fixture.unmarked")
        with self.assertRaisesRegex(CoordinationDeliveryError, "explicitly marked fixture"):
            execute_fixture_delivery_attempt(
                self.root, item_key="fixture.unmarked", expected_revision=1, attempt_id="attempt-unmarked",
                recorded_at="2026-09-08T00:09:00Z", completed_at="2026-09-08T00:09:01Z",
                sender=lambda _: FIXTURE["delivered"],
            )
        expected_actions = {"delivered": "delivered", "failed": "failed", "unknown": "delivery-unknown"}
        for index, outcome in enumerate(("delivered", "failed", "unknown"), 1):
            item_key = f"fixture.{outcome}"
            self._queue(item_key)
            calls = []

            def sender(request, value=outcome):
                calls.append(dict(request))
                return FIXTURE[value]

            sender.orrery_fixture_sender = True

            result = execute_fixture_delivery_attempt(
                self.root, item_key=item_key, expected_revision=1, attempt_id=f"attempt-{index}",
                recorded_at=f"2026-09-08T00:1{index}:00Z", completed_at=f"2026-09-08T00:1{index}:01Z",
                sender=sender,
            )
            self.assertEqual(result["result"]["record"]["action"], expected_actions[outcome])
            self.assertEqual(len(calls), 1)
            self.assertEqual(set(calls[0]), {
                "source_event_id", "source_event_revision", "source_event_sha256", "workstream_id",
                "event_key", "route_target", "attempt_id",
            })
            self.assertFalse(result["acceptance_written"])
            self.assertFalse(result["network_performed"])
        retried = execute_fixture_delivery_attempt(
            self.root, item_key="fixture.failed", expected_revision=3, attempt_id="attempt-retry-success",
            recorded_at="2026-09-08T00:19:00Z", completed_at="2026-09-08T00:19:01Z",
            sender=self._sender("delivered"),
        )
        self.assertEqual(retried["result"]["record"]["action"], "delivered")

    def test_unknown_outcome_is_not_blindly_retried(self) -> None:
        self._queue()
        execute_fixture_delivery_attempt(
            self.root, item_key="fixture.delivery", expected_revision=1, attempt_id="attempt-unknown",
            recorded_at="2026-09-08T00:10:00Z", completed_at="2026-09-08T00:10:01Z",
            sender=self._sender("unknown"),
        )
        calls = []
        with self.assertRaisesRegex(CoordinationDeliveryError, "must be resolved"):
            execute_fixture_delivery_attempt(
                self.root, item_key="fixture.delivery", expected_revision=3, attempt_id="attempt-retry",
                recorded_at="2026-09-08T00:11:00Z", completed_at="2026-09-08T00:11:01Z",
                sender=self._sender("delivered", calls),
            )
        self.assertEqual(calls, [])
        self._queue("fixture.bounded-retry")
        revision = 1
        for index in range(16):
            execute_fixture_delivery_attempt(
                self.root, item_key="fixture.bounded-retry", expected_revision=revision,
                attempt_id=f"attempt-bounded-{index}", recorded_at=f"2026-09-08T00:40:{index:02d}Z",
                completed_at=f"2026-09-08T00:41:{index:02d}Z", sender=self._sender("failed"),
            )
            revision += 2
        with self.assertRaisesRegex(CoordinationDeliveryError, "attempt limit"):
            execute_fixture_delivery_attempt(
                self.root, item_key="fixture.bounded-retry", expected_revision=revision,
                attempt_id="attempt-bounded-overflow", recorded_at="2026-09-08T00:42:00Z",
                completed_at="2026-09-08T00:42:01Z", sender=self._sender("delivered"),
            )

    def test_interrupted_attempt_is_durable_and_recovers_as_unknown(self) -> None:
        queued = self._queue()
        started = self._build(
            revision=2, previous_record_sha256=queued["record_sha256"], action="attempt-started",
            attempt_id="attempt-crash", recorded_at="2026-09-08T00:20:00Z",
        )
        append_coordination_delivery(self.root, started, expected_revision=1)
        self.assertEqual(load_coordination_deliveries(self.root)["current_records"][0]["action"], "attempt-started")
        recovered = mark_interrupted_attempt_unknown(
            self.root, item_key="fixture.delivery", expected_revision=2, recorded_at="2026-09-08T00:21:00Z",
        )
        self.assertEqual(recovered["record"]["action"], "delivery-unknown")
        self.assertEqual(load_coordination_deliveries(self.root)["record_count"], 3)

    def test_viewed_is_recorded_without_acceptance_or_closure(self) -> None:
        self._queue()
        delivered = execute_fixture_delivery_attempt(
            self.root, item_key="fixture.delivery", expected_revision=1, attempt_id="attempt-view",
            recorded_at="2026-09-08T00:30:00Z", completed_at="2026-09-08T00:30:01Z",
            sender=self._sender("delivered"),
        )["result"]["record"]
        viewed = self._build(
            revision=4, previous_record_sha256=delivered["record_sha256"], action="viewed",
            attempt_id="attempt-view", receipt_ref="fixture-view-001", recorded_at="2026-09-08T00:31:00Z",
        )
        result = append_coordination_delivery(self.root, viewed, expected_revision=3)
        self.assertFalse(result["acceptance_written"])
        inspection = load_coordination_deliveries(self.root)
        self.assertEqual(inspection["current_records"][0]["action"], "viewed")
        self.assertNotIn("accepted", inspection["current_records"][0])
        self.assertNotIn("closed", inspection["current_records"][0])

    def test_standalone_cli_validates_dry_runs_and_inspects(self) -> None:
        record = self._build()
        record_path = self.root / "delivery-input.json"
        record_path.write_text(json.dumps(record), encoding="utf-8")
        environment = {**os.environ, "PYTHONPATH": os.pathsep.join((str(CORE_SOURCE), str(CLI_SOURCE)))}
        validated = subprocess.run(
            [sys.executable, "-X", "utf8", "-m", "project_orrery_cli.delivery", "validate",
             str(record_path), "--json"], check=True, capture_output=True, text=True,
            encoding="utf-8", errors="replace", env=environment,
        )
        self.assertTrue(json.loads(validated.stdout)["data"]["valid"])
        dry_run = subprocess.run(
            [sys.executable, "-X", "utf8", "-m", "project_orrery_cli.delivery", "append",
             "--target", str(self.root), str(record_path), "--expected-revision", "0", "--dry-run", "--json"],
            check=True, capture_output=True, text=True, encoding="utf-8", errors="replace", env=environment,
        )
        self.assertFalse(json.loads(dry_run.stdout)["data"]["writes_performed"])
        inspected = subprocess.run(
            [sys.executable, "-X", "utf8", "-m", "project_orrery_cli.delivery", "inspect",
             "--target", str(self.root), "--json"], check=True, capture_output=True, text=True,
            encoding="utf-8", errors="replace", env=environment,
        )
        self.assertEqual(json.loads(inspected.stdout)["data"]["record_count"], 0)

    @staticmethod
    def _rehash(record):
        from project_orrery_core.coordination_delivery import coordination_delivery_sha256
        return coordination_delivery_sha256(record)


if __name__ == "__main__":
    unittest.main()
