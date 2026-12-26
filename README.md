# agent-workflow

A Claude Code plugin, `agent-workflow`, that installs a curated skills workflow into any workspace: 12 skills from Superpowers, Ponytail, P-stack and Matt Pocock, four subagents, seven workflows, and hooks that block pushes, history rewrites and `rm -rf` and keep Claude working until the tests pass. You don't need the full packs.

The workflow skill and the `CLAUDE.md` template are soft rules: Claude reads them and usually follows them. The hooks, the deny rules and the git hooks are hard blocks: they refuse the action whatever Claude decides.

## Install

In Claude Code (2.1.275 or later), run:

```
/plugin install agent-workflow --marketplace pravinraghul/agent-workflow
```

Or in two steps, on any version with plugins:

```
/plugin marketplace add pravinraghul/agent-workflow
/plugin install agent-workflow@pravinraghul
```

If you added this marketplace before the repository was renamed, it is registered as `agents-template`. Remove it and add it again:

```
/plugin marketplace remove agents-template
/plugin marketplace add pravinraghul/agent-workflow
/plugin install agent-workflow@pravinraghul
```

The hooks need Python 3.9 or later. Then, optionally, add the files a plugin can't carry to a project:

```
git clone https://github.com/pravinraghul/agent-workflow.git
agent-workflow/scripts/setup-project.sh /path/to/your/project
```

It adds `CLAUDE.md`, `PROGRESS.md`, `HANDOFF.md`, `docs/plans/`, `.claude/settings.json` with the deny and ask rules, the git hooks and a `run_tests.sh` placeholder. It keeps any file the project already has and lists it so you can merge by hand. Put your test command in `run_tests.sh`, for example `make test` or `robot tests/`. Until you do, it fails on purpose, so Claude and the pre-commit hook ask for it.

## What's in the plugin

| Part | Where | What it does |
| --- | --- | --- |
| 12 copied skills | `skills/` | the jobs in the table below |
| `workflow` skill | `skills/workflow/` | picks one of the seven workflows at the start of a task |
| 4 subagents | `agents/` | `mapper`, `implementer`, `tester`, `reviewer` |
| 3 hooks | `hooks/` | block destructive commands, run the tests on Stop, repeat five rules on every prompt |
| Project templates | `templates/` | copied into a project by `scripts/setup-project.sh` |

Claude Code shows them under the plugin's name, for example `/agent-workflow:brainstorming` and `agent-workflow:reviewer`. If you also use the full Superpowers, Ponytail or P-stack plugins, turn them off in projects that use this one, because their startup instructions compete with this workflow.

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
| See what a change could break | `blast-radius` | P-stack | finds callers beyond the diff and runs code to prove the key fact |
| Prove a test or result is real | `principle-prove-it-works` | P-stack | checks the real output, not a proxy |
| Structure a spec, plan or README | `technical-writing` | P-stack | reader first, one idea per section |
| Cut filler from documents | `unslop` | P-stack | removes vague and padded wording |
| Script manual bench steps | `wizard` | Matt Pocock | a step-by-step bash script for flashing a board or wiring a setup |

In the benchmark, Superpowers was fastest on the GPIO task, Ponytail's review caught a real bug in both tasks, and P-stack was slower but found and proved the key risk.

## Workflows

The `workflow` skill gives Claude these chains and the subagent for each step.

1. **New feature or test suite:** brainstorming → writing-plans → `implementer` per task (test-driven-development and ponytail; wizard for bench steps) → `reviewer` → verification-before-completion.
2. **Existing repo, add a feature:** `mapper` (map and blast-radius) → green baseline with `./run_tests.sh` → brainstorming → writing-plans → `implementer` per task → full suite again: nothing that passed may fail → `reviewer`.
3. **Bug or failing test:** systematic-debugging (wizard for a bench repro) → failing repro test → ponytail fix → blast-radius on callers → `reviewer` → verification-before-completion.
4. **Tests for old code:** `mapper` (risky paths first) → writing-plans (one task per behaviour) → `tester` per task (test-driven-development, principle-prove-it-works, wizard) → technical-writing and unslop for the test spec → `reviewer`.
5. **Refactor or cleanup:** green baseline → `mapper` (blast-radius) → writing-plans (green after each step) → `implementer` per step with ponytail → `reviewer` → verification-before-completion.
6. **Test spec, plan, report or README:** brainstorming (reader and need) → technical-writing → unslop → check each claim against the code and logs.
7. **Reviewing a colleague's change:** blast-radius → ponytail-review → principle-prove-it-works.

## Subagents

| Agent | Model | Can edit | Job |
| --- | --- | --- | --- |
| `mapper` | Haiku | no | maps modules, build, tests and entry points; runs blast-radius |
| `implementer` | Sonnet (Haiku for copy-a-pattern tasks) | code and tests | one plan task, test first, smallest change |
| `tester` | Haiku | tests only (by instruction) | writes tests and proves each one fails when its behaviour breaks |
| `reviewer` | Sonnet (Opus for risky changes) | no | ponytail-review, principle-prove-it-works and verification-before-completion; returns pass or fail |

