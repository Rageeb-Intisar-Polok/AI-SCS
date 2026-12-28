# Testing
Run from the project root: `python -m unittest -v`

| File | Covers |
|---|---|
| `tests/test_filesystem.py` | Normal use, security, errors |
| `tests/test_terminal.py` | Real child processes (the current Python), confirmation, timeout |
| `tests/test_command_handler.py` | Parsing, dispatch, messages |
| `tests/test_docs.py` | Doc links work; source files and commands are documented |

- Use `tempfile.TemporaryDirectory`; never test against `workspace/`.
- Symlink tests skip where the system forbids creating symlinks.
- For a bug, write the failing test first.
