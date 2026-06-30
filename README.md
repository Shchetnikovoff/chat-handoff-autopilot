# Chat Handoff Autopilot

Public Codex and Claude Code skills for moving long-running agent work between chats without dumping raw transcripts.

The skill creates a compact `HANDOFF.md`, then helps a fresh chat restore only the durable state it needs: objective, current state, completed work, decisions, touched files/artifacts, verification, blockers, and the exact next checkpoint.

## Install

For Codex:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R codex/skills/chat-handoff-autopilot "${CODEX_HOME:-$HOME/.codex}/skills/"
```

For Claude Code:

```bash
mkdir -p "$HOME/.claude/skills"
cp -R claude/skills/chat-handoff-autopilot "$HOME/.claude/skills/"
```

Restart the agent session if it does not discover new skills immediately.

## Use

In the old chat:

```text
make a handoff so I can continue this in a new chat
```

In the new chat:

```text
continue from this HANDOFF.md
```

Codex also supports bounded read-only restore from a Codex deep link or session id:

```text
continue from codex://threads/<uuid>
```

## Safety Model

- `HANDOFF.md` and project state are the source of truth.
- Raw transcript dumps are avoided by default.
- Browser profiles, cookies, auth files, secrets, private chats, customer data, and broad session scans are forbidden by default.
- The Codex helper uses Python stdlib only and reads only the requested session.

## Validate

```bash
python3 codex/skills/chat-handoff-autopilot/scripts/test_extract_handoff_context.py
python3 /path/to/quick_validate.py codex/skills/chat-handoff-autopilot
```

The Claude skill has no helper script; validate it by checking `SKILL.md` frontmatter and running a dry handoff/restore prompt.
