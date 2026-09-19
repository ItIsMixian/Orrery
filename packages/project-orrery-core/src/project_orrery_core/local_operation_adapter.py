"""Local issuer primitives. Signatures establish integrity, not human identity.

The key is confined to an explicitly located Git-common-private directory. No
key is created at import time, and this module never discovers a project by
walking the current working directory.
"""
from __future__ import annotations

import ctypes
import hashlib
import hmac
import os
import stat
import copy
import datetime as dt
import json
import re
import subprocess
import uuid
import time
from contextvars import ContextVar
from contextlib import contextmanager
from pathlib import Path

from .operation_context import OperationError, NeedsRevalidation, canonical, digest, privacy, publish, read_json, shape, timestamp
from .feedback_coverage import _ancestors, _safe
from .schema import _read_schema

MAX_MERGED_INPUTS = 512
_GIT_READ_DEADLINE = ContextVar('orrery_git_read_deadline', default=None)


@contextmanager
def git_read_budget(deadline):
    """One cooperative deadline shared by all Git reads in a prepare command."""
    previous = _GIT_READ_DEADLINE.get()
    token = _GIT_READ_DEADLINE.set(min(previous, deadline) if previous is not None else deadline)
    try:
        yield
    finally:
        _GIT_READ_DEADLINE.reset(token)


def _merge_input_inventory(*groups):
    """Merge already-bounded collectors without discarding conflicting evidence.

    This is only the union budget. Collector/path/byte/signature limits remain
    independent, including the snapshot publisher and reader's 128 KiB bound.
    """
    inventory = {}
    for group in groups:
        for row in group:
            reference = row["ref"]
            if reference in inventory and inventory[reference]["sha256"] != row["sha256"]:
                raise NeedsRevalidation("needs-revalidation: conflicting source fingerprint")
            inventory[reference] = dict(row)
            if len(inventory) > MAX_MERGED_INPUTS:
                raise NeedsRevalidation("needs-revalidation: related source set bound")
    return [inventory[reference] for reference in sorted(inventory)]


def _windows_security(path, *, create=False):
    """Create/check a private DACL using Win32, without launching a process."""
    from ctypes import wintypes as w

    adv = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    pointer = ctypes.c_void_p
    adv.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)]
    adv.GetTokenInformation.argtypes = [w.HANDLE, ctypes.c_int, pointer, w.DWORD, ctypes.POINTER(w.DWORD)]
    adv.ConvertSidToStringSidW.argtypes = [pointer, ctypes.POINTER(w.LPWSTR)]
    adv.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [w.LPCWSTR, w.DWORD, ctypes.POINTER(pointer), pointer]
    adv.GetNamedSecurityInfoW.argtypes = [w.LPWSTR, ctypes.c_int, w.DWORD, ctypes.POINTER(pointer), pointer, ctypes.POINTER(pointer), pointer, ctypes.POINTER(pointer)]
    adv.GetNamedSecurityInfoW.restype = w.DWORD
    adv.GetAclInformation.argtypes = [pointer, pointer, w.DWORD, ctypes.c_int]
    adv.GetAce.argtypes = [pointer, w.DWORD, ctypes.POINTER(pointer)]
    kernel.GetCurrentProcess.restype = w.HANDLE
    kernel.CloseHandle.argtypes = [w.HANDLE]
    kernel.LocalFree.argtypes = [pointer]
    kernel.LocalFree.restype = pointer

    def sid_text(sid):
        out = w.LPWSTR()
        if not adv.ConvertSidToStringSidW(sid, ctypes.byref(out)):
            raise OperationError("local issuer SID unavailable")
        try:
            return out.value
        finally:
            kernel.LocalFree(ctypes.cast(out, pointer))

    token = w.HANDLE()
    if not adv.OpenProcessToken(kernel.GetCurrentProcess(), 8, ctypes.byref(token)):
        raise OperationError("local issuer token unavailable")
    try:
        length = w.DWORD()
        adv.GetTokenInformation(token, 1, None, 0, ctypes.byref(length))
        if not 0 < length.value <= 65536:
            raise OperationError("local issuer token size invalid")
        buffer = ctypes.create_string_buffer(length.value)
        if not adv.GetTokenInformation(token, 1, buffer, length, ctypes.byref(length)):
            raise OperationError("local issuer token unavailable")
        user_sid = sid_text(pointer.from_buffer(buffer))
    finally:
        kernel.CloseHandle(token)

    if create:
        class SecurityAttributes(ctypes.Structure):
            _fields_ = [("length", w.DWORD), ("descriptor", pointer), ("inherit", w.BOOL)]
        descriptor = pointer()
        sddl = f"D:P(A;OICI;FA;;;{user_sid})(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)"
        if not adv.ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl, 1, ctypes.byref(descriptor), None):
            raise OperationError("local issuer security descriptor unavailable")
        try:
            attrs = SecurityAttributes(ctypes.sizeof(SecurityAttributes), descriptor, False)
            kernel.CreateDirectoryW.argtypes = [w.LPCWSTR, ctypes.POINTER(SecurityAttributes)]
            if not kernel.CreateDirectoryW(str(path), ctypes.byref(attrs)) and ctypes.get_last_error() != 183:
                raise OperationError("local issuer private directory creation failed")
        finally:
            kernel.LocalFree(descriptor)

    owner, acl, descriptor = pointer(), pointer(), pointer()
    if adv.GetNamedSecurityInfoW(str(path), 1, 5, ctypes.byref(owner), None, ctypes.byref(acl), None, ctypes.byref(descriptor)):
        raise OperationError("local issuer permissions unavailable")
    try:
        if sid_text(owner) != user_sid or not acl:
            raise OperationError("local issuer ownership or DACL unsafe")
        class AclInfo(ctypes.Structure):
            _fields_ = [("count", w.DWORD), ("used", w.DWORD), ("free", w.DWORD)]
        info = AclInfo()
        if not adv.GetAclInformation(acl, ctypes.byref(info), ctypes.sizeof(info), 2) or not 1 <= info.count <= 16:
            raise OperationError("local issuer DACL unavailable")
        for index in range(info.count):
            ace = pointer()
            if not adv.GetAce(acl, index, ctypes.byref(ace)):
                raise OperationError("local issuer ACE unavailable")
            # Only ordinary access-allowed ACEs for the owner, SYSTEM or admins.
            # Unknown/object/callback/conditional ACEs are not interpreted.
            header = (ctypes.c_ubyte * 4).from_address(ace.value)
            size = header[2] | header[3] << 8
            if header[0] != 0 or size < 20:
                raise OperationError("local issuer unsupported ACE")
            if sid_text(pointer(ace.value + 8)) not in {user_sid, "S-1-5-18", "S-1-5-32-544"}:
                raise OperationError("local issuer permissions too broad")
    finally:
        kernel.LocalFree(descriptor)


def _private_permissions(path, *, directory):
    _ancestors(path.parent)
    _safe(path, directory=directory)
    info = path.stat()
    if not directory and info.st_nlink != 1:
        raise OperationError("local issuer linked key rejected")
    if os.name == "nt":
        _windows_security(path)
    elif info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
        raise OperationError("local issuer permissions too broad")


class _LocalIssuer:
    """Private implementation detail, not an operation-context capability."""

    def __init__(self, common_directory: Path, *, create=False):
        common = Path(common_directory).absolute()
        _ancestors(common)
        _safe(common, directory=True)
        parent = common / "orrery"
        _ancestors(parent)
        if create:
            parent.mkdir(exist_ok=True)
        _safe(parent, directory=True)
        self.directory = parent / "operation-issuer-v1"
        if create:
            if os.name == "nt":
                _windows_security(self.directory, create=True)
            else:
                self.directory.mkdir(mode=0o700, exist_ok=True)
        _private_permissions(self.directory, directory=True)
        self.path = self.directory / "issuer.key"
        if create and not os.path.lexists(self.path):
            # O_EXCL prevents adopting/overwriting a competing issuer. A racing
            # creator must explicitly retry, never replace the existing key.
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
            descriptor = os.open(self.path, flags, 0o600)
            try:
                key = os.urandom(32)
                with os.fdopen(descriptor, "wb") as stream:
                    _private_permissions(self.path, directory=False)
                    stream.write(key)
                    stream.flush()
                    os.fsync(stream.fileno())
            except BaseException:
                # Preserve a partial key for diagnosis; do not silently rotate.
                raise
        self._read_key()
        self._identity = self._identities()

    def _identities(self):
        return tuple((p.stat().st_dev, p.stat().st_ino) for p in (self.directory, self.path))

    def _read_key(self):
        _private_permissions(self.directory, directory=True)
        _private_permissions(self.path, directory=False)
        with self.path.open("rb") as stream:
            key = stream.read(33)
        if len(key) != 32:
            raise OperationError("local issuer key length invalid")
        if hasattr(self, "_identity") and self._identities() != self._identity:
            raise OperationError("local issuer storage identity changed")
        return key

    @property
    def key_id(self):
        return "issuer-" + hashlib.sha256(self._read_key()).hexdigest()[:32]

    def sign(self, value):
        return hmac.new(self._read_key(), canonical(value), hashlib.sha256).hexdigest()

    def verify(self, value, signature):
        if not isinstance(signature, str) or not hmac.compare_digest(self.sign(value), signature):
            raise OperationError("local issuer signature invalid")


def _signed_material(value, hash_field):
    return {k: v for k, v in value.items() if k not in {hash_field, "signature"}}


def _seal(issuer, material, *, schema, hash_field):
    """Internal codec only; callers still owe admission and semantic validation."""
    if hash_field in material or "signature" in material:
        raise OperationError("caller cannot supply signature or self hash")
    value = {**material, "issuer_key_id": issuer.key_id}
    value[hash_field] = digest(value)
    value["signature"] = issuer.sign(value)
    shape(value, schema)
    privacy(value)
    return value


def _verify(issuer, value, *, schema, hash_field):
    shape(value, schema)
    privacy(value)
    if value["issuer_key_id"] != issuer.key_id or value[hash_field] != digest(_signed_material(value, hash_field)):
        raise OperationError("local issuer record hash or identity mismatch")
    issuer.verify({k: v for k, v in value.items() if k != "signature"}, value["signature"])
    return value


