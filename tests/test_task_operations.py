from __future__ import annotations

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for package in ("project-orrery-core", "project-orrery-cli"):
    sys.path.insert(0, str(ROOT / "packages" / package / "src"))
from project_orrery_core import operation_context as oc, task_operations as op, feedback_coverage as fb
from project_orrery_cli.operations import execute

CATALOG = json.loads((ROOT / "tests/fixtures/task-operations/scenarios.json").read_text())


class FixtureRun:
    def __init__(self, *, explicit_responsibility=False):
        self.catalog = copy.deepcopy(CATALOG)
        if explicit_responsibility:
            from project_orrery_core.acceptance_responsibility import base_requirements
            self.catalog['catalog_version'] = 2
            for package in self.catalog['packages']:
                binding = package['binding']
                policy = dict(policy_id='user-'+binding['package_id'], revision=1,
                    **{k:binding[k] for k in ('plan_id','package_id','plan_path','anchor')},
                    plan_sha=binding['authority_sha'], requirements_sha256=oc.digest(base_requirements(package)),
                    scopes=[dict(scope_ref=s,responsibility='user',technical=None) for s in package['required_scopes']])
                policy['sha256'] = oc.digest(policy)
                package['acceptance_policy'] = policy
        self.host = oc.IsolatedOperationHost(self.catalog)
        self.host.evidence("fixture:plan", {"authority": "a" * 40})
        self.host.evidence("fixture:validation", {"result": "passed"})
        self.host.evidence("fixture:explicit", {"explicit": True})
        self.host.evidence("input:upstream", {"source_plan_id":"plan-one", "source_package_id":"upstream",
                                              "target_plan_id":"plan-one", "target_package_id":"package-a", "active":True})
        self.prepared = oc.prepare_operation_context(fixture=self.host, actor_ref="agent-one")
        self.context = self.prepared["context"]
        self.revision = 0
        self.sequence = 0
        self.bindings = {}

    def call(self, kind, payload, package="package-a", key=None):
        self.sequence += 1
        result = execute(self.context, kind, payload=payload, workstream_id="task-one",
                         binding_ref=self.bindings.get(package), idempotency_key=key or f"request-{self.sequence}",
                         expected_revision=self.revision)
        self.revision = max(self.revision, result["event"]["revision"])
        return result

    def bind(self, index=0):
        binding = CATALOG["packages"][index]["binding"]
        result = self.call("bind", binding, binding["package_id"])
        self.bindings[binding["package_id"]] = result["result"]["binding_ref"]

    def delivery(self, ref="delivery:one", scopes=None, version="b" * 40):
        scopes = scopes or ["scope-a1", "scope-a2"]
        coverage = [{"plan_id": "plan-one", "package_id": "package-a", "scope_ref": scope,
                     "delivery_ref": ref, "version": version} for scope in scopes]
        remaining = sorted(set(["scope-a1", "scope-a2"])-set(scopes))
        payload = {"delivery_ref": ref, "head_oid": version, "artifact_sha256": None,
                   "coverage": coverage, "remaining_scope": remaining, "validation_refs": ["fixture:validation"],
                   "review_refs": [], "completeness": "partial" if remaining else "complete"}
        self.call("delivery", payload)
        return payload

    def review(self, delivery):
        ref = "review:" + delivery["delivery_ref"]
        result = {"authorized": True, "result": "passed", "delivery_ref": delivery["delivery_ref"],
                  "coverage": delivery["coverage"]}
        checksum = self.host.evidence(ref, result)
        self.call("technical-review", {"delivery_ref": delivery["delivery_ref"], "review_ref": ref,
                                      "review_sha256": checksum, "coverage": delivery["coverage"]})

    def feedback_payload(self, delivery, identity="feedback-one", decision="accepted", trusted=True, supersedes=None):
        record = fb.build_feedback(feedback_id=identity, revision=1, previous_event_sha256=None,
            idempotency_key=identity, recorded_at="2026-09-08T00:00:00Z",
            source={"kind": "unverified-external", "member_id": "agent-one", "evidence_ref": "fixture:user-feedback"},
            coverage=[{"workstream_id":"task-one", "delivery_ref": x["delivery_ref"], "head_oid": x["version"],
                       "scope_ref": x["scope_ref"], "decision":decision} for x in delivery["coverage"]],
            supersedes=supersedes or [], note="Explicit fixture feedback")
        ref = "feedback:" + identity
        checksum = self.host.evidence(ref, record)
        user_ref="user:"+identity
        self.host.evidence(user_ref, {"explicit":trusted,"feedback_sha256":checksum,
                                    "delivery_semantics_sha256":oc.digest(delivery["coverage"])})
        descriptor = self.prepared["descriptor"]
        receipt = {"kind":"agent-transcribed", "policy_ref": descriptor["policy_ref"],
            "policy_sha256": descriptor["policy_sha256"], "actor_ref":"agent-one", "user_feedback_ref":user_ref,
            "feedback_sha256":checksum, "delivery_semantics_sha256":oc.digest(delivery["coverage"]), "explicit": trusted}
        receipt_ref = "source:" + identity
        receipt_hash = self.host.evidence(receipt_ref, receipt)
        return {"feedback_ref":ref, "feedback_sha256":checksum, "source_receipt_ref":receipt_ref,
                "source_receipt_sha256":receipt_hash, "policy_ref":descriptor["policy_ref"], "actor_ref":"agent-one",
                "user_feedback_ref":user_ref, "coverage":delivery["coverage"]}

    def close_payload(self, delivery):
        result = {"coverage":delivery["coverage"], "reason":"completed", "evidence_refs":["fixture:explicit"]}
        if self.catalog.get('catalog_version') == 2:
            package = next(p for p in op.query_operations(self.context)['packages'] if p['package_id']=='package-a')
            result.update(acceptance_policy_sha256=package['close_eligibility']['policy_sha256'],
                          acceptance_evidence_digest=package['close_eligibility']['evidence_digest'])
        return result

    def consumer_inputs(self, refs):
        from project_orrery_core.acceptance_responsibility import base_requirements
        package = self.host.catalog['packages'][0]
        package['input_refs'] = refs
        policy = package['acceptance_policy']
        policy['requirements_sha256'] = oc.digest(base_requirements(package))
        policy['sha256'] = oc.digest({k:v for k,v in policy.items() if k != 'sha256'})


