from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/project-orrery-core/src"))
from project_orrery_core.operation_source_evidence import _SourceArchive, record_source
from project_orrery_core.local_operation_adapter import _LocalIssuer
from project_orrery_core.operation_context import OperationError, digest
from tests.test_local_operation_adapter import LocalProject


class SourceEvidenceTests(unittest.TestCase):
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