class _ContextArchive:
    """Signed issuance history. Loading an archive never grants a capability.

    Current scope, policy, modes, store identity and fingerprints must be checked
    independently before an adapter can register an opaque OperationContext.
    Expired or superseded issuances remain verifiable as historical evidence.
    """

    def __init__(self, issuer):
        self.issuer = issuer
        self.directory = issuer.directory.parent / "operation-contexts-v2"
        self.schema = _read_schema("task-operation-context-v3.json")

    def _path(self, context_id):
        shape(context_id, self.schema["properties"]["context_id"])
        privacy(context_id)
        # Hash-based filenames also avoid Windows device names and ADS syntax.
        return self.directory / (digest(context_id) + ".json")

    def store(self, material, catalog):
        from .task_operations import validate_catalog
        validate_catalog(catalog)
        privacy(catalog)
        if material["registry_sha256"] != digest(catalog):
            raise OperationError("signed registry snapshot hash mismatch")
        schema = _read_schema("task-operation-context-v2.json") if material.get("schema_version") == 2 else self.schema
        record = _seal(self.issuer, material, schema=schema, hash_field="context_sha256")
        path = self._path(record["context_id"])
        snapshot = path.with_suffix(".catalog.json")
        if os.path.lexists(path):
            previous, previous_catalog = self.load(record["context_id"])
            if previous != record or previous_catalog != catalog:
                raise OperationError("context issuance id conflict")
            return previous
        if self.directory.exists():
            # Count every entry, including hidden/unknown files, and stop at
            # the rejecting 512th entry instead of materializing the directory.
            _entries(self.directory, 511)
        # A crash between these publications leaves a harmless orphan snapshot.
        # Exact recovery never replaces it or trusts it without the signed hash.
        if os.path.lexists(snapshot):
            if read_json(snapshot) != catalog:
                raise OperationError("context snapshot id conflict")
        else:
            publish(snapshot, catalog)
        publish(path, record)
        return record

    def load(self, context_id):
        from .task_operations import validate_catalog
        path = self._path(context_id)
        record = read_json(path)
        schema = _read_schema("task-operation-context-v2.json") if record.get("schema_version") == 2 else self.schema
        record = _verify(self.issuer, record, schema=schema, hash_field="context_sha256")
        if record["context_id"] != context_id:
            raise OperationError("context locator identity mismatch")
        catalog = read_json(path.with_suffix(".catalog.json"))
        try:
            validate_catalog(catalog)
        except (KeyError, TypeError, AttributeError) as exc:
            raise NeedsRevalidation('needs-revalidation: signed catalog shape changed') from exc
        privacy(catalog)
        if record["registry_sha256"] != digest(catalog):
            raise OperationError("signed registry snapshot changed")
        return record, catalog


def _relative(value):
    if (not isinstance(value, str) or len(value) > 512
            or not re.fullmatch(r"[A-Za-z0-9._/-]+", value)
            or any(part in {"", ".", ".."} for part in value.split("/"))):
        raise OperationError("unsafe local relative source")
    return value


def _entries(path, limit=512):
    _ancestors(path)
    result = []
    with os.scandir(path) as entries:
        for entry in entries:
            if len(result) >= limit:
                raise NeedsRevalidation("needs-revalidation: controlled directory entry bound")
            result.append(Path(entry.path))
    return result


def _read_native_session(path, *, raw_bytes=False):
    """Read only native session JSON under its 1 MiB contract, without Git."""
    from . import collaboration as c
    from .feedback_coverage import _no_duplicates
    path = Path(path)
    if path.name != 'worktree.json' or path.parent.name != 'orrery':
        raise OperationError('noncanonical native session path')
    _ancestors(path.parent)
    _safe(path, directory=False)
    def identity(value):
        return (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns)
    before = path.lstat()
    try:
        with path.open('rb') as stream:
            opened = os.fstat(stream.fileno())
            if identity(opened) != identity(before):
                raise OperationError('native session identity changed')
            raw = stream.read(c._MAX_SESSION_BYTES + 1)
            if len(raw) > c._MAX_SESSION_BYTES:
                raise OperationError('native session byte limit')
            if identity(os.fstat(stream.fileno())) != identity(before):
                raise OperationError('native session changed while reading')
        _ancestors(path.parent)
        _safe(path, directory=False)
        if identity(path.lstat()) != identity(before):
            raise OperationError('native session path changed while reading')
        value = json.loads(raw, object_pairs_hook=_no_duplicates)
        if not isinstance(value, dict) or value.get('contract_type') != 'workstream-session':
            raise OperationError('native session contract required')
        c.validate_collaboration_contract(value)
        return raw if raw_bytes else value
    except (OSError, ValueError, RecursionError) as exc:
        raise OperationError('invalid native session') from exc


def _bounded_bytes(path):
    _ancestors(path.parent)
    _safe(path, directory=False)
    with path.open("rb") as stream:
        value = stream.read(2 * 1024 * 1024 + 1)
    if len(value) > 2 * 1024 * 1024:
        raise NeedsRevalidation("needs-revalidation: source byte bound")
    return value


def _schema_shape(value, schema):
    def expand(rule):
        if isinstance(rule, list):
            return [expand(x) for x in rule]
        if not isinstance(rule, dict):
            return rule
        if "$ref" in rule:
            reference = rule["$ref"]
            if not reference.startswith("#/$defs/") or reference[8:] not in schema.get("$defs", {}):
                raise OperationError("unsupported schema reference")
            return expand(schema["$defs"][reference[8:]])
        return {k: expand(v) for k, v in rule.items() if k != "$defs"}
    shape(value, expand(schema))
    privacy(value)


def _annotation(raw, marker, schema):
    if raw.count(marker) != 1:
        raise OperationError("author annotation missing or duplicated")
    match = re.match(r"\s*```json\s*\n(.*?)\n```", raw.split(marker)[1], re.S)
    if not match:
        raise OperationError("author annotation fence invalid")
    from .feedback_coverage import _no_duplicates
    value = json.loads(match[1], object_pairs_hook=_no_duplicates)
    _schema_shape(value, schema)
    return value


def _git(root, *args):
    deadline = _GIT_READ_DEADLINE.get()
    remaining = 20 if deadline is None else min(20, deadline - time.monotonic())
    if remaining <= 0:
        raise NeedsRevalidation('total-prepare-budget-exhausted')
    try:
        completed = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
            timeout=remaining, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"},
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired as exc:
        raise NeedsRevalidation('bounded-prepare-Git-timeout') from exc
    if completed.returncode or len(completed.stdout) > 2 * 1024 * 1024:
        raise OperationError("committed author source unavailable")
    return completed.stdout


def _committed(root, revision, ref):
    _relative(ref)
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision):
        raise OperationError("exact committed source revision required")
    raw = _git(root, "cat-file", "blob", f"{revision}:{ref}")
    if raw.replace(b"\r\n", b"\n") != _bounded_bytes(root / ref).replace(b"\r\n", b"\n"):
        raise NeedsRevalidation("needs-revalidation: author source differs from committed version")
    return raw.decode("utf-8").replace("\r\n", "\n")


_MAX_LINKED = 32
_MAX_PARTICIPATION_ENTRIES = 512
# Two fixed sentinels, at most one reference per enumerated entry, and
# HEAD/session/branch/integration/candidate-freeze per primary or linked member.
_MAX_COORDINATION_REFS = 2 + _MAX_PARTICIPATION_ENTRIES + 5 * (_MAX_LINKED + 1)
_RECORDING_PROFILE = "metadata-recording-v1"
_EXISTING_DELIVERY_PROFILE = "existing-delivery-recording-v1"


def _members(common):
    """Bound the registry before dereferencing reciprocal files-backend locators."""
    if common.name != ".git":
        raise NeedsRevalidation("needs-revalidation: nonstandard primary locator")
    members = [(common.parent, common)]
    peers = common / "worktrees"
    if os.path.lexists(peers):
        _safe(peers, directory=True)
        for gitdir in sorted(_entries(peers, _MAX_LINKED)):
            _ancestors(gitdir)
            _safe(gitdir, directory=True)
            if _bounded_bytes(gitdir / "commondir").strip() != b"../..":
                raise NeedsRevalidation("needs-revalidation: linked common locator unsupported")
            raw = _bounded_bytes(gitdir / "gitdir").decode().strip()
            locator = Path(raw)
            if len(raw) > 1024 or not locator.is_absolute() or locator.name != ".git":
                raise NeedsRevalidation("needs-revalidation: unsupported peer locator")
            _ancestors(locator.parent)
            back = _bounded_bytes(locator).decode().strip()
            if not back.startswith("gitdir: ") or Path(back[8:]) != gitdir:
                raise NeedsRevalidation("needs-revalidation: nonreciprocal peer locator")
            members.append((locator.parent, gitdir))
    identities = [tuple(_file_identity(member)) for member, _ in members]
    if len(set(identities)) != len(identities):
        raise NeedsRevalidation("needs-revalidation: duplicate worktree identity")
    return members


def _layout(root):
    """Conventional primary plus at most 32 reciprocal linked worktrees."""
    root = Path(root).absolute()
    _ancestors(root)
    _safe(root, directory=True)
    dotgit = root / ".git"
    if dotgit.is_dir():
        common = dotgit
        gitdir = dotgit
    else:
        raw = _bounded_bytes(dotgit).decode().strip()
        if not raw.startswith("gitdir: ") or len(raw) > 1024:
            raise NeedsRevalidation("needs-revalidation: unsupported Git locator")
        gitdir = Path(raw[8:])
        if not gitdir.is_absolute():
            raise NeedsRevalidation("needs-revalidation: relative linked locator unsupported")
        _ancestors(gitdir)
        if gitdir.parent.name != "worktrees" or _bounded_bytes(gitdir / "commondir").strip() != b"../..":
            raise NeedsRevalidation("needs-revalidation: linked common locator unsupported")
        if Path(_bounded_bytes(gitdir / "gitdir").decode().strip()).absolute() != dotgit:
            raise NeedsRevalidation("needs-revalidation: nonreciprocal linked locator")
        common = gitdir.parent.parent
    _ancestors(common)
    _safe(common, directory=True)
    for name in ("commondir", "gitdir", "modules"):
        if os.path.lexists(common / name):
            raise NeedsRevalidation("needs-revalidation: linked/peer Git layout unsupported")
    if (root, gitdir) not in _members(common):
        raise NeedsRevalidation("needs-revalidation: target absent from reciprocal membership")
    return root, common


