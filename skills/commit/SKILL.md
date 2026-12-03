---
name: commit
description: Git discipline for every change: atomic commits with messages that explain why, short-lived branches, pre-commit hygiene, and a change summary that shows scope discipline. Use when committing, branching, splitting a messy working tree into clean commits, opening a PR, writing a commit message or changelog entry, or choosing a version bump.
license: MIT
---

# Commit

Commits are save points, branches are sandboxes, history is documentation. With an agent generating code fast, disciplined version control is what keeps changes reviewable and reversible.

## Principles

1. **Commit early, commit often.** Each verified slice gets its own commit. `Implement → test → verify → commit → next`. Never accumulate large uncommitted changes.
2. **Atomic commits.** One logical thing per commit. Not "add feature, fix sidebar, update deps, refactor utils".
3. **Keep concerns separate.** Formatting apart from behavior. Refactor apart from feature. Each is its own commit, ideally its own PR. A variable rename inside a feature commit is fine at reviewer discretion.
4. **Size it.** ~100 changed lines is easy to review and revert. ~300 is acceptable for one logical change. ~1000 means split (stack sequential commits, split by file group, or by vertical slice).
5. **Trunk-based by default.** `main` always deployable. Feature branches merge within 1-3 days. Long-lived branches are hidden cost; prefer feature flags for incomplete work. Adapt to the team's model if it differs; the commit discipline matters more than the branching strategy.

## Message format

```
<type>: <short imperative description>

<optional body: why, not what. Context, decisions, tradeoffs the diff doesn't show.>
```

Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`.

First line: imperative, standalone, searchable. "Delete the FizzBuzz RPC", not "Deleting..." and not "fix", "update", "misc", "Phase 1". Follow the project's attribution policy for co-author trailers.

```
feat: add email validation to registration endpoint

Prevents malformed addresses from reaching the database. Uses the Zod
schema already used in auth.ts, so validation stays consistent.
```

## Branch naming

`feature/<short-desc>`, `fix/<short-desc>`, `refactor/<short-desc>`, `chore/<short-desc>`. Delete after merge. For parallel agent work, use `git worktree add ../project-<name> <branch>` so each stream has its own directory.

## Pre-commit hygiene

```bash
git diff --staged                                                   # read what you're about to commit
git diff --staged -i -G'password|secret|api_key|token|PRIVATE KEY|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|\bsk-[A-Za-z0-9_-]{20,}|xox[baprs]-' --name-only  # any output: inspect those files
git diff --staged --name-only --diff-filter=d | grep -E '(^|/)\.env|\.pem$|\.key$'  # any output: inspect, usually unstage
<repo's test command>; <repo's lint command>; <repo's typecheck>
```

Stage only the files the change touched. No `git add -A` on a tree with unrelated edits. Never bypass hooks (`--no-verify`, `--no-gpg-sign`, `-c core.hooksPath=`); if a hook fails, fix the cause. Push with `--force-with-lease`, never `--force`, and only on your own branch; rebase only commits that were never pushed.

**Recovery.** Before any risky history operation, `git branch backup-<name>`; if it goes wrong, `git reset --hard backup-<name>`. Mid-operation: `git rebase --abort`, `git merge --abort`, `git cherry-pick --abort`, `git bisect reset`. Undo the last commit but keep the work: `git reset --soft HEAD^`. Restore one file from a commit: `git restore --source=<sha> <path>`. Lost commits: `git reflog`. Don't commit build output, `.env*`, IDE config, or `node_modules`; make sure `.gitignore` covers them. Commit generated files only when the project expects them (lockfiles, migrations).

## Change summary

After any modification, report scope:

```
CHANGES MADE:
- src/routes/tasks.ts: validation middleware on POST
- src/lib/validation.ts: TaskCreateSchema

THINGS I DIDN'T TOUCH (intentionally):
- src/routes/auth.ts: same validation gap, out of scope

POTENTIAL CONCERNS:
- Schema rejects extra fields. Confirm this is desired.
```

The "didn't touch" section proves scope discipline and catches wrong assumptions early.

## Pull requests

Title like a commit first line. Keep the PR to one change; a refactor plus a feature is two PRs. Body:

```markdown
## Why
One paragraph, link the spec or task.

## What changed
The smallest description that lets a reviewer navigate the diff.

## Evidence
Screenshots or recordings for anything visual. Otherwise the exact test that failed before and passes now, with its output. "Tests pass" is not evidence.

## Merge danger
Door: one-way | two-way   (two-way = cheap to roll back with a revert; one-way = destructive migration, data format, public contract, money)
Blast radius: one phrase (this endpoint | the billing module | every caller of X)
Known shortcomings: ...
```

## Versioning and changelog (anything with consumers)

`MAJOR.MINOR.PATCH`: breaking → major, additive → minor, fix → patch. Unsure if it's breaking? Assume it is. Tag releases (`git tag -a v1.4.0 -m "Release 1.4.0"`) and derive the version from the tag. The changelog is for consumers, grouped `Added / Changed / Fixed / Deprecated / Removed / Security`, written with the change, not reconstructed at release time.

## Rationalizations

| Excuse | Reality |
|---|---|
| "I'll commit when the feature is done" | One giant commit can't be reviewed, bisected or reverted. |
| "The message doesn't matter" | Messages are the documentation future you and future agents read. |
| "I'll squash it later" | Squashing destroys the narrative. Make clean commits from the start. |
| "I'll split it later" | Split before submitting. Large changes are riskier to review and revert. |
| "Just bump the patch" | Check what consumers can observe. A behavior change they relied on is a major. |

## Red flags

- Large uncommitted changes piling up
- Messages like "fix", "wip", "update"
- Formatting mixed with behavior; refactor mixed with feature
- `.env`, build output, or secrets in the diff
- Force-pushing to shared branches
- A breaking change shipped as a minor or patch

## Verification

- [ ] Commit does one logical thing; message explains why and uses a type prefix
- [ ] Tests, lint, typecheck pass before committing
- [ ] No secrets in the diff; only intended files staged
- [ ] Change summary given, including what was intentionally not touched

## When invoked as /devkit:commit

1. `git status` and `git diff` to see everything pending. Never stage with `git add -A` blindly.
2. Group changes into atomic commits: one logical thing each; refactor apart from feature; formatting apart from behavior.
3. For each group: run the checks in Pre-commit hygiene above (secret scan, secret files, tests, lint, typecheck), then commit with `<type>: <imperative summary>` and a body that explains why.
4. End with the change summary: changes made, things intentionally not touched, concerns.

Don't push unless asked. $ARGUMENTS