class TaskOperationTests(unittest.TestCase):
    def test_legacy_unconfigured_close_remains_rejected_without_losing_history(self):
        r=FixtureRun(explicit_responsibility=False)
        self.addCleanup(r.host.close)
        r.bind();delivery=r.delivery();r.review(delivery)
        r.call('feedback',r.feedback_payload(delivery))
        before=op.query_operations(r.context)
        with patch.object(subprocess,'run',side_effect=AssertionError('no Git')):
            with self.assertRaisesRegex(oc.OperationError,'explicit current responsibility'):
                r.call('close',r.close_payload(delivery))
            after=op.query_operations(r.context)
        self.assertEqual(before['events'],after['events'])
        self.assertFalse(after['packages'][0]['closed'])

    def test_query_never_grants_source_write_authority(self):
        run = FixtureRun()
        self.addCleanup(run.host.close)
        self.assertEqual(run.prepared["source_write_authority"], "not-granted")
        self.assertEqual(run.prepared["currentness_scope"], "legacy-isolated")
        with patch("subprocess.run", side_effect=AssertionError("query launched Git")):
            result = op.query_operations(run.context)
        self.assertEqual(result["source_write_authority"], "not-granted")
        self.assertEqual(result["currentness_scope"], "legacy-isolated")
        self.assertFalse(result["execution_capability"])

    def setUp(self):
        self.run = FixtureRun(explicit_responsibility=True)
        self.addCleanup(self.run.host.close)

    def test_current_registry_grants_gate_new_writes_but_preserve_historical_reads(self):
        for change in ("removed", "scope", "authority", "requirements", "workstream", "rebinding"):
            with self.subTest(change=change):
                r=FixtureRun(explicit_responsibility=False)
                try:
                    r.bind()
                    original=op._load(r.context)[0]
                    before=op.query_operations(r.context)
                    package=r.host.catalog["packages"][0]
                    if change=="removed":r.host.catalog["packages"].pop(0)
                    elif change=="scope":package["binding"]["scope_revision"]+=1
                    elif change=="authority":package["binding"]["authority_sha"]="d"*40
                    elif change=="requirements":package["required_scopes"]=["scope-a1"]
                    elif change=="workstream":package["workstream_id"]="task-other"
                    else:package["binding"]["scope_ref"]="scope-rebound"
                    r.context=oc.prepare_operation_context(fixture=r.host,actor_ref="agent-two")["context"]
                    with patch.object(subprocess,"run",side_effect=AssertionError("ordinary path must not Git")):
                        with self.assertRaisesRegex(oc.OperationError,"current write authority"):
                            r.delivery()
                        view=op.query_operations(r.context)
                        self.assertEqual(view["events"],before["events"])
                        self.assertEqual(view["packages"][0]["binding_ref"],before["packages"][0]["binding_ref"])
                        replay=op.record_operation(r.context,workstream_id="task-one",kind="bind",payload=original["payload"],
                                                   idempotency_key=original["idempotency_key"],expected_revision=0)
                        self.assertTrue(replay["deduplicated"])
                finally:r.host.close()

    def test_pending_owner_and_receipt_steps_require_current_grants(self):
        for boundary in ("events","feedback-coverage-v1"):
            with self.subTest(boundary=boundary):
                r=FixtureRun()
                try:
                    r.bind();delivery=r.delivery();payload=r.feedback_payload(delivery)
                    replace=oc.os.replace
                    fired=[]
                    def interrupt(source,target):
                        replace(source,target)
                        if target.parent.name==boundary and not fired:
                            fired.append(True)
                            raise OSError("fixture interruption after publication")
                    with patch.object(oc.os,"replace",interrupt):
                        with self.assertRaises((OSError,fb.FeedbackCoverageError)):
                            r.call("feedback",payload,key="pending-feedback")
                    rows_before=fb._read(oc.controlled_feedback_root(r.context,r.host.root))
                    self.assertEqual(len(rows_before),0 if boundary=="events" else 1)
                    r.host.catalog["packages"].pop(0)
                    r.context=oc.prepare_operation_context(fixture=r.host,actor_ref="agent-one")["context"]
                    with patch.object(op,"publish",side_effect=AssertionError("unauthorized receipt write")):
                        with self.assertRaisesRegex(oc.OperationError,"current write authority"):
                            r.call("feedback",payload,key="pending-feedback")
                    view=op.query_operations(r.context)
                    self.assertEqual(view["cursor"]["revision"],2)
                    self.assertEqual(len(view["pending_operations"]),1)
                    self.assertEqual(fb._read(oc.controlled_feedback_root(r.context,r.host.root)),rows_before)
                    r.host.catalog=copy.deepcopy(r.catalog)
                    r.context=oc.prepare_operation_context(fixture=r.host,actor_ref="agent-one")["context"]
                    self.assertTrue(r.call("feedback",payload,key="pending-feedback")["deduplicated"])
                    self.assertEqual(len(fb._read(oc.controlled_feedback_root(r.context,r.host.root))),1)
                finally:r.host.close()

    def test_completed_feedback_can_be_replayed_read_only_after_grant_removal(self):
        r=self.run;r.bind();delivery=r.delivery();payload=r.feedback_payload(delivery)
        completed=r.call("feedback",payload,key="completed-feedback")
        r.host.catalog["packages"].pop(0)
        r.context=oc.prepare_operation_context(fixture=r.host,actor_ref="agent-two")["context"]
        with patch.object(op,"publish",side_effect=AssertionError("completed replay must not publish")):
            with patch.object(fb,"append_feedback",side_effect=AssertionError("completed replay must not write owner")):
                replay=r.call("feedback",payload,key="completed-feedback")
        self.assertTrue(replay["deduplicated"])
        self.assertEqual(replay["result"],completed["result"])
        self.assertEqual(op.query_operations(r.context)["packages"][0]["acceptance"][0]["decision"],"accepted")
        unregistered=r.feedback_payload(delivery,"direct-owner-bypass")
        record=oc.evidence(r.context,unregistered["feedback_ref"])
        # Use the original actor to isolate scope revocation from actor mismatch.
        r.context=oc.prepare_operation_context(fixture=r.host,actor_ref="agent-one")["context"]
        with self.assertRaisesRegex(oc.OperationError,"current write authority"):
            fb.append_feedback(r.host.root,record,expected_revision=0,operation_context=r.context)

    def test_explicit_partial_reopen_without_feedback_preserves_other_scope_and_history(self):
        r=self.run;r.bind();r.bind(1);delivery=r.delivery();r.review(delivery)
        r.call("feedback",r.feedback_payload(delivery));closed=r.call("close",r.close_payload(delivery))["event"]
        history=op.query_operations(r.context)["history"]
        payload={"close_operation_id":closed["operation_id"],"close_revision":closed["revision"],
                 "close_event_sha256":closed["event_sha256"],"coverage":delivery["coverage"][:1],
                 "reason":"Explicitly reopen this scope","evidence_refs":["fixture:reopen"]}
        with self.assertRaisesRegex(oc.OperationError,"explicit request"):
            r.call("reopen",payload)
        descriptor=r.prepared["descriptor"]
        proof={"kind":"user-reopen-request","explicit":True,"actor_ref":"agent-one",
               "policy_ref":descriptor["policy_ref"],"policy_sha256":descriptor["policy_sha256"],
               "close_event_sha256":closed["event_sha256"],"coverage":payload["coverage"],"reason":payload["reason"]}
        r.host.evidence("fixture:reopen",proof)
        for field,value in (("close_operation_id","other-close"),("close_revision",1),("close_event_sha256","0"*64)):
            with self.assertRaisesRegex(oc.OperationError,"close reference"):
                r.call("reopen",{**payload,field:value})
        with self.assertRaises(oc.OperationError):r.call("reopen",{**payload,"coverage":[]})
        outside=copy.deepcopy(payload);outside["coverage"][0]["version"]="d"*40
        with self.assertRaises(oc.OperationError):r.call("reopen",outside)
        with patch.object(subprocess,"run",side_effect=AssertionError("reopen must not Git")):
            r.call("reopen",payload,key="explicit-reopen")
            self.assertTrue(r.call("reopen",payload,key="explicit-reopen")["deduplicated"])
            view=op.query_operations(r.context)
        self.assertEqual(view["history"][:1],history)
        self.assertFalse(view["packages"][0]["closed"])
        self.assertEqual(view["packages"][0]["closed_coverage"],delivery["coverage"][1:])
        self.assertEqual(view["packages"][1]["rework"],[])
        with self.assertRaisesRegex(oc.OperationError,"conflicting reopen"):
            r.call("reopen",payload,key="contradictory-reopen")
        r.call("close",r.close_payload(delivery))
        with self.assertRaisesRegex(oc.OperationError,"superseded"):
            r.call("reopen",payload)

    def test_pending_intent_does_not_advance_completed_cursor(self):
        r=self.run
        with patch.object(op,"_finish",side_effect=OSError("fixture interrupted after intent")):
            with self.assertRaises(OSError):r.bind()
        pending=op.query_operations(r.context)
        self.assertEqual(pending["cursor"],{"revision":0,"event_sha256":None})
        self.assertEqual(pending["intent_revision"],1)
        event=op._load(r.context)[0]
        result=op.record_operation(r.context,workstream_id="task-one",kind="bind",payload=event["payload"],
                                  idempotency_key=event["idempotency_key"],expected_revision=0)
        self.assertTrue(result["deduplicated"])
        complete=op.query_operations(r.context,cursor=pending["cursor"])
        self.assertEqual(complete["cursor"]["revision"],1)
        self.assertEqual(len(complete["events"]),1)

    def test_single_and_multi_agent_chain_has_zero_git_and_package_history(self):
        r = self.run
        second = oc.prepare_operation_context(fixture=r.host, actor_ref="agent-two")["context"]
        with patch.object(subprocess, "run", side_effect=AssertionError("ordinary operation called Git")):
            for index in range(3):
                r.bind(index)
            before = op.query_operations(r.context)
            partial = r.delivery(scopes=["scope-a1"])
            with self.assertRaises(oc.OperationError):
                r.call("close", r.close_payload(partial))
            delivery = r.delivery("delivery:complete")
            r.review(delivery)
            r.call("feedback", r.feedback_payload(delivery))
            feedback_view=fb.inspect_feedback(r.host.root,operation_context=r.context)
            self.assertEqual(feedback_view["coverage"][0]["status"],"accepted")
            self.assertEqual(feedback_view["coverage"][0]["claims"][0]["source_status"],"agent-transcribed")
            r.call("close", r.close_payload(delivery))
            view = op.query_operations(second, cursor=before["cursor"])
            self.assertEqual([p["closed"] for p in view["packages"]], [True, False, False])
            for previous, current in zip(before["packages"][1:], view["packages"][1:]):
                self.assertEqual({k:v for k,v in previous.items() if k!="operation_revision"},
                                 {k:v for k,v in current.items() if k!="operation_revision"})
            self.assertFalse(view["packages"][0]["execution_anchor"])
            self.assertTrue(op.query_operations(second, selected_packages=["package-a"])["packages"][0]["execution_anchor"])
            history = view["history"][0]
            self.assertEqual(history["binding"]["purpose"], CATALOG["packages"][0]["binding"]["purpose"])
            self.assertEqual(history["input_refs"], ["input:upstream"])
            self.assertEqual(history["acceptance"][0]["decision"], "accepted")
            self.assertEqual(op.query_operations(second, cursor=view["cursor"])["events"], [])

    def test_registry_removal_preserves_package_history_and_global_consumers(self):
        r=self.run;r.bind();delivery=r.delivery();r.review(delivery)
        r.call("feedback",r.feedback_payload(delivery));r.call("close",r.close_payload(delivery))
        history=op.query_operations(r.context)["history"]
        r.host.evidence("input:consumer", {"source_plan_id":"plan-one", "source_package_id":"package-a",
                                           "target_plan_id":"plan-one", "target_package_id":"package-b", "active":True})
        r.host.catalog["packages"]=copy.deepcopy(r.catalog["packages"][1:])
        r.consumer_inputs(["input:consumer"])
        with self.assertRaises(oc.NeedsRevalidation):op.query_operations(r.context)
        refreshed=oc.prepare_operation_context(fixture=r.host,actor_ref="agent-two")["context"]
        view=op.query_operations(refreshed)
        self.assertEqual(view["history"],history)
        self.assertEqual(view["packages"][0]["consumer_status"],"present")
        self.assertTrue(view["packages"][0]["execution_anchor"])
        r.consumer_inputs([])
        fresh=oc.prepare_operation_context(fixture=r.host,actor_ref="agent-two")["context"]
        self.assertFalse(op.query_operations(fresh)["packages"][0]["execution_anchor"])
        r.consumer_inputs(["input:unresolved"])
        unknown=oc.prepare_operation_context(fixture=r.host,actor_ref="agent-two")["context"]
        unknown_view=op.query_operations(unknown)
        self.assertEqual(unknown_view["packages"][0]["consumer_status"],"unknown")
        self.assertTrue(unknown_view["packages"][0]["execution_anchor"])
        r.host.evidence("input:inactive", {"source_plan_id":"plan-one", "source_package_id":"package-a",
                                           "target_plan_id":"plan-one", "target_package_id":"package-b", "active":False})
        r.consumer_inputs(["input:inactive"])
        inactive=oc.prepare_operation_context(fixture=r.host,actor_ref="agent-two")["context"]
        self.assertEqual(op.query_operations(inactive)["packages"][0]["consumer_status"],"none")

    def test_feedback_conflicts_remain_visible_and_do_not_target_other_packages(self):
        r=self.run;r.bind();r.bind(1);delivery=r.delivery()
        r.call("feedback",r.feedback_payload(delivery))
        contradictory=r.feedback_payload(delivery,"contradiction","rejected")
        wrong=copy.deepcopy(contradictory);wrong["coverage"][0]["package_id"]="package-b"
        with self.assertRaisesRegex(oc.OperationError,"another package"):
            r.call("feedback",wrong)
        r.call("feedback",contradictory)
        view=op.query_operations(r.context)
        self.assertTrue(all(x["decision"]=="conflicted" for x in view["packages"][0]["acceptance"]))
        self.assertEqual(view["packages"][1]["acceptance"],[])
        self.assertFalse(view['packages'][0]['close_eligibility']['eligible'])
        with self.assertRaisesRegex(oc.OperationError,"responsibility"):
            r.call("close",r.close_payload(delivery))

    def test_unverified_source_and_missing_review_cannot_close(self):
        r = self.run; r.bind(); delivery = r.delivery()
        result = r.call("feedback", r.feedback_payload(delivery, trusted=False))
        self.assertEqual(result["result"]["source"], "unverified")
        self.assertFalse(op.query_operations(r.context)['packages'][0]['close_eligibility']['eligible'])
        with self.assertRaisesRegex(oc.OperationError, "responsibility"):
            r.call("close", r.close_payload(delivery))
        r.call("feedback", r.feedback_payload(delivery, "confirmed"))
        self.assertIn('required-native-review-missing',op.query_operations(r.context)['packages'][0]['close_eligibility']['reasons'])
        with self.assertRaisesRegex(oc.OperationError, "responsibility"):
            r.call("close", r.close_payload(delivery))
        forged = {"delivery_ref":delivery["delivery_ref"], "review_ref":"missing-review", "review_sha256":"0"*64,
                  "coverage":delivery["coverage"]}
        with self.assertRaisesRegex(oc.OperationError, "technical review"):
            r.call("technical-review", forged)

    def test_new_delivery_and_carry_forward_require_exact_evidence(self):
        r = self.run; r.bind(); old = r.delivery()
        r.call("feedback", r.feedback_payload(old))
        new = r.delivery("delivery:two", version="c"*40)
        self.assertEqual(op.query_operations(r.context)["packages"][0]["acceptance"][0]["decision"], "unverified")
        payload = {"old_delivery_ref":old["delivery_ref"], "new_delivery_ref":new["delivery_ref"],
                   "unchanged_coverage":new["coverage"][:1], "evidence_refs":[]}
        with self.assertRaisesRegex(oc.OperationError, "evidence"):
            r.call("acceptance-carry-forward", payload)
        r.host.evidence("fixture:unchanged", {"old_delivery_sha256":oc.digest(old), "new_delivery_sha256":oc.digest(new),
                        "unchanged_coverage":new["coverage"][:1], "verified":True})
        payload["evidence_refs"] = ["fixture:unchanged"]
        r.call("acceptance-carry-forward", payload)
        self.assertEqual([x["decision"] for x in op.query_operations(r.context)["packages"][0]["acceptance"]], ["accepted", "unverified"])

    def test_explicit_local_rework_reopens_without_erasing_close_history(self):
        r = self.run
        r.bind(); r.bind(1); delivery = r.delivery(); r.review(delivery)
        r.call("feedback", r.feedback_payload(delivery)); r.call("close", r.close_payload(delivery))
        original = op.query_operations(r.context)["history"]
        negative = r.feedback_payload({**delivery,"coverage":delivery["coverage"][:1]}, "negative", "changes-requested",
                                      supersedes=[{"feedback_id":"feedback-one","revision":1}])
        r.call("feedback", negative)
        payload = {"feedback_ref":negative["feedback_ref"], "affected_coverage":delivery["coverage"][:1],
                   "affected_input_refs":["input:upstream"], "evidence_refs":["fixture:explicit"]}
        bad = {**payload,"affected_coverage":delivery["coverage"]}
        with self.assertRaisesRegex(oc.OperationError, "outside feedback"):
            r.call("rework", bad)
        r.call("rework", payload)
        view = op.query_operations(r.context)
        self.assertFalse(view["packages"][0]["closed"])
        self.assertEqual(view["history"][:1], original)
        self.assertEqual(view["history"][-1]["kind"], "reopened")
        self.assertEqual(view["packages"][1]["rework"], [])

    def test_missing_receipt_fields_and_actor_spoof_never_upgrade_feedback(self):
        r = self.run; r.bind(); delivery = r.delivery()
        payload = r.feedback_payload(delivery)
        forged = {**payload, "actor_ref":"agent-two"}
        with self.assertRaisesRegex(oc.OperationError, "executor"):
            r.call("feedback", forged)
        missing = {**payload,"source_receipt_ref":"missing:receipt"}
        result = r.call("feedback", missing)
        self.assertEqual(result["result"]["source"], "unverified")

    def test_cas_idempotency_cursor_and_unknown_kind_reject_without_side_effects(self):
        r = self.run; r.bind()
        with self.assertRaisesRegex(oc.OperationError,"CAS"):
            op.record_operation(r.context,workstream_id="task-one",kind="bind",payload=CATALOG["packages"][1]["binding"],
                                idempotency_key="new",expected_revision=0)
        with self.assertRaises(oc.OperationError):
            r.call("stop", {})
        with self.assertRaises(oc.OperationError):
            op.query_operations(r.context,cursor={"revision":1,"event_sha256":"0"*64})
        first = op._load(r.context)[0]
        replay = op.record_operation(r.context, workstream_id="task-one", kind="bind", payload=first["payload"],
                                    idempotency_key=first["idempotency_key"],expected_revision=0)
        self.assertTrue(replay["deduplicated"])
        with self.assertRaisesRegex(oc.OperationError,"idempotency"):
            op.record_operation(r.context, workstream_id="task-one", kind="bind", payload={},
                                idempotency_key=first["idempotency_key"],expected_revision=0)
        self.assertEqual(len(op.query_operations(r.context)["events"]),1)

    def test_each_publication_boundary_recovers_same_intent_and_child(self):
        r = self.run; r.bind(); delivery = r.delivery()
        payload = r.feedback_payload(delivery)
        original = oc.os.replace
        for boundary in ("events", "feedback-coverage-v1", "receipts"):
            # Separate independent feedbacks exercise every persisted handoff.
            if boundary != "events":
                payload = r.feedback_payload(delivery, "feedback-"+boundary)
            fired = []
            def lose_receipt(source, target):
                original(source,target)
                if target.parent.name == boundary and not fired:
                    fired.append(True)
                    raise OSError("fixture receipt lost")
            key = "recovery-"+boundary
            with patch.object(oc.os,"replace",lose_receipt):
                with self.assertRaises((OSError,fb.FeedbackCoverageError)):
                    r.call("feedback",payload,key=key)
            self.assertTrue(fired)
            replay = r.call("feedback",payload,key=key)
            self.assertTrue(replay["deduplicated"])
            self.assertEqual(op.query_operations(r.context)["pending_operations"],[])
        rows = fb._read(oc.controlled_feedback_root(r.context,r.host.root))
        self.assertEqual(len(rows),3)

    def test_prepublication_failure_pending_and_stale_lock_fail_closed(self):
        r = self.run
        with patch.object(oc.os,"fsync",side_effect=OSError("fixture fsync failure")):
            with self.assertRaises(OSError):
                r.bind()
        self.assertEqual(op.query_operations(r.context)["events"],[])
        r.bind()
        lock = r.host.store/".writer.lock"; lock.touch()
        with self.assertRaisesRegex(oc.OperationError,"locked"):
            r.delivery()
        self.assertTrue(lock.exists())

    def test_corrupt_chain_schema_and_unsafe_store_rejected(self):
        r = self.run; r.bind()
        record = op._load(r.context)[0]
        for mutate in (lambda x:x.update(schema_version=True),lambda x:x["payload"].update(extra=True),
                       lambda x:x.update(previous_event_sha256="0"*64)):
            invalid=copy.deepcopy(record); mutate(invalid); invalid["event_sha256"]=op.event_hash(invalid)
            with self.assertRaises(oc.OperationError): op.validate_operation(invalid)
        eventpath=r.host.store/"events/0000000001.json"
        eventpath.write_text("{broken")
        with self.assertRaises(oc.OperationError):op.query_operations(r.context)