def _input_path(root, common, ref):
    _relative(ref)
    prefix = "git-private/orrery/operation-validation-inputs/"
    if ref.startswith("git-private/"):
        if not ref.startswith(prefix):
            raise OperationError("unsupported private input namespace")
        return common / ref[len("git-private/"):]
    return root / ref


_DYNAMIC_PRIVATE = {"operation-issuer-v1", "operation-contexts-v2", "operation-inputs-v1",
                    "operation-sources-v1", "task-operations-v1", "feedback-coverage-v1", "operation-authority-v1"}

ANCHOR_REF = "orrery/operation-authority-anchor-v1.json"


def _anchor(common, *, allow_revoked=False):
    path = common / ANCHOR_REF
    try:
        value = read_json(path)
    except (OSError, ValueError) as exc:
        raise NeedsRevalidation("needs-revalidation: explicit authority anchor unavailable") from exc
    _schema_shape(value, _read_schema("task-operation-authority-anchor-v1.json"))
    if value["status"] != "active" and not allow_revoked:
        raise NeedsRevalidation("needs-revalidation: operation authority anchor revoked")
    for ref in [value["authorization_path"], *value["review_policy_paths"]]:
        _relative(ref)
    ref = value["author_ref"]
    _relative(ref)
    if (not ref.startswith("refs/heads/") or ".." in ref or "@{" in ref
            or any(p.startswith(".") or p.endswith((".", ".lock")) for p in ref.split("/"))):
        raise OperationError("unsafe full author ref")
    try:
        raw_oid = _bounded_bytes(common / ref)
    except (OSError, ValueError) as exc:
        raise NeedsRevalidation("needs-revalidation: regular loose author ref unavailable") from exc
    if not re.fullmatch(rb"(?:[0-9a-f]{40}|[0-9a-f]{64})\n?", raw_oid):
        raise NeedsRevalidation("needs-revalidation: author ref must be regular direct loose ref")
    source = {"anchor_ref": ANCHOR_REF, "anchor_id": value["anchor_id"], "anchor_revision": value["revision"],
              "anchor_sha256": hashlib.sha256(_bounded_bytes(path)).hexdigest(),
              "author_ref": ref, "author_sha": raw_oid.decode().strip()}
    return value, source


def _author_blob(root, source, path):
    _relative(path)
    revision = source["author_sha"]
    tree = _git(root, "ls-tree", "-z", revision, "--", path).split(b"\0")
    expected = [row for row in tree if row]
    if len(expected) != 1:
        raise OperationError("author blob missing or ambiguous")
    header, actual_path = expected[0].split(b"\t", 1)
    mode, kind, oid = header.split()
    if mode not in {b"100644", b"100755"} or kind != b"blob" or actual_path.decode() != path:
        raise OperationError("author source is not a regular blob")
    if int(_git(root, "cat-file", "-s", oid.decode()).strip()) > 256 * 1024:
        raise OperationError("author document byte bound")
    return _git(root, "cat-file", "blob", oid.decode()).decode("utf-8").replace("\r\n", "\n")


def _authority_material_stamp(common, issuer):
    """Read all supporting content, not mtime/TTL or a prior permission result."""
    result = []
    for directory, limit in ((common / 'orrery/operation-authority-v1', 257),
                             (_ContextArchive(issuer).directory, 512)):
        if not directory.exists():
            result.append((str(directory), None))
            continue
        paths = sorted(_entries(directory, limit))
        result.append((str(directory), [(path.name, digest(read_json(path))) for path in paths
            if not (directory.name == 'operation-authority-v1' and path.name == '.writer.lock')]))
    return digest(result)


def _highwater(common, issuer):
    # Reuse validation of identical signed material only. Key permissions and
    # identity are checked by key_id; content/membership is read on EVERY call.
    # Author/grant/current-context checks remain the caller's independent gates.
    key_id = issuer.key_id
    stamp = _authority_material_stamp(common, issuer)
    key = (str(common), key_id, stamp)
    cached = getattr(issuer, '_verified_authority_material', None)
    if cached is not None and cached[0] == key:
        if issuer.key_id != key_id:
            raise NeedsRevalidation('authority issuer changed during observation')
        return copy.deepcopy(cached[1])
    value = _verify_highwater_material(common, issuer)
    if issuer.key_id != key_id or _authority_material_stamp(common, issuer) != stamp:
        raise NeedsRevalidation('authority material changed during verification')
    issuer._verified_authority_material = (key, copy.deepcopy(value))
    return value


def _verify_highwater_material(common, issuer):
    directory = common / "orrery/operation-authority-v1"
    _ancestors(directory)
    paths = []
    if directory.exists():
        for path in _entries(directory, 257):
            if path.name == ".writer.lock":
                continue
            if not re.fullmatch(r"[0-9]{10}\.json", path.name):
                raise NeedsRevalidation("needs-revalidation: unknown authority history entry")
            paths.append(path)
    paths.sort()
    if len(paths) > 256:
        raise NeedsRevalidation("needs-revalidation: authority history bound")
    previous = None
    for index, path in enumerate(paths, 1):
        value = read_json(path)
        if (path.name != f"{index:010d}.json" or set(value) != {"revision", "author_source", "previous_sha256", "issuer_key_id", "record_sha256", "signature"}
                or value["revision"] != index or value["previous_sha256"] != (previous["record_sha256"] if previous else None)
                or value["issuer_key_id"] != issuer.key_id
                or value["record_sha256"] != digest(_signed_material(value, "record_sha256"))):
            raise NeedsRevalidation("needs-revalidation: authority high-water history invalid")
        issuer.verify({k: v for k, v in value.items() if k != "signature"}, value["signature"])
        previous = value
    # Existing v3 issuances prove this is not first activation, even if history
    # was removed/truncated. Never repair that absence by treating it as new.
    archive = _ContextArchive(issuer)
    if archive.directory.exists():
        for path in _entries(archive.directory):
            if path.name.endswith(".catalog.json"):
                continue
            record = read_json(path)
            if record.get("schema_version") == 3:
                archive.load(record["context_id"])
                if not previous or record["author_source"] not in [read_json(p)["author_source"] for p in paths]:
                    raise NeedsRevalidation("needs-revalidation: issued authority missing from high-water history")
    return previous


@contextmanager
def _authority_guard(root, common, anchor, source):
    issuer = _LocalIssuer(common, create=True)
    directory = common / "orrery/operation-authority-v1"
    _ancestors(directory)
    directory.mkdir(exist_ok=True)
    lock = directory / ".writer.lock"
    try:
        descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except OSError as exc:
        raise OperationError("authority source writer locked") from exc
    try:
        previous = _highwater(common, issuer)
        if previous:
            old = previous["author_source"]
            if (source["anchor_revision"] < old["anchor_revision"] or source["anchor_revision"] == old["anchor_revision"]
                    and source["anchor_sha256"] != old["anchor_sha256"]):
                raise NeedsRevalidation("needs-revalidation: anchor rollback or same-version conflict")
            try:
                _git(root, "merge-base", "--is-ancestor", old["author_sha"], source["author_sha"])
            except OperationError as exc:
                raise NeedsRevalidation("needs-revalidation: observed author rollback or divergence") from exc
        try:
            _git(root, "merge-base", "--is-ancestor", anchor["minimum_authority_sha"], source["author_sha"])
        except OperationError as exc:
            raise NeedsRevalidation("needs-revalidation: author source precedes configured minimum") from exc
        if _anchor(common, allow_revoked=True) != (anchor, source):
            raise NeedsRevalidation("needs-revalidation: authority source raced")
        if previous is None or previous["author_source"] != source:
            index = previous["revision"] + 1 if previous else 1
            if index > 256:
                raise OperationError("authority history bound reached")
            record = {"revision": index, "author_source": source, "previous_sha256": previous["record_sha256"] if previous else None,
                      "issuer_key_id": issuer.key_id}
            record["record_sha256"] = digest(record)
            record["signature"] = issuer.sign(record)
            publish(directory / f"{index:010d}.json", record)
        yield
        if _anchor(common, allow_revoked=True) != (anchor, source):
            raise NeedsRevalidation("needs-revalidation: authority source raced")
    finally:
        os.close(descriptor)
        lock.unlink(missing_ok=True)


def _file_identity(path):
    info = path.stat()
    return [info.st_dev, info.st_ino]


def _fixed_inputs(root, common, session, grant):
    gitdir = next(directory for member, directory in _members(common) if member == root)
    gitprefix = "git/" + (gitdir.relative_to(common).as_posix() + "/" if gitdir != common else "")
    files = {"project/.project-orrery.json", "project/AGENTS.md", "project/" + grant["plan_path"],
             "git/config", gitprefix + "HEAD", gitprefix + "index", gitprefix + "orrery/worktree.json"}
    directories = {"project/"}
    for name in ("branch", "integration_ref"):
        reference = session.get(name)
        if reference:
            files.add("git-ref/" + _relative(reference))
    for ref in [*grant["input_source_refs"], *[x['ref'] for x in grant.get('technical_input_sources', [])],
                *session.get("governing_docs", []), *session.get("expected_writes", [])]:
        if ref.startswith("git-private/"):
            _input_path(root, common, ref)
            files.add("git/" + ref[len("git-private/"):])
        else:
            files.add("project/" + _relative(ref))
    for ref in list(files):
        prefix, relative = ref.split("/", 1)
        if prefix != "project":
            continue  # Git ancestor membership would watch unrelated histories.
        parent = Path(relative).parent
        while parent.as_posix() != ".":
            directories.add(prefix + "/" + parent.as_posix() + "/")
            parent = parent.parent
    if len(files) + len(directories) > 256:
        raise NeedsRevalidation("needs-revalidation: related source set bound")
    return [{"ref": ref, "sha256": _input_hash(root, common, ref)} for ref in sorted(files | directories)]


