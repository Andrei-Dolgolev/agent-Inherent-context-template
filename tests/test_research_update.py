import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "research_update.py"


def load_module():
    spec = importlib.util.spec_from_file_location("research_update", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class ResearchUpdateTests(unittest.TestCase):
    def setUp(self):
        self.module = load_module()
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "research" / "sources").mkdir(parents=True)
        (self.root / "research" / "prompts").mkdir(parents=True)
        (self.root / "research" / "sources" / "inherent-context.sources.json").write_text(
            json.dumps(
                {
                    "sources": [
                        {
                            "title": "SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering",
                            "url": "https://arxiv.org/abs/2405.15793",
                            "type": "paper",
                            "why": "Shows that software-engineering agents need purpose-built interfaces.",
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        (self.root / "research" / "prompts" / "synthesize-notes.md").write_text(
            "Summarize sources for agent-ready repo templates.",
            encoding="utf-8",
        )
        (self.root / "research" / "prompts" / "propose-template-delta.md").write_text(
            "Convert research into concrete template deltas.",
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_create_research_note_for_inherent_context(self):
        result = self.module.create_research_note(
            root=self.root,
            topic="inherent-context",
            run_date="2026-04-17",
            force=False,
        )

        self.assertEqual(
            result.note_path,
            self.root / "research" / "notes" / "2026-04-17-inherent-context.md",
        )
        body = result.note_path.read_text(encoding="utf-8")
        self.assertIn("# Research Update: inherent-context", body)
        self.assertIn("SWE-agent: Agent-Computer Interfaces", body)
        self.assertIn("NotebookLM Prompt", body)
        self.assertIn("Codex Template Delta Prompt", body)
        self.assertIn("Status: ready for NotebookLM synthesis", body)

    def test_rejects_topics_other_than_inherent_context(self):
        with self.assertRaisesRegex(self.module.ResearchUpdateError, "Only 'inherent-context'"):
            self.module.create_research_note(
                root=self.root,
                topic="python-agent-repo",
                run_date="2026-04-17",
                force=False,
            )

    def test_refuses_to_overwrite_existing_note_without_force(self):
        self.module.create_research_note(
            root=self.root,
            topic="inherent-context",
            run_date="2026-04-17",
            force=False,
        )

        with self.assertRaisesRegex(self.module.ResearchUpdateError, "already exists"):
            self.module.create_research_note(
                root=self.root,
                topic="inherent-context",
                run_date="2026-04-17",
                force=False,
            )

    def test_force_allows_rewriting_note(self):
        first = self.module.create_research_note(
            root=self.root,
            topic="inherent-context",
            run_date="2026-04-17",
            force=False,
        )
        first.note_path.write_text("stale", encoding="utf-8")

        second = self.module.create_research_note(
            root=self.root,
            topic="inherent-context",
            run_date="2026-04-17",
            force=True,
        )

        self.assertIn("Status: ready for NotebookLM synthesis", second.note_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
