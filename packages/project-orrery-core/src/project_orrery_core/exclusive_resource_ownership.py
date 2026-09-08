"""ADR-0045 isolated local gateway. No real-project activation API.

Schemas describe records, not approval capabilities. Only a live service-owned
confirmation callback may approve a request. FixtureContext is explicitly a test
trust boundary, never authentication against hostile same-OS-user processes.
"""
from __future__ import annotations

import base64
import copy
from dataclasses import dataclass
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import secrets
import tempfile
from typing import Callable

from .schema import EXCLUSIVE_RESOURCE_OWNERSHIP_SCHEMA as SCHEMA
from .exclusive_resource_platform import (
    PlatformUnsupported, apply_file, checked_stat, digest, domain_lock, publish_record, replace_fence, safe_path, snapshot,
)

PREFIX = "exclusive-resource-"
MAX_INPUT = 2 * 1024 * 1024
MAX_RECORD = 4 * 1024 * 1024
MAX_HISTORY = 32 * 1024 * 1024
MAX_TRANSACTIONS = 4096
PRIMARY_KEYS = {k: k.replace("-", "_") + "_id" for k in (
    "request", "grant", "claim", "operation", "revocation", "recovery", "transaction", "receipt")}
PRIMARY_KEYS.update({"confirmation": "confirmation_id", "action-confirmation": "confirmation_id",
                     "claim-transition": "transition_id"})


class GatewayError(ValueError):
    pass


def canonical(value) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def hash_value(value, omit: str | None = None) -> str:
    return digest(canonical({k: v for k, v in value.items() if k != omit} if omit else value))


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def time_value(value: str) -> dt.datetime:
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise GatewayError("invalid-input: timezone required")
    return parsed.astimezone(dt.timezone.utc)


def new_id(kind: str) -> str:
    return kind + "-" + secrets.token_hex(12)


def record(kind: str, **fields) -> dict:
    return {"schema_version": 1, "contract_type": PREFIX + kind, **fields}


def _bounded_tree(value, depth=0):
    if depth > 32:
        raise GatewayError("invalid-input: depth ceiling")
    if isinstance(value, dict):
        if len(value) > 128:
            raise GatewayError("invalid-input: object ceiling")
        for child in value.values():
            _bounded_tree(child, depth + 1)
    elif isinstance(value, list):
        if len(value) > 128:
            raise GatewayError("invalid-input: array ceiling")
        for child in value:
            _bounded_tree(child, depth + 1)


def decode_json(payload: bytes, limit=MAX_INPUT):
    if len(payload) > limit:
        raise GatewayError("invalid-input: byte ceiling")
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise GatewayError("invalid-input: duplicate JSON key")
            result[key] = value
        return result
    try:
        value = json.loads(payload, object_pairs_hook=pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(GatewayError("invalid number")))
        _bounded_tree(value)
        return value
    except (UnicodeError, RecursionError, json.JSONDecodeError) as exc:
        raise GatewayError("invalid-input: JSON") from exc


def validate(value: dict, kind: str | None = None):
    _bounded_tree(value)
    if len(canonical(value)) > MAX_RECORD:
        raise GatewayError("invalid-input: record ceiling")
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError as exc:
        raise GatewayError("platform-unsupported: jsonschema runtime required") from exc
    if not isinstance(value, dict):
        raise GatewayError("invalid-input: object required")
    actual = str(value.get("contract_type", "")).removeprefix(PREFIX)
    if actual not in SCHEMA["$defs"] or (kind is not None and actual != kind):
        raise GatewayError("invalid-input: contract type")
    target = {"$ref": f"#/$defs/{actual}", "$defs": SCHEMA["$defs"]}
    error = next(Draft202012Validator(target, format_checker=FormatChecker()).iter_errors(value), None)
    if error:
        # Never echo user input, secrets, or the large oneOf diagnostic tree.
        raise GatewayError("invalid-input: schema " + ".".join(map(str, error.absolute_path)))
    if actual == "request" and value["request_sha256"] != hash_value(value, "request_sha256"):
        raise GatewayError("invalid-input: request hash")
    if actual == "transaction" and value["transaction_sha256"] != hash_value(value, "transaction_sha256"):
        raise GatewayError("storage-failure: transaction hash")
    if actual == "operation" and value["status"] == "applied" and value["observed_result_sha256"] != value["new_content_sha256"]:
        raise GatewayError("invalid-input: applied hash")


