"""Bounded committed-source locator, separate from claim authentication.

Only explicit Plans and their exact Git document references are read. Located
bytes never authenticate authored confirmations or become current tool evidence.
"""
from __future__ import annotations

import copy
import hashlib
import re
import subprocess
from typing import Any, Callable

from .workstream_delivery_conditions import validate_delivery_conditions, evaluate_delivery_conditions

MARKER = "<!-- orrery:delivery-conditions:v1 -->"
OID = re.compile(r"[0-9a-f]{40}\Z")
MAX_BLOB_BYTES = 1024 * 1024
MAX_TOTAL_BYTES = 8 * MAX_BLOB_BYTES


class CommittedSources:
    """One-collection deduplication and byte/reference budget; never scan refs."""

    def __init__(self, git: Callable[..., str], normalize: Callable[[str], str], explicit: list[tuple[str, str]]):
        calls: dict[tuple[str, ...], str | Exception] = {}

        def once(*args: str) -> str:
            if args not in calls:
                try:
                    calls[args] = git(*args)
                except (ValueError, OSError, UnicodeError, subprocess.SubprocessError) as error:
                    calls[args] = error
            result = calls[args]
            if isinstance(result, Exception):
                raise result
            return result

        self.git, self.normalize = once, normalize
        self.explicit = set(explicit)
        self.extra: set[tuple[str, ...]] = set()
        self.commits: dict[str, bool] = {}
        self.documents: dict[tuple[str, str], tuple[dict[str, Any], str]] = {}
        self.blobs: dict[str, str] = {}
        self.total_bytes = 0

    def reserve(self, key: tuple[str, ...]) -> None:
        if key not in self.extra:
            if len(self.extra) >= 16:
                raise ValueError("delivery-source-reference-limit")
            self.extra.add(key)

    def commit(self, sha: str, *, extra: bool = True) -> None:
        if not isinstance(sha, str) or not OID.fullmatch(sha):
            raise ValueError("delivery-source-invalid-commit")
        if extra:
            self.reserve((sha,))
        if sha not in self.commits:
            self.commits[sha] = self.git("cat-file", "-t", sha) == "commit"
        if not self.commits[sha]:
            raise ValueError("delivery-source-missing-commit")

    def document(self, sha: str, path: str) -> tuple[dict[str, Any], str]:
        path = self.normalize(path)
        key = (sha, path)
        if key not in self.explicit:
            self.reserve(key)
        if key in self.documents:
            return self.documents[key]
        self.commit(sha, extra=False)
        blob = self.git("rev-parse", "--verify", sha + ":" + path)
        if not OID.fullmatch(blob) or self.git("cat-file", "-t", blob) != "blob":
            raise ValueError("delivery-source-invalid-blob")
        size = int(self.git("cat-file", "-s", blob))
        if not 0 <= size <= MAX_BLOB_BYTES:
            raise ValueError("delivery-source-blob-limit")
        if blob not in self.blobs:
            if self.total_bytes + size > MAX_TOTAL_BYTES:
                raise ValueError("delivery-source-total-byte-limit")
            raw = self.git("cat-file", "blob", blob)
            if len(raw.encode("utf-8")) != size:
                raise ValueError("delivery-source-byte-count-mismatch")
            self.total_bytes += size
            self.blobs[blob] = raw
        raw = self.blobs[blob]
        source = {"sha": sha, "path": path, "blob": blob, "bytes": size,
                  "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest()}
        self.documents[key] = (source, raw)
        return source, raw

    def locate(self, ref: dict[str, Any], expected_hash: str | None = None) -> dict[str, Any]:
        try:
            source, raw = self.document(ref["commit_oid"], ref["path"])
            result = {**source, "clause": ref.get("clause"), "status": "located"}
            if expected_hash is not None and source["sha256"] != expected_hash:
                return {**result, "status": "hash-mismatch"}
            if ref.get("clause"):
                # A clause must identify exactly one Markdown heading, not a prose mention.
                headings = [(i, line) for i, line in enumerate(raw.splitlines(), 1)
                            if re.match(r"^#{1,6}\s", line) and ref["clause"] in line]
                if len(headings) != 1:
                    return {**result, "status": "clause-missing-or-ambiguous"}
                result["line"] = headings[0][0]
            return result
        except (ValueError, OSError, UnicodeError, KeyError, subprocess.SubprocessError) as error:
            return {"status": "unresolved", "reason": str(error), "reference": ref}


def parse_annotation(raw: str) -> dict[str, Any] | None:
    count = raw.count(MARKER)
    if not count:
        return None
    if count != 1:
        raise ValueError("delivery-duplicate-marker")
    match = re.match(r"\s*```json[^\S\n]*\n(.*?)\n```(?:\s|$)", raw.split(MARKER, 1)[1], re.S)
    if not match:
        raise ValueError("delivery-invalid-fence")
    return validate_delivery_conditions(match.group(1))


def resolve_conditions(data: dict[str, Any], source: dict[str, Any], reader: CommittedSources) -> dict[str, Any]:
    raw = validate_delivery_conditions(data)
    conservative = copy.deepcopy(raw)
    # Authored current/resolved flags remain in raw_input, never authenticate themselves.
    for observation in conservative["observations"]:
        if observation["source_resolution"] != "conflicting":
            observation["source_resolution"] = "unresolved"
        if observation["freshness"] != "stale":
            observation["freshness"] = "unknown"
    for requirement in conservative["requirements"]:
        if requirement["confirmation"]["freshness"] != "stale":
            requirement["confirmation"]["freshness"] = "unknown"
    evaluation = evaluate_delivery_conditions(conservative)
    for item in evaluation["requirements"]:
        requirement = item["requirement"]
        authority = reader.locate(requirement["source_authority"])
        scope = reader.locate(requirement["consumer_scope"])
        try:
            reader.commit(requirement["required_delivery"]["head_oid"])
            delivery = {"status": "commit-located", "head_oid": requirement["required_delivery"]["head_oid"]}
            scope_ref = requirement["required_delivery"]["scope_ref"]
            if scope_ref.startswith("git:"):
                reader.commit(scope_ref[4:])
                delivery["scope_status"] = "commit-located"
            elif scope_ref.startswith("docs/"):
                delivery["scope_status"] = reader.locate({"commit_oid": delivery["head_oid"], "path": scope_ref})["status"]
            else:
                delivery["scope_status"] = "unsupported-reference"
        except (ValueError, OSError, subprocess.SubprocessError) as error:
            delivery = {"status": "unresolved", "reason": str(error)}
        observations = []
        for observation in raw["observations"]:
            if observation["requirement_id"] != item["requirement_id"]:
                continue
            match = re.fullmatch(r"git:([0-9a-f]{40}):(docs/[A-Za-z0-9._/-]+\.md)", observation["evidence_ref"])
            resolution = reader.locate({"commit_oid": match[1], "path": match[2]}, observation["evidence_sha256"]) if match else {"status": "unsupported-reference"}
            # Evaluation records the binding mismatch without changing the authored observation.
            matching = next(entry for entry in item["observations"] if entry["observation_id"] == observation["observation_id"])
            located_history = (resolution["status"] == authority["status"] == scope["status"] == "located"
                               and delivery["status"] == "commit-located" and delivery.get("scope_status") in {"commit-located", "located"}
                               and matching["state"] not in {"stale", "conflicting"}
                               and observation["assertion"] == "satisfied"
                               and observation["delivery"]["result"] != "unknown"
                               and observation["delivery"]["result"] == requirement["required_delivery"]["result"]
                               and resolution.get("sha") == authority.get("sha") and resolution.get("path") == authority.get("path"))
            observations.append({"observation": copy.deepcopy(observation), "resolution": resolution,
                                 "located_authored_history": located_history})
        item["source_resolution"] = {"authority": authority, "consumer_scope": scope, "delivery": delivery,
                                     "observations": observations, "claims_authenticated": False}
        item["historical_delivery_recorded"] = any(o["located_authored_history"] for o in observations)
        item["annotation_source"] = source
    return {"source": source, "raw_input": raw, "evaluation": evaluation}
