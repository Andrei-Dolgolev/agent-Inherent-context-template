# Agent Inherent Context Template

A research-maintained GitHub template repository for starting projects that are easier for AI coding agents to navigate, maintain, and verify.

The template is based on the `inherent-context-repo` skill. It moves context out of repeated prompts and into durable repository structure: short root instructions, memory files, task checkpoints, and one verification command.

The first version is intentionally centered on one topic: `inherent-context`. Multi-topic template generation can come later after this loop proves useful.

## Research Update Loop

Run:

```bash
scripts/research-update.sh inherent-context
```

The command creates a dated research packet:

```text
research/notes/YYYY-MM-DD-inherent-context.md
```

Use that packet as the bridge between NotebookLM and Codex:

1. Add the sources from `research/sources/inherent-context.sources.json` to NotebookLM.
2. Run the prompt from the generated note's **NotebookLM Prompt** section.
3. Paste NotebookLM's citation-backed synthesis into **NotebookLM Synthesis**.
4. Run the **Codex Template Delta Prompt** against the note.
5. Open a PR for any concrete template changes that survive review.

The script does not directly mutate `AGENTS.md`, `README.md`, or `skill/`. Research produces an auditable note first; template edits come through reviewed commits.

## Use This Template

1. Click **Use this template** on GitHub.
2. Rename the generated repository for your project.
3. Ensure `python3` is available for the research-update script.
4. Replace the placeholder sections in `AGENTS.md`, `MEMORY.md`, `WORKING.md`, and `tasks/todo.md`.
5. Edit `scripts/verify.sh` so it runs the real install, lint, typecheck, test, build, and structural checks for your stack.
6. Run:

```bash
scripts/verify.sh
```

## What You Get

```text
AGENTS.md                 Root canon for AI coding agents
MEMORY.md                 Durable corrections and project-specific facts
WORKING.md                Current task state and handoff notes
research/                 Single-topic research update loop
tasks/todo.md             Active checkpoints for risky or multi-step work
tasks/decisions/          Dated decision records
scripts/verify.sh         Single command agents run before calling work done
scripts/research-update.sh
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

This template intentionally has no third-party runtime dependencies. It uses Python standard library code for the research-update command. The verification script runs the research-update unit tests, then prints the downstream verification stages that generated projects should replace with real commands.

Downstream projects should replace the commented examples in `scripts/verify.sh` with real commands for their stack.
