"""Sandboxed filesystem operations.

Knows nothing about commands or terminals. Every user-supplied path goes
through _resolve(), and every failure leaves as a FileSystemError.
"""
from pathlib import Path

MAX_READ_BYTES = 1_000_000


class FileSystemError(Exception):
    """An expected failure with a message that is safe to show the user."""


class PathOutsideWorkspaceError(FileSystemError):
    """The requested path is not inside the workspace."""


class FileSystem:
    def __init__(self, root: Path) -> None:
        try:
            root.mkdir(parents=True, exist_ok=True)
            # Resolve once, so later comparisons use the real location.
            self._root = root.resolve()
        except OSError as error:
            raise FileSystemError(f"Cannot use workspace {root}: {error}") from error

    @property
    def root(self) -> Path:
        return self._root

    def _resolve(self, user_path: str) -> Path:
        """The security boundary: return a real path inside the workspace."""
        try:
            # resolve() collapses '..' and follows symlinks BEFORE the check.
            # An absolute user_path replaces the root here and is then checked.
            path = (self._root / user_path).resolve()
        except (OSError, RuntimeError, ValueError) as error:
            raise FileSystemError(f"Invalid path: {user_path!r}") from error
        if not path.is_relative_to(self._root):
            raise PathOutsideWorkspaceError(f"Access denied: {user_path}")
        return path

    def _children(self, directory: Path) -> list[Path]:
        """Directory entries: folders first, then files, each alphabetical."""
        try:
            return sorted(
                directory.iterdir(),
                key=lambda p: (not p.is_dir(), p.name.lower()),
            )
        except OSError as error:
            raise FileSystemError(f"Cannot list {directory.name}: {error.strerror}") from error

    def list_dir(self) -> list[Path]:
        return self._children(self._root)

    def tree(self) -> list[tuple[int, Path]]:
        """Depth-first (depth, path) pairs. Symlinked folders are not entered."""
        entries: list[tuple[int, Path]] = []

        def walk(directory: Path, depth: int) -> None:
            for child in self._children(directory):
                entries.append((depth, child))
                if child.is_dir() and not child.is_symlink():
                    walk(child, depth + 1)

        walk(self._root, 0)
        return entries

    def read_file(self, filename: str) -> str:
        path = self._resolve(filename)
        try:
            if not path.exists():
                raise FileSystemError(f"File not found: {filename}")
            if not path.is_file():
                raise FileSystemError(f"Not a file: {filename}")
            if path.stat().st_size > MAX_READ_BYTES:
                raise FileSystemError(f"File is too large to display: {filename}")
            content = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as error:
            raise FileSystemError(f"Not a UTF-8 text file: {filename}") from error
        except OSError as error:
            raise FileSystemError(f"Cannot read {filename}: {error.strerror}") from error
        if "\0" in content:
            raise FileSystemError(f"Binary file: {filename}")
        return content

    def create_file(self, filename: str) -> None:
        path = self._resolve(filename)
        try:
            # exist_ok=False: never silently accept an existing file.
            path.touch(exist_ok=False)
        except FileExistsError as error:
            raise FileSystemError(f"Already exists: {filename}") from error
        except FileNotFoundError as error:
            raise FileSystemError(f"Parent folder does not exist: {filename}") from error
        except OSError as error:
            raise FileSystemError(f"Cannot create {filename}: {error.strerror}") from error
