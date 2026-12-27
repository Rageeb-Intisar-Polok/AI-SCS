import tempfile
import unittest
from pathlib import Path

from agent.command_handler import CommandHandler
from tools.filesystem import FileSystem


class CommandHandlerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.fs = FileSystem(Path(temp.name))
        self.handler = CommandHandler(self.fs)

    def run_command(self, line):
        return self.handler.handle(line).output

    def test_help_lists_every_command(self):
        output = self.run_command("help")
        for name in ("help", "pwd", "ls", "tree", "read", "create", "exit"):
            self.assertIn(name, output)

    def test_pwd_shows_workspace(self):
        self.assertEqual(self.run_command("pwd"), str(self.fs.root))

    def test_create_then_list(self):
        self.assertEqual(self.run_command("ls"), "(empty)")
        self.run_command("create my notes.txt")
        self.assertEqual(self.run_command("ls"), "my notes.txt")

    def test_tree_and_read(self):
        (self.fs.root / "src").mkdir()
        (self.fs.root / "src" / "app.py").write_text("print(1)", encoding="utf-8")
        self.assertEqual(self.run_command("tree"), ".\n    src/\n        app.py")
        self.assertEqual(self.run_command("read src/app.py"), "print(1)")

    def test_bad_input_gives_a_message_not_a_crash(self):
        self.assertIn("Unknown command", self.run_command("delete x"))
        self.assertIn("Usage", self.run_command("read"))
        self.assertIn("Usage", self.run_command("ls extra"))
        self.assertIn("Access denied", self.run_command("read ../x"))
        self.assertEqual(self.run_command("   "), "")

    def test_exit(self):
        self.assertTrue(self.handler.handle("exit").should_exit)


if __name__ == "__main__":
    unittest.main()
