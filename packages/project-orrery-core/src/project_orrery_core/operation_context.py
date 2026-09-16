"""Opaque, revocable capabilities for isolated and explicitly admitted local hosts."""
from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
import os
import re
import uuid
import weakref
from pathlib import Path

from . import feedback_coverage as feedback
from .schema import _read_schema

CONTEXT_SCHEMA = _read_schema("task-operation-context-v1.json")
MAX_BYTES = 128 * 1024
_CAPABILITIES = weakref.WeakKeyDictionary()


class OperationError(ValueError):
    pass


class NeedsRevalidation(OperationError):
    pass


def canonical(value):
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    except (TypeError, ValueError, RecursionError) as exc:
        raise OperationError("invalid bounded JSON") from exc


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def shape(value, rule):
    """Evaluate only the vocabulary used by the integrator-owned resources."""
    for union in ("anyOf", "oneOf"):
        if union in rule:
            successes = 0
            for child in rule[union]:
                try:
                    shape(value, child)
                    successes += 1
                except OperationError:
                    pass
            if not successes or (union == "oneOf" and successes != 1):
                raise OperationError("schema union mismatch")
    if "const" in rule and (type(value) is not type(rule["const"]) or value != rule["const"]):
        raise OperationError("schema constant mismatch")
    if "enum" in rule and value not in rule["enum"]:
        raise OperationError("schema enum mismatch")
    if 'not' in rule:
        try:
            shape(value, rule['not'])
        except OperationError:
            pass
        else:
            raise OperationError('schema excluded value')
    kinds = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool, "null": type(None)}
    if "type" in rule and type(value) is not kinds[rule["type"]]:
        raise OperationError("schema type mismatch")
    if isinstance(value, dict):
        props = rule.get("properties", {})
        if not set(rule.get("required", [])).issubset(value) or (rule.get("additionalProperties") is False and set(value)-set(props)):
            raise OperationError("schema field mismatch")
        for key in props.keys() & value.keys():
            shape(value[key], props[key])
    elif isinstance(value, list):
        if not rule.get("minItems", 0) <= len(value) <= rule.get("maxItems", 256):
            raise OperationError("schema array limit")
        if rule.get("uniqueItems") and len({canonical(x) for x in value}) != len(value):
            raise OperationError("duplicate array item")
        for item in value:
            shape(item, rule.get("items", {}))
    elif isinstance(value, str):
        if not rule.get("minLength", 0) <= len(value) <= rule.get("maxLength", 512):
            raise OperationError("schema string limit")
        if "pattern" in rule and re.fullmatch(rule["pattern"], value) is None:
            raise OperationError("schema string pattern")
        if rule.get("format") == "date-time":
            timestamp(value)
    elif type(value) is int and not rule.get("minimum", value) <= value <= rule.get("maximum", value):
        raise OperationError("schema integer limit")
    for child in rule.get("allOf", []):
        shape(value, child)
    if "if" in rule:
        try:
            shape(value, rule["if"])
            branch = "then"
        except OperationError:
            branch = "else"
        shape(value, rule.get(branch, {}))


def timestamp(value):
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.utcoffset() is None:
            raise ValueError()
        return parsed
    except (ValueError, AttributeError) as exc:
        raise OperationError("timezone timestamp required") from exc


def privacy(value):
    if isinstance(value, dict):
        for child in value.values():
            privacy(child)
    elif isinstance(value, list):
        for child in value:
            privacy(child)
    elif isinstance(value, str):
        if (any(ord(c) < 32 for c in value) or value.startswith(("/", "\\", "~"))
                or re.match(r"^[A-Za-z]:", value) or "\\" in value or "://" in value
                or any(p in {".", ".."} for p in value.split("/"))
                or re.search(r"(?i)(?<![A-Za-z0-9_])(?:sk-|ghp_|github_pat_|bearer\s)|prompt|transcript", value)):
            raise OperationError("private content or unsafe reference")


def read_json(path):
    feedback._ancestors(path.parent)
    feedback._safe(path, directory=False)
    try:
        with path.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise OperationError("record byte limit")
        return json.loads(raw, object_pairs_hook=feedback._no_duplicates)
    except (ValueError, OSError, RecursionError) as exc:
        raise OperationError("invalid stored JSON") from exc


