"""Tests for the plugin: its hooks, manifests, skills and agents, the git hooks and the setup script.

Run: python3 -m pytest tests
"""
import filecmp
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
HOOKS = REPO / "hooks"


def run_hook(name, event, cwd=REPO, env=None):
    return subprocess.run([sys.executable, HOOKS / name], input=json.dumps(event), capture_output=True,
                          text=True, cwd=cwd, env={**os.environ, **(env or {})})


def bash(command, cwd):
    return run_hook("block_destructive.py", {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(cwd)})


# --- PreToolUse: block_destructive.py -------------------------------------------------------------

BLOCKED = [
    "git push",
    "git push origin main",
    "git push --force",
    "git push -f origin feature",
    "git -C ../other push",
    'git -C "my dir" push',
    "git --git-dir /x/.git push",
    "git --work-tree=/x push",
    "sudo git push",
    "git branch -d --force old",
    "git branch -df old",
    "Remove-Item -Recurse -Force build",
    "git -c user.name=x push",
    "cd sub && git push",
    "ALLOW_PUSH=1 git push",
    "bash -c 'git push origin HEAD'",
    "git reset --hard",
    "git reset --hard HEAD~3",
    "git reset HEAD~1 --hard",
    "git clean -fd",
    "git clean -xfd",
    "git clean --force",
    "git branch -D old",
    "git branch --delete --force old",
    "git filter-branch --tree-filter x HEAD",
    "git filter-repo --path secret --invert-paths",
    "rm -rf build",
    "rm -fr build",
    "rm -r -f build",
    "rm -Rf /tmp/x",
    "rm --recursive --force build",
    "sudo rm -rf /",
    "find . -name '*.o' | xargs rm -rf",
    "make clean; rm -rf out",
]

ALLOWED = [
    "git status",
    "git commit -m 'add tests'",
    "git log --oneline",
    "git reset HEAD file.c",
    "git reset --soft HEAD~1",
    "git clean -n",
    "git branch -d merged-branch",
    "git stash",
    "rm build/old.o",
    "rm -r empty_dir",
    "rm -f stale.lock",
    "ls -rf",
    "grep -rf patterns.txt src",
    "python3 -m pytest -q",
    "echo pushing later",
    "git pushd",
    "git rm -rf src/old",
    'grep -rn "rm -rf" docs',
    "git commit -m 'note: never git push from here'",
    "git -C /x status",
    "Remove-Item build/old.o",
]


@pytest.mark.parametrize("command", BLOCKED)
def test_destructive_command_is_blocked_with_exit_2(command):
    result = bash(command, REPO)
    assert result.returncode == 2, result.stderr
    assert result.stderr.strip()


@pytest.mark.parametrize("command", ALLOWED)
def test_safe_command_passes(command):
    result = bash(command, REPO)
    assert result.returncode == 0, result.stderr


def test_other_tools_are_ignored():
    event = {"tool_name": "Read", "tool_input": {"file_path": "git push"}}
    assert run_hook("block_destructive.py", event).returncode == 0


def test_bad_input_blocks_instead_of_passing():
    result = subprocess.run([sys.executable, HOOKS / "block_destructive.py"], input="not json",
                            capture_output=True, text=True)
    assert result.returncode == 2


# --- Stop: require_tests.py -----------------------------------------------------------------------

def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True,
                   capture_output=True)


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "proj"
    root.mkdir()
    git(root, "init", "-q")
    (root / "a.txt").write_text("a")
    git(root, "add", ".")
    git(root, "commit", "-qm", "init")
    return root


def stop(root, active=False):
    event = {"hook_event_name": "Stop", "stop_hook_active": active, "cwd": str(root)}
    return run_hook("require_tests.py", event, cwd=root, env={"CLAUDE_PROJECT_DIR": str(root)})


def set_tests(root, exit_code):
    (root / "run_tests.sh").write_text(f"#!/bin/sh\necho test output here\nexit {exit_code}\n")
    git(root, "add", "run_tests.sh")
    git(root, "commit", "-qm", "tests")


def test_failing_tests_block_stop_when_files_changed(project):
    set_tests(project, 1)
    (project / "a.txt").write_text("changed")
    result = stop(project)
    assert result.returncode == 2
    assert "test output here" in result.stderr


def test_passing_tests_allow_stop(project):
    set_tests(project, 0)
    (project / "a.txt").write_text("changed")
    assert stop(project).returncode == 0


def test_no_changes_skips_the_tests(project):
    set_tests(project, 1)
    assert stop(project).returncode == 0


def test_untracked_file_counts_as_a_change(project):
    set_tests(project, 1)
    (project / "new.c").write_text("int x;")
    assert stop(project).returncode == 2


def test_second_stop_is_allowed_so_it_cannot_loop(project):
    set_tests(project, 1)
    (project / "a.txt").write_text("changed")
    assert stop(project, active=True).returncode == 0


def test_missing_test_script_allows_stop(project):
    (project / "a.txt").write_text("changed")
    assert stop(project).returncode == 0


# --- settings.json and the rules reminder ---------------------------------------------------------

def test_hooks_file_wires_three_hooks_to_existing_scripts():
    hooks = json.loads((REPO / "hooks/hooks.json").read_text())["hooks"]
    assert set(hooks) == {"PreToolUse", "Stop", "UserPromptSubmit"}
    for event in hooks.values():
        for group in event:
            for hook in group["hooks"]:
                for word in shlex.split(hook["command"].replace("${CLAUDE_PLUGIN_ROOT}", str(REPO))):
                    if word.startswith(str(REPO)):
                        assert Path(word).exists(), word


