# TODO

Active procedural checkpoints. Structural locks in `AGENTS.md` may require an entry here before touching certain subtrees. Append new entries at the top; archive completed ones to `tasks/decisions/YYYY-MM-DD-<topic>.md` when they close.

---

## YYYY-MM-DD — <short goal>

- **Scope**: <which subtrees / packages / services are touched>
- **Plan**:
  1. <step>
  2. <step>
  3. <step>
- **Rollout**: <feature flag, migration timing, etc.>
- **Verification**: `scripts/verify.sh` + <anything extra>
- **Rollback**: <how to undo>
- **Status**: in progress | blocked (<reason>) | done (archived to `tasks/decisions/...`)

<!--
Example:

## 2026-04-17 — Add region column to users

- Scope: services/api/users, packages/models/src/user.ts, db/migrations.
- Plan:
  1. Append migration 0078_users_add_region.sql (nullable).
  2. Backfill via `scripts/backfill-region.ts` in batches of 5k.
  3. Make column NOT NULL in 0079 after backfill completes.
- Rollout: dark-ship behind FF `users.region`; enable after backfill.
- Verification: scripts/verify.sh + scripts/check-migrations.sh.
- Rollback: drop column in 0080 (acceptable because nullable at this stage).
- Status: in progress
-->
