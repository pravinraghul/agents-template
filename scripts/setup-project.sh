#!/usr/bin/env bash
# Optional: add the project files that a plugin cannot carry, and turn on the git hooks.
#
#   scripts/setup-project.sh <project folder>
#
# Copies CLAUDE.md, PROGRESS.md, HANDOFF.md, docs/plans/, .claude/settings.json (deny and ask rules),
# .githooks/ and a run_tests.sh placeholder. Files that the project already has are kept, never overwritten.
set -euo pipefail

case "${1:-}" in
  ""|-h|--help) sed -n '2,7p' "$0"; exit 0 ;;
esac

src=$(cd "$(dirname "$0")/../templates" && pwd)
target=$(cd "$1" && pwd)

kept=()
place() {  # place <file under templates/> <path in the project>
  local from="$src/$1" to="$target/$2"
  if [ ! -e "$to" ]; then
    mkdir -p "$(dirname "$to")"
    cp -p "$from" "$to"
  elif ! cmp -s "$from" "$to"; then
    kept+=("$2")
  fi
}

place CLAUDE.md CLAUDE.md
place PROGRESS.md PROGRESS.md
place HANDOFF.md HANDOFF.md
place docs/plans/README.md docs/plans/README.md
place settings.json .claude/settings.json
place githooks/pre-commit .githooks/pre-commit
place githooks/pre-push .githooks/pre-push
if [ ! -e "$target/run_tests.sh" ]; then
  cat > "$target/run_tests.sh" <<'EOF'
#!/bin/sh
# The one test command for this project. The Stop hook and the git pre-commit hook run this file.
# Replace the two lines below with your own, for example: make test, ctest --test-dir build, robot tests/
echo "No test command yet: edit run_tests.sh" >&2
exit 1
EOF
  chmod +x "$target/run_tests.sh"
fi
chmod +x "$target"/.githooks/*

echo "Added the project files to $target."
if [ ${#kept[@]} -gt 0 ]; then
  echo "Kept your own versions of these files. Merge them by hand if you want the new version:"
  printf '  %s\n' "${kept[@]}"
fi

if ! top=$(git -C "$target" rev-parse --show-toplevel 2>/dev/null); then
  echo "$target is not a git repository. Run 'git init', then run this script again."
  exit 0
fi
top=$(cd "$top" && pwd)
hooks=.githooks
[ "$target" = "$top" ] || hooks="${target#"$top"/}/.githooks"
current=$(git -C "$top" config --get core.hooksPath || true)
if [ -n "$current" ] && [ "$current" != "$hooks" ]; then
  echo "Git hooks are NOT on: core.hooksPath is already '$current'. Call $hooks/pre-commit and $hooks/pre-push from your hooks, or run: git config core.hooksPath $hooks"
  exit 0
fi
if ls "$top"/.git/hooks 2>/dev/null | grep -qv '\.sample$'; then
  echo "Note: hooks in .git/hooks stop running once core.hooksPath is set. Move them to $hooks if you still need them."
fi
git -C "$top" config core.hooksPath "$hooks"
echo "Git hooks are on: pre-commit runs ./run_tests.sh, pre-push refuses pushes (ALLOW_PUSH=1 git push to push)."
