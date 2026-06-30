---
name: chat-handoff-autopilot
description: Create or restore compact Claude Code chat handoffs. Use when the user asks to make a handoff, close or resume a chat, continue in a new chat, recover after compaction, create HANDOFF.md, or continue work without raw transcript dumps.
---

# Chat Handoff Autopilot

## Overview

Move long-running Claude Code work from an old chat into a new chat with the least context loss possible. Treat this as best-effort restoration: durable handoff artifacts and project state are the source of truth, not raw transcript recovery.

## Modes

### Close Current Chat

Use this when the user asks to make a handoff, close the current chat, prepare a transition, continue in a new chat, save context to a file, or recover after compaction.

When the current chat still has the real context, create a concise `HANDOFF.md`-style summary and a copy-paste prompt for the new chat. Load `references/handoff-template.md` and include objective, current state, completed work, decisions, touched files or artifacts, active plan/task state, verification proof, blockers, and next checkpoint.

- Do not print raw transcript.
- Do not include secrets, private data, browser/cookie/auth data, private chat content, or customer data unless explicitly required and safe.
- Put only durable state, evidence, blockers, and the exact next checkpoint.

### Start Fresh Chat

When the user gives `HANDOFF.md`, pasted handoff content, or a known project workspace:

1. Treat `HANDOFF.md` or pasted handoff content as the main contract.
2. Inspect durable project state when a workspace is known: planning artifacts, task tracker state, active goal files, changed files, git status/diff, and verification outputs.
3. Reconcile sources in this order: durable project state first, explicit `HANDOFF.md` second, inferred memory last.
4. Continue from the next checkpoint. If the next checkpoint is still unclear, ask one short question.

Claude-native note: do not use Codex deep-link/session restoration here. Claude Code session files are not a public API and should only be inspected as a bounded, read-only fallback when the user explicitly approves that scope.

## Token-Saving Policy

- Never load or paste the full old transcript for routine handoff.
- Do not repeat the entire `HANDOFF.md` in every reply; summarize only what is needed now.
- Keep active context to objective, current state, next checkpoint, blockers, and verification evidence.
- Link or refer to durable files instead of copying long project history.
- Say "context restored from handoff/state" rather than claiming the old chat was fully read unless full transcript access was actually verified.

## Safety Rules

- Do not promise full transcript recovery. Say plainly when only bounded summary or durable state is available.
- Do not mass-read all sessions without explicit user-approved scope.
- Do not read browser profiles, cookies, auth files, private chats, secrets, log databases, or private app data for handoff recovery.
- Keep production, payments, auth, secrets, customer data, database migrations, and destructive actions behind explicit checkpoints.

## References

- `references/handoff-workflow.md`: complete old-chat/new-chat flow.
- `references/handoff-template.md`: `HANDOFF.md` format.
- `references/restore-policy.md`: allowed and forbidden context sources.
- `references/examples.md`: common prompts and expected behavior.
