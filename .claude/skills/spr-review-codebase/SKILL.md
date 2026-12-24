---
name: spr-review-codebase
description: Use when the user wants an existing codebase, or one folder of it, reviewed for problems and for code that is not needed.
argument-hint: "[folder, or empty for everything]"
disable-model-invocation: true
---

# Review an existing codebase

Target: $ARGUMENTS (the whole repository if empty)

Change no code in this command. If a skill or agent named here is listed with the prefix `spr:`, use that one, even if another one has the same short name.

1. **Audit.** Start a `general-purpose` agent on the Sonnet model. Tell it to load the skill `ponytail-audit`, apply it to the target, change no files and return the whole report.
2. **Prove.** Start the agent `verifier`. Give it the test command and, as acceptance criteria, every "Must fix" ("this input gives this wrong result") and every deletion, merge or rewrite ("removing this breaks nothing"). It tries each one in a temporary copy.
3. **Report.** Give the user the audit report with the same finding numbers. After each checked finding, add `Proven`, `Unproven` or `Wrong` and the evidence in one line. Move the `Wrong` ones to the end. Name any script outside this repository that could still use the code to be deleted.

Then ask which numbers to fix. Fix each group of related findings with `spr-build-feature`. Its test comes first, also for a deletion that no test covers.
