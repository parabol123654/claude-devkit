---
name: build
description: Implements a task in thin vertical slices with test-driven development, one slice at a time, each one tested, verified and committed. Use when implementing any feature, change, or bug fix, when picking up the next task from a plan, when asked to add tests to a function, or whenever you are about to write more than ~100 lines before running anything.
license: MIT
---

# Build

Implement one small slice. Prove it with a test. Verify. Commit. Repeat. Never implement a whole feature in one pass.

## When to use

- Any multi-file change or task from a plan
- Any new logic, bug fix, or behavior change (write the failing test first)
- Refactoring with behavior preserved

**Not for:** pure config, docs, or static content with no behavior.

## Discover the stack first

The cycle is universal; the commands are not. Before the first test, find how *this* repo builds and tests: `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Makefile`, checked-in wrappers (`./gradlew`, `make test`), CI workflows. Use the repo's focused-test command in the loop and its full-suite command before completion. Never assume `npm test`.

## The increment cycle

```
Implement one slice → Test (RED → GREEN → REFACTOR) → Verify → Commit → Next slice
```

### 1. Pick the smallest complete slice

Vertical by default: one path through the stack that a user or caller can exercise. Risk-first when something is uncertain: prove the risky piece before building on it. Contract-first when backend and frontend develop in parallel: define the types or API first.

Before writing, walk the ladder from `CLAUDE.md`: does it need to exist, is it already in the repo, does the stdlib or an installed dependency do it, can it be one line.

### 2. RED: a failing test

The test describes the behavior. It must fail, and fail for the right reason (an assertion, not a syntax or import error). A test that passes immediately proves nothing.

Reuse before writing: if an existing test already fails for the intended behavior, that is your RED; don't add a duplicate. If an existing test is over-mocked or misses the real chain, strengthen it narrowly. Otherwise write a new one.

Before writing the test body, **name the production change that would make it fail**. Can't name one: redesign around an observable behavior. Only an intentional decision would break it: that's a change detector, test the behavior that depends on the decision instead. The expected value must come from an independent source (a known-good literal, a worked example, the spec), never computed the same way the code computes it.

For a bug, this is the **prove-it pattern**: do not start by fixing. Write a test that reproduces the bug, watch it fail, then fix. The test is the regression guard.

Which seams to test is a decision, not a default. For anything non-trivial, state the public interface and the seams you intend to test with one line each on what the test catches and misses, and confirm before writing.

### 3. GREEN: minimum code to pass

No generalization, no "while I'm here", no abstractions for one use. Three similar lines beat a premature abstraction.

### 4. REFACTOR: only with tests green

Improve names, remove duplication your change introduced. Run tests after each refactor step. Don't touch code outside the slice.

### 5. Verify

Run, with the repo's own commands: focused tests → full suite → build → typecheck/lint where the stack has them. For UI or runtime behavior, actually run it and look. Run each command once after a change that could affect it; don't re-run unchanged code for reassurance.

### 6. Commit and record

One logical change per commit, with a message that explains why (see the `commit` skill). Stage only the files this slice touched. Then update the task's line in `tasks/todo.md` with evidence: `- [x] Task 3: ... (commits a1b2c3d..d4e5f6a, tests: <cmd> → <result>)`, and refresh `## Next Step` in `tasks/plan.md`.

## Writing good tests

- **Test state, not interactions.** Assert on the outcome, not which internal methods were called.
- **No tautological tests.** `expect(add(a, b)).toBe(a + b)` and `expect(f(x)).toBe(f(x))` pass by construction and can never disagree with the code.
- **Protect the proof.** The test that proved a change is never weakened, skipped or deleted to make a later step pass.
- **Arrange, Act, Assert.** One concept per test. Names read like a specification: `it('rejects empty titles')`.
- **Prefer real > fake > stub > mock.** Mock only at boundaries that are slow or non-deterministic (network, email, time). Over-mocking produces tests that pass while production breaks.
- **DAMP over DRY in tests.** Some repetition is fine if each test stands alone.
- **Pyramid:** mostly fast unit tests; some integration tests at boundaries; few end-to-end tests on critical flows.
- **Lean rule:** new non-trivial logic (a branch, loop, parser, money, security, data write) leaves one small test. Trivial changes need none. One good test, not coverage theater.

## Implementation rules

- **One thing at a time.** Don't mix a feature, a refactor and a config change in one slice.
- **Keep it compilable.** The project builds and existing tests pass after every slice.
- **Scope discipline.** Note things worth fixing outside the slice; don't fix them:
  ```
  NOTICED BUT NOT TOUCHING:
  - src/utils/format.ts has an unused import (unrelated)
  → Want me to create a task for this?
  ```
