# Terminal: `tools/terminal.py`
Tests: `tests/test_terminal.py`. Read [security](../security.md) before changing it.

## Interface
| Member | Behaviour |
|---|---|
| `Terminal(cwd, confirm, timeout=300)` | `confirm(ExecutionRequest) -> bool` is required; timeout is in seconds, positive and finite |
| `run(args) -> ExecutionResult` | Finds the program, asks `confirm`, runs it |
| `ExecutionRequest` | `program` (full path), `args`, `cwd`, `timeout` |
| `ExecutionResult` | `exit_code` (`None` if stopped), `stdout`, `stderr`, `duration`, `timed_out`, `interrupted` |

## Behaviour
- A bare name is searched in absolute `PATH` folders only; on Windows `PATHEXT` applies, so `npm` finds `npm.cmd`. A name containing a folder is relative to `cwd`.
- A non-zero exit code is a normal result.
- stdin is empty, so a program that asks a question gets end of input.
- Output is captured through temporary files, shown after the program ends (no streaming), decoded as UTF-8 with replacement, and cut to the last `MAX_OUTPUT_BYTES` (100,000) per stream.
- Shell features (pipes, redirection, `&&`, wildcards, `cd` and other built-ins) are not provided.

## Errors
`TerminalError`, with subclasses `ExecutableNotFoundError` and `ExecutionCancelled`. Raised only when nothing ran.
