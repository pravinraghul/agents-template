---
name: spr-triage-failures
description: Use when a test run, nightly run or log has several failures and the user wants to know the causes and what to do first.
argument-hint: "[log file or folder]"
disable-model-invocation: true
context: fork
agent: general-purpose
model: sonnet
---

# Sort the failures of a test run

Logs: $ARGUMENTS

If this is empty, use the newest test logs in the repository. If there are none, stop and ask for them. Change no files.

1. Search the logs for failures first. Read only the lines around each one, not whole logs.
2. Compare with the other runs that you have: new, repeated, or failing only sometimes.
3. Group failures that share one cause. Read the test and the code behind each group.
4. Give each group one class: `Product`, `Test script`, `Setup` (bench, port, tool, network) or `Unknown`. Use `Unknown` when the log does not prove the class, and name the one check that would settle it.

Never suggest a wider tolerance, a retry, a skip or a new expected value unless the requirement supports it.

Reply with:

- **Summary:** number of failures, number of causes, and what to do first.
- **Table:** cause, class, tests, runs (such as 2 of 2), the log line that shows it, next action.
- **Bug reports:** for each `Product` cause: title, version, setup, steps, expected, actual, log line.
- **Not known:** what the logs do not contain.
