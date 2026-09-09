from __future__ import annotations

import base64
import copy
import datetime as dt
import errno
import json
import multiprocessing
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
for package in ("core", "cli", "observatory"):
    sys.path.insert(0, str(ROOT / "packages" / f"project-orrery-{package}" / "src"))

from project_orrery_core.exclusive_resource_ownership import (
    Gateway, FixtureContext, GatewayError, canonical, decode_json, digest, hash_value, new_id, now, record, validate,
)
from project_orrery_core.exclusive_resource_platform import domain_lock, snapshot, PlatformUnsupported
from project_orrery_core import exclusive_resource_ownership as ownership, exclusive_resource_platform as platform
from project_orrery_core.collaboration import (
    inspect_worktree_identity, load_collaboration_config, evaluate_scope_expansion,
)


class Fixture:
    """Retain tiny isolated evidence roots; never remove a user worktree."""
    def __init__(self):
        self.boundary = Path(tempfile.mkdtemp(prefix="orrery-exclusive-fixture-"))
        self.root = self.boundary / "repository"
        self.root.mkdir()
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        (self.root / ".project-orrery.json").write_text(json.dumps({
            "name": "project-orrery", "manifest_format": 1,
            "collaboration": {"exclusive_resources": [
                {"resource_id": "schema-migration", "path_patterns": ["schema/**"]}
            ]},
        }) + "\n")
        (self.root / "docs").mkdir()
        (self.root / "docs" / "approval.md").write_text("Fixture-only approved boundary.\n")
        (self.root / "schema").mkdir()
        (self.root / "schema" / "existing.json").write_text('{}\n')
        self.git("add", ".")
        self.git("commit", "-m", "fixture authority")
        identity = inspect_worktree_identity(self.root, load_collaboration_config(self.root))
        self.owner = {"member_id": "fixture-member", "workstream_id": "fixture-task", "host_id": "fixture-host",
                      "worktree_id": identity["worktree_id"], "branch": identity["branch"], "execution_instance_id": "fixture-instance"}
        self.authority = {"commit_oid": identity["head"], "documents": [{"path": "docs/approval.md",
                          "blob_oid": self.git("rev-parse", "HEAD:docs/approval.md"),
                          "content_sha256": digest(self.git_bytes("show", "HEAD:docs/approval.md"))}],
                          "approved_boundary_sha256": digest(b"fixture-boundary")}
        self.resources = {"resource_ids": ["schema-migration"], "files": [
            {"path": "schema/existing.json", "operations": ["update"]},
            {"path": "schema/new.json", "operations": ["create", "update"]}],
            "resource_map_sha256": hash_value([dict(v) for v in load_collaboration_config(self.root).exclusive_resources])}
        self.findings = []
        self.unknown = []
        self.current = True
        self.mode = "personal"
        self.release_ready = False
        self.context = FixtureContext(self.boundary, self.observe)
        self.gateway = Gateway(self.root, fixture=self.context)

    def git_bytes(self, *args):
        result = subprocess.run(["git", "-C", str(self.root), *args], capture_output=True,
                                env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1"},
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if result.returncode:
            raise AssertionError(result.stderr.decode(errors="replace"))
        return result.stdout

    def git(self, *args):
        return self.git_bytes(*args).decode().strip()

    def observe(self):
        actual = inspect_worktree_identity(self.root, load_collaboration_config(self.root))
        observation = {"head_oid": actual["head"], "integration_oid": actual["integration_oid"],
                       "scope_revision": 1, "scope_fingerprint": hash_value({"head": actual["head"], "dirty": actual["dirty_fingerprint"]}),
                       "participation_id": "fixture-participation", "participation_revision": 1,
                       "participation_sha256": digest(b"explicit fixture participation input"),
                       "dirty_fingerprint": actual["dirty_fingerprint"]}
        # Consume the unchanged Core scope evaluator. Fixture participation is explicit
        # test evidence, not a claimed real-project registration or full peer inventory.
        scope = evaluate_scope_expansion({"path_entries": [{"exclusive_resource_ids": ["schema-migration"]}]}, {}, self.findings)
        return {"mode": self.mode, "current": self.current, "owner_binding": copy.deepcopy(self.owner),
                "authority": copy.deepcopy(self.authority), "resource_scope": copy.deepcopy(self.resources),
                "observation": observation, "findings": copy.deepcopy(self.findings), "unavailable_peers": self.unknown,
                "release_ready": self.release_ready,
                "scope_decision": {k: scope[k] for k in ("level", "allowed", "reason")}}

    def request(self):
        value = record("request", request_id=new_id("request"), coordinator_id=self.gateway.coordinator,
                       owner_binding=self.owner, authority=self.authority, resource_scope=self.resources,
                       observation=self.observe()["observation"], requested_at=now(),
                       expires_at=(dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)).isoformat(),
                       max_lease_seconds=600, request_sha256="0" * 64)
        value["request_sha256"] = hash_value(value, "request_sha256")
        return copy.deepcopy(value)

    def confirmation(self, request):
        # Deliberately explicit fixture-only service context. It cannot authenticate
        # a real person and is never loaded from CLI/request JSON.
        return {"capability": self.gateway._confirm_capability, "session_hash": digest(b"fixture-session"),
                "challenge_hash": digest(b"fixture-challenge"), "expires_at": request["expires_at"],
                "action": "approve", "subject_id": request["request_id"], "subject_sha256": request["request_sha256"]}

    def ready(self):
        request = self.request()
        self.gateway.submit_request(request)
        grant = self.gateway.approve(request["request_id"], context=self.confirmation(request))
        claim = self.gateway.acquire(grant["grant_id"], lease_seconds=300)
        return request, grant, claim

    def apply_request(self, claim, *, path="schema/new.json", content=b'{"fixture":true}\n'):
        old = snapshot(self.root, path)["hash"]
        return record("apply-request", operation_id=new_id("operation"), coordinator_id=self.gateway.coordinator,
                      claim_id=claim["claim_id"], expected_claim_revision=claim["revision"], claim_epoch=claim["epoch"],
                      store_generation=claim["store_generation"], path=path, action="create" if old is None else "update",
                      expected_old_sha256=old, new_content_base64=base64.b64encode(content).decode(),
                      new_content_sha256=digest(content), content_size_bytes=len(content), submitted_at=now())

    def transition(self, claim, action="revalidate"):
        return record("claim-transition", transition_id=new_id("transition"), coordinator_id=self.gateway.coordinator,
                      claim_id=claim["claim_id"], expected_revision=claim["revision"], expected_epoch=claim["epoch"],
                      store_generation=claim["store_generation"], action=action, observation=self.observe()["observation"],
                      requested_lease_expires_at=None, successor_grant_id=None, successor_claim_id=None,
                      confirmation_id=None, reason="Fixture transition", recorded_at=now())


