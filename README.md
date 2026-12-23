# agents-template

A Claude Code setup that takes a feature from analysis to a reviewed document with one command: `/build-feature <task>`. It loads each skill only when its step starts, which keeps token use low.

## Start

You need Claude Code 2.1.295 or later and Python 3.9 or later.

```
git clone https://github.com/pravinraghul/agents-template.git
cd agents-template
claude
```

- Accept the folder trust question. Claude Code runs the do-not-read hook only in a trusted folder.
- Type `/build-feature` and describe the feature, bug or test script.
- To use the setup in another project, copy `.claude/` and `CLAUDE.md` there. If that project already has either one, merge them by hand.
- Fill in "Project facts" in `CLAUDE.md`.

## Workflow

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

Small changes skip step 1. Steps 4, 7 and 8 run only when they are needed. The agents start without your conversation, so they judge the work and not the explanation. They use the Sonnet model to save cost. Change `model:` in `.claude/agents/` to use another one.

## Block files and folders

Add one path per line to `.claude/do-not-read.txt`. The list is empty, so nothing is blocked now. The file shows the formats.

- The hook covers the Read, Grep and Glob tools and paths written in shell commands. A script that opens a listed file by itself is not caught.
- If the hook cannot run, for example because Python is missing, Claude Code blocks all reads and shell commands until you fix it.
- For secrets, also add a `Read(...)` rule under `permissions.deny` in `.claude/settings.json`, or keep the files outside the project.

Run the hook's tests with `python3 -m pytest tests`. They need pytest.

## If you also use the full plugins

Turn off the Superpowers, Ponytail and P-stack plugins in projects that use this setup. They add their own startup instructions, which compete with `/build-feature`.

## Copied skills

The copied skills are unchanged and MIT licensed. The licence texts are in `.claude/third-party-licenses/`.

- [Superpowers](https://github.com/obra/superpowers) 7.1.0: `brainstorming`, `test-driven-development`, `systematic-debugging`
- [Ponytail](https://github.com/DietrichGebert/ponytail) 5.4.0: `ponytail`, `ponytail-review`
- [P-stack for Claude Code](https://github.com/michael-denyer/pstack-claude) 1.0.1, a port of Lauren Tan's P-stack: `blast-radius`, `technical-writing`, `unslop`
