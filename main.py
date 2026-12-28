"""Entry point: wires the objects together and runs the terminal loop."""
import os
import sys
from pathlib import Path

from agent.command_handler import CommandHandler
from tools.filesystem import FileSystem, FileSystemError
from tools.terminal import (
    DEFAULT_TIMEOUT_SECONDS,
    ExecutionRequest,
    Terminal,
    TerminalError,
)

DEFAULT_WORKSPACE = Path(__file__).resolve().parent / "workspace"


def _shown(text: str) -> str:
    """Make control characters visible, so the prompt cannot be disguised."""
    return text if text.isprintable() and text else repr(text)


def confirm(request: ExecutionRequest) -> bool:
    print("About to run (not sandboxed: it can access anything you can):")
    print(f"  program:  {_shown(request.program)}")
    for number, arg in enumerate(request.args[1:], start=1):
        print(f"  arg {number}:    {_shown(arg)}")
    print(f"  starts in: {request.cwd}")
    print(f"  timeout:  {request.timeout:g}s")
    try:
        answer = input("Run it? [y/N] ")
    except (EOFError, KeyboardInterrupt):
        print()
        return False
    return answer.strip().lower() in ("y", "yes")


def read_timeout() -> float:
    value = os.environ.get("AI_SCS_TIMEOUT")
    if value is None:
        return DEFAULT_TIMEOUT_SECONDS
    try:
        return float(value)
    except ValueError as error:
        raise TerminalError(f"AI_SCS_TIMEOUT is not a number: {value!r}") from error


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_WORKSPACE
    try:
        filesystem = FileSystem(root)
        terminal = Terminal(filesystem.root, confirm, read_timeout())
        handler = CommandHandler(filesystem, terminal)
    except (FileSystemError, TerminalError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print("AI-SCS. Type 'help' for commands.")
    while True:
        try:
            line = input("ai-scs> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        result = handler.handle(line)
        if result.output:
            print(result.output)
        if result.should_exit:
            return 0


if __name__ == "__main__":
    sys.exit(main())
