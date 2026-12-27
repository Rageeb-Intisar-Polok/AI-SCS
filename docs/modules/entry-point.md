# Entry point: `main.py`
- Workspace is `sys.argv[1]` if given, otherwise `workspace/` beside `main.py`. It is created if missing.
- Builds `FileSystem`, injects it into `CommandHandler`, loops on `input`.
- Returns exit code 1 if the workspace cannot be used, 0 on `exit`, Ctrl+C or end of input.
- Holds no command logic. Another interface (such as a GUI) would call `CommandHandler.handle` the same way.
- No automated tests cover this file; check it by running `python main.py`.
