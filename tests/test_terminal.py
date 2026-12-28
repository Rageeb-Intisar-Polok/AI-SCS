import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools import terminal
from tools.terminal import (
    ExecutableNotFoundError,
    ExecutionCancelled,
    Terminal,
    TerminalError,
)


class TerminalTestCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def run_python(self, code, **options):
        shell = Terminal(self.root, lambda request: True, **options)
        return shell.run([sys.executable, "-c", code])


class ExecutionTests(TerminalTestCase):
    def test_captures_streams_exit_code_and_duration(self):
        result = self.run_python(
            "import sys; print('out'); print('err', file=sys.stderr); sys.exit(3)"
        )
        self.assertEqual((result.stdout, result.stderr, result.exit_code), ("out\n", "err\n", 3))
        self.assertGreater(result.duration, 0)
        self.assertFalse(result.timed_out)

    def test_starts_in_the_given_folder(self):
        result = self.run_python("import os; print(os.getcwd())")
        self.assertEqual(Path(result.stdout.strip()).resolve(), self.root)

    def test_stdin_is_empty(self):
        result = self.run_python("import sys; print(repr(sys.stdin.read()))")
        self.assertEqual(result.stdout, "''\n")

    def test_timeout_keeps_partial_output(self):
        result = self.run_python(
            "import time; print('started', flush=True); time.sleep(30)", timeout=2
        )
        self.assertTrue(result.timed_out)
        self.assertIsNone(result.exit_code)
        self.assertIn("started", result.stdout)
        self.assertLess(result.duration, 10)

    def test_timeout_is_not_held_up_by_a_grandchild(self):
        result = self.run_python(
            "import subprocess, sys, time; "
            "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(5)'], cwd=sys.prefix); "
            "time.sleep(30)",
            timeout=1,
        )
        self.assertTrue(result.timed_out)
        self.assertLess(result.duration, 4)

    def test_long_output_keeps_the_end(self):
        with mock.patch.object(terminal, "MAX_OUTPUT_BYTES", 10):
            result = self.run_python("print('x' * 100 + 'END', end='')")
        self.assertIn("93 bytes", result.stdout)
        self.assertTrue(result.stdout.endswith("xxxxxxxEND"))

    def test_interrupt_is_reported(self):
        with mock.patch("subprocess.run", side_effect=KeyboardInterrupt):
            self.assertTrue(self.run_python("pass").interrupted)

    def test_os_error_becomes_terminal_error(self):
        with mock.patch("subprocess.run", side_effect=PermissionError(13, "denied")):
            with self.assertRaisesRegex(TerminalError, "denied"):
                self.run_python("pass")


class GuardTests(TerminalTestCase):
    def test_declined_command_never_starts(self):
        with mock.patch("subprocess.run") as run:
            with self.assertRaises(ExecutionCancelled):
                Terminal(self.root, lambda request: False).run([sys.executable])
        run.assert_not_called()

    def test_missing_executable_is_not_offered_for_approval(self):
        confirm = mock.Mock()
        for name in ("no-such-program-xyz", "./missing"):
            with self.subTest(name), self.assertRaises(ExecutableNotFoundError):
                Terminal(self.root, confirm).run([name])
        confirm.assert_not_called()

    def test_relative_path_entries_are_ignored(self):
        planted = self.root / ("planted.bat" if os.name == "nt" else "planted")
        planted.write_text("")
        planted.chmod(0o755)
        previous = os.getcwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, previous)
        with mock.patch.dict(os.environ, {"PATH": "."}):
            with self.assertRaises(ExecutableNotFoundError):
                Terminal(self.root, lambda request: True).run(["planted"])

    def test_batch_files_refuse_cmd_characters(self):
        confirm = mock.Mock()
        shell = Terminal(self.root, confirm)
        with mock.patch.object(Terminal, "_find", return_value="C:\\node\\npm.CMD"):
            with self.assertRaisesRegex(TerminalError, "Refused"):
                shell.run(["npm", "install", "x&calc"])
        confirm.assert_not_called()

    def test_rejects_invalid_timeout(self):
        for value in (0, -1, float("nan"), float("inf")):
            with self.subTest(value), self.assertRaises(TerminalError):
                Terminal(self.root, lambda request: True, timeout=value)


if __name__ == "__main__":
    unittest.main()
