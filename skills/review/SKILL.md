---
name: review
description: Quality review of a change before merge, like the senior developer who gets paged when it breaks. Checks correctness, security, behavior under real load, missing tests, speed, and whether every line is needed, reading the connected code rather than just the diff, with every file in the change accounted for. Use for "review this", "code review", "review my PR", "review the last commit", "is this over-engineered", or before any merge.
license: MIT
---

# Review

Order of importance: correct, safe, holds under load, tested, fast, lean. Lean still matters: every extra line must be read, tested and fixed later. This is a report the user asked for, so give it in full. Lists findings, changes no code unless the user said "review and fix".

## 1. Understand first

- Review what the user names: uncommitted or staged changes, a branch, a PR, a commit, files. Nothing named: the uncommitted changes, or the last commit if there are none. For a multi-commit task, diff from the recorded base commit (`BASE..HEAD`), never `HEAD~1`, which silently drops every commit but the last.
- Read the spec or task if one exists. Know what the change is *supposed* to do. Grep `docs/solutions/` for learnings about the touched modules; a changed line that contradicts one is a finding.
- If the author (human, agent, or an implementer subagent) sent a report, treat it as unverified claims about the code. Design rationales ("kept it simple per YAGNI") are claims too. Verify against the diff.
- **Enumerate every changed file** (`git --no-pager diff --name-status`, plus untracked files) into a checklist. Every entry ends as `reviewed` or `skipped` with a reason. Never silently omit a file. For big changes, review in batches, but finish the list.
- Read the diff, then the code it touches: callers of every changed function, what it calls, its tests, the README. A change can break code it doesn't touch. When a signature, return value or behavior changes, grep every caller.
- Trace the real flow: where data comes in, what is stored, what goes out.
- Find the expected load (README, deploy config): one person running a script, or many users and processes at once. Judge scale against that and say which load you assumed.
- Review the tests first. They reveal intent and coverage.

## 2. Look for

1. **Bug:** wrong result, crash, missed edge case (empty, zero, last item, rounding, time zones), a caller broken by the change, a fix applied in one caller while the shared function stays broken.
2. **Risk:** security holes (injection, weak randomness, secrets, missing checks on input from users or other systems), data loss (errors swallowed, writes in the wrong order, no transaction).
3. **Scale:** fine for one user, wrong for many: check-then-write races, the same work done by every process, memory or lists that only grow, a query per item, O(n²) on big input, per-process state that must be shared.
4. **Missing test:** risky new logic (a branch, a parser, money, security, data writes, a bug fix) with no test that fails when it breaks. One good test, not coverage. When in doubt, check by experiment: invert one condition the change adds, run the suite, restore the file. A mutation that stays green is a finding.
5. **Speed:** big slowdowns are problems. Small wins are suggestions, unless this software counts every millisecond.
6. **Lean:** code that should not exist or should be smaller.
   - delete: dead code, unused options, speculative features
   - reuse: the repo already has this helper (name the path)
   - stdlib / native: the platform already does it; a new dependency for a few lines
   - yagni: abstraction with one implementation, config nobody sets
   - merge: near-copies that must change together
   - split: one function doing several unrelated jobs. Split by job, never by line count.
7. **Structure:** a new conditional bolted onto an unrelated flow; feature logic leaking into a shared module; a refactor that relocates complexity instead of removing it; a file pushed past a healthy size with no decomposition. Propose the move, not just the problem.
8. **Spec conformance** (when a spec or task exists): requirements asked for that are missing or partial; behavior in the diff nobody asked for (scope creep); requirements that look implemented but wrong. Quote the spec line for each. A finding that merely prefers an alternative the spec already settled is not a finding.

## 3. Check before you report

- Every finding needs a concrete case: "this input or situation leads to this wrong result". No case, no finding.
- Every Must-fix quotes the motivating line. "Field X doesn't exist on model Y": quote where X would be defined. "Race between A and B": quote both. Can't quote it: it is at most Should-fix.
- Re-read the lines and confirm: the caller exists, the value really can be empty, the code really is unused.
- Check callers, guards and tests that reach the changed code; drop a finding they rule out.
- Label a defect that already existed in the base separately from a regression this change introduces.
- A shortcut marked with a `shortcut:` comment that names its limit is a decision, not a finding, unless the expected load already crosses it.
- Propose the smallest fix that works. Prefer fixes that delete code. Never add layers, frameworks or config the problem doesn't need.
- No style taste, no "consider", no vague worries. Zero findings is a valid result; don't invent one.

