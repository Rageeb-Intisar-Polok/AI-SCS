# Design decisions
Append new entries; do not rewrite old ones. If one is replaced, say so in the new entry.

| # | Decision | Why |
|---|---|---|
| 1 | Handler returns `CommandResult` instead of printing | Reusable by a GUI; testable |
| 2 | Workspace root is injected | Tests use temporary folders |
| 3 | Default workspace is a separate `workspace/` | Agent cannot touch its own source by default |
| 4 | Resolve first, then check containment | Catches `..`, absolute paths, symlinks |
| 5 | Domain exception at the tool boundary | Handler needs no `OSError` knowledge |
| 6 | One command table | Help and dispatch cannot drift apart |
| 7 | `Terminal` itself requires a `confirm` callback | No caller, including a future agent loop, can run without approval; `tools` still does no I/O |
| 8 | Every command is confirmed; no safe or destructive lists | Such lists are easy to get around |
| 9 | The handler splits text, the terminal takes an argument list | Parsing is interface work; the tool stays usable without text |
| 10 | Own quote rules: backslashes are literal | POSIX escaping would destroy Windows paths |
| 11 | Own program lookup | `npm.cmd` is found on Windows; files in the current folder are ignored |
| 12 | Capture to temporary files, not pipes | A surviving child process cannot stall a timeout; bounded memory |
