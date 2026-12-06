#!/usr/bin/env python3
"""Repository checks for claude-devkit. Standard library only; needs bash for the hook tests.

Run from anywhere:  python3 scripts/validate.py
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASH = shutil.which("bash") or "/bin/bash"  # absolute, so hooks can run with an empty PATH
errors = []


def error(msg):
    errors.append(msg)


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        error(f"{path.relative_to(ROOT)}: missing YAML frontmatter")
        return {}
    fields = {}
    for line in m.group(1).splitlines():
        km = re.match(r"^([a-z_-]+):\s*(.*)$", line)
        if km:
            fields[km.group(1)] = km.group(2).strip()
    return fields


def check_skills():
    for skill in sorted((ROOT / "skills").iterdir()):
        md = skill / "SKILL.md"
        if not md.is_file():
            error(f"skills/{skill.name}: no SKILL.md")
            continue
        fm = frontmatter(md)
        if fm.get("name") != skill.name:
            error(f"skills/{skill.name}/SKILL.md: name must be '{skill.name}', got '{fm.get('name')}'")
        desc = fm.get("description", "")
        if not desc:
            error(f"skills/{skill.name}/SKILL.md: missing description")
        elif len(desc) > 1024:
            error(f"skills/{skill.name}/SKILL.md: description is {len(desc)} chars (max 1024)")
        elif "Use " not in desc:
            error(f"skills/{skill.name}/SKILL.md: description should say when to use it ('Use when ...')")


def check_commands_and_agents():
    for md in sorted((ROOT / "commands").glob("*.md")):
        if not frontmatter(md).get("description"):
            error(f"commands/{md.name}: missing description")
        # A same-named plugin command shadows the skill on both the slash and Skill-tool paths.
        if (ROOT / "skills" / md.stem / "SKILL.md").is_file():
            error(f"commands/{md.name}: shadows skills/{md.stem}/SKILL.md; keep the orchestration in the skill")
    for md in sorted((ROOT / "agents").glob("*.md")):
        fm = frontmatter(md)
        if fm.get("name") != md.stem:
            error(f"agents/{md.name}: name must be '{md.stem}'")
        if not fm.get("description"):
            error(f"agents/{md.name}: missing description")


def check_references(root=ROOT):
    """Every /devkit:<x> mentioned anywhere must be a command or a skill; every agent, skill and references/
    path named in commands, skills and agents must exist."""
    commands = {p.stem for p in (root / "commands").glob("*.md")}
    commands |= {p.parent.name for p in (root / "skills").glob("*/SKILL.md")}
    for path in root.rglob("*"):
        if path.is_dir() or ".git" in path.parts or path.suffix not in {".md", ".sh", ".json"}:
            continue
        for name in set(re.findall(r"/devkit:([a-z][a-z-]*)", path.read_text(encoding="utf-8"))):
            if name not in commands:
                error(
                    f"{path.relative_to(root)}: mentions /devkit:{name}, "
                    f"but neither commands/{name}.md nor skills/{name}/SKILL.md exists"
                )

    for path in sorted([*(root / "commands").glob("*.md"), *(root / "skills").glob("*/SKILL.md")]):
        rel, text = path.relative_to(root), path.read_text(encoding="utf-8")
        agents = set(re.findall(r"`(?:devkit:)?([a-z][a-z-]*)`\s+(?:sub)?agent", text))
        if "ship" in (path.stem, path.parent.name):
            agents |= set(re.findall(r"^\d+\. `([a-z][a-z-]*)`", text, re.MULTILINE))
        for name in sorted(agents):
            if not (root / "agents" / f"{name}.md").is_file():
                error(f"{rel}: names the `{name}` agent, but agents/{name}.md does not exist")
        for name in sorted(set(re.findall(r"Invoke the `([^`]+)` skill", text))):
            if not (root / "skills" / name / "SKILL.md").is_file():
                error(f"{rel}: invokes the `{name}` skill, but skills/{name}/SKILL.md does not exist")

    # A bare references/ path resolves against the host repo, not the plugin, once installed.
    for path in sorted(p for d in ("skills", "agents", "commands") for p in (root / d).rglob("*.md")):
        rel, text = path.relative_to(root), path.read_text(encoding="utf-8")
        for name in sorted(set(re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/references/([\w./-]*\w)", text))):
            if not (root / "references" / name).is_file():
                error(f"{rel}: points at references/{name}, which does not exist")
        if re.search(r"(?<!\$\{CLAUDE_PLUGIN_ROOT\}/)references/", text):
            error(f"{rel}: uses references/ without the ${{CLAUDE_PLUGIN_ROOT}}/ prefix")


def check_references_selftest():
    """check_references must catch one broken case of each kind in a throwaway tree."""
    before = len(errors)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for d in ("commands", "agents", "references/sub", "skills/s", "skills/ship"):
            (root / d).mkdir(parents=True)
        (root / "references" / "sub" / "ok.md").write_text("fine\n")
        (root / "commands" / "c.md").write_text(
            "Run the `ghost` subagent.\nSpawn the `devkit:spectre` agent.\nInvoke the `nope` skill.\n"
        )
        (root / "skills" / "ship" / "SKILL.md").write_text("1. `phantom` reviews the change.\n")
        (root / "skills" / "s" / "SKILL.md").write_text(
            "See `${CLAUDE_PLUGIN_ROOT}/references/missing.md` and `references/bare.md`.\n"
            "Read ${CLAUDE_PLUGIN_ROOT}/references/sub/ok.md.\n"  # valid: subfolder plus trailing period
            "Run /devkit:c, /devkit:s and /devkit:gone.\n"  # only gone is neither a command nor a skill
        )
        check_references(root)
    found = errors[before:]
    del errors[before:]
    if len(found) != 7:
        error(f"check_references selftest: expected 7 errors, got {len(found)}: {found}")


def check_secret_scan():
    """The commit skill's secret-scan pattern must appear once, catch real tokens and not flag ordinary words."""
    rel = "skills/commit/SKILL.md"
    found = re.findall(r"-G'([^']*)'", (ROOT / rel).read_text(encoding="utf-8"))
    if len(found) != 1:
        error(f"secret scan: need exactly one -G'...' pattern in {rel}, got {found}")
        return
    pattern = found[0]
    # git -G uses POSIX ERE: Python-only syntax would pass here and silently fail in git.
    if any(tok in pattern for tok in (r"\d", r"\s", r"\w", "(?")):
        error(r"secret scan: pattern uses \d, \s, \w or (?, which POSIX ERE (git -G) does not support")
    rx = re.compile(pattern, re.IGNORECASE)
    for sample in ("sk-" + "a1B2" * 6, "ghp_" + "a1B2c3" * 6):
        if not rx.search(sample):
            error(f"secret scan: pattern misses {sample[:6]}...")
    for sample in ("task-1 risk-free disk-usage", "desk-organizer-with-drawers-large"):
        if rx.search(sample):
            error(f"secret scan: pattern flags {sample!r}")


