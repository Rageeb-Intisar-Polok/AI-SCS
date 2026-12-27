# Maintaining the docs
Update what your change affects, in the same change:

| Change | Update |
|---|---|
| Command added or changed | `docs/modules/command-handler.md`, `README.md` |
| Public method or behaviour changed | that module's doc |
| New source file | `docs/architecture.md`, a module doc, the routing table in `AI_START_HERE.md` |
| Design choice made | `docs/decisions.md` |
| Limit added or removed | `docs/security.md` |
| Task finished | `docs/roadmap.md`, `docs/changelog.md`, "Current state" in `AI_START_HERE.md` |

- Each fact has one home; link to it instead of copying it.
- Keep `AI_START_HERE.md` short. It routes; it does not explain.
- Run `python -m unittest` before handing over.
