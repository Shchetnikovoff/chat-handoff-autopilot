# Examples

## Close Current Chat

User:

```text
make a handoff so I can continue this in a new chat
```

Expected behavior:

- Create compact `HANDOFF.md` content.
- Include objective, current state, completed work, decisions, touched files/artifacts, verification, blockers, next checkpoint, context notes, and resume prompt.
- Do not include raw transcript, secrets, private data, cookies/auth/browser data, private chat data, or customer data.

## Resume From HANDOFF.md

User:

```text
continue from this HANDOFF.md
```

Expected behavior:

- Treat `HANDOFF.md` as the main contract.
- Inspect project durable state if a workspace is known.
- Continue from `Next Checkpoint`.
- Ask one short question only if the next checkpoint is ambiguous.

## Resume From Codex Deep Link

User:

```text
continue the old chat from codex://threads/019e8931-12d1-7e51-8433-c80c2d0bc724
```

Expected behavior:

- Run `scripts/extract_handoff_context.py --deep-link "<link>"`.
- Treat helper output as bounded evidence, not a full transcript.
- Prefer `HANDOFF.md` and project durable state if present.
- Say plainly if the session file is not found.

## Missing Context

User:

```text
the old chat was compacted and I do not have a HANDOFF.md
```

Expected behavior:

- Explain that full recovery is not guaranteed.
- Ask for a workspace path, short summary, deep link, or session id.
- Do not scan all sessions broadly.

## Long Project Resume

User:

```text
continue the old chat for the project in /path/to/app
```

Expected behavior:

- Inspect project planning artifacts, task state, git status, changed files, and verification artifacts.
- Reconstruct only the next checkpoint and current state.
- Avoid copying old chat history into active context.