def _recording_identity(session):
    """Task identity/declared authority, not a claim that source is writable.

    HEAD, dirty fingerprints and captured runtime observations are deliberately
    absent. Scope or executor replacement is not an ordinary observation update.
    """
    keys = ("worktree_id", "workstream_id", "member_id", "host_id", "active_host_id",
            "platform_session", "project_mode", "scope_revision", "branch",
            "expected_writes", "governing_docs", "visibility", "observability")
    return {key: session.get(key) for key in keys}


def _existing_delivery_inputs(root, common, session, grant, policy):
    gitdir = next(directory for member, directory in _members(common) if member == root)
    prefix = (gitdir.relative_to(common).as_posix() + "/") if gitdir != common else ""
    refs = {"project/.project-orrery.json", "project/AGENTS.md", "git/config",
            "recording-session/" + prefix + "orrery/worktree.json",
            "project/" + _relative(policy["decision_ref"])}
    for source in [*grant["input_source_refs"],
                   *[item["ref"] for item in grant.get("technical_input_sources", [])]]:
        _input_path(root, common, source)
        refs.add("git/" + source[len("git-private/"):] if source.startswith("git-private/")
                 else "project/" + _relative(source))
    acceptance = grant.get("acceptance_policy", {})
    for item in (acceptance.get("technical_authority"), acceptance.get("task_review_migration")):
        if item:
            refs.add("project/" + _relative(item["approval_ref"]))
    if len(refs) > 256:
        raise NeedsRevalidation("needs-revalidation: related source set bound")
    return [{"ref": ref, "sha256": _input_hash(root, common, ref)} for ref in sorted(refs)]


def _coordination_inputs(root, common):
    """Prepare-only bounded native-reader preflight and selected live records.

    Support canonical worktree-id participation chains, with at most 512 total
    directory/file entries. Derived refs have their own 679 bound, including
    member locators; they do not consume or enlarge that enumeration budget.
    The final merged inventory still has its independent 512-entry limit;
    the largest enumeration/member combination need not be issuable.
    The root membership sentinel detects new locators;
    only live member chains enter the ordinary input inventory. No peer source
    content is read or treated as continuously conflict-free (ADR-0053).
    """
    from . import collaboration as c
    members = _members(common)
    live_ids = {"local-" + hashlib.sha256(c._normalized_path(directory).encode()).hexdigest()[:24]
                for _, directory in members}
    refs = {"membership/worktrees", "git/orrery/worktree-participation-v1/"}
    parent = common / "orrery/worktree-participation-v1"
    budget = _MAX_PARTICIPATION_ENTRIES
    if parent.exists():
        chains = _entries(parent, budget)
        budget -= len(chains)
        for chain in chains:
            _safe(chain, directory=True)
            if chain.name != ".locks" and not re.fullmatch(r"local-[0-9a-f]{24}", chain.name):
                raise NeedsRevalidation("needs-revalidation: noncanonical participation locator unsupported")
            entries = _entries(chain, budget)
            budget -= len(entries)
            for entry in entries:
                _safe(entry, directory=False)
            if chain.name in live_ids:
                prefix = "git/" + chain.relative_to(common).as_posix()
                refs.add(prefix + "/")
                refs.update(prefix + "/" + entry.name for entry in entries)
    for _, directory in members:
        prefix = "git/" + (directory.relative_to(common).as_posix() + "/" if directory != common else "")
        refs.update({prefix + "HEAD", prefix + "orrery/worktree.json"})
        session_path = directory / "orrery/worktree.json"
        if os.path.lexists(session_path):
            session = _read_native_session(session_path)
            for field in ("branch", "integration_ref"):
                if session.get(field):
                    refs.add("git-ref/" + _relative(session[field]))
            head = session.get("head", "")
            if not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", head):
                raise NeedsRevalidation("needs-revalidation: unsupported peer version")
            refs.add(prefix + "orrery/candidate-freeze/" + head + ".json")
    if len(refs) > _MAX_COORDINATION_REFS:
        raise NeedsRevalidation("needs-revalidation: related source set bound")
    return [{"ref": ref, "sha256": _input_hash(root, common, ref)} for ref in sorted(refs)]


def _input_hash(root, common, ref):
    namespace, relative = ref.split("/", 1)
    if namespace == "recording-session":
        _relative(relative)
        if not re.fullmatch(r"(?:worktrees/[^/]+/)?orrery/worktree\.json", relative):
            raise NeedsRevalidation("needs-revalidation: invalid recording identity locator")
        return digest(_recording_identity(_read_native_session(common / relative)))
    if ref == "membership/worktrees":
        return digest({"registry_present": os.path.lexists(common / "worktrees"), "members": [
            [directory.relative_to(common).as_posix(), _file_identity(member), _file_identity(directory),
             hashlib.sha256(str(member).encode()).hexdigest()]
            for member, directory in _members(common)]})
    if namespace == "git-ref":
        _relative(relative)
        if not relative.startswith("refs/"):
            raise NeedsRevalidation("needs-revalidation: full selected ref required")
        loose = common / relative
        _ancestors(loose.parent)
        if os.path.lexists(loose):
            oid = _bounded_bytes(loose).decode().strip()
        else:
            packed = common / "packed-refs"
            matches = []
            if os.path.lexists(packed):
                matches = [line.split(" ", 1)[0] for line in _bounded_bytes(packed).decode().splitlines()
                           if " " in line and line.split(" ", 1)[1] == relative]
            if len(matches) != 1:
                raise NeedsRevalidation("needs-revalidation: selected ref unavailable or ambiguous")
            oid = matches[0]
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", oid):
            raise NeedsRevalidation("needs-revalidation: indirect selected ref unsupported")
        return digest(oid)
    if namespace not in {"project", "git"}:
        raise NeedsRevalidation("needs-revalidation: unsupported input namespace")
    directory = ref.endswith("/")
    relative = relative.rstrip("/")
    if relative:
        _relative(relative)
    path = (root if namespace == "project" else common) / relative
    _ancestors(path.parent)
    if not os.path.lexists(path):
        return digest("absent")
    _safe(path, directory=directory)
    if directory:
        children = _entries(path)
        if len(children) > 512:
            raise NeedsRevalidation("needs-revalidation: watched directory bound")
        names = [p.name for p in children if not (namespace == "git" and relative == "orrery" and p.name in _DYNAMIC_PRIVATE)]
        return digest(sorted(names))
    if namespace == 'git' and re.fullmatch(r'(?:worktrees/[^/]+/)?orrery/worktree\.json', relative):
        return hashlib.sha256(_read_native_session(path, raw_bytes=True)).hexdigest()
    return hashlib.sha256(_bounded_bytes(path)).hexdigest()


class _LocalHost:
    def __init__(self, root):
        self.root, self.common = _layout(root)
        self.private = self.common / "orrery"
        self.store = self.private / "task-operations-v1"
        self.issuer = _LocalIssuer(self.common)
        self.archive = _ContextArchive(self.issuer)
        from .operation_source_evidence import _SourceArchive
        self.sources_archive = _SourceArchive(self.issuer)

    def issuance(self, ref):
        return self.archive.load(ref)

    def evidence(self, context, reference, expected_hash=None):
        from .operation_source_evidence import resolve_source
        return resolve_source(context, reference, expected_hash)

    def validate(self, state):
        if state.get('historical_inspection'):
            original, catalog = self.archive.load(state['record']['context_id'])
            if (original != state['inspection_record'] or catalog != self.catalog or
                    state['record'] != {**original, 'mode': 'read'} or
                    _snapshot_for_record(self, original) != state['snapshot'] or
                    state['snapshot']['root_identity'] != _file_identity(self.root) or
                    state['snapshot']['store_identity'] != _file_identity(self.store) or
                    os.path.lexists(self.issuer.directory / ('revoked-' + digest(original['context_id'])))):
                raise NeedsRevalidation('historical inspection source changed or revoked')
            return state
        if "read_subscription" in state:
            from .read_subscription import _validate_lease
            return _validate_lease(self, state)
        record, catalog = self.archive.load(state["record"]["context_id"])
        if record != state["record"] or catalog != self.catalog:
            raise NeedsRevalidation("needs-revalidation: issuance changed")
        if dt.datetime.now(dt.timezone.utc) >= timestamp(record["expires_at"]):
            raise NeedsRevalidation("needs-revalidation: context expired")
        if record["schema_version"] != 3 and record["mode"] != "read":
            raise NeedsRevalidation("needs-revalidation: legacy local context is read-only")
        _layout(self.root)
        _ancestors(self.store)
        snapshot_ref = record["source_fingerprints"][0]
        prefix = "git/orrery/operation-inputs-v1/"
        if not snapshot_ref["ref"].startswith(prefix):
            raise NeedsRevalidation("needs-revalidation: unsupported input locator")
        path = self.common / _relative(snapshot_ref["ref"][4:])
        snapshot = read_json(path)
        if digest(snapshot) != snapshot_ref["sha256"] or snapshot != state["snapshot"]:
            raise NeedsRevalidation("needs-revalidation: signed input snapshot changed")
        if snapshot.get("currentness_profile") not in {_RECORDING_PROFILE, _EXISTING_DELIVERY_PROFILE}:
            legacy_limit = 1 if self.root == self.common.parent else 2
            if record["mode"] == "write" or len(_members(self.common)) > legacy_limit:
                raise NeedsRevalidation("needs-revalidation: legacy currentness profile requires prepare")
        if (snapshot["root_identity"] != _file_identity(self.root)
                or snapshot["store_identity"] != _file_identity(self.store)):
            raise NeedsRevalidation("needs-revalidation: target or store identity changed")
        revoked = self.issuer.directory / ("revoked-" + digest(record["context_id"]))
        if os.path.lexists(revoked):
            raise NeedsRevalidation("needs-revalidation: context revoked")
        if record["schema_version"] == 3:
            highwater = _highwater(self.common, self.issuer)
            if record["mode"] == "write":
                _, source = _anchor(self.common)
                if source != record["author_source"] or not highwater or highwater["author_source"] != source:
                    raise NeedsRevalidation("needs-revalidation: authority anchor, version or high-water changed")
        if record["mode"] == "write":
            for row in snapshot["inventory"]:
                if _input_hash(self.root, self.common, row["ref"]) != row["sha256"]:
                    raise NeedsRevalidation("needs-revalidation: related scope, session or source changed: "
                                            + row["ref"] + "; recheck this input before preparing again")
        if record["mode"] == "write" and any(dt.datetime.now(dt.timezone.utc) >= timestamp(entry["package"]["validation_fresh_until"])
                                              for entry in snapshot["reviews"]):
            raise NeedsRevalidation("needs-revalidation: native review evidence expired")
        if record["mode"] == "write":
            _validate_historical_currentness(self, snapshot)
        return state


