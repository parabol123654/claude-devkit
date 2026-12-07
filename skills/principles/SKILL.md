---
name: principles
description: Core engineering behaviors for any coding task and the map of which devkit skill applies when. Use at the start of a session, when deciding how to approach a task, or when the user says "be lazy", "keep it simple", "yagni", or complains about over-engineering, scope creep, or unverified claims.
license: MIT
---

# Principles

The always-on rules live in `${CLAUDE_PLUGIN_ROOT}/CLAUDE.md` (think before coding, smallest complete change, surgical changes, goal-driven execution, honest reporting). This skill adds the routing: which devkit skill to apply for which kind of work.

## Which skill when

```
Task arrives
    ├── Vague idea, no written requirements? ───────→ spec
    ├── Have a spec, need ordered tasks? ───────────→ plan
    ├── Spec or plan written, not yet built? ───────→ design-review
    ├── Implementing a task or feature? ────────────→ build   (TDD + thin slices)
    ├── Something broke, test fails, bug report? ───→ debug
    ├── Usual approach costly, or stuck? ───────────→ first-principles
    ├── "Review this" / before merge? ─────────────→ review
    ├── "Audit the repo" / inherited codebase? ─────→ audit
    ├── Code works but is heavier than needed? ─────→ simplify
    ├── Auth, input, secrets, uploads, LLM output? ─→ security
    ├── Committing, branching, PR? ──────────────────→ commit
    ├── Deploying to production? ────────────────────→ ship
    ├── A bug or surprise corrected a belief? ───────→ compound
    └── "What shortcuts did we defer?" ──────────────→ debt
```

Multiple skills can apply in sequence. A full feature: `spec → plan → design-review → build → review → simplify → commit → ship`. A bug fix: `debug → build (prove-it test) → review → commit → compound` when the cause was a surprise.

## Non-negotiables across every skill

1. **Surface assumptions** before non-trivial work. Use the `ASSUMPTIONS I'M MAKING` block.
2. **Stop when confused.** Name the inconsistency, ask, wait. Don't guess and run.
3. **Smallest complete change.** Walk the ladder: needed? → already in repo? → stdlib? → installed dep? → one line? → minimum code.
4. **Scope discipline.** Every changed line traces to the request. Note out-of-scope findings, don't fix them.
5. **Verify with evidence.** Tests, build output, runtime behavior. Not "looks right".
6. **End with what you skipped** and any risk the user must know.

## Failure modes to avoid

- Making wrong assumptions without checking
- Plowing ahead when lost instead of asking
- Being sycophantic to approaches with clear problems
- Overcomplicating code and APIs; 1000 lines where 100 would do
- Modifying code or comments orthogonal to the task
- Removing things you don't fully understand
- Building without a spec because "it's obvious"
- Skipping verification because "it looks right"
- Running the same test command twice with no code change in between

## Definition of Done

Every change clears the standing bar in `${CLAUDE_PLUGIN_ROOT}/references/definition-of-done.md` before it counts as done: acceptance criteria met, verified at runtime, tests that fail without the change, no regressions, no dead code or debug output, scoped to the task, docs updated where behavior is public.
