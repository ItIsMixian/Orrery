"""Bounded, committed planning annotations joined to read-only task observations.

Nothing here registers a task, proves completion, or grants execution authority.
"""
from __future__ import annotations

import json
import hashlib
import os
import re
import subprocess
import posixpath
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence

from .workstream_delivery_condition_sources import CommittedSources, parse_annotation as parse_conditions, resolve_conditions

MARKER = "<!-- orrery:plan-packages:v1 -->"
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}\Z")
OID = re.compile(r"[0-9a-f]{40}\Z")
MAX_DOCUMENT_BYTES = 256 * 1024
DEFAULT_PLANNING_INPUTS = (
    "docs/implementation/plans/2026-09-08-global-execution-registry.md",
    "docs/implementation/plans/2026-09-08-recovered-delivery-conditions.md",
    "docs/implementation/plans/2026-09-08-package-progress-observations.md",
    "docs/implementation/plans/2026-09-08-package-input-groups.md",
)
PROGRESS_MARKER = "<!-- orrery:package-progress:v1 -->"
INPUTS_MARKER = "<!-- orrery:package-inputs:v1 -->"
MANUAL_CLOSE_MARKER = "<!-- orrery:legacy-manual-closeout:v1 -->"


def _parse_manual_closeout(raw):
    if MANUAL_CLOSE_MARKER not in raw:
        return None
    if raw.count(MANUAL_CLOSE_MARKER) != 1:
        raise ValueError('manual-closeout-duplicate-marker')
    if len(raw.encode('utf-8')) > MAX_DOCUMENT_BYTES:
        raise ValueError('manual-closeout-document-limit')
    match = re.match(r'\s*```json\s*\n(.*?)\n```', raw.split(MANUAL_CLOSE_MARKER, 1)[1], re.S)
    if not match:
        raise ValueError('manual-closeout-invalid-fence')
    from .operation_context import shape
    value = json.loads(match.group(1), object_pairs_hook=_object)
    schema = json.loads((Path(__file__).parent / 'schema/legacy-manual-closeout-v1.json').read_text(encoding='utf-8'))
    shape(value, schema)
    normalize_plan_path(value['authority_ref'])
    if datetime.fromisoformat(value['closed_at'].replace('Z', '+00:00')).tzinfo is None:
        raise ValueError('manual-closeout-time-needs-zone')
    keys = [(r['plan_id'], r['package_id']) for r in value['records']]
    if len(keys) != len(set(keys)):
        raise ValueError('manual-closeout-duplicate-package')
    return value


def _manual_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def _bind_manual_closeouts(documents, plans, progress, purposes):
    packages = {(p['plan_id'], r['package_id']): (r, p['source']) for p in plans for r in p['packages']}
    observations = {(r['plan_id'], r['package_id']): r for r in progress}
    scopes = {(r['plan_id'], r['package_id']): r for r in purposes}
    grouped = {}
    for document in documents:
        for row in document['records']:
            grouped.setdefault((row['plan_id'], row['package_id']), []).append((document, row))
    result = []
    for key, rows in grouped.items():
        document, row = rows[0]
        package, source = packages.get(key, ({}, {}))
        observed = observations.get(key, {})
        record = observed.get('observation') or {}
        reasons = []
        if len(rows) != 1:
            reasons.append('manual-closeout-conflicting-records')
        if (not package or document['source'].get('sha') != source.get('sha')
                or _manual_digest(package) != row['package_sha256']
                or scopes.get(key, {}).get('sha256') != row['scope_sha256']):
            reasons.append('manual-closeout-scope-changed-or-unavailable')
        if (observed.get('status') != 'recorded' or record.get('candidate_oid') != row['accepted_version']
                or record.get('acceptance_state') != 'accepted' or record.get('delivery_state') != 'delivered'):
            reasons.append('manual-closeout-acceptance-or-delivery-not-current')
        result.append({**row, 'status': 'closed' if not reasons else 'unknown', 'reasons': reasons,
            'batch_id': document['batch_id'], 'authority_ref': document['authority_ref'],
            'closed_at': document['closed_at'], 'source': document['source'],
            'basis': 'explicit-user-legacy-manual-closeout', 'execution_capability': False})
    return result


def _plan_blocks(raw: str) -> dict[str, dict[str, Any]]:
    """Only the documented, anchored Package block is a purpose declaration."""
    # Normalize only this parsing view; document bytes and source hashes stay raw.
    text = re.sub(r"(?ms)^```[^\n]*\n.*?^```[^\n]*$", "", raw.replace("\r\n", "\n"))
    next_package = r'^<a id="package-[A-Za-z0-9._-]+"></a>\s*\n### Package [A-Za-z0-9._-]+(?:: [^\n]+)?\n'
    pattern = re.compile(r'<a id="(package-[A-Za-z0-9._-]+)"></a>\s*\n### Package ([A-Za-z0-9._-]+)(?:: ([^\n]+))?\n(.*?)(?=^#{1,3} |' + next_package + r'|\Z)', re.M | re.S)
    result = {}
    for match in pattern.finditer(text):
        anchor, identity, title, body = match.groups()
        ids = re.findall(r"^Package ID: ([^\n]+)$", body, re.M)
        purposes = re.findall(r"^Purpose: ([^\n]+)$", body, re.M)
        decisions = re.findall(r"^Related decisions: ([^\n]+)$", body, re.M)
        if identity in result or ids != [identity] or len(purposes) != 1 or anchor != "package-" + identity:
            raise ValueError("plan-purpose-ambiguous-block")
        purpose = purposes[0].strip()
        if not 1 <= len(purpose) <= 240:
            raise ValueError("plan-purpose-length")
        result[identity] = {"purpose": purpose, "anchor": anchor, "title": title.strip() if title is not None else identity,
                            "decision_links": decisions[0] if len(decisions) == 1 else ""}
    return result


