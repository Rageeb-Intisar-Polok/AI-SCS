# Command handler: `agent/command_handler.py`
Tests: `tests/test_command_handler.py`

## Contract
`CommandHandler(filesystem).handle(line) -> CommandResult(output, should_exit)`. It does not raise for expected failures and does no I/O of its own.

## Commands
| Usage | Method |
|---|---|
| `help` | `_help` |
| `pwd` | `_pwd` |
| `ls` | `_ls` |
| `tree` | `_tree` |
| `read <filename>` | `_read` |
| `create <filename>` | `_create` |
| `exit` | `_exit` |

## Behaviour
- The `_commands` table drives both dispatch and `help`.
- Input is split once, so a filename may contain spaces. Quotes are not stripped.
- Command names are case-insensitive.
- `takes_argument` is a bool: a command takes zero or one argument.
- `FileSystemError` becomes `Error: ...`.
- Labels: folders end with `/`, symlinks with `@`.
