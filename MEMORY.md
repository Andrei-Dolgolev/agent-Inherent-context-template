# MEMORY

Durable, non-obvious corrections. Every entry should be something a competent agent would get wrong tomorrow without reading this file. Date every entry. Delete entries that become obsolete — stale corrections mislead with confidence.

> Do NOT put in this file: framework basics (the model already knows them), style preferences (use a linter), taste calls ("we like TypeScript"), or speculation. Only facts born from real mistakes.

---

## YYYY-MM-DD

- **Correction**: <what the agent got wrong, concretely>
- **Correct**: <what it should do instead, with the exact command or path>
- **Why**: <the underlying reason — the thing the agent couldn't have known from the filesystem alone>

<!--
Example:

## 2026-04-17

- Correction: Agent tried to run `notebooklm-mcp-auth` directly from Windows PowerShell.
- Correct: `wsl.exe bash -lc "/home/andrey/.local/bin/notebooklm-mcp-auth"`.
- Why: The MCP server reads `/home/andrey/.notebooklm-mcp/auth.json` from WSL paths.
  The Windows-side binary cannot see that path.

## 2026-04-10

- Correction: Migration `0042_users_add_region` locked the users table in prod
  despite passing in staging.
- Correct: Use the split-backfill pattern documented in `docs/runbooks/backfills.md`
  for any table > 1M rows.
- Why: Staging table has 50k rows; the inline backfill completes in ms and hides
  the lock contention that appears at prod scale.
-->
