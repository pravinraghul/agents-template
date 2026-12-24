"""PreToolUse hook: deny reads of the paths listed in .claude/do-not-read.txt.

An empty list blocks nothing. Bash checks are best effort: they see paths written
in the command, not paths that a script opens by itself. They also deny a command
that only mentions a listed path that exists, for example in a commit message.
"""
import glob
import json
import os
import re
import shlex
import sys
from fnmatch import fnmatch
from pathlib import Path

# As a plugin, this file is outside the project, so Claude Code's variable names the project.
ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).parents[2]).resolve()
LIST = ROOT / ".claude/do-not-read.txt"

EXCLUSION = re.compile(r"""--(?:exclude|ignore)(?:-dir)?[= ]\S+|(?:-g|--glob)[= ]?['"]?!\S+|:!\S+|-not\s+-path\s+\S+""")
SEARCH = re.compile(r"\b(rg|ag|ack)\b|\bgit\s+grep\b|\bgrep\b[^|;&]*\s(-\w*[rR]|--(dereference-)?recursive)|"
                    r"\bfind\b.*(-exec|xargs)|\bSelect-String\b|-Recurse\b")


def load():
    lines = LIST.read_text(encoding="utf-8-sig").splitlines() if LIST.exists() else []
    lines = [line.strip().replace("\\", "/") for line in lines]
    return [os.path.expanduser(line) for line in lines if line and not line.startswith("#")]


def rule_for(path, rules):
    """Return the rule that covers path, or None."""
    for form in {os.path.normpath(path), os.path.realpath(path)}:  # realpath: symlinks into a blocked folder
        full = Path(form)
        inside = full.is_relative_to(ROOT)
        parts = full.relative_to(ROOT).parts if inside else full.parts
        for rule in rules:
            pattern = rule.rstrip("/").lower()
            if "/" not in pattern:
                candidates = parts if inside else parts[-1:]
            elif os.path.isabs(pattern):
                candidates = [p.as_posix() for p in (full, *full.parents)]
            else:
                pattern = pattern[2:] if pattern.startswith("./") else pattern
                candidates = ["/".join(parts[:i]) for i in range(1, len(parts) + 1)] if inside else []
            if any(fnmatch(c.lower(), pattern) for c in candidates):
                return rule
    return None


def blocked_below(folder, rules):
    """Return the rules that cover something inside folder."""
    found = set()
    for base, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules")]
        for name in dirs + files:
            rule = rule_for(os.path.join(base, name), rules)
            if rule:
                found.add(rule)
        dirs[:] = [d for d in dirs if not rule_for(os.path.join(base, d), rules)]
    return found


def command_paths(command, cwd):
    """Return the existing paths that the command names."""
    words = set(re.findall(r"""[^\s'"()<>|;&,=]+""", command))
    try:
        words |= set(shlex.split(command))
    except ValueError:
        pass
    paths = set()
    for word in words:
        full = os.path.join(cwd, os.path.expandvars(os.path.expanduser(word)))
        paths.update(glob.glob(full) if glob.has_magic(word) else [full] if os.path.exists(full) else [])
    return paths


def check(event, rules):
    """Return the reason to deny this tool call, or None."""
    tool, args = event["tool_name"], event["tool_input"]
    cwd = event.get("cwd") or str(ROOT)
    if tool in ("Bash", "PowerShell"):
        command = args.get("command", "")
        excluded = " ".join(EXCLUSION.findall(command))
        command = EXCLUSION.sub(" ", command)
        paths = command_paths(command, cwd)
        searches = bool(SEARCH.search(command))
        folders = [p for p in paths if os.path.isdir(p)] or [cwd]
    else:
        path = os.path.join(cwd, os.path.expanduser(args.get("file_path") or args.get("path") or "."))
        excluded, paths, folders = args.get("glob") or "", {path}, [path]
        excluded = excluded if excluded.startswith("!") else ""
        searches = tool == "Grep" and os.path.isdir(path)
        if tool == "Glob":
            paths.update(glob.glob(os.path.join(path, args.get("pattern", "")), recursive=True))

    for path in sorted(paths):
        rule = rule_for(path, rules)
        if rule:
            return f"'{rule}' is in .claude/do-not-read.txt. Do not read it another way. Tell the user if you need it."
    if searches:
        left = sorted(r for folder in folders for r in blocked_below(folder, rules) if r.strip("/") not in excluded)
        if left:
            return (f"This search would read {', '.join(left)}, listed in .claude/do-not-read.txt. "
                    "Search a narrower folder, or exclude it (grep --exclude-dir=NAME, rg -g '!NAME').")
    return None


def main():
    event = json.load(sys.stdin)
    rules = load()
    reason = check(event, rules) if rules else None
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))


if __name__ == "__main__":
    main()
