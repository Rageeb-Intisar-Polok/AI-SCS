"""Runs external programs after the user approves each one.

Knows nothing about commands typed into AI-SCS, and never prints or reads
input. This is NOT a sandbox: a started program can do anything the user can.
"""
import math
import os
import subprocess
import tempfile
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import IO, Optional

DEFAULT_TIMEOUT_SECONDS = 300.0
MAX_OUTPUT_BYTES = 100_000
# cmd.exe interprets these, and Windows uses cmd.exe to run .bat/.cmd files.
BATCH_UNSAFE = frozenset('&|<>^%!"\r\n')


class TerminalError(Exception):
    """An expected failure with a message that is safe to show the user."""


class ExecutableNotFoundError(TerminalError):
    """No runnable program matches the command name."""


class ExecutionCancelled(TerminalError):
    """The user did not approve the command."""


@dataclass(frozen=True)
class ExecutionRequest:
    """What the user is asked to approve."""
    program: str
    args: tuple[str, ...]
    cwd: Path
    timeout: float


@dataclass(frozen=True)
class ExecutionResult:
    """A program that started. exit_code is None if we had to stop it."""
    exit_code: Optional[int]
    stdout: str
    stderr: str
    duration: float
    timed_out: bool = False
    interrupted: bool = False


def _runnable(path: str) -> Optional[str]:
    """Return the file that would run for this path, adding PATHEXT on Windows."""
    candidates = [path]
    if os.name == "nt":
        extensions = os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";")
        if Path(path).suffix.upper() not in [e.upper() for e in extensions]:
            candidates = [path + e for e in extensions if e]
    for candidate in candidates:
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return None


def _read_tail(stream: IO[bytes]) -> str:
    """Decode the end of a captured stream; errors are usually printed last."""
    size = stream.seek(0, os.SEEK_END)
    stream.seek(max(0, size - MAX_OUTPUT_BYTES))
    text = stream.read(MAX_OUTPUT_BYTES).decode("utf-8", errors="replace")
    text = text.replace("\r\n", "\n")
    if size > MAX_OUTPUT_BYTES:
        text = f"[earlier output omitted: {size - MAX_OUTPUT_BYTES} bytes]\n{text}"
    return text


class Terminal:
    def __init__(
        self,
        cwd: Path,
        confirm: Callable[[ExecutionRequest], bool],
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        if not (math.isfinite(timeout) and timeout > 0):
            raise TerminalError(f"Timeout must be a positive number of seconds: {timeout}")
        self._cwd = cwd
        self._confirm = confirm
        self._timeout = timeout

    def _find(self, name: str) -> str:
        """Turn a command name into the full path of the program to start."""
        if os.path.dirname(name):
            # An explicit path such as ./build.sh is relative to the workspace.
            found = _runnable(os.path.join(self._cwd, name))
        else:
            # Only absolute PATH entries, so that a file planted in the current
            # folder cannot stand in for a program such as git.
            found = next(
                filter(None, (
                    _runnable(os.path.join(folder, name))
                    for folder in os.get_exec_path()
                    if os.path.isabs(folder)
                )),
                None,
            )
        if found is None:
            raise ExecutableNotFoundError(f"Executable not found: {name}")
        return found

    def run(self, args: Sequence[str]) -> ExecutionResult:
        """Ask for approval, then run args[0] with the remaining arguments."""
        if not args or not args[0]:
            raise TerminalError("No command given.")
        if any("\0" in arg for arg in args):
            raise TerminalError("A command cannot contain a NUL character.")
        program = self._find(args[0])
        argv = [program, *args[1:]]
        if program.lower().endswith((".bat", ".cmd")):
            if any(BATCH_UNSAFE.intersection(arg) for arg in argv):
                raise TerminalError(
                    "Refused: batch files cannot safely receive any of & | < > ^ % ! \""
                )

        request = ExecutionRequest(program, tuple(args), self._cwd, self._timeout)
        if not self._confirm(request):
            raise ExecutionCancelled("Cancelled: nothing was run.")
        return self._execute(argv)

    def _execute(self, argv: list[str]) -> ExecutionResult:
        exit_code: Optional[int] = None
        timed_out = interrupted = False
        # Files, not pipes: a surviving grandchild process cannot keep run()
        # waiting after a timeout, and large output does not fill memory.
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            started = time.monotonic()
            try:
                exit_code = subprocess.run(
                    argv,
                    cwd=self._cwd,
                    stdin=subprocess.DEVNULL,  # nothing may wait for typed input
                    stdout=out,
                    stderr=err,
                    timeout=self._timeout,
                    check=False,  # a non-zero exit code is a result, not an error
                    shell=False,
                ).returncode
            except subprocess.TimeoutExpired:
                timed_out = True
            except KeyboardInterrupt:
                interrupted = True
            except OSError as error:
                raise TerminalError(f"Cannot run {argv[0]}: {error.strerror}") from error
            duration = time.monotonic() - started
            return ExecutionResult(
                exit_code, _read_tail(out), _read_tail(err), duration,
                timed_out, interrupted,
            )
