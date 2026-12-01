---
description: Review the working tree, split it into atomic commits with messages that explain why, run pre-commit checks, commit.
---

Invoke the `commit` skill.

1. `git status` and `git diff` to see everything pending. Never stage with `git add -A` blindly.
2. Group changes into atomic commits: one logical thing each; refactor apart from feature; formatting apart from behavior.
3. For each group: check the staged diff for secrets (`git diff --staged -i -G'password|secret|api_key|token' --name-only`), run the repo's tests, lint and typecheck, then commit with `<type>: <imperative summary>` and a body that explains why. Follow the project's attribution policy for trailers.
4. End with the change summary: changes made, things intentionally not touched, concerns.

Don't push unless asked. $ARGUMENTS
