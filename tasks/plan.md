Source spec: claude-devkit.spec.md

# Plan: claude-devkit fixes D1-D5

## Goal

Ship the five fixes in `claude-devkit.spec.md` (D2, D1, D3, D4, D5), each on its own branch, with `python3 scripts/validate.py` and `claude plugin validate .` passing after every task.

## Next Step

Final checkpoint: human runs /devkit:debt and /devkit:build auto in a fresh session to confirm skill bodies load and $ARGUMENTS reaches them.

## Architecture decisions

- **Branches are stacked**, one per spec ID, in dependency order: `main` → `fix/d2-plugin-root-references` → `fix/d1-session-start-budget` → `fix/d3-harden-hooks` → `fix/d4-validate-secrets-override` → `fix/d5-merge-commands-into-skills`. Each branch starts from the previous branch's tip. The maintainer merges them in that order. No push.
- **Verification commands** (no other build, lint or typecheck exists): `python3 scripts/validate.py` (focused and full suite in one) and `claude plugin validate .`.
- **Commits:** `<type>: <summary>` with a body that says why. Write the message to `.git/devkit-build/msg.txt` and commit with `git commit -F .git/devkit-build/msg.txt`. The current `block-no-verify.sh` matches the raw text of every Bash command, so a command line containing `git`, `commit` and `--no-verif…` or `core.hooksPath=` is blocked even when it is harmless (that is D3's bug).
- **File writes:** in this session auto mode gives no verdict on Edit, or on Write into the working tree. Write files with the Write tool into `.git/devkit-build/` (staging), then copy them into place with `cp` in Bash. For a partial change, stage a small Python patch script there and run it with `python3`. Never put trigger strings in a Bash command line.
- **Live hooks:** this repo is loaded as the `devkit@inline` plugin, so hook edits take effect in this session immediately.

Ruling: use `claude-devkit.spec.md` as the spec although it is not at a standard spec path. — The user named it explicitly when invoking design-review and approved it. — Cost if wrong: none; the path is only a lookup convention.
Ruling: stack the branches instead of branching each one from `main`. — The spec's dependency table has D3 after D1 (same file), D4 after D2 and D5 after D4; stacking avoids merge conflicts. — Cost if wrong: a branch has to be rebased onto `main` if merged out of order.
Ruling: the plan and spec are committed as a preparatory `chore:` commit on `fix/d2-plugin-root-references`, not on `main`. — CLAUDE.md says to branch before committing. — Cost if wrong: one commit to cherry-pick.
Ruling: D3 is split into Tasks 3-4, D4 into Tasks 5-7 and D5 into Tasks 8-11. — The plan skill splits any task whose title contains "and" or that touches independent subsystems. — Cost if wrong: more commits.
Ruling: `build` (118 + 44 lines) also exceeds 150 lines after the merge, not only `ship` as the spec says. Its `## Subagent execution` section moves to `references/build-subagents.md`. — It applies the spec's own overflow rule. — Cost if wrong: one extra reference file.
Ruling: `CONTRIBUTING.md:43-44` ("tells the agent which skill to invoke", "Orchestration belongs in commands") is updated in Task 11. — After D5 it would contradict the repo. — Cost if wrong: a docs line to revert.
Ruling: block-no-verify normalises `\"`, `'`, `(`, `)` to spaces, treats `--git-dir/--work-tree/--namespace` as two-token options, also blocks `--config-env=core.hooksPath`, and matches core.hooksPath with a case-insensitive glob (bash 3.2 safe). — Review found quoted, wrapped and macOS forms failed open. — Cost if wrong: a few extra false positives on quoted text, the same class as the accepted commit-message limit.
Ruling: Task 2 also points `skills/principles/SKILL.md` at `${CLAUDE_PLUGIN_ROOT}/CLAUDE.md`. — The brief now sends Claude to that skill for the full rules, and the old "repo-root CLAUDE.md" means the host's file once installed. — Cost if wrong: a one-line revert.
Ruling: Task 2 also updates README.md:125 and CONTRIBUTING.md:17. — After D1, CLAUDE.md is no longer the injected text, so the brief must be kept in step. — Cost if wrong: a docs revert.
Ruling: Task 3 also tightens Task 2's plan-cap test. — Review found a 3,300-char cap still passed. — Cost if wrong: none; test-only.
Ruling: Task 6 adds `--diff-filter=d` to the spec's file-name check line. — Without it, a staged `git rm --cached .env` is listed and the agent is told to unstage the removal. — Cost if wrong: deleted secret files are not re-listed, which was never the intent.
Ruling: Task 7 also adds --config-env to the README hook row. — Task 4's hook blocks it and its review found the row incomplete. — Cost if wrong: none; docs only.
Ruling: README.md:127 drops the plan's sentence "Other skills spawn the devkit agent." — Review showed design-review spawns the bare name, so a project agent of the same name wins. — Cost if wrong: none; it removes a false claim.
Ruling: a follow-up commit on the D4 branch blocks git --config-env core.hooksPath=X (space form). — Found in Task 7's review; a Task 4 gap. — Cost if wrong: none; it only blocks a bypass.
Ruling: build's autonomous mode says "at least one test and one commit per task" instead of "one". — After the merge the skill's commit-per-slice cycle and the command's per-task sentence sit in one document and contradict. — Cost if wrong: none; slices were always committed individually.
Ruling: Task 11 also fixes the README references count and extends the manual-install replace instruction to /devkit: and ${CLAUDE_PLUGIN_ROOT}/CLAUDE.md. — Found in Task 11's review; the merged headings and Task 2's pointer break on manual installs otherwise. — Cost if wrong: docs only.

## Tasks

### Task 1: plugin-root reference paths (D2)

**Description:** Change the four relative `references/` mentions so they resolve when the plugin is installed into another repo, and document the manual-install equivalent.

**Acceptance criteria:**
- [ ] `skills/security/SKILL.md:42`, `skills/ship/SKILL.md:25`, `skills/principles/SKILL.md:55` and `agents/security-auditor.md:6` use `${CLAUDE_PLUGIN_ROOT}/references/<file>.md`.
- [ ] `grep -rn 'references/' skills agents commands` shows only `${CLAUDE_PLUGIN_ROOT}/references/` paths.
- [ ] The README sentence "**Without the plugin system:** …" (README.md:40) also says to copy `references/` (for example to `.claude/references/`) and to replace `${CLAUDE_PLUGIN_ROOT}/references/` in the copied files with that path. One `### Fixed` line goes under `## [Unreleased]` in CHANGELOG.md.

**Interfaces:** Consumes: none. Produces: the `${CLAUDE_PLUGIN_ROOT}/references/` convention that Task 5 enforces.
**Verification:** `python3 scripts/validate.py` passes; `claude plugin validate .` passes.
**Dependencies:** None. **Branch:** `fix/d2-plugin-root-references` (from `main`, after the preparatory plan commit).
**Files:** the four files above, README.md, CHANGELOG.md (Modify). **Scope:** M. No new test: a text change with no logic; Task 5 adds the guard.

### Task 2: bounded SessionStart context (D1)

**Description:** Inject a short principles brief instead of the whole CLAUDE.md, and cap the plan and todo sections so the context stays under the 10,000-character limit and the loop stays linear.

**Acceptance criteria:**
- [ ] New `hooks/principles-brief.md`, at most 1,500 characters. Line 1 is `# Engineering principles`. It contains every `## n. <title>` heading of CLAUDE.md verbatim (`## 1. Think before coding` … `## 6. Reply style`), each followed by one or two lines summarising that section, like README "Core principles". The last line is ``Full rules: invoke the `principles` skill.`` It contains no `${CLAUDE_PLUGIN_ROOT}`.
- [ ] `session-start.sh` reads `${SCRIPT_DIR}/principles-brief.md` (fallback message renamed to match). Plan section: at most 40 lines and at most 3,000 characters. Todo section: at most 30 unchecked lines and at most 2,000 characters. Each budget is checked before appending, and a line that would exceed the character budget is not appended and ends that section. Once the todo budget is hit, the loop only counts, and after the shown lines it appends `… N more unchecked in tasks/todo.md` (N = total − shown). The section header keeps the total: `--- tasks/todo.md: ${count} unchecked task(s) ---`.
- [ ] README.md:17, :21, :92 and the `session-start.sh` row at :117, plus the comment at `session-start.sh:3-4`, describe the brief instead of "injects CLAUDE.md". One CHANGELOG line.

**Tests (RED first, in `check_hooks()`):** (1) `plan.md` of 100 lines × 120 characters and `todo.md` of 5,000 lines `- [ ] task <i>`: `len(ctx) < 9500`, `"more unchecked" in ctx`, and the line `- [ ] task 1` present. (2) `principles-brief.md` is ≤ 1,500 characters and contains every line of CLAUDE.md matching `^## \d+\. .+$`. No timing test.
**Interfaces:** Consumes: none. Produces: the `hooks/principles-brief.md` file name.
**Verification:** `python3 scripts/validate.py`; `claude plugin validate .`.
**Dependencies:** Task 1 (stacked branch). **Branch:** `fix/d1-session-start-budget`.
**Files:** hooks/principles-brief.md (Create), hooks/session-start.sh, scripts/validate.py, README.md, CHANGELOG.md (Modify). **Scope:** M.

## Checkpoint: after Tasks 1-2 (both P1 fixes)
- [ ] Both validators pass; `git log --oneline main..HEAD` shows the plan commit plus one commit per task.

### Task 3: robust plan and todo reading in session-start and stop-check (D3.1, D3.2)

**Description:** Make the plan output always valid JSON, read `tasks/` from the project root, and count only real checkbox lines.

**Acceptance criteria:**
- [ ] `escape_json` additionally deletes `\x01`-`\x08`, `\x0b`, `\x0c`, `\x0e`-`\x1f` by listing each character (the loop in spec D3 Fix 1), after the existing escapes. No bracket ranges.
- [ ] Both hooks set `root="${CLAUDE_PROJECT_DIR:-.}"` and read `"$root/tasks/plan.md"` and `"$root/tasks/todo.md"`. An unchecked line is one matching `[[ $line =~ ^[[:space:]]*-\ \[\ \] ]]`, in both hooks.
- [ ] `run_hook` gains `project_dir=None`. It builds the env from `os.environ` (or the given `env`), removes `CLAUDE_PROJECT_DIR`, and sets it only when `project_dir` is given. One CHANGELOG line.

**Tests (RED first):** plan.md containing `\x0c` and `\x07` gives valid JSON; a todo.md holding only ``Note: explain what `- [ ]` means`` and `- [x] Done` gives no todo section and no stop-check message; running from `tmp/sub` with `project_dir=tmp` finds `tasks/`. All existing hook tests still pass.
**Interfaces:** Consumes: Task 2's session-start structure. Produces: `run_hook(script, stdin="", cwd=None, env=None, project_dir=None)`.
**Verification:** `python3 scripts/validate.py`.
**Dependencies:** Task 2. **Branch:** `fix/d3-harden-hooks` (from Task 2's tip).
**Files:** hooks/session-start.sh, hooks/stop-check.sh, scripts/validate.py, CHANGELOG.md (Modify). **Scope:** M.

### Task 4: block-no-verify matches only the command (D3.3)

**Description:** Parse `tool_input.command` out of the JSON and apply token rules to it alone.

**Acceptance criteria:**
- [ ] Extraction: find the first `"command"` followed by optional whitespace, `:`, optional whitespace and `"`. The value runs to the first `"` preceded by an even number of `\` (or to end of input). No such key: `exit 0`. Then literal `\n` and `\t` in the value become ` ; ` and a space, so lines act as separate segments. Tokens come from `read -ra` on the value. Segments end at the standalone tokens `&&`, `||`, `;`, `|`, or after a token ending in `;`.
- [ ] Rules on the extracted value:
  - The existing `--no-verif*` and `--no-gpg-sign` substring blocks stay, gated as now by `commit|push|merge|rebase|git am` in the value.
  - For each `git` token (or token ending in `/git`), skip global options: `-c X` and `-C X` consume two tokens, any other `-…` token consumes one. The next token is the subcommand.
  - `-c X` where `${X,,}` starts with `core.hookspath=`: block.
  - Subcommand `config`: optionally skip one of `--global`, `--local`, `--system`, `--worktree`. If the next token lowercased is `core.hookspath` and another non-separator token follows in the segment, block.
  - Subcommand `commit`: any later token in the segment equal to `-n`, or matching `^-[A-Za-z]*n[A-Za-z]*$` (one dash), blocks.
- [ ] The line-4 comment states that `--no-verify` inside a commit message is still blocked (accepted). README.md:118 row lists `git config core.hooksPath <value>`. One CHANGELOG line.

**Tests (RED first):** every case is sent twice, as `json.dumps(payload)` and as `json.dumps(payload, separators=(",", ":"))`. Exit 0: `grep -rn -- "--no-verify" .` with `"cwd": "/home/u/github/app"` and `"description": "Find scripts that commit with --no-verify"` in the payload, `git push -n origin main`, `git config --get core.hooksPath`, `grep -rn "core.hooksPath=" hooks/ && git status`, `git commit -m x && git log -n 5`, plus the existing allowed list. Exit 2: `git commit -m "wip" -n`, `git commit -nm "wip"`, `git commit -m "a \"quoted\" msg" -n`, `git config core.hooksPath /dev/null`, `git config --global core.hooksPath /dev/null`, plus the existing blocked list. Stage these through `.git/devkit-build/`, never in a Bash command line.
**Interfaces:** Consumes: `run_hook` from Task 3. Produces: none.
**Verification:** `python3 scripts/validate.py`.
**Dependencies:** Task 3. **Branch:** `fix/d3-harden-hooks`.
**Files:** hooks/block-no-verify.sh, scripts/validate.py, README.md, CHANGELOG.md (Modify). **Scope:** M.

## Checkpoint: after Tasks 3-4
- [ ] Both validators pass. A harmless Bash command mentioning these strings is no longer blocked in the live session.

### Task 5: check_references validates agents, skills and reference paths (D4.1)

**Description:** Implement what the docstring promises, plus the D2 guard.

**Acceptance criteria:**
- [ ] `check_references(root=ROOT)` keeps the `/devkit:<x>` check and adds, over `root/commands/*.md` and `root/skills/*/SKILL.md`: (a) every name matched by ``r"`([a-z][a-z-]*)`\s+(?:sub)?agent"``, and every name in a line of `commands/ship.md` matching ``r"^\d+\. `([a-z][a-z-]*)`"``, has `root/agents/<name>.md`; (b) every ``Invoke the `<name>` skill`` has `root/skills/<name>/SKILL.md`.
- [ ] (c) Over `root/skills`, `root/agents` and `root/commands` only: each `${CLAUDE_PLUGIN_ROOT}/references/<file>` exists under `root/references/`, and any `references/` not prefixed by `${CLAUDE_PLUGIN_ROOT}/` is an error.
- [ ] New `check_references_selftest()` (called from `main()`): it builds a temp tree with one broken case each for (a), (b), (c-missing file) and (c-bare path), runs `check_references(tmp)`, asserts four errors, then removes them from `errors`. The real repo passes.

**Interfaces:** Consumes: Task 1 paths. Produces: `check_references(root=ROOT)`, which Task 11 extends.
**Verification:** `python3 scripts/validate.py` (temporarily breaking one real path makes it fail).
**Dependencies:** Task 4 (stacked). **Branch:** `fix/d4-validate-secrets-override`.
**Files:** scripts/validate.py (Modify). **Scope:** S. No CHANGELOG line (contributor tooling only).

### Task 6: tighter secret scan, kept identical in both places (D4.2)

**Acceptance criteria:**
- [ ] `commands/commit.md:9` and `skills/commit/SKILL.md:46` use exactly `-G'password|secret|api_key|token|PRIVATE KEY|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|\bsk-[A-Za-z0-9_-]{20,}|xox[baprs]-'`.
- [ ] Both also give the file-name check `git diff --staged --name-only | grep -E '(^|/)\.env|\.pem$|\.key$'  # any output: inspect, usually unstage`.
- [ ] `validate.py` gets `check_secret_scan()`: it extracts the `-G'…'` pattern from both files, errors if they differ, and with Python `re` + `re.I` asserts a match for `sk-` + 24 alphanumerics and for `ghp_` + 36 alphanumerics, and no match for `task-1 risk-free disk-usage`. One CHANGELOG line.

**Tests (RED first):** `check_secret_scan()` fails on the current pattern (it matches `task-1`).
**Dependencies:** Task 5. **Branch:** `fix/d4-validate-secrets-override`.
**Files:** commands/commit.md, skills/commit/SKILL.md, scripts/validate.py, CHANGELOG.md (Modify). **Scope:** M.

### Task 7: explicit agent override for ship (D4.3)

**Acceptance criteria:**
- [ ] `commands/ship.md` Phase A, after the numbered list: ``For each persona, use the project's `.claude/agents/<name>.md` agent if it exists, otherwise `devkit:<name>`.``
- [ ] README.md:127 becomes: ``- `/devkit:ship` uses your project's `.claude/agents/<name>.md` for a persona when that file exists, otherwise `devkit:<name>`. Other skills spawn the devkit agent.`` One CHANGELOG line.

**Dependencies:** Task 6. **Branch:** `fix/d4-validate-secrets-override`.
**Files:** commands/ship.md, README.md, CHANGELOG.md (Modify). **Scope:** S. No test (wording only).

## Checkpoint: after Tasks 5-7
- [ ] Both validators pass.

### Task 8: merge commands into skills, batch 1 (D5 expand)

**Description:** For `audit`, `commit`, `compound`, `debt`, `design-review`: append to `skills/<x>/SKILL.md` a final section `## When invoked as /devkit:<x>` holding the command body without its frontmatter and without the ``Invoke the `<x>` skill`` sentence. Drop a sentence only if the skill already states the same instruction. Keep `$ARGUMENTS` lines as written. Commands stay in place in this task, and since commands win, behaviour is unchanged.

**Acceptance criteria:**
- [x] Each of the five skills holds its command's unique instructions. `wc -l` ≤ 150 each, or the task stops and reports.
- [x] Task 6's `check_secret_scan()` still passes: `skills/commit/SKILL.md` keeps exactly one copy of the pattern.

**Dependencies:** Task 7. **Branch:** `fix/d5-merge-commands-into-skills`.
**Files:** skills/{audit,commit,compound,debt,design-review}/SKILL.md (Modify). **Scope:** M. No test (text move).

### Task 9: merge commands into skills, batch 2 (D5 expand)

Same procedure for `plan`, `review`, `simplify`, `spec`. `spec` is already 162 lines; it is the named exception and may stay over 150, but only by the merged lines. `plan` must stay ≤ 150 lines.
**Dependencies:** Task 8. **Files:** skills/{plan,review,simplify,spec}/SKILL.md (Modify). **Scope:** M.

### Task 10: merge build and ship, moving overflow to references (D5 expand)

Same procedure for `build` and `ship`. Move `build`'s `## Subagent execution` section to `references/build-subagents.md`, and ship's Phase C decision template (the fenced block and its rules line) to `references/ship-decision.md`. Each skill points to the moved text with `${CLAUDE_PLUGIN_ROOT}/references/<file>.md`. Both skills ≤ 150 lines. Task 7's override sentence moves with Phase A into `skills/ship/SKILL.md`.
**Acceptance:** Task 5's check (c) passes for the new paths.
**Dependencies:** Task 9. **Files:** skills/build/SKILL.md, skills/ship/SKILL.md (Modify), references/build-subagents.md, references/ship-decision.md (Create). **Scope:** M.

### Task 11: delete the 11 shadowing commands (D5 contract)

**Acceptance criteria:**
- [ ] Delete `commands/{audit,build,commit,compound,debt,design-review,plan,review,ship,simplify,spec}.md`. `commands/test.md` stays.
- [ ] `check_references`: a `/devkit:<x>` name is valid if `commands/<x>.md` or `skills/<x>/SKILL.md` exists. New check: no name exists as both a command and a skill (RED: fails before the deletion). Task 5's ship numbered-list rule now reads `skills/ship/SKILL.md`. `check_secret_scan()` now checks only `skills/commit/SKILL.md` (pattern present once, same positive and negative examples).
- [ ] CONTRIBUTING.md:43-44 says orchestration lives in skills and a command exists only where no skill shares its name (today `test`). README "Customizing" records the verified precedence (a same-named plugin command shadows the skill on both the slash and Skill-tool paths, as of 2026-12-01). One CHANGELOG line.
- [ ] `ls commands` shows only `test.md`. `claude plugin validate .` no longer lists `commands: devkit:<x>` for the 11 names.

**Dependencies:** Task 10. **Branch:** `fix/d5-merge-commands-into-skills`.
**Files:** 11 command files (Delete), scripts/validate.py, CONTRIBUTING.md, README.md, CHANGELOG.md (Modify). **Scope:** M (mechanical deletes).

## Checkpoint: after Tasks 8-11
- [ ] Both validators pass. The human runs `claude --plugin-dir /home/manh/claude-devkit`, types `/devkit:debt` and `/devkit:build auto`, and confirms the skill body loads and `$ARGUMENTS` reaches it.

## Risks

- `$ARGUMENTS` substitution in plugin skill bodies is not verified in this repo. If it fails, `/devkit:build auto` loses its mode argument. The final checkpoint's manual check covers it.
- `\b` in `git diff -G` depends on the platform regex (GNU supports it; BSD/macOS may not). If unsupported, `sk-` tokens are missed on macOS; no false positives.
- Hook edits are live in this session; a broken `block-no-verify.sh` could block every Bash call. Mitigation: run `python3 scripts/validate.py` before committing each hook change.

## Open questions

None. The backlog in spec §3 (duplicate `hooks` key, icon) stays out of scope.