- **Incomplete feature that must merge?** Put it behind a flag, default off.
- **Safe defaults, revertable increments.** Additive changes are easy to revert; keep modifications minimal.

## Rationalizations

| Excuse | Reality |
|---|---|
| "I'll test at the end" | Bugs compound. A bug in slice 1 makes slices 2-5 wrong. |
| "Too simple to test" | Simple code gets complicated. The test documents expected behavior. |
| "I tested it manually" | Manual tests don't persist. Tomorrow's change breaks it silently. |
| "Faster to do it all at once" | Until something breaks and you can't find which of 500 lines did it. |
| "This refactor is small enough to include" | Mixed changes are harder to review and revert. Separate commit. |
| "Let me run the tests again to be sure" | Unchanged code, same result. Run again after an edit, not for comfort. |
| "I'll relax the lint rule so it passes" | A failing check is fixed in the code. Config, ignores and thresholds stay unless the user asked. |
| "The second fix will work" | If two fixes for the same failure didn't, stop patching. Name the assumption both relied on and check it. |

## Red flags

- 100+ lines written without running anything
- A bug fix with no reproduction test that failed first
- Tests that passed on the first run, or that fail for a syntax or import error rather than the assertion
- A test whose expected value is computed by the code under test
- "All tests pass" with no test output in evidence
- Skipped or disabled tests to make the suite green
- Reaching for `npm test` without checking what the repo actually uses
- "Let me just quickly add this too"

## Verification

- [ ] Each slice was tested, verified and committed individually
- [ ] Every new behavior has a test that fails without the change
- [ ] Full suite passes with the repo's own command; build and lint clean
- [ ] Feature works end to end as specified; checked at runtime, not just compiled
- [ ] No uncommitted changes, no debug output, no dead code left behind
- [ ] Reply ends with what was skipped or not checked

## When invoked as /devkit:build

### Mode

`$ARGUMENTS` of `auto` or `all` (optionally followed by `subagents`) selects autonomous mode. Anything else, or empty, is the default: one task, then stop. If `$ARGUMENTS` also includes `subagents` (`/devkit:build auto subagents`), run autonomous mode with subagent execution: read `${CLAUDE_PLUGIN_ROOT}/references/build-subagents.md` first.

### Default: one task

Pick the next pending task from `tasks/todo.md` (or the tracker). Discover the repo's own test, build, lint commands first. Then:

1. Read the task's acceptance criteria and load the code it touches
2. Walk the ladder: needed? already in repo? stdlib? installed dep? one line? minimum code
3. RED: write a failing test for the behavior
4. GREEN: minimum code to pass
5. Full suite, build, lint, typecheck with the repo's commands
6. Commit with a `type: why` message, staging only the files this task touched
7. Mark the task complete, give the change summary (made / didn't touch / concerns), and stop

If anything fails, follow the `debug` skill.

### Autonomous: `/devkit:build auto`

Same loop per task, no human between tasks. Still at least one test and one commit per task.

1. Require a spec at a known path (`SPEC.md`, root `SPEC-<change>.md` with `Status:` not implemented, `docs/SPEC.md`, or `spec/`). None: stop and ask for `/devkit:spec`. Never invent requirements.
2. Clean baseline: `git status --porcelain` must show nothing beyond planning artifacts (`SPEC*.md`, `spec/`, `tasks/`). Otherwise stop and ask how to handle the uncommitted work.
3. If `tasks/plan.md` is missing, run the `plan` skill and commit the plan as its own preparatory commit. If it exists, use it only when its `Source spec:` matches the selected spec; on a mismatch, stop and ask.
4. Single checkpoint: present the full plan and wait for an unambiguous "approve" / "go" / "yes". Hedged answers are not approval.
5. Execute every task in dependency order with the default loop. When you must deviate from the plan or decide something it doesn't cover and the decision is low-risk, record it in `tasks/plan.md` as `Ruling: <what you decided> — <why> — <what it costs if wrong>` and keep going. A deviation without a ruling is a decision made in secret.
6. Stop and ask when: a test can't pass or the build breaks with no obvious fix; the spec is ambiguous; a task is high-risk or irreversible (auth, permissions, destructive migrations, payments, deletions, deploys, secrets, anything `git revert` can't undo). After the user resolves it, `/devkit:build auto` resumes from the next pending task.
7. Finish with a summary: tasks done, tests added, commits made, anything skipped or flagged, and every `Ruling:` line collected under "Rulings I made". Both lists are exhaustive.
