from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/project-orrery-core/src"))
from project_orrery_core.operation_source_evidence import _SourceArchive, record_source
from project_orrery_core.local_operation_adapter import _LocalIssuer
from project_orrery_core.operation_context import OperationError, digest
from tests.test_local_operation_adapter import LocalProject


class CentralDecisionInputTests(unittest.TestCase):
    def setUp(self):
        from project_orrery_core.operation_source_evidence import validate_technical_inputs
        self.validate=validate_technical_inputs
        self.enterContext(mock.patch('subprocess.Popen',side_effect=AssertionError('no processes')))
        self.enterContext(mock.patch('socket.socket',side_effect=AssertionError('no network')))
        self.root=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.authority=dict(authority_id='central',mode='solo',assessor_ref='agent',decision_host_ref='host',decision_session_ref='session')
        self.payload=dict(assessment_id='one',assessor_ref='agent',binding_ref='binding',acceptance_policy_sha256='a'*64,
            decision_provenance=dict(authority_id='central',mode='solo',decision_host_ref='host',decision_session_ref='session',decided_at='2026-09-17T00:00:00Z'),
            assertions=[dict(evidence_mode='author-verified-input',evidence_refs=[dict(ref='facts.json',sha256=digest({'result':'passed'}))])])
        frozen=copy.deepcopy(self.payload)
        (self.root/'facts.json').write_text(json.dumps({'result':'passed'}),encoding='utf-8')
        (self.root/'decision.json').write_text(json.dumps(frozen),encoding='utf-8')
        self.payload['decision_provenance']['decision_source']=dict(ref='decision.json',sha256=digest(frozen))
        self.grant=dict(member_id='agent',host_id='host',platform_session_ref='session',acceptance_policy=dict(technical_authority=self.authority),
            technical_input_sources=[self.payload['decision_provenance']['decision_source'],self.payload['assertions'][0]['evidence_refs'][0]])
        self.state=dict(host=SimpleNamespace(root=self.root,common=self.root/'.git'),snapshot=dict(grant=self.grant),record={})

    def test_explicit_solo_self_review_and_separate_central_transcription(self):
        self.validate(self.state,self.payload)
        self.authority['mode']=self.payload['decision_provenance']['mode']='central'
        frozen=copy.deepcopy(self.payload); del frozen['decision_provenance']['decision_source']
        (self.root/'decision.json').write_text(json.dumps(frozen),encoding='utf-8')
        self.payload['decision_provenance']['decision_source']['sha256']=digest(frozen)
        self.grant['member_id']='different-recorder'
        self.grant['platform_session_ref']='worker-session'
        self.validate(self.state,self.payload)

    def test_same_member_different_session_cannot_claim_solo(self):
        self.grant['platform_session_ref']='other-session'
        with self.assertRaisesRegex(OperationError,'Solo'): self.validate(self.state,self.payload)

    def test_worker_cannot_change_frozen_decision_or_evidence(self):
        self.payload['assessment_id']='replacement'
        with self.assertRaisesRegex(OperationError,'differs'): self.validate(self.state,self.payload)
        self.payload['assessment_id']='one'
        (self.root/'facts.json').write_text('{}',encoding='utf-8')
        with self.assertRaisesRegex(OperationError,'changed'): self.validate(self.state,self.payload)

    def test_missing_whitelist_and_future_decision_rejected(self):
        self.grant['technical_input_sources']=self.grant['technical_input_sources'][:1]
        with self.assertRaises(OperationError): self.validate(self.state,self.payload)


