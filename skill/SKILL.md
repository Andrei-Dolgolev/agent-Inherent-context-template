---
name: inherent-context-repo
description: Use this skill whenever organizing, auditing, scaffolding, or refactoring a repository so AI coding agents (Claude Code, Cursor, Codex, Copilot, Aider, etc.) can work with minimal prompt context. Triggers include: setting up or cleaning AGENTS.md / CLAUDE.md / .cursorrules / .github/copilot-instructions.md files; designing a new repo layout; reviewing an existing repo for "agent readiness", "context rot", or "prompt bloat"; deciding between monorepo vs polyrepo for agent use; adding memory files (MEMORY.md, WORKING.md) or path-based policy locks; planning a large refactor with file manifests / virtual-tree maps; splitting specialist subagents via role files; building regression time capsules for agent rulebooks; or whenever the user mentions "inherent context", "agent context", "path as meaning", "path as policy", "structural locks", "agent harness", or "repo-as-interface". Use this skill even if the user doesn't explicitly name it — if they're making decisions about directory layout, instruction files, agent memory, or how an agent should navigate a codebase, it applies.
---

# Inherent Context Repo Design

This skill teaches you to treat a repository as an **agent-readable operating environment**. The highest-leverage work is rarely adding more instructions; it's arranging files, paths, scripts, memory, and checks so the correct behavior becomes the easiest behavior.

## Why this matters

Everything an agent reads from prompts or tools is **extrinsic context**: expensive, transient, and invocation-specific. Everything it infers from the filesystem — lockfiles, directory names, colocated tests, nearby instruction files — is **inherent context**: free, durable, and git-tracked.

Shift work from prompts to structure whenever you can. The repo becomes the semantic interface.

## Core principles

1. **Prefer structure over prompts.** Encode architecture in directories, package boundaries, colocated tests, dependency manifests, and scripted checks. Reserve instruction files for the non-obvious parts.
2. **Keep root canon small.** Root `AGENTS.md` holds repo-wide truths: purpose, stack, global commands, hard invariants, architecture map, verification. It does not restate framework facts the model already knows.
3. **Closest instruction wins.** Place nested `AGENTS.md` at meaningful architectural boundaries. They add only the local rules the root can't know, and they stay short.
4. **Paths are policy.** A directory can imply a required workflow — "edits under `services/api/**` require a matching entry in `tasks/todo.md`". The filesystem, not the prompt, enforces the gate.
5. **Move fragile process into scripts.** If a rule must always hold, prefer a script, lint, test, or hook. Prose is advisory; scripts are policy.
6. **Memory by temperature.** Hot memory (read every session), warm memory (searched), deep memory (entities and relationships). Don't cram history into static instruction files.
7. **Protect rule changes with regression tests.** Rulebooks drift. Preserve historical prompts + environment pointers and replay them when you change the rules.

## When this skill triggers, follow this workflow

### Step 1 — Understand the ask

First determine which mode you're in. Pick one:

- **Scaffold mode**: user wants to create a new repo or subtree ready for agents.
- **Audit mode**: user has an existing repo and wants it reviewed / cleaned up.
- **Targeted mode**: user wants a specific piece (only `AGENTS.md`, only memory files, only structural locks, only a refactor manifest).

If unclear, ask once which they want before producing files. Also ask about their stack (JS/TS, Python, Go, Rust, Java, mixed) and whether they use one agent (e.g. Claude Code) or multiple. The stack determines ecosystem conventions; the agent set determines whether to emit `AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, etc.

### Step 2 — Read the environment

Before proposing anything, inspect what's there. Look for:

- **Lockfiles at root** (`package-lock.json`, `pnpm-lock.yaml`, `go.mod`, `Cargo.lock`, `uv.lock`, `poetry.lock`, etc.) — these tell you the stack without reading a single doc.
- **Existing instruction files** (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, `.github/copilot-instructions.md`, `README.md`).
- **Directory shape at depth 1-2** — is it using ecosystem conventions (`apps/`, `packages/`, `cmd/`, `internal/`)?
- **Test placement** — colocated with sources or in a detached `tests/` tree?
- **CI files** and `scripts/` to see what verification already exists.

This is itself an example of inherent context: you just learned the architecture by reading paths, not prose.

### Step 3 — Apply the layout

Use the recommended skeleton as a **target shape, not a template**. Adapt names to the ecosystem; don't force every repo into one mold.

```text
repo/
  AGENTS.md                 # root canon — small, repo-wide
  MEMORY.md                 # hot memory — durable corrections
  WORKING.md                # current task state / handoff
  <lockfile>                # defines the stack
  docker-compose.yml        # local orchestration, if relevant
  tasks/
    todo.md                 # active checkpoints
    decisions/              # dated decision records
      YYYY-MM-DD-topic.md
  docs/
    architecture/
      overview.md
      boundaries.md
    runbooks/
      verification.md
  scripts/
    verify.sh | verify.ps1  # single-entry verification
    check-structure.*       # structural policy scripts
  apps/                     # deployable units (JS/TS convention)
    web/
      AGENTS.md             # local rules for this app only
      src/
      __tests__/
    api/
      AGENTS.md
  packages/                 # reusable workspace packages
    models/
      AGENTS.md
  internal/                 # private implementation (Go convention)
  deploy/
    AGENTS.md
