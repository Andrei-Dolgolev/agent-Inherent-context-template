#!/usr/bin/env bash
# scripts/verify.sh — single-entry verification for this repo.
#
# Reference this script by name in AGENTS.md under "Verification".
# Agents should run this and report the exit code; they should not guess at
# a subset of tests or pick commands from README.
#
# If any step is slow, provide a `scripts/verify-quick.sh` alongside this one
# and document both in AGENTS.md.

set -euo pipefail

say() { printf '\n==> %s\n' "$*"; }

# 1. Dependency check — prove the lockfile is honored.
say "install check"
# <replace with your package manager, e.g.:>
# pnpm install --frozen-lockfile
# uv sync --frozen
# go mod download
# cargo fetch --locked

# 2. Format / lint.
say "lint"
# pnpm run lint
# ruff check .
# golangci-lint run
# cargo clippy --all-targets -- -D warnings

# 3. Types.
say "typecheck"
# pnpm run typecheck
# mypy .
# go vet ./...
# cargo check --all-targets

# 4. Tests.
say "test"
python3 -m unittest tests/test_research_update.py
# pnpm run test
# pytest -q
# go test ./...
# cargo test --all

# 5. Build.
say "build"
# pnpm run build
# uv build
# go build ./...
# cargo build --release

# 6. Structural checks (any repo-specific locks live here).
say "structural checks"
# scripts/check-todo-updated.sh
# scripts/check-contracts-updated.sh

say "OK"
