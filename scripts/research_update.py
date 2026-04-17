#!/usr/bin/env python3
"""Create a single-topic research update packet for the template repo."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import NamedTuple


SUPPORTED_TOPIC = "inherent-context"


class ResearchUpdateError(RuntimeError):
    """Raised when the requested research update cannot be created."""


class ResearchUpdateResult(NamedTuple):
    note_path: Path
    source_count: int


def load_text(path: Path) -> str:
    if not path.exists():
        raise ResearchUpdateError(f"Missing required file: {path}")
    return path.read_text(encoding="utf-8").strip()


def load_sources(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise ResearchUpdateError(f"Missing source manifest: {path}")

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ResearchUpdateError(f"Invalid JSON in source manifest: {path}: {exc}") from exc

    sources = payload.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ResearchUpdateError(f"Source manifest must contain a non-empty 'sources' array: {path}")

    required = {"title", "url", "type", "why"}
    for index, source in enumerate(sources, start=1):
        if not isinstance(source, dict):
            raise ResearchUpdateError(f"Source {index} must be an object")
        missing = sorted(required - set(source))
        if missing:
            raise ResearchUpdateError(f"Source {index} is missing required keys: {', '.join(missing)}")

    return sources


def render_source_table(sources: list[dict[str, str]]) -> str:
    rows = ["| Title | Type | URL | Why it matters |", "|---|---|---|---|"]
    for source in sources:
        rows.append(
            "| {title} | {type} | {url} | {why} |".format(
                title=source["title"],
                type=source["type"],
                url=source["url"],
                why=source["why"],
            )
        )
    return "\n".join(rows)


def render_note(
    *,
    topic: str,
    run_date: str,
    sources: list[dict[str, str]],
    notebook_prompt: str,
    codex_prompt: str,
) -> str:
    return f"""# Research Update: {topic}

Date: {run_date}
Status: ready for NotebookLM synthesis

This packet is the controlled input for maintaining the agent-ready template from research. Add the listed sources to NotebookLM, run the synthesis prompt, paste the source-grounded result below, then use the Codex template-delta prompt to decide whether the template should change.

## Source Manifest

{render_source_table(sources)}

## NotebookLM Prompt

```text
{notebook_prompt}
```

## NotebookLM Synthesis

Paste the NotebookLM answer here. Keep citations or source labels attached to each claim.

```text

```

## Codex Template Delta Prompt

```text
{codex_prompt}
```

## Template Delta Review Checklist

- Every proposed template change maps to at least one cited source.
- The change makes future agent work cheaper, safer, or easier to verify.
- The change belongs in structure or scripts before prose instructions.
- The change does not turn this repo into a stack-specific app template.
- Multi-topic generalization is out of scope for this first version.
"""


def create_research_note(*, root: Path, topic: str, run_date: str, force: bool) -> ResearchUpdateResult:
    if topic != SUPPORTED_TOPIC:
        raise ResearchUpdateError(
            f"Only '{SUPPORTED_TOPIC}' is supported in this first version; got '{topic}'."
        )

    source_path = root / "research" / "sources" / f"{topic}.sources.json"
    notebook_prompt_path = root / "research" / "prompts" / "synthesize-notes.md"
    codex_prompt_path = root / "research" / "prompts" / "propose-template-delta.md"
    notes_dir = root / "research" / "notes"
    note_path = notes_dir / f"{run_date}-{topic}.md"

    if note_path.exists() and not force:
        raise ResearchUpdateError(f"Research note already exists: {note_path}. Re-run with --force to overwrite.")

    sources = load_sources(source_path)
    notebook_prompt = load_text(notebook_prompt_path)
    codex_prompt = load_text(codex_prompt_path)

    notes_dir.mkdir(parents=True, exist_ok=True)
    note_path.write_text(
        render_note(
            topic=topic,
            run_date=run_date,
            sources=sources,
            notebook_prompt=notebook_prompt,
            codex_prompt=codex_prompt,
        ),
        encoding="utf-8",
    )

    return ResearchUpdateResult(note_path=note_path, source_count=len(sources))


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a research update packet for the template repo.")
    parser.add_argument("topic", help="Research topic. First version supports only 'inherent-context'.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Run date in YYYY-MM-DD format.")
    parser.add_argument("--force", action="store_true", help="Overwrite an existing note for the same date.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help=argparse.SUPPRESS)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        result = create_research_note(root=args.root, topic=args.topic, run_date=args.date, force=args.force)
    except ResearchUpdateError as exc:
        print(f"research-update: {exc}", file=sys.stderr)
        return 1

    print(f"Created {result.note_path}")
    print(f"Sources: {result.source_count}")
    print("Next: add sources to NotebookLM, run the prompt, paste synthesis into the note, then open a PR.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
