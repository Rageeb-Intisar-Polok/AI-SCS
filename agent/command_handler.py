"""Turns a line of text into a tool call and a result.

Never prints or reads input, so a future GUI can reuse it unchanged.
"""
import shlex
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from tools.filesystem import FileSystem, FileSystemError
from tools.terminal import ExecutionCancelled, ExecutionResult, Terminal, TerminalError


@dataclass(frozen=True)
class CommandResult:
    output: str = ""
    should_exit: bool = False


@dataclass(frozen=True)
class Command:
    usage: str
    description: str
    takes_argument: bool
    run: Callable[..., CommandResult]


def _label(path: Path) -> str:
    if path.is_symlink():
        return f"{path.name}@"
    return f"{path.name}/" if path.is_dir() else path.name


def _split(line: str) -> list[str]:
    """Split into arguments. Quotes group words; backslashes stay literal."""
    lexer = shlex.shlex(line, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = ""  # '#' is an ordinary character here
    lexer.escape = ""  # keeps Windows paths such as src\\app intact
    return list(lexer)


def _report(result: ExecutionResult) -> str:
    if result.timed_out:
        status = "Timed out; the command was stopped."
    elif result.interrupted:
        status = "Interrupted; the command was stopped."
    else:
        status = f"Exit code: {result.exit_code}"
    sections = [
        f"--- {title} ---\n{text.rstrip()}"
        for title, text in (("stdout", result.stdout), ("stderr", result.stderr))
        if text
    ]
    return "\n".join([*sections, f"{status} ({result.duration:.2f}s)"])


class CommandHandler:
    def __init__(self, filesystem: FileSystem, terminal: Terminal) -> None:
        self._fs = filesystem
        self._terminal = terminal
        # One table drives both dispatch and help, so they cannot drift apart.
        self._commands = {
            "help": Command("help", "Show available commands", False, self._help),
            "pwd": Command("pwd", "Show working directory", False, self._pwd),
            "ls": Command("ls", "List files and folders", False, self._ls),
            "tree": Command("tree", "Display directory structure", False, self._tree),
            "read": Command("read <filename>", "Read a file", True, self._read),
            "create": Command("create <filename>", "Create an empty file", True, self._create),
            "run": Command("run <command>", "Run a program (asks first)", True, self._run),
            "exit": Command("exit", "Exit application", False, self._exit),
        }

    def handle(self, line: str) -> CommandResult:
        # Split only once, so filenames may contain spaces and backslashes.
        parts = line.strip().split(maxsplit=1)
        if not parts:
            return CommandResult()
        name, args = parts[0].lower(), parts[1:]

        command = self._commands.get(name)
        if command is None:
            return CommandResult(f"Unknown command: {name}. Type 'help'.")
        if len(args) != int(command.takes_argument):
            return CommandResult(f"Usage: {command.usage}")
        try:
            return command.run(*args)
        except FileSystemError as error:
            return CommandResult(f"Error: {error}")
        except ExecutionCancelled as error:
            return CommandResult(str(error))
        except TerminalError as error:
            return CommandResult(f"Error: {error}")

    def _help(self) -> CommandResult:
        return CommandResult("\n".join(
            f"{c.usage:<20}{c.description}" for c in self._commands.values()
        ))

    def _pwd(self) -> CommandResult:
        return CommandResult(str(self._fs.root))

    def _ls(self) -> CommandResult:
        entries = self._fs.list_dir()
        return CommandResult("\n".join(map(_label, entries)) or "(empty)")

    def _tree(self) -> CommandResult:
        lines = ["."]
        lines += [f"{'    ' * (depth + 1)}{_label(path)}" for depth, path in self._fs.tree()]
        return CommandResult("\n".join(lines))

    def _read(self, filename: str) -> CommandResult:
        return CommandResult(self._fs.read_file(filename))

    def _create(self, filename: str) -> CommandResult:
        self._fs.create_file(filename)
        return CommandResult(f"Created: {filename}")

    def _run(self, command_line: str) -> CommandResult:
        try:
            args = _split(command_line)
        except ValueError as error:  # for example, an unclosed quote
            return CommandResult(f"Error: {error}")
        return CommandResult(_report(self._terminal.run(args)))

    def _exit(self) -> CommandResult:
        return CommandResult("Goodbye.", should_exit=True)