def _decision_links(text: str, path: str) -> list[dict[str, str]]:
    result = []
    for label, target in re.findall(r"\[([^\]\n]{1,160})\]\(([^\s)]+)\)", text):
        if any(c in target for c in (":", "\\", "%", "?")) or target.startswith("/"):
            continue
        relative, _, anchor = target.partition("#")
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), relative))
        try:
            normalize_plan_path(resolved)
        except ValueError:
            continue
        if resolved.startswith("docs/decisions/") and re.fullmatch(r"[A-Za-z0-9._-]*", anchor):
            result.append({"label": label, "path": resolved, "anchor": anchor})
    return result


class PlanDocumentReader:
    """Bounded exact-version docs reader; raw Markdown is inert display data."""

    def __init__(self, root: Path):
        self.root = root
        self.documents: dict[tuple[str, str], dict[str, Any]] = {}
        self.failures: dict[tuple[str, str], str] = {}
        self.requested: set[tuple[str, str]] = set()
        self.allowed: set[tuple[str, str]] = set()
        self.latest: dict[str, str] = {}
        self.lock = threading.RLock()

    def document(self, sha: str, path: str) -> dict[str, Any]:
        with self.lock:
            normalize_plan_path(path)
            if not OID.fullmatch(sha):
                raise ValueError("source-invalid-version")
            key = (sha, path)
            if key in self.documents:
                return self.documents[key]
            if key in self.failures:
                raise ValueError(self.failures[key])
            if key not in self.requested and len(self.requested) >= 8:
                raise ValueError("source-session-eight-document-limit")
            self.requested.add(key)
            try:
                current = self.root
                for part in path.split("/"):
                    current = current / part
                    if current.exists() or current.is_symlink():
                        info = current.lstat()
                        if current.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
                            raise ValueError("source-link-path-rejected")
                entry = _git(self.root, "ls-tree", "-z", sha, "--", path).rstrip("\0")
                metadata, separator, entry_path = entry.partition("\t")
                fields = metadata.split()
                if not separator or entry_path != path or len(fields) != 3 or fields[:2] not in (["100644", "blob"], ["100755", "blob"]):
                    raise ValueError("source-missing-or-nonregular-document")
                blob = fields[2]
                size = int(_git(self.root, "cat-file", "-s", blob))
                if size > MAX_DOCUMENT_BYTES:
                    raise ValueError("source-document-256k-limit")
                raw = _git(self.root, "cat-file", "blob", blob)
                if len(raw.encode("utf-8")) != size:
                    raise ValueError("source-byte-count-mismatch")
                result = {"sha": sha, "path": path, "blob": blob, "bytes": size,
                          "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(), "markdown": raw,
                          "title": next((line.lstrip("# ") for line in raw.splitlines() if line.startswith("# ")), path),
                          "kind": "决定" if path.startswith("docs/decisions/") else "实施计划"}
                self.documents[key] = result
                return result
            except (ValueError, OSError, UnicodeError, subprocess.SubprocessError) as error:
                self.failures[key] = str(error)
                raise ValueError(str(error)) from error

    def read(self, planning: Mapping[str, Any], *, plan_id: str, package_id: str, bound_sha: str,
             path: str, latest: bool = False) -> dict[str, Any]:
        with self.lock:
            plan = next((p for p in planning.get("plans", []) if p["plan_id"] == plan_id and p["source"]["sha"] == bound_sha), None)
            package = next((p for p in plan["packages"] if p["package_id"] == package_id), None) if plan else None
            if package is None:
                raise ValueError("source-binding-no-longer-published")
            root_path = normalize_plan_path(package["scope_ref"])
            self.allowed.add((bound_sha, root_path))
            sha = bound_sha
            if latest:
                if bound_sha not in self.latest:
                    config_path = self.root / ".project-orrery.json"
                    if config_path.stat().st_size > 512 * 1024:
                        raise ValueError("source-config-limit")
                    config = json.loads(config_path.read_text(encoding="utf-8"))
                    ref = config.get("collaboration", {}).get("integration_ref", "refs/heads/main")
                    if not isinstance(ref, str) or not re.fullmatch(r"refs/(heads|remotes)/[A-Za-z0-9._/-]+", ref):
                        raise ValueError("source-invalid-latest-ref")
                    self.latest[bound_sha] = _git(self.root, "rev-parse", "--verify", ref + "^{commit}")
                sha = self.latest[bound_sha]
                self.allowed.add((sha, root_path))
            # Resolve relationships from the Plan at the same version, never another revision.
            source = self.document(sha, root_path)
            decisions = _decision_links(source["markdown"], root_path)
            self.allowed.update((sha, item["path"]) for item in decisions)
            if (sha, path) not in self.allowed or path not in {root_path, *(d["path"] for d in decisions)}:
                raise ValueError("source-path-not-authorized")
            doc = self.document(sha, path)
            block = _plan_blocks(source["markdown"]).get(package_id)
            return {**doc, "version_mode": "latest" if latest else "bound", "bound_sha": bound_sha,
                    "anchor": block["anchor"] if block and path == root_path else "",
                    "related_decisions": decisions if path == root_path else [], "execution_capability": False}


