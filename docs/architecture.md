# Architecture

    terminal -> main.py -> agent/command_handler.py -> tools/filesystem.py -> workspace
                                                       -> tools/terminal.py   -> other programs

| File | Responsibility | Details |
|---|---|---|
| `main.py` | Build objects, run input loop, print | [entry point](modules/entry-point.md) |
| `agent/command_handler.py` | Parse, dispatch, format | [command handler](modules/command-handler.md) |
| `tools/filesystem.py` | Sandboxed file operations | [filesystem](modules/filesystem.md) |
| `tools/terminal.py` | Approved program execution | [terminal](modules/terminal.md) |
| `agent/__init__.py`, `tools/__init__.py`, `tests/__init__.py` | Package markers, no logic | |
| `tests/test_filesystem.py`, `tests/test_terminal.py`, `tests/test_command_handler.py`, `tests/test_docs.py` | Tests | [testing](testing.md) |

ASP.NET analogy: handler = controller, `FileSystem` = service/repository, `main.py` = composition root.

Flow of `read a.txt`: `main` -> `CommandHandler.handle` -> `_read` -> `FileSystem.read_file` -> `_resolve` -> a `CommandResult` returns -> `main` prints it.

Flow of `run git status`: `_run` splits the text into `["git", "status"]` -> `Terminal.run` finds the program -> calls `confirm` (supplied by `main`) -> `subprocess.run` -> `ExecutionResult` -> `_report` -> `main` prints it.
