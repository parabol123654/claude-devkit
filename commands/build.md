---
description: Implement the next task in thin TDD slices (RED, GREEN, verify, commit). Add "auto" to run the whole plan after one approval.
---

Invoke the `build` skill.

## Mode

`$ARGUMENTS` of `auto` or `all` selects autonomous mode. Anything else, or empty, is the default: one task, then stop.

## Default: one task

Pick the next pending task from `tasks/todo.md` (or the tracker). Discover the repo's own test, build, lint commands first. Then:

1. Read the task's acceptance criteria and load the code it touches
2. Walk the ladder: needed? already in repo? stdlib? installed dep? one line? minimum code
3. RED: write a failing test for the behavior
4. GREEN: minimum code to pass
5. Full suite, build, lint, typecheck with the repo's commands
6. Commit with a `type: why` message, staging only the files this task touched
7. Mark the task complete, give the change summary (made / didn't touch / concerns), and stop

If anything fails, follow the `debug` skill.

## Autonomous: `/devkit:build auto`

Same loop per task, no human between tasks. Still one test and one commit per task.

1. Require a spec at a known path (`SPEC.md`, root `SPEC-<change>.md` with `Status:` not implemented, `docs/SPEC.md`, or `spec/`). None: stop and ask for `/devkit:spec`. Never invent requirements.
2. Clean baseline: `git status --porcelain` must show nothing beyond planning artifacts (`SPEC*.md`, `spec/`, `tasks/`). Otherwise stop and ask how to handle the uncommitted work.
3. If `tasks/plan.md` is missing, run the `plan` skill and commit the plan as its own preparatory commit. If it exists, use it only when its `Source spec:` matches the selected spec; on a mismatch, stop and ask.
4. Single checkpoint: present the full plan and wait for an unambiguous "approve" / "go" / "yes". Hedged answers are not approval.
5. Execute every task in dependency order with the default loop. When you must deviate from the plan or decide something it doesn't cover and the decision is low-risk, record it in `tasks/plan.md` as `Ruling: <what you decided> — <why> — <what it costs if wrong>` and keep going. A deviation without a ruling is a decision made in secret.
6. Stop and ask when: a test can't pass or the build breaks with no obvious fix; the spec is ambiguous; a task is high-risk or irreversible (auth, permissions, destructive migrations, payments, deletions, deploys, secrets, anything `git revert` can't undo). After the user resolves it, `/devkit:build auto` resumes from the next pending task.
7. Finish with a summary: tasks done, tests added, commits made, anything skipped or flagged, and every `Ruling:` line collected under "Rulings I made". Both lists are exhaustive.

## Subagent execution: `/devkit:build auto subagents`

Same as autonomous mode, but each task runs in a fresh implementer subagent followed by a fresh reviewer subagent, so no single context carries the whole plan. The controller (you) records `BASE=$(git rev-parse HEAD)` before dispatching each task.

- **Implementer prompt:** the task text with its Interfaces block, the spec sections it needs, the repo's test command, and the rules: TDD per the `build` skill, commit per slice, never spawn your own subagents, never spawn a reviewer for your own work. It reports: `Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT`, commits (short SHA + subject), one-line test summary with the real output, concerns.
- **Reviewer prompt:** the task text, the diff range `BASE..HEAD` (never `HEAD~1`, which drops all but the last commit), and the rule: treat the implementer's report as unverified claims, including its design rationales; verify against the diff per the `review` skill. Never write "do not flag X" or "the plan chose Y" into a reviewer prompt; that is pre-judging.
- **Fix loop:** rounds 1-3 resume the original implementer with the open findings verbatim. Rounds 4-5 dispatch a fresh implementer. After round 5, stop dispatching, adjudicate each open finding yourself, and report.
- The controller owns collection: wait for every subagent, integrate, then continue. A spawned task is not a completed task.
