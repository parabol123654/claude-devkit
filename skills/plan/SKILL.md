---
name: plan
description: Breaks an approved spec into small, ordered, verifiable tasks with explicit interfaces between them. Use when a spec or clear requirements exist and work needs decomposing, when a task feels too large to start, when implementation order is unclear, or when work could run in parallel across sessions.
license: MIT
---

# Plan

Decompose into tasks small enough to implement, test and verify in one focused session. Planning is read-only: no code is written.

## When to use

- A spec exists and needs turning into tasks
- A task is too large or vague to start
- Work will be split across sessions or agents

**Not for:** single-file changes with obvious scope, or a spec that already lists well-defined tasks.

## Process

### 1. Read before planning

Read the spec, the relevant code, existing patterns, and any learnings under `docs/solutions/` that mention the modules you'll touch (grep their frontmatter first, read only strong matches; flag a learning that contradicts the current code instead of echoing it). Map dependencies. Note risks and unknowns. Write no code.

### 2. Map the dependency graph

Build foundations first: schema → types → logic → endpoint → client → UI. Implementation order follows the graph bottom-up.

### 3. Slice vertically

One complete, testable path at a time, not one layer at a time.

```
Bad:  Task 1 all schema → Task 2 all API → Task 3 all UI → Task 4 connect
Good: Task 1 user can register (schema+API+UI) → Task 2 user can log in → ...
```

Put the riskiest or most uncertain slice first so it fails fast.

**Wide refactors are the exception.** One mechanical change (rename a column, retype a shared symbol) whose blast radius fans across the codebase is sequenced as **expand → migrate → contract**: add the new form beside the old, migrate call sites in batches sized by blast radius (per package or directory, each its own task, CI green between batches), then delete the old form once no caller remains.

### 4. Write tasks

```markdown
## Task N: [short title]

**Description:** one paragraph.

**Acceptance criteria:**
- [ ] specific, testable condition

**Interfaces:**
- Consumes: what this task uses from earlier tasks, exact names and signatures
- Produces: what later tasks rely on, exact function names, parameter and return types

**Verification:**
- [ ] Tests pass: <repo's focused-test command>
- [ ] Build succeeds: <repo's build command>
- [ ] Manual check: <what to look at>

**Dependencies:** Task numbers, or None
**Files:** path (Create | Modify | Delete)
**Scope:** S (1-2 files) | M (3-5 files)
```

The plan leaves **zero design choices to the implementer**: no "choose a schema", "design the endpoint", "pick a library", "handle edge cases as appropriate". If the implementer would have to decide, the plan is not done.

Task numbers are stable: never renumber. Reordering keeps the numbers; splitting keeps the original number on the original concept; deleting leaves a gap.

Break a task down further when: it would take more than one session, acceptance criteria need more than three bullets, it touches two independent subsystems, or its title contains "and".

### 5. Order and checkpoint

Dependencies satisfied, system working after each task, a checkpoint every 2-3 tasks:

```markdown
## Checkpoint: after tasks 1-3
- [ ] All tests pass, build clean
- [ ] Core flow works end to end
- [ ] Review with human before continuing
```

### 6. Self-review the plan

Before presenting it:
1. **Spec coverage:** every requirement maps to a task; every task maps to a requirement.
2. **Type consistency:** names and signatures used in later tasks match what earlier tasks produce. `clearLayers()` in task 3 and `clearFullLayers()` in task 7 is a bug.
3. **Proportion:** a plan several times longer than its spec is a transcript of the program, not a plan.
4. **Zero decisions left**, per step 4.

## Output

- `tasks/plan.md`: starts with `Source spec: <path>`, then `## Goal`, `## Next Step` (the single next action; update it whenever it changes), architecture decisions, the task list with checkpoints, risks, open questions.
- `tasks/todo.md`: the checklist. When a task completes, record evidence on its line: `- [x] Task 3: ... (commits a1b2c3d..d4e5f6a, tests: npm test → 42 passed)`. If the project designates an external tracker (GitHub Issues, Jira, Linear, ...), create one item per task there and keep the plan's task list as an index of links.

**Never overwrite an incomplete plan.** If `tasks/plan.md` or `tasks/todo.md` exists with unchecked tasks for different work, stop and ask. They may be mid-build in another session.

## Context hygiene

Written plans survive compaction; your context does not. Compact (or start fresh) at phase boundaries: after research is distilled into the plan, after the plan is written and before implementation, after a failed approach, after debugging before unrelated work. Don't compact mid-implementation: partial state, variable names and file paths are expensive to lose.

## Parallelization

Safe: independent slices, tests for finished features, docs. Sequential: migrations, shared state, dependency chains. Needs a contract first: features sharing an API (write the Interfaces block, then parallelize).

## Rationalizations

| Excuse | Reality |
|---|---|
| "I'll figure it out as I go" | That's how you get a tangled mess. Ten minutes of planning saves hours. |
| "The tasks are obvious" | Write them anyway. Explicit tasks surface hidden dependencies. |
| "The implementer can pick the schema" | Then the plan isn't finished. Every design choice left open is a guess made later under worse conditions. |
| "I can hold it in my head" | Context windows are finite. Written plans survive compaction and session boundaries. |
| "The old plan is stale, I'll replace it" | Unchecked tasks may be in progress elsewhere. Ask. |

## Red flags

- Starting implementation without a written task list
- Tasks that say "implement the feature" with no acceptance criteria
- Tasks whose Produces block is empty while later tasks consume something
- No verification steps, no checkpoints, all tasks XL
- A plan generated from a different spec than the one being built

## Verification

- [ ] Every task has acceptance criteria, interfaces, and a verification step
- [ ] Dependencies identified and ordered; riskiest slice early; wide refactors as expand/contract
- [ ] No task touches more than ~5 files; files marked Create/Modify/Delete
- [ ] Self-review passed: coverage, type consistency, proportion, zero decisions
- [ ] Plan saved with Goal and Next Step; tasks in `tasks/todo.md` or the designated tracker
- [ ] No incomplete plan was overwritten
- [ ] The human reviewed and approved the plan

## When invoked as /devkit:plan

Read the spec (`SPEC.md`, a `SPEC-<change>.md` delta, or `spec/`) and the relevant code (Process step 1). Then, without writing any code:

1. Map the dependency graph (Process step 2)
2. Slice vertically; riskiest slice first (Process step 3)
3. Write each task with acceptance criteria, verification commands, dependencies, files, size (Process step 4)
4. Add a checkpoint every 2-3 tasks (Process step 5)
5. Run the self-review (Process step 6), then present the plan for review

Arguments: $ARGUMENTS
