# CLAUDE.md

At the start of every session, read `PROGRESS.md` and `HANDOFF.md` before doing anything.

Superpowers is the base workflow. Ponytail keeps each change small and reviews it. P-stack shows what a change could break and proves it works. `wizard` scripts manual bench steps.

## Rules for every session

- Never write code before a failing test exists, except for docs-only work.
- Make the smallest change that passes. No extra abstractions or features nobody asked for.
- Before calling work done, run `./run_tests.sh` and show the output.
- Stop and ask at design approval points. Do not skip the brainstorming check-ins.
- Do not push, force-push, merge or delete branches. Commit only when the user asks.
- After each plan task, update `PROGRESS.md` and `HANDOFF.md`. Start a fresh session when the context gets long.
- Save plans in `docs/plans/` and designs in `docs/designs/`, whatever path a skill names. When a skill points to a skill that is not installed, such as `subagent-driven-development`, `executing-plans`, `using-git-worktrees` or `finishing-a-development-branch`, skip it and go back to your workflow.
- Hooks block pushes, history rewrites and `rm -rf`, and send you back to work when `./run_tests.sh` fails. When a hook blocks you, tell the user. Do not look for another way.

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
| See what a change could break | `blast-radius` | P-stack |
| Prove a test or result is real | `principle-prove-it-works` | P-stack |
| Structure a spec, plan or README | `technical-writing` | P-stack |
| Cut filler from documents | `unslop` | P-stack |
| Script manual bench steps | `wizard` | Matt Pocock |

## Subagents

Give each one only the task, the files and the test command. Run one `implementer` per plan task, then `reviewer`, then the next task. Keep the plan and results in this session, not the code reading.

## Pick the workflow

1. **New feature or test suite:** brainstorming → writing-plans → `implementer` per task (test-driven-development + ponytail; `wizard` for bench steps) → `reviewer` → verification-before-completion.
2. **Existing repo, add a feature:** `mapper` (map + blast-radius) → `./run_tests.sh` for a green baseline → brainstorming → writing-plans → `implementer` per task → full suite again: nothing that passed may fail → `reviewer`.
3. **Bug or failing test:** systematic-debugging (cause first; `wizard` for a bench repro) → failing repro test → ponytail fix → blast-radius on callers → `reviewer` → verification-before-completion.
4. **Tests for old code:** `mapper` (risky paths first) → writing-plans (one task per behaviour) → `tester` per task (test-driven-development, principle-prove-it-works, `wizard`) → technical-writing + unslop for the test spec → `reviewer`.
5. **Refactor or cleanup:** green baseline → `mapper` (blast-radius) → writing-plans (small steps, green after each) → `implementer` per step with ponytail → `reviewer` → verification-before-completion.
6. **Test spec, plan, report or README:** brainstorming (reader and need) → technical-writing → unslop → check every claim against the code and logs.
7. **Reviewing a colleague's change:** blast-radius → ponytail-review → principle-prove-it-works (would their tests fail if the code were wrong?).

## Project facts

Fill these in. Claude reads this file in every session, so keep it short.

- Run the tests: `./run_tests.sh` (set your command in that file)
- Run one test:
- Build:
- Test scripts live in:
