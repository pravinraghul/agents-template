---
name: spr-build-feature
description: Use when adding or changing a feature, writing or changing system test scripts, or fixing a bug in this repository, before any code is written.
argument-hint: "[feature, ticket or bug]"
---

# Build a feature

Task: $ARGUMENTS

Run the steps in order. Load each skill when its step starts, not before. When a skill's own text names a next step or a skill that is not in this list, come back here instead. If a skill or agent named here is listed with the prefix `spr:`, use that one, even if another one has the same short name.

## Pick the route

- **Small:** the wanted behaviour is clear and the code change fits in one file, not counting its test and document. Skip step 1.
- **Bug:** skip step 1 and start with step 4 to find the cause, then do steps 2 and 3.
- **Tests only:** the feature already exists and only its test scripts change. Do every step, but step 3 covers the test code only.
- **Document only:** do steps 7 and 8.
- **Anything else:** do every step.

State the route in one line, then start. If the test command in `CLAUDE.md` is blank or missing, find it in the repository and fill it in.

## Steps

1. **Analyse.** Skill `brainstorming`. Save the approved design in `docs/designs/`. Approval of the design is the go-ahead for steps 2 to 8.
2. **Write the test first.** Skill `test-driven-development`. Before writing, list the acceptance criteria as numbered, measurable lines (`AC1`, `AC2`). Each one gets a test that names it. When the feature already exists, a new test passes at once, so break the behaviour temporarily, see the test fail, and restore it.
3. **Write the minimum code.** Skill `ponytail`.
4. **Debug.** Skill `systematic-debugging`, only when a test fails for a reason you did not expect.
5. **Review.** Agent `code-reviewer`. Fix every "Must fix" and "Should fix", then run the tests again. Send it back once if you fixed a "Must fix".
6. **Verify.** Agent `verifier`. A "FAIL" goes back to step 4.
7. **Write the document.** Agent `doc-writer`, when the change makes an existing document wrong or the user asked for one.
8. **Review the document.** Agent `doc-reviewer`, after step 7. Send its findings to `doc-writer` once.

## What to give an agent

An agent sees none of this conversation. Send only:

- the acceptance criteria, or the path of the design
- what to look at: the base commit, the changed files, or the document path
- the command that runs the tests

## Finish

Commit only when the user asks. Reply with:

- what changed, in one or two lines
- each acceptance criterion with the test that proves it, and the result of the last run
- what the verifier proved and what stays unproven
- open findings you did not fix, and why
