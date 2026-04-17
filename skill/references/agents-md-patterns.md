# AGENTS.md Patterns

`AGENTS.md` is the most abused file in agent-driven repos. This reference collects patterns that work, patterns that fail, and adaptations per ecosystem. Read it when you're writing or editing an `AGENTS.md` at any level of the tree.

## The two rules

1. **Root canon is small.** The root file says what's true for the whole repo and nothing more.
2. **Closest file wins.** A nested file adds only the local rules the root can't know. If it repeats the root, delete it.

## Root `AGENTS.md` — structure

Keep it under ~150 lines. Aim for these sections in order:

```markdown
# AGENTS.md

## Project purpose
One paragraph. What is this system for and who uses it?

## Hard invariants
Non-negotiable rules, each with a concrete failure example.

## Architecture map
A tree with one line of ownership per directory.

## Setup commands
Exact commands. Assume a fresh clone.

## Verification
The single command that defines "done". Usually `scripts/verify.*`.

## Memory
Read `MEMORY.md` at session start. Update only for durable, non-obvious corrections.

## Working state
Write `WORKING.md` before compaction, long pauses, or handoff.

## Structural locks
Path → required checkpoint, for any directory that warrants a gate.
```

## Good root example (JS/TS monorepo)

```markdown
# AGENTS.md

## Project purpose
Invoice processing platform. A React admin dashboard (`apps/web`) talks to a
Node API (`apps/api`) that persists to Postgres. Background jobs run in
`apps/worker`.

## Hard invariants
- PII never leaves `packages/models`. Any log touching invoice or customer
  data must route through `packages/logging/redact.ts`.
  Failure example: `console.log(invoice)` in a handler is always wrong.
- Database migrations are append-only. Never edit a merged migration.
  Failure example: rewriting `db/migrations/0042_*.sql` to "fix" a typo.
- Public package APIs require a changelog entry under
  `packages/<name>/CHANGELOG.md` before merge.

## Architecture map
apps/
  web/     → React admin UI (Vite + TS)
  api/     → Node HTTP API (Fastify + TS)
  worker/  → Background jobs (BullMQ)
packages/
  models/  → Shared Zod schemas and DB types (the canon)
  logging/ → Redaction-aware logger
  config/  → Runtime config loader
deploy/    → Terraform + GitHub Actions release workflows
scripts/   → verify.sh and structural checks

## Setup commands
pnpm install
pnpm run db:up
pnpm run db:migrate

## Verification
scripts/verify.sh

## Memory
Read `MEMORY.md` at session start. Update only for durable corrections.

## Working state
Write `WORKING.md` before compaction or handoff.

## Structural locks
- `apps/api/**` → update `tasks/todo.md` with the plan before implementing.
- `packages/models/**` → update `docs/architecture/data-contracts.md`.
- `deploy/**` → run `scripts/check-deploy-policy.sh`.
```

## Bad root example — why it fails

```markdown
# AGENTS.md

This project uses React, TypeScript, and Node. Always write clean, readable
code. Use meaningful variable names. Prefer functional components over class
components. Use `const` over `let` when possible. Run tests before committing.

## Architecture
- apps/ has apps
- packages/ has packages
- deploy/ has deploy stuff

## Conventions
- Indent with 2 spaces
- Use Prettier
- Avoid `any` in TypeScript
```

Why it's bad: every sentence is something the model already knows from the lockfile, the `.prettierrc`, or baseline training data. It burns tokens on zero signal. It has no invariants, no verification command, no pointers to memory or working state.

## Nested `AGENTS.md`

Place one only at a meaningful architectural boundary. Good candidates:

- Each deployable app (`apps/web`, `apps/api`, `apps/worker`).
- Each publishable package (`packages/models`, `packages/logging`).
- Each infra tree (`deploy/`).
- Boundaries with real local rules (a legacy subsystem, a compliance-sensitive service).

If you can't name three concrete local rules, don't create the file. A nested file that restates the root is pure context rot.

### Good nested example

```markdown
# apps/web/AGENTS.md

- User-visible strings must flow through the i18n layer (`src/i18n/t.ts`).
  Hardcoded English strings will fail `scripts/check-strings.js`.
- Components use PascalCase; hooks use `useCamelCase`.
- Tests live beside the source in `__tests__/`.
- Before changing routing, update `docs/architecture/routes.md`.
- Verify: `pnpm run test -- apps/web && pnpm run build -- apps/web`.
```

### Bad nested example

```markdown
# apps/web/AGENTS.md

This is a React app. React components return JSX. Use good names.
Write clean code. Follow the style guide.
```

Every line is framework-obvious. Delete the file.

## Per-ecosystem adjustments

### Go

Use `cmd/` for entry points and `internal/` for private packages — the compiler already enforces import boundaries on `internal/`, so the path *is* the policy. Nested `AGENTS.md` in `internal/` is usually unnecessary because the import rule does the work. Put local rules in `cmd/<service>/AGENTS.md` when services have different deploy targets.

### Python

Prefer a `src/` layout with `pyproject.toml` at root. Ecosystem convention is strong enough that a nested `AGENTS.md` inside a package is rarely needed; use one `AGENTS.md` at root and one under `scripts/` or `notebooks/` if those have non-obvious rules. Lockfile (`uv.lock`, `poetry.lock`, or `requirements.lock`) communicates the stack.

### Rust

Cargo workspaces with `crates/` — the `Cargo.toml` workspace members list is itself a structural map. Nested `AGENTS.md` belongs at the crate level only when the crate has public API stability requirements or `unsafe` policy.

### Single-service repo

Don't invent a fake monorepo structure. Drop `apps/`/`packages/`. Keep `src/`, `tests/`, `scripts/`, `docs/`. A root `AGENTS.md` + `MEMORY.md` + `WORKING.md` is often the whole package.

### Mixed-stack monorepo

Add a top-of-tree architecture map that lists which ecosystem lives where. Then defer to per-subtree `AGENTS.md` for ecosystem-specific rules (e.g. `services/python-ml/AGENTS.md` for the Python conventions; `services/go-gateway/AGENTS.md` for Go).

## Multi-tool coexistence

If the team uses multiple agent tools, avoid duplicating rules across `AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, and `.github/copilot-instructions.md`. Pick **one canonical file** (usually `AGENTS.md`) and make the others tiny pointers:

```markdown
# CLAUDE.md
Read `AGENTS.md`. All rules live there.
```

Duplicating rules across files guarantees drift, and drift defeats the whole point of structural context.

## Length discipline

If a root `AGENTS.md` passes 200 lines, it's collecting lint rules that should be in a linter, style guidance that belongs in a style guide, or architectural essays that belong in `docs/architecture/`. Audit and move.

If a nested file passes 50 lines, it's probably doing the root's job or encoding a runbook that belongs in `docs/runbooks/`.

## The test

A good `AGENTS.md` passes this question for every line: *would a smart agent reading just this line plus the filesystem already know this?* If yes, delete the line.
