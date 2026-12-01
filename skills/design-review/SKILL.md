---
name: design-review
description: Independent review of a spec or plan before any code is written, by a fresh reader with no conversation history. Checks that a stranger can paraphrase it, that alternatives were considered, that no design decision is left to the implementer, and that nothing contradicts the actual code. Use after /devkit:spec or /devkit:plan and before /devkit:build, or when asked "review this design", "review the spec", "is this plan ready".
license: MIT
---

# Design review

Code review catches bugs in code. This catches them in the document that produces the code, where they are ten times cheaper. The reviewer is a fresh subagent that sees only the document and the files it links, never the conversation that wrote it.

## 1. Dispatch

Spawn the `design-reviewer` agent (or a general subagent with its prompt) with: the document path, read-only access to the repo, and no chat history. If the document has both a feature part and an implementation plan part (`SPEC.md` and `tasks/plan.md`, or a `## Implementation plan` heading), review the feature part against the spec rubric and the plan part against the readiness rubric.

## 2. Rubric

**Comprehension (paraphrase first).** In your own words, 2-5 sentences each: what this proposes, and how the existing system works per this document. A section you cannot paraphrase is a Blocker. A wrong paraphrase is a finding. A list of undefined terms does not find a document whose parts don't connect; the paraphrase does.

**Feature part:**
- Objective vs means: if the implementation changed, would the objective still be the goal? If not, it's a means dressed as a goal.
- Alternatives: at least one viable alternative rejected for a specific, documented reason. A single path with no rejection is Major. A rejection attributed to a maintainer without a link is Major.
- Success criteria testable; journeys as given/when/then; non-goals stated.
- Every caveat names a concrete decision a reader must make, or it is noise: drop, calibrate, relocate or keep.

**Plan part:**
- Zero decisions left to the implementer: no "choose a schema", "pick a library", "handle edge cases appropriately". Each is Major.
- Files listed with Create/Modify/Delete; interfaces between tasks named with signatures; task names consistent across tasks.
- Proportion: a plan several times longer than its spec is a transcript, not a plan.

**Against the code (read-only):**
- A statement about the existing system that contradicts the code is a Blocker: every later reader inherits the false claim. Quote the code.
- Proposed new files are not findings. Missing Create/Modify/Delete marks are one Major, reported once.

**Altitude:** anything that violates the smallest-complete-change ladder in `CLAUDE.md` (a mechanism nobody asked for, a dependency for a few lines, a new layer) is Major with the smaller option named.

## 3. Report

```
# Design review: <path>
Reviewer status: comprehension ✓ | feature ✓ | plan ✓ | code check ✓ (or "not run: reason")

## Paraphrase
What this proposes: ...
How the existing system works, per this document: ...

## Findings (Blocker → Major → Nit, numbered)
1. **<title>** — Blocker | Major | Nit
   - Where: section / line
   - Discrepancy: what the document says vs what is true or missing
   - Fix: the smallest textual change
```

Zero findings is valid: "Ready. Paraphrase above."

## 4. Author triage

The author (the main session) handles each finding: **fix** (propose the exact replacement text), **contest** (cite a file and symbol, or a recorded decision, that the reviewer could have read; "this was intentional" is not evidence), **escalate** (the evidence is outside what the reviewer could see; the user decides), **decline** (a Nit; record it). Never contest a comprehension gap and never change a severity: you wrote the document under review.

Apply the fixes, then ask the user to approve the revised document. Blockers unresolved means no `build`.

## When invoked as /devkit:design-review

Documents: $ARGUMENTS (default: `SPEC.md` and `tasks/plan.md`, whichever exist).

1. Spawn the `design-reviewer` agent with the document path(s), read-only repo access, and no conversation history. Wait for its report; you own collecting it.
2. Triage each finding as in Author triage above, apply the fixes, show the user the findings and what you did with each, and ask for approval of the revised document.
