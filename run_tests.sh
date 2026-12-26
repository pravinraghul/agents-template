#!/bin/sh
# The one test command for this project. The Stop hook and the git pre-commit hook run this file.
# Replace the line below with your own, for example: make test, ctest --test-dir build, robot tests/
python3 -m pytest -q tests