def publish(path, value):
    feedback._ancestors(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.parent / f".pending-{uuid.uuid4().hex}.tmp"
    try:
        payload = canonical(value)
        if len(payload) > MAX_BYTES:
            raise OperationError("record byte limit")
        with temporary.open("xb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if os.path.lexists(path):
            raise OperationError("immutable record already exists")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


class OperationContext:
    __slots__ = ("__weakref__",)


class IsolatedOperationHost:
    """Test adapter with independent authority/evidence; never adopts a directory."""
    def __init__(self, catalog):
        privacy(catalog)
        if (len(canonical(catalog)) > MAX_BYTES or not isinstance(catalog, dict)
                or set(catalog) not in ({"packages", "policy"}, {"packages", "policy", "catalog_version"})):
            raise OperationError("invalid fixture catalog")
        if not 1 <= len(catalog["packages"]) <= 32:
            raise OperationError("fixture package limit")
        self.catalog = copy.deepcopy(catalog)
        self._fixture = feedback.isolated_feedback_fixture([])
        self.root = self._fixture.root
        self.private = self.root / ".git" / "orrery"
        self.store = self.private / "task-operations-v1"
        self.sources = {}
        self.revoked = set()
        self.active = True
        self._source_hashes = {}
        self.issuances = {}

    def evidence(self, reference, value):
        privacy(reference)
        privacy(value)
        if reference in self.sources or len(self.sources) >= 256:
            raise OperationError("fixture evidence is immutable and bounded")
        path = self.private / "operation-evidence" / (digest(reference) + ".json")
        publish(path, value)
        self.sources[reference] = path
        self._source_hashes[reference] = digest(value)
        return digest(value)

    def close(self):
        self.active = False
        self._fixture.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


def prepare_operation_context(*, fixture=None, actor_ref=None, host_ref="fixture-host", context_ref=None,
                              project_root=None, **local_arguments):
    if project_root is not None:
        if fixture is not None or context_ref is not None:
            raise OperationError("local prepare cannot adopt a fixture or caller descriptor")
        from .local_operation_adapter import prepare_local_context
        return prepare_local_context(project_root, actor_ref=actor_ref, host_ref=host_ref, **local_arguments)
    if type(fixture) is not IsolatedOperationHost:
        return {"status": "unsupported", "reason": "real-project/source adapter unavailable",
                "context": None, "execution_capability": False, "git_calls": 0}
    if context_ref is not None:
        return {"status": "needs-revalidation", "reason": "serialized context cannot issue capability",
                "context": None, "execution_capability": False, "git_calls": 0}
    from .task_operations import validate_catalog
    validate_catalog(fixture.catalog)
    if host_ref != "fixture-host":
        raise OperationError("host identity does not match supported adapter")
    fixture._fixture._check(fixture.root)  # Exactly one bounded Git locator call, only at prepare.
    policy = fixture.catalog["policy"]
    if actor_ref not in policy["actors"] or not policy["agent_transcription"]:
        raise OperationError("actor not authorized by fixture project policy")
    fixture.store.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc)
    identity = "context-" + uuid.uuid4().hex
    record = {"schema_version": 1, "contract_type": "task-operation-context", "context_id": identity,
        "context_revision": 1, "project_ref": "isolated-project", "worktree_ref": "isolated-worktree",
        "actor_ref": actor_ref, "host_ref": host_ref, "policy_ref": policy["ref"], "policy_sha256": digest(policy),
        "scope_ref": "operation-scope", "scope_revision": 1, "scope_sha256": digest(fixture.catalog["packages"]),
        "authority_sha": fixture.catalog["packages"][0]["binding"]["authority_sha"],
        "registry_ref": "fixture:registry", "registry_sha256": digest(fixture.catalog["packages"]),
        "store_ref": "task-operations-v1", "prepared_at": now.isoformat(),
        "expires_at": (now + dt.timedelta(hours=1)).isoformat(), "evidence_refs": [policy["ref"]]}
    record["context_sha256"] = digest(record)
    shape(record, CONTEXT_SCHEMA)
    privacy(record)
    path = fixture.private / "operation-contexts" / (identity + ".json")
    catalog_path = path.with_suffix(".catalog.json")
    publish(catalog_path, fixture.catalog)
    publish(path, record)
    fixture.issuances[identity] = {"record": copy.deepcopy(record), "catalog_hash": digest(fixture.catalog)}
    context = OperationContext()
    _CAPABILITIES[context] = {"host": fixture, "record": record, "path": path, "catalog_hash": digest(fixture.catalog),
                              "store_identity": (fixture.store.stat().st_dev, fixture.store.stat().st_ino)}
    return {"status": "ready", "context": context, "descriptor": copy.deepcopy(record),
            "currentness_scope": "legacy-isolated", "source_write_authority": "not-granted",
            "execution_capability": False, "isolated_write_capability": True, "git_calls": 1}


def require_context(context):
    if type(context) is not OperationContext or context not in _CAPABILITIES:
        raise NeedsRevalidation("needs-revalidation: opaque capability required")
    state = _CAPABILITIES[context]
    host, record = state["host"], state["record"]
    from .local_operation_adapter import _LocalHost
    if type(host) is _LocalHost:
        try:
            return host.validate(state)
        except (OSError, ValueError) as exc:
            raise NeedsRevalidation("needs-revalidation: local context input or storage changed") from exc
    if (host.root != host._fixture._owned_root or host.private != host.root / ".git" / "orrery"
            or host.store != host.private / "task-operations-v1"):
        raise NeedsRevalidation("needs-revalidation: controlled locator changed")
    if (not host.active or record["context_id"] in host.revoked or digest(host.catalog) != state["catalog_hash"]
            or dt.datetime.now(dt.timezone.utc) >= timestamp(record["expires_at"])):
        raise NeedsRevalidation("needs-revalidation: source, revocation or version changed")
    try:
        feedback._ancestors(host.store)
        if not host.store.exists() or (host.store.stat().st_dev, host.store.stat().st_ino) != state["store_identity"]:
            raise NeedsRevalidation("store redirected")
        if read_json(state["path"]) != record:
            raise NeedsRevalidation("descriptor changed")
    except (OSError, ValueError) as exc:
        raise NeedsRevalidation("needs-revalidation: descriptor or storage boundary invalid") from exc
    return state


def evidence(context, reference, expected_hash=None):
    state = require_context(context)
    host = state["host"]
    from .local_operation_adapter import _LocalHost
    if type(host) is _LocalHost:
        return host.evidence(context, reference, expected_hash)
    path = host.sources.get(reference)
    if path is None:
        return None
    if path != host.private / "operation-evidence" / (digest(reference) + ".json"):
        raise NeedsRevalidation("needs-revalidation: evidence locator redirected")
    value = read_json(path)
    if digest(value) != host._source_hashes[reference] or (expected_hash is not None and digest(value) != expected_hash):
        raise NeedsRevalidation("needs-revalidation: evidence hash changed")
    return value


def issuance(context, context_ref):
    """Resolve independently issued fixture evidence, never trust a descriptor alone."""
    host = require_context(context)["host"]
    from .local_operation_adapter import _LocalHost
    if type(host) is _LocalHost:
        return host.issuance(context_ref)
    issued = host.issuances.get(context_ref)
    if issued is None:
        raise NeedsRevalidation("needs-revalidation: original issuer unsupported")
    path = host.private / "operation-contexts" / (context_ref + ".json")
    if read_json(path) != issued["record"]:
        raise NeedsRevalidation("needs-revalidation: original context changed")
    catalog = read_json(path.with_suffix(".catalog.json"))
    if digest(catalog) != issued["catalog_hash"]:
        raise NeedsRevalidation("needs-revalidation: original registry snapshot changed")
    return issued["record"], catalog


def currentness_claims(context):
    """Describe record authority, never source-write or native execution rights."""
    state = require_context(context)
    record = state["record"]
    local = record.get("adapter") == "local"
    historical = record.get("mode") == "read"
    result = {"source_write_authority": "not-granted",
              "currentness_scope": "historical-not-revalidated" if historical else
                  state.get("snapshot", {}).get("currentness_profile", "legacy-isolated")}
    if local:
        result.update(context_mode=record["mode"], author_source=copy.deepcopy(record.get("author_source")),
                      authority_currentness="historical-not-revalidated" if historical else "validated-current")
    return result


def controlled_feedback_root(context, project_root):
    host = require_context(context)["host"]
    if Path(project_root).absolute() != host.root:
        raise OperationError("context cannot adopt another project")
    root = host.private / "feedback-coverage-v1"
    feedback._ancestors(root)
    return root
