"""Bounded, opt-in query reuse for one read-only projection, never a fact store."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import threading
from typing import Any, Iterator

MAX_ENTRIES = 512
MAX_RESULT_BYTES = 2 * 1024 * 1024
_OID = r"(?:[0-9a-f]{40}|[0-9a-f]{64})"
_REF = re.compile(r"(?:HEAD|[0-9a-f]{4,64}|refs/(?:heads|remotes|tags)/[A-Za-z0-9._/-]+)(?:\^\{commit\})?")
_active: ContextVar[Any] = ContextVar("orrery_projection_git_queries", default=None)


def _eligible(arguments: tuple[str, ...]) -> bool:
    if not arguments:
        return False
    command, *tail = arguments
    if command == "rev-parse":
        if tuple(tail) in {("--show-toplevel",), ("--absolute-git-dir",), ("--git-common-dir",), ("HEAD",)}:
            return True
        if len(tail) == 2 and tail[0] == "--git-path":
            return bool(re.fullmatch(r"[A-Za-z0-9._/\-]+", tail[1])) and not tail[1].startswith("-")
        if tail[:2] == ["--verify", "--end-of-options"] and len(tail) == 3:
            return bool(_REF.fullmatch(tail[2]))
        return False
    if command == "merge-base":
        if tail[:1] == ["--is-ancestor"]:
            tail = tail[1:]
        return len(tail) == 2 and all(re.fullmatch(_OID, item) for item in tail)
    if command == "rev-list":
        if len(tail) == 1:
            return bool(re.fullmatch(_OID, tail[0]))
        if len(tail) == 2 and tail[0] == "--count":
            return bool(re.fullmatch(_OID + r"\.\." + _OID, tail[1]))
        if len(tail) == 3 and tail[:2] == ["--left-right", "--count"]:
            return bool(re.fullmatch(_OID + r"\.\.\." + _OID, tail[2]))
    return False


@contextmanager
def projection_git_scope() -> Iterator[dict[str, int]]:
    """Each invocation, including nested scopes, owns a fresh disposable cache."""
    stats = {name: 0 for name in ("queries", "executed", "hits", "entries", "result_bytes", "limit_bypasses", "failed")}
    state = {"thread": threading.get_ident(), "entries": {}, "stats": stats}
    token = _active.set(state)
    try:
        yield stats
    finally:
        state["entries"].clear()
        _active.reset(token)


def projection_git_cache_active() -> bool:
    state = _active.get()
    return state is not None and state["thread"] == threading.get_ident()


def run_projection_git(repository: Path, *arguments: str, **options: Any) -> subprocess.CompletedProcess:
    """Preserve subprocess behavior; only successful allowlisted queries can hit."""
    command = ["git", "-C", str(repository), *arguments]
    state = _active.get()
    if state is None or state["thread"] != threading.get_ident():
        return subprocess.run(command, **options)
    stats, entries = state["stats"], state["entries"]
    stats["queries"] += 1
    key = None
    if _eligible(arguments):
        # All effective environment values distinguish results, without retaining
        # credentials in keys/stats. Unknown option types safely bypass reuse.
        environment = options.get("env")
        environment = dict(os.environ if environment is None else environment)
        mode = {name: value for name, value in options.items() if name != "env"}
        try:
            fingerprint = hashlib.sha256(json.dumps([environment, mode], sort_keys=True).encode("utf-8")).digest()
            cwd = Path(options.get("cwd") or Path.cwd()).resolve()
            resolved_repository = Path(repository)
            if not resolved_repository.is_absolute():
                resolved_repository = cwd / resolved_repository
            key = (str(resolved_repository.resolve()), str(cwd), tuple(command), fingerprint)
        except (TypeError, ValueError):
            key = None
    if key is not None and key in entries:
        stats["hits"] += 1
        return deepcopy(entries[key])
    stats["executed"] += 1
    try:
        result = subprocess.run(command, **options)
    except Exception:
        stats["failed"] += 1
        raise
    if result.returncode != 0:
        stats["failed"] += 1
        return result
    if key is not None:
        size = sum(len(value.encode("utf-8", errors="surrogatepass")) if isinstance(value, str) else len(value or b"") for value in (result.stdout, result.stderr))
        if len(entries) < MAX_ENTRIES and stats["result_bytes"] + size <= MAX_RESULT_BYTES:
            entries[key] = deepcopy(result)
            stats["entries"] += 1
            stats["result_bytes"] += size
        else:
            stats["limit_bypasses"] += 1
    return result
