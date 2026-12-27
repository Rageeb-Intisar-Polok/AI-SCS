# Rules every change must keep
- Python 3.9+, standard library only (tests included: `unittest`).
- `pathlib` for filesystem work.
- Dependencies point one way: `main` -> `agent` -> `tools`. Never the reverse.
- Only `main.py` calls `print` or `input`.
- Only `tools/` touches workspace files.
- Every user-supplied path goes through `FileSystem._resolve`.
- Expected failures become `FileSystemError`; the user never sees a traceback for them.
- No existing file is overwritten silently.
