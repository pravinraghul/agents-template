---
name: build-feature
description: Use when adding or changing a feature, writing or changing system test scripts, or fixing a bug in this repository, before any code is written.
argument-hint: "[feature, ticket or bug]"
---

# Build a feature

Task: $ARGUMENTS

Run the steps in order. Load each skill when its step starts, not before. When a skill's own text names a next step or a skill that is not in this list, come back here instead.

## Pick the route

- **Small:** the wanted behaviour is clear and the code change fits in one file, not counting its test and document. Skip steps 1 and 2.
- **Bug:** skip steps 1 and 2 and start with step 5 to find the cause, then do steps 3 and 4.
- **Tests only:** the feature already exists and only its test scripts change. Step 3 is agent `tester`, and step 4 is skipped.
- **Document only:** do steps 8 and 9.
- **Anything else:** do every step.

State the route in one line, then start. If `run_tests.sh` still has no real test command, find it in the repository and fill it in. In an existing repository you do not know yet, run agent `mapper` on the area first.

## Steps

1. **Analyse.** Skill `brainstorming`. Save the approved design in `docs/designs/`. Approval of the design is the go-ahead for steps 2 to 9.
2. **Plan.** Skill `writing-plans`, only when the work has more than one task. Save the plan in `docs/plans/` (not the path the skill names) and add one line per task to `PROGRESS.md`. Execution is decided here: run steps 3 and 4 for each task, one task at a time, giving each task to agent `implementer`.
3. **Write the test first.** Skill `test-driven-development`. Before writing, list the acceptance criteria as numbered, measurable lines (`AC1`, `AC2`). Each one gets a test that names it. When the feature already exists, a new test passes at once, so break the behaviour temporarily, see the test fail, and restore it. Use skill `wizard` for any step that only a person at the bench can do.
4. **Write the minimum code.** Skill `ponytail`.
5. **Debug.** Skill `systematic-debugging`, only when a test fails for a reason you did not expect.
6. **Review.** Agent `code-reviewer`. Fix every "Must fix" and "Should fix", then run the tests again. Send it back once if you fixed a "Must fix".
7. **Verify.** Agent `verifier`. A "FAIL" goes back to step 5.
8. **Write the document.** Agent `doc-writer`, when the change makes an existing document wrong or the user asked for one.
9. **Review the document.** Agent `doc-reviewer`, after step 8. Send its findings to `doc-writer` once.

## What to give an agent

An agent sees none of this conversation. Send only:

- the acceptance criteria, or the path of the design or plan and the task number
- what to look at: the base commit, the changed files, or the document path
- the command that runs the tests

## Finish

Follow skill `verification-before-completion`: run `./run_tests.sh` and read its output before you claim anything. Update `PROGRESS.md` and `HANDOFF.md`. Commit only when the user asks, and never push. Reply with:

- what changed, in one or two lines
- each acceptance criterion with the test that proves it, and the result of the last run
- what the verifier proved and what stays unproven
- open findings you did not fix, and why