The main session holds the plan and the results: one fresh `implementer` per task, then `reviewer`, then the next task. The agents start without your conversation, so they judge the work and not the explanation. `mapper` and `reviewer` have no Edit or Write tool, so the reviewer can't quietly fix what it was asked to judge; they still have Bash to run tests, behind the same hooks. "Tests only" is a soft rule in the tester's instructions.

## What stops the agent

| Block | Comes from | What it does |
| --- | --- | --- |
| `hooks/block_destructive.py` (PreToolUse) | plugin | exits with code 2 for `git push`, `git reset --hard`, `git clean -f`, force-deleting a branch, history rewrites and `rm -rf`, also in forms such as `git -C dir push`, `bash -c "git push"`, `xargs rm -r -f` or `Remove-Item -Recurse -Force` |
| `hooks/require_tests.py` (Stop) | plugin | runs `./run_tests.sh` when Claude tries to finish with files changed since the tests last passed, and sends it back to work if they fail. It lets the second stop through, so it never loops, and does nothing in a project without `run_tests.sh`. |
| `hooks/rules-reminder.md` (UserPromptSubmit) | plugin | adds the five key rules to every prompt, so they survive long sessions |
| `permissions.deny` and `ask` in `.claude/settings.json` | setup script | refuses push, `reset --hard`, `clean`, `branch -D` and `rm -rf`; asks before commit, merge, rebase and switching to `main`. The plugin manifest has no place for permission rules, so these come from the template. |
| `.githooks/pre-commit` | setup script | refuses a commit when `./run_tests.sh` fails |
| `.githooks/pre-push` | setup script | refuses every push, as a last guard. You push yourself with `ALLOW_PUSH=1 git push`; `--no-verify` also skips it, which is why the hook and deny rules refuse every `git push` from Claude. |

Limits:

- The plugin's hooks run in every project where the plugin is on.
- The PreToolUse hook splits the command into words and follows `bash -c` and `eval`, but a script that pushes or deletes by itself is not caught.
- The Stop hook runs the tests after any turn that changed files since they last passed, so keep `run_tests.sh` to the fast tests.
- Hooks enforce outcomes. They can't make Claude brainstorm or plan; your design approvals stay the real check.
- Protect `main` on the server too, so nothing reaches it without a reviewed pull request.

## Short sessions with state on disk

The chat is temporary; files hold the state.

- `docs/plans/`: plans from `writing-plans`, one numbered task list per file. The workflow skill moves the skill's own `docs/superpowers/` paths here.
- `PROGRESS.md`: one line per task with its status, commit and test result.
- `HANDOFF.md`: at most 20 lines on what was done, what is next and what to watch for.

Start each plan task in a fresh session with `/clear`. The `CLAUDE.md` template tells Claude to read `PROGRESS.md` and `HANDOFF.md` first.

## Copied skills

The skill folders are copied as they are in each source repository, and every pack is MIT licensed. The licence texts and the source commit of each pack are in `third-party-licenses/`.

- [Superpowers](https://github.com/obra/superpowers) 7.1.0 by Jesse Vincent: `brainstorming`, `writing-plans`, `test-driven-development`, `systematic-debugging`, `verification-before-completion`
- [Ponytail](https://github.com/DietrichGebert/ponytail) 5.4.0 by DietrichGebert: `ponytail`, `ponytail-review`
- [pstack-claude](https://github.com/michael-denyer/pstack-claude) 1.0.2 by Michael Denyer: `blast-radius`, `principle-prove-it-works`, `technical-writing`, `unslop`. This is a Claude Code port of Lauren Tan's P-stack, whose original is in [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack). The port's text differs a little from the original: it drops the setting that lets a skill start only when you name it (on Claude Code that setting stops agents from loading the skill), adds one sentence to `blast-radius` and three short paragraphs to `principle-prove-it-works`.
- [Matt Pocock skills](https://github.com/mattpocock/skills) 1.3.2: `wizard`

The `workflow` skill is this repository's own. Left out on purpose: the rest of each pack. Superpowers' `subagent-driven-development` and `finishing-a-development-branch` are out too: the first runs its own implementer and reviewer prompts and does not stop between tasks, which clashes with the subagents and approval points here; and the second offers to push or merge, which the hooks block. GStack's `careful` is out because the hooks block the same commands for real, and `plan-eng-review` and `pr` to keep the set small.

## Tests

`python3 -m pytest tests` (needs pytest) checks both hooks with sample input, the git hooks, the setup script, the manifests, and that the plugin holds exactly the chosen skills and agents. `claude plugin validate .` checks the plugin and marketplace files.