def resume_local_context(project_root, context_ref):
    """Restore only a locally signed controlled locator; ordinary path is Git0."""
    from .operation_context import OperationContext, _CAPABILITIES
    host = _LocalHost(project_root)
    record, host.catalog = host.archive.load(context_ref)
    fingerprints = record["source_fingerprints"]
    if len(fingerprints) != 1 or not fingerprints[0]["ref"].startswith("git/orrery/operation-inputs-v1/"):
        raise NeedsRevalidation("needs-revalidation: unsupported signed input set")
    snapshot = read_json(host.common / _relative(fingerprints[0]["ref"][4:]))
    state = {"host": host, "record": record, "snapshot": snapshot}
    host.validate(state)
    context = OperationContext()
    _CAPABILITIES[context] = state
    return context


def _snapshot_for_record(host, record):
    refs = record['source_fingerprints']
    if len(refs) != 1 or not refs[0]['ref'].startswith('git/orrery/operation-inputs-v1/'):
        raise OperationError('historical input snapshot locator invalid')
    value = read_json(host.common / _relative(refs[0]['ref'][4:]))
    if digest(value) != refs[0]['sha256']:
        raise OperationError('historical input snapshot changed')
    return value


def _validate_historical_currentness(host, snapshot):
    target = snapshot['grant'].get('historical_binding_target')
    if not target:
        return
    dependencies = snapshot.get('historical_dependencies')
    if dependencies is None:
        # Existing signed snapshots must not silently gain a cached exemption.
        _validate_historical_dependencies(host, target)
    elif not dependencies or any(_input_hash(host.root, host.common, x['ref']) != x['sha256'] for x in dependencies):
        raise NeedsRevalidation('historical source material changed or revoked')


def current_author_preserves_grant(host, current_source, original, original_policy):
    """Readback proof only; never renew an expired/stale write capability.

    A signed prepare snapshot authenticates the whole independent author policy.
    Only an unchanged grant under that exact *current* author may preserve a
    historical technical decision. No Git, TTL exemption or caller grant JSON.
    """
    try:
        anchor, observed = _anchor(host.common)
        prior = original['author_source']
        if (observed != current_source or any(prior[k] != observed[k] for k in
                ('anchor_ref', 'anchor_id', 'author_ref')) or
                anchor['authorization_path'] != original['policy_ref'] or
                digest(original_policy) != original['policy_sha256']):
            return False
        if prior['anchor_sha256'] != observed['anchor_sha256']:
            raw = _bounded_bytes(host.common / 'orrery/read-authority-anchor-backups-v1' /
                                 (prior['anchor_sha256'] + '.json'))
            if hashlib.sha256(raw).hexdigest() != prior['anchor_sha256']:
                return False
            old = json.loads(raw)
            _schema_shape(old, _read_schema('task-operation-authority-anchor-v1.json'))
            mutable = {'revision', 'review_policy_paths'}
            if (anchor['revision'] <= old['revision'] or old['revision'] != prior['anchor_revision'] or
                    {k:v for k,v in old.items() if k not in mutable} !=
                    {k:v for k,v in anchor.items() if k not in mutable} or
                    not set(old['review_policy_paths']) <= set(anchor['review_policy_paths'])):
                return False
        watermark = _highwater(host.common, host.issuer)
        if not watermark or watermark['author_source'] != observed:
            return False
        paths = _entries(host.archive.directory, 511)
        membership = digest(sorted(path.name for path in paths))
        cache_key = (digest(observed), original['project_ref'])
        cached = getattr(host, '_current_policy_proof', None)
        reusable = (cached is not None and cached['key'] == cache_key and cached['membership'] == membership
                    and all(_input_hash(host.root, host.common, row['ref']) == row['sha256']
                            for row in cached['inputs']))
        policies = {digest(cached['policy']): cached['policy']} if reusable else {}
        watched = {}
        def watch(path):
            reference = 'git/' + path.relative_to(host.common).as_posix()
            watched.setdefault(reference, _input_hash(host.root, host.common, reference))
        for path in ([] if reusable else paths):
            if not re.fullmatch(r'[0-9a-f]{64}\.json', path.name):
                continue
            try:
                candidate = read_json(path)
                if (candidate.get('schema_version') != 3 or candidate.get('adapter') != 'local' or
                        candidate.get('author_source') != observed or
                        candidate.get('project_ref') != original['project_ref']):
                    continue
                revoked = host.issuer.directory / ('revoked-' + digest(candidate['context_id']))
                watch(path)
                watch(path.with_suffix('.catalog.json'))
                watch(revoked)
                if os.path.lexists(revoked):
                    continue
                verified, _ = host.archive.load(candidate['context_id'])
                if verified != candidate:
                    return False
                for row in verified['source_fingerprints']:
                    if not row['ref'].startswith('git/orrery/operation-inputs-v1/'):
                        return False
                    watch(host.common / _relative(row['ref'][4:]))
                snapshot = _snapshot_for_record(host, verified)
                policy = snapshot.get('policy')
                if policy is None:  # Read-only issuances do not assert a new policy.
                    continue
                if digest(policy) != verified['policy_sha256']:
                    return False
                policies[verified['policy_sha256']] = policy
            except (OSError, ValueError, KeyError, TypeError):
                continue  # A damaged/unsigned candidate cannot supply proof.
        if len(policies) != 1:
            return False
        policy = next(iter(policies.values()))
        if not reusable:
            if (membership != digest(sorted(path.name for path in _entries(host.archive.directory, 511))) or
                    any(_input_hash(host.root, host.common, ref) != checksum for ref, checksum in watched.items())):
                return False
            # Cache authenticated material, not permission. Every use rechecks
            # authority, high-water, membership and every supporting file byte.
            host._current_policy_proof = dict(key=cache_key, membership=membership, policy=policy,
                inputs=[dict(ref=ref, sha256=checksum) for ref, checksum in watched.items()])
        mutable = {'revision', 'grants', 'read_authority_continuations'}
        if (policy['status'] != 'active' or policy['revision'] < original_policy['revision'] or
                {k:v for k,v in policy.items() if k not in mutable} !=
                {k:v for k,v in original_policy.items() if k not in mutable}):
            return False
        grants = [g for g in policy['grants'] if g['grant_id'] == original['grant_ref']]
        if (len(grants) != 1 or grants[0]['status'] != 'active' or
                grants[0]['revision'] != original['grant_revision'] or
                digest(grants[0]) != original['grant_sha256']):
            return False
        # A concurrent authority change invalidates this observation too.
        return (_anchor(host.common)[1] == observed and
                _highwater(host.common, host.issuer)['author_source'] == observed)
    except (OSError, ValueError, KeyError, TypeError):
        return False


def _validate_historical_dependencies(host, target):
    """Git0 currentness of frozen evidence, never admission of an old context.

    Do not validate old expiry, session or the whole old inventory: advancing
    those is the purpose of migration. Only the explicitly frozen material,
    its signed origins and their revocations remain live dependencies.
    No replay/context registration here (validation also runs during replay).
    """
    if not target:
        return []
    from . import task_operations as op
    watched = {}
    def watch(path):
        ref = 'git/' + path.relative_to(host.common).as_posix()
        watched.setdefault(ref, _input_hash(host.root, host.common, ref))

    def load_origin(ref):
        path = host.archive._path(ref)
        watch(path)
        watch(path.with_suffix('.catalog.json'))
        return host.archive.load(ref)

    original, catalog = load_origin(target['source_context_ref'])
    if digest(original) != target['source_sha256'] or digest(catalog) != target['catalog_sha256']:
        raise NeedsRevalidation('historical signed source changed')

    def origin_snapshot(record):
        for row in record['source_fingerprints']:
            watch(host.common / _relative(row['ref'][4:]))
        watch(host.issuer.directory / ('revoked-' + digest(record['context_id'])))
        snapshot = _snapshot_for_record(host, record)
        if (snapshot['root_identity'] != _file_identity(host.root) or
                snapshot['store_identity'] != _file_identity(host.store) or
                os.path.lexists(host.issuer.directory / ('revoked-' + digest(record['context_id'])))):
            raise NeedsRevalidation('historical source identity changed or authorization revoked')
        return snapshot

    snapshot = origin_snapshot(original)
    inventory = {x['ref']: x['sha256'] for x in snapshot['inventory']}
    for row in target['original_inputs']:
        ref = row['ref']
        key = 'git/' + ref[len('git-private/'):] if ref.startswith('git-private/') else 'project/' + _relative(ref)
        if inventory.get(key) != row['sha256'] or _input_hash(host.root, host.common, key) != row['sha256']:
            raise NeedsRevalidation('original historical input missing or changed')
        watched[key] = row['sha256']

    selected = [('bind', dict(operation_id=target['bind_operation_id'], revision=target['bind_revision'],
        event_sha256=target['bind_event_sha256'], receipt_sha256=target['bind_receipt_sha256'])),
        *[('delivery', row) for row in target['deliveries']]]
    for kind, row in selected:
        path = host.store / 'events' / f"{row['revision']:010d}.json"
        watch(path)
        event = read_json(path)
        op.validate_operation(event)
        if (event['kind'] != kind or event['operation_id'] != row['operation_id'] or
                event['revision'] != row['revision'] or event['event_sha256'] != row['event_sha256']):
            raise NeedsRevalidation('historical event material changed')
        path = host.store / 'receipts' / (event['event_sha256'] + '.json')
        watch(path)
        receipt = read_json(path)
        if (set(receipt) != {'operation_sha256', 'result', 'receipt_sha256'} or
                receipt['operation_sha256'] != event['event_sha256'] or
                receipt['receipt_sha256'] != row['receipt_sha256'] or
                digest({k: v for k, v in receipt.items() if k != 'receipt_sha256'}) != row['receipt_sha256']):
            raise NeedsRevalidation('historical completed receipt changed')
        if kind == 'bind':
            if (event['context_ref'] != original['context_id'] or
                    op.binding_reference(event['workstream_id'], event['payload']) != target['binding_ref']):
                raise NeedsRevalidation('historical binding source changed')
        else:
            origin, _ = load_origin(event['context_ref'])
            if (event['binding_ref'] != target['binding_ref'] or event['payload']['delivery_ref'] != row['delivery_ref'] or
                    any(origin[k] != original[k] for k in ('project_ref', 'worktree_ref', 'actor_ref', 'host_ref', 'issuer_key_id'))):
                raise NeedsRevalidation('historical delivery source changed')
            origin_snapshot(origin)
    dependencies = [{'ref': ref, 'sha256': value} for ref, value in sorted(watched.items())]
    if any(_input_hash(host.root, host.common, x['ref']) != x['sha256'] for x in dependencies):
        raise NeedsRevalidation('historical material raced during verification')
    return dependencies


