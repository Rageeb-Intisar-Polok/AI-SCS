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
