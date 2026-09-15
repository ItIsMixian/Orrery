"""Install four local workflow entries over an existing project-orrery installation.

Default is read-only preview. No viewer upgrade, network, package publication or
permission changes. Refuse unknown companion edits. Preserve originals on failure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile

START = b"<!-- orrery:workflow-navigation:v1 -->"
END = b"<!-- /orrery:workflow-navigation:v1 -->"
NAMES = ("orrery-orchestrate", "orrery-execute", "orrery-review")
REFERENCES = ("dispatch.md", "recording.md", "integration.md")
FILES = tuple(f"{name}/{tail}" for name, ref in zip(NAMES, REFERENCES)
              for tail in ("SKILL.md", "agents/openai.yaml", f"references/{ref}"))
SHARED = "project-orrery/references/task-scope.md"


class InstallError(ValueError):
    pass


def check_path(root: Path, path: Path) -> None:
    """Reject link/reparse descendants; caller has resolved its chosen root."""
    relative = path.relative_to(root)
    current = root
    for part in relative.parts:
        current = current / part
        if os.path.lexists(current):
            info = current.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                raise InstallError(f"link/reparse path refused: {current}")


def tree_bytes(root: Path) -> dict[str, bytes]:
    result = {}
    if not root.exists():
        return result
    if not root.is_dir():
        raise InstallError(f"not a directory: {root}")
    def visit(directory):
        for path in directory.iterdir():
            check_path(root.parent, path)
            if path.is_dir():
                visit(path)
            elif path.is_file():
                if len(result) >= 4096 or path.stat().st_size > 16 * 1024 * 1024:
                    raise InstallError("backup inventory limit exceeded")
                result[path.relative_to(root).as_posix()] = path.read_bytes()
            else:
                raise InstallError(f"nonregular entry: {path}")
    visit(root)
    return result


def navigation(source: bytes) -> bytes:
    if source.count(START) != 1 or source.count(END) != 1:
        raise InstallError("source navigation markers missing or ambiguous")
    start, end = source.index(START), source.index(END)
    if end < start:
        raise InstallError("source navigation markers reversed")
    return source[start:end + len(END)].replace(b"\r\n", b"\n")


def merge_navigation(existing: bytes, block: bytes) -> bytes:
    newline = b"\r\n" if b"\r\n" in existing else b"\n"
    block = block.replace(b"\n", newline)
    if START in existing or END in existing:
        if existing.count(START) != 1 or existing.count(END) != 1:
            raise InstallError("installed navigation is ambiguous")
        start, end = existing.index(START), existing.index(END)
        if end < start or existing[start:end + len(END)] != block:
            raise InstallError("installed navigation differs; preserve local edits")
        return existing
    anchor = b"## Scaffold safely"
    if existing.count(anchor) != 1:
        raise InstallError("installed project-orrery navigation anchor is missing or ambiguous")
    point = existing.index(anchor)
    return existing[:point] + block + newline * 2 + existing[point:]


def atomic_write(path: Path, content: bytes) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=".orrery-workflow-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except Exception:
        # Keep any temporary bytes for recovery rather than deleting blindly.
        raise


def same_device(target: Path, backups: Path) -> bool:
    ancestor = backups
    while not ancestor.exists():
        ancestor = ancestor.parent
    return target.stat().st_dev == ancestor.stat().st_dev


def install(source: Path, target: Path, backups: Path, *, apply: bool = False) -> dict:
    source, target = source.resolve(strict=True), target.resolve(strict=True)
    backups = backups.resolve()
    if target == source or target in source.parents or target == backups or target in backups.parents:
        raise InstallError("source/target/backup locations overlap unsafely")
    if not same_device(target, backups):
        raise InstallError("backup must be on the same volume as skills; no files changed")
    for rel in (*FILES, SHARED, "project-orrery/SKILL.md", "orrery-dispatch"):
        check_path(source / "skills", source / "skills" / rel)
        check_path(target, target / rel)
    base_path = target / "project-orrery/SKILL.md"
    if not base_path.is_file():
        raise InstallError("requires an existing project-orrery base; does not install viewer tools")
    block = navigation((source / "skills/project-orrery/SKILL.md").read_bytes())
    desired = {rel: (source / "skills" / rel).read_bytes() for rel in (*FILES, SHARED)}
    before_base = base_path.read_bytes()
    desired["project-orrery/SKILL.md"] = merge_navigation(before_base, block)
    for rel in desired:
        if (target / rel).exists() and not (target / rel).is_file():
            raise InstallError(f"destination file is a directory or special entry: {rel}")
    before = {rel: (target / rel).read_bytes() if (target / rel).is_file() else None for rel in desired}
    for name in NAMES:
        existing = tree_bytes(target / name)
        expected = {rel[len(name) + 1:]: payload for rel, payload in desired.items() if rel.startswith(name + "/")}
        # An exact-content subset may be a preserved partial install. Fill only
        # missing entries on retry; refuse unknown names or changed bytes.
        if any(key not in expected or payload != expected[key] for key, payload in existing.items()):
            raise InstallError(f"existing {name} differs; no overwrite")
    if before[SHARED] is not None and before[SHARED] != desired[SHARED]:
        raise InstallError("shared scope reference differs; no overwrite")
    legacy = tree_bytes(target / "orrery-dispatch")
    if (target / "orrery-dispatch").exists() and not legacy:
        raise InstallError("empty legacy directory requires explicit inspection")
    changes = {rel: payload for rel, payload in desired.items() if before[rel] != payload}
    result = {"status": "preview", "writes_performed": False, "changed_files": sorted(changes),
              "legacy_backup_required": bool(legacy), "viewer_changed": False}
    if not apply:
        return result
    lock = target / ".orrery-workflows.lock"
    check_path(target, lock)
    try:
        descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as error:
        raise InstallError("another install holds the lock") from error
    owned = os.fstat(descriptor)
    backup = None
    try:
        for rel in desired:
            check_path(target, target / rel)
            actual = (target / rel).read_bytes() if (target / rel).is_file() else None
            if actual != before[rel]:
                raise InstallError("destination changed after preview")
        if tree_bytes(target / "orrery-dispatch") != legacy:
            raise InstallError("legacy directory changed after preview")
        if not changes and not legacy:
            return {**result, "status": "unchanged"}
        backups.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(prefix="workflow-", dir=backups))
        for rel in changes:
            if before[rel] is not None:
                saved = backup / "before" / rel
                saved.parent.mkdir(parents=True, exist_ok=True)
                saved.write_bytes(before[rel])
        (backup / "inventory.json").write_text(json.dumps({
            "target": str(target), "changed_files": sorted(changes),
            "original_hashes": {r: hashlib.sha256(v).hexdigest() if v is not None else None
                                for r, v in before.items()},
            "legacy_hashes": {r: hashlib.sha256(v).hexdigest() for r, v in legacy.items()}
        }, indent=2), encoding="utf-8")
        for rel, payload in changes.items():
            destination = target / rel
            check_path(target, destination)
            destination.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(destination, payload)
        if legacy:
            # Explicit validated child only; rename preserves complete legacy contents.
            if tree_bytes(target / "orrery-dispatch") != legacy:
                raise InstallError("legacy changed before backup move")
            os.rename(target / "orrery-dispatch", backup / "orrery-dispatch")
            if tree_bytes(backup / "orrery-dispatch") != legacy:
                raise InstallError("legacy backup verification failed")
        for rel, payload in desired.items():
            if (target / rel).read_bytes() != payload:
                raise InstallError("installed bytes failed verification")
        return {**result, "status": "installed", "writes_performed": True, "backup": str(backup)}
    except Exception as error:
        raise InstallError(f"installation incomplete; preserve files and inspect backup {backup}: {error}") from error
    finally:
        os.close(descriptor)
        if lock.exists():
            current = lock.stat()
            if (current.st_dev, current.st_ino) == (owned.st_dev, owned.st_ino):
                lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--backup-dir", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(install(args.source, args.target, args.backup_dir, apply=args.apply), indent=2))
    except (OSError, InstallError) as error:
        print(json.dumps({"status": "error", "reason": str(error)}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
