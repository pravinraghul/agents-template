# agents-template

A Claude Code setup for building, reviewing, testing and documenting code with slash commands. It works for a new project and for an existing codebase. Each skill loads only when its step starts, which keeps token use low.

## Install

You need Claude Code 2.1.295 or later and Python 3.9 or later. On Windows you also need Git Bash, because the hook command does not run in PowerShell. In Claude Code, run:

```
/plugin install spr --marketplace pravinraghul/agents-template
```

Then open your project, new or existing, and run `/spr-setup-project` once. It adds the project's test commands to `CLAUDE.md` and creates an empty `.claude/do-not-read.txt`. It keeps what your files already contain.

- To get a newer version, run `claude plugin marketplace update spr` and then `claude plugin update spr@spr` in your shell.
- To use the setup without a plugin, copy `.claude/` and `CLAUDE.md` into the project and accept the folder trust question. If the project already has either one, merge them by hand. Do not use both ways in one project, because each command would appear twice.

## Commands

| You want to | Command | Result |
| --- | --- | --- |
| Prepare a project once | `/spr-setup-project` | project facts and an empty do-not-read list |
| Add a feature, fix a bug or write test scripts | `/spr-build-feature <task>` | tested, reviewed code |
| Find problems and code you do not need | `/spr-review-codebase [folder]` | numbered findings, checked in a temporary copy |
| See if code and tests match the requirements | `/spr-check-requirements [file]` | table of met, not met and untested requirements |
| Plan system tests, or find the missing ones | `/spr-plan-tests [feature or file]` | plan in `docs/test-plans/` |
| Find the causes behind a failed test run | `/spr-triage-failures [log]` | failures grouped by cause, with bug report text |
| Document an existing codebase | `/spr-document-codebase [folder]` | README, architecture and reference pages |
| Write one report, procedure, bug report or note | `/spr-write-document <what>` | document checked against the code and logs |

The `/` menu also shows the plugin name, such as `/spr:spr-build-feature`. Both forms work.

For an existing codebase, start with `/spr-document-codebase`, then `/spr-review-codebase` and `/spr-check-requirements`. Fix the findings you choose with `/spr-build-feature`.

- Only `/spr-build-feature` can start by itself. The others use no tokens until you type them.
- `/spr-check-requirements` and `/spr-triage-failures` run in a separate context on the Sonnet model, so long files and logs stay out of your conversation.
- Claude Code already has commands for other jobs: `/code-review` and `/simplify` for a change, `/security-review`, `/plan`, and `/ship` for commits and pull requests. This repository does not repeat them.

## How `/spr-build-feature` works

| Step | Runs | Source |
| --- | --- | --- |
| 1. Analyse the feature | skill `brainstorming` | Superpowers |
| 2. Write the test first | skill `test-driven-development` | Superpowers |
| 3. Write the minimum code | skill `ponytail` | Ponytail |
| 4. Debug an unexpected failure | skill `systematic-debugging` | Superpowers |
| 5. Review the code | agent `code-reviewer` with `ponytail-review` | Ponytail |
| 6. Verify the change | agent `verifier` with `blast-radius` | P-stack |
| 7. Write the document | agent `doc-writer` with `technical-writing` and `unslop` | P-stack |
| 8. Review the document | agent `doc-reviewer` | this repository |

Small changes skip step 1. Steps 4, 7 and 8 run only when they are needed. The agents start without your conversation, so they judge the work and not the explanation. They use the Sonnet model to save cost.

## Block files and folders

Add one path per line to `.claude/do-not-read.txt` in your project. The list starts empty, so nothing is blocked. The file shows the formats.

- The hook covers the Read, Grep and Glob tools and paths written in shell commands. A script that opens a listed file by itself is not caught.
- If the hook cannot run, for example because Python is missing, Claude Code blocks all reads and shell commands until you fix it. The plugin's hook does nothing in a project without a list.
- For secrets, also add a `Read(...)` rule under `permissions.deny` in `.claude/settings.json`, or keep the files outside the project.

Run the hook's tests with `python3 -m pytest tests`. They need pytest.

## If you also use the full plugins

Turn off the Superpowers, Ponytail and P-stack plugins in projects that use this setup. They add their own startup instructions, which compete with `/spr-build-feature`.

## Copied skills

The copied skills are MIT licensed. Only their `description` lines are changed, so that they stay short and tell Claude not to start them outside these commands. The licence texts are in `.claude/third-party-licenses/`.

- [Superpowers](https://github.com/obra/superpowers) 7.1.0: `brainstorming`, `test-driven-development`, `systematic-debugging`
- [Ponytail](https://github.com/DietrichGebert/ponytail) 5.4.0: `ponytail`, `ponytail-review`, `ponytail-audit`
- [P-stack for Claude Code](https://github.com/michael-denyer/pstack-claude) 1.0.1, a port of Lauren Tan's P-stack: `blast-radius`, `technical-writing`, `unslop`
