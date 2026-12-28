import sys
import tempfile
import unittest
from pathlib import Path

from agent.command_handler import CommandHandler
from tools.filesystem import FileSystem
from tools.terminal import Terminal


class CommandHandlerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.fs = FileSystem(Path(temp.name))
        self.approve = True
        self.requests = []
        terminal = Terminal(self.fs.root, self.confirm)
        self.handler = CommandHandler(self.fs, terminal)

    def confirm(self, request):
        self.requests.append(request)
        return self.approve

    def run_command(self, line):
        return self.handler.handle(line).output

    def test_help_lists_every_command(self):
        output = self.run_command("help")
        for name in ("help", "pwd", "ls", "tree", "read", "create", "run", "exit"):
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

    def test_run_keeps_quoted_arguments_and_backslashes(self):
        line = f'run "{sys.executable}" -c "import sys; print(sys.argv[1:])" "a b" c\\d #e ""'
        output = self.run_command(line)
        self.assertIn(repr(["a b", "c\\d", "#e", ""]), output)
        self.assertIn("Exit code: 0", output)

    def test_run_passes_shell_syntax_as_plain_text(self):
        self.run_command(f'run "{sys.executable}" -c pass && echo > x.txt')
        self.assertEqual(self.requests[0].args[3:], ("&&", "echo", ">", "x.txt"))
        self.assertFalse((self.fs.root / "x.txt").exists())

    def test_run_declined(self):
        self.approve = False
        output = self.run_command(f'run "{sys.executable}" -c "open(\'x\', \'w\')"')
        self.assertIn("Cancelled", output)
        self.assertFalse((self.fs.root / "x").exists())

    def test_run_bad_input(self):
        self.assertIn("Usage", self.run_command("run"))
        self.assertIn("No closing quotation", self.run_command('run echo "open'))
        self.assertIn("Executable not found", self.run_command("run no-such-program-xyz"))
        self.assertIn("No command", self.run_command('run ""'))
        self.assertEqual(self.requests, [])

    def test_exit(self):
        self.assertTrue(self.handler.handle("exit").should_exit)


if __name__ == "__main__":
    unittest.main()
