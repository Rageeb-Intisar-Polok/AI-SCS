"""Turns a line of text into a filesystem call and a result.

Never prints or reads input, so a future GUI can reuse it unchanged.
"""
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from tools.filesystem import FileSystem, FileSystemError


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


class CommandHandler:
    def __init__(self, filesystem: FileSystem) -> None:
        self._fs = filesystem
        # One table drives both dispatch and help, so they cannot drift apart.
        self._commands = {
            "help": Command("help", "Show available commands", False, self._help),
            "pwd": Command("pwd", "Show working directory", False, self._pwd),
            "ls": Command("ls", "List files and folders", False, self._ls),
            "tree": Command("tree", "Display directory structure", False, self._tree),
            "read": Command("read <filename>", "Read a file", True, self._read),
            "create": Command("create <filename>", "Create an empty file", True, self._create),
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

    def _exit(self) -> CommandResult:
        return CommandResult("Goodbye.", should_exit=True)
