---
name: spr-document-codebase
description: Use when the user wants documentation built or refreshed for an existing codebase.
argument-hint: "[folder, or empty for everything]"
disable-model-invocation: true
---

# Document an existing codebase

Target: $ARGUMENTS (the whole repository if empty)

If a skill or agent named here is listed with the prefix `spr:`, use that one, even if another one has the same short name.

1. **List.** Find the documents that exist. Compare them with this set, and tell the user in one line which you will create, update or leave out:
   - `README.md`: what it does, how to install, run and test it.
   - `docs/architecture.md`: the parts, how data moves between them, and where to make common changes. One diagram at most.
   - `docs/reference.md`: commands, settings, file formats and public functions, only if someone else calls them.
2. **Write.** Agent `doc-writer`, once for the whole list, so that nothing is explained twice.
3. **Review.** Agent `doc-reviewer`. Send its findings to `doc-writer` once.

Reply with the paths, any `TODO` left, and each place where the code and an old document disagreed. Do not decide that the code is right: the user says which one is wrong.