def check_manifests():
    data = {}
    for rel in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "hooks/hooks.json"):
        try:
            data[rel] = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            error(f"{rel}: {e}")
    plugin, market = data.get(".claude-plugin/plugin.json"), data.get(".claude-plugin/marketplace.json")
    if plugin and market:
        listed = {p.get("name"): p.get("version") for p in market.get("plugins", [])}
        if listed.get(plugin.get("name")) != plugin.get("version"):
            error("plugin.json and marketplace.json disagree on the plugin version")
    hooks = data.get("hooks/hooks.json", {})
    for entries in hooks.get("hooks", {}).values():
        for entry in entries:
            for hook in entry.get("hooks", []):
                m = re.search(r"hooks/([\w.-]+\.sh)", hook.get("command", ""))
                if m and not (ROOT / "hooks" / m.group(1)).is_file():
                    error(f"hooks/hooks.json: references missing script hooks/{m.group(1)}")


def check_principles_copy():
    if (ROOT / "CLAUDE.md").read_bytes() != (ROOT / "AGENTS.md").read_bytes():
        error("AGENTS.md must be an exact copy of CLAUDE.md (cp CLAUDE.md AGENTS.md)")


def run_hook(script, stdin="", cwd=None, env=None, project_dir=None):
    # Never inherit the caller's CLAUDE_PROJECT_DIR: the hooks would read the wrong tasks/.
    env = dict(os.environ if env is None else env)
    env.pop("CLAUDE_PROJECT_DIR", None)
    if project_dir is not None:
        env["CLAUDE_PROJECT_DIR"] = str(project_dir)
    return subprocess.run(
        [BASH, str(ROOT / "hooks" / script)], input=stdin, capture_output=True, text=True, cwd=cwd, env=env, check=False
    )


