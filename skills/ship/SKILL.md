---
name: ship
description: Prepares and executes a safe production launch: pre-launch checklist, feature flags, staged rollout with decision thresholds, monitoring, and a rollback plan written before deploying. Use when deploying to production, releasing a significant change, migrating data, or asking what must be in place before shipping.
license: MIT
---

# Ship

Deploy safely: reversible, observable, incremental. Every launch has a rollback plan before it happens.

## Pre-launch checklist

**Code:** all tests pass (unit, integration, e2e); build, lint, typecheck clean; reviewed and approved; no leftover debug output or TODOs that block launch; error handling covers expected failures.

**Security:** no secrets in code; dependency audit shows no reachable critical/high; input validated on user-facing endpoints; authn/authz in place; headers and CORS configured; rate limiting on auth. See the `security` skill.

**Performance:** no N+1 queries on critical paths; indexes exist for new queries; bundle and payload sizes within budget; caching for static assets.

**Accessibility (UI changes):** keyboard navigation works; screen reader conveys structure; contrast meets WCAG AA; focus handled for modals; form errors associated with fields.

**Infrastructure:** env vars set in production; migrations applied or ready, with rollback; DNS/SSL/CDN configured; logging and error reporting wired; health check endpoint responds.

**Documentation:** README setup changes; API docs; changelog entry; architectural decisions recorded.

Then the project-wide bar in `${CLAUDE_PLUGIN_ROOT}/references/definition-of-done.md`.

## Feature flags

Decouple deploy from release. Deploy with the flag off → enable for the team → 5% → 25% → 50% → 100% → remove the flag and dead path within two weeks. Every flag has an owner and an expiry. Don't nest flags. Test both states in CI.

## Staged rollout

```
1. Staging: full suite + manual smoke test of critical flows
2. Production, flag off: health check green, no new errors
3. Team only: 24h window
4. Canary 5%: compare error rate, latency, behavior to baseline, 24-48h
5. 25% → 50% → 100%: same checks at each step, able to roll back to the previous step
6. Full: monitor one week, then clean up the flag
```

| Metric | Advance | Hold and investigate | Roll back |
|---|---|---|---|
| Error rate | within 10% of baseline | 10-100% above | > 2x baseline |
| P95 latency | within 20% | 20-50% above | > 50% above |
| Client JS errors | no new types | new type < 0.1% sessions | new type > 0.1% |
| Business metric | neutral or up | down < 5% | down > 5% |

Roll back immediately on data integrity issues or a discovered security vulnerability, whatever the numbers say. If the service has an error budget, a fast burn rate during canary is a hold signal even when thresholds look green.

## Rollback plan (write before deploying)

```markdown
## Rollback: [release]
Triggers: error rate > 2x baseline; P95 > Xms; reports of [issue]; data integrity issue
Steps: 1. disable flag  OR  1. deploy previous version (`git revert <sha>` and push)
       2. verify: health check, error dashboard   3. notify the team
Database: migration X has rollback: <command or runbook>; data written by the feature: [kept | cleaned]
Time to rollback: flag < 1 min; redeploy < 5 min; DB < 15 min
```

## First hour after launch

1. Health endpoint returns 200
2. Error dashboard: no new error types
3. Latency dashboard: no regression
4. Walk the critical user flow by hand
5. Logs are flowing and readable
6. Rollback mechanism confirmed ready (dry run if possible)

## When it breaks anyway: incident

Declare it, then run this loop until resolved:

1. **Status, every 15 minutes even with no news:** `Investigating | Mitigating | Monitoring`, impact (what is broken, who, % of traffic), what we're doing right now, next update in 15 min.
2. **Mitigate before you diagnose.** Flag off, roll back, scale, fail over. Root cause comes after users are fine.
3. **Every runbook command** has a prerequisite check and a "what to do if this fails" line.
4. **Escalate** when the owner isn't responding or the blast radius grows. Name who, by when.

Quick postmortem, within 48 hours, blameless:

```markdown
# Postmortem: [title]
Date | Duration | Severity
## What happened      (two sentences)
## Timeline           (detected → mitigated → resolved, timestamps)
## Root cause         (the why, not the where)
## Fix                Immediate: ...  Long-term: ... (ticket)
## Lessons            (what would have caught it earlier; run /devkit:compound)
```

## Rationalizations

| Excuse | Reality |
|---|---|
| "Works in staging, will work in prod" | Different data, traffic, edge cases. Monitor after deploy. |
| "No flag needed for this" | Every change benefits from a kill switch. |
| "We'll add monitoring later" | You can't debug what you can't see. Add it before launch. |
| "Rolling back is admitting failure" | Shipping broken is the failure. Rolling back is engineering. |

## Red flags

- Deploying without a written rollback plan
- Big-bang release with no staging or canary
- Nobody watching the first hour
- Flags with no owner or expiry
- Production config done from memory, not code
- "It's Friday afternoon, let's ship it"

## Verification

Before: checklist green; flag configured; rollback plan written; dashboards ready; team notified.
After: health 200; error rate and latency normal; critical flow works; logs flowing; rollback verified ready.

## When invoked as /devkit:ship

`/devkit:ship` is a fan-out orchestrator.

### Phase A: parallel fan-out

Spawn these three subagents **in a single turn** so they run concurrently, each against the current change (staged changes or recent commits, or what `$ARGUMENTS` names):

1. `code-reviewer`: full review per the `review` skill
2. `security-auditor`: threat model and vulnerability pass
3. `test-engineer`: coverage gap analysis for happy path, edge cases, error paths, concurrency

For each persona, use the project's `.claude/agents/<name>.md` agent if it exists, otherwise `devkit:<name>`.

Record `BASE=$(git merge-base main HEAD)` (or the branch point) and give every agent the same diff range `BASE..HEAD`, never `HEAD~1`. For a large diff, write it once to a file (`git diff -U10 BASE..HEAD > <scratch>/diff.patch`) and pass the path, so the diff doesn't enter your own context three times.

Subagents return only their report. They never call each other. You own collection: wait for all three, then merge. Never end the turn "waiting for agents". If subagents are unavailable, run each persona's prompt sequentially in the main context and treat the outputs the same way.

Skip the fan-out only if all hold: ≤2 files, <50 lines, and no auth, payments, data access, config or env changes.

### Phase B: merge in the main context

1. Code quality: aggregate Must-fix findings from the reviewer plus any failing tests, lint or build
2. Security: promote Critical/High auditor findings to blockers
3. Coverage: pull the test engineer's critical gaps
4. Verify directly: accessibility for UI, infrastructure (env vars, migrations, monitoring, flags), documentation (README, changelog)

### Phase C: decision

Write the go/no-go decision with the template in `${CLAUDE_PLUGIN_ROOT}/references/ship-decision.md` and follow its rules (rollback plan mandatory before GO; Critical defaults to NO-GO unless the user explicitly accepts the risk).
