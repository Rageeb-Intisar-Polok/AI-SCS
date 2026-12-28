# AI-SCS — local development agent

Requires Python 3.9+. Standard library only.

**AI assistants: read [AI_START_HERE.md](AI_START_HERE.md) first.**

## Run
    python main.py                  # uses ./workspace
    python main.py path/to/folder   # uses another workspace (created if missing)

## Test
    python -m unittest -v

## Commands
`help`, `pwd`, `ls`, `tree`, `read <filename>`, `create <filename>`, `run <command>`, `exit`

`run` asks before starting a program and is **not** limited to the workspace (see [security](docs/security.md)).
Example: `run git status`. Set `AI_SCS_TIMEOUT` (seconds, default 300) to change the timeout.

## Documentation
Start at [AI_START_HERE.md](AI_START_HERE.md). It routes to the files in `docs/`.
