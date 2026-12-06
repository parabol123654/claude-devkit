# Contributing to claude-devkit

Thanks for helping. This project stays useful by staying small, so the bar for new content is high and the bar for fixes is low.

## What makes a good change

- **Every line must change what the agent does.** If deleting a sentence would not change agent behavior, delete it. Skills are procedures, not essays.
- **Extend before you add.** Most ideas belong inside an existing skill. Open an issue with the "Skill proposal" template before creating a new `skills/<name>/` directory.
- **No duplication.** Say a rule once and reference it by skill name elsewhere. The one deliberate copy is `AGENTS.md`, which must equal `CLAUDE.md`.
- **Write the procedure, not a workaround.** A step that only exists because one model version gets something wrong belongs in an issue, not in a skill.
- **Concrete over general.** "Run the repo's focused test command" beats "make sure it works". A threshold, a template or a checklist beats advice.
- **English only**, in plain, short sentences.

## Layout

```
CLAUDE.md, AGENTS.md   full principles (AGENTS.md is a byte-for-byte copy); keep hooks/principles-brief.md in step
skills/<name>/SKILL.md one workflow per directory
commands/<name>.md     a slash command with no skill of the same name (today only test)
agents/<name>.md       subagent personas
hooks/                 hooks.json plus pure-bash scripts
references/            checklists shared by several skills
scripts/validate.py    repository checks, also run in CI
```

## Skill format

```yaml
---
name: <directory-name>
description: <What it does, third person>. Use when <trigger conditions>.
license: MIT
---
```

- `name` equals the directory name. `description` is at most 1024 characters and says both what and when. Do not summarize the steps in the description: the agent may follow the summary instead of the skill.
- Recommended sections: overview, when to use (and when not to), the process, rationalizations (excuse → reality), red flags, verification checklist.
- Keep a skill under about 150 lines. Move long reference material to `references/`.

## Commands, agents and hooks

- Orchestration lives in skills: `/devkit:<name>` loads `skills/<name>/SKILL.md` directly. Use `$ARGUMENTS` for user input.
- A command exists only where no skill shares its name (today `test`), because a same-named command shadows the skill. `scripts/validate.py` fails on a pair. A command has a `description` in its frontmatter.
- An agent's `name` equals its file name. Agents report; they do not call other agents.
- Hooks are pure bash with no external tools, because a hook can run with an empty `PATH`. A hook must exit 0 on any unexpected input, unless blocking is its whole purpose. Add test cases for a new or changed hook to `check_hooks()` in `scripts/validate.py`.

## Testing a change

```bash
python3 scripts/validate.py   # frontmatter, cross-references, manifests, hook behavior
claude plugin validate .      # Claude Code's own manifest checks
shellcheck hooks/*.sh         # hook lint
ruff check scripts/ && ruff format --check scripts/
claude --plugin-dir .         # try it in a real session
```

CI runs all of these except the last, plus `validate.py` under bash 3.2, the version macOS ships. A hook must stay linear in its input on bash 3.2, where each of these costs time proportional to the whole string or list every time it runs: a `${var//pattern/replacement}` match, `+=` onto a growing string, `${array[i]}`, and `$#`. Inside a loop over the input, any of them makes the hook quadratic.

For a behavior change, try the affected skill or command on a real repository and say in the pull request what you ran and what happened.

## Adapting material from other projects

Only adapt from projects whose license allows it. Add the project, its copyright line, its license and what you took to [CREDITS.md](CREDITS.md). If the license is Apache-2.0 and the project has a NOTICE file, carry over its relevant attribution. Never copy from a source without a license.

## Pull requests

- One change per pull request. A refactor and a new feature are two pull requests.
- Commit messages follow `<type>: <imperative summary>` with `feat`, `fix`, `docs`, `refactor`, `test` or `chore`.
- Add a line under `## Unreleased` in [CHANGELOG.md](CHANGELOG.md) for anything a user would notice.
- When a release changes behavior, bump `version` in both `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`.

## Security issues

Do not open a public issue for a vulnerability, for example a hook that can be made to run untrusted input. Report it through GitHub's private vulnerability reporting on this repository.
