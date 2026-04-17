# Agent Inherent Context Template

A GitHub template repository for starting projects that are easier for AI coding agents to navigate, maintain, and verify.

The template is based on the `inherent-context-repo` skill. It moves context out of repeated prompts and into durable repository structure: short root instructions, memory files, task checkpoints, and one verification command.

## Use This Template

1. Click **Use this template** on GitHub.
2. Rename the generated repository for your project.
3. Replace the placeholder sections in `AGENTS.md`, `MEMORY.md`, `WORKING.md`, and `tasks/todo.md`.
4. Edit `scripts/verify.sh` so it runs the real install, lint, typecheck, test, build, and structural checks for your stack.
5. Run:

```bash
scripts/verify.sh
```

## What You Get

```text
AGENTS.md                 Root canon for AI coding agents
MEMORY.md                 Durable corrections and project-specific facts
WORKING.md                Current task state and handoff notes
tasks/todo.md             Active checkpoints for risky or multi-step work
tasks/decisions/          Dated decision records
scripts/verify.sh         Single command agents run before calling work done
.github/copilot-instructions.md
skill/                    Source skill and references used to maintain this template
```

## How To Adapt It

Keep `AGENTS.md` small. It should contain only repo-wide facts that a capable agent cannot infer from the tree, lockfiles, tests, or existing docs.

Use nested `AGENTS.md` files only at real architectural boundaries, such as deployable apps, publishable packages, or infrastructure directories. If a nested file cannot name concrete local rules, skip it.

Put load-bearing process into scripts. A policy that must always be followed belongs in `scripts/verify.sh`, CI, a linter, or a focused check script. Prose is useful for orientation, but scripts enforce behavior.

## Included Skill

The original skill material lives under `skill/`:

- `skill/SKILL.md`
- `skill/references/agents-md-patterns.md`
- `skill/references/memory-architecture.md`
- `skill/references/structural-locks.md`
- `skill/references/virtual-tree-refactors.md`
- `skill/references/repo-audit-checklist.md`
- `skill/assets/*`

Use those files when evolving this template or auditing a downstream repository.

## Verification

This template intentionally has no language-specific dependencies. The default verification script prints each expected stage and exits successfully.

Downstream projects should replace the commented examples in `scripts/verify.sh` with real commands for their stack.
