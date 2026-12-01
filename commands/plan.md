---
description: Break the approved spec into small verifiable tasks with acceptance criteria, ordering and checkpoints.
---

Invoke the `plan` skill.

Read the spec (`SPEC.md`, a `SPEC-<change>.md` delta, or `spec/`) and the relevant code. Then, without writing any code:

1. Map the dependency graph
2. Slice vertically; riskiest slice first
3. Write each task with acceptance criteria, verification commands, dependencies, files, size
4. Add a checkpoint every 2-3 tasks
5. Present the plan for review

Save to `tasks/plan.md` (starting with `Source spec: <path>`) and `tasks/todo.md`, or to the project's designated tracker with the plan holding an index of links. If either file already holds unchecked tasks for different work, stop and ask before writing. Never overwrite an incomplete plan.

Arguments: $ARGUMENTS
