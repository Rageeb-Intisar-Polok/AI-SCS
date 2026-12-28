# Entry point: `main.py`
- Workspace is `sys.argv[1]` if given, otherwise `workspace/` beside `main.py`. It is created if missing.
- Builds `FileSystem` and `Terminal`, injects both into `CommandHandler`, loops on `input`.
- `confirm` shows each command and runs it only on `y` or `yes`.
- The environment variable `AI_SCS_TIMEOUT` sets the command timeout in seconds (default 300).
- Returns exit code 1 if the workspace or timeout is unusable, 0 on `exit`, Ctrl+C or end of input.
- Holds no command logic. Another interface (such as a GUI) would call `CommandHandler.handle` the same way.
- No automated tests cover this file; check it by running `python main.py`.