## 4. Output

Plain language: short sentences, everyday words, explain a technical term the first time. The reader may never have seen this code.

Start with `What this change does:` in two or three sentences, and the load you assumed.

If the change alters behavior for users or callers (a removed option, a changed default, a new error), say so under `Behavior change:` even when it's intentional and has no defect: which workflow, before, after, where.

Then findings in three groups, skip empty groups:
- **Must fix:** bug, security, data loss, breaks at the expected load.
- **Should fix:** risky code without a test, real slowness, duplication, a function that mixes jobs, code that should not exist, structure that got worse.
- **Nice to have:** small speed-ups, shorter forms.

Number findings across all groups so the user can say "fix 2 and 5". Every finding has all four parts, each one or two short sentences:

```
2. **Orders land on the wrong day** (`billing/close_day.py:40-52`)
   - **What this is:** At midnight this job closes the day and bills all orders of that day.
   - **Problem:** It takes "today" from the server clock, which runs in UTC. An order placed
     at 00:30 in Berlin is billed on the day before.
   - **Fix:** Compute the day once in the shop's time zone. One line, nothing else changes.
   - **If we skip it:** Late orders show the wrong date and accounting fixes them by hand.
```

End with:
- `Coverage:` N of M files reviewed; list skipped files with reasons.
- `Verdict: Ship.` or `Verdict: fix 1 and 3 first.`
- `Lean: -N lines possible.` when lean findings exist.
- `Not checked:` one line, if something mattered and you could not check it.

Nothing found: `What this change does:`, then `Looks good. Ship.` and one line on what you checked.

## Review and fix

Only when the user asked: apply Must-fix items directly with the smallest change, describe Should-fix items that need a decision, leave Nice-to-have alone unless trivial. Re-run the tests after.

## Receiving a review

When you are the author and findings come back (from a human, a PR comment, or a reviewer subagent):

- Read all of them first. If any item is unclear, stop and ask before implementing anything; items may be related and partial understanding produces wrong fixes.
- Evaluate each one technically. Never "You're absolutely right!"; restate the requirement in technical terms and say what you'll do.
- For each finding: **fix** (valid; state the exact change), **contest** (inaccurate; cite a file and symbol, or a recorded decision, that the reviewer could read. "This was intentional" is not evidence), **escalate** (the evidence is outside what the reviewer could see; don't fix, hand it to the user), or **decline** (a nit; record it, don't fix it). Never contest a comprehension gap: if a fresh reader couldn't follow it, the code or doc is missing context.
- A reviewer suggesting "implement this properly": grep for actual usage first. Unused code gets a removal proposal, not a proper implementation.
- Implementation order: blocking → simple → complex, test after each. Reply in the thread of each comment, not as one top-level summary.

## Rationalizations

| Excuse | Reality |
|---|---|
| "Tests pass, so it's good" | Tests don't catch architecture, security, or scale problems. |
| "AI wrote it, probably fine" | AI code needs more scrutiny, not less. It's confident even when wrong. |
| "I'll skim the big files" | A skipped file is a blind spot. Mark it skipped with a reason, or read it. |
| "It's only a small addition" | Small diffs still bolt branches onto unrelated flows. Judge the structure. |
| "We'll clean it up later" | Later never comes. The review is the gate. |

## Red flags

- "LGTM" with no evidence of reading the callers
- Findings with no concrete case or no file:line
- A long list of nits burying one real bug
- Files silently missing from the coverage line
- A bug fix reviewed without its regression test

## When invoked as /devkit:review

Target: $ARGUMENTS

Accepts `staged`, `branch`, a commit, a PR link, or file paths. Add `fix` to apply Must-fix findings after the report, as in Review and fix above.

1. Enumerate every changed file into a checklist; each ends reviewed or skipped with a reason
2. Read the spec or task, then the tests, then the diff, then the callers and callees of everything changed; trace the data flow; note the expected load (section 1)
3. Look for bugs, risk, scale, missing tests, speed, lean, structure, spec conformance, in that order (section 2, Look for)
4. Confirm every finding with a concrete case and a re-read of the lines (section 3, Check before you report)
5. Report: `What this change does:`, `Behavior change:` if any, numbered findings grouped Must fix / Should fix / Nice to have with What this is / Problem / Fix / If we skip it, then `Coverage:`, `Verdict:`, `Lean:`, `Not checked:` (section 4, Output)

Change no code unless `fix` was given.
