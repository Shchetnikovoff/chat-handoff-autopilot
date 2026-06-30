# HANDOFF.md Template

````markdown
# Chat Handoff

## Objective
[What this work is trying to finish.]

## Current State
[Where the work stands now. Include workspace path and active branch if relevant.]

## Completed
- [Completed step and evidence.]

## Decisions
- [Decision made, reason, and tradeoff.]

## Touched Files And Artifacts
- [File/artifact path]: [why it matters.]

## Active Goal / Plan
[Current goal, plan, task id, or active execution notes.]

## Verification
- [Command/check]: [result.]

## Blockers / Risks
- [Blocker/risk and what is needed.]

## Next Checkpoint
[The exact next action the new chat should take.]

## Resume Prompt For New Chat
```text
Continue this work from the HANDOFF.md. Restore context safely: HANDOFF.md is the main contract, then inspect project memory/git state/verification artifacts if available, then use bounded session summary by deep link/session id only if needed. Do not read or paste raw transcript, secrets, or private data. Continue strictly from Next Checkpoint and do not expand scope.
```

## Context Budget Notes
- Keep active context to objective, current state, next checkpoint, blockers, and verification evidence.
- Do not paste full transcript or the full handoff into every answer.
- Use durable files as source of truth instead of reloading long chat history.

## Stop Or Ask Before
- Production/deploy
- Payments
- Auth/secrets
- Customer data
- DB migrations
- Destructive actions
````

## Prompt For Old Chat

```text
Create a compact HANDOFF.md for moving this work into a new Codex chat. Do not include raw transcript, secrets, private data, cookies/auth/browser data, private chat data, or customer data. Capture only durable state: objective, current state, completed work, decisions, touched files/artifacts, active goal/plan, verification, blockers/risks, exact next checkpoint, context budget notes, stop/ask-before rules, and a copy-paste Resume Prompt For New Chat.
```

## Prompt For New Chat

```text
Continue work from the old Codex chat. Here is the HANDOFF.md/deep link/session id: [paste].

Restore context economically and safely: first use HANDOFF.md or pasted summary as the main contract, then inspect project memory/git state/verification artifacts, then use bounded read-only session summary by session id/deep link only for clarification. Do not claim full transcript recovery if it is unavailable; say "context restored from handoff/state". Do not paste raw transcript, secrets, or private data. Continue strictly from Next Checkpoint; if the checkpoint is unclear, ask one short question.
```
