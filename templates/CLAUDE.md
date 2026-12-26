# CLAUDE.md

At the start of every session, read `PROGRESS.md` and `HANDOFF.md` before doing anything.

This project uses the `agent-workflow` plugin. Before any feature, bug fix, test, refactor, review or document, use its `workflow` skill to pick the workflow.

## Rules for every session

- Never write code before a failing test exists, except for docs-only work.
- Make the smallest change that passes. No extra abstractions or features nobody asked for.
- Before calling work done, run `./run_tests.sh` and show the output.
- Stop and ask at design approval points. Do not skip the brainstorming check-ins.
- Do not push, force-push, merge or delete branches. Commit only when the user asks.
- After each plan task, update `PROGRESS.md` and `HANDOFF.md`. Start a fresh session when the context gets long.
- Hooks block pushes, history rewrites and `rm -rf`, and send you back to work when `./run_tests.sh` fails. When a hook blocks you, tell the user. Do not look for another way.

## Project facts

Fill these in. Claude reads this file in every session, so keep it short.

- Run the tests: `./run_tests.sh` (set your command in that file)
- Run one test:
- Build:
- Test scripts live in:
