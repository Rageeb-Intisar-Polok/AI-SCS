import tempfile
import unittest
from pathlib import Path

from tools.filesystem import FileSystem, FileSystemError, PathOutsideWorkspaceError


class FileSystemTestCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.fs = FileSystem(self.base / "workspace")
        self.secret = self.base / "secret.txt"
        self.secret.write_text("top secret", encoding="utf-8")

    def link(self, name, target):
        try:
            (self.fs.root / name).symlink_to(target)
        except OSError:
            self.skipTest("symlinks are not permitted on this system")


class NormalUseTests(FileSystemTestCase):
    def test_create_makes_an_empty_file(self):
        self.fs.create_file("notes.txt")
        self.assertEqual(self.fs.read_file("notes.txt"), "")

    def test_read_returns_content(self):
        (self.fs.root / "a.txt").write_text("hello", encoding="utf-8")
        self.assertEqual(self.fs.read_file("a.txt"), "hello")

    def test_list_puts_folders_first(self):
        self.fs.create_file("a.txt")
        (self.fs.root / "src").mkdir()
        self.assertEqual([p.name for p in self.fs.list_dir()], ["src", "a.txt"])

    def test_tree_reports_depth(self):
        (self.fs.root / "src").mkdir()
        self.fs.create_file("src/app.py")
        self.assertEqual(
            [(d, p.name) for d, p in self.fs.tree()],
            [(0, "src"), (1, "app.py")],
        )


class SecurityTests(FileSystemTestCase):
    def test_rejects_parent_traversal(self):
        for attempt in ("../secret.txt", "a/../../secret.txt"):
            with self.subTest(attempt), self.assertRaises(PathOutsideWorkspaceError):
                self.fs.read_file(attempt)

    def test_rejects_absolute_path_outside(self):
        with self.assertRaises(PathOutsideWorkspaceError):
            self.fs.read_file(str(self.secret))

    def test_rejects_sibling_with_same_prefix(self):
        with self.assertRaises(PathOutsideWorkspaceError):
            self.fs.create_file("../workspace-evil.txt")

    def test_cannot_create_outside(self):
        with self.assertRaises(PathOutsideWorkspaceError):
            self.fs.create_file("../new.txt")
        self.assertFalse((self.base / "new.txt").exists())

    def test_rejects_symlink_pointing_outside(self):
        self.link("shortcut", self.secret)
        with self.assertRaises(PathOutsideWorkspaceError):
            self.fs.read_file("shortcut")

    def test_tree_does_not_enter_symlinked_folders(self):
        self.link("outside", self.base)
        self.assertEqual([p.name for _, p in self.fs.tree()], ["outside"])


class ErrorTests(FileSystemTestCase):
    def test_create_never_overwrites(self):
        (self.fs.root / "a.txt").write_text("keep me", encoding="utf-8")
        with self.assertRaises(FileSystemError):
            self.fs.create_file("a.txt")
        self.assertEqual(self.fs.read_file("a.txt"), "keep me")

    def test_missing_parent_folder(self):
        with self.assertRaises(FileSystemError):
            self.fs.create_file("nope/a.txt")

    def test_unreadable_targets(self):
        (self.fs.root / "folder").mkdir()
        (self.fs.root / "bad.bin").write_bytes(b"\xff\xfe\x80")
        (self.fs.root / "nul.bin").write_bytes(b"a\x00b")
        for name in ("missing.txt", "folder", "bad.bin", "nul.bin", "x\0y"):
            with self.subTest(name), self.assertRaises(FileSystemError):
                self.fs.read_file(name)


if __name__ == "__main__":
    unittest.main()