@contextmanager
def _historical_inspection(host, record, catalog):
    """Ephemeral read-only replay, never published or returned as a capability."""
    from .operation_context import OperationContext, _CAPABILITIES, require_context
    context = OperationContext()
    host.catalog = catalog
    _CAPABILITIES[context] = dict(host=host, record={**record, 'mode': 'read'},
        inspection_record=record, historical_inspection=True, snapshot=_snapshot_for_record(host, record))
    try:
        require_context(context)
        yield context
        require_context(context)
    finally:
        del _CAPABILITIES[context]


def _historical_target(host, binding_ref, delivery_refs, expected_cursor):
    from . import task_operations as op
    from .acceptance_responsibility import base_requirements
    events = op._load_host_events(host)
    candidates = [e for e in events if e['kind'] == 'bind' and
                  op.binding_reference(e['workstream_id'], e['payload']) == binding_ref]
    if len(candidates) != 1 or not isinstance(delivery_refs, list) or not 1 <= len(delivery_refs) <= 64 or len(set(delivery_refs)) != len(delivery_refs):
        raise OperationError('exact historical binding and unique deliveries required')
    bind = candidates[0]
    record, catalog = host.archive.load(bind['context_ref'])
    with _historical_inspection(host, record, catalog) as context:
        view = op.query_operations(context)
        if view['cursor'] != expected_cursor or view['pending_operations']:
            raise NeedsRevalidation('historical inspection cursor changed or incomplete')
        states = op._states(context, events)
        bound = states.get(binding_ref)
        if not bound or op._receipt(context, bind) is None:
            raise OperationError('historical binding lacks completed receipt')
        rows, coverage = [], []
        for ref in delivery_refs:
            selected = [e for e in events if e['kind'] == 'delivery' and e['binding_ref'] == binding_ref and e['payload']['delivery_ref'] == ref]
            if len(selected) != 1 or ref not in bound['deliveries'] or op._receipt(context, selected[0]) is None:
                raise OperationError('historical delivery lacks exact completed event')
            event = selected[0]
            origin, _ = host.archive.load(event['context_ref'])
            if any(origin[k] != record[k] for k in ('project_ref', 'worktree_ref', 'actor_ref', 'host_ref', 'issuer_key_id')):
                raise OperationError('historical delivery identity mismatch')
            if os.path.lexists(host.issuer.directory / ('revoked-' + digest(origin['context_id']))):
                raise OperationError('historical delivery authorization revoked')
            delivery = bound['deliveries'][ref]
            versions = {x['version'] for x in delivery['coverage']}
            if len(versions) != 1:
                raise OperationError('historical delivery version ambiguous')
            receipt = read_json(op._receipt_path(context, event))
            rows.append(dict(operation_id=event['operation_id'], revision=event['revision'], event_sha256=event['event_sha256'],
                receipt_sha256=receipt['receipt_sha256'], delivery_ref=ref, version=next(iter(versions)), coverage_sha256=digest(delivery['coverage'])))
            coverage.extend(copy.deepcopy(delivery['coverage']))
        snapshot = _snapshot_for_record(host, record)
        inventory = {x['ref']: x['sha256'] for x in snapshot['inventory']}
        original_inputs = []
        for ref in bound['requirements']['input_refs']:
            key = 'git/' + ref[len('git-private/'):] if ref.startswith('git-private/') else 'project/' + ref
            if key not in inventory or _input_hash(host.root, host.common, key) != inventory[key]:
                raise NeedsRevalidation('original historical input missing or changed')
            original_inputs.append(dict(ref=ref, sha256=inventory[key]))
        target = dict(binding_ref=binding_ref, binding_sha256=digest(bound['binding']),
            bind_operation_id=bind['operation_id'], bind_revision=bind['revision'], bind_event_sha256=bind['event_sha256'],
            bind_receipt_sha256=read_json(op._receipt_path(context, bind))['receipt_sha256'],
            source_context_ref=record['context_id'], source_sha256=digest(record), catalog_sha256=digest(catalog),
            requirements_sha256=digest(base_requirements(bound['requirements'])), original_inputs=original_inputs, deliveries=rows)
        if op.query_operations(context)['cursor'] != expected_cursor:
            raise NeedsRevalidation('historical material raced')
        _validate_historical_dependencies(host, target)
        return target, bound, record, coverage


def inspect_historical_acceptance_target(project_root, *, binding_ref, delivery_refs, expected_cursor):
    host = _LocalHost(project_root)  # Existing issuer only; no mkdir/sign/store.
    target, bound, _, coverage = _historical_target(host, binding_ref, delivery_refs, expected_cursor)
    from .acceptance_responsibility import base_requirements, close_eligibility
    return dict(status='ready', reasons=[], cursor=copy.deepcopy(expected_cursor), historical_binding_target=target,
        material_sha256=digest(target), original_requirements=base_requirements(bound['requirements']),
        current_acceptance_policy_sha256=(bound.get('acceptance_policy') or {}).get('sha256'), coverage=coverage,
        blockers=close_eligibility(bound)['reasons'], writes_performed=False, execution_capability=False)


def _review_policy(root, source, anchor, grant, *, migrated=False):
    reference = grant["review_policy_ref"]
    if reference.count("#") != 1:
        raise OperationError("review policy needs an exact author fragment")
    path, fragment = reference.split("#")
    if not path.startswith("docs/") or not path.endswith(".md"):
        raise OperationError("review policy must be an author Markdown source")
    if path not in anchor["review_policy_paths"]:
        raise OperationError("review policy outside authority anchor whitelist")
    raw = _author_blob(root, source, path)
    value = _annotation(raw, "<!-- orrery:task-operation-review-policy:v1 -->",
                        _read_schema("task-operation-review-policy-v1.json"))
    if value["policy_id"] != fragment or any(value[k] != grant[k] for k in ("plan_id", "package_id", "plan_sha", "plan_path", "anchor")):
        raise OperationError("review policy exact package binding mismatch")
    if migrated:
        if value['mode'] != 'required' or 'technical-review' in grant['permitted_operation_kinds']:
            raise OperationError('task migration cannot change original review mode or grant native review')
        return value, [], {'path': path, 'sha256': hashlib.sha256(raw.encode()).hexdigest()}, []
    from . import review
    verified = []
    _, common = _layout(root)
    before = _review_inputs(root, common, value["mappings"])
    for mapping in value["mappings"]:
        freshness = review.inspect_review_package_freshness(root, mapping["review_package_id"])
        package = freshness["package"]
        if package["binding"]["target_ref"] == source["author_ref"]:
            raise OperationError("author ref cannot be native review target")
        decisions = review._load_decisions(root, package)
        decision = review._evaluate_decision_policy(package, decisions)
        if (not freshness["fresh"] or not decision["passed"] or package["workstream_id"] != grant["workstream_id"]
                or package["binding"]["candidate_head"] != mapping["candidate_head"]
                or package["content_hash"] != mapping["review_package_content_hash"]
                or set(mapping["decision_ids"]) != {d["decision_id"] for d in decision["latest_decisions"]}
                or not set(mapping["coverage"]) <= set(grant["required_scope_refs"])):
            raise NeedsRevalidation("needs-revalidation: native review mapping invalid or stale")
        verified.append({"mapping": mapping, "package": package, "decisions": decisions})
    if before != _review_inputs(root, common, value["mappings"]):
        raise NeedsRevalidation("needs-revalidation: native review inputs raced")
    return value, verified, {"path": path, "sha256": hashlib.sha256(raw.encode()).hexdigest()}, before


def _review_inputs(root, common, mappings):
    refs = set()
    for mapping in mappings:
        package_id = _relative(mapping["review_package_id"])
        package_ref = "orrery/reviews/packages/" + package_id + ".json"
        package = read_json(common / package_ref)
        refs.add("git/" + package_ref)
        refs.add("git-ref/" + _relative(package["binding"]["target_ref"]))
        prefix = "orrery/reviews/decisions/" + package_id
        refs.add("git/" + prefix + "/")
        directory = common / prefix
        if os.path.lexists(directory):
            _safe(directory, directory=True)
            for path in _entries(directory, max(0, 256 - len(refs))):
                _safe(path, directory=False)
                refs.add("git/" + prefix + "/" + path.name)
        if len(refs) > 256:
            raise NeedsRevalidation("needs-revalidation: selected review input bound")
    return [{"ref": ref, "sha256": _input_hash(root, common, ref)} for ref in sorted(refs)]


