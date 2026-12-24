---
name: spr-check-requirements
description: Use when the user wants to know whether existing code and tests match a requirement list, specification or ticket.
argument-hint: "[requirements file, or the requirement text]"
disable-model-invocation: true
context: fork
agent: general-purpose
model: sonnet
---

# Check the code and tests against the requirements

Requirements: $ARGUMENTS

If this is empty, look for a requirements or specification file. If there is none, stop and ask for one. Change no files in the project. Work in a temporary copy when you run something that writes.

1. List every requirement with its ID. Number them `R1`, `R2` if they have none. Split a requirement that asks for two things.
2. For each one, find the code and run it with a value on each side of the limit. Record the output.
3. For each one, find the test. In the temporary copy, break the behaviour. The test proves the requirement only if it fails.
4. Go the other way: list behaviour and tests that no requirement asks for.

Reply with:

- **Result:** how many requirements are met and proven by a test, out of how many.
- **Table:** ID, code (`Met`, `Not met`, `Partly`, `Cannot check`), test (`Proves it`, `Weak`, `None`), evidence (`file:line` or output).
- **Not met:** for each, what happens now and what the requirement asks for.
- **Not in the requirements:** the behaviour from step 4.
- **Decide:** requirements that have no number, or that conflict with another source.
- **Not checked:** what needs real hardware or a system that is not here.
