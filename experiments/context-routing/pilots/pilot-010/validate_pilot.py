#!/usr/bin/env python3
"""Run Pilot 010's complete model-free static apparatus preflight."""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path


PILOT_DIR = Path(__file__).resolve().parent
RUNNER = PILOT_DIR / "run_pilot.py"


def _load_runner():
    spec = importlib.util.spec_from_file_location("orrery_pilot_010_runner_for_validation", RUNNER)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load Pilot 010 runner")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", type=Path, default=Path(shutil.which("codex") or "codex"))
    parser.add_argument("--skip-runtime-handshake", action="store_true", help="developer-only static checks; not sufficient for readiness")
    args = parser.parse_args(argv)
    try:
        runner = _load_runner()
        report = runner.static_preflight(runner.load_config(), args.codex, runtime=not args.skip_runtime_handshake)
        report["runtime_handshake"] = "skipped" if args.skip_runtime_handshake else "passed"
        report["readiness"] = "developer-controls-only" if args.skip_runtime_handshake else "static-ready-awaiting-quota-gate"
        code = 0
    except Exception as error:  # the CLI must turn all apparatus failures into a closed result
        report = {"status": "failed", "error": f"{type(error).__name__}: {error}", "model_calls": 0, "external_raw_root_created": False}
        code = 1
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
