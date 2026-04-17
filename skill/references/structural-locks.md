# Structural Locks

Structural locks are file-system rules that force a checkpoint before risky actions. They pair a **prose description** in the nearest `AGENTS.md` with an **enforcement script** that CI or a pre-commit hook runs. Prose alone is advisory; only the script is policy.

## When to add a lock

Add a lock when **all** of these hold:

1. A specific subtree has a required workflow that isn't obvious from the path.
2. Skipping the workflow causes real damage (outage, data loss, compliance issue).
3. The workflow can be reduced to a checkable artifact (a file, a section, a changelog entry).

If any condition fails, write a runbook or a linter rule instead.

## Canonical lock shapes

### Plan-before-edit

Edits under `services/api/**` require an entry in `tasks/todo.md` with the plan.

Prose (in `services/api/AGENTS.md`):

```markdown
## Structural lock
Before editing any file under `services/api/`, append an entry to
`tasks/todo.md` with: (a) the goal, (b) affected endpoints, (c) rollout plan.
The `scripts/check-todo-updated.sh` runs in CI and blocks merges that edit
`services/api/**` without a corresponding `tasks/todo.md` diff.
```

Enforcement sketch (`scripts/check-todo-updated.sh`):

```bash
#!/usr/bin/env bash
# Fails if services/api/** changed without tasks/todo.md also changing.
set -euo pipefail
base="${1:-origin/main}"
api_changed=$(git diff --name-only "$base" -- 'services/api/**' | wc -l)
todo_changed=$(git diff --name-only "$base" -- 'tasks/todo.md' | wc -l)
if [ "$api_changed" -gt 0 ] && [ "$todo_changed" -eq 0 ]; then
  echo "services/api/** changed without tasks/todo.md update — see AGENTS.md lock." >&2
  exit 1
fi
```

### Read-runbook-before-deploy

Edits under `deploy/**` require reading `docs/runbooks/release.md` and running `scripts/check-deploy-policy.*`.

You can't check "was the runbook read", but you can check the policy script passes:

```bash
#!/usr/bin/env bash
# Fail if deploy/** changed but policy checks don't pass.
set -euo pipefail
if git diff --quiet "${1:-origin/main}" -- 'deploy/**'; then
  exit 0
fi
# Policy script runs terraform validate, checks approvals, etc.
scripts/check-deploy-policy.sh
```

### Schema-changelog

Changes to `packages/models/**` public types require an appended entry in `docs/architecture/data-contracts.md`.

```bash
#!/usr/bin/env bash
set -euo pipefail
base="${1:-origin/main}"
models_changed=$(git diff --name-only "$base" -- 'packages/models/**' | wc -l)
contracts_changed=$(git diff --name-only "$base" -- 'docs/architecture/data-contracts.md' | wc -l)
if [ "$models_changed" -gt 0 ] && [ "$contracts_changed" -eq 0 ]; then
  echo "packages/models/** changed without data-contracts.md entry." >&2
  exit 1
fi
```

### Big-refactor-manifest

Any single change that moves > N files requires a `tasks/decisions/YYYY-MM-DD-refactor.md`.

```bash
#!/usr/bin/env bash
set -euo pipefail
base="${1:-origin/main}"
threshold="${2:-20}"
moved=$(git diff --name-status "$base" | grep -cE '^R' || true)
if [ "$moved" -gt "$threshold" ]; then
  latest_decision=$(git diff --name-only "$base" -- 'tasks/decisions/*.md' | tail -n 1)
  if [ -z "$latest_decision" ]; then
    echo "$moved files renamed but no tasks/decisions/*.md added." >&2
    exit 1
  fi
fi
```

See `references/virtual-tree-refactors.md` for the manifest format these checks point at.

## Wiring enforcement

Three hook points, pick the one that matches your tolerance for friction:

- **Pre-commit** (via `lefthook`, `pre-commit`, `husky`): fastest feedback, easy to bypass with `--no-verify`. Good for nudges.
- **CI required check**: slower feedback, cannot be bypassed without admin override. Good for real policy.
- **Server-side hook** (`pre-receive` on your forge): hardest to bypass, hardest to debug. Reserve for compliance.

For agent-friendly repos, CI required checks are usually the right balance. Agents get clear pass/fail signals from the CI output, and the rule is tracked in the repo rather than in a forge setting.

## Making locks discoverable

Every lock must appear in two places:

1. The nearest `AGENTS.md`, under a `## Structural locks` heading, describing the rule and the script that enforces it.
2. A top-level `scripts/locks/README.md` that lists every lock, its enforcement script, and which CI workflow invokes it.

Agents find locks by reading the nearest `AGENTS.md`. Humans find them by reading `scripts/locks/README.md`. Both should exist.

## Failure modes to avoid

- **Locks that lie.** The prose says one thing, the script checks another. When the script is the truth, keep the prose in sync or delete it.
- **Locks with no enforcement.** Prose-only rules are violated silently. If the rule matters, write the script.
- **Over-locking.** A repo with 20 structural locks is a bureaucracy, and agents will route around it. Reserve locks for rules that actually prevent damage.
- **Locks that catch style issues.** If a linter can catch it, a linter should catch it. Locks are for architectural checkpoints.
- **Locks that require subjective judgment from the script.** The script must be able to answer yes/no from the diff. "Was the plan thoughtful?" is not a lock; "Did `tasks/todo.md` change?" is.

## Lock retirement

Retire a lock when the rule it encodes has become obvious (path convention, linter, type system). A lock that everyone now satisfies without thinking is a lock you can delete — and you should, because every remaining lock carries attention weight.
