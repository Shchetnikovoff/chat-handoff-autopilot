#!/usr/bin/env python3
"""Read-only Codex chat handoff context extractor."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


THREAD_ID_RE = re.compile(r"codex://threads/([0-9a-fA-F-]{36})")
UUID_RE = re.compile(r"^[0-9a-fA-F-]{36}$")
SECRET_RE = re.compile(
    r"(?i)(api[_-]?key|secret(?:[_-]?key)?|token|password|passwd|authorization|bearer)\s*[:=]\s*([^\s,;]+)"
)


class UsageError(Exception):
    """Raised when the caller asks for an unsafe or underspecified extraction."""


@dataclass
class HandoffResult:
    session_id: str
    session_file: str | None = None
    cwd: str | None = None
    created_at: str | None = None
    title: str | None = None
    updated_at: str | None = None
    user_prompts: list[str] = field(default_factory=list)
    assistant_summaries: list[str] = field(default_factory=list)
    compact_summaries: list[str] = field(default_factory=list)
    tool_evidence: list[str] = field(default_factory=list)
    workspace_signals: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def parse_thread_id(value: str | None) -> str | None:
    if not value:
        return None
    match = THREAD_ID_RE.search(value.strip())
    if match:
        return match.group(1)
    stripped = value.strip()
    return stripped if UUID_RE.match(stripped) else None


def redact(text: str) -> str:
    text = SECRET_RE.sub(lambda m: f"{m.group(1)}=[REDACTED]", text)
    return text.replace("\x00", "")


def clip(text: str, limit: int = 280) -> str:
    text = " ".join(redact(text).split())
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def iter_jsonl(path: Path):
    try:
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue
    except FileNotFoundError:
        return


def resolve_requested_session(
    session_id: str | None,
    deep_link: str | None,
    search_title: str | None,
    codex_home: Path,
) -> str:
    explicit = session_id or parse_thread_id(deep_link)
    if explicit:
        if not UUID_RE.match(explicit):
            raise UsageError(f"Invalid session id: {explicit}")
        return explicit
    if not search_title:
        raise UsageError("Pass --session-id, --deep-link, or --search-title. Broad transcript scans are disabled.")

    needle = search_title.casefold()
    matches: list[dict[str, Any]] = []
    for record in iter_jsonl(codex_home / "session_index.jsonl"):
        title = str(record.get("thread_name") or "")
        if needle in title.casefold() and record.get("id"):
            matches.append(record)
    if not matches:
        raise UsageError(f"No session title matched: {search_title}")
    matches.sort(key=lambda r: str(r.get("updated_at") or ""), reverse=True)
    return str(matches[0]["id"])


def find_session_file(codex_home: Path, session_id: str) -> Path | None:
    sessions_dir = codex_home / "sessions"
    if not sessions_dir.exists():
        return None
    candidates = list(sessions_dir.rglob(f"*{session_id}*.jsonl"))
    if candidates:
        return sorted(candidates, key=lambda p: p.stat().st_mtime, reverse=True)[0]
    for path in sessions_dir.rglob("*.jsonl"):
        for record in iter_jsonl(path):
            payload = record.get("payload") if isinstance(record, dict) else None
            if isinstance(payload, dict) and payload.get("id") == session_id:
                return path
    return None


def index_metadata(codex_home: Path, session_id: str) -> tuple[str | None, str | None]:
    title = None
    updated_at = None
    for record in iter_jsonl(codex_home / "session_index.jsonl"):
        if record.get("id") == session_id:
            title = record.get("thread_name") or title
            updated_at = record.get("updated_at") or updated_at
    return title, updated_at


def collect_text_values(value: Any) -> list[str]:
    found: list[str] = []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        for item in value:
            found.extend(collect_text_values(item))
    elif isinstance(value, dict):
        for key, item in value.items():
            if key in {"text", "content", "summary", "message", "output"}:
                found.extend(collect_text_values(item))
            elif isinstance(item, (dict, list)):
                found.extend(collect_text_values(item))
    return found


def classify_record(record: dict[str, Any]) -> tuple[str, str | None]:
    record_type = str(record.get("type") or "").lower()
    payload = record.get("payload")
    text = " ".join(collect_text_values(payload))
    text = clip(text)
    if not text:
        return "unknown", None

    if "compact" in record_type or "summary" in record_type:
        return "compact", text
    if "tool" in record_type or "command" in record_type or "result" in record_type:
        return "tool", text
    if "user" in record_type or '"role": "user"' in json.dumps(payload, ensure_ascii=False).lower():
        return "user", text
    if "assistant" in record_type or "response" in record_type or "message" in record_type:
        return "assistant", text
    return "unknown", text


def workspace_signals(workspace: Path | None) -> list[str]:
    if not workspace:
        return []
    signals: list[str] = []
    if not workspace.exists():
        return [f"Workspace not found: {workspace}"]
    for rel in [
        ".planning/PROJECT.md",
        ".planning/REQUIREMENTS.md",
        ".planning/ROADMAP.md",
        ".planning/STATE.md",
        ".planning/PLAN.md",
        "PROJECT.md",
        "REQUIREMENTS.md",
        "ROADMAP.md",
        "STATE.md",
        "PLAN.md",
        "HANDOFF.md",
    ]:
        path = workspace / rel
        if path.exists() and path.is_file():
            signals.append(f"{rel} exists")
    for rel in [".beads", ".beads/db.jsonl", ".beads/tasks.jsonl"]:
        path = workspace / rel
        if path.exists():
            signals.append(f"{rel} exists")
    return signals


def extract_handoff(
    codex_home: Path,
    session_id: str,
    max_messages: int = 12,
    workspace: Path | None = None,
) -> HandoffResult:
    result = HandoffResult(session_id=session_id)
    result.title, result.updated_at = index_metadata(codex_home, session_id)
    session_file = find_session_file(codex_home, session_id)
    if not session_file:
        result.warnings.append("No matching session JSONL found. Use HANDOFF.md or project state as source of truth.")
        result.workspace_signals = workspace_signals(workspace)
        return result

    result.session_file = str(session_file)
    for record in iter_jsonl(session_file):
        if record.get("type") == "session_meta" and isinstance(record.get("payload"), dict):
            payload = record["payload"]
            result.cwd = payload.get("cwd") or result.cwd
            result.created_at = payload.get("timestamp") or record.get("timestamp") or result.created_at
            continue

        kind, text = classify_record(record)
        if not text:
            continue
        if kind == "user":
            result.user_prompts.append(text)
        elif kind == "assistant":
            result.assistant_summaries.append(text)
        elif kind == "compact":
            result.compact_summaries.append(text)
        elif kind == "tool":
            result.tool_evidence.append(text)

    for attr in ["user_prompts", "assistant_summaries", "compact_summaries", "tool_evidence"]:
        values = getattr(result, attr)
        setattr(result, attr, values[-max_messages:])
    result.workspace_signals = workspace_signals(workspace)
    return result


def render_list(title: str, items: list[str]) -> list[str]:
    lines = [f"## {title}"]
    if not items:
        lines.append("- Not found in bounded extraction.")
    else:
        lines.extend(f"- {item}" for item in items)
    return lines


def render_markdown(result: HandoffResult, token_saving: bool = True) -> str:
    lines = [
        "# Codex Chat Handoff Context",
        "",
        f"- Session id: `{result.session_id}`",
        f"- Thread title: {result.title or 'unknown'}",
        f"- Updated at: {result.updated_at or 'unknown'}",
        f"- Created at: {result.created_at or 'unknown'}",
        f"- CWD: `{result.cwd or 'unknown'}`",
        f"- Session file: `{result.session_file or 'not found'}`",
        "",
    ]
    if result.warnings:
        lines.extend(render_list("Warnings", result.warnings))
        lines.append("")
    for title, items in [
        ("Recent User Prompts", result.user_prompts),
        ("Assistant Summaries", result.assistant_summaries),
        ("Compact Summaries", result.compact_summaries),
        ("Tool/File Evidence", result.tool_evidence),
        ("Workspace Signals", result.workspace_signals),
    ]:
        lines.extend(render_list(title, items))
        lines.append("")
    lines.extend(
        [
            "## Restore Guidance",
            "- Treat this as a bounded summary, not a full transcript.",
            "- Prefer HANDOFF.md, project task state, active goal, and project artifacts as durable source of truth.",
            "- Ask one short question if the next checkpoint remains ambiguous.",
            "",
            "## Next Restore Steps",
            "1. Read the provided `HANDOFF.md` or pasted handoff summary first, if available.",
            "2. Inspect durable project memory in the workspace: planning artifacts, task state, active goal files, git state, and verification artifacts.",
            "3. Use this bounded session extraction only to fill gaps or confirm the latest user intent.",
            "4. Continue from `Next Checkpoint`; if it is still ambiguous, ask one short question.",
        ]
    )
    if token_saving:
        lines.extend(
            [
                "",
                "## Context Budget Notes",
                "- Do not paste the raw transcript or the full handoff into every reply.",
                "- Keep active context limited to objective, current state, next checkpoint, blockers, and verification evidence.",
                "- Link or refer to durable files for detail instead of reloading large history.",
            ]
        )
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract bounded handoff context from local Codex sessions.")
    parser.add_argument("--session-id")
    parser.add_argument("--deep-link")
    parser.add_argument("--search-title")
    parser.add_argument("--workspace")
    parser.add_argument("--max-messages", type=int, default=12)
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument(
        "--token-saving",
        action="store_true",
        help="Accepted for explicit token-saving restore runs; markdown output includes token-saving guidance by default.",
    )
    parser.add_argument("--codex-home", default=os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    codex_home = Path(args.codex_home).expanduser()
    try:
        session_id = resolve_requested_session(args.session_id, args.deep_link, args.search_title, codex_home)
        result = extract_handoff(
            codex_home=codex_home,
            session_id=session_id,
            max_messages=max(1, min(args.max_messages, 50)),
            workspace=Path(args.workspace).expanduser() if args.workspace else None,
        )
    except UsageError as exc:
        parser.error(str(exc))
        return 2

    if args.format == "json":
        print(json.dumps(result.__dict__, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(result, token_saving=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
