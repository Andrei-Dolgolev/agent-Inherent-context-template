# Repo Audit Checklist

Use this when a user asks you to review an existing repo for agent-readiness. Walk the repo once with this list in hand, collect findings, then produce a ranked list of gaps tagged *structure / instruction / policy / memory / verification*.

## 1. Inherent context already communicated (free wins to preserve)

Before suggesting anything, write down what the repo *already* communicates without prose.

- **Lockfile present and unambiguous?** (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `go.mod`, `Cargo.lock`, `uv.lock`, `poetry.lock`, `Gemfile.lock`.) If two lockfiles conflict, that's a gap.
- **Ecosystem-standard layout?** `apps/`+`packages/` for JS/TS monorepos, `cmd/`+`internal/`+`pkg/` for Go, `src/` layout for Python, `crates/` for Rust.
- **Colocated tests** near source, or detached `tests/` tree with a clear pattern?
- **Local orchestration** (`docker-compose.yml`, `devcontainer.json`, `Makefile`) visible at root?
- **Public README** that says what the project is?
- **Single verification entry point** (`scripts/verify.*`, `make test`, `bin/ci`)?

If most of these exist, the repo is in better shape than it feels. The remaining gaps are usually about instructions and memory, not structure.

## 2. Instruction files

- **Root `AGENTS.md` (or `CLAUDE.md`) under ~150 lines?** Over that is almost always bloat.
- **Does the root file repeat framework basics?** Flag for deletion.
- **Nested `AGENTS.md` only at real architectural boundaries?** If every `src/` has one, that's rot.
- **Do nested files contain 3+ concrete local rules?** If not, delete them.
- **Multiple agent-tool files** (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, `.github/copilot-instructions.md`) — are they pointers to one canonical file, or duplicated content?

## 3. Memory

- **`MEMORY.md` at root?** If yes, are entries dated, durable, and non-obvious? Delete stale entries.
- **`WORKING.md` at root?** If it's there but untouched for months, either the team isn't using it (remove the pointer) or it needs a reminder in `AGENTS.md`.
- **External memory (Mem0/Zep/Graphiti)?** If used, is it pointed to from `AGENTS.md` with an invocation script?
- **Hidden persistence** (sqlite files, pickle dumps, scratch dirs) that encode state without being in git? That's a correctness bug, not just a rot issue.

## 4. Structural locks

- **Any load-bearing rules that exist only as prose?** List them. Each is a candidate for a script.
- **Are existing locks discoverable?** Check for `scripts/locks/` or equivalent. Locks without discovery paths silently die.
- **Are locks enforced in CI**, or only advisory? Advisory locks are almost always violated.
- **Over-locking?** A repo with >10 locks is usually a process problem pretending to be a tooling problem.
- **Lock rot?** Run each enforcement script; any that don't actually fire on real violations are dead code.

## 5. Verification

- **Single entry point?** `scripts/verify.sh` or equivalent. If agents guess the test command, they get it wrong half the time.
- **Does `AGENTS.md` reference the entry point by name?**
- **Verification exit codes reliable?** If `scripts/verify.sh` exits 0 with failing tests, fix that first.
- **Local verification same as CI verification?** Divergence is a memory tax.
- **Runtime below ~5 minutes locally?** If not, provide a `verify:quick` alongside full.

## 6. Tasks and decisions

- **`tasks/todo.md` exists and is used?** If empty and untouched, either remove or the team isn't using checkpoint locks.
- **`tasks/decisions/` has dated decision records?** ADRs are inherent context of the highest order — they explain *why* the tree looks the way it does.
- **Refactor maps present for recent large changes?** If a 300-file move has no map, the repo's structure can't be trusted.

## 7. Subagent role files

- **Are specialist roles in `.github/agents/` / `.claude/agents/` / similar?**
- **Do role files restrict tools and path scope?** A role with full tool access and no path scope is no role.
- **Does the main agent know when to invoke each role?** The root `AGENTS.md` should point at role files in a short section.

## 8. Regression capsules (rulebook protection)

This is the least common item in practice — most repos don't have it — but worth flagging in mature codebases.

- **Do rule changes (`AGENTS.md` edits) get tested against past tasks?**
- **Are there time capsules** stored as JSON with prompt + repo state + environment + expected outcome?
- **Is there a script to replay capsules at low temperature** and diff functional outcomes?

Capsule shape:

```json
{
  "id": "2026-04-17-notebooklm-reauth",
  "prompt": "Reauth NotebookLM MCP",
  "repo_state": { "commit": "abc123", "lockfiles": ["package-lock.json"] },
  "environment": {
    "os": "windows+wsl",
    "required_commands": ["wsl.exe bash -lc ..."]
  },
  "expected_outcome": {
    "functional": "notebook_list succeeds",
    "must_not_happen": ["direct powershell invocation of the mcp binary"]
  }
}
```

Capsules live in `tasks/capsules/YYYY-MM-DD-<id>.json`.

## 9. The "what becomes cheaper?" test

For every recommendation you produce, name the concrete benefit to a future agent:

- "Adding `scripts/verify.sh` → agents stop guessing which test subset to run."
- "Splitting root `AGENTS.md` into root + `apps/web/AGENTS.md` → root drops from 280 to 95 lines; agents loading for an API change no longer read 180 lines of frontend rules."
- "Replacing prose lock with `scripts/check-migrations.sh` → rule is now enforced, not advised."

If you can't name a benefit, drop the recommendation. Agent-ready repos are built from small, justifiable changes, not from checklists applied wholesale.

## Output template

When you finish the audit, produce a report like this:

```markdown
# Agent-readiness audit — <repo name>

## Already good (preserve)
- Lockfile + monorepo layout correctly signals stack.
- Colocated tests under `__tests__/`.
- `scripts/test-all.sh` exists as a verification entry point.

## Gaps, ranked by leverage

### 1. Root AGENTS.md bloat — *instruction*
Current: 320 lines, half are framework basics.
Proposal: cut to ~110 lines. Move style rules to `.prettierrc`-adjacent
config, move runbook material to `docs/runbooks/`.
Benefit: agents working in any subtree stop reading irrelevant style prose.

### 2. No MEMORY.md — *memory*
Proposal: add `MEMORY.md` + `WORKING.md` at root, reference from AGENTS.md.
Seed with 2 recent corrections I found in issues (#441, #502).
Benefit: two known sharp edges become durable.

### 3. Deploy policy is prose-only — *policy*
Current: `deploy/AGENTS.md` says "run checks before apply" but nothing enforces it.
Proposal: `scripts/check-deploy-policy.sh`, wire to CI on `deploy/**`.
Benefit: the rule becomes enforced, not advised.

...etc.

## Out of scope for now
- Regression capsules (recommend revisiting once team is on v2 of AGENTS.md).
- External warm/deep memory (overkill at current repo size).
```

The goal of the audit is not a perfect repo. The goal is a repo where the next 20 agent-driven changes cost less context than the last 20.
