# Restore Policy

## Allowed Sources

- User-provided `HANDOFF.md` or pasted handoff summary.
- Explicit `codex://threads/<uuid>` deep link.
- Explicit session id.
- `$CODEX_HOME/session_index.jsonl`, or `~/.codex/session_index.jsonl` when `CODEX_HOME` is unset.
- Matching `$CODEX_HOME/sessions/**/*.jsonl`, bounded to the requested session.
- `$CODEX_HOME/history.jsonl` only as bounded prompt history, not as full transcript.
- Project files and durable state in the current workspace: planning artifacts, task tracker state, git diff/status, test/build outputs.

## Forbidden By Default

- Browser profiles, cookies, auth files, password stores, private chat data, customer data, secrets, `logs_*.sqlite`, private app connector data.
- Broad scanning of all sessions without explicit session id, deep link, title search, or user-approved scope.
- Raw full transcript dumps.
- Claims that old context was fully recovered when only snippets or handoff state were available.

## Fallbacks

If session extraction fails:

1. Ask for `HANDOFF.md` or a short pasted summary.
2. Inspect project durable state if a workspace is known.
3. Continue only when the next checkpoint is clear.
4. Ask one short question when ambiguity affects scope, risk, or correctness.
