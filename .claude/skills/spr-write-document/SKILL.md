---
name: spr-write-document
description: Use when the user wants one document written or updated, such as a test report, test procedure, bug report, release note or design note.
argument-hint: "[kind of document and what it is about]"
disable-model-invocation: true
---

# Write one document

Document: $ARGUMENTS

If a skill or agent named here is listed with the prefix `spr:`, use that one, even if another one has the same short name.

1. Pick the kind and collect its sources. Ask only for a source that you cannot find.

   | Kind | Must contain | Save in |
   | --- | --- | --- |
   | Test report | version, setup, date, command, result of each test, open failures | `docs/reports/` |
   | Test procedure | equipment, setup, numbered steps, expected result per step, clean-up | `docs/procedures/` |
   | Bug report | version, setup, steps, expected, actual, how often, log lines | `docs/bugs/` |
   | Release note | what changed for the user, what to do, known problems | `CHANGELOG.md` |
   | Design note | problem, decision, other options, why | `docs/designs/` |

   Use the project's own folder or template if it has one.
2. Agent `doc-writer`. Give it the kind, the row above, the sources and the path.
3. Agent `doc-reviewer`. Send its findings to `doc-writer` once.

Reply with the path, the reviewer's verdict and any `TODO` left.