def _plan_purposes(root: Path, plans: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    reader, result = PlanDocumentReader(root), []
    for plan in plans:
        for package in plan["packages"]:
            item = {"plan_id": plan["plan_id"], "package_id": package["package_id"],
                    "path": package["scope_ref"], "sha": plan["source"]["sha"]}
            try:
                doc = reader.document(item["sha"], item["path"])
                block = _plan_blocks(doc["markdown"]).get(package["package_id"])
                result.append({**item, "status": "available" if block else "purpose-block-missing",
                               "purpose": block["purpose"] if block else None, "anchor": block["anchor"] if block else "",
                               "sha256": doc["sha256"], "related_decisions": _decision_links(block["decision_links"], item["path"]) if block else []})
            except (ValueError, OSError) as error:
                result.append({**item, "status": str(error), "purpose": None, "anchor": ""})
    return result


def _parse_package_inputs(raw: str) -> dict[str, Any] | None:
    """Read the independent authored input contract, never runtime gate state."""
    if INPUTS_MARKER not in raw:
        return None
    if raw.count(INPUTS_MARKER) != 1:
        raise ValueError("package-inputs-duplicate-marker")
    match = re.match(r"\s*```json\s*\n(.*?)\n```", raw.split(INPUTS_MARKER, 1)[1], re.S)
    if not match:
        raise ValueError("package-inputs-invalid-fence")
    value = json.loads(match.group(1), object_pairs_hook=_object)
    schema = json.loads((Path(__file__).parent / "schema/workstream-package-inputs-v1.json").read_text(encoding="utf-8"))

    def validate(item: Any, spec: Mapping[str, Any]) -> None:
        if "const" in spec and (type(item) is not type(spec["const"]) or item != spec["const"]):
            raise ValueError("package-inputs-invalid-constant")
        if "enum" in spec and item not in spec["enum"]:
            raise ValueError("package-inputs-invalid-enum")
        kind = spec.get("type")
        if kind == "object":
            _fields(item, " ".join(spec["required"]))
            for key, part in spec["properties"].items():
                validate(item[key], part)
        elif kind == "array":
            if not isinstance(item, list) or not spec.get("minItems", 0) <= len(item) <= spec["maxItems"]:
                raise ValueError("package-inputs-array-limit")
            for part in item:
                validate(part, spec["items"])
        elif kind == "integer":
            if type(item) is not int or item < spec["minimum"]:
                raise ValueError("package-inputs-invalid-integer")
        elif kind == "string":
            if (not isinstance(item, str) or not spec.get("minLength", 0) <= len(item) <= spec.get("maxLength", 512)
                    or any(ord(c) < 32 or 127 <= ord(c) <= 159 for c in item)
                    or ("pattern" in spec and re.fullmatch(spec["pattern"], item) is None)):
                raise ValueError("package-inputs-invalid-string")

    validate(value, schema)
    for group in value["groups"]:
        for entry in group["inputs"]:
            for ref in entry["evidence_refs"]:
                normalize_plan_path(ref)
            if entry["observation"] != "unknown" and not entry["evidence_refs"]:
                raise ValueError("package-inputs-missing-evidence")
    return value


def _bind_package_inputs(documents: Sequence[Mapping[str, Any]], plans: Sequence[Mapping[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    result, diagnostics = [], []
    for document in documents:
        try:
            plan = next((p for p in plans if p["plan_id"] == document["plan_id"]), None)
            if plan is None or plan["revision"] != document["registry_revision"]:
                raise ValueError("package-inputs-registry-mismatch")
            if sum(d["plan_id"] == document["plan_id"] for d in documents) != 1:
                raise ValueError("package-inputs-conflicting-documents")
            packages = {p["package_id"]: p for p in plan["packages"]}
            group_ids, input_ids, stage_inputs, consumer_stages = set(), set(), set(), set()
            for group in document["groups"]:
                consumer = group["consumer_package_id"]
                stage_key = (consumer, group["stage"])
                if consumer not in packages or group["group_id"] in group_ids or stage_key in consumer_stages:
                    raise ValueError("package-inputs-invalid-group")
                group_ids.add(group["group_id"]); consumer_stages.add(stage_key)
                dependencies = {d["package_id"] for d in packages[consumer]["depends_on"]}
                for entry in group["inputs"]:
                    producer = entry["producer_package_id"]
                    key = (*stage_key, producer)
                    if producer not in dependencies or producer == consumer or entry["input_id"] in input_ids or key in stage_inputs:
                        raise ValueError("package-inputs-invalid-endpoint-or-duplicate")
                    input_ids.add(entry["input_id"]); stage_inputs.add(key)
            result.append(dict(document))
        except ValueError as error:
            diagnostics.append({"path": document["source"]["path"], "reason": str(error)})
    return result, diagnostics


def _parse_progress(raw: str) -> dict[str, Any] | None:
    """Strict independent author input; does not extend Plan v1 or task events."""
    if PROGRESS_MARKER not in raw:
        return None
    if raw.count(PROGRESS_MARKER) != 1:
        raise ValueError("package-progress-duplicate-marker")
    match = re.match(r"\s*```json\s*\n(.*?)\n```", raw.split(PROGRESS_MARKER, 1)[1], re.S)
    if not match:
        raise ValueError("package-progress-invalid-fence")
    value = json.loads(match.group(1), object_pairs_hook=_object)
    _fields(value, "schema_version contract_type observations")
    if type(value["schema_version"]) is not int or value["schema_version"] != 1 or value["contract_type"] != "workstream-package-progress":
        raise ValueError("package-progress-invalid-contract")
    schema = json.loads((Path(__file__).parent / "schema/workstream-package-progress-v1.json").read_text(encoding="utf-8"))
    rows = value["observations"]
    if not isinstance(rows, list) or len(rows) > schema["properties"]["observations"]["maxItems"]:
        raise ValueError("package-progress-observation-limit")
    item_schema = schema["properties"]["observations"]["items"]
    for row in rows:
        if (not isinstance(row, dict) or not set(item_schema["required"]) <= set(row)
                or not set(row) <= set(item_schema["properties"])):
            raise ValueError("package-progress-invalid-fields")
        for key, spec in item_schema["properties"].items():
            if key not in row:
                continue
            item = row[key]
            if "enum" in spec:
                valid = item in spec["enum"]
            elif "anyOf" in spec:
                valid = item is None or isinstance(item, str) and re.fullmatch(spec["anyOf"][0]["pattern"], item) is not None
            elif spec["type"] == "integer":
                valid = type(item) is int and item >= spec["minimum"]
            elif spec["type"] == "array":
                valid = (isinstance(item, list) and spec.get("minItems", 0) <= len(item) <= spec["maxItems"]
                         and all(isinstance(v, str) for v in item) and len(set(item)) == len(item))
                if valid:
                    part = spec["items"]
                    valid = all(re.fullmatch(part["pattern"], v) is not None if "pattern" in part
                                else part["minLength"] <= len(v) <= part["maxLength"] for v in item)
            else:
                valid = (isinstance(item, str) and spec.get("minLength", 0) <= len(item) <= spec.get("maxLength", 128)
                         and not any(ord(c) < 32 or 127 <= ord(c) <= 159 for c in item)
                         and ("pattern" not in spec or re.fullmatch(spec["pattern"], item) is not None))
            if not valid:
                raise ValueError("package-progress-invalid-" + key.replace("_", "-"))
        if row["source_class"] != "author-recorded":
            raise ValueError("package-progress-fixture-source-rejected")
        if not row["current_note"].strip():
            raise ValueError("package-progress-empty-note")
        if "purpose" in row and not row["purpose"].strip():
            raise ValueError("package-progress-empty-purpose")
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", row["recorded_at"]):
                raise ValueError()
            stamp = datetime.fromisoformat(row["recorded_at"].replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                raise ValueError()
            for ref in row["evidence_refs"]:
                normalize_plan_path(ref)
        except ValueError as error:
            raise ValueError("package-progress-invalid-evidence-or-time") from error
    return value


def _bind_progress(documents: Sequence[Mapping[str, Any]], plans: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Keep every observation; never select a winner across conflicts/bindings."""
    registry = {(p["plan_id"], item["package_id"]): p["revision"] for p in plans for item in p["packages"]}
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for document in documents:
        for row in document["observations"]:
            grouped.setdefault((row["plan_id"], row["package_id"]), []).append({**row, "source": document["source"]})
    result = []
    for key, rows in sorted(grouped.items()):
        reasons = []
        if key not in registry:
            reasons.append("package-not-in-registry")
        elif any(row["registry_revision"] != registry[key] for row in rows):
            reasons.append("registry-revision-mismatch")
        versions = [(r["registry_revision"], r["observation_revision"]) for r in rows]
        if len(set(versions)) != len(versions):
            reasons.append("duplicate-or-conflicting-observation")
        bound = [r for r in rows if r["registry_revision"] == registry.get(key)]
        result.append({"plan_id": key[0], "package_id": key[1], "status": "conflicting" if reasons else "recorded",
                       "observation": max(bound, key=lambda r: r["observation_revision"]) if bound and not reasons else None,
                       "observations": rows, "diagnostics": reasons, "execution_capability": False})
    return result


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, timeout=15,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode:
        raise ValueError("planning-source-unavailable")
    text = result.stdout.decode("utf-8", errors="strict")
    return text if args[:2] == ("cat-file", "blob") else text.strip()


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("planning-duplicate-field")
        value[key] = item
    return value


def _fields(value: Any, fields: str) -> None:
    if not isinstance(value, dict) or set(value) != set(fields.split()):
        raise ValueError("planning-invalid-fields")


def _id(value: Any) -> str:
    if not isinstance(value, str) or not SAFE_ID.fullmatch(value):
        raise ValueError("planning-invalid-id")
    return value


def _label(value: Any) -> str:
    if (not isinstance(value, str) or not value.strip() or len(value) > 200
            or any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in value)):
        raise ValueError("planning-invalid-label")
    return value


def normalize_plan_path(value: Any) -> str:
    if (not isinstance(value, str) or len(value) > 400 or not value.startswith("docs/")
            or not value.endswith(".md") or "\\" in value
            or not re.fullmatch(r"[A-Za-z0-9._/-]+", value)
            or any(part in {"", ".", ".."} for part in value.split("/"))):
        raise ValueError("planning-invalid-path")
    return value


def planning_input_paths(inputs: Sequence[str] | None = None) -> list[str]:
    if inputs is None:
        raw = os.environ.get("ORRERY_PLANNING_INPUTS", ";".join(DEFAULT_PLANNING_INPUTS))
        if len(raw) > 3208:
            raise ValueError("planning-input-limit")
        inputs = raw.split(";") if raw else []
    if isinstance(inputs, str) or len(inputs) > 8:
        raise ValueError("planning-input-limit")
    paths = [normalize_plan_path(value) for value in inputs]
    if len(set(paths)) != len(paths):
        raise ValueError("planning-duplicate-input")
    return paths


def _authority(root: Path, exact_sha: str | None) -> str:
    explicit = exact_sha or os.environ.get("ORRERY_PLANNING_AUTHORITY_SHA")
    if explicit:
        if not OID.fullmatch(explicit):
            raise ValueError("planning-invalid-authority")
        if _git(root, "cat-file", "-t", explicit) != "commit":
            raise ValueError("planning-invalid-authority")
        return explicit
    path = root / ".project-orrery.json"
    if path.stat().st_size > 512 * 1024:
        raise ValueError("planning-config-limit")
    config = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_object)
    ref = config.get("collaboration", {}).get("integration_ref", "refs/heads/main")
    if not isinstance(ref, str) or not re.fullmatch(r"refs/(heads|remotes)/[A-Za-z0-9._/-]+", ref):
        raise ValueError("planning-invalid-integration-ref")
    sha = _git(root, "rev-parse", "--verify", ref + "^{commit}")
    if not OID.fullmatch(sha):
        raise ValueError("planning-invalid-authority")
    return sha


def _parse_annotation(raw: str) -> dict[str, Any] | None:
    count = raw.count(MARKER)
    if not count:
        return None
    if count != 1:
        raise ValueError("planning-duplicate-marker")
    match = re.match(r"\s*```json\s*\n(.*?)\n```", raw.split(MARKER, 1)[1], re.S)
    if not match:
        raise ValueError("planning-invalid-fence")
    value = json.loads(match.group(1), object_pairs_hook=_object)
    _fields(value, "schema_version plan_id revision packages")
    if type(value["schema_version"]) is not int or value["schema_version"] != 1:
        raise ValueError("planning-invalid-version")
    _id(value["plan_id"])
    if type(value["revision"]) is not int or not 1 <= value["revision"] <= 999999999:
        raise ValueError("planning-invalid-revision")
    packages = value["packages"]
    if not isinstance(packages, list) or not 1 <= len(packages) <= 64:
        raise ValueError("planning-package-limit")
    ids: set[str] = set()
    for package in packages:
        _fields(package, "package_id label line scope_ref depends_on task_ids")
        identifier = _id(package["package_id"])
        if identifier in ids:
            raise ValueError("planning-duplicate-package")
        ids.add(identifier)
        _label(package["label"])
        if not re.search(r"[\u3400-\u9fff]", package["label"]):
            raise ValueError("planning-label-not-chinese")
        _label(package["line"])
        normalize_plan_path(package["scope_ref"])
        task_ids = package["task_ids"]
        if not isinstance(task_ids, list) or len(task_ids) > 8:
            raise ValueError("planning-task-limit")
        if len({_id(item) for item in task_ids}) != len(task_ids):
            raise ValueError("planning-duplicate-task-mapping")
        dependencies = package["depends_on"]
        if not isinstance(dependencies, list) or len(dependencies) > 128:
            raise ValueError("planning-dependency-limit")
        endpoints = set()
        for edge in dependencies:
            _fields(edge, "package_id condition")
            endpoint = _id(edge["package_id"])
            if endpoint in endpoints:
                raise ValueError("planning-duplicate-dependency")
            endpoints.add(endpoint)
            if edge["condition"] not in {"delivery", "interface-ready"}:
                raise ValueError("planning-invalid-condition")
    incoming = {p["package_id"]: {e["package_id"] for e in p["depends_on"]} for p in packages}
    if sum(map(len, incoming.values())) > 128:
        raise ValueError("planning-dependency-limit")
    if any(not deps <= ids for deps in incoming.values()):
        raise ValueError("planning-unknown-endpoint")
    remaining = dict(incoming)
    while remaining:
        ready = {identifier for identifier, deps in remaining.items() if not deps}
        if not ready:
            raise ValueError("planning-cycle")
        remaining = {identifier: deps - ready for identifier, deps in remaining.items() if identifier not in ready}
    return value


def read_planning_inputs(project_root: Path, *, inputs: Sequence[str] | None = None,
                         authority_sha: str | None = None) -> dict[str, Any]:
    """Shared parser/fingerprint input; only committed blobs, never working Plans."""
    sources: list[dict[str, Any]] = []
    plans: list[dict[str, Any]] = []
    diagnostics: list[str] = []
    sha = None
    paths: list[str] = []
    conditions: list[dict[str, Any]] = []
    condition_diagnostics: list[dict[str, str]] = []
    progress_documents: list[dict[str, Any]] = []
    progress_diagnostics: list[dict[str, str]] = []
    input_documents: list[dict[str, Any]] = []
    input_diagnostics: list[dict[str, str]] = []
    manual_documents = []
    manual_diagnostics = []
    try:
        paths = planning_input_paths(inputs)
        if paths:
            sha = _authority(Path(project_root), authority_sha)
        reader = CommittedSources(lambda *args: _git(project_root, *args), normalize_plan_path,
                                  [(sha, path) for path in paths])
        for path in paths:
            source, raw = reader.document(sha, path)
            if (MARKER in raw or PROGRESS_MARKER in raw or INPUTS_MARKER in raw or MANUAL_CLOSE_MARKER in raw) and source["bytes"] > MAX_DOCUMENT_BYTES:
                raise ValueError("planning-document-limit")
            sources.append(source)
            try:
                manual = _parse_manual_closeout(raw)
                if manual is not None:
                    manual_documents.append({**manual, 'source': source})
            except (ValueError, OSError, TypeError, UnicodeError, RecursionError) as error:
                manual_diagnostics.append({'path': path, 'reason': str(error)})
            try:
                package_input = _parse_package_inputs(raw)
                if package_input is not None:
                    input_documents.append({**package_input, "source": source})
            except (ValueError, OSError, TypeError, UnicodeError, RecursionError) as error:
                input_diagnostics.append({"path": path, "reason": str(error)})
            try:
                progress = _parse_progress(raw)
                if progress is not None:
                    progress_documents.append({**progress, "source": source})
            except (ValueError, OSError, TypeError, UnicodeError, RecursionError) as error:
                progress_diagnostics.append({"path": path, "reason": str(error)})
            try:
                condition = parse_conditions(raw)
                if condition is not None:
                    conditions.append(resolve_conditions(condition, source, reader))
            except (ValueError, OSError, UnicodeError, subprocess.SubprocessError) as error:
                condition_diagnostics.append({"path": path, "reason": str(error)})
            annotation = _parse_annotation(raw)
            if annotation is None:
                if PROGRESS_MARKER not in raw and INPUTS_MARKER not in raw and MANUAL_CLOSE_MARKER not in raw and not any(item["source"]["path"] == path for item in conditions):
                    diagnostics.append("planning-marker-absent")
            else:
                plans.append({**annotation, "source": source,
                              "source_context": raw.split(MARKER, 1)[0].strip()[:8000]})
        if len({p["plan_id"] for p in plans}) != len(plans):
            raise ValueError("planning-duplicate-plan")
        if sum(len(p["packages"]) for p in plans) > 64:
            raise ValueError("planning-package-limit")
        package_ids = [item["package_id"] for p in plans for item in p["packages"]]
        if len(set(package_ids)) != len(package_ids):
            raise ValueError("planning-duplicate-package")
        if sum(len(item["depends_on"]) for p in plans for item in p["packages"]) > 128:
            raise ValueError("planning-dependency-limit")
    except (ValueError, OSError, UnicodeError, subprocess.SubprocessError, TypeError, RecursionError) as error:
        code = str(error)
        diagnostics.append(code if re.fullmatch(r"planning-[a-z-]+", code) else "planning-source-unavailable")
        plans = []  # Partial/invalid planning is not an executable empty DAG.
    degraded = any(code != "planning-marker-absent" for code in diagnostics)
    loaded_paths = {plan["source"]["path"] for plan in plans} | {item["source"]["path"] for item in conditions}
    loaded_paths.update(item["source"]["path"] for item in progress_documents)
    progress = _bind_progress(progress_documents, plans)
    package_inputs, binding_diagnostics = _bind_package_inputs(input_documents, plans)
    input_diagnostics.extend(binding_diagnostics)
    loaded_paths.update(item["source"]["path"] for item in package_inputs)
    progress_degraded = bool(progress_diagnostics or any(item["diagnostics"] for item in progress))
    purposes = _plan_purposes(Path(project_root), plans)
    manual_scopes = []
    manual_reader = PlanDocumentReader(Path(project_root))
    for document in manual_documents:
        try:
            manual_reader.document(document['source']['sha'], document['authority_ref'])
        except (ValueError, OSError):
            manual_diagnostics.append({'path': document['source']['path'], 'reason': 'manual-closeout-authority-source-unavailable'})
    selected = {(r['plan_id'], r['package_id']) for d in manual_documents for r in d['records']}
    for plan in plans:
        for package in plan['packages']:
            if (plan['plan_id'], package['package_id']) not in selected:
                continue
            try:
                doc = manual_reader.document(plan['source']['sha'], package['scope_ref'])
                manual_scopes.append({'plan_id': plan['plan_id'], 'package_id': package['package_id'], 'sha256': doc['sha256']})
            except (ValueError, OSError):
                pass  # Binding below remains unknown, never closed.
    manual_closures = _bind_manual_closeouts(manual_documents, plans, progress, manual_scopes) if not manual_diagnostics else []
    loaded_paths.update(item['source']['path'] for item in manual_documents)
    read_paths = {source["path"] for source in sources}
    source_coverage = [{"path": path, "status": "loaded" if path in loaded_paths else
                       "rejected-or-unread" if degraded or any(d["path"] == path for d in progress_diagnostics + input_diagnostics) else
                       "annotation-missing" if path in read_paths else "unread"}
                      for path in paths]
    return {"status": "degraded" if degraded or condition_diagnostics or progress_degraded or input_diagnostics else "ready" if (plans or conditions) and not diagnostics else "unavailable",
            "authority_sha": sha, "sources": sources, "plans": plans,
            "delivery_conditions": conditions, "delivery_condition_diagnostics": condition_diagnostics,
            "package_progress": progress, "package_progress_diagnostics": progress_diagnostics,
            "package_inputs": package_inputs, "package_input_diagnostics": input_diagnostics,
            "plan_purposes": purposes,
            "manual_closures": manual_closures, "manual_closeout_diagnostics": manual_diagnostics,
            "configured_input_count": len(paths), "diagnostics": diagnostics,
            "source_coverage": source_coverage, "discovery_scope": "explicit-config-only",
            "all_effective_plans_discovered": False,
            "read_only": True, "writes_performed": False, "network_performed": False,
            "execution_capability": False}


def has_task_observation(node: Mapping[str, Any] | None, *, history: Mapping[str, Any] | None = None,
                         observations: Sequence[Mapping[str, Any]] = ()) -> bool:
    """Identity/relationship existence alone is not a task-state observation."""
    return bool(history or observations or (node and node.get("origin") in {
        "native", "session", "legacy-session-projection", "workstream-history-index",
        "retired-session-archive", "archived-session-lineage-projection",
    }))


def collect_planning_context(project_root: Path, *, graph: Mapping[str, Any],
                             catalog: Mapping[str, Any], participation: Mapping[str, Any],
                             succession_plan: Mapping[str, Any]) -> dict[str, Any]:
    """Keep task identity, status observations and planning mappings independent."""
    planning = read_planning_inputs(project_root)
    duplicate_conflicts: dict[str, set[str]] = {}

    def index(items: Sequence[Mapping[str, Any]], source: str) -> dict[str, Mapping[str, Any]]:
        result: dict[str, Mapping[str, Any]] = {}
        for item in items:
            identifier = item["workstream_id"]
            if identifier in result and item != result[identifier]:
                duplicate_conflicts.setdefault(identifier, set()).add(source + "-duplicate-observation")
            else:
                result[identifier] = item
        return result

    nodes = index(graph.get("nodes", []), "graph")
    identities = index(catalog.get("items", []), "catalog")
    mapped = {identifier for plan in planning["plans"] for package in plan["packages"] for identifier in package["task_ids"]}
    actual = []
    for identifier in sorted(set(nodes) | set(identities) | mapped):
        node, identity = nodes.get(identifier), identities.get(identifier, {})
        v2 = identity.get("v2") or {}
        events = v2.get("events", []) if v2.get("registered_v2") else []
        registration = events[0]["payload"] if events else {}
        observations = [{"source_class": e["source_class"], "occurred_at": e["occurred_at"],
                         "event_id": e.get("event_id"), "revision": e.get("revision"),
                         "evidence_refs": e["evidence_refs"], "payload": e["payload"]}
                        for e in events if e["event_type"] == "status-observed"]
        bindings = [e["payload"] for e in events if e["event_type"] == "binding-observed"]
        declarations = [{key: event.get(key) for key in
                         ("worktree_id", "workstream_role", "participation_state", "claim_state", "head_oid", "recorded_at")}
                        for event in participation.get("current_events", [])
                        if event.get("workstream_id") == identifier]
        deliveries = [{key: e.get(key) for key in
                       ("source_class", "event_id", "revision", "occurred_at", "evidence_refs", "payload")}
                      for e in events if e["event_type"] == "delivery-referenced"]
        history = identity.get("v1") or {}
        conflicts = list(identity.get("source_conflicts", [])) + sorted(duplicate_conflicts.get(identifier, set()))
        if node and observations:
            last = observations[-1]["payload"]
            if any(last.get(axis) != node.get(axis) for axis in ("lifecycle_phase", "runtime_condition", "head_oid")):
                conflicts.append("graph-v2-observation")
        actual.append({"workstream_id": identifier,
                       "label": registration.get("label") or history.get("display", {}).get("label") or identifier,
                       "record_present": bool(node or identity), "registered_v2": bool(v2.get("registered_v2")),
                       "task_observation_present": has_task_observation(node, history=history.get("historical_state"), observations=observations),
                       "sources": sorted(set(identity.get("sources", [])) | ({node.get("origin", "graph")} if node else set())),
                       "primary_subsystem_id": (node or {}).get("primary_subsystem_id") or registration.get("primary_subsystem_id"),
                       "graph_observation": ({axis: node.get(axis) for axis in
                            ("lifecycle_phase", "runtime_condition", "evidence_freshness", "scope_status", "origin", "head_oid", "source_links")} if node else None),
                       "history_observation": history.get("historical_state"),
                       "history_observation_source": ({key: history.get(key) for key in
                            ("revision", "git", "references")} if history else None),
                       "identity_observation": observations[-1] if observations else None,
                       "identity_observations": observations[-8:],
                       "candidate_bindings": bindings[-8:], "deliveries": deliveries[-8:],
                       "participation_declarations": declarations,
                       "source_conflicts": sorted(set(conflicts)), "diagnostics": v2.get("diagnostics", []),
                       "evidence_status": "unknown", "execution_capability": False})
    condition_context = delivery_condition_context(planning, actual, auxiliary_sessions=graph.get("auxiliary_sessions", []))
    return {"schema_version": 1, "contract_type": "workstream-planning-context",
            "delivery_conditions": condition_context,
            "planning": planning, "actual_tasks": actual,
            "coverage": {"actual_identity_count": sum(t["record_present"] for t in actual),
                         "v1_saved_history_count": sum(bool(item.get("v1")) for item in identities.values()),
                         "v2_registered_count": sum(t["registered_v2"] for t in actual),
                         "v2_unregistered_count": sum(t["record_present"] and not t["registered_v2"] for t in actual),
                         "mapped_task_count": len(mapped), "missing_mapped_task_count": sum(not t["record_present"] for t in actual),
                         "catalog_status": catalog.get("status", "unknown"),
                         "planning_discovery_scope": "explicit-config-only",
                         "all_effective_plans_discovered": False,
                         "planning_source_coverage": planning["source_coverage"],
                         "unmapped_packages": [{"plan_id": plan["plan_id"], "package_id": package["package_id"],
                                                "label": package["label"], "source": plan["source"],
                                                "reason": "explicit-task-mapping-absent"}
                                               for plan in planning["plans"] for package in plan["packages"]
                                               if not package["task_ids"]]},
            "diagnostics": list(catalog.get("diagnostics", [])),
            "participation": {"chain_count": participation.get("chain_count", 0), "read_only": True},
            "blocking_dependencies": list(succession_plan.get("blocking_dependencies", [])),
            "unknown_workstream_ids": list(graph.get("unknown_workstream_ids", [])),
            "conflicts": list(graph.get("pair_constraints", [])),
            "read_only": True, "writes_performed": False, "network_performed": False,
            "execution_capability": False}


def delivery_condition_context(planning: Mapping[str, Any], actual: Sequence[Mapping[str, Any]], *,
                               auxiliary_sessions: Sequence[Mapping[str, Any]] = ()) -> dict[str, Any]:
    """Join only existing identities; catalog delivery schema lacks requirement binding."""
    identities = {task["workstream_id"] for task in actual if task["record_present"]}
    # Folded auxiliary identities are real endpoints, not new primary task records.
    auxiliary: dict[str, Mapping[str, Any]] = {}
    auxiliary_conflicts: set[str] = set()
    for observation in auxiliary_sessions:
        identifier = observation.get("auxiliary_workstream_id")
        if (not isinstance(identifier, str) or not SAFE_ID.fullmatch(identifier)
                or observation.get("parent_workstream_id") not in identities
                or observation.get("participation_state") not in {"active", "consumed", "retired"}
                or observation.get("claim_state") not in {"active", "released"}):
            continue
        if identifier in auxiliary and observation != auxiliary[identifier]:
            auxiliary_conflicts.add(identifier)
        auxiliary[identifier] = observation
    auxiliary = {key: value for key, value in auxiliary.items() if key not in auxiliary_conflicts and key not in identities}
    endpoint_ids = identities | auxiliary.keys()
    requirements, groups, seen, duplicate = [], [], set(), set()
    for document in planning.get("delivery_conditions", []):
        for item in document["evaluation"]["requirements"]:
            key = item["requirement_id"]
            if key in seen:
                duplicate.add(key)
            seen.add(key)
            requirement = item["requirement"]
            missing = [requirement[key] for key in ("producer_workstream_id", "consumer_workstream_id")
                       if requirement[key] not in endpoint_ids]
            requirements.append({**item, "missing_endpoint_ids": missing})
        groups.extend(document["evaluation"]["groups"])
    # Ambiguous cross-document IDs are retained in raw inputs, not rendered as a selected winner.
    requirements = [item for item in requirements if item["requirement_id"] not in duplicate]
    group_ids = [group["group_id"] for group in groups]
    duplicate_groups = {key for key in group_ids if group_ids.count(key) > 1}
    groups = [group for group in groups if not set(group["members"]) & duplicate and group["group_id"] not in duplicate_groups]
    referenced = {item["requirement"][key] for item in requirements
                  for key in ("producer_workstream_id", "consumer_workstream_id")}
    return {"requirements": requirements, "groups": groups,
            "auxiliary_endpoints": [dict(auxiliary[key]) for key in sorted(referenced & auxiliary.keys())],
            "diagnostics": list(planning.get("delivery_condition_diagnostics", [])) +
                           [{"reason": "conflicting-auxiliary-endpoint", "workstream_id": key} for key in sorted(auxiliary_conflicts)] +
                           [{"reason": "duplicate-cross-document-requirement", "requirement_id": key} for key in sorted(duplicate)] +
                           [{"reason": "duplicate-cross-document-group", "group_id": key} for key in sorted(duplicate_groups)],
            "catalog_delivery_gaps": [{"workstream_id": task["workstream_id"],
                                       "reason": "catalog-delivery-lacks-consumer-requirement-revision-binding",
                                       "delivery_count": len(task.get("deliveries", []))}
                                      for task in actual if task.get("deliveries")],
            "all_requirements_discovered": False, "read_only": True, "execution_capability": False}


def collect_project_planning_context(project_root: Path, *, include_sources: bool = False) -> dict[str, Any]:
    """Collect the shared Core snapshot; consumers may reuse its source objects.

    No Observatory dependency, writer, source-text scan or task creation. Missing
    sources remain explicit; an empty degraded observation is not 'no tasks'.
    """
    from .workstream_relations import load_relation_graph, build_succession_plan, relation_storage_root
    from .workstream_history import inspect_workstream_catalog, inspect_workstream_history
    from .worktree_participation import inspect_all_worktree_participation

    root = Path(project_root).resolve()
    diagnostics: list[str] = []

    def read(name: str, reader: Any, fallback: dict[str, Any]) -> dict[str, Any]:
        try:
            return reader(root)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            diagnostics.append(name + "-source-unavailable")
            return fallback

    graph = read("graph", load_relation_graph, {"nodes": [], "edges": [], "status": "degraded"})
    graph_valid = bool(graph.get("graph_hash") and graph.get("validation", {}).get("valid") is True)
    if graph.get("graph_hash") and not graph_valid:
        diagnostics.append("graph-validation-failed")
    catalog = read("catalog", inspect_workstream_catalog, {"items": [], "status": "degraded", "diagnostics": ["catalog-source-unavailable"]})
    participation = read("participation", inspect_all_worktree_participation, {"current_events": [], "chain_count": 0, "status": "degraded"})
    history = read("history", inspect_workstream_history, {"records": [], "status": "degraded"})
    succession = build_succession_plan(graph) if graph.get("graph_hash") else {"blocking_dependencies": []}
    context = collect_planning_context(root, graph=graph, catalog=catalog,
                                       participation=participation, succession_plan=succession)
    context["diagnostics"] = sorted(set(context["diagnostics"] + diagnostics))
    context["status"] = "degraded" if (diagnostics or not graph_valid or catalog.get("status") == "degraded"
                                          or context["planning"]["status"] == "degraded"
                                          or any(item["source_conflicts"] for item in context["actual_tasks"])) else "ready"
    context["coverage"]["native_relation_root_present"] = relation_storage_root(root).is_dir()
    context["source_statuses"] = {"graph": "ready" if graph_valid else "degraded",
                                  "catalog": catalog.get("status", "unknown"),
                                  "history": history.get("status", "unknown"),
                                  "participation": "degraded" if "participation-source-unavailable" in diagnostics else "read-only"}
    context["source_version"] = hashlib.sha256(json.dumps(
        {"graph": graph, "catalog": catalog, "participation": participation, "planning": context["planning"]},
        ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")).hexdigest()
    context["source_mode"] = "fixed-authority" if os.environ.get("ORRERY_PLANNING_AUTHORITY_SHA") else "committed-integration-ref"
    context["auxiliary_sessions"] = list(graph.get("auxiliary_sessions", []))
    if include_sources:
        context["_sources"] = {"graph": graph, "catalog": catalog, "workstream_history": history,
                                "worktree_participation": participation, "succession_plan": succession}
    return context
