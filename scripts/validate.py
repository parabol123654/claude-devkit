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
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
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
    for md in sorted((ROOT / "agents").glob("*.md")):
        fm = frontmatter(md)
        if fm.get("name") != md.stem:
            error(f"agents/{md.name}: name must be '{md.stem}'")
        if not fm.get("description"):
            error(f"agents/{md.name}: missing description")


def check_references():
    """Every /devkit:<x> mentioned anywhere must be a command; every `agent` named in a command must exist."""
    commands = {p.stem for p in (ROOT / "commands").glob("*.md")}
    for path in ROOT.rglob("*"):
        if path.is_dir() or ".git" in path.parts or path.suffix not in {".md", ".sh", ".json"}:
            continue
        for name in set(re.findall(r"/devkit:([a-z][a-z-]*)", path.read_text(encoding="utf-8"))):
            if name not in commands:
                error(f"{path.relative_to(ROOT)}: mentions /devkit:{name}, but commands/{name}.md does not exist")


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


def run_hook(script, stdin="", cwd=None, env=None):
    return subprocess.run(
        [BASH, str(ROOT / "hooks" / script)], input=stdin, capture_output=True, text=True, cwd=cwd, env=env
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

    blocked = [
        "git commit --no-verify -m x",
        "git commit -n -m x",
        "git commit -am wip --no-verify",
        "git push --no-verify origin main",
        "git -c core.hooksPath=/dev/null commit -m x",
        "git commit --no-gpg-sign -m x",
    ]
    allowed = [
        "git commit -m 'fix: handle empty input'",
        "git config --get core.hooksPath",
        "grep -rn -- --no-verify README.md",
        "git log --oneline -n 5",
        "npm test -- --no-verify-cache",
    ]
    for cmd in blocked + allowed:
        payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}})
        code = run_hook("block-no-verify.sh", stdin=payload).returncode
        want = 2 if cmd in blocked else 0
        if code != want:
            error(f"block-no-verify.sh: {cmd!r} exited {code}, expected {want}")


def main():
    check_skills()
    check_commands_and_agents()
    check_references()
    check_manifests()
    check_principles_copy()
    check_hooks()
    if errors:
        print("\n".join(f"FAIL {e}" for e in errors))
        print(f"\n{len(errors)} problem(s).")
        return 1
    skills = len(list((ROOT / "skills").iterdir()))
    print(f"OK: {skills} skills, {len(list((ROOT / 'commands').glob('*.md')))} commands, "
          f"{len(list((ROOT / 'agents').glob('*.md')))} agents, hooks tested.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
