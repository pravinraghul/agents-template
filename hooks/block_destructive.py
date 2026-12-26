"""PreToolUse hook: refuse shell commands that push, rewrite history or delete files in bulk.

Exit code 2 blocks the call, and Claude Code shows the message on stderr to Claude.
The command is split into words and into the commands joined by ; && || and |, so it also catches
`git -C "my dir" push`, `sudo git push`, `xargs rm -rf` and the script given to `bash -c` or `eval`.
"""
import json
import re
import shlex
import sys

GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "pwsh", "powershell"}


def words(command):
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|")
    lexer.whitespace_split = True
    try:
        return list(lexer)
    except ValueError:  # unbalanced quotes
        return command.split()


def commands(command):
    """Split into simple commands; each is a list of words."""
    parts, current = [], []
    for word in words(command):
        if word and set(word) <= set(";&|\n"):
            parts.append(current)
            current = []
        else:
            current.append(word)
    return [p for p in parts + [current] if p]


def short_flags(args):
    return "".join(a[1:] for a in args if a.startswith("-") and not a.startswith("--"))


def git_reason(args):
    """args: the words after `git`."""
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 1 if "=" in args[i] or args[i] not in GIT_OPTIONS_WITH_VALUE else 2
    if i >= len(args):
        return None
    sub, rest = args[i], args[i + 1:]
    flags = short_flags(rest)
    if sub == "push":
        return "git push is blocked. The user pushes."
    if sub == "reset" and "--hard" in rest:
        return "git reset --hard is blocked: it throws away work."
    if sub == "clean" and ("f" in flags or "x" in flags or "--force" in rest):
        return "git clean is blocked: it deletes untracked files."
    if sub == "branch":
        delete = "d" in flags.lower() or "--delete" in rest
        force = "D" in flags or ("f" in flags or "--force" in rest) and delete
        if force:
            return "Force-deleting a branch is blocked."
    if sub in ("filter-branch", "filter-repo"):
        return "Rewriting history is blocked."
    return None


def rm_reason(args):
    flags = short_flags(args)
    if ("r" in flags.lower() or "--recursive" in args) and ("f" in flags or "--force" in args):
        return "rm -rf is blocked. Delete named files, or ask the user."
    return None


def remove_item_reason(args):
    lower = [a.lower() for a in args]
    if any("-recurse".startswith(a) and len(a) > 2 for a in lower) and any(
            "-force".startswith(a) and len(a) > 2 for a in lower):
        return "Remove-Item -Recurse -Force is blocked. Delete named files, or ask the user."
    return None


def reason_for(command):
    for cmd in commands(command):
        for i, word in enumerate(cmd):
            name = word.rsplit("/", 1)[-1].lower()
            previous = cmd[i - 1].rsplit("/", 1)[-1] if i else ""
            if name in SHELLS or name == "eval":  # the script given to bash -c or eval
                for script in cmd[i + 1:]:
                    if " " in script:
                        reason = reason_for(script)
                        if reason:
                            return reason
            reason = None
            if name == "git":
                reason = git_reason(cmd[i + 1:])
            elif name == "rm" and previous != "git":  # git rm only removes tracked files
                reason = rm_reason(cmd[i + 1:])
            elif name == "remove-item":
                reason = remove_item_reason(cmd[i + 1:])
            if reason:
                return reason
    return None


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        print("block_destructive: could not read the hook input, so the command is blocked.", file=sys.stderr)
        sys.exit(2)
    if event.get("tool_name") not in ("Bash", "PowerShell"):
        return
    reason = reason_for(event.get("tool_input", {}).get("command", ""))
    if reason:
        print(f"{reason} This is a hard block from .claude/hooks/block_destructive.py. "
              "Do not try another way; tell the user what you wanted to run.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
