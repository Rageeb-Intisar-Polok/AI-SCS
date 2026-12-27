# Add a command
1. If it needs new file behaviour, add a method in `tools/filesystem.py` first ([filesystem](../modules/filesystem.md)), with tests.
2. In `agent/command_handler.py`, add a `_name` method returning `CommandResult`.
3. Register it in `_commands`.
4. Add handler tests.
5. Update docs per [maintaining the docs](maintaining-docs.md).

Commands needing two or more arguments (such as writing content) require changing the parsing and `takes_argument`.
