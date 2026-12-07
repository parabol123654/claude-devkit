# Changelog

All notable changes to this project are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- `first-principles` skill: separates facts and user decisions from assumptions and conventions, checks each assumption, and rebuilds two or three approaches from what is left. The `debug` skill's third attempt and the `principles` routing point to it.

## [1.3.1] - 2026-12-07

### Added
- Plugin icon (`.claude-plugin/icon.png`) for the plugin directory listing.
- `SECURITY.md` and `CODE_OF_CONDUCT.md`.

### Fixed
- The block-no-verify hook now runs in time linear in the command's length on bash 3.2, the version macOS ships. Before, an 11 KB command took 11 seconds, past the hook's 5-second timeout, and a 300 KB one took more than 10 minutes.

## [1.3.0] - 2026-12-03

### Fixed
- Skills and agents now find `references/` when the plugin is installed into another repo, via `${CLAUDE_PLUGIN_ROOT}/references/`.
- The SessionStart hook injects a short principles brief and caps the plan and todo sections, so its context stays under the 10,000-character limit and a large `todo.md` no longer times it out.
- The SessionStart and Stop hooks read `tasks/` from `CLAUDE_PROJECT_DIR`, count only lines that start with `- [ ]`, and strip control characters so the plan output is always valid JSON.
- The block-no-verify hook inspects only the Bash command, not the cwd or description, so harmless commands that mention `--no-verify` or `core.hooksPath` run. It now also blocks `git commit -nm`, a trailing `-n`, and `git config core.hooksPath <value>`.
- The commit secret scan also catches private keys and AWS, GitHub, OpenAI-style `sk-` and Slack tokens without flagging words like `task-1`, flags staged `.env`, `.pem` and `.key` files, and `validate.py` checks the pattern in the commit skill.
- `/devkit:ship` now says how a project agent replaces a devkit persona: it uses `.claude/agents/<name>.md` when that file exists, otherwise `devkit:<name>`. The README no longer claims a same-named file overrides devkit agents everywhere, and its hook row lists `--config-env=core.hooksPath`.
- The block-no-verify hook also blocks `git --config-env core.hooksPath=<var>`, the space-separated form git accepts.
- The skill bodies now load for `/devkit:<name>`: the 11 commands that shadowed a same-named skill are removed, their steps merged into the skills, and `validate.py` rejects a command that shares a skill's name.

## [1.2.0] - 2026-12-01

First public release.

### Added
- `CONTRIBUTING.md`, issue and pull request templates.
- `scripts/validate.py` and a GitHub Actions workflow: frontmatter, cross-references, manifest versions, the `AGENTS.md` copy, and hook behavior.
- `.gitattributes` forcing LF line endings, so the bash hooks work on Windows clones.
- Copyright and license notices for all adapted sources in `CREDITS.md`, and the Apache-2.0 text in `LICENSES/`.

### Changed
- README rewritten in English.

### Fixed
- `block-no-verify.sh` no longer blocks harmless commands such as `git config --get core.hooksPath` or `grep -- --no-verify`. It only inspects git commands that commit, push, merge or rebase.

## [1.1.0] - 2026-12-01

### Added
- `compound` skill and `/devkit:compound`: record a lesson as a check, a standard or a learning doc.
- `design-review` skill, `/devkit:design-review` and the `design-reviewer` agent.
- Hooks: plan recovery after `/clear` and compaction, a PreToolUse hook blocking `--no-verify`, and an advisory Stop hook.
- `/devkit:build auto subagents`, `Ruling:` lines for autonomous runs.
- Spec interview rounds and builder check; plan interfaces and the zero-decision rule; test honesty gates; ranked debugging hypotheses and a retry budget; spec conformance and receiving-review rules; incident and postmortem templates; a reply-style section in `CLAUDE.md`.

### Changed
- `session-start.sh` rewritten in pure bash; it no longer needs `jq` or Python.

## [1.0.0] - 2026-12-01

### Added
- Initial plugin: 12 skills, 10 commands, 3 agents, a SessionStart hook, the Definition of Done and a security checklist.

[Unreleased]: https://github.com/parabol123654/claude-devkit/compare/v1.3.1...HEAD
[1.3.1]: https://github.com/parabol123654/claude-devkit/releases/tag/v1.3.1
[1.3.0]: https://github.com/parabol123654/claude-devkit/releases/tag/v1.3.0