def check_hooks():
    # session-start: valid JSON, principles injected, works with an empty PATH
    with tempfile.TemporaryDirectory() as tmp:
        r = run_hook("session-start.sh", cwd=tmp, env={"PATH": ""})
        try:
            ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
            if "Engineering principles" not in ctx:
                error("session-start.sh: principles not injected")
            if "ACTIVE PLAN" in ctx:
                error("session-start.sh: reports a plan in a directory without tasks/")
        except (ValueError, KeyError):
            error(f"session-start.sh: output is not the SessionStart JSON envelope: {r.stdout[:200]!r}")

        tasks = Path(tmp, "tasks")
        tasks.mkdir()
        (tasks / "plan.md").write_text('# Plan\n## Next Step\nTask 2 with "quotes" and \\ backslash\n')
        (tasks / "todo.md").write_text("- [x] Task 1\n- [ ] Task 2\n- [ ] Task 3\n")
        r = run_hook("session-start.sh", cwd=tmp)
        try:
            ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
            if "2 unchecked task(s)" not in ctx or '"quotes"' not in ctx:
                error("session-start.sh: plan recovery missing or badly escaped")
        except (ValueError, KeyError):
            error("session-start.sh: invalid JSON when a plan exists")

        r = run_hook("stop-check.sh", cwd=tmp)
        if "2 unchecked" not in r.stdout or r.returncode != 0:
            error(f"stop-check.sh: expected an advisory message, got {r.stdout!r} (exit {r.returncode})")

        # A huge plan and todo must stay under the 10,000-character additionalContext cap
        # Long plan lines hit the plan char cap; short todo lines hit the 30-line todo cap.
        (tasks / "plan.md").write_text(("x" * 299 + "\n") * 100)
        (tasks / "todo.md").write_text("".join(f"- [ ] task {i}\n" for i in range(1, 5001)))
        r = run_hook("session-start.sh", cwd=tmp)
        try:
            ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
            if len(ctx) >= 9500 or "more unchecked" not in ctx or "- [ ] task 1\n" not in ctx:
                error(f"session-start.sh: unbounded context ({len(ctx)} chars) or missing todo summary")
            if "- [ ] task 31\n" in ctx:
                error("session-start.sh: todo section exceeds 30 lines")
            plan = ctx.split("--- tasks/plan.md", 1)[1].split("\n", 1)[1].split("\n--- tasks/todo.md", 1)[0]
            if len(plan) > 3000:
                error(f"session-start.sh: plan section is {len(plan)} characters, limit 3000")
        except (ValueError, KeyError):
            error("session-start.sh: invalid JSON with a large plan")

        # Short plan lines hit the 40-line plan cap; long todo lines hit the todo char cap.
        (tasks / "plan.md").write_text("".join(f"plan line {i}\n" for i in range(1, 101)))
        (tasks / "todo.md").write_text("".join(f"- [ ] task {i} {'y' * 200}\n" for i in range(1, 5001)))
        r = run_hook("session-start.sh", cwd=tmp)
        try:
            ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
            if "plan line 40\n" not in ctx or "plan line 41\n" in ctx:
                error("session-start.sh: plan section not capped at 40 lines")
            if "- [ ] task 1 " not in ctx or "- [ ] task 10 " in ctx:
                error("session-start.sh: todo section not capped at 2,000 characters")
        except (ValueError, KeyError):
            error("session-start.sh: invalid JSON with long todo lines")

        # Control characters in plan.md must not break the JSON envelope
        controls = "".join(map(chr, [*range(1, 9), 11, 12, *range(14, 32)]))
        (tasks / "plan.md").write_text(f"# Plan\ncontrols {controls} here\n")
        r = run_hook("session-start.sh", cwd=tmp, env={"PATH": ""})
        try:
            ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
            if "ACTIVE PLAN" not in ctx:
                error("session-start.sh: plan with control characters not injected")
        except (ValueError, KeyError):
            error(f"session-start.sh: invalid JSON when plan.md has control characters: {r.stdout[-200:]!r}")

        # Prose mentioning `- [ ]` is not an unchecked task
        (tasks / "todo.md").write_text("Note: explain what `- [ ]` means\n- [x] Done\n")
        r = run_hook("session-start.sh", cwd=tmp)
        try:
            if "unchecked" in json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]:
                error("session-start.sh: counts prose mentioning `- [ ]` as an unchecked task")
        except (ValueError, KeyError):
            error("session-start.sh: invalid JSON with a prose-only todo.md")
        r = run_hook("stop-check.sh", cwd=tmp)
        if r.stdout or r.returncode != 0:
            error(f"stop-check.sh: counts prose mentioning `- [ ]`, got {r.stdout!r} (exit {r.returncode})")

        # tasks/ is read from CLAUDE_PROJECT_DIR, not the hook's working directory
        (tasks / "todo.md").write_text("  - [ ] indented task\n")
        sub = Path(tmp, "sub")
        sub.mkdir()
        r = run_hook("session-start.sh", cwd=sub, project_dir=tmp)
        try:
            if "1 unchecked task(s)" not in json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]:
                error("session-start.sh: does not read tasks/ from CLAUDE_PROJECT_DIR")
        except (ValueError, KeyError):
            error("session-start.sh: invalid JSON when run from a subdirectory")
        r = run_hook("stop-check.sh", cwd=sub, project_dir=tmp)
        if "1 unchecked" not in r.stdout or r.returncode != 0:
            error(f"stop-check.sh: does not read tasks/ from CLAUDE_PROJECT_DIR, got {r.stdout!r}")

    brief = (
        (ROOT / "hooks" / "principles-brief.md").read_text()
        if (ROOT / "hooks" / "principles-brief.md").exists()
        else ""
    )
    if len(brief) > 1500:
        error(f"hooks/principles-brief.md: {len(brief)} characters, limit 1500")
    for heading in re.findall(r"^## \d+\. .+$", (ROOT / "CLAUDE.md").read_text(), re.MULTILINE):
        if heading not in brief:
            error(f"hooks/principles-brief.md: missing CLAUDE.md heading {heading!r}")

    blocked = [
        "git commit --no-verify -m x",
        "git commit -n -m x",
        "git commit -am wip --no-verify",
        "git push --no-verify origin main",
        "git -c core.hooksPath=/dev/null commit -m x",
        "git commit --no-gpg-sign -m x",
        'git commit -m "wip" -n',
        'git commit -nm "wip"',
        'git commit -m "a \\"quoted\\" msg" -n',
        "git config core.hooksPath /dev/null",
        "git config --global core.hooksPath /dev/null",
        'git -c "core.hooksPath=/dev/null" commit -m x',
        "git -c 'core.hooksPath=/dev/null' commit -m x",
        'bash -c "git commit -n -m x"',
        "bash -c 'git commit -n -m x'",
        "(git commit -n -m x)",
        "echo $(git commit -n -m x)",
        "git --git-dir .git commit -n -m x",
        "git --config-env=core.hooksPath=X commit -m x",
        "git --config-env core.hooksPath=X commit -m x",
        'git config "core.hooksPath" /dev/null',
        "git commit -m x -n; echo hi",
        "git commit -m x \\\n-n",
        # ~300 KB with git at the end: every stage, the word scan included, must stay linear on bash 3.2
        "cat <<'EOF'\n" + 'echo "line" \\ done\n' * 15000 + "EOF\ngit commit -n -m x",
    ]
    allowed = [
        "git commit -m 'fix: handle empty input'",
        "git config --get core.hooksPath",
        "grep -rn -- --no-verify README.md",
        "git log --oneline -n 5",
        "npm test -- --no-verify-cache",
        'grep -rn -- "--no-verify" .',
        "git push -n origin main",
        'grep -rn "core.hooksPath=" hooks/ && git status',
        "git commit -m x && git log -n 5",
        "git config core.hooksPath 2>/dev/null",
        "cat <<'EOF'\n" + 'echo "line" \\ done\n' * 15000 + "EOF",  # ~300 KB without git: extraction must stay linear
        "git status && echo '" + "f(x) " * 60000 + "'",  # ~300 KB of brackets in one quoted word
    ]
    for cmd in blocked + allowed:
        payload = {"tool_name": "Bash", "tool_input": {"command": cmd}}
        if cmd == 'grep -rn -- "--no-verify" .':
            # Only tool_input.command counts, not cwd or description
            payload["cwd"] = "/home/u/github/app"
            payload["tool_input"]["description"] = "Find scripts that commit with --no-verify"
        want = 2 if cmd in blocked else 0
        for stdin in (json.dumps(payload), json.dumps(payload, separators=(",", ":"))):
            code = run_hook("block-no-verify.sh", stdin=stdin, env={"PATH": ""}).returncode
            if code != want:
                error(f"block-no-verify.sh: {cmd[:80]!r} exited {code}, expected {want} (payload {stdin[:40]!r}...)")


def main():
    check_skills()
    check_commands_and_agents()
    check_references()
    check_references_selftest()
    check_secret_scan()
    check_manifests()
    check_principles_copy()
    check_hooks()
    if errors:
        print("\n".join(f"FAIL {e}" for e in errors))
        print(f"\n{len(errors)} problem(s).")
        return 1
    skills = len(list((ROOT / "skills").iterdir()))
    print(
        f"OK: {skills} skills, {len(list((ROOT / 'commands').glob('*.md')))} commands, "
        f"{len(list((ROOT / 'agents').glob('*.md')))} agents, hooks tested."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
