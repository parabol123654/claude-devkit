---
name: audit
description: Quality audit of a whole repo or folder, ranked by what to fix first: bugs, security holes, what breaks under real load, risky code without tests, slow paths, and what to delete, merge or split. One-shot report, changes nothing. Use for "audit this codebase", "review the whole repo", "I just inherited this", "find bloat", "what can I delete".
license: MIT
---

# Audit

Audit like the senior developer who just inherited the repo and will be paged when it breaks. Same checks as the `review` skill, applied to the whole codebase and ranked. One-shot report, changes no code.

## 1. Map first

- Audit what the user names: a folder, a package, or the whole repo. Nothing named: the whole repo.
- Read the README, deploy and build config, dependency list, entry points (main, routes, handlers, jobs, CLI commands) and the tests.
- Find the expected load: one person running a script, or many users and processes at once. Say which load you assumed.
- Trace the main flows end to end: input from users, money, auth, data writes, background jobs, anything shared between processes. Read those paths fully.
- Big repo: go deep where a mistake costs the most, not file by file. Say which parts you did not read.

## 2. Look for

1. **Bug:** wrong result, crash, missed edge case, callers that disagree with what a function returns, the same rule applied differently in two places.
2. **Risk:** injection, weak randomness, secrets in code, missing checks on external input, swallowed errors, writes in the wrong order, no transaction.
3. **Scale:** check-then-write races, the same work done by every process, memory that only grows, a query per item, O(n²) on big input, per-process state that must be shared.
4. **Missing test:** risky logic (branch, parser, money, security, data writes) with no test that fails when it breaks.
5. **Speed:** big slowdowns are problems; small wins are suggestions.
6. **Lean:** dead code, unused flags and config, two helpers doing the same thing, a dependency the stdlib replaces, interfaces with one implementation, factories with one product, pass-through wrappers, near-copies to merge, functions doing several unrelated jobs to split (by job, never by line count).
7. **No guardrail:** a repo with no pre-commit hook and no CI job running its lint, typecheck and test command is itself a finding.
8. **Drift from the spec or docs** (when they exist): features the docs promise that are missing, data models documented one way and implemented another, logic shortcuts the design forbids, architecture that diverged. Report it; don't rewrite the docs.

## 3. Check before you report

- Every finding needs a concrete case. No case, no finding.
- Before calling code unused, grep the whole tree including tests, fixtures, config, and string or dynamic references.
- A `shortcut:` comment naming its limit is a decision, not a finding, unless the expected load already crosses it.
- Propose the smallest fix. Prefer fixes that delete code.
- No style taste, no vague worries.

## 4. Output

Plain language, short sentences, explain terms on first use.

Start with `What this repo does:` in two or three sentences and the load you assumed.

Findings in three groups, most important first, skip empty groups: **Must fix** (bug, security, data loss, breaks at expected load), **Should fix** (untested risky code, real slowness, duplication, mixed jobs, code that should not exist), **Nice to have**.

Number findings across groups. At most 20; say how many smaller ones you left out. Each finding has four parts, as in the `review` skill: title with `file:lines`, **What this is**, **Problem**, **Fix**, **If we skip it**.

End with:
- `Verdict:` one line: healthy, or what to fix first.
- `Lean: -N lines, -M dependencies possible.` when lean findings exist.
- `Not checked:` the parts you did not read or could not run.

Nothing found: `What this repo does:`, then `Healthy. Nothing to fix.` and one line on what you checked.

## When invoked as /devkit:audit

Scope: $ARGUMENTS
