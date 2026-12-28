# Command handler: `agent/command_handler.py`
Tests: `tests/test_command_handler.py`

## Contract
`CommandHandler(filesystem, terminal).handle(line) -> CommandResult(output, should_exit)`. It does not raise for expected failures and does no I/O of its own. `run` may call the terminal's confirmation callback.

## Commands
| Usage | Method |
|---|---|
| `help` | `_help` |
| `pwd` | `_pwd` |
| `ls` | `_ls` |
| `tree` | `_tree` |
| `read <filename>` | `_read` |
| `create <filename>` | `_create` |
| `run <command>` | `_run` |
| `exit` | `_exit` |

## Behaviour
- The `_commands` table drives both dispatch and `help`.
- Input is split once, so a filename may contain spaces. Quotes are not stripped from filenames.
- `run` splits its argument again (`_split`): single or double quotes group words, backslashes are literal (there are no escapes), `#` is ordinary. To pass a double quote, wrap it in single quotes.
- Command names are case-insensitive.
- `takes_argument` is a bool: a command takes zero or one argument.
- `FileSystemError` and `TerminalError` become `Error: ...`; `ExecutionCancelled` is shown as is.
- `_report` formats an `ExecutionResult`: stdout, stderr, then exit code (or why it stopped) and duration.
- Labels: folders end with `/`, symlinks with `@`.
