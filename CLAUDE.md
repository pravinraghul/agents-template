# Working in this repository

- Follow the `build-feature` skill for every feature, bug fix, test script or document. The user can also start it with `/build-feature <task>`.
- For a question, a one-line edit or a rename, answer or edit directly.
- Reading is blocked for paths in `.claude/do-not-read.txt`. When a read is blocked, tell the user. Do not look for another way to read it.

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

- Run the tests:
- Run one test:
- Build:
- Test scripts live in:
