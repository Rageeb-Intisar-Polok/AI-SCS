# Security boundary
All file access stays inside the workspace.

`_resolve` joins the input to the root, calls `resolve()` (collapses `..`, follows symlinks), then requires `is_relative_to(root)`.
Do not replace this with a string prefix check.

Any new path-taking operation must call `_resolve` and get tests for: `../`, an absolute outside path, and an escaping symlink.

## Known limits
- Not an operating system sandbox. Running terminal commands would bypass it entirely.
- A link swapped in between check and access is not handled.
- Hard links to outside files are not detected.
- `tree` has no size limit.
- `list_dir` and `tree` return real `Path` objects; callers must not use them for file access.
- File content is printed as is, including terminal control characters.
