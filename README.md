# claude-devkit

A lean engineering workflow for Claude Code: spec, plan, design review, test-driven build, debug, review, simplify, commit, ship, and capture what you learned.

It is a curated, condensed distillation of thirteen popular agent-skill repositories. Each skill keeps the concrete mechanics that change how the agent works, and drops the rest. Every skill is 50 to 140 lines, so loading one costs little context.

```
 /devkit:spec → /devkit:plan → /devkit:design-review → /devkit:build → /devkit:review → /devkit:simplify → /devkit:commit → /devkit:ship
  clarify,       ordered tasks,  fresh-context review    TDD, one slice    bugs, risk,      less code,         atomic commits    go/no-go with
  then stop      then stop       before any code         at a time         load, tests      same behavior      that say why      a rollback plan
```

## What's inside

| Part | Count | What it does |
|---|---|---|
| `CLAUDE.md` | 1 | The full principles: think before coding, smallest complete change, surgical edits, goal-driven execution, honest reporting, reply style. Every session gets a short brief of them |
| `skills/` | 15 | Workflows the agent loads on demand, triggered by their descriptions |
| `commands/` | 1 | `/devkit:test`; every other `/devkit:<name>` loads the skill of that name directly |
| `agents/` | 4 | Subagents for review fan-out: code reviewer, security auditor, test engineer, design reviewer |
| `hooks/` | 3 | Load a short principles brief and resume an active plan; block `git commit --no-verify`; remind about unfinished tasks |
| `references/` | 4 | Definition of Done, a security checklist, and the build-subagents and ship-decision steps |

## Install

**From GitHub, as a Claude Code plugin:**

```
/plugin marketplace add parabol123654/claude-devkit
/plugin install devkit@claude-devkit
```

Check the installed version with `claude plugin details devkit@claude-devkit`, and update with `claude plugin update devkit@claude-devkit`.

**From a local clone:**

```bash
git clone https://github.com/parabol123654/claude-devkit.git
claude --plugin-dir ./claude-devkit
```

**Without the plugin system:** copy `CLAUDE.md` into your project root (or `~/.claude/CLAUDE.md` for every project), `skills/*` into `.claude/skills/`, `commands/*` into `.claude/commands/`, `agents/*` into `.claude/agents/` and `references/` into `.claude/references/`, then, in the copied files, replace `${CLAUDE_PLUGIN_ROOT}/references/` with `.claude/references/`, `${CLAUDE_PLUGIN_ROOT}/CLAUDE.md` with `CLAUDE.md`, and `/devkit:` with `/`. Without the plugin namespace, the commands are `/spec`, `/plan` and so on.

**Other agents** (Cursor, Codex, Copilot, Windsurf): copy `AGENTS.md` into your project root. Agents that support the Agent Skills format can load `skills/` directly.

The hooks need `bash` 3.2 or later (3.2 is what macOS ships) and nothing else: no `jq`, no Python.

## Workflow

**A feature:** `spec → plan → design-review → build → review → simplify → commit → ship`.

**A bug fix:** the `debug` skill triggers on a failure, `/devkit:test` writes the reproduction test, then `review → commit`. If the cause surprised you, `/devkit:compound` records the lesson.

**Run a whole plan after one approval:** `/devkit:build auto`. Add `subagents` to give every task a fresh implementer and a fresh reviewer: `/devkit:build auto subagents`.

| Command | What it does |
|---|---|
| `/devkit:spec` | Interviews you in rounds, each question with a recommended answer. Lists assumptions, writes `SPEC.md`, runs a builder check, then stops for approval. A change to a shipped feature gets a delta spec. |
| `/devkit:plan` | Turns the spec into ordered vertical slices with acceptance criteria, interfaces between tasks and verification commands. Writes `tasks/plan.md` with a Next Step, and `tasks/todo.md`. |
| `/devkit:design-review` | A subagent with no chat history reviews the spec and plan: can it paraphrase them, were alternatives considered, is any design decision left to the implementer, does anything contradict the code. |
| `/devkit:build [auto] [subagents]` | Next task: failing test, minimum code, full suite, commit, evidence on the task line. `auto` runs the whole plan and records every judgment call as a `Ruling:`. |
| `/devkit:test` | TDD for a feature, or the prove-it pattern for a bug: reproduce first, then fix. |
| `/devkit:review [target] [fix]` | Reviews a diff, branch, commit or PR like the engineer who gets paged when it breaks. Every changed file is accounted for. Findings come as Must fix, Should fix, Nice to have. |
| `/devkit:audit [path]` | The same checks for a whole repository, ranked, at most 20 findings. |
| `/devkit:simplify [scope]` | Reduces complexity of recent code without changing behavior, running tests after each step. |
| `/devkit:commit` | Splits the working tree into atomic commits, checks for secrets, runs the checks, commits. Never pushes. |
| `/devkit:ship` | Runs the code reviewer, security auditor and test engineer in parallel on the same diff, then merges them into a go/no-go with a rollback plan. |
| `/devkit:compound` | After a surprise, records the lesson in its cheapest durable form: a check, a coding standard, or a learning doc in `docs/solutions/`. |
| `/devkit:debt [marker]` | Lists every `shortcut:` comment, so a deferred limit cannot silently become permanent. |

