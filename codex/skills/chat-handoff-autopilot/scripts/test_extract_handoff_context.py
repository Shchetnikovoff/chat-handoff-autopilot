import json
import tempfile
import unittest
from pathlib import Path

import extract_handoff_context as handoff


SESSION_ID = "019e8931-12d1-7e51-8433-c80c2d0bc724"


def write_jsonl(path: Path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(record) for record in records) + "\n", encoding="utf-8")


class ExtractHandoffContextTest(unittest.TestCase):
    def test_parse_deep_link(self):
        self.assertEqual(
            handoff.parse_thread_id(f"codex://threads/{SESSION_ID}"),
            SESSION_ID,
        )

    def test_refuses_broad_scan_without_identifier(self):
        with self.assertRaises(handoff.UsageError):
            handoff.resolve_requested_session(None, None, None, Path("/tmp"))

    def test_finds_matching_session_and_renders_bounded_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            session_file = root / "sessions/2026/06/02/rollout-test.jsonl"
            write_jsonl(
                session_file,
                [
                    {
                        "type": "session_meta",
                        "payload": {
                            "id": SESSION_ID,
                            "cwd": "/workspace/app",
                            "timestamp": "2026-06-02T10:00:00Z",
                        },
                    },
                    {"type": "user_message", "payload": {"text": "сделай проект"}},
                    {
                        "type": "assistant_message",
                        "payload": {"text": "План: собрать требования и проверить MVP."},
                    },
                    {
                        "type": "tool_result",
                        "payload": {"text": "Modified /workspace/app/app.py and ran pytest"},
                    },
                    {
                        "type": "assistant_message",
                        "payload": {"text": "SECRET_KEY=abc123 should never appear"},
                    },
                ],
            )

            result = handoff.extract_handoff(
                codex_home=root,
                session_id=SESSION_ID,
                max_messages=3,
            )
            rendered = handoff.render_markdown(result)

            self.assertIn("019e8931", rendered)
            self.assertIn("/workspace/app", rendered)
            self.assertIn("сделай проект", rendered)
            self.assertIn("pytest", rendered)
            self.assertIn("[REDACTED]", rendered)
            self.assertNotIn("abc123", rendered)
            self.assertIn("Next Restore Steps", rendered)
            self.assertIn("Context Budget Notes", rendered)

    def test_search_title_uses_index_without_raw_global_scan(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_jsonl(
                root / "session_index.jsonl",
                [
                    {
                        "id": SESSION_ID,
                        "thread_name": "Большой проект",
                        "updated_at": "2026-06-02T10:00:00Z",
                    }
                ],
            )
            write_jsonl(
                root / "sessions/2026/06/02/rollout-test.jsonl",
                [{"type": "session_meta", "payload": {"id": SESSION_ID, "cwd": "/workspace/app"}}],
            )

            resolved = handoff.resolve_requested_session(None, None, "большой", root)
            self.assertEqual(resolved, SESSION_ID)

    def test_missing_transcript_warns_and_points_to_handoff_and_project_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "codex-home"
            workspace = Path(tmp) / "workspace"
            root.mkdir()
            (workspace / ".planning").mkdir(parents=True)
            (workspace / ".planning/STATE.md").write_text("Next checkpoint: run tests\n", encoding="utf-8")
            (workspace / ".beads").mkdir()
            (workspace / ".beads/tasks.jsonl").write_text('{"id":"handoff-1"}\n', encoding="utf-8")
            (workspace / "HANDOFF.md").write_text("# Chat Handoff\n", encoding="utf-8")

            result = handoff.extract_handoff(
                codex_home=root,
                session_id=SESSION_ID,
                workspace=workspace,
            )
            rendered = handoff.render_markdown(result)

            self.assertIn("No matching session JSONL found", rendered)
            self.assertIn("HANDOFF.md exists", rendered)
            self.assertIn(".planning/STATE.md exists", rendered)
            self.assertIn(".beads exists", rendered)
            self.assertIn(".beads/tasks.jsonl exists", rendered)
            self.assertIn("Next Restore Steps", rendered)
            self.assertIn("Context Budget Notes", rendered)


if __name__ == "__main__":
    unittest.main()
