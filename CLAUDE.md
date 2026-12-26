# Working in this repository

At the start of every session, read `PROGRESS.md` and `HANDOFF.md` before doing anything.

- Follow the `build-feature` skill for every feature, bug fix, test script or document. The user can also start it with `/build-feature <task>`.
- For a question, a one-line edit or a rename, answer or edit directly.
- Reading is blocked for paths in `.claude/do-not-read.txt`. When a read is blocked, tell the user. Do not look for another way to read it.
- Save plans in `docs/plans/` and designs in `docs/designs/`, whatever path a skill names. When a skill points to a skill that is not installed, such as `subagent-driven-development` or `using-git-worktrees`, skip it and go back to your workflow.
- Hooks block pushes, history rewrites and `rm -rf`, and send you back to work when `./run_tests.sh` fails. When a hook blocks you, tell the user. Do not look for another way.

## Rules for every session

- Never write code before a failing test exists, except for docs-only work.
- Make the smallest change that passes. No extra abstractions or features nobody asked for.
- Before calling work done, run `./run_tests.sh` and show the output.
- Stop and ask at design approval points. When the workflow has a brainstorming step, do not skip its check-ins.
- Do not push, force-push, merge or delete branches. Commit only when the user asks.
- After each plan task, update `PROGRESS.md` and `HANDOFF.md`. Start a fresh session when the context gets long.

## Skills (only these are installed)

| Job | Skill | Pack |
| --- | --- | --- |
| Agree the design | `brainstorming` | Superpowers |
| Break work into tasks | `writing-plans` | Superpowers |
| Write the failing test first | `test-driven-development` | Superpowers |
| Find a bug's cause | `systematic-debugging` | Superpowers |
| Check before calling it done | `verification-before-completion` | Superpowers |
| Make the smallest change | `ponytail` | Ponytail |
| Review one change | `ponytail-review` | Ponytail |
| Review a whole codebase | `ponytail-audit` (via `/review-codebase`) | Ponytail |
| See what a change could break | `blast-radius` | P-stack |
| Prove a test or result is real | `principle-prove-it-works` | P-stack |
| Structure a spec, plan or README | `technical-writing` | P-stack |
| Cut filler from documents | `unslop` | P-stack |
| Script manual bench steps | `wizard` | Matt Pocock |

## Agents

`mapper` (Haiku, read-only) maps code and runs blast-radius. `implementer` (Sonnet) does one plan task. `tester` (Haiku) writes and proves tests. `code-reviewer` and `verifier` (Sonnet, read-only) review and prove a change. `doc-writer` and `doc-reviewer` handle documents. Give an agent only the task, the files and the test command.

## Pick the workflow

1. **New feature or test suite:** `/build-feature` → brainstorming → writing-plans → test-driven-development + ponytail (`implementer` per task) → `code-reviewer` → `verifier` → verification-before-completion.
2. **Existing repo, add a feature:** `mapper` (map + blast-radius) → `./run_tests.sh` for a green baseline → `/build-feature` → full suite again: nothing that passed may fail → `code-reviewer` → `verifier`.
3. **Bug or failing test:** systematic-debugging (cause first; `wizard` for a bench repro) → failing repro test → ponytail fix → blast-radius on callers → `code-reviewer` → verification-before-completion.
4. **Tests for old code:** `mapper` (risky paths first) → writing-plans (one task per behaviour) → `tester` (test-driven-development, principle-prove-it-works, `wizard`) → technical-writing + unslop for the test spec → `code-reviewer`.
5. **Refactor or cleanup:** green baseline → `/review-codebase` → blast-radius → writing-plans (small steps, green after each) → ponytail → `code-reviewer` → verification-before-completion.
6. **Test spec, plan, report or README:** `/write-document` → brainstorming (reader and need) → technical-writing → unslop → `doc-reviewer`.
7. **Reviewing a colleague's change:** blast-radius → ponytail-review → principle-prove-it-works (would their tests fail if the code were wrong?).

## Commands

Only the user can start these, except `/build-feature`. When a request fits one, name it.

- `/build-feature <task>`: add a feature, fix a bug or write test scripts.
- `/review-codebase [folder]`: find problems and code that is not needed.
- `/check-requirements [file]`: compare the code and tests with the requirements.
- `/plan-tests [feature or file]`: plan system tests, or find the missing ones.
- `/triage-failures [log]`: group the failures of a test run by cause.
- `/document-codebase [folder]`: write the README, architecture and reference pages.
- `/write-document <what>`: write one report, procedure, bug report or note.

## Project facts

Fill these in. Claude reads this file in every session, so keep it short.

- Run the tests: `./run_tests.sh` (set your command in that file)
- Run one test:
- Build:
- Test scripts live in:
