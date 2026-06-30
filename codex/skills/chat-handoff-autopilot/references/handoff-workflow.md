# Handoff Workflow

## Old Chat

Use this when the current chat still has the real context.

1. Summarize the objective and why the work is moving.
2. List completed work and verified evidence.
3. List current files/artifacts and durable state locations.
4. Capture the active goal, plan, task state, verification status, blockers, and next checkpoint.
5. Produce `HANDOFF.md` content and a copy-paste resume prompt for the new chat.

Do not export the raw transcript. The output should be small enough that a fresh chat can load it without inheriting the full token cost of the old thread.

## New Chat

Use this when the user opens a fresh chat.

1. Read the provided `HANDOFF.md`, pasted handoff summary, deep link, or session id.
2. If session id/deep link is present, run `scripts/extract_handoff_context.py` for a bounded summary.
3. Inspect project state when a workspace is known:
   - Planning artifacts or project state files.
   - Task tracker state, if present and relevant.
   - Git status/diff for active code work.
   - Test/build/browser proof from the prior run.
4. Reconcile sources in this precedence order:
   - Project durable state: planning artifacts, task state, active goal files, git state, verification artifacts.
   - Explicit `HANDOFF.md` or pasted handoff summary.
   - Bounded session extraction from the helper.
   - Inferred memory from the current prompt only.
5. Continue from the next checkpoint and keep verification expectations intact.

## Token-Saving Continuation

After restore, do not carry the entire old context forward in every response. Keep only:

- Objective.
- Current state.
- Next checkpoint.
- Blockers/risks.
- Verification evidence.

Refer to durable files for detail instead of reprinting them.

## User-Facing Honesty

Say "context restored from handoff/state" rather than "I fully read the old chat" unless full transcript access was actually verified.
