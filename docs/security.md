# Security boundary
File commands stay inside the workspace. `run` does not.

`_resolve` joins the input to the root, calls `resolve()` (collapses `..`, follows symlinks), then requires `is_relative_to(root)`.
Do not replace this with a string prefix check.

Any new path-taking operation must call `_resolve` and get tests for: `../`, an absolute outside path, and an escaping symlink.

## Known limits
- Not an operating system sandbox. A program started by `run` bypasses it entirely.
- A link swapped in between check and access is not handled.
- Hard links to outside files are not detected.
- `tree` has no size limit.
- `list_dir` and `tree` return real `Path` objects; callers must not use them for file access.
- File content is printed as is, including terminal control characters.

## Running programs
The only protection is the user reading the confirmation. `cwd` only sets where a program starts.
- Never use `shell=True`, and never run without `confirm`.
- On Windows `.bat` and `.cmd` files run through `cmd.exe`, so arguments containing its special characters are refused.
- An approved program can run other programs (`npm install` runs package scripts; `dotnet build` runs build targets).
- A timeout or Ctrl+C stops the started process, not processes that it started. These may keep running.
- Programs inherit all environment variables, including any secrets.
- Command output is printed as is, including terminal control characters.
- Captured output has no disk size limit while the program runs.
