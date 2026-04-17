# AGENTS.md

This repo is a template for agent-ready projects. Keep this file short and concrete. When you create a project from this template, replace template notes with project-specific facts.

## Project Purpose

Scaffold a repository so AI coding agents can orient from durable filesystem context instead of long prompts. The root files define hot memory, working state, task checkpoints, and one verification entry point. The original `inherent-context-repo` skill is preserved under `skill/` as the source guide for maintaining the template.

## Hard Invariants

- Keep root instructions under about 150 lines. Failure example: adding framework tutorials or broad style advice to this file instead of putting enforceable rules in tools or docs.
- Prefer scripts over prose for rules that must always hold. Failure example: saying "update task checkpoints" but never checking `tasks/todo.md` in CI or `scripts/verify.sh`.
- Preserve the source skill in `skill/` when changing the template. Failure example: editing root files without updating `skill/assets/` or documenting why the template intentionally diverges.
- Do not store secrets, tokens, private customer data, or local machine paths in the template. Failure example: committing a real `.env` file or a one-user absolute path in `MEMORY.md`.

## Architecture Map

```text
.
├── AGENTS.md                 # Repo-wide agent instructions
├── MEMORY.md                 # Durable, non-obvious corrections
├── WORKING.md                # Current task state and handoff scratch pad
├── README.md                 # Human entry point for using the template
├── tasks/
│   ├── todo.md               # Active procedural checkpoints
│   └── decisions/            # Dated decision records
├── scripts/
│   └── verify.sh             # Single-entry verification command
├── .github/
│   └── copilot-instructions.md
└── skill/
    ├── SKILL.md              # Source inherent-context-repo skill
    ├── assets/               # Drop-in scaffold templates
    └── references/           # Deeper guidance loaded when relevant
```

## Setup Commands

No package install is required for this template.

```bash
scripts/verify.sh
```

## Verification

Run the single verification entry point before marking changes complete:

```bash
scripts/verify.sh
```

For downstream projects, replace the commented sections in `scripts/verify.sh` with the real install, lint, typecheck, test, build, and structure checks.

## Memory

Read `MEMORY.md` at session start. Update it only for durable, non-obvious corrections a competent agent would otherwise repeat.

## Working State

Write `WORKING.md` before context compaction, long pauses, or handoff. Overwrite it freely; it is a scratch pad, not a changelog.

## Structural Locks

- Changes under `skill/**` should be reflected in root scaffold files when they affect template behavior.
- Changes to root scaffold files should preserve downstream usefulness after GitHub "Use this template".
- Any future risky path rule should be enforced by a script called from `scripts/verify.sh`.

## Out Of Scope

- Do not turn this template into a language-specific starter app.
- Do not add dependency managers, lockfiles, or build frameworks unless this repo intentionally becomes a stack-specific template.
- Do not add generated context dumps that duplicate what paths and lockfiles already communicate.
