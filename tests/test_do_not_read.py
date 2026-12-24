"""Tests for the do-not-read hook. Run: python3 -m pytest tests"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
RULES = "private/\ndocs/internal/\n*.pem\n"


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "my project"
    (root / ".claude/hooks").mkdir(parents=True)
    shutil.copy(REPO / ".claude/hooks/do_not_read.py", root / ".claude/hooks")
    for name in ("private/a.txt", "sub/private/b.txt", "docs/internal/c.md", "docs/open.md", "src/main.c", "key.pem"):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("text")
    (root / "link").symlink_to(root / "private")
    return root


def run(root, tool, **tool_input):
    event = {"tool_name": tool, "tool_input": tool_input, "cwd": str(root)}
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    result = subprocess.run([sys.executable, root / ".claude/hooks/do_not_read.py"],
                            input=json.dumps(event), capture_output=True, text=True, check=True, env=env)
    return "deny" if '"deny"' in result.stdout else result.stdout


def run_command(root, file_path, config=".claude-plugin/plugin.json", path=os.environ["PATH"]):
    """Run the hook command of a config file as Claude Code does."""
    group = json.loads((REPO / config).read_text())["hooks"]["PreToolUse"][0]
    event = {"tool_name": "Read", "tool_input": {"file_path": str(file_path)}, "cwd": str(root)}
    env = {"PATH": path, "CLAUDE_PROJECT_DIR": str(root), "CLAUDE_PLUGIN_ROOT": str(REPO)}
    return subprocess.run(["/bin/sh", "-c", group["hooks"][0]["command"]],
                          input=json.dumps(event), capture_output=True, text=True, env=env)


def test_shipped_list_is_empty_and_blocks_nothing(project):
    shutil.copy(REPO / ".claude/do-not-read.txt", project / ".claude")
    assert run(project, "Read", file_path=str(project / "private/a.txt")) == ""
    assert run(project, "Bash", command="grep -r text .") == ""


def test_missing_list_blocks_nothing(project):
    assert run(project, "Read", file_path=str(project / "private/a.txt")) == ""


DENIED = [
    ("Read", {"file_path": "private/a.txt"}),
    ("Read", {"file_path": "sub/private/b.txt"}),
    ("Read", {"file_path": "src/../private/a.txt"}),
    ("Read", {"file_path": "PRIVATE/a.txt"}),
    ("Read", {"file_path": "link/a.txt"}),
    ("Read", {"file_path": "docs/internal/c.md"}),
    ("Read", {"file_path": "key.pem"}),
    ("Glob", {"pattern": "private/*"}),
    ("Glob", {"pattern": "**/*.pem"}),
    ("Grep", {"pattern": "text", "path": "private"}),
    ("Grep", {"pattern": "text"}),
    ("Bash", {"command": "cat private/a.txt"}),
    ("Bash", {"command": "cat pri*/a.txt"}),
    ("Bash", {"command": "cd private && cat a.txt"}),
    ("Bash", {"command": "python3 -c \"print(open('private/a.txt').read())\""}),
    ("Bash", {"command": "grep -rn text ."}),
    ("Bash", {"command": "rg text"}),
    ("Bash", {"command": "grep -r --exclude-dir=private text ."}),
]
ALLOWED = [
    ("Read", {"file_path": "docs/open.md"}),
    ("Read", {"file_path": "src/main.c"}),
    ("Glob", {"pattern": "src/*.c"}),
    ("Grep", {"pattern": "text", "path": "src"}),
    ("Bash", {"command": "git commit -m 'update src/main.c'"}),
    ("Bash", {"command": "grep -rn text src"}),
    ("Bash", {"command": "cat docs/open.md | grep text"}),
    ("Bash", {"command": "grep -r --exclude-dir=private --exclude-dir=docs/internal --exclude=*.pem text ."}),
]


@pytest.mark.parametrize("tool, tool_input", DENIED)
def test_denied(project, tool, tool_input):
    (project / ".claude/do-not-read.txt").write_text(RULES)
    assert run(project, tool, **tool_input) == "deny"


@pytest.mark.parametrize("tool, tool_input", ALLOWED)
def test_allowed(project, tool, tool_input):
    (project / ".claude/do-not-read.txt").write_text(RULES)
    assert run(project, tool, **tool_input) == ""


def test_absolute_rule_outside_the_project(project, tmp_path):
    (tmp_path / "lab").mkdir()
    (tmp_path / "lab/k.txt").write_text("text")
    (project / ".claude/do-not-read.txt").write_text(f"{tmp_path}/lab/\n")
    assert run(project, "Read", file_path=str(tmp_path / "lab/k.txt")) == "deny"
    assert run(project, "Read", file_path="private/a.txt") == ""


def test_broken_input_fails_so_that_onfailure_blocks(project):
    result = subprocess.run([sys.executable, project / ".claude/hooks/do_not_read.py"], input="", text=True, capture_output=True)
    assert result.returncode != 0


def test_plugin_uses_the_list_of_the_project(project):
    shutil.rmtree(project / ".claude/hooks")
    (project / ".claude/do-not-read.txt").write_text(RULES)
    assert '"deny"' in run_command(project, project / "private/a.txt").stdout
    allowed = run_command(project, project / "src/main.c")
    assert (allowed.returncode, allowed.stdout) == (0, "")


def test_plugin_needs_no_python_in_a_project_without_a_list(project):
    result = run_command(project, project / "private/a.txt", path="/nonexistent")
    assert (result.returncode, result.stdout) == (0, "")


def test_plugin_fails_when_there_is_a_list_but_no_python(project):
    (project / ".claude/do-not-read.txt").write_text(RULES)
    assert run_command(project, project / "src/main.c", path="/nonexistent").returncode != 0


def test_copied_setup_command_blocks_a_listed_file(project):
    (project / ".claude/do-not-read.txt").write_text(RULES)
    assert '"deny"' in run_command(project, project / "private/a.txt", config=".claude/settings.json").stdout


def test_plugin_and_copied_setup_watch_the_same_tools():
    plugin = json.loads((REPO / ".claude-plugin/plugin.json").read_text())["hooks"]["PreToolUse"][0]
    copied = json.loads((REPO / ".claude/settings.json").read_text())["hooks"]["PreToolUse"][0]
    assert plugin["matcher"] == copied["matcher"]
    assert plugin["hooks"][0]["onFailure"] == copied["hooks"][0]["onFailure"] == "block"
