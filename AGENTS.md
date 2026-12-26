# Working in this repository (Codex)

At the start of every session, read `PROGRESS.md` and `HANDOFF.md` before doing anything.

Skills live in `.agents/skills/`. When a step names a skill, open its `SKILL.md` and follow it. If a skill points to a skill that is not listed below, such as `subagent-driven-development`, `executing-plans`, `using-git-worktrees` or `finishing-a-development-branch`, skip it and come back to these steps. Save plans in `docs/plans/` and designs in `docs/designs/`, whatever path a skill names.

## Rules for every session

- Never write code before a failing test exists, except for docs-only work.
- Make the smallest change that passes. No extra abstractions or features nobody asked for.
- Before calling work done, run `./run_tests.sh` and show the output.
- Stop and ask at design approval points. Do not skip the brainstorming check-ins.
- Do not push, force-push, merge or delete branches. Commit only when the user asks.
- After each plan task, update `PROGRESS.md` and `HANDOFF.md`. Start a fresh session when the context gets long.
- When the sandbox, a rule in `.codex/rules/` or a git hook refuses a command, tell the user. Do not look for another way.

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

Some skills only start when you name them, for example `$principle-prove-it-works`.

## Pick the workflow

1. **New feature or test suite:** brainstorming → writing-plans (save to `docs/plans/`, one line per task in `PROGRESS.md`) → test-driven-development + ponytail, one task at a time → principle-prove-it-works → ponytail-review → verification-before-completion.
2. **Existing repo, add a feature:** map the repo (modules, build, tests, entry points; no changes) → blast-radius on the area → `./run_tests.sh` for a green baseline → workflow 1 → full suite again: nothing that passed may fail.
3. **Bug or failing test:** systematic-debugging (cause first; wizard for a bench repro) → failing repro test → ponytail fix → blast-radius on callers → ponytail-review → verification-before-completion.
4. **Tests for old code:** map the code and test setup → blast-radius (risky paths first) → writing-plans (one task per behaviour) → test-driven-development + principle-prove-it-works (each test must fail when its behaviour breaks) → technical-writing + unslop for the test spec → ponytail-review.
5. **Refactor or cleanup:** green baseline → blast-radius → writing-plans (small steps, green after each) → ponytail → ponytail-review → verification-before-completion.
6. **Test spec, plan, report or README:** brainstorming (reader and need) → technical-writing → unslop → check every claim against the code and logs.
7. **Reviewing a colleague's change:** blast-radius → ponytail-review → principle-prove-it-works (would their tests fail if the code were wrong?).

## One task per run

For a plan with several tasks, run one fresh session per task:

```
codex exec "Read AGENTS.md, PROGRESS.md and task N of docs/plans/<plan>.md. Do only task N, then update PROGRESS.md and HANDOFF.md."
codex exec --sandbox read-only "Review the last change with ponytail-review and principle-prove-it-works. Report pass or fail with reasons."
```

## Project facts

Fill these in. Keep this file short.

- Run the tests: `./run_tests.sh` (set your command in that file)
- Run one test:
- Build:
- Test scripts live in:
