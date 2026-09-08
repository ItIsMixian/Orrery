"""Local cooperative locking and conservative single-file publication.

This is not a sandbox against another process running as the same OS user.
Reparse points, hard links and ambiguous Windows names are rejected.
"""
from __future__ import annotations

import contextlib
import hashlib
import os
from pathlib import Path
import re
import stat
import tempfile


class PlatformUnsupported(ValueError):
    pass


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def checked_stat(path: Path, *, directory: bool = False):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise PlatformUnsupported("path-unsafe: reparse or symbolic link")
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            raise PlatformUnsupported("path-unsafe: directory required")
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise PlatformUnsupported("path-unsafe: single-link regular file required")
    return info


def identity(info) -> str:
    return digest(f"{info.st_dev}:{info.st_ino}".encode("ascii"))


def safe_path(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", relative):
        raise PlatformUnsupported("path-unsafe: unsupported relative name")
    parts = relative.split("/")
    for part in parts:
        if part in {".", ".."} or part.endswith(".") or part.split(".")[0].upper() in {
            "CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(10)), *(f"LPT{i}" for i in range(10)),
        }:
            raise PlatformUnsupported("path-unsafe: ambiguous name")
    # Check all ancestors, not only the final resolved string.
    for parent in reversed((root, *root.parents)):
        checked_stat(parent, directory=True)
    candidate = root
    for part in parts[:-1]:
        candidate = candidate / part
        checked_stat(candidate, directory=True)
    candidate = candidate / parts[-1]
    if candidate.exists() or candidate.is_symlink():
        checked_stat(candidate)
    return candidate


def snapshot(root: Path, relative: str) -> dict:
    path = safe_path(root, relative)
    parent = identity(checked_stat(path.parent, directory=True))
    if not path.exists():
        return {"parent": parent, "target": None, "hash": None}
    info = checked_stat(path)
    if info.st_size > 1048576:
        raise PlatformUnsupported("path-unsafe: file exceeds content ceiling")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        if identity(opened) != identity(info):
            raise PlatformUnsupported("path-unsafe: identity changed")
        data = stream.read(1048577)
    if len(data) > 1048576 or identity(checked_stat(path)) != identity(info):
        raise PlatformUnsupported("path-unsafe: identity changed")
    return {"parent": parent, "target": identity(info), "hash": digest(data)}


@contextlib.contextmanager
def domain_lock(path: Path):
    """Nonblocking kernel lock; never unlink a stale-looking lock file."""
    checked_stat(path.parent, directory=True)
    if path.exists():
        checked_stat(path)
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        if os.name == "nt":
            import msvcrt
            if os.fstat(descriptor).st_size == 0:
                os.write(descriptor, b"0")
            os.lseek(descriptor, 0, os.SEEK_SET)
            try:
                msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise PlatformUnsupported("claim-conflict: domain busy") from exc
        elif os.name == "posix":
            import fcntl
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise PlatformUnsupported("claim-conflict: domain busy") from exc
        else:
            raise PlatformUnsupported("platform-unsupported")
        yield
    finally:
        # Closing the handle releases its lock, including on exception.
        os.close(descriptor)


def publish_record(path: Path, payload: bytes) -> None:
    """Publish one immutable envelope; incomplete temp records remain non-authoritative."""
    checked_stat(path.parent, directory=True)
    if path.exists():
        raise ValueError("storage-failure: immutable destination exists")
    fd, temp = tempfile.mkstemp(prefix=".prepared-", dir=path.parent)
    with os.fdopen(fd, "wb") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    # All cooperative publishers hold domain_lock. A failed rename retains temp evidence.
    if path.exists():
        raise ValueError("storage-failure: concurrent destination")
    os.rename(temp, path)
    if os.name == "posix":
        fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def replace_fence(path: Path, payload: bytes) -> None:
    """Advance the durable high-water mark; mismatch after crash fails closed."""
    if path.exists():
        checked_stat(path)
    fd, temp = tempfile.mkstemp(prefix=".fence-", dir=path.parent)
    with os.fdopen(fd, "wb") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)
    if os.name == "posix":
        fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def apply_file(root: Path, relative: str, payload: bytes, expected: dict) -> dict:
    """One replacement under the caller's domain lock, with identity rechecks.

    Windows parents are pinned against rename using directory handles. POSIX uses
    a pinned dirfd and no-follow opens. This protects cooperating writers; a same-user
    hostile writer can still bypass this gateway and is outside its guarantee.
    """
    path = safe_path(root, relative)
    if snapshot(root, relative) != expected:
        raise PlatformUnsupported("content-drift")
    handles = []
    directory_fd = None
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes
            create = ctypes.windll.kernel32.CreateFileW
            create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                               wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
            create.restype = wintypes.HANDLE
            for parent in (path.parent, *path.parent.parents):
                handle = create(str(parent), 0x80000000, 3, None, 3, 0x02000000 | 0x00200000, None)
                if handle == wintypes.HANDLE(-1).value:
                    raise PlatformUnsupported("platform-unsupported: cannot pin parent")
                handles.append(handle)
        elif os.name == "posix":
            directory_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            if identity(os.fstat(directory_fd)) != expected["parent"]:
                raise PlatformUnsupported("path-unsafe: parent drift")
        else:
            raise PlatformUnsupported("platform-unsupported")
        if snapshot(root, relative) != expected:
            raise PlatformUnsupported("content-drift")
        fd, temp = tempfile.mkstemp(prefix=".orrery-apply-", dir=path.parent)
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        if snapshot(root, relative) != expected:
            raise PlatformUnsupported("content-drift")
        if directory_fd is not None:
            os.replace(Path(temp).name, path.name, src_dir_fd=directory_fd, dst_dir_fd=directory_fd)
            os.fsync(directory_fd)
        else:
            os.replace(temp, path)
        result = snapshot(root, relative)
        if result["hash"] != digest(payload):
            raise PlatformUnsupported("content-drift: post-write hash")
        return result
    finally:
        if directory_fd is not None:
            os.close(directory_fd)
        if handles:
            import ctypes
            from ctypes import wintypes
            close = ctypes.windll.kernel32.CloseHandle
            close.argtypes = [wintypes.HANDLE]
            for handle in handles:
                close(handle)
