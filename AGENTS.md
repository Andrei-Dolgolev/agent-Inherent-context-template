# AGENTS.md

This repo is a research-maintained template for agent-ready projects. Keep this file short and concrete. When you create a project from this template, replace template notes with project-specific facts.

## Project Purpose

Scaffold a repository so AI coding agents can orient from durable filesystem context instead of long prompts. The root files define hot memory, working state, task checkpoints, one verification entry point, and a single-topic research loop for `inherent-context`. The original `inherent-context-repo` skill is preserved under `skill/` as the source guide for maintaining the template.

## Hard Invariants

- Keep root instructions under about 150 lines. Failure example: adding framework tutorials or broad style advice to this file instead of putting enforceable rules in tools or docs.
- Prefer scripts over prose for rules that must always hold. Failure example: saying "update task checkpoints" but never checking `tasks/todo.md` in CI or `scripts/verify.sh`.
- Preserve the source skill in `skill/` when changing the template. Failure example: editing root files without updating `skill/assets/` or documenting why the template intentionally diverges.
- Keep research automation single-topic for now. Failure example: adding generic multi-topic config before `scripts/research-update.sh inherent-context` proves useful.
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
├── research/
│   ├── topic.md              # Current single-topic scope
│   ├── sources/              # NotebookLM source manifests
│   ├── prompts/              # NotebookLM and Codex prompts
│   └── notes/                # Dated research packets
├── scripts/
│   ├── research-update.sh    # Create dated inherent-context research packets
│   └── verify.sh             # Single-entry verification command
├── .github/
│   └── copilot-instructions.md
└── skill/
    ├── SKILL.md              # Source inherent-context-repo skill
    ├── assets/               # Drop-in scaffold templates
    └── references/           # Deeper guidance loaded when relevant
```

## Setup Commands

No package install is required for this template. `python3` is required for `scripts/research-update.sh` and the unit tests.

```bash
scripts/research-update.sh inherent-context
scripts/verify.sh
```

## Verification

Run the single verification entry point before marking changes complete:

```bash
scripts/verify.sh
```

For downstream projects, replace the commented sections in `scripts/verify.sh` with the real install, lint, typecheck, test, build, and structure checks.

## Research Loop

`scripts/research-update.sh inherent-context` creates a dated research packet under `research/notes/`. Add the manifest sources to NotebookLM, run the included prompt, paste the synthesis into the packet, and use the Codex prompt to propose reviewed template changes.

## Memory

Read `MEMORY.md` at session start. Update it only for durable, non-obvious corrections a competent agent would otherwise repeat.

## Working State

Write `WORKING.md` before context compaction, long pauses, or handoff. Overwrite it freely; it is a scratch pad, not a changelog.

## Structural Locks

- Changes under `skill/**` should be reflected in root scaffold files when they affect template behavior.
- Changes to root scaffold files should preserve downstream usefulness after GitHub "Use this template".
- Changes under `research/**` should keep `inherent-context` as the only supported topic until multi-topic support is intentionally designed.
- Any future risky path rule should be enforced by a script called from `scripts/verify.sh`.

## Out Of Scope

- Do not turn this template into a language-specific starter app.
- Do not add dependency managers, lockfiles, or build frameworks unless this repo intentionally becomes a stack-specific template.
- Do not add generated context dumps that duplicate what paths and lockfiles already communicate.