If a built-in command shares a name (such as `/review`), use the namespaced form `/devkit:review`.

## Skills

| Skill | Triggers on |
|---|---|
| `principles` | Choosing how to approach a task; complaints about over-engineering |
| `spec` | A new feature or project with no written requirements |
| `plan` | An approved spec that needs ordered tasks |
| `design-review` | A spec or plan that is written but not yet built |
| `build` | Implementing any feature, change or bug fix |
| `debug` | A failing test, a broken build, unexpected behavior |
| `review` | "Review this", or any change before merge |
| `audit` | "Audit the repo", or an inherited codebase |
| `simplify` | Working code that is heavier than it needs to be |
| `security` | Untrusted input, auth, secrets, uploads, LLM output, dependencies |
| `commit` | Committing, branching, PR descriptions, versioning |
| `ship` | A production deploy, a rollout, an incident |
| `compound` | A bug or surprise that corrected a wrong belief about the system |
| `debt` | "What shortcuts did we defer?" |
| `first-principles` | The usual solution is costly or keeps failing; a request arrives as a ready-made solution; "rethink this" |

## Core principles

The SessionStart hook injects a short brief of `CLAUDE.md` (`hooks/principles-brief.md`) into every session. In short:

1. **Think before coding.** State assumptions, present interpretations, push back with a concrete cost, stop when confused. Look facts up yourself; ask the user only for decisions.
2. **The smallest complete change.** Does it need to exist? Is it already in the codebase? Does the standard library do it? An installed dependency? One line? Only then write the minimum code. Never cut validation at trust boundaries, data-loss handling, security or accessibility.
3. **Surgical changes.** Before editing a file, state who imports it and what changes. Every changed line traces to the request.
4. **Goal-driven execution.** Turn tasks into checks that can fail. Fix a failing check in the code, never by loosening config or passing `--no-verify`. After two failed fixes, find the assumption both relied on.
5. **Report honestly.** End with what was skipped or not verified.
6. **Reply style.** Answer first, no preamble or recap, code and errors verbatim.

## Using it on your project

The `build` skill discovers how your repository builds and tests, but some stacks cannot be guessed. Put the commands in your project's own `CLAUDE.md`, for example:

```markdown
# Stack
- Odoo 20 Community, addons in ./addons
- Test: ./odoo-bin -d test_db -i <module> --test-enable --stop-after-init
- Every model needs a row in security/ir.model.access.csv
- Never edit core addons; extend with _inherit
```

## Hooks

| Hook | Event | What it does |
|---|---|---|
| `session-start.sh` | SessionStart (startup, resume, clear, compact) | Injects a short principles brief (`hooks/principles-brief.md`). If `tasks/plan.md` or `tasks/todo.md` exists, also injects the plan's first lines (up to 40 lines, 3,000 characters) and the unchecked tasks (up to 30 lines, 2,000 characters, plus a count of the rest), so work resumes after `/clear` or compaction. Plan text is labelled as data, not instructions. |
| `block-no-verify.sh` | PreToolUse on Bash | Blocks git commands that skip hooks: `--no-verify`, `--no-gpg-sign`, `commit -n`, `-c core.hooksPath=`, `--config-env=core.hooksPath`, `git config core.hooksPath <value>`. It reads only the Bash command and matches its text, so it stops mistakes, not deliberate evasion. |
| `stop-check.sh` | Stop | If `tasks/todo.md` has unchecked tasks, shows a reminder. It never blocks. |

To turn a hook off, delete its entry in `hooks/hooks.json`.

## Customizing

- Edit `CLAUDE.md` to change the always-on rules and update `hooks/principles-brief.md` to match, then `cp CLAUDE.md AGENTS.md`.
- A skill activates when its `description` matches the task. Edit the "Use when" part to change when it fires.
- `/devkit:ship` uses your project's `.claude/agents/<name>.md` for a persona when that file exists, otherwise `devkit:<name>`.
- A plugin command with the same name as a skill shadows the skill on both the slash and Skill-tool paths (verified 2026-12-01), so devkit keeps orchestration in skills and has a command only where no skill shares its name. `scripts/validate.py` fails on a same-named pair.

## Sources

claude-devkit adapts ideas and wording from:
[addyosmani/agent-skills](https://github.com/addyosmani/agent-skills),
[forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills),
[DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail),
[alibaba/open-code-review](https://github.com/alibaba/open-code-review),
[obra/superpowers](https://github.com/obra/superpowers),
[mattpocock/skills](https://github.com/mattpocock/skills),
[EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin),
[affaan-m/ECC](https://github.com/affaan-m/ECC),
[OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files),
[google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model),
[wshobson/agents](https://github.com/wshobson/agents),
[JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) and
[ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd).
[CREDITS.md](CREDITS.md) lists what came from each, with their copyright and license notices.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Run `python3 scripts/validate.py` before opening a pull request. Participation follows the [Code of Conduct](CODE_OF_CONDUCT.md). Report vulnerabilities privately, as [SECURITY.md](SECURITY.md) describes.

## License

[MIT](LICENSE). Adapted material keeps its upstream notices; see [CREDITS.md](CREDITS.md).
