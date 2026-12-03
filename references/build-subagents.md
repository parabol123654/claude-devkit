# Subagent execution: `/devkit:build auto subagents`

Same as autonomous mode, but each task runs in a fresh implementer subagent followed by a fresh reviewer subagent, so no single context carries the whole plan. The controller (you) records `BASE=$(git rev-parse HEAD)` before dispatching each task.

- **Implementer prompt:** the task text with its Interfaces block, the spec sections it needs, the repo's test command, and the rules: TDD per the `build` skill, commit per slice, never spawn your own subagents, never spawn a reviewer for your own work. It reports: `Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT`, commits (short SHA + subject), one-line test summary with the real output, concerns.
- **Reviewer prompt:** the task text, the diff range `BASE..HEAD` (never `HEAD~1`, which drops all but the last commit), and the rule: treat the implementer's report as unverified claims, including its design rationales; verify against the diff per the `review` skill. Never write "do not flag X" or "the plan chose Y" into a reviewer prompt; that is pre-judging.
- **Fix loop:** rounds 1-3 resume the original implementer with the open findings verbatim. Rounds 4-5 dispatch a fresh implementer. After round 5, stop dispatching, adjudicate each open finding yourself, and report.
- The controller owns collection: wait for every subagent, integrate, then continue. A spawned task is not a completed task.
