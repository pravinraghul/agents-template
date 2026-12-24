---
name: spr-setup-project
description: Use when the user wants to prepare a project for the spr commands.
disable-model-invocation: true
---

# Set up this project

Keep everything that the user's files already contain. Add only what is missing.

1. If `.claude/do-not-read.txt` does not exist, create it with exactly this text:

   ```
   # Files and folders that Claude must not read. One per line.
   # The list is empty now, so nothing is blocked.
   #
   # Examples (remove the "# " to use one):
   # private/          a folder with this name, anywhere in the project
   # docs/internal/    this one folder, from the project root
   # *.pem             every file with this ending
   # /srv/lab/keys/    a folder outside the project
   ```

2. Add these lines to `CLAUDE.md` in the project root. Create the file if needed.

   ```
   - Follow the `spr-build-feature` skill for every feature, bug fix, test script or document.
   - For a question, a one-line edit or a rename, answer or edit directly.
   - Reading is blocked for paths in `.claude/do-not-read.txt`. When a read is blocked, tell the user. Do not look for another way to read it.

   ## Project facts

   - Run the tests:
   - Run one test:
   - Build:
   - Test scripts live in:
   ```

3. Fill in the project facts from the repository. Run the test command once to check it. Leave a line blank when you cannot find the answer, and never guess.

Reply with what you added, the facts you filled in, and the lines that are still blank.