def hold_lock(path, ready, release):
    with domain_lock(Path(path)):
        ready.set()
        release.wait(10)


def crash_apply(fixture, request):
    fixture.gateway.apply(request, fault=lambda point: os._exit(17) if point == "applied" else None)


def racing_claim(fixture, grant_id, start, result):
    start.wait(10)
    try:
        result.put(("acquired", fixture.gateway.acquire(grant_id, lease_seconds=60)["claim_id"]))
    except (ValueError, OSError) as exc:
        result.put(("blocked", str(exc).split(":")[0]))


class ExclusiveOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()

    def test_default_off_and_fixture_boundary(self):
        gateway = Gateway(self.fx.root)
        with self.assertRaisesRegex(GatewayError, "default-off"):
            gateway.inspect()
        with self.assertRaisesRegex(GatewayError, "fixture"):
            Gateway(ROOT, fixture=self.fx.context)

    def test_create_update_and_original_scope_stays_l3(self):
        _, _, claim = self.fx.ready()
        receipt = self.fx.gateway.apply(self.fx.apply_request(claim))
        self.assertTrue(receipt["writes_performed"])
        self.assertFalse(receipt["scope_decision"]["allowed"])
        self.assertEqual(receipt["scope_decision"]["level"], "l3")
        claim = self.fx.gateway.transition(self.fx.transition(claim))
        receipt = self.fx.gateway.apply(self.fx.apply_request(claim, path="schema/existing.json"))
        self.assertTrue(receipt["writes_performed"])

    def test_strict_input_and_hash(self):
        request = self.fx.request()
        for change in ({"schema_version": 2}, {"owner": True}, {"request_sha256": "0" * 64}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.fx.gateway.submit_request({**request, **change})
        for payload in (b'{"a":1,"a":2}', b'{"a":NaN}', b'[' * 40 + b'0' + b']' * 40):
            with self.assertRaises(ValueError):
                decode_json(payload)

    def test_forged_confirmation_and_cross_request(self):
        request = self.fx.request()
        self.fx.gateway.submit_request(request)
        for context in ({"actor": "human"}, {**self.fx.confirmation(request), "subject_id": "another"}):
            with self.assertRaisesRegex(GatewayError, "confirmation-invalid"):
                self.fx.gateway.approve(request["request_id"], context=context)
        self.assertFalse(any(v["contract_type"].endswith("-grant") for v in self.fx.gateway.inspect()["entities"]))

    def test_two_grants_same_resource_conflict(self):
        _, _, _ = self.fx.ready()
        request = self.fx.request()
        self.fx.gateway.submit_request(request)
        grant = self.fx.gateway.approve(request["request_id"], context=self.fx.confirmation(request))
        with self.assertRaisesRegex(GatewayError, "claim-conflict"):
            self.fx.gateway.acquire(grant["grant_id"], lease_seconds=30)

    def test_peer_unknown_and_direct_conflict(self):
        _, _, claim = self.fx.ready()
        apply = self.fx.apply_request(claim)
        self.fx.unknown = ["offline-peer"]
        with self.assertRaisesRegex(GatewayError, "peer-conflict"):
            self.fx.gateway.apply(apply)
        self.fx.unknown = []
        self.fx.findings = [{"kind": "direct", "severity": "l3", "disposition": "open"}]
        with self.assertRaisesRegex(GatewayError, "peer-conflict"):
            self.fx.gateway.apply(apply)
        self.assertFalse((self.fx.root / "schema/new.json").exists())

    def test_epoch_content_and_authority_drift(self):
        _, _, claim = self.fx.ready()
        apply = self.fx.apply_request(claim)
        for changed in ({"claim_epoch": claim["epoch"] + 1}, {"new_content_sha256": "0" * 64}):
            with self.assertRaises(ValueError):
                self.fx.gateway.apply({**apply, **changed})
        self.fx.authority["approved_boundary_sha256"] = "f" * 64
        with self.assertRaisesRegex(GatewayError, "grant-invalid"):
            self.fx.gateway.apply(apply)

    def test_replay_never_rewrites(self):
        _, _, claim = self.fx.ready()
        apply = self.fx.apply_request(claim)
        self.fx.gateway.apply(apply)
        receipt = self.fx.gateway.apply(apply)
        self.assertFalse(receipt["writes_performed"])
        self.assertEqual(receipt["reason_code"], "replayed-result")
        with self.assertRaisesRegex(GatewayError, "replay mismatch"):
            self.fx.gateway.apply({**apply, "submitted_at": now()})

    def test_revoke_blocks_without_reverting_result(self):
        request, grant, claim = self.fx.ready()
        apply = self.fx.apply_request(claim)
        self.fx.gateway.apply(apply)
        context = {**self.fx.confirmation(request), "action": "revoke", "subject_id": grant["grant_id"],
                   "subject_sha256": hash_value({"grant_id": grant["grant_id"], "revision": 1, "reason": "Fixture revoke"})}
        self.fx.gateway.revoke(grant["grant_id"], context=context, reason="Fixture revoke")
        with self.assertRaisesRegex(GatewayError, "grant-invalid"):
            self.fx.gateway.apply(apply)
        self.assertTrue((self.fx.root / "schema/new.json").exists())

    def test_prepared_crash_recovery_old_and_new(self):
        _, _, claim = self.fx.ready()
        request = self.fx.apply_request(claim)
        class Crash(BaseException):
            pass
        def crash(point):
            if point == "prepared":
                raise Crash()
        with self.assertRaises(Crash):
            self.fx.gateway.apply(request, fault=crash)
        with self.assertRaisesRegex(GatewayError, "recovery-required"):
            self.fx.gateway.apply(request)
        recovered = self.fx.gateway.recover(request["operation_id"])
        self.assertEqual(recovered["outcome"], "observed-not-applied")
        request = self.fx.apply_request(claim)
        def after(point):
            if point == "applied":
                raise Crash()
        with self.assertRaises(Crash):
            self.fx.gateway.apply(request, fault=after)
        recovered = self.fx.gateway.recover(request["operation_id"])
        self.assertEqual(recovered["outcome"], "observed-applied")

    def fail_operation_fsync(self, statuses, failures):
        publish = ownership.publish_record
        def failing_publish(path, payload):
            if path.suffix == ".json":
                transaction = decode_json(payload)
                for mutation in transaction["mutations"]:
                    value = mutation["value"]
                    if mutation["entity_type"] == "operation" and value["status"] in statuses:
                        failures.append(value["status"])
                        with mock.patch.object(platform.os, "fsync", side_effect=OSError(errno.ENOSPC, "fixture fsync failure")) as fsync:
                            try:
                                return publish(path, payload)
                            finally:
                                fsync.assert_called_once()
            return publish(path, payload)
        return mock.patch.object(ownership, "publish_record", side_effect=failing_publish)

    def test_prepared_record_fsync_failure_preserves_unpublished_evidence(self):
        _, _, claim = self.fx.ready()
        request = self.fx.apply_request(claim)
        store = self.fx.gateway.store
        prefix = {path.name: path.read_bytes() for path in store.glob("*.json")}
        failures = []
        with self.fail_operation_fsync({"prepared"}, failures), self.assertRaisesRegex(OSError, "fixture fsync"):
            self.fx.gateway.apply(request)
        self.assertEqual(failures, ["prepared"])
        self.assertFalse((self.fx.root / request["path"]).exists())
        self.assertEqual({path.name: path.read_bytes() for path in store.glob("*.json")}, prefix)
        retained = {path: path.read_bytes() for path in store.glob(".prepared-*")}
        self.assertEqual(len(retained), 1)
        value = decode_json(next(iter(retained.values())))["mutations"][0]["value"]
        self.assertEqual(value["status"], "prepared")
        self.assertEqual(digest((store / value["artifact_id"]).read_bytes()), request["new_content_sha256"])
        restarted = Gateway(self.fx.root, fixture=self.fx.context)
        self.assertFalse(any(v["contract_type"] == "exclusive-resource-operation" for v in restarted.inspect()["entities"]))
        with self.assertRaisesRegex(GatewayError, "instance"):
            restarted.apply(request)
        with self.assertRaisesRegex(GatewayError, "no unresolved operation"):
            restarted.recover(request["operation_id"])
        self.assertEqual({path: path.read_bytes() for path in retained}, retained)
        self.assertFalse((self.fx.root / request["path"]).exists())

    def test_target_replace_failure_recovers_old_bytes(self):
        _, _, claim = self.fx.ready()
        request = self.fx.apply_request(claim, path="schema/existing.json")
        target = self.fx.root / request["path"]
        old = target.read_bytes()
        replace = platform.os.replace
        failures = []
        def fail_target(source, destination, *args, **kwargs):
            if Path(destination) == target or (kwargs.get("dst_dir_fd") is not None and destination == target.name):
                failures.append(str(destination))
                raise OSError(errno.EIO, "fixture target replacement failure")
            return replace(source, destination, *args, **kwargs)
        with mock.patch.object(platform.os, "replace", side_effect=fail_target):
            receipt = self.fx.gateway.apply(request)
        self.assertEqual(len(failures), 1)
        self.assertEqual(receipt["exclusive_execution_decision"], "indeterminate")
        self.assertIsNone(receipt["writes_performed"])
        self.assertEqual(target.read_bytes(), old)
        store = self.fx.gateway.store
        prefix = {path: path.read_bytes() for path in store.glob("*.json")}
        evidence = {path: path.read_bytes() for path in target.parent.glob(".orrery-apply-*")}
        self.assertEqual(len(evidence), 1)
        with self.assertRaisesRegex(GatewayError, "recovery-required"):
            self.fx.gateway.apply(request)
        restarted = Gateway(self.fx.root, fixture=self.fx.context)
        with mock.patch.object(ownership, "apply_file", side_effect=AssertionError("recovery rewrote target")):
            recovery = restarted.recover(request["operation_id"])
        self.assertEqual(recovery["outcome"], "observed-not-applied")
        self.assertEqual(recovery["observed_target_sha256"], digest(old))
        self.assertEqual(target.read_bytes(), old)
        self.assertEqual({path: path.read_bytes() for path in prefix}, prefix)
        self.assertEqual({path: path.read_bytes() for path in evidence}, evidence)
        self.assertTrue((store / recovery["preserved_artifact_id"]).is_file())

    def test_result_record_fsync_failure_recovers_new_bytes(self):
        _, _, claim = self.fx.ready()
        request = self.fx.apply_request(claim)
        failures = []
        with self.fail_operation_fsync({"applied", "indeterminate"}, failures):
            receipt = self.fx.gateway.apply(request)
        self.assertEqual(failures, ["applied", "indeterminate"])
        self.assertEqual(receipt["exclusive_execution_decision"], "indeterminate")
        self.assertIsNone(receipt["writes_performed"])
        target = self.fx.root / request["path"]
        new = target.read_bytes()
        self.assertEqual(digest(new), request["new_content_sha256"])
        store = self.fx.gateway.store
        prefix = {path: path.read_bytes() for path in store.glob("*.json")}
        evidence = {path: path.read_bytes() for path in store.glob(".prepared-*")}
        self.assertEqual(len(evidence), 2)
        with self.assertRaisesRegex(GatewayError, "recovery-required"):
            self.fx.gateway.apply(request)
        restarted = Gateway(self.fx.root, fixture=self.fx.context)
        operation = next(v for v in restarted.inspect()["entities"] if v.get("operation_id") == request["operation_id"])
        self.assertEqual(operation["status"], "prepared")
        with mock.patch.object(ownership, "apply_file", side_effect=AssertionError("recovery rewrote target")):
            recovery = restarted.recover(request["operation_id"])
        self.assertEqual(recovery["outcome"], "observed-applied")
        self.assertEqual(recovery["observed_target_sha256"], request["new_content_sha256"])
        self.assertEqual(target.read_bytes(), new)
        self.assertEqual({path: path.read_bytes() for path in prefix}, prefix)
        self.assertEqual({path: path.read_bytes() for path in evidence}, evidence)
        self.assertEqual((store / recovery["preserved_artifact_id"]).read_bytes(), new)

    def test_prewrite_observation_drift_preserves_target(self):
        _, _, claim = self.fx.ready()
        request = self.fx.apply_request(claim)
        def drift(point):
            if point == "prepared":
                (self.fx.root / "docs/approval.md").write_text("Concurrent fixture edit.\n")
        receipt = self.fx.gateway.apply(request, fault=drift)
        self.assertEqual(receipt["exclusive_execution_decision"], "indeterminate")
        self.assertFalse((self.fx.root / "schema/new.json").exists())
        recovered = self.fx.gateway.recover(request["operation_id"])
        self.assertEqual(recovered["outcome"], "observed-not-applied")

    def test_diverged_recovery_preserves_bytes(self):
        _, _, claim = self.fx.ready()
        request = self.fx.apply_request(claim)
        def crash(_):
            raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.fx.gateway.apply(request, fault=crash)
        path = self.fx.root / "schema/new.json"
        path.write_bytes(b"peer preserved")
        self.assertEqual(self.fx.gateway.recover(request["operation_id"])["outcome"], "quarantined")
        self.assertEqual(path.read_bytes(), b"peer preserved")

    def test_path_alias_and_hardlink_refusal(self):
        for path in ("../x", "schema/CON.json", "schema/new.json.", "schema/x:ads", "schema//x"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                snapshot(self.fx.root, path)
        os.link(self.fx.root / "schema/existing.json", self.fx.root / "schema/alias.json")
        with self.assertRaisesRegex(PlatformUnsupported, "single-link"):
            snapshot(self.fx.root, "schema/alias.json")

    def test_history_gap_and_partial_record_fail_closed(self):
        self.fx.ready()
        first = self.fx.gateway.store / "0000000001.json"
        first.rename(self.fx.gateway.store / "preserved-first")
        with self.assertRaisesRegex(GatewayError, "gap"):
            self.fx.gateway.inspect()

    def test_lifecycle_renew_release_and_expiry(self):
        _, grant, claim = self.fx.ready()
        transition = self.fx.transition(claim, "renew")
        transition["requested_lease_expires_at"] = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=100)).isoformat()
        claim = self.fx.gateway.transition(transition)
        with self.assertRaisesRegex(GatewayError, "preserve/freeze"):
            self.fx.gateway.transition(self.fx.transition(claim, "release"))
        self.fx.release_ready = True
        released = self.fx.gateway.transition(self.fx.transition(claim, "release"))
        self.assertEqual(released["status"], "released")
        next_claim = self.fx.gateway.acquire(grant["grant_id"], lease_seconds=1)
        self.assertGreater(next_claim["epoch"], claim["epoch"])
        self.fx.gateway.clock = lambda: (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=2)).isoformat()
        with self.assertRaisesRegex(GatewayError, "recovery-required"):
            self.fx.gateway.apply(self.fx.apply_request(next_claim))

    def test_new_instance_requires_revalidation(self):
        _, _, claim = self.fx.ready()
        self.fx.gateway = Gateway(self.fx.root, fixture=self.fx.context)
        with self.assertRaisesRegex(GatewayError, "instance"):
            self.fx.gateway.apply(self.fx.apply_request(claim))
        updated = self.fx.gateway.transition(self.fx.transition(claim))
        self.assertGreater(updated["epoch"], claim["epoch"])

    def test_process_lock_serializes_domain(self):
        path = self.fx.gateway.store / "domain.lock"
        context = multiprocessing.get_context("spawn")
        ready, release = context.Event(), context.Event()
        process = context.Process(target=hold_lock, args=(str(path), ready, release))
        process.start()
        try:
            self.assertTrue(ready.wait(10))
            with self.assertRaisesRegex(PlatformUnsupported, "busy"):
                with domain_lock(path):
                    self.fail("competing lock acquired")
        finally:
            release.set()
            process.join(10)
        self.assertEqual(process.exitcode, 0)
        with domain_lock(path):
            self.assertTrue(path.exists())

    def test_team_and_unknown_fail_closed(self):
        request = self.fx.request()
        for mode, current in (("team", True), ("personal", False)):
            self.fx.mode, self.fx.current = mode, current
            with self.assertRaisesRegex(GatewayError, "observation-unknown"):
                self.fx.gateway.submit_request(request)

    def test_actual_process_exit_preserves_prepared(self):
        _, _, claim = self.fx.ready()
        request = self.fx.apply_request(claim)
        context = multiprocessing.get_context("spawn")
        process = context.Process(target=crash_apply, args=(self.fx, request))
        process.start()
        process.join(60)
        self.assertFalse(process.is_alive(), "bounded fixture worker did not exit")
        self.assertEqual(process.exitcode, 17)
        recovery = self.fx.gateway.recover(request["operation_id"])
        self.assertEqual(recovery["outcome"], "observed-applied")

    def test_two_process_claim_race(self):
        request = self.fx.request()
        self.fx.gateway.submit_request(request)
        grant = self.fx.gateway.approve(request["request_id"], context=self.fx.confirmation(request))
        context = multiprocessing.get_context("spawn")
        start, result = context.Event(), context.Queue()
        processes = [context.Process(target=racing_claim, args=(self.fx, grant["grant_id"], start, result)) for _ in range(2)]
        for process in processes:
            process.start()
        start.set()
        outcomes = [result.get(timeout=60)[0] for _ in processes]
        for process in processes:
            process.join(10)
            self.assertEqual(process.exitcode, 0)
        result.close()
        self.assertEqual(sorted(outcomes), ["acquired", "blocked"])

    def test_tail_rollback_fence_and_unconfirmed_transfer(self):
        _, _, claim = self.fx.ready()
        transition = self.fx.transition(claim, "transfer")
        transition.update(successor_grant_id="grant-successor", successor_claim_id="claim-successor", confirmation_id="confirmation-untrusted")
        with self.assertRaisesRegex(GatewayError, "confirmation-invalid"):
            self.fx.gateway.transition(transition)
        latest = sorted(self.fx.gateway.store.glob("*.json"))[-1]
        latest.rename(latest.with_suffix(".preserved"))
        with self.assertRaisesRegex(GatewayError, "missing or replaced history"):
            self.fx.gateway.inspect()

    def test_case_alias_and_lease_input_ceilings(self):
        self.fx.resources["files"].append({"path": "schema/NEW.json", "operations": ["create"]})
        with self.assertRaisesRegex(GatewayError, "duplicate aliases"):
            self.fx.gateway.submit_request(self.fx.request())
        self.fx.resources["files"].pop()
        request = self.fx.request()
        request["max_lease_seconds"] = 86401
        request["request_sha256"] = hash_value(request, "request_sha256")
        with self.assertRaisesRegex(GatewayError, "schema"):
            self.fx.gateway.submit_request(request)

    def test_overlapping_resource_domains_acquire_whole_set(self):
        resources = [dict(v) for v in load_collaboration_config(self.fx.root).exclusive_resources]
        resources.append({"resource_id": "schema-shared", "path_patterns": ["schema/**"]})
        (self.fx.root / ".project-orrery.json").write_text(json.dumps({"collaboration": {"exclusive_resources": resources}}))
        self.fx.resources["resource_ids"] = ["schema-migration", "schema-shared"]
        self.fx.resources["resource_map_sha256"] = hash_value(resources)
        request = self.fx.request()
        incomplete = copy.deepcopy(request)
        incomplete["resource_scope"]["resource_ids"] = ["schema-migration"]
        incomplete["request_sha256"] = hash_value(incomplete, "request_sha256")
        self.fx.resources["resource_ids"] = ["schema-migration"]
        with self.assertRaisesRegex(GatewayError, "grant-invalid"):
            self.fx.gateway.submit_request(incomplete)
        self.fx.resources["resource_ids"] = ["schema-migration", "schema-shared"]
        _, grant, claim = self.fx.ready()
        self.assertEqual(claim["resource_ids"], ["schema-migration", "schema-shared"])
        with self.assertRaisesRegex(GatewayError, "claim-conflict"):
            self.fx.gateway.acquire(grant["grant_id"], lease_seconds=30)

    def test_confirmed_transfer_fences_old_owner(self):
        _, _, old = self.fx.ready()
        self.fx.owner["member_id"] = "fixture-successor"
        self.fx.owner["execution_instance_id"] = "fixture-next-instance"
        request = self.fx.request()
        self.fx.gateway.submit_request(request)
        grant = self.fx.gateway.approve(request["request_id"], context=self.fx.confirmation(request))
        transition = self.fx.transition(old, "transfer")
        transition.update(successor_grant_id=grant["grant_id"], successor_claim_id=new_id("claim"),
                          confirmation_id="pending-local-confirmation",
                          requested_lease_expires_at=(dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=120)).isoformat())
        context = {**self.fx.confirmation(request), "action": "transfer", "subject_id": old["claim_id"],
                   "subject_sha256": hash_value(transition, "confirmation_id")}
        with self.assertRaisesRegex(GatewayError, "quiescence"):
            self.fx.gateway.transition(transition, context=context)
        self.fx.release_ready = True
        successor = self.fx.gateway.transition(transition, context=context)
        self.assertGreater(successor["epoch"], old["epoch"])
        self.assertEqual(successor["owner_binding"]["member_id"], "fixture-successor")
        old_after = next(v for v in self.fx.gateway.inspect()["entities"] if v.get("claim_id") == old["claim_id"] and v["contract_type"] == "exclusive-resource-claim")
        self.assertEqual(old_after["status"], "released")
        self.assertTrue(self.fx.gateway.apply(self.fx.apply_request(successor))["writes_performed"])


if __name__ == "__main__":
    unittest.main()
