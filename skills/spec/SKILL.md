---
name: spec
description: Writes a structured specification before any code. Use when starting a new project, feature or significant change with no spec yet, when requirements are vague or ambiguous, when a change touches several modules, or when asked for a PRD or requirements doc. Also use to write a delta spec for a change to a feature that already shipped.
license: MIT
---

# Spec

Code without a spec is guessing. The spec is the shared source of truth: what we build, why, and how we know it's done.

## When to use

- New project, feature, or architectural decision
- Requirements are ambiguous or only exist as an idea
- The change touches multiple files or modules, or would take over 30 minutes

**Not for:** one-line fixes, typos, or self-contained changes with unambiguous requirements. Those still get acceptance criteria, just in two lines, not a document.

## Process

### 1. Surface assumptions first

Before writing any spec content:

```
ASSUMPTIONS I'M MAKING:
1. This is a web app (not native mobile)
2. Auth is session cookies (not JWT)
3. Database is PostgreSQL (existing Prisma schema)
→ Correct me now or I'll proceed with these.
```

### 2. Interview in rounds

Treat the design as a tree: every decision branches into the decisions that hang off it. The **frontier** is every question whose prerequisites are already settled. Ask the whole frontier in one round, numbered, each with your recommended answer worded so "yes" accepts it:

```
Q1 - Auth method: sessions or JWT? Existing code uses cookie sessions.
→ Recommend: keep cookie sessions.

Q2 - Who can delete a project: owner only, or any admin?
→ Recommend: owner only; admins get a separate "archive" action.
```

Wait for answers, recompute the frontier, ask the next round. A question that depends on an open question waits for a later round. Facts are your job: look up anything the filesystem or tools can answer; ask the user only for decisions. Done when the frontier is empty and nothing is silently assumed.

Label each decision as **settled** (a tradeoff was raised and the user chose with it in view) or **directive** (the user asserted a choice nobody examined, e.g. "build it with X"). A directive gets exactly one challenge with the alternative and its cost; after that it is settled. Never label your own unexamined proposal as settled.

### 3. Reframe vague wishes as success criteria

```
REQUIREMENT: "Make the dashboard faster"
SUCCESS CRITERIA:
- Dashboard LCP < 2.5s on 4G
- Initial data load < 500ms
→ Are these the right targets?
```

### 4. Write the spec

Keep it as short as the task allows. A small feature needs a page, not ten. Describe behavior, not file paths or code; those go stale and belong in the plan.

```markdown
# Spec: [Name] — V1

## Objective
What we're building, why, for whom. The objective survives a change of implementation.

## User journeys
CUJ 1: Given [state], when [action], then [observable outcome].

## Tech stack
Framework, language, key dependencies.

## Commands
Build / test / lint / dev, as full runnable commands.

## Code style
One real snippet from the repo that shows the style.

## Testing strategy
Framework, where tests go, which level for which concern.

## Boundaries
- Always: run tests before commit, validate inputs, ...
- Ask first: schema changes, new dependencies, CI config, ...
- Never: commit secrets, edit vendor dirs, delete failing tests, ...

## Success criteria
Specific, testable conditions.

## Alternatives considered
Alternative A: what it is, why rejected (specific reason, not "simpler"). A spec that proposes one path with no rejected alternative is not finished.

## Decisions
- [decision] (settled: chosen over [alternative] because [reason])

## Non-goals / deferred
Ideas cut from this version. One line each: what, and why.

## Open questions
Anything that needs human input.
```

Save it as `SPEC.md` at the repo root (or under `spec/` if several exist). If the project already uses OpenSpec or another spec system, keep that format.

### 5. Builder check

Before asking for approval, dispatch a fresh subagent with no conversation history: "You are a software engineer handed this document and asked to plan the build. You cannot talk to the author. Read [path]. Report only the questions you would still need answered before you could plan this well: places where you'd have to guess and a wrong guess would matter. Rank them. Skip what the document leaves to the builder, what you could decide yourself, and wording nitpicks. If nothing important is left, say so."

Sort what comes back: already answered (point to the line), minor (decide it yourself and record it as your call), theirs (only the user can answer; add to Open questions).

### 6. Stop and get approval

Summarize the spec, list open questions, ask the human to approve or change it. **End the turn.** Planning and code start in a later turn after approval.

## Scope check for big requests

If one request bundles several independently testable capabilities (own consumers, own data, could ship separately), propose a ten-line capability map first:

```markdown
| Module | Responsibility | Depends on |
|---|---|---|
| identity | accounts, sessions | — |
| billing | plans, invoices | identity |
Build order: identity → billing
```

Get the map approved, then spec each module in dependency order as `spec/SPEC-<module>.md`.

## Delta specs for shipped features

A shipped spec describes what exists. A change to it gets its own small delta spec (`SPEC-<change>.md`): objective, current behavior, new behavior, success criteria including what must NOT change, boundary deltas. After the change ships, fold it into the original and mark the delta `Status: implemented`.

Mid-build ideas go under **Non-goals / deferred**, not into the current spec. Re-scoping happens between versions.

## Rationalizations

| Excuse | Reality |
|---|---|
| "Too simple for a spec" | Simple tasks need short specs, not no specs. Two lines of acceptance criteria is fine. |
| "I'll write it after" | That's documentation. The value is forcing clarity before code. |
| "One question at a time is more careful" | It is slower and loses the tree. Ask the whole unblocked frontier, with recommendations. |
| "Requirements will change anyway" | That's why the spec is a living document. Update it when decisions change. |
| "This idea is good, I'll add it now" | Mid-build scope growth is how V1 slips. Park it under deferred. |

## Red flags

- Writing code with no written requirements or acceptance criteria
- Writing the spec and starting the plan or code in the same turn
- Features appearing in the implementation that no spec mentions
- A single path proposed with no alternative considered
- A shipped spec hand-edited for a new change instead of a delta spec

## Verification

- [ ] Assumptions listed and confirmed; frontier questions answered, none silently assumed
- [ ] Success criteria specific and testable; journeys written as given/when/then
- [ ] At least one alternative considered and rejected for a stated reason
- [ ] Boundaries (Always / Ask first / Never) defined; deferred ideas captured
- [ ] Builder check run; its "theirs" questions are in Open questions
- [ ] The spec is saved in the repo and the human approved it in a later turn

## When invoked as /devkit:spec

First check whether `SPEC.md` (or `spec/`) already exists; that decides the flow.

**New spec** (none exists, or the request is unrelated): understand what the user wants. Ask about the objective and users, core features and acceptance criteria, stack and constraints, and boundaries (always / ask first / never), following Process steps 1-3; for a bundled request, do the Scope check for big requests first.

Write the spec (Process steps 4-6), keep it as short as the task allows, save it as `SPEC.md` (or `spec/SPEC-<module>.md`), summarize it with open questions, ask for approval, and **end the turn**. No planning or code in this turn.

**Delta spec** (a spec exists and this is a change to what it describes): don't edit the shipped spec. Write `SPEC-<change-slug>.md` covering only the change (see Delta specs for shipped features), then ask for approval and end the turn.

Arguments: $ARGUMENTS
