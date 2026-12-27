"""Entry point: wires the objects together and runs the terminal loop."""
import sys
from pathlib import Path

from agent.command_handler import CommandHandler
from tools.filesystem import FileSystem, FileSystemError

DEFAULT_WORKSPACE = Path(__file__).resolve().parent / "workspace"


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_WORKSPACE
    try:
        handler = CommandHandler(FileSystem(root))
    except FileSystemError as error:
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
