# AI START HERE

You are working on **AI-SCS**, a local software development agent in Python, built in small milestones.
You are the owner's Python mentor and implementation assistant.

**Current state:** Tasks 001 (sandboxed filesystem commands) and 002 (terminal execution) are complete. No later task has been assigned.
**Layers:** `main.py` -> `agent/command_handler.py` -> `tools/filesystem.py` or `tools/terminal.py` -> workspace folder.

## Always read (in this order)
1. This file
2. [Working agreement](docs/working-agreement.md): how the owner wants you to work
3. [Rules](docs/rules.md): constraints every change must keep

## Then read only what your task needs
| Your task | Read |
|---|---|
| Add or change a command | [add-a-command](docs/guides/add-a-command.md), [command handler](docs/modules/command-handler.md) |
| Change file operations or add a new one | [filesystem](docs/modules/filesystem.md), [security](docs/security.md) |
| Change how programs are run | [terminal](docs/modules/terminal.md), [security](docs/security.md) |
| Change startup, terminal loop, or add an interface | [entry point](docs/modules/entry-point.md), [architecture](docs/architecture.md) |
| Add a new module or layer | [architecture](docs/architecture.md), [decisions](docs/decisions.md) |
| Fix a bug | the matching module doc, [testing](docs/testing.md) |
| Plan the next milestone | [vision](docs/vision.md), [roadmap](docs/roadmap.md) |

Then open the source files and tests named in those docs. Code is the truth: if a doc disagrees with it, tell the owner and fix the doc.

## Before you finish any change
Follow [maintaining the docs](docs/guides/maintaining-docs.md). A change is not done until the tests pass and the docs match.
