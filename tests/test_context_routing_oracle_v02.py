import json
import hashlib
import importlib.util
import os
import subprocess
import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
ORACLE = (
    REPO_ROOT
    / "experiments"
    / "context-routing"
    / "oracles"
    / "oracle-v0.2"
    / "oracle.py"
)
PILOT_010 = REPO_ROOT / "experiments" / "context-routing" / "pilots" / "pilot-010"
PILOT_010_ORACLE = PILOT_010 / "operator" / "acceptance.py"


class ContextRoutingOracleV02Tests(unittest.TestCase):
    def run_oracle(self, argument: str, timeout: int = 120):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(ORACLE), argument],
            cwd=REPO_ROOT,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            check=False,
            timeout=timeout,
        )

    def test_fixture_manifest_verifies(self):
        completed = self.run_oracle("--verify-fixture")
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        report = json.loads(completed.stdout)
        self.assertTrue(report["verified"])
        self.assertEqual(7, report["files"])
        self.assertTrue(report["schema_valid"])
        self.assertTrue(report["state_fixture_valid"])
        self.assertEqual([], report["failures"])

        config = json.loads((PILOT_010 / "pilot-config.json").read_text(encoding="utf-8"))
        self.assertEqual("pilot-010", config["pilot_id"])
        self.assertEqual(["P", "R"], config["variants"])
        self.assertEqual(["cold-start", "resume", "integrator"], config["pair_order"])
        self.assertEqual("gpt-5.6-sol", config["model"])
        self.assertEqual("medium", config["reasoning_effort"])
        self.assertEqual("standard", config["service_tier"])
        fixture_manifest = REPO_ROOT / config["fixture_manifest_path"]
        self.assertEqual(config["fixture_manifest_sha256"], hashlib.sha256(fixture_manifest.read_bytes()).hexdigest())
        p_entry = REPO_ROOT / config["p_agent_entry_path"]
        self.assertEqual(config["p_agent_entry_sha256"], hashlib.sha256(p_entry.read_bytes()).hexdigest())

        spec = importlib.util.spec_from_file_location("orrery_pilot_010_test_runner", PILOT_010 / "run_pilot.py")
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        runner = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runner)
        for task in config["tasks"]:
            p_prompt = runner.build_prompt(config, task).encode("utf-8")
            r_prompt = runner.build_prompt(config, task).encode("utf-8")
            self.assertEqual(p_prompt, r_prompt)
            self.assertGreater(len(p_prompt), 0)

    def test_static_controls_cover_layered_verdicts(self):
        completed = self.run_oracle("--self-test")
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        report = json.loads(completed.stdout)
        self.assertEqual("passed", report["self_test"])
        self.assertEqual(20, report["cases"])
        self.assertEqual(3, report["control_families"]["paraphrase_positive"])
        self.assertEqual(6, report["control_families"]["contradiction"])
        self.assertEqual(6, report["control_families"]["mutation"])
        self.assertEqual(0, report["model_calls"])
        self.assertFalse(report["pilot_created"])

        completed = subprocess.run(
            [sys.executable, "-X", "utf8", str(PILOT_010_ORACLE), "--self-test"],
            cwd=REPO_ROOT,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            check=False,
            timeout=180,
        )
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        pilot = json.loads(completed.stdout)
        self.assertEqual("passed", pilot["self_test"])
        self.assertEqual(3, pilot["tasks"])
        self.assertEqual(24, pilot["cases"])
        self.assertEqual(9, pilot["control_families"]["paraphrase_positive"])
        self.assertEqual(3, pilot["control_families"]["contradiction"])
        self.assertEqual(3, pilot["control_families"]["mutation"])
        self.assertEqual(3, pilot["control_families"]["scope"])
        self.assertEqual(3, pilot["control_families"]["contamination"])
        self.assertEqual(0, pilot["model_calls"])


if __name__ == "__main__":
    unittest.main()