```

**Ecosystem swaps you should make automatically:**

- Go repo → use `cmd/`, `internal/`, `pkg/` instead of `apps/`, `packages/`.
- Python monorepo → use `src/` layout and a `pyproject.toml` workspace.
- Rust → use cargo workspaces with `crates/`.
- Single-service repo → drop `apps/`/`packages/`; keep `src/`, `tests/`, `scripts/`, `docs/`.

The goal is: when a fresh agent walks the tree, the paths already name the concepts. See `references/repo-audit-checklist.md` for a full list of signals worth preserving or adding.

### Step 4 — Write the instruction files

The root `AGENTS.md` is the most abused file in agent-driven repos. The failure mode is always the same: it grows into a dumping ground that teaches the model things it already knows. Keep it under ~150 lines.

Use `assets/AGENTS.md.template` as the scaffold. Fill in only:

- **Project purpose** — one paragraph, what the system is for.
- **Hard invariants** — non-negotiables with one failure example each (e.g. "never log PII; see `packages/logging/redact.ts`").
- **Architecture map** — a tree with one-line ownership per directory.
- **Setup commands** — exact commands.
- **Verification** — exact command(s), ideally a single `scripts/verify.*` entry point.
- **Memory & working state pointers** — "read `MEMORY.md` at session start, write `WORKING.md` before handoff".

**Do not** put in root `AGENTS.md`: framework tutorials, style rules a linter can enforce, boilerplate about "write clean code", or anything path-local.

Nested `AGENTS.md` go at architectural boundaries — one per app, one per publishable package, one per deploy tree — and only when they add real local rules the root can't encode. A nested file that restates what the model already knows causes **context rot**: it costs tokens and adds no signal. If you can't name 3 concrete local rules, don't create the file.

Read `references/agents-md-patterns.md` for good/bad examples and how to write nested files for each ecosystem.

### Step 5 — Wire memory

Create three files at root (templates in `assets/`):

- `MEMORY.md` — **hot memory**. Dated entries of durable, non-obvious corrections. Example entry: "Agent tried `notebooklm-mcp-auth` directly on Windows; correct path is `wsl.exe bash -lc "/home/andrey/.local/bin/notebooklm-mcp-auth"` because the MCP server reads `/home/andrey/.notebooklm-mcp/auth.json`." Bad entry: "React components use props."
- `WORKING.md` — current task state, used before context compaction, long pauses, or handoff. Fields: current task, files touched, commands run, open decisions, next step.
- Optional `memory/YYYY-MM-DD.md` — daily logs for repos with high session volume.

For teams that need warm memory (cross-session search) or deep memory (entity graphs), see `references/memory-architecture.md`. These are tooling choices (Mem0, Zep, Supermemory for warm; Graphiti, A-Mem for deep) and usually sit outside the repo.

The heartbeat cycle — a quiet-period pass where the agent distills `WORKING.md` into dated entries in `MEMORY.md` — is documented in the same reference.

### Step 6 — Install structural locks

Structural locks are file-system rules that force a checkpoint before risky actions. They live in two places: prose in the nearest `AGENTS.md`, and a script in `scripts/` that enforces them.

Canonical lock patterns:

- Editing `services/api/**` → require an updated entry in `tasks/todo.md` with the plan.
- Editing `deploy/**` → require reading `docs/runbooks/release.md` and running `scripts/check-deploy-policy.*`.
- Changing public models in `packages/models/**` → require a schema changelog entry.
- Moving >N files in one change → require a `tasks/decisions/YYYY-MM-DD-refactor.md` with the refactor map.

Prose is advisory. If a lock is load-bearing, enforce it with a script invoked by CI or a pre-commit hook. See `references/structural-locks.md` for a ready-to-adapt enforcement script and more lock shapes.

### Step 7 — Give verification a single entry point

The biggest source of "task marked done but wasn't" is agents guessing which subset of tests to run. Fix it with one script:

```text
scripts/verify.sh    # or verify.ps1 on Windows-first repos
```

`verify` should run install check, lint, typecheck, unit tests, and build — whatever your definition of "green" is. Reference this script by name in `AGENTS.md` under "Verification". Then an agent has no judgment call to make: "run `scripts/verify.sh`, report exit code, paste tail of output."

### Step 8 — For large refactors, use virtual-tree meta-files

Don't let agents refactor by mutating physical files in a long chain of edits. Instead, capture intent as data, diff, then execute minimal moves. Shape:

```text
tasks/decisions/YYYY-MM-DD-refactor-map.md
tasks/virtual-tree.before.json
tasks/virtual-tree.after.json
tasks/file-manifest.json
```

Workflow: capture current tree → draft target tree → diff → apply in batched moves → run structural checks → update the refactor map with actual results. Details and JSON shapes in `references/virtual-tree-refactors.md`.

### Step 9 — For specialist work, use bounded role files

If you find yourself writing "only do X" rules that apply to one kind of task, spin out a subagent role file instead. Location depends on the tool:

```text
.github/agents/security-reviewer.agent.md
.github/agents/researcher.agent.md
.claude/agents/coder.md
```

Useful bounds (tool-dependent):

- `tools:` — restrict to read/grep/test only.
- `user-invocable: true/false` — hide internal agents from the UI.
- `disable-model-invocation: true` — prevent other agents from calling privileged ones.
- `agents: []` — whitelist which subagents this role may call.

Why: smaller blast radius, cleaner main-agent context, exploratory noise stays inside the subagent.

### Step 10 — Protect rule changes with regression tests

When you edit `AGENTS.md` or a rulebook, treat it like code. Keep dated **time capsules**: a JSON file that records a past prompt + the repo state + environment + expected functional outcome. Before merging a rule change, replay each capsule against the new rules at low temperature and check the functional outcome (not exact syntax). Block rule changes that break known successful behavior.

This is the only defense against silent prompt drift. See `references/repo-audit-checklist.md` for capsule shape and harness notes.

## Anti-patterns to call out

Flag these in audit mode; avoid them in scaffold mode:

- Massive root `AGENTS.md` that recaps framework basics.
- Generated context files that restate what lockfiles already communicate.
- Using a detached RAG index as the only source of architectural truth.
- Policies that only exist as prose when a linter / script could enforce them.
- Hidden local persistence (sqlite in `.venv/`, scratch files gitignored) that encodes state the team can't see.
- Subagents with broad tool permissions and no path scoping.
- Large refactors done by direct mutation with no manifest or target tree.
- Tasks marked done without running `scripts/verify.*`.

## Output expectations

When this skill runs end-to-end, produce:

1. A short summary of what inherent context the repo already communicates (free wins).
2. A ranked list of gaps, each tagged as *structure*, *instruction*, *policy*, *memory*, or *verification*.
3. Concrete files to create or modify, using the templates in `assets/`.
4. For risky or multi-directory changes, a decision record in `tasks/decisions/` before touching code.

Always link recommendations back to the concrete benefit: **what becomes cheaper for a future agent because of this change?** If you can't answer that, cut the recommendation.

## What this skill should not do

- Force a generic monorepo layout onto repos that don't want one.
- Add instructions the agent can infer from lockfiles, README, or ecosystem convention.
- Replace working tests with prose rules.
- Create subagents unless the user approves and the host environment supports them.
- Treat every repo as a blank slate — adapt to what's already there.

## References

Load these only when relevant:

- `references/agents-md-patterns.md` — root + nested `AGENTS.md` patterns, good/bad examples, per-ecosystem adjustments.
- `references/memory-architecture.md` — tiered memory (hot/warm/deep), heartbeat cycle, tool options.
- `references/structural-locks.md` — lock shapes, enforcement scripts, failure modes.
- `references/virtual-tree-refactors.md` — manifest shapes and the diff-then-apply workflow.
- `references/repo-audit-checklist.md` — end-to-end audit checklist and regression-capsule format.

## Assets

Drop-in files for scaffold mode:

- `assets/AGENTS.md.template`
- `assets/MEMORY.md.template`
- `assets/WORKING.md.template`
- `assets/verify.sh.template`
- `assets/todo.md.template`
