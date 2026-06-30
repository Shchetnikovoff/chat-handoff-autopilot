---
name: chat-handoff-autopilot
description: Create or restore compact Codex chat handoffs. Use when the user asks to make a handoff, close or resume a chat, continue in a new chat, recover after compaction, use a Codex deep link/session id, create HANDOFF.md, or continue work without raw transcript dumps.
---

# Chat Handoff Autopilot

## Overview

Move long-running Codex work from an old thread into a new thread with the least context loss possible. Treat this as best-effort restoration: deep links and session ids identify prior work, but durable handoff artifacts and project state are the source of truth.

## Modes

### Close Current Chat

Use this when the user asks to make a handoff, close the current chat, prepare a transition, continue in a new chat, save context to a file, or recover after compaction.

When the current chat still has the real context, create a concise `HANDOFF.md`-style summary and a copy-paste prompt for the new chat. Load `references/handoff-template.md` and include objective, current state, completed work, decisions, touched files or artifacts, active plan/task state, verification proof, blockers, and next checkpoint.

The old-chat output must be compact and durable:

- Do not print raw transcript.
- Do not include secrets, private data, browser/cookie/auth data, private chat content, or customer data unless explicitly required and safe.
- Put only durable state, evidence, blockers, and the exact next checkpoint.
- Include a `Resume Prompt For New Chat` that tells the next chat to restore from `HANDOFF.md` plus project memory and continue from `Next Checkpoint`.

### Start Fresh Chat

When the user gives a deep link, session id, or `HANDOFF.md`:

1. If `HANDOFF.md` or pasted handoff content is present, use it as the main contract.
2. If a `codex://threads/<uuid>` link or session id is present, run the read-only helper:
   ```bash
   python3 "${CODEX_HOME:-$HOME/.codex}/skills/chat-handoff-autopilot/scripts/extract_handoff_context.py" --deep-link "<link>" --workspace "<workspace-if-known>"
   ```
   Use `--session-id` instead of `--deep-link` when the user provides only the UUID.
3. If a project workspace is known, inspect durable project state: planning artifacts, task tracker state, active goal files, changed files, git status/diff, and verification outputs.
4. Reconcile sources in this order: durable project state first, explicit `HANDOFF.md` second, bounded session extraction third, inferred memory last.
5. Continue from the next checkpoint. If the next checkpoint is still unclear, ask one short question.

## Token-Saving Policy

- Never load or paste the full old transcript for routine handoff.
- Do not repeat the entire `HANDOFF.md` in every reply; summarize only what is needed now.
- Keep active context to objective, current state, next checkpoint, blockers, and verification evidence.
- Link or refer to durable files instead of copying long project history.
- Say "context restored from handoff/state" rather than claiming the old chat was fully read unless full transcript access was actually verified.

## Safety Rules

- Do not promise full transcript recovery. Say plainly when only bounded summary or durable state is available.
- Do not mass-read all sessions without a session id, deep link, explicit title search, or user-approved scope.
- Do not read browser profiles, cookies, auth files, private chats, secrets, log databases, or private app data for handoff recovery.
- Do not print raw full transcript by default. Use bounded summaries.
- Keep production, payments, auth, secrets, customer data, database migrations, and destructive actions behind explicit checkpoints.

## References

- `references/handoff-workflow.md`: complete old-chat/new-chat flow.
- `references/handoff-template.md`: `HANDOFF.md` format.
- `references/restore-policy.md`: allowed and forbidden context sources.
- `references/examples.md`: common prompts and expected behavior.
