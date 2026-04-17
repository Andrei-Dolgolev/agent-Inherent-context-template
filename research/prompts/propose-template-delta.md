Read the research note and propose a concrete template delta.

Output:

1. Proposed file changes, grouped by path.
2. Rationale for each change, tied to a cited source from the note.
3. Whether the change belongs in structure, script, instruction, memory, or verification.
4. Risks or reasons not to apply the change.
5. A minimal verification plan.

Rules:

- Prefer filesystem structure and scripts over more prose.
- Keep root `AGENTS.md` under about 150 lines.
- Do not add framework-specific dependencies.
- Do not generalize to multiple topics yet.
- If evidence is weak or uncited, recommend no template change.
