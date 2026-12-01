# Definition of Done

A standing, project-wide bar every change clears before it counts as done. Acceptance criteria vary per task and answer "did we build the right thing?". The Definition of Done is the same every time and answers "is it finished to our standard?". A task is done only when both hold.

## Correctness
- [ ] All acceptance criteria for the task are met
- [ ] Code runs and behaves as intended, verified at runtime, not just compiled
- [ ] New behavior is covered by tests that fail without the change and pass with it
- [ ] Existing tests still pass; no regressions
- [ ] Edge cases and error paths handled, not just the happy path

## Quality
- [ ] Code reveals intent through naming and structure; comments only for the *why*
- [ ] No duplicated business logic; no abstraction with a single use
- [ ] No dead code, debug output, or commented-out blocks left behind
- [ ] Changes scoped to the task; no unrelated refactors
- [ ] Lint and formatting pass
- [ ] Deliberate shortcuts marked `shortcut: <limit>, <when to upgrade>`

## Integration
- [ ] Works with the rest of the system, not just in isolation; callers of changed functions checked
- [ ] Migrations, config changes, and feature flags accounted for
- [ ] Backward compatibility considered for any public interface

## Documentation
- [ ] Public interfaces and user-facing behavior documented
- [ ] Architectural decisions recorded as a one-paragraph ADR when all three hold: hard to reverse, surprising without context, the result of a real trade-off. Any one missing: skip the ADR. Format: `# <decision>` then 1-3 sentences of context, decision, why. Never edit an accepted ADR; write a new one that supersedes it.
- [ ] A lesson that corrected a wrong belief about the system went through `compound` (check, standard, or learning), not just a chat message
- [ ] Docs describe the current state, not the change history

## Ship-readiness
- [ ] Security reviewed for any untrusted input, auth, or data handling
- [ ] Logs or metrics in place for new critical paths
- [ ] Rollback path exists for anything risky
- [ ] A human reviewed and approved before merge or deploy

## How to apply
- **Per task:** Correctness and Quality before checking the task off.
- **Per feature:** add Integration and Documentation.
- **Per release:** the full list is the floor; the `ship` skill adds deploy-specific gates.

Tailor once per project, then reuse unchanged. A bar renegotiated under deadline pressure is not a bar.

## Red flags
- "Done, I just haven't run it yet"
- "Tests pass" used as a synonym for done while runtime verification or docs are skipped
- A different bar depending on deadline pressure
- "Done" declared before human review on changes that need it