def _recording_peers_admitted(overlap, expected_peers, identity):
    """Consume only the in-process native collector result used by prepare.

    This shape check is not an evidence verifier for caller JSON. The collector
    owns identity/history/ancestry and before/after drift verification; prepare
    offers no injected overlap/observation parameter. Keep Unknown diagnostics
    intact and use their evidence only for this peer conflict check.
    """
    try:
        rows = overlap["participation_diagnostics"]
        if any(not isinstance(overlap[key], list)
               for key in ("participation_diagnostics", "scopes", "unavailable_peers")):
            return False
        ids = [item["worktree_id"] for item in rows]
        if (overlap["unavailable_peers"] or len(ids) != len(set(ids))
                or set(ids) != expected_peers or identity["worktree_id"] in ids):
            return False
        for item in rows:
            if item["status"] == "current":
                continue
            evidence = item.get("conflict_observation")
            if (item["status"] != "unknown" or item["participant_effect"] != "unknown-safety-participant"
                    or not isinstance(evidence, dict)
                    or evidence.get("status") != "available"
                    or evidence.get("use") != "peer-conflict-observation-only"
                    or evidence.get("execution_authority") is not False
                    or evidence.get("session_state") != "stale"
                    or evidence.get("stale_reasons") != ["integration-oid-changed"]
                    or item["findings"] != [{"code": "workstream-participation-session-unavailable",
                                            "severity": "blocking-unknown", "reason_codes": []}]
                    or not item["source_links"]
                    or any(not isinstance(ref, str) or not ref.startswith("git-private:worktree-participation:")
                           for ref in item["source_links"])):
                return False
            old, new = evidence.get("old_integration_oid"), evidence.get("observed_integration_oid")
            scopes = [scope for scope in overlap["scopes"] if scope["worktree_id"] == item["worktree_id"]]
            if (not all(isinstance(oid, str) and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", oid)
                        for oid in (old, new)) or old == new or new != identity["integration_oid"]
                    or len(scopes) != 1 or scopes[0]["integration_oid"] != new
                    or scopes[0]["integration_ref"] != identity["integration_ref"]
                    or scopes[0]["workstream_id"] == overlap["current_scope"]["workstream_id"]):
                return False
            if "archived_parent" in evidence:
                archived = evidence["archived_parent"]
                if (not isinstance(archived, dict) or archived.get("use") != "peer-conflict-observation-only"
                        or archived.get("execution_authority") is not False):
                    return False
        return True
    except (KeyError, TypeError):
        return False


def _source_recording_admission(root, common, status):
    """Unchanged full admission for new bindings/deliveries (ADR-0053)."""
    from . import collaboration as c
    from .worktree_participation import inspect_participation_identity
    before_coordination = _coordination_inputs(root, common)
    session = status["session"]["record"]
    if status["session"]["state"] != "current" or not session:
        raise NeedsRevalidation("needs-revalidation: current Workstream session required")
    primary_scopes = []
    primary = common.parent
    if root != primary and os.path.lexists(common / "orrery/worktree.json"):
        primary_status = c.inspect_worktree_status(primary)
        primary_session = primary_status["session"]["record"]
        primary_participation = inspect_participation_identity(root, identity=primary_status["identity"],
            session=primary_session, session_state=primary_status["session"]["state"])
        if primary_participation["status"] != "current":
            raise NeedsRevalidation("needs-revalidation: primary participation unknown")
        if primary_participation["participant_effect"] != "operational-non-workstream":
            primary_scopes.append(c.collect_scope_observation(primary, session=primary_session, worktree_status=primary_status))
    overlap = c.inspect_worktree_overlap(root, peer_scopes=primary_scopes)
    scope = overlap["current_scope"]
    expected_peers = {"local-" + hashlib.sha256(c._normalized_path(directory).encode()).hexdigest()[:24]
                      for member, directory in _members(common) if member not in {root, primary}}
    findings = c._scope_refresh_findings(overlap["findings"], workstream_id=session["workstream_id"],
        inherited_frozen_ancestor_ids=overlap["inherited_frozen_ancestor_ids"])
    expansion = c.evaluate_scope_expansion(scope, session, findings)
    if (not _recording_peers_admitted(overlap, expected_peers, status["identity"])
            or not expansion["allowed"] or any(item.get("kind") in {"unknown", "direct"}
                or item.get("severity") == "l3" or item.get("review_ready_blocked") for item in findings)):
        raise NeedsRevalidation("needs-revalidation: fresh native overlap or participation blocked")
    participation = inspect_participation_identity(root, identity=status["identity"], session=session, session_state="current")
    if (participation["status"] != "current" or participation["participant_effect"] != "workstream-peer"
            or not c._session_scope_gate(session)["allowed"] or scope["scope_fingerprint"] != session.get("scope_fingerprint")
            or session["runtime_condition"] != "active" or session["lifecycle_phase"] not in {"implementing", "validating", "review-ready"}
            or any(f.get("kind") == "unknown" and f.get("disposition") in {"open", "acknowledged"} for f in session.get("findings", []))):
        raise NeedsRevalidation("needs-revalidation: participation or Scope not admitted")
    return scope, overlap, before_coordination