class SourceEvidenceTests(unittest.TestCase):
    def _assert_archive_limit(self, *, payload_directory):
        from project_orrery_core import operation_source_evidence as source
        fixture = json.loads((ROOT / "tests/fixtures/task-operations/local-adapter.json").read_text())
        payload = fixture["payload"]
        material = {**fixture["material"], "payload_ref": "payload:" + digest(payload), "payload_sha256": digest(payload)}
        with tempfile.TemporaryDirectory(prefix="orrery-source-bound-") as directory:
            common = Path(directory) / ".git"
            common.mkdir()
            archive = _SourceArchive(_LocalIssuer(common, create=True))
            payloads = archive.directory / "payloads"
            payloads.mkdir(parents=True)
            target = payloads if payload_directory else archive.directory
            rejecting_entry = 256 if payload_directory else 257
            consumed = 0
            def entries():
                nonlocal consumed
                for index in range(rejecting_entry):
                    consumed += 1
                    name = (".writer.lock", "payloads")[index] if index < 2 else ".unknown-" + str(index)
                    yield SimpleNamespace(path=str(target / name))
                raise AssertionError("source enumeration continued beyond rejection threshold")
            stream = mock.MagicMock()
            stream.__enter__.return_value = entries()
            original_scandir = os.scandir
            def scandir(path):
                return stream if Path(path) == target else original_scandir(path)
            with mock.patch("os.scandir", side_effect=scandir), \
                    mock.patch.object(source, "publish") as publish, \
                    mock.patch("subprocess.run", side_effect=AssertionError("source bound test launched process")):
                with self.assertRaisesRegex(OperationError, "directory entry bound"):
                    archive.store(material, payload)
                publish.assert_not_called()
            self.assertEqual(consumed, rejecting_entry)
            stream.__exit__.assert_called_once()
            self.assertFalse((archive.directory / ".writer.lock").exists())

    def test_source_root_stops_at_257th_total_entry_without_publish(self):
        self._assert_archive_limit(payload_directory=False)

    def test_payload_directory_stops_at_256th_entry_without_publish(self):
        self._assert_archive_limit(payload_directory=True)

    def test_signed_persistent_codec_stable_retry_and_tampering(self):
        fixture = json.loads((ROOT / "tests/fixtures/task-operations/local-adapter.json").read_text())
        payload = fixture["payload"]
        material = {**fixture["material"], "payload_ref": "payload:" + digest(payload), "payload_sha256": digest(payload)}
        with tempfile.TemporaryDirectory(prefix="orrery-source-codec-") as directory:
            common = Path(directory) / ".git"
            common.mkdir()
            archive = _SourceArchive(_LocalIssuer(common, create=True))
            with mock.patch("subprocess.run", side_effect=AssertionError("codec launched process")):
                receipt = archive.store(material, payload)
                lock = archive.directory / ".writer.lock"
                lock.write_text("preserved lock", encoding="utf-8")
                with self.assertRaisesRegex(OperationError, "locked"):
                    archive.store(material, payload)
                self.assertEqual(lock.read_text(), "preserved lock")
                lock.unlink()
                retried = archive.store({**material, "recorded_at": "2026-09-08T01:00:00Z"}, payload)
                self.assertEqual(receipt, retried)
                self.assertEqual(_SourceArchive(_LocalIssuer(common)).load(material["source_ref"]), (receipt, payload))
                path = archive._path(material["source_ref"])
                changed = copy.deepcopy(receipt)
                changed["grant_revision"] = 2
                path.write_text(json.dumps(changed), encoding="utf-8")
                with self.assertRaises(OperationError):
                    archive.load(material["source_ref"])
                path.write_text(json.dumps(receipt), encoding="utf-8")
                payload_path = archive.directory / "payloads" / (digest(payload) + ".json")
                payload_path.write_text('{"result":"forged"}', encoding="utf-8")
                with self.assertRaises(OperationError):
                    archive.load(material["source_ref"])

    def test_real_source_requires_exact_input_coverage_and_grant(self):
        project = LocalProject()
        self.addCleanup(project.close)
        prepared = project.prepare()
        context = prepared["context"]
        good = {**project.validation, "evidence_ref": "docs/validation-input.json"}
        with mock.patch("subprocess.run", side_effect=AssertionError("source launched process")):
            for changed in ({**good, "authorized": True}, {**good, "evidence_ref": "docs/arbitrary.json"},
                            {**good, "head_oid": "f" * 40}, {**good, "coverage": []}):
                with self.subTest(changed=changed), self.assertRaises(OperationError):
                    record_source(context, source_type="validation", source_ref="validation:bad", payload=changed)
            result = record_source(context, source_type="validation", source_ref="validation:valid", payload=good)
            self.assertEqual(result["receipt"]["source_class"], "verified-local-record")
            with self.assertRaises(OperationError):
                record_source(context, source_type="technical-review", source_ref="review:forged", payload={"authorized": True, "result": "passed"})
        reader = project.prepare(mode="read", history_ref=prepared["descriptor"]["context_id"])["context"]
        with self.assertRaises(OperationError):
            record_source(reader, source_type="validation", source_ref="validation:read", payload=good)


if __name__ == "__main__":
    unittest.main()
