---
name: compound
description: Captures one lesson after verified work corrected a wrong belief about how the system behaves, in the cheapest durable form (a check, a standard, or a learning doc) so the next task doesn't repeat it. Use after a bug fix, a surprising debugging session, a reverted approach, or a review finding that revealed a hidden rule. Not for work that went as planned.
license: MIT
---

# Compound

Each unit of work should make the next one easier. Most of that happens through good code and tests. This skill handles what those can't carry: a corrected belief, a measured fact, a rejected alternative.

## When to run

Only when verified work corrected a wrong belief: a bug whose cause surprised you, a fix that needed three attempts, an approach you reverted, a review finding that exposed an unwritten rule. Work that went as first planned produces nothing here. Completion, effort and diff size do not make a lesson eligible.

One lesson per run. Several lessons means several runs; batching leaks "Learning 3" numbering into documents and defeats dedup.

## 1. The counterfactual

> Without a record of this lesson, would a future engineer working from the current tree still be likely to repeat the mistake or redo substantial investigation?

If the current code, tests, checks, standards, comments or docs already make the mistake unlikely, stop. Write nothing. Say which file carries it.

## 2. The cheapest form that would stop the repeat

Try in order; take the first that holds.

1. **One owner, one way.** The mistake was possible because two ways to do the same thing exist. Consolidating is product work: report it to whoever owns that code. Don't do it here.
2. **A check.** A type, lint rule or test can detect the defect, runs where the repo already runs checks, and its failure says what to fix. Prefer tightening an existing rule or adding a test over a new tool. Keep it only after you've seen it pass on the current tree and fail on the defect's shape in a throwaway copy. The working tree never holds the defect.
3. **A standard.** An author must avoid it while writing and a reviewer can see it in a diff, and no check can hold it. Add one condition, a few sentences, to the project's coding standards file nearest the affected code, stated without volatile numbers or symbol names. Don't create a standards file if none exists; the learning carries it.
4. **A learning doc.** For reasoning the code, tests and standards can't carry: a measured fact, a rejected alternative with its reason, a platform quirk.

A check or standard that already states the lesson means the counterfactual failed: write nothing. After writing a check or standard, apply the counterfactual again; write a learning only for what would still be lost, and have it cite the check.

The sibling case, **retro**: friction with the environment rather than a solved problem (a missing nav pointer, a slow command, a rule that misfires). Classify it: mechanical (a banned API, an import shape, a file location) gets a deterministic check; a judgement call gets a standard. Removing or correcting something is nearly free; a new always-loaded instruction is paid for by every future session. Proposing nothing is a complete retro.

## 3. Writing a learning

Path: `docs/solutions/<area>/<slug>.md`. Before writing, grep existing docs' frontmatter for the same problem, root cause, solution, files or prevention. High overlap: update the existing doc and set `last_updated`; never create a twin, because twins drift.

```markdown
---
title: <what a future reader would search for>
module: <area or component>
date: <YYYY-MM-DD>
type: bug | knowledge
tags: [..]
applies_when: [..]          # knowledge only
retire_when: <the change outside the repo that would make this obsolete, and how to check>   # optional
---

# <title>

## Problem            (bug)   | ## Context          (knowledge)
## Symptoms           (bug)   | ## Guidance         (knowledge)
## What didn't work   (bug)   | ## Why this matters (knowledge)
## Solution           (bug)   | ## When to apply    (knowledge)
## Why this works
## Prevention         (the check or standard, or the one reported as recommended)
```

Grounding rules:
- Before asserting how code behaves (an enum value, a default, a limit), read the defining line in the current tree and cite it by file and symbol. Line numbers only when no name identifies the spot.
- Cite PR numbers, not bare commit SHAs; squash and rebase rewrite SHAs.
- "Fixed in X" requires the fix to be reachable from the current tree; otherwise say pending.
- Plain language, short. A learning a future reader won't finish is a learning they won't apply.

## 4. Consumption

The loop closes only if later work reads the store:
- `plan` step 1 and `review` step 1 grep `docs/solutions/` frontmatter for the modules touched, read only strong matches, and flag a learning that contradicts the current code rather than echoing it.
- Periodically, every doc gets a verdict: keep, update, consolidate, replace, or mark `status: stale` when it can't be verified. Don't delete what you can't check.

## Output

One of: "Nothing to record: <file> already carries it", the check or standard written (with the pass/fail evidence), the learning written (path), or the owner report. Then one line on what you did not verify. Don't commit; the caller commits it like any change.

## Rationalizations

| Excuse | Reality |
|---|---|
| "This was a big task, it deserves a doc" | Size isn't eligibility. Only a corrected belief that the tree can't carry is. |
| "A doc is easier than a lint rule" | A doc is read by whoever remembers to look. A check runs every time. |
| "I'll record all three lessons in one doc" | Three lessons, three runs. One doc per problem or dedup breaks. |
| "I'll describe the fix from memory" | Read the defining line in the current tree and cite it. Memory drifts; the tree doesn't. |

## When invoked as /devkit:compound

Lesson: $ARGUMENTS (the bug, surprise, or reverted approach; default: the most recent one in this session).