def test_settings_template_denies_push():
    settings = json.loads((REPO / "templates/settings.json").read_text())
    assert "Bash(git push:*)" in settings["permissions"]["deny"]


def test_manifests_point_at_this_plugin():
    plugin = json.loads((REPO / ".claude-plugin/plugin.json").read_text())
    market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
    assert [(p["name"], p["source"]) for p in market["plugins"]] == [(plugin["name"], "./")]


def test_rules_reminder_is_short():
    lines = [l for l in (REPO / "hooks/rules-reminder.md").read_text().splitlines() if l.startswith("- ")]
    assert len(lines) == 5


def test_rules_stay_under_100_lines():
    for name in ("templates/CLAUDE.md", "skills/workflow/SKILL.md"):
        assert len((REPO / name).read_text().splitlines()) < 100, name


# --- git hooks ------------------------------------------------------------------------------------

def test_pre_push_refuses_unless_allowed(project):
    hook = REPO / "templates/githooks/pre-push"
    assert subprocess.run(["sh", hook], cwd=project, capture_output=True,
                          env={**os.environ, "ALLOW_PUSH": ""}).returncode == 1
    assert subprocess.run(["sh", hook], cwd=project, capture_output=True,
                          env={**os.environ, "ALLOW_PUSH": "1"}).returncode == 0


def test_pre_commit_runs_the_tests(project):
    shutil.copytree(REPO / "templates/githooks", project / ".githooks")
    hook = project / ".githooks/pre-commit"
    set_tests(project, 1)
    assert subprocess.run(["sh", hook], cwd=project, capture_output=True).returncode == 1
    set_tests(project, 0)
    assert subprocess.run(["sh", hook], cwd=project, capture_output=True).returncode == 0


# --- skills and install ---------------------------------------------------------------------------

def setup(*args):
    return subprocess.run(["bash", REPO / "scripts/setup-project.sh", *map(str, args)], capture_output=True, text=True)


def hooks_path(root):
    return subprocess.run(["git", "config", "core.hooksPath"], cwd=root, capture_output=True, text=True).stdout.strip()


def test_setup_adds_project_files_and_keeps_existing_ones(project):
    (project / "CLAUDE.md").write_text("mine")
    result = setup(project)
    assert result.returncode == 0, result.stderr
    assert (project / "CLAUDE.md").read_text() == "mine" and "CLAUDE.md" in result.stdout
    for path in (".claude/settings.json", ".githooks/pre-push", ".githooks/pre-commit", "PROGRESS.md",
                 "HANDOFF.md", "docs/plans/README.md", "run_tests.sh"):
        assert (project / path).exists(), path
    assert hooks_path(project) == ".githooks"
    assert subprocess.run(["sh", "run_tests.sh"], cwd=project, capture_output=True).returncode == 1


def test_second_setup_lists_no_kept_files(project):
    setup(project)
    result = setup(project)
    assert result.returncode == 0 and "Kept" not in result.stdout


def test_setup_keeps_an_existing_hooks_path(project):
    subprocess.run(["git", "config", "core.hooksPath", ".husky"], cwd=project, check=True)
    result = setup(project)
    assert hooks_path(project) == ".husky"
    assert "NOT on" in result.stdout


def test_setup_in_a_subfolder_points_git_at_its_hooks(project):
    sub = project / "fw"
    sub.mkdir()
    setup(sub)
    assert hooks_path(project) == "fw/.githooks"
    (sub / "run_tests.sh").write_text("exit 0\n")
    assert subprocess.run(["sh", project / "fw/.githooks/pre-commit"], cwd=project).returncode == 0


EXPECTED_SKILLS = {"brainstorming", "writing-plans", "test-driven-development", "systematic-debugging",
                   "verification-before-completion", "ponytail", "ponytail-review",
                   "blast-radius", "principle-prove-it-works", "technical-writing", "unslop", "wizard"}


def test_plugin_holds_exactly_the_chosen_skills_and_agents():
    assert {p.name for p in (REPO / "skills").iterdir()} == EXPECTED_SKILLS | {"workflow"}
    assert {p.stem for p in (REPO / "agents").glob("*.md")} == {"mapper", "implementer", "tester", "reviewer"}


def test_workflow_table_and_agent_skills_name_real_skills():
    import re
    text = (REPO / "skills/workflow/SKILL.md").read_text()
    assert set(re.findall(r"^\| [^|]+ \| `([\w-]+)`", text, re.M)) == EXPECTED_SKILLS
    for agent in (REPO / "agents").glob("*.md"):
        line = re.search(r"^skills: (.*)$", agent.read_text(), re.M).group(1)
        for name in line.split(", "):
            plugin, skill = name.split(":")
            assert plugin == "agent-workflow" and skill in EXPECTED_SKILLS, (agent.name, name)


def test_stop_skips_the_tests_when_nothing_changed_since_they_passed(project):
    set_tests(project, 0)
    (project / "a.txt").write_text("changed")
    assert stop(project).returncode == 0
    set_tests(project, 1)  # committed, so the uncommitted changes are the same as when the tests passed
    assert stop(project).returncode == 0
    (project / "a.txt").write_text("changed again")
    assert stop(project).returncode == 2
