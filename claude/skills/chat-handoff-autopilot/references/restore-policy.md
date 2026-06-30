# Restore Policy

## Allowed Sources

- User-provided `HANDOFF.md` or pasted handoff summary.
- User-provided project workspace path.
- Project files and durable state in the current workspace: planning artifacts, task tracker state, git diff/status, test/build outputs.
- Claude Code session files only as a bounded, read-only fallback when the user explicitly approves the exact scope.

## Forbidden By Default

- Browser profiles, cookies, auth files, password stores, private chat data, customer data, secrets, `logs_*.sqlite`, private app connector data.
- Broad scanning of all sessions without explicit user-approved scope.
- Raw full transcript dumps.
- Claims that old context was fully recovered when only snippets or handoff state were available.

## Fallbacks

If handoff content is missing:

1. Ask for `HANDOFF.md`, a short pasted summary, or a workspace path.
2. Inspect project durable state if a workspace is known.
3. Continue only when the next checkpoint is clear.
4. Ask one short question when ambiguity affects scope, risk, or correctness.
