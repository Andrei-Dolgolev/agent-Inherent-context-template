# Virtual-Tree Refactors

Large refactors done by direct mutation fail. Agents lose track of half-moved files, shims go missing, and the tree ends up in a state nobody planned. The fix borrows from Virtual DOM: describe intent as data, diff, then apply minimal physical changes.

## When to use this pattern

Trigger this workflow when any of the following hold:

- The change will move, rename, or create more than ~20 files.
- Multiple packages or apps change their public surface.
- The refactor spans more than one sitting.
- A rollback might be needed partway through.

For small, local renames, a direct edit is fine. This pattern is overhead, so use it when the overhead pays for itself.

## Files involved

```text
tasks/decisions/YYYY-MM-DD-refactor-map.md   # human-readable plan
tasks/virtual-tree.before.json               # current tree snapshot
tasks/virtual-tree.after.json                # target tree
tasks/file-manifest.json                     # file-level actions
```

These filenames are conventions, not a tool requirement. Adapt names if your team prefers, but keep them under `tasks/` so structural locks can require them.

## Refactor map — shape

`tasks/decisions/YYYY-MM-DD-refactor-map.md`:

```markdown
# Refactor: <short name>
Date: YYYY-MM-DD
Owner: <name>
Related tickets: <links>

## Goal
One paragraph. What is the end state? Why now?

## Current tree
Tree listing of affected directories only. Keep it small.

## Target tree
Same shape, after the refactor.

## Moves
- packages/old-models/src/user.ts → packages/models/src/user.ts
- apps/web/src/legacy/* → apps/web/src/deprecated/*

## Creates
- packages/models/CHANGELOG.md
- apps/web/src/deprecated/README.md

## Deletes
- packages/old-models/**  (after shim window expires YYYY-MM-DD)

## Compatibility shims
- packages/old-models/src/index.ts re-exports from packages/models
  during the shim window.

## Verification
- scripts/verify.sh passes.
- scripts/check-imports.sh shows no imports from packages/old-models.

## Rollback
- Revert the commit series on branch `refactor/<short-name>`.
- Shims stay in place; deletes happen only in a follow-up commit.
```

## Virtual-tree JSON — shape

`tasks/virtual-tree.before.json` and `tasks/virtual-tree.after.json` use the same schema:

```json
{
  "generated_at": "2026-04-17T10:00:00Z",
  "files": [
    {
      "path": "packages/models/src/user.ts",
      "role": "shared model",
      "owner": "packages/models",
      "public_api": true,
      "planned_action": "move"
    },
    {
      "path": "packages/old-models/src/user.ts",
      "role": "shared model (legacy)",
      "owner": "packages/old-models",
      "public_api": true,
      "planned_action": "delete_after_shim"
    }
  ]
}
```

`planned_action` values: `keep`, `create`, `move`, `rename`, `delete`, `delete_after_shim`.

Keep the JSON minimal — these files are read by scripts, not humans. The refactor map is the narrative.

## File manifest — shape

`tasks/file-manifest.json` is the actionable diff. A script produces it from `before` and `after`:

```json
{
  "moves": [
    { "from": "packages/old-models/src/user.ts", "to": "packages/models/src/user.ts" }
  ],
  "creates": ["packages/models/CHANGELOG.md"],
  "deletes_after": "2026-05-17",
  "deletes": ["packages/old-models/**"],
  "shims": [
    { "path": "packages/old-models/src/index.ts", "kind": "reexport", "target": "packages/models" }
  ]
}
```

A script applies the manifest in batched git operations (`git mv`, `git rm`, create files). Agents do not edit the tree by hand once the manifest exists.

## Workflow

1. **Capture** current tree into `virtual-tree.before.json`. A script walks the relevant subtree(s) and emits the JSON.
2. **Draft** the target tree into `virtual-tree.after.json`. This is human work, optionally drafted by the agent.
3. **Diff** the two files into `file-manifest.json`. A script does this — do not hand-author the manifest.
4. **Write** `tasks/decisions/YYYY-MM-DD-refactor-map.md` with the narrative, shim window, verification, and rollback plan. Reference the three JSON files.
5. **Apply** the manifest in batched operations. Commit the moves separately from the shim additions separately from the deletes.
6. **Verify** with `scripts/verify.sh` and any structural-check scripts (`scripts/check-imports.sh`, etc.).
7. **Update** the refactor map with actual results — what changed, what broke, what follow-ups remain.

## Why this beats direct edits

- **Resumable**: if the session ends mid-refactor, the next session reads the manifest and continues.
- **Auditable**: the commit series is clean — one commit per batched action.
- **Reviewable**: humans review intent in the refactor map, not a thousand-file diff.
- **Reversible**: shims stay in place; deletes are a separate, dated commit.
- **Agent-friendly**: every step has a file-based artifact. No one needs to hold the whole refactor in their head.

## Common failure modes

- **Manifest drift**: the agent starts applying moves, a reviewer asks for a change, and the manifest isn't updated. Fix: any deviation from the manifest means regenerating the manifest.
- **Shims that never die**: compatibility shims turn into permanent reachbacks. Put a `deletes_after` date in the manifest and add a structural lock that fails CI after that date.
- **Public API changes without a version bump**: add a changelog entry requirement to the refactor map's verification section, and wire it to a structural lock.

## Automating capture and diff

A small Python script is enough. Shape:

```python
# scripts/tree_snapshot.py
import json, pathlib, sys

ROOTS = sys.argv[1:] or ["packages", "apps"]
files = []
for root in ROOTS:
    for p in pathlib.Path(root).rglob("*"):
        if p.is_file():
            files.append({
                "path": str(p),
                "role": "",
                "owner": str(p.parents[-3]) if len(p.parents) >= 3 else "",
                "public_api": False,
                "planned_action": "keep",
            })
print(json.dumps({"files": files}, indent=2))
```

And a diff:

```python
# scripts/tree_diff.py
import json, sys
before = json.load(open(sys.argv[1]))
after = json.load(open(sys.argv[2]))
b = {f["path"]: f for f in before["files"]}
a = {f["path"]: f for f in after["files"]}
creates = sorted(set(a) - set(b))
deletes = sorted(set(b) - set(a))
moves = []  # detect via role+owner heuristics or explicit pairing
print(json.dumps({"creates": creates, "deletes": deletes, "moves": moves}, indent=2))
```

Don't over-engineer the tooling. A refactor is a one-shot event; the manifest just needs to be good enough for the reviewers and the agent applying it.