@dataclass(frozen=True)
class FixtureContext:
    """Explicit isolated test input provider. Real-project contexts are unsupported."""
    boundary: Path
    observe: Callable[[], dict]

    def check(self, root: Path, common: Path):
        boundary = self.boundary.absolute()
        temp = Path(tempfile.gettempdir()).resolve()
        if not boundary.name.startswith("orrery-exclusive-fixture-") or boundary == temp:
            raise GatewayError("platform-unsupported: isolated fixture boundary required")
        if not boundary.resolve().is_relative_to(temp):
            raise GatewayError("platform-unsupported: fixture outside temporary root")
        for path in (root, common):
            if not path.resolve().is_relative_to(boundary.resolve()):
                raise GatewayError("platform-unsupported: cross-fixture root")
            safe_path(boundary, path.relative_to(boundary).as_posix() + "/boundary-probe")


class Gateway:
    def __init__(self, root: Path, *, fixture: FixtureContext | None = None,
                 clock: Callable[[], str] = now):
        self.root = Path(root).absolute()
        self.fixture = fixture
        self.clock = clock
        self.instance = new_id("service")
        self._confirm_capability = object()
        self._last_clock = None
        self.store = None
        if fixture is None:
            return  # No filesystem writes, discovery or network for default-off.
        from .collaboration import _run_git
        common_raw = _run_git(self.root, "rev-parse", "--git-common-dir")
        common = Path(common_raw.strip())
        if not common.is_absolute():
            common = self.root / common
        common = common.absolute()
        fixture.check(self.root, common)
        self.coordinator = "local-" + digest(os.path.normcase(str(common.resolve())).encode())[:32]
        self.store = common / "orrery" / "exclusive-resource-ownership-v1"
        self.store.parent.mkdir(exist_ok=True)
        checked_stat(self.store.parent, directory=True)
        self.store.mkdir(exist_ok=True)
        checked_stat(self.store, directory=True)
        self.last_transaction = None

    def _enabled(self):
        if self.fixture is None or self.store is None:
            raise GatewayError("default-off: actual-project activation unsupported")

    def _time(self):
        stamp = self.clock()
        parsed = time_value(stamp)
        if self._last_clock is not None and parsed < self._last_clock:
            raise GatewayError("identity-drift: clock moved backward")
        self._last_clock = parsed
        return stamp

    def _read(self):
        self._enabled()
        files = sorted(self.store.glob("*.json"))
        if len(files) > MAX_TRANSACTIONS:
            raise GatewayError("storage-failure: bounded history exceeded")
        state, counts = {}, {}
        previous = None
        generation = None
        total = 0
        for index, path in enumerate(files, 1):
            info = checked_stat(path)
            total += info.st_size
            if info.st_size > MAX_RECORD or total > MAX_HISTORY or path.name != f"{index:010d}.json":
                raise GatewayError("storage-failure: history gap or ceiling")
            tx = decode_json(path.read_bytes(), MAX_RECORD)
            validate(tx, "transaction")
            if tx["revision"] != index or tx["previous_transaction_sha256"] != previous or tx["coordinator_id"] != self.coordinator:
                raise GatewayError("storage-failure: chain mismatch")
            if generation is None:
                generation = tx["store_generation"]
            if tx["store_generation"] != generation:
                raise GatewayError("storage-failure: generation mismatch")
            seen = set()
            for mutation in tx["mutations"]:
                key = (mutation["entity_type"], mutation["entity_id"])
                value = mutation["value"]
                old = state.get(key)
                if key in seen or value[PRIMARY_KEYS[key[0]]] != key[1] or value["coordinator_id"] != self.coordinator:
                    raise GatewayError("storage-failure: entity identity")
                seen.add(key)
                if mutation["expected_revision"] != counts.get(key, 0) or mutation["previous_entity_sha256"] != (hash_value(old) if old else None):
                    raise GatewayError("storage-failure: entity CAS")
                if "revision" in value and value["revision"] != counts.get(key, 0) + 1:
                    raise GatewayError("storage-failure: entity revision")
                state[key] = value
                counts[key] = counts.get(key, 0) + 1
            previous = tx["transaction_sha256"]
            self.last_transaction = tx
        marker = self.store / "initialized"
        if marker.exists():
            checked_stat(marker)
            if marker.stat().st_size > 1024:
                raise GatewayError("storage-failure: fence ceiling")
            fence = decode_json(marker.read_bytes(), 1024)
            if not files or fence != {"generation": generation, "revision": len(files), "hash": previous}:
                raise GatewayError("storage-failure: missing or replaced history")
        elif files:
            # First record was published but marker failed: no silent reinitialization.
            raise GatewayError("recovery-required: initialization incomplete")
        active_keys = set()
        for (kind, _), value in state.items():
            validate(value, kind)
            if kind == "grant":
                request = state.get(("request", value["request_id"]))
                confirmation = state.get(("confirmation", value["confirmation_id"]))
                if (not request or not confirmation or confirmation["decision"] != "approve"
                        or confirmation["request_id"] != request["request_id"]
                        or confirmation["request_sha256"] != request["request_sha256"]
                        or value["request_sha256"] != request["request_sha256"]
                        or any(value[k] != request[k] for k in ("authority", "owner_binding", "resource_scope", "expires_at", "max_lease_seconds"))):
                    raise GatewayError("storage-failure: grant references")
            if kind == "claim":
                grant = state.get(("grant", value["grant_id"]))
                if not grant or value["owner_binding"] != grant["owner_binding"] or set(value["resource_ids"]) != set(grant["resource_scope"]["resource_ids"]):
                    raise GatewayError("storage-failure: claim references")
                if value["status"] != "released":
                    if active_keys.intersection(value["resource_ids"]):
                        raise GatewayError("storage-failure: conflicting claims")
                    active_keys.update(value["resource_ids"])
        return state, counts, len(files), previous, generation

    def _append(self, loaded, values, *, txid=None):
        state, counts, number, previous, generation = loaded
        generation = generation or new_id("generation")
        txid = txid or new_id("transaction")
        mutations = []
        seen = set()
        for value in values:
            validate(value)
            kind = value["contract_type"].removeprefix(PREFIX)
            key = (kind, value[PRIMARY_KEYS[kind]])
            if key in seen or value["coordinator_id"] != self.coordinator:
                raise GatewayError("invalid-input: duplicate or cross-domain mutation")
            seen.add(key)
            old = state.get(key)
            if "revision" in value and value["revision"] != counts.get(key, 0) + 1:
                raise GatewayError("claim-conflict: CAS")
            mutations.append({"entity_type": kind, "entity_id": key[1],
                              "expected_revision": counts.get(key, 0),
                              "previous_entity_sha256": hash_value(old) if old else None, "value": value})
        tx = record("transaction", transaction_id=txid, coordinator_id=self.coordinator,
                    store_generation=generation, revision=number + 1, previous_transaction_sha256=previous,
                    recorded_at=self._time(), mutations=mutations, transaction_sha256="0" * 64)
        tx["transaction_sha256"] = hash_value(tx, "transaction_sha256")
        validate(tx, "transaction")
        publish_record(self.store / f"{number + 1:010d}.json", canonical(tx))
        replace_fence(self.store / "initialized", canonical({"generation": generation, "revision": number + 1,
                                                              "hash": tx["transaction_sha256"]}))
        self.last_transaction = tx
        return tx

    def _lock(self):
        self._enabled()
        return domain_lock(self.store / "domain.lock")

    def _observe(self, bound: dict):
        evidence = self.fixture.observe()
        # Evidence comes from the trusted fixture observer, never from a request body.
        if evidence.get("mode") != "personal" or evidence.get("current") is not True:
            raise GatewayError("observation-unknown")
        if evidence.get("findings") or evidence.get("unavailable_peers"):
            raise GatewayError("peer-conflict: unresolved existing gates")
        if evidence["owner_binding"] != bound["owner_binding"]:
            raise GatewayError("identity-drift: owner")
        if evidence["authority"] != bound["authority"] or evidence["resource_scope"] != bound["resource_scope"]:
            raise GatewayError("grant-invalid: authority or resource mapping changed")
        from .collaboration import _run_git, inspect_worktree_identity, load_collaboration_config
        config = load_collaboration_config(self.root)
        actual = inspect_worktree_identity(self.root, config)
        if (actual["head"] != evidence["observation"]["head_oid"]
                or actual["worktree_id"] != evidence["owner_binding"]["worktree_id"]
                or actual["branch"] != evidence["owner_binding"]["branch"]
                or actual["dirty_fingerprint"] != evidence["observation"]["dirty_fingerprint"]):
            raise GatewayError("identity-drift: actual Git observation")
        if bound["resource_scope"]["resource_map_sha256"] != hash_value([dict(v) for v in config.exclusive_resources]):
            raise GatewayError("grant-invalid: actual resource map")
        authority = bound["authority"]
        for document in authority["documents"]:
            spec = authority["commit_oid"] + ":" + document["path"]
            blob = _run_git(self.root, "show", spec, binary=True)
            oid = str(_run_git(self.root, "rev-parse", "--verify", spec)).strip()
            if oid != document["blob_oid"] or digest(blob) != document["content_sha256"]:
                raise GatewayError("grant-invalid: exact authority blob")
        # Explicit independent L2 and unknown restrictions remain effective.
        decision = evidence["scope_decision"]
        if not decision["allowed"] and not (
            decision["level"] == "l3" and decision["reason"] == "direct-or-exclusive-resource-hard-gate"
        ):
            raise GatewayError("observation-unknown: original scope gate")
        return evidence

    def submit_request(self, request):
        self._enabled()
        validate(request, "request")
        if request["coordinator_id"] != self.coordinator:
            raise GatewayError("invalid-input: project mismatch")
        with self._lock():
            loaded = self._read()
            old = loaded[0].get(("request", request["request_id"]))
            if old:
                if old != request:
                    raise GatewayError("invalid-input: reused request ID")
                return copy.deepcopy(old)
            evidence = self._observe(request)
            if request["observation"] != evidence["observation"]:
                raise GatewayError("identity-drift: request observation")
            current = time_value(self._time())
            if not time_value(request["requested_at"]) <= current < time_value(request["expires_at"]):
                raise GatewayError("grant-invalid: expired request")
            resources = request["resource_scope"]
            paths = [item["path"] for item in resources["files"]]
            if len(paths) != len(set(p.casefold() for p in paths)):
                raise GatewayError("path-unsafe: duplicate aliases")
            from .collaboration import _exclusive_resources_for_path, load_collaboration_config
            config = load_collaboration_config(self.root)
            matched_resources = set()
            for path in paths:
                if not ("/schema/" in "/" + path or path.endswith("schema.json")):
                    raise GatewayError("path-unsafe: not a schema resource")
                safe_path(self.root, path)
                matched_resources.update(_exclusive_resources_for_path(path, is_pattern=False, config=config))
            if ("schema-migration" not in matched_resources or matched_resources.intersection({"credentials", "release"})
                    or matched_resources != set(resources["resource_ids"])):
                raise GatewayError("grant-invalid: incomplete or unsupported resource set")
            self._append(loaded, [request])
            return copy.deepcopy(request)

    def inspect(self):
        with self._lock():
            loaded = self._read()
            return {"fixture": True, "actual_project_enabled": False,
                    "coordinator_id": self.coordinator, "store_generation": loaded[4],
                    "revision": loaded[2], "entities": [copy.deepcopy(v) for v in loaded[0].values()]}

    def _confirmation(self, context, *, request=None, action=None, subject=None, action_hash=None):
        if not isinstance(context, dict) or context.get("capability") is not self._confirm_capability:
            raise GatewayError("confirmation-invalid: service-owned context required")
        required = {"capability", "session_hash", "challenge_hash", "expires_at", "action", "subject_id", "subject_sha256"}
        if set(context) != required or time_value(context["expires_at"]) <= time_value(self._time()):
            raise GatewayError("confirmation-invalid: expired context")
        if (context["action"] != ("approve" if request is not None else action)
                or context["subject_id"] != (request["request_id"] if request is not None else subject)
                or context["subject_sha256"] != (request["request_sha256"] if request is not None else action_hash)):
            raise GatewayError("confirmation-invalid: exact action binding")
        fields = dict(confirmation_id=new_id("confirmation"), coordinator_id=self.coordinator,
                      confirmation_source="local-service-session", service_instance_id=self.instance,
                      session_binding_sha256=context["session_hash"], challenge_sha256=context["challenge_hash"],
                      confirmed_at=self._time(), expires_at=context["expires_at"], consumed_by_transaction_id=None)
        if request is not None:
            return record("confirmation", **fields, request_id=request["request_id"],
                          request_sha256=request["request_sha256"], decision="approve")
        return record("action-confirmation", **fields, action=action, subject_id=subject, action_request_sha256=action_hash)

    def approve(self, request_id, *, context):
        with self._lock():
            loaded = self._read()
            request = loaded[0].get(("request", request_id))
            if request is None:
                raise GatewayError("invalid-input: request absent")
            if any(v.get("request_id") == request_id for (k, _), v in loaded[0].items() if k == "grant"):
                raise GatewayError("confirmation-invalid: approval replay")
            self._observe(request)
            if time_value(request["expires_at"]) <= time_value(self._time()):
                raise GatewayError("grant-invalid: expired request")
            confirmation = self._confirmation(context, request=request)
            txid = new_id("transaction")
            confirmation["consumed_by_transaction_id"] = txid
            grant = record("grant", grant_id=new_id("grant"), coordinator_id=self.coordinator, revision=1,
                           request_id=request_id, request_sha256=request["request_sha256"],
                           confirmation_id=confirmation["confirmation_id"],
                           **{key: request[key] for key in ("owner_binding", "authority", "resource_scope", "expires_at", "max_lease_seconds")},
                           issued_at=self._time(), effective_authority_revision=1, revocation_generation=0, status="active")
            self._append(loaded, [confirmation, grant], txid=txid)
            return grant

    def _valid_grant(self, state, grant_id):
        grant = state.get(("grant", grant_id))
        if not grant or grant["status"] != "active" or time_value(grant["expires_at"]) <= time_value(self._time()):
            raise GatewayError("grant-invalid: expired or revoked")
        evidence = self._observe(grant)
        confirmation = state.get(("confirmation", grant["confirmation_id"]))
        if not confirmation or confirmation["request_sha256"] != grant["request_sha256"] or not confirmation["consumed_by_transaction_id"]:
            raise GatewayError("confirmation-invalid: grant provenance")
        return grant, evidence

    def acquire(self, grant_id, *, lease_seconds: int):
        with self._lock():
            loaded = self._read()
            state = loaded[0]
            grant, evidence = self._valid_grant(state, grant_id)
            if type(lease_seconds) is not int or not 0 < lease_seconds <= grant["max_lease_seconds"]:
                raise GatewayError("invalid-input: explicit lease")
            keys = set(grant["resource_scope"]["resource_ids"])
            claims = [v for (kind, _), v in state.items() if kind == "claim"]
            if any(keys.intersection(v["resource_ids"]) and v["status"] != "released" for v in claims):
                raise GatewayError("claim-conflict: active or unreleased old claim")
            stamp = self._time()
            deadline = min(time_value(stamp) + dt.timedelta(seconds=lease_seconds), time_value(grant["expires_at"]))
            claim = record("claim", claim_id=new_id("claim"), coordinator_id=self.coordinator, revision=1,
                           grant_id=grant_id, grant_revision=grant["revision"], owner_binding=grant["owner_binding"],
                           resource_ids=sorted(keys), epoch=max((v["epoch"] for v in claims), default=0) + 1,
                           store_generation=loaded[4], grant_revocation_generation=grant["revocation_generation"],
                           effective_authority_revision=grant["effective_authority_revision"],
                           observation=evidence["observation"], acquired_at=stamp,
                           lease_expires_at=deadline.isoformat().replace("+00:00", "Z"),
                           boot_instance_id=self.instance, status="active")
            self._append(loaded, [claim])
            return claim

    def _claim(self, state, claim_id, *, usable=True):
        claim = state.get(("claim", claim_id))
        if not claim:
            raise GatewayError("claim-conflict: absent claim")
        grant, evidence = self._valid_grant(state, claim["grant_id"])
        if usable and (claim["status"] != "active" or claim["boot_instance_id"] != self.instance
                       or time_value(claim["lease_expires_at"]) <= time_value(self._time())):
            raise GatewayError("recovery-required: lease or instance")
        if claim["grant_revocation_generation"] != grant["revocation_generation"] or claim["effective_authority_revision"] != grant["effective_authority_revision"]:
            raise GatewayError("grant-invalid: revision drift")
        return claim, grant, evidence

    def _pending(self, state, claim_id):
        return [v for (k, _), v in state.items() if k == "operation" and v["claim_id"] == claim_id
                and v["status"] in {"prepared", "indeterminate"}]

    def _receipt(self, operation, evidence, *, decision="allowed", reason="allowed", wrote=False):
        tx = self.last_transaction
        result = record("receipt", receipt_id=new_id("receipt"), coordinator_id=self.coordinator,
                        request_or_operation_id=operation["operation_id"], transaction_id=tx["transaction_id"] if tx else None,
                        transaction_sha256=tx["transaction_sha256"] if tx else None, decision=decision, reason_code=reason,
                        scope_decision=evidence["scope_decision"], exclusive_execution_decision=decision,
                        writes_performed=wrote, operation_id=operation["operation_id"], recorded_at=self._time())
        validate(result, "receipt")
        return result

    def apply(self, request, *, fault: Callable[[str], None] | None = None):
        self._enabled()
        validate(request, "apply-request")
        with self._lock():
            loaded = self._read()
            state = loaded[0]
            claim, grant, evidence = self._claim(state, request["claim_id"])
            old = state.get(("operation", request["operation_id"]))
            if old:
                if old["apply_request_sha256"] != hash_value(request):
                    raise GatewayError("invalid-input: operation ID replay mismatch")
                if old["status"] in {"prepared", "indeterminate"}:
                    raise GatewayError("recovery-required")
                return self._receipt(old, evidence, reason="replayed-result", wrote=False)
            if request["coordinator_id"] != self.coordinator or request["store_generation"] != loaded[4] or request["claim_epoch"] != claim["epoch"] or request["expected_claim_revision"] != claim["revision"]:
                raise GatewayError("claim-conflict: stale epoch or CAS")
            if self._pending(state, claim["claim_id"]):
                raise GatewayError("recovery-required")
            if evidence["observation"] != claim["observation"]:
                raise GatewayError("identity-drift: revalidate observation")
            file = next((v for v in grant["resource_scope"]["files"] if v["path"] == request["path"]), None)
            if not file or request["action"] not in file["operations"]:
                raise GatewayError("grant-invalid: outside approved path/action")
            try:
                content = base64.b64decode(request["new_content_base64"], validate=True)
            except (ValueError, base64.binascii.Error) as exc:
                raise GatewayError("invalid-input: base64") from exc
            if len(content) != request["content_size_bytes"] or digest(content) != request["new_content_sha256"]:
                raise GatewayError("invalid-input: content hash/size")
            before = snapshot(self.root, request["path"])
            if before["hash"] != request["expected_old_sha256"]:
                raise GatewayError("content-drift")
            artifact = new_id("artifact")
            publish_record(self.store / artifact, content)
            operation = record("operation", operation_id=request["operation_id"], coordinator_id=self.coordinator,
                               revision=1, claim_id=claim["claim_id"], claim_revision=claim["revision"],
                               claim_epoch=claim["epoch"], store_generation=loaded[4], grant_id=grant["grant_id"],
                               grant_revision=grant["revision"], grant_revocation_generation=grant["revocation_generation"],
                               effective_authority_revision=grant["effective_authority_revision"], owner_binding=grant["owner_binding"],
                               observation=evidence["observation"],
                               **{key: request[key] for key in ("path", "action", "expected_old_sha256", "new_content_sha256", "content_size_bytes")},
                               apply_request_sha256=hash_value(request), artifact_id=artifact,
                               target_identity_sha256=before["target"], parent_identity_sha256=before["parent"],
                               status="prepared", prepared_at=self._time(), completed_at=None,
                               observed_result_sha256=None, failure_code=None)
            self._append(loaded, [operation])
            if fault:
                fault("prepared")
            try:
                # Revalidate live grant/peer/lease immediately before physical mutation.
                current_claim, _, current_evidence = self._claim(self._read()[0], claim["claim_id"])
                if current_claim != claim or current_evidence["observation"] != operation["observation"]:
                    raise GatewayError("identity-drift: prepared observation changed")
                result = apply_file(self.root, request["path"], content, before)
                if fault:
                    fault("applied")
                operation.update(revision=2, status="applied", completed_at=self._time(),
                                 observed_result_sha256=result["hash"])
                self._append(self._read(), [operation])
                return self._receipt(operation, evidence, wrote=True)
            except (OSError, ValueError):
                # Retain prepared if even the indeterminate receipt cannot be persisted.
                operation.update(revision=2, status="indeterminate", completed_at=self._time(),
                                 failure_code="storage-failure", observed_result_sha256=None)
                try:
                    self._append(self._read(), [operation])
                except (OSError, ValueError):
                    pass
                return self._receipt(operation, evidence, decision="indeterminate", reason="recovery-required", wrote=None)

    def revoke(self, grant_id, *, context, reason):
        with self._lock():
            loaded = self._read()
            grant = copy.deepcopy(loaded[0].get(("grant", grant_id)))
            if not grant or grant["status"] != "active":
                raise GatewayError("grant-invalid")
            confirmation = self._confirmation(context, action="revoke", subject=grant_id,
                                              action_hash=hash_value({"grant_id": grant_id, "revision": grant["revision"], "reason": reason}))
            txid = new_id("transaction")
            confirmation["consumed_by_transaction_id"] = txid
            revocation = record("revocation", revocation_id=new_id("revocation"), coordinator_id=self.coordinator,
                                grant_id=grant_id, expected_grant_revision=grant["revision"],
                                previous_revocation_generation=grant["revocation_generation"],
                                new_revocation_generation=grant["revocation_generation"] + 1,
                                confirmation_id=confirmation["confirmation_id"], reason=reason,
                                requested_at=self._time(), effective_at=self._time(), status="effective")
            grant.update(revision=grant["revision"] + 1, revocation_generation=grant["revocation_generation"] + 1, status="revoked")
            changes = [confirmation, revocation, grant]
            for (kind, _), value in loaded[0].items():
                if kind == "claim" and value["grant_id"] == grant_id and value["status"] != "released":
                    changes.append({**value, "revision": value["revision"] + 1, "status": "revoked"})
            self._append(loaded, changes, txid=txid)
            return revocation

    def recover(self, operation_id):
        with self._lock():
            loaded = self._read()
            operation = loaded[0].get(("operation", operation_id))
            if not operation or operation["status"] not in {"prepared", "indeterminate"}:
                raise GatewayError("recovery-required: no unresolved operation")
            claim = loaded[0][("claim", operation["claim_id"])]
            try:
                observed = snapshot(self.root, operation["path"])
                if observed["parent"] != operation["parent_identity_sha256"]:
                    classification, outcome = "diverged", "quarantined"
                elif observed["hash"] == operation["new_content_sha256"]:
                    classification, outcome = "matches-new", "observed-applied"
                elif observed["hash"] == operation["expected_old_sha256"]:
                    classification, outcome = "matches-old", "observed-not-applied"
                else:
                    classification, outcome = "diverged", "quarantined"
            except (OSError, ValueError):
                observed = {"hash": None, "parent": None}
                classification, outcome = "unavailable", "unresolved"
            recovery = record("recovery", recovery_id=new_id("recovery"), coordinator_id=self.coordinator,
                              operation_id=operation_id, claim_id=claim["claim_id"], expected_operation_revision=operation["revision"],
                              expected_claim_revision=claim["revision"], claim_epoch=claim["epoch"], store_generation=loaded[4],
                              confirmation_id=None, observed_target_sha256=observed["hash"],
                              observed_parent_identity_sha256=observed["parent"], classification=classification, outcome=outcome,
                              preserved_artifact_id=operation["artifact_id"], recorded_at=self._time())
            changes = [recovery]
            if classification in {"matches-new", "matches-old"}:
                changes.append({**operation, "revision": operation["revision"] + 1,
                                "status": "applied" if classification == "matches-new" else "not-applied",
                                "completed_at": self._time(), "observed_result_sha256": observed["hash"], "failure_code": None})
            self._append(loaded, changes)
            return recovery

    def transition(self, request, *, context=None):
        validate(request, "claim-transition")
        with self._lock():
            loaded = self._read()
            if request["action"] == "transfer":
                return self._transfer(loaded, request, context)
            claim, grant, evidence = self._claim(loaded[0], request["claim_id"], usable=False)
            if request["coordinator_id"] != self.coordinator or request["expected_revision"] != claim["revision"] or request["expected_epoch"] != claim["epoch"] or request["store_generation"] != loaded[4]:
                raise GatewayError("claim-conflict: transition CAS")
            if request["observation"] != evidence["observation"] or self._pending(loaded[0], claim["claim_id"]):
                raise GatewayError("recovery-required: observation or unfinished write")
            action = request["action"]
            if claim["status"] in {"released", "revoked"}:
                raise GatewayError("claim-conflict: terminal claim")
            if action == "release":
                # Only quiescent clean/frozen evidence may release; offline alone is insufficient.
                if not evidence.get("release_ready"):
                    raise GatewayError("recovery-required: preserve/freeze results before release")
                updated = {**claim, "status": "released"}
            else:
                old_head = claim["observation"]["head_oid"]
                new_head = evidence["observation"]["head_oid"]
                if old_head != new_head:
                    from .collaboration import _run_git
                    if str(_run_git(self.root, "merge-base", old_head, new_head)).strip() != old_head:
                        raise GatewayError("identity-drift: non-descendant HEAD")
                    changed = set(str(_run_git(self.root, "diff", "--name-only", old_head, new_head)).splitlines())
                    allowed = {v["path"] for v in grant["resource_scope"]["files"]}
                    if changed - allowed:
                        raise GatewayError("identity-drift: unexplained commit outside grant")
                deadline = request["requested_lease_expires_at"] or claim["lease_expires_at"]
                current = time_value(self._time())
                if not current < time_value(deadline) <= min(time_value(grant["expires_at"]), current + dt.timedelta(seconds=grant["max_lease_seconds"])):
                    raise GatewayError("grant-invalid: renewal deadline")
                updated = {**claim, "status": "active", "lease_expires_at": deadline,
                           "boot_instance_id": self.instance, "observation": evidence["observation"]}
                # New instance or expired observation requires a fresh fencing epoch.
                if claim["boot_instance_id"] != self.instance or time_value(claim["lease_expires_at"]) <= current:
                    updated["epoch"] = max(v["epoch"] for (k, _), v in loaded[0].items() if k == "claim") + 1
            updated["revision"] = claim["revision"] + 1
            self._append(loaded, [request, updated])
            return updated

    def _transfer(self, loaded, request, context):
        """Explicit fixture handoff; a released old writer is never inferred from TTL."""
        confirmation = self._confirmation(context, action="transfer", subject=request["claim_id"],
                                          action_hash=hash_value(request, "confirmation_id"))
        state = loaded[0]
        old = state.get(("claim", request["claim_id"]))
        if (not old or old["status"] == "released" or request["expected_revision"] != old["revision"]
                or request["expected_epoch"] != old["epoch"] or request["store_generation"] != loaded[4]
                or request["coordinator_id"] != self.coordinator):
            raise GatewayError("claim-conflict: transfer CAS")
        if self._pending(state, old["claim_id"]):
            raise GatewayError("recovery-required: unfinished old operation")
        grant, evidence = self._valid_grant(state, request["successor_grant_id"])
        if not evidence.get("release_ready") or request["observation"] != evidence["observation"]:
            raise GatewayError("recovery-required: confirmed quiescence required")
        if old["owner_binding"]["worktree_id"] != grant["owner_binding"]["worktree_id"]:
            raise GatewayError("platform-unsupported: cross-worktree handoff needs preservation proof")
        from .collaboration import _run_git
        if str(_run_git(self.root, "status", "--porcelain=v1", "--untracked-files=all")).strip():
            raise GatewayError("recovery-required: preserve old dirty results before transfer")
        if old["observation"] != evidence["observation"]:
            raise GatewayError("identity-drift: old owner must revalidate before handoff")
        if (set(old["resource_ids"]) != set(grant["resource_scope"]["resource_ids"])
                or ("claim", request["successor_claim_id"]) in state):
            raise GatewayError("claim-conflict: exact successor resource set required")
        deadline = request["requested_lease_expires_at"]
        stamp = self._time()
        if deadline is None or not time_value(stamp) < time_value(deadline) <= min(
            time_value(grant["expires_at"]), time_value(stamp) + dt.timedelta(seconds=grant["max_lease_seconds"])
        ):
            raise GatewayError("grant-invalid: explicit transfer lease required")
        successor = record("claim", claim_id=request["successor_claim_id"], coordinator_id=self.coordinator,
                           revision=1, grant_id=grant["grant_id"], grant_revision=grant["revision"],
                           owner_binding=grant["owner_binding"], resource_ids=old["resource_ids"],
                           epoch=max(v["epoch"] for (k, _), v in state.items() if k == "claim") + 1,
                           store_generation=loaded[4], grant_revocation_generation=grant["revocation_generation"],
                           effective_authority_revision=grant["effective_authority_revision"], observation=evidence["observation"],
                           acquired_at=stamp, lease_expires_at=deadline, boot_instance_id=self.instance, status="active")
        txid = new_id("transaction")
        confirmation["consumed_by_transaction_id"] = txid
        transition = {**request, "confirmation_id": confirmation["confirmation_id"]}
        self._append(loaded, [confirmation, transition, {**old, "revision": old["revision"] + 1, "status": "released"}, successor], txid=txid)
        return successor