def prepare_local_context(project_root, *, policy_path, grant_id, actor_ref, host_ref, mode="write", history_ref=None, author_sha=None):
    """Explicit operation-specific admission; never grants source execution."""
    if mode not in {"read", "write"}:
        raise OperationError("invalid context mode")
    root, common = _layout(project_root)
    if mode == "read" and history_ref is not None:
        host = _LocalHost(root)
        original, catalog = host.archive.load(history_ref)
        if original["schema_version"] != 3:
            raise NeedsRevalidation("needs-revalidation: legacy issuance cannot be upgraded")
        if (original["actor_ref"], original["host_ref"]) != (actor_ref, host_ref):
            raise OperationError("historical reader identity mismatch")
        material = _signed_material(original, "context_sha256")
        material["mode"] = "read"
        snapshot = {"root_identity": _file_identity(root), "store_identity": _file_identity(host.store),
                    "currentness_profile": _RECORDING_PROFILE, "inventory": []}
        return _issue_context(root, common, material, catalog, snapshot)
    from . import collaboration as c
    status = c.inspect_worktree_status(root)
    session = status["session"]["record"]
    if not session or any(session.get(key) != status["identity"].get(key) for key in ("worktree_id", "branch")):
        raise NeedsRevalidation("needs-revalidation: existing exact Workstream identity required")
    head = status["identity"]["head"]
    anchor, source = _anchor(common, allow_revoked=True)
    if author_sha is not None and author_sha != source["author_sha"]:
        raise OperationError("expected author SHA does not match configured source")
    if source["author_ref"] in {status["identity"]["branch"], status["identity"]["integration_ref"]}:
        raise OperationError("author ref must be independent of candidate and integration target")
    located = Path(_git(root, "rev-parse", "--git-common-dir").decode().strip())
    if not located.is_absolute():
        located = root / located
    if located.resolve() != common.resolve():
        raise OperationError("Git common locator mismatch")
    _git(root, "check-ref-format", source["author_ref"])
    if _git(root, "rev-parse", "--verify", source["author_ref"] + "^{commit}").decode().strip() != source["author_sha"]:
        raise NeedsRevalidation("needs-revalidation: loose author ref and Git resolution differ")
    config = _git(root, "config", "--list").decode().lower()
    if re.search(r"(?m)^extensions\.refstorage=(?!files$)", config):
        raise NeedsRevalidation("needs-revalidation: unsupported Git ref backend")
    if policy_path != anchor["authorization_path"]:
        raise OperationError("authorization path is selected only by the configured anchor")
    if (common / "orrery/operation-issuer-v1/issuer.key").exists():
        # Observe authenticated source advancement even when the new policy
        # revokes a grant. A later prepare cannot launder that observed rollback.
        with _authority_guard(root, common, anchor, source):
            pass
    if anchor["status"] != "active":
        raise NeedsRevalidation("needs-revalidation: operation authority anchor revoked")
    if not policy_path.startswith("docs/") or not policy_path.endswith(".md"):
        raise OperationError("author policy must be a project Markdown document")
    policy_raw = _author_blob(root, source, policy_path)
    version = 2 if '<!-- orrery:operation-authorizations:v2 -->' in policy_raw else 1
    policy = _annotation(policy_raw, f"<!-- orrery:operation-authorizations:v{version} -->",
                         _read_schema(f"task-operation-authorization-v{version}.json"))
    if read_json(root / ".project-orrery.json").get("name") != policy["project_ref"] or policy["project_ref"] != anchor["project_ref"]:
        raise OperationError("author policy project identity mismatch")
    grants = [g for g in policy["grants"] if g["grant_id"] == grant_id]
    if policy["status"] != "active" or len(grants) != 1 or grants[0]["status"] != "active":
        raise OperationError("no active exact project grant")
    grant = grants[0]
    for key, actual in (("member_id", actor_ref), ("host_id", host_ref), ("workstream_id", session["workstream_id"]),
                        ("scope_revision", session["scope_revision"])):
        if grant[key] != actual or key in {"member_id", "host_id"} and session[key] != actual:
            raise OperationError("grant executor or scope mismatch")
    platform = session.get("platform_session") or {}
    if grant["platform_session_ref"] is not None and grant["platform_session_ref"] != platform.get("session_id"):
        raise OperationError("grant platform session mismatch")
    historical = grant.get('historical_binding_target')
    historical_package = None
    historical_dependencies = None
    if historical:
        from . import task_operations as op
        historical_host = _LocalHost(root)
        events = op._load_host_events(historical_host)
        cursor = dict(revision=len(events), event_sha256=events[-1]['event_sha256'] if events else None)
        target, bound, original, coverage = _historical_target(historical_host, historical['binding_ref'],
            [x['delivery_ref'] for x in historical['deliveries']], cursor)
        if (target != historical or any(original[k] != actual for k, actual in
                (('actor_ref', actor_ref), ('host_ref', host_ref), ('worktree_ref', session['worktree_id']),
                 ('project_ref', policy['project_ref']))) or bound['workstream_id'] != session['workstream_id'] or
                set(grant['permitted_operation_kinds']) & {'bind', 'delivery'} or
                'technical_input_sources' not in grant):
            raise OperationError('historical target identity/material or operation grant mismatch')
        historical_dependencies = _validate_historical_dependencies(historical_host, target)
        historical_package = copy.deepcopy(bound['requirements'])
        binding = historical_package['binding']
        if (any(grant[k] != binding[k] for k in ('plan_id', 'package_id', 'plan_path', 'anchor', 'registry_revision', 'scope_ref')) or
                grant['plan_sha'] != binding['authority_sha'] or
                grant['required_scope_refs'] != historical_package['required_scopes'] or
                grant['input_source_refs'] != historical_package['input_refs']):
            raise OperationError('historical grant changes original binding or requirements')
        from .acceptance_responsibility import validate_policy
        validate_policy(grant['acceptance_policy'], historical_package)
        migration = grant['acceptance_policy'].get('task_review_migration')
        if migration and (migration['historical_target_sha256'] != digest(target) or
                migration['coverage'] != coverage or coverage != bound['deliveries'][bound['current_delivery']]['coverage']):
            raise OperationError('migration requires exact current historical delivery coverage')
        previous = bound.get('acceptance_policy')
        if previous:
            old_rules = {x['scope_ref']: x['responsibility'] for x in previous['scopes']}
            if any((old_rules[x['scope_ref']] in {'user', 'both'} and x['responsibility'] not in {'user', 'both'}) or
                   (old_rules[x['scope_ref']] == 'both' and x['responsibility'] != 'both')
                   for x in grant['acceptance_policy']['scopes']):
                raise OperationError('historical policy cannot remove user responsibility')
    elif grant.get('acceptance_policy', {}).get('task_review_migration'):
        raise OperationError('task review migration requires explicit historical target')
    # Select only after independent author and actual historical material have
    # been verified. No caller switch or unverified grant selects this profile.
    if historical:
        recording_identity = _recording_identity(session)
        scope = {"scope_fingerprint": digest(recording_identity), "captured_at": session["captured_at"]}
        overlap, before_coordination = {"scopes": []}, []
        profile = _EXISTING_DELIVERY_PROFILE
    else:
        scope, overlap, before_coordination = _source_recording_admission(root, common, status)
        profile = _RECORDING_PROFILE
    authority = grant.get('acceptance_policy', {}).get('technical_authority')
    if authority:
        if not grant.get('platform_session_ref') or 'technical_input_sources' not in grant:
            raise OperationError('technical authority requires exact recorder session and frozen inputs')
        if authority['mode'] == 'solo' and (authority['assessor_ref'], authority['decision_host_ref'], authority['decision_session_ref']) != (actor_ref, host_ref, platform.get('session_id')):
            raise OperationError('Solo authority belongs to another session')
        for approval in [authority, *([grant['acceptance_policy']['task_review_migration']] if grant['acceptance_policy'].get('task_review_migration') else [])]:
            _committed(root, approval['approval_sha'], approval['approval_ref'])
        inputs = grant['technical_input_sources']
        if len({x['ref'] for x in inputs}) != len(inputs):
            raise OperationError('technical input references must be unique')
        for ref in inputs:
            if digest(read_json(_input_path(root, common, ref['ref']))) != ref['sha256']:
                raise OperationError('technical input differs from author frozen hash')
    collect_inputs = (lambda: _existing_delivery_inputs(root, common, session, grant, policy)) if historical else (
        lambda: _fixed_inputs(root, common, session, grant))
    before_inputs = collect_inputs()
    actual_session = _read_native_session(Path(status["session"]["path"]))
    if (_recording_identity(actual_session) != recording_identity if historical else actual_session != session):
        raise NeedsRevalidation("needs-revalidation: prepared session raced")
    _committed(root, policy["decision_sha"], policy["decision_ref"])
    plan = (_git(root, 'cat-file', 'blob', grant['plan_sha'] + ':' + _relative(grant['plan_path'])).decode('utf-8').replace('\r\n', '\n')
            if historical else _committed(root, grant["plan_sha"], grant["plan_path"]))
    plan_anchor = '<a id="' + grant["anchor"] + '"></a>'
    if plan.count(plan_anchor) != 1:
        raise OperationError("exact Plan anchor missing or duplicated")
    section = plan.split(plan_anchor)[1].split('<a id="')[0]
    package_ids = re.findall(r"(?m)^Package ID:\s*(\S+)\s*$", section)
    purposes = re.findall(r"(?m)^Purpose:\s*([^\r\n]+)$", section)
    if package_ids != [grant["package_id"]] or len(purposes) != 1:
        raise OperationError("Plan package purpose missing or ambiguous")
    review_policy, reviews, review_blob, review_inputs = _review_policy(root, source, anchor, grant,
        migrated=bool(historical and grant.get('acceptance_policy', {}).get('task_review_migration')))
    binding = {k: grant[k] for k in ("plan_id", "package_id", "registry_revision", "plan_path", "anchor", "scope_ref", "scope_revision")}
    binding.update(authority_sha=grant["plan_sha"], purpose=purposes[0].strip(), evidence_refs=[grant["plan_path"]])
    catalog = {"policy": {"ref": policy_path, "actors": [actor_ref], "agent_transcription": "feedback" in grant["permitted_operation_kinds"]},
               "packages": [{"workstream_id": grant["workstream_id"], "binding": binding,
                             "required_scopes": grant["required_scope_refs"], "requires_review": review_policy["mode"] == "required",
                             "input_refs": grant["input_source_refs"]}]}
    if version == 2:
        from .acceptance_responsibility import validate_policy
        catalog['catalog_version'] = 2
        if historical_package:
            if historical_package['requires_review'] != (review_policy['mode'] == 'required'):
                raise OperationError('historical original review requirement changed')
            catalog['packages'][0] = historical_package
        catalog['packages'][0]['acceptance_policy'] = copy.deepcopy(grant['acceptance_policy'])
        validate_policy(grant['acceptance_policy'], catalog['packages'][0])
    store = common / "orrery/task-operations-v1"
    _ancestors(store)
    store.mkdir(parents=True, exist_ok=True)
    validation_heads = []
    for ref in grant["input_source_refs"]:
        value = read_json(_input_path(root, common, ref))
        version = value.get("head_oid") if isinstance(value, dict) else None
        if version is not None:
            if not isinstance(version, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", version):
                raise OperationError("input candidate version invalid")
            _git(root, "cat-file", "-e", version + "^{commit}")
            validation_heads.append(version)
    after_inputs = collect_inputs()
    if before_inputs != after_inputs:
        raise NeedsRevalidation("needs-revalidation: related source set raced during prepare")
    if not historical and before_coordination != _coordination_inputs(root, common):
        raise NeedsRevalidation("needs-revalidation: membership or claims raced during prepare")
    inventory = _merge_input_inventory(after_inputs, before_coordination, review_inputs)
    snapshot = {"root_identity": _file_identity(root), "store_identity": _file_identity(store), "head": head,
                "currentness_profile": profile,
                "prepare_observation": {"currentness": "recording-only" if historical else "prepare-time-only", "captured_at": scope["captured_at"],
                    "scope_fingerprint": scope["scope_fingerprint"], "peer_scope_fingerprints": [
                        item["scope_fingerprint"] for item in overlap["scopes"] if item["worktree_id"] != scope["worktree_id"]]},
                "inventory": inventory, "policy": policy, "grant": grant,
                "review_policy": review_policy, "reviews": reviews, "validation_heads": validation_heads,
                "author_blobs": [{"path": policy_path, "sha256": hashlib.sha256(policy_raw.encode()).hexdigest()}, review_blob]}
    if historical_dependencies is not None:
        snapshot['historical_dependencies'] = historical_dependencies
        _validate_historical_currentness(_LocalHost(root), snapshot)
    material = {"schema_version": 3, "contract_type": "task-operation-context", "context_revision": 1,
        "project_ref": policy["project_ref"], "worktree_ref": session["worktree_id"], "actor_ref": actor_ref, "host_ref": host_ref,
        "policy_ref": policy_path, "policy_sha256": digest(policy), "scope_ref": grant["scope_ref"],
        "scope_revision": grant["scope_revision"], "scope_sha256": scope["scope_fingerprint"], "authority_sha": grant["plan_sha"],
        "registry_ref": grant["plan_path"], "registry_sha256": digest(catalog), "store_ref": "task-operations-v1",
        "evidence_refs": [policy_path, grant["plan_path"]], "mode": mode, "adapter": "local",
        "grant_ref": grant_id, "grant_revision": grant["revision"], "grant_sha256": digest(grant), "author_source": source}
    result = None
    try:
        with _authority_guard(root, common, anchor, source):
            result = _issue_context(root, common, material, catalog, snapshot)
        return result
    except BaseException:
        if result is not None:
            _revoke_issuance(common, result["descriptor"]["context_id"])
        raise


def _revoke_issuance(common, identity):
    issuer = _LocalIssuer(common)
    marker = issuer.directory / ("revoked-" + digest(identity))
    if not os.path.lexists(marker):
        with marker.open("xb") as stream:
            stream.flush()
            os.fsync(stream.fileno())


def _issue_context(root, common, material, catalog, snapshot):
    issuer = _LocalIssuer(common, create=True)
    identity = "context-" + uuid.uuid4().hex
    now = dt.datetime.now(dt.timezone.utc)
    ref = "orrery/operation-inputs-v1/" + digest(snapshot) + ".json"
    path = common / ref
    if not os.path.lexists(path):
        publish(path, snapshot)
    elif read_json(path) != snapshot:
        raise OperationError("input snapshot content conflict")
    material = {**material, "context_id": identity, "prepared_at": now.isoformat(),
                "expires_at": (now + dt.timedelta(hours=1)).isoformat(),
                "source_fingerprints": [{"ref": "git/" + ref, "sha256": digest(snapshot)}]}
    record = _ContextArchive(issuer).store(material, catalog)
    try:
        context = resume_local_context(root, identity)
    except BaseException:
        _revoke_issuance(common, identity)
        raise
    return {"status": "ready", "context": context, "descriptor": copy.deepcopy(record),
            "currentness_scope": snapshot.get("currentness_profile", _RECORDING_PROFILE) if record["mode"] == "write" else "historical-not-revalidated",
            "source_write_authority": "not-granted",
            "execution_capability": False, "local_write_capability": record["mode"] == "write",
            "git_calls": None, "git_cost_scope": "explicit-prepare-unmetered", "model_calls": 0}
