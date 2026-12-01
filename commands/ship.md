---
description: Pre-launch gate: parallel code review, security audit and test coverage analysis, merged into a go/no-go with a rollback plan.
---

Invoke the `ship` skill. `/devkit:ship` is a fan-out orchestrator.

## Phase A: parallel fan-out

Spawn these three subagents **in a single turn** so they run concurrently, each against the current change (staged changes or recent commits, or what `$ARGUMENTS` names):

1. `code-reviewer`: full review per the `review` skill
2. `security-auditor`: threat model and vulnerability pass
3. `test-engineer`: coverage gap analysis for happy path, edge cases, error paths, concurrency

For each persona, use the project's `.claude/agents/<name>.md` agent if it exists, otherwise `devkit:<name>`.

Record `BASE=$(git merge-base main HEAD)` (or the branch point) and give every agent the same diff range `BASE..HEAD`, never `HEAD~1`. For a large diff, write it once to a file (`git diff -U10 BASE..HEAD > <scratch>/diff.patch`) and pass the path, so the diff doesn't enter your own context three times.

Subagents return only their report. They never call each other. You own collection: wait for all three, then merge. Never end the turn "waiting for agents". If subagents are unavailable, run each persona's prompt sequentially in the main context and treat the outputs the same way.

Skip the fan-out only if all hold: ≤2 files, <50 lines, and no auth, payments, data access, config or env changes.

## Phase B: merge in the main context

1. Code quality: aggregate Must-fix findings from the reviewer plus any failing tests, lint or build
2. Security: promote Critical/High auditor findings to blockers
3. Coverage: pull the test engineer's critical gaps
4. Verify directly: accessibility for UI, infrastructure (env vars, migrations, monitoring, flags), documentation (README, changelog)

## Phase C: decision

```markdown
## Ship decision: GO | NO-GO

### Blockers (must fix before ship)
- [persona: finding, file:line]
### Recommended fixes
- [...]
### Acknowledged risks (shipping anyway)
- [risk + mitigation]
### Rollback plan
- Triggers / steps / database / time to rollback
### Specialist reports
- [full reports]
```

Rules: a rollback plan is mandatory before GO; any Critical finding defaults to NO-GO unless the user explicitly accepts the risk.
