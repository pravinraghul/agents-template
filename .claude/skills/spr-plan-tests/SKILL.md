---
name: spr-plan-tests
description: Use when the user wants a system test plan, a list of test cases, or the tests that are missing for a feature or requirement list.
argument-hint: "[feature, requirements file or folder]"
disable-model-invocation: true
---

# Plan the system tests

Subject: $ARGUMENTS

Write a plan, not test code.

1. Read the requirements, the code and the existing tests for the subject. Ask only for a limit or a piece of test equipment that you cannot find and that changes the plan.
2. List what can go wrong, worst first: wrong result at a limit, lost power or connection, timeout, bad input, wrong order of steps, long run time.
3. Choose the fewest tests that cover every requirement and every serious risk. For a limit, test the value, one step below and one step above. Reuse an existing test where it already proves the point.

Save the plan as `docs/test-plans/<subject>.md` with these parts:

- **Covers:** the version, the requirements, and what is left out and why.
- **Tests:** one table, most important first: ID, requirement, what it proves, setup, steps, expected result with a number and unit, how it runs (`script`, `manual`), what it needs (`simulator`, `real hardware`, equipment), state (`exists`, `change`, `new`).
- **Pass rule:** when the whole plan passes, and what stops the run.
- **Open questions:** requirements that cannot be tested as written.

Reply with the path, the number of tests by state, and the open questions. After the user agrees, write the scripts with `spr-build-feature`, one group of tests at a time.
