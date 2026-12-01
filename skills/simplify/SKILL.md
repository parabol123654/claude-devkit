---
name: simplify
description: Reduces complexity of working code while preserving its exact behavior. Use when code works and tests pass but it is heavier, deeper, or less clear than it should be, when asked to simplify, clean up, or reduce nesting, or after a feature lands and the implementation needs a lean pass. Not for bug hunting; use review for that.
license: MIT
---

# Simplify

The goal is not fewer lines. It is code a new team member understands faster than the original. Behavior stays identical.

## When to use

- A feature works, tests pass, the implementation feels heavier than needed
- Review flagged readability or unnecessary complexity
- Deep nesting, long functions, unclear names, scattered duplicates

**Not for:** code you don't understand yet (read first), performance-critical code where the simpler form is measurably slower, code about to be rewritten, or code that is already clear.

## The five principles

1. **Preserve behavior exactly.** Same output for every input, same errors, same side effects and ordering. All existing tests pass without modification. Unsure? Don't make the change.
2. **Follow project conventions.** Read the repo's rules and neighboring code. Simplification that breaks consistency is churn.
3. **Clarity over cleverness.** Explicit beats compact when compact needs a mental pause. A 5-line if/else beats a 1-line nested ternary.
4. **Keep the balance.** Don't inline a helper that names a concept. Don't merge two simple functions into one complex one. Don't remove an abstraction that exists for testability.
5. **Scope to what changed.** Default to recently modified code. No drive-by refactors elsewhere unless asked.

## Process

### 1. Understand before touching (Chesterton's fence)

Before changing or removing anything: what is this code's responsibility, what calls it, what does it call, what are the edge cases, which tests define its behavior, why might it be written this way (check `git blame`)? If you can't answer, read more.

### 2. Find the opportunities

| Signal | Simplification |
|---|---|
| Nesting 3+ levels | Guard clauses, early returns, extracted helper |
| Function 50+ lines doing several jobs | Split by responsibility (never by line count) |
| Nested ternaries | if/else, switch, or a lookup table |
| Boolean flag parameters `f(true, false)` | Options object or separate functions |
| Same condition checked in several places | One named predicate |
| Generic names `data`, `result`, `tmp` | Names that say what it holds |
| Comments explaining *what* | Delete; keep comments explaining *why* |
| Same 5+ lines in several places | One shared function |
| Dead code, commented-out blocks | Remove after confirming it's unreachable (grep, including dynamic refs) |
| Wrapper that adds nothing, factory for one product, strategy with one strategy | Inline the direct call. The deletion test: imagine deleting the module; if complexity vanishes it was a pass-through, if it reappears across N callers it earned its keep |
| An interface or adapter with exactly one implementation | One adapter is a hypothetical seam; two is a real one. Remove the seam until something actually varies across it |
| Custom code the stdlib or an installed dependency already does | Use the platform |
| Redundant casts, `async` wrapper around a single `await` | Remove |

### 3. Apply incrementally

One simplification at a time. Run the tests after each. Pass → keep (commit or continue). Fail → revert that step and reconsider. Submit refactoring separately from feature or bug-fix work. Over ~500 lines, use automation (codemods, sed, AST tools), not hand edits.

### 4. Verify the whole

Is it genuinely easier to understand? Any new pattern inconsistent with the codebase? Is the diff clean and reviewable? If the "simplified" version is harder to read or review, revert. Not every attempt succeeds.

## Rationalizations

| Excuse | Reality |
|---|---|
| "Fewer lines is always simpler" | Simplicity is comprehension speed, not line count. |
| "I'll simplify this unrelated code too" | Noisy diffs and regressions in code you didn't mean to touch. Stay focused. |
| "The original author must have had a reason" | Maybe. Check blame. Often it's just residue of iteration under pressure. |
| "This abstraction might be useful later" | Unused now means complexity without value. Remove; re-add when needed. |
| "I'll refactor while adding the feature" | Two changes. Two commits, ideally two PRs. |

## Red flags

- Tests had to change to pass (you changed behavior)
- "Simplified" code is longer or harder to follow
- Error handling or validation removed "for cleanliness"
- Renames to your taste rather than project conventions
- Many simplifications batched in one untested commit

## Verification

- [ ] All existing tests pass unmodified; build and lint clean
- [ ] Each simplification is a small, reviewable change
- [ ] No error handling weakened; no behavior changed
- [ ] No unrelated code touched; no dead imports left behind
- [ ] A teammate would call it a net improvement

## When invoked as /devkit:simplify

Scope: $ARGUMENTS (default scope: recently changed code).

Finish with the before/after judgement (Process step 4) and a clean diff.
