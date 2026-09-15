"""Local workflow bundle/installation checks; no native Git or external services."""
import importlib.util
from pathlib import Path
import re
import stat
from types import SimpleNamespace
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("workflow_installer", ROOT / "scripts/install_workflow_skills.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class WorkflowInstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="orrery-workflow-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.target = self.root / "skills"
        self.backups = self.root / "backups"
        (self.target / "project-orrery").mkdir(parents=True)
        self.original = b"---\nname: project-orrery\ndescription: Local development copy\n---\n# Local custom\n\n## Scaffold safely\nKeep my tools and local edits.\n"
        self.base = self.target / "project-orrery/SKILL.md"
        self.base.write_bytes(self.original)
        (self.target / "unrelated").mkdir()
        (self.target / "unrelated/SKILL.md").write_text("unrelated custom skill")
        (self.target / "orrery-dispatch").mkdir()
        (self.target / "orrery-dispatch/SKILL.md").write_bytes(b"old local dispatch")
        (self.target / "orrery-dispatch/notes.txt").write_bytes(b"preserve me too")

    def snapshot(self):
        return {p.relative_to(self.target).as_posix(): p.read_bytes()
                for p in self.target.rglob("*") if p.is_file()}

    def install(self, apply=False):
        return installer.install(ROOT, self.target, self.backups, apply=apply)

    def test_preview_has_no_writes(self):
        before = self.snapshot()
        result = self.install()
        self.assertEqual(result["status"], "preview")
        self.assertFalse(result["writes_performed"])
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.backups.exists())

    def test_install_preserves_local_base_and_legacy(self):
        result = self.install(True)
        self.assertEqual(result["status"], "installed")
        backup = Path(result["backup"])
        self.assertEqual((backup / "before/project-orrery/SKILL.md").read_bytes(), self.original)
        self.assertEqual((backup / "orrery-dispatch/SKILL.md").read_bytes(), b"old local dispatch")
        self.assertEqual((backup / "orrery-dispatch/notes.txt").read_bytes(), b"preserve me too")
        self.assertFalse((self.target / "orrery-dispatch").exists())
        block = installer.navigation((ROOT / "skills/project-orrery/SKILL.md").read_bytes())
        self.assertEqual(self.base.read_bytes().replace(block + b"\n\n", b""), self.original)
        self.assertEqual((self.target / "unrelated/SKILL.md").read_text(), "unrelated custom skill")
        for name in installer.NAMES:
            self.assertTrue((self.target / name / "SKILL.md").is_file())

    def test_second_install_is_idempotent(self):
        self.install(True)
        before, backups = self.snapshot(), list(self.backups.iterdir())
        result = self.install(True)
        self.assertEqual(result["status"], "unchanged")
        self.assertFalse(result["writes_performed"])
        self.assertEqual(before, self.snapshot())
        self.assertEqual(backups, list(self.backups.iterdir()))

    def test_modified_companion_refuses_without_writes(self):
        self.install(True)
        (self.target / "orrery-execute/SKILL.md").write_text("my local change")
        before = self.snapshot()
        with self.assertRaises(installer.InstallError):
            self.install(True)
        self.assertEqual(before, self.snapshot())

    def test_unknown_shared_reference_refuses(self):
        path = self.target / installer.SHARED
        path.parent.mkdir()
        path.write_text("mine")
        before = self.snapshot()
        with self.assertRaises(installer.InstallError):
            self.install(True)
        self.assertEqual(before, self.snapshot())

    def test_ambiguous_navigation_refuses(self):
        self.base.write_bytes(self.original + installer.START)
        before = self.snapshot()
        with self.assertRaises(installer.InstallError):
            self.install(True)
        self.assertEqual(before, self.snapshot())

    def test_missing_anchor_refuses(self):
        self.base.write_bytes(b"custom file without expected anchor")
        with self.assertRaises(installer.InstallError):
            self.install(True)
        self.assertFalse(self.backups.exists())

    def test_crlf_base_is_preserved(self):
        old = self.original.replace(b"\n", b"\r\n")
        self.base.write_bytes(old)
        self.install(True)
        block = installer.navigation((ROOT / "skills/project-orrery/SKILL.md").read_bytes()).replace(b"\n", b"\r\n")
        self.assertEqual(self.base.read_bytes().replace(block + b"\r\n\r\n", b""), old)
        self.assertEqual(self.install(True)["status"], "unchanged")

    def test_directory_at_file_destination_refuses_before_writes(self):
        (self.target / installer.SHARED).mkdir(parents=True)
        before = self.snapshot()
        with self.assertRaises(installer.InstallError):
            self.install(True)
        self.assertEqual(before, self.snapshot())
        self.assertFalse(self.backups.exists())

    def test_existing_lock_refuses(self):
        (self.target / ".orrery-workflows.lock").write_text("another owner")
        before = self.snapshot()
        with self.assertRaises(installer.InstallError):
            self.install(True)
        self.assertEqual(before, self.snapshot())

    def test_write_failure_preserves_original_and_backup(self):
        with mock.patch.object(installer, "atomic_write", side_effect=OSError("injected failure")):
            with self.assertRaisesRegex(installer.InstallError, "incomplete"):
                self.install(True)
        self.assertEqual(self.base.read_bytes(), self.original)
        self.assertEqual((self.target / "orrery-dispatch/notes.txt").read_bytes(), b"preserve me too")
        backups = list(self.backups.iterdir())
        self.assertEqual(len(backups), 1)
        self.assertEqual((backups[0] / "before/project-orrery/SKILL.md").read_bytes(), self.original)

    def test_move_failure_does_not_delete_legacy(self):
        with mock.patch.object(installer.os, "rename", side_effect=OSError("injected rename failure")):
            with self.assertRaisesRegex(installer.InstallError, "incomplete"):
                self.install(True)
        self.assertEqual((self.target / "orrery-dispatch/notes.txt").read_bytes(), b"preserve me too")
        self.assertEqual(self.install(True)["status"], "installed")

    def test_partial_install_retries_matching_subset(self):
        original_write = installer.atomic_write
        count = 0
        def fail_second(path, payload):
            nonlocal count
            count += 1
            if count == 2:
                raise OSError("injected after one successful write")
            original_write(path, payload)
        with mock.patch.object(installer, "atomic_write", side_effect=fail_second):
            with self.assertRaisesRegex(installer.InstallError, "incomplete"):
                self.install(True)
        self.assertTrue((self.target / installer.FILES[0]).is_file())
        self.assertEqual(self.install(True)["status"], "installed")
        self.assertEqual(self.install(True)["status"], "unchanged")

    def test_cross_volume_refuses_before_writes(self):
        before = self.snapshot()
        with mock.patch.object(installer, "same_device", return_value=False):
            with self.assertRaisesRegex(installer.InstallError, "same volume"):
                self.install(True)
        self.assertEqual(before, self.snapshot())
        self.assertFalse(self.backups.exists())

    def test_reparse_attribute_is_rejected(self):
        child = self.target / "reparse"
        child.mkdir()
        with mock.patch.object(Path, "lstat", return_value=SimpleNamespace(
                st_mode=stat.S_IFDIR, st_file_attributes=0x400)):
            with self.assertRaisesRegex(installer.InstallError, "reparse"):
                installer.check_path(self.target, child)

    def test_backup_inside_skills_refuses(self):
        with self.assertRaises(installer.InstallError):
            installer.install(ROOT, self.target, self.target / "backup", apply=True)

    def test_linked_companion_refuses(self):
        external = self.root / "external"
        external.mkdir()
        try:
            (self.target / "orrery-execute").symlink_to(external, target_is_directory=True)
        except OSError:
            self.skipTest("symlink creation unavailable")
        with self.assertRaises(installer.InstallError):
            self.install(True)
        self.assertFalse(list(external.iterdir()))

    def test_required_base_missing_refuses(self):
        self.base.unlink()
        with self.assertRaises(installer.InstallError):
            self.install(True)


class WorkflowContentTests(unittest.TestCase):
    def test_companion_references_resolve_inside_bundle(self):
        for name in installer.NAMES:
            for path in (ROOT / "skills" / name).rglob("*.md"):
                for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                    resolved = (path.parent / target).resolve()
                    self.assertTrue(resolved.is_relative_to((ROOT / "skills").resolve()), target)
                    self.assertTrue(resolved.is_file(), target)

    def test_source_navigation_is_well_formed(self):
        block = installer.navigation((ROOT / "skills/project-orrery/SKILL.md").read_bytes())
        self.assertEqual(block.count(installer.START), 1)
        self.assertEqual(block.count(installer.END), 1)


if __name__ == "__main__":
    unittest.main()
