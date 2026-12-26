# agents-template

A ready-to-copy agent setup for Claude Code and Codex. It gives both tools the same small set of skills and the same workflows, and it adds hard blocks so an agent cannot push, rewrite history, delete files in bulk or finish with failing tests.

The rules files (`CLAUDE.md`, `AGENTS.md`) are soft rules: the agent reads them and usually follows them. The hooks, permissions, Codex rules and git hooks are hard blocks: they refuse the action whatever the agent decides.

## Install

You need Python 3.9 or later (3.11 to run this repository's own tests). For Claude Code, version 2.1.295 or later. For Codex, a version with skills and rules support.

```
git clone https://github.com/pravinraghul/agents-template.git
agents-template/scripts/install.sh /path/to/your/project            # Claude Code and Codex
agents-template/scripts/install.sh --claude /path/to/your/project   # Claude Code only
agents-template/scripts/install.sh --codex /path/to/your/project    # Codex only
```

The script copies the files, keeps any file your project already has (it lists them so you can merge by hand), and runs `git config core.hooksPath .githooks`. Then:

1. Put your test command in `run_tests.sh`, for example `make test` or `robot tests/`. Until you do, it fails on purpose, so the agent and the pre-commit hook ask for it.
2. Fill in "Project facts" in `CLAUDE.md` and `AGENTS.md`.
3. Claude Code: open the project with `claude` and accept the folder trust question. Hooks run only in a trusted folder.
4. Codex: trust the project when Codex asks. Codex reads `.codex/config.toml` and `.codex/rules/` only in a trusted project.

| Tool | Rules file | Skills | Settings and blocks |
| --- | --- | --- | --- |
| Claude Code | `CLAUDE.md` | `.claude/skills/` | `.claude/settings.json`, `.claude/hooks/`, `.claude/agents/` |
| Codex | `AGENTS.md` | `.agents/skills/` | `.codex/config.toml`, `.codex/rules/default.rules` |
| Both | | | `.githooks/`, `run_tests.sh`, `PROGRESS.md`, `HANDOFF.md`, `docs/plans/` |

Turn off the full Superpowers, Ponytail and P-stack plugins in projects that use this setup. They add their own startup instructions, which compete with these workflows.

## Which skill for which job

Superpowers is the base workflow. Ponytail keeps each change small and reviews it. P-stack shows what a change could break and proves it works. Matt Pocock's `wizard` turns manual bench steps into a script.

| Job | Skill | Pack | Why this one |
| --- | --- | --- | --- |
| Agree the design | `brainstorming` | Superpowers | agrees the design with you and waits for your approval |
| Break work into tasks | `writing-plans` | Superpowers | each task gets its files, its test and its commands |
| Write the failing test first | `test-driven-development` | Superpowers | refuses code before a test has failed |
| Find a bug's cause | `systematic-debugging` | Superpowers | cause before any fix |
| Check before calling it done | `verification-before-completion` | Superpowers | no claim without a command's output |
| Make the smallest change | `ponytail` | Ponytail | cuts extra layers and unrequested features |
| Review one change | `ponytail-review` | Ponytail | found a real bug in both benchmark tasks |
| Review a whole codebase | `ponytail-audit` | Ponytail | duplication, dead code and shortcuts |
| See what a change could break | `blast-radius` | P-stack | finds callers beyond the diff and runs code to prove the key fact |
| Prove a test or result is real | `principle-prove-it-works` | P-stack | checks the real output, not a proxy |
| Structure a spec, plan or README | `technical-writing` | P-stack | reader first, one idea per section |
| Cut filler from documents | `unslop` | P-stack | removes vague and padded wording |
| Script manual bench steps | `wizard` | Matt Pocock | a step-by-step bash script for flashing a board or wiring a setup |

In the benchmark, Superpowers was fastest on the GPIO task, Ponytail's review caught a real bug in both tasks, and P-stack was slower but found and proved the key risk.

### Workflows

1. **New feature or test suite:** brainstorming → writing-plans → test-driven-development with ponytail, one task at a time → principle-prove-it-works → ponytail-review → verification-before-completion.
2. **Existing repo, add a feature:** map the repo → blast-radius on the area → green baseline with `./run_tests.sh` → workflow 1 → full suite again: nothing that passed may fail.
3. **Bug or failing test:** systematic-debugging (wizard for a bench repro) → failing repro test → ponytail fix → blast-radius on callers → ponytail-review → verification-before-completion.
4. **Tests for old code:** map the code → blast-radius (risky paths first) → writing-plans (one task per behaviour) → test-driven-development with principle-prove-it-works → technical-writing and unslop for the test spec → ponytail-review.
5. **Refactor or cleanup:** green baseline → ponytail-audit → blast-radius → writing-plans (green after each step) → ponytail → ponytail-review → verification-before-completion.
6. **Test spec, plan, report or README:** brainstorming (reader and need) → technical-writing → unslop → check each claim.
7. **Reviewing a colleague's change:** blast-radius → ponytail-review → principle-prove-it-works.

`CLAUDE.md` maps each step to a Claude Code command or agent. `AGENTS.md` has the same chains for Codex.

## What stops the agent

| Block | Tool | What it does |
| --- | --- | --- |
| `permissions.deny` in `.claude/settings.json` | Claude Code | refuses `git push`, `git reset --hard`, `git clean`, `git branch -D` and `rm -rf` |
| `permissions.ask` | Claude Code | asks you before `git commit`, `merge`, `rebase` and switching to `main` |
| `.claude/hooks/block_destructive.py` (PreToolUse) | Claude Code | exits with code 2 for the same commands in forms the deny list misses, such as `git -C dir push`, `bash -c "git push"`, `xargs rm -r -f` or `Remove-Item -Recurse -Force` |
| `.claude/hooks/require_tests.py` (Stop) | Claude Code | runs `./run_tests.sh` when Claude tries to finish with files changed since the tests last passed, and sends it back to work if they fail. It lets the second stop through, so it never loops. |
| `.claude/rules-reminder.md` (UserPromptSubmit) | Claude Code | adds the five key rules to every prompt, so they survive long sessions |
| `.codex/config.toml` | Codex | `approval_policy = "on-request"`, `sandbox_mode = "workspace-write"`, no network |
| `.codex/rules/default.rules` | Codex | forbids push, `reset --hard`, `clean`, `branch -D` and `rm -rf`; asks before commit, merge and rebase |
| `.githooks/pre-commit` | both | refuses a commit when `./run_tests.sh` fails |
| `.githooks/pre-push` | both | refuses every push, as a last guard behind the blocks above. You push yourself with `ALLOW_PUSH=1 git push`. `--no-verify` skips it, which is why the agent-side blocks also refuse every `git push`. |

Limits:

- The PreToolUse hook splits the command into words and follows `bash -c` and `eval`, but a script that pushes or deletes by itself is not caught. The Codex rules match only the start of a command.
- The Stop hook runs the tests after any turn that changed files since they last passed, so a slow suite slows each such turn. Keep `run_tests.sh` to the fast tests.
- Hooks enforce outcomes. They cannot make the agent brainstorm or plan; your design approvals stay the real check.
- Codex hooks are not set up here. The sandbox, the rules file and the git hooks cover Codex.
- Protect `main` on the server too, so nothing reaches it without a reviewed pull request.

## Short sessions with state on disk

The chat is temporary; files hold the state.

- `docs/plans/`: plans from `writing-plans`, one numbered task list per file. The rules files move the skill's own `docs/superpowers/` paths here.
- `PROGRESS.md`: one line per task with its status, commit and test result.
- `HANDOFF.md`: at most 20 lines on what was done, what is next and what to watch for.

Start each plan task in a fresh session (`/clear` in Claude Code, a new Codex session). The rules files tell the agent to read `PROGRESS.md` and `HANDOFF.md` first.

## Claude Code commands

| You want to | Command | Result |
| --- | --- | --- |
| Add a feature, fix a bug or write test scripts | `/build-feature <task>` | tested, reviewed code |
| Find problems and code you do not need | `/review-codebase [folder]` | numbered findings, checked in a temporary copy |
| See if code and tests match the requirements | `/check-requirements [file]` | table of met, not met and untested requirements |
| Plan system tests, or find the missing ones | `/plan-tests [feature or file]` | plan in `docs/test-plans/` |
| Find the causes behind a failed test run | `/triage-failures [log]` | failures grouped by cause, with bug report text |
| Document an existing codebase | `/document-codebase [folder]` | README, architecture and reference pages |
| Write one report, procedure, bug report or note | `/write-document <what>` | document checked against the code and logs |

Only `/build-feature` can start by itself. The skills load by name only, so their full text costs tokens only when a step uses them.

### How `/build-feature` works

| Step | Runs | Source |
| --- | --- | --- |
| 1. Analyse the feature | skill `brainstorming` | Superpowers |
| 2. Plan the tasks, when there are several | skill `writing-plans`, then agent `implementer` per task | Superpowers |
| 3. Write the test first | skill `test-driven-development` (`wizard` for bench steps) | Superpowers |
| 4. Write the minimum code | skill `ponytail` | Ponytail |
| 5. Debug an unexpected failure | skill `systematic-debugging` | Superpowers |
| 6. Review the code | agent `code-reviewer` with `ponytail-review` | Ponytail |
| 7. Verify the change | agent `verifier` with `blast-radius` and `principle-prove-it-works` | P-stack |
| 8. Write the document | agent `doc-writer` with `technical-writing` and `unslop` | P-stack |
| 9. Review the document | agent `doc-reviewer` | this repository |

It ends with `verification-before-completion` and updates `PROGRESS.md` and `HANDOFF.md`.

### Agents

| Agent | Model | Can edit | Job |
| --- | --- | --- | --- |
| `mapper` | Haiku | no | maps modules, build, tests and entry points; runs blast-radius |
| `implementer` | Sonnet (Haiku for copy-a-pattern tasks) | code and tests | one plan task, test first, smallest change |
| `tester` | Haiku | tests only (by instruction) | writes tests and proves each one fails when its behaviour breaks |
| `code-reviewer` | Sonnet | no | ponytail-review against the acceptance criteria |
| `verifier` | Sonnet | no | runs the change, breaks it in a copy, checks blast radius |
| `doc-writer` | Sonnet | documents only (by instruction) | writes the document from code and logs |
| `doc-reviewer` | Sonnet | no | checks every claim in a document |

The agents start without your conversation, so they judge the work and not the explanation. The read-only agents have no Edit or Write tool, so a reviewer cannot quietly fix what it was asked to judge. "Tests only" and "documents only" are soft rules in each agent's instructions, and the read-only agents still have Bash to run tests, behind the same hooks. Change `model:` in `.claude/agents/` to use another model.

## Block files and folders

Add one path per line to `.claude/do-not-read.txt`. The list is empty, so nothing is blocked now. The file shows the formats.

- The hook covers the Read, Grep and Glob tools and paths written in shell commands. A script that opens a listed file by itself is not caught.
- If the hook cannot run, for example because Python is missing, Claude Code blocks all reads and shell commands until you fix it.
- For secrets, also add a `Read(...)` rule under `permissions.deny` in `.claude/settings.json`, or keep the files outside the project.

## Copied skills

The skills are copied unchanged, and every pack is MIT licensed. `.claude/skills/` and `.agents/skills/` hold the same copies. The licence texts and the source commit of each pack are in `.claude/third-party-licenses/` and `.agents/third-party-licenses/`.

- [Superpowers](https://github.com/obra/superpowers) 7.1.0: `brainstorming`, `writing-plans`, `test-driven-development`, `systematic-debugging`, `verification-before-completion`
- [Ponytail](https://github.com/DietrichGebert/ponytail) 5.4.0: `ponytail`, `ponytail-review`, `ponytail-audit`
- [P-stack for Claude Code](https://github.com/michael-denyer/pstack-claude) 1.0.2, a port of Lauren Tan's P-stack: `blast-radius`, `principle-prove-it-works`, `technical-writing`, `unslop`
- [Matt Pocock skills](https://github.com/mattpocock/skills) 1.3.2: `wizard`

Left out on purpose: GStack's `careful`, because the hooks block the same commands for real; GStack's `plan-eng-review` and Matt Pocock's `pr`, to keep the set small.

## Tests

`python3 -m pytest tests` (needs pytest) checks the do-not-read hook, the destructive-command hook, the Stop hook, the git hooks, the Codex config and rules, the install script, and that both skill folders hold the same copies.
