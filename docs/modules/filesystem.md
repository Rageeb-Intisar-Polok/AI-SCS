# Filesystem: `tools/filesystem.py`
Tests: `tests/test_filesystem.py`. Read [security](../security.md) before changing path handling.

## Interface
| Member | Behaviour |
|---|---|
| `FileSystem(root: Path)` | Creates and resolves the workspace |
| `root` | Resolved workspace path |
| `list_dir() -> list[Path]` | Root only; folders first, then by name |
| `tree() -> list[tuple[int, Path]]` | Depth-first; does not enter symlinked folders |
| `read_file(name) -> str` | UTF-8 (BOM accepted); rejects missing, non-file, binary, over `MAX_READ_BYTES` (1,000,000) |
| `create_file(name) -> None` | Empty file; fails if it exists or the parent folder is missing |

Private: `_resolve` (security boundary), `_children` (sorted listing).

## Errors
`FileSystemError`, and its subclass `PathOutsideWorkspaceError`. Messages are shown to the user.
Import both from this module.
