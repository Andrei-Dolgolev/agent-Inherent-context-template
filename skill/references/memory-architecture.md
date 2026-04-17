# Memory Architecture

Static instruction files can't hold history without rotting. Split memory by temperature.

## Three tiers

### Tier 1 — Hot memory (read every session)

Files live in the repo root, tracked in git:

- `MEMORY.md` — dated durable corrections.
- `WORKING.md` — current task state, refreshed constantly.
- Optional `memory/YYYY-MM-DD.md` — daily session logs for high-volume repos.

Hot memory is cheap to read (it's small) and authoritative (it's in git). Everything in `MEMORY.md` should pass the test: *would a competent agent tomorrow make this mistake without this entry?*

### Tier 2 — Warm memory (searched, not always loaded)

Cross-session search across prior transcripts, logs, notes, and decisions. Tools: Mem0, Zep, Supermemory, native vector indexes.

Use warm memory for questions like:

- "Have we solved this before?"
- "What did the user prefer last time?"
- "Where is the prior design note for X?"

Warm memory usually lives outside the repo but should be *pointed to* from `AGENTS.md` so the agent knows it exists (e.g. "prior-work search: run `scripts/search-prior.sh <query>`").

### Tier 3 — Deep memory (entity/relationship graph)

A knowledge graph over durable entities and relationships. Tools: Graphiti, A-Mem.

Use deep memory for:

- project → repo → architecture rule
- user → preference → workflow
- system → dependency → known trap
- source → claim → confidence

Deep memory supports temporal decay (stale facts fade) and activation boosts (facts reused recently rank higher). Most small and mid-size repos do not need this tier.

## MEMORY.md — shape and examples

```markdown
# MEMORY

Durable, non-obvious corrections. Date every entry. Remove entries that become
obsolete; don't leave rotting advice.

## 2026-04-17

- Correction: Agent tried to run `notebooklm-mcp-auth` from Windows PowerShell.
  Correct invocation: `wsl.exe bash -lc "/home/andrey/.local/bin/notebooklm-mcp-auth"`.
  Why: the MCP server reads `/home/andrey/.notebooklm-mcp/auth.json` from WSL,
  and the Windows-side binary cannot see that path.

## 2026-04-10

- Correction: Migration `0042_users_add_region` appears reversible in staging
  but locks the table in prod because the backfill runs inline. Always use the
  split pattern in `docs/runbooks/backfills.md` for tables > 1M rows.
```

### Good memory entries

Each one unlocks a non-obvious action:

- "NotebookLM MCP auth must run through WSL because the MCP server reads `auth.json` from WSL paths."
- "The `bundle-analyzer` command is aliased via `package.json#scripts.analyze`, not a global binary."
- "Integration tests that hit `billing_stripe_test` leak rows; always wrap in `beginTransaction` + rollback."

### Bad memory entries

Delete these on sight:

- "React components should use props." (Framework knowledge — the model already has it.)
- "Use meaningful variable names." (Not actionable.)
- "We like TypeScript." (Declares taste, not correction.)

## WORKING.md — shape

```markdown
# WORKING

Current task:
  <one-line goal>

Files touched:
  - path/to/file.ts
  - path/to/other.ts

Commands run:
  - pnpm run test apps/api
  - scripts/verify.sh  (exit 1, see tail below)

Open decisions:
  - Should we keep the legacy `/v1/invoice` route or deprecate?

Next step:
  <the single next action>

Verification tail:
  <paste last 30 lines of failing output, if any>
```

Write `WORKING.md` before context compaction, long pauses, or handoff. Overwrite freely — it's a scratch pad, not a log. The `MEMORY.md` heartbeat below is how important state escapes `WORKING.md` into durable memory.

## Heartbeat cycle

Every so often — end of session, before compaction, on long pauses — run a **heartbeat**:

1. Read recent `WORKING.md`, recent commits, and the session transcript.
2. Extract only durable, non-obvious facts. Skip framework reminders.
3. Append dated entries to `MEMORY.md`.
4. Archive the old `WORKING.md` into `memory/YYYY-MM-DD.md` if you keep daily logs, or just clear it.
5. Do not add speculative rules — only facts that would have prevented the past mistake.

A heartbeat that adds nothing is a healthy heartbeat. The pressure to "have learned something" leads to low-signal entries.

## Integrating with external memory tools

If the team uses Mem0 / Zep / Supermemory / similar, point at them from `AGENTS.md` instead of re-ingesting into `MEMORY.md`:

```markdown
## Memory
- Hot: read `MEMORY.md` at session start.
- Warm: run `scripts/mem-search.sh <query>` to search prior sessions
  (Zep; credentials in 1Password under "Zep / dev").
- Deep: run `scripts/graph-query.sh <entity>` for relationships
  (Graphiti; see `docs/runbooks/graph.md`).
```

Warm and deep tools are invoked, not read — treat them as tools, not context. Only `MEMORY.md` + `WORKING.md` are inherent context.

## When memory becomes a liability

Delete `MEMORY.md` entries when they're no longer true. Stale corrections are worse than no corrections because they confidently mislead. A quarterly audit is reasonable for mid-size repos.

A simple test: open `MEMORY.md`, read each entry, ask "is this still true?" If no, delete. If unsure, add an ISO date of last confirmation.
