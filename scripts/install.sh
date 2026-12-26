#!/usr/bin/env bash
# Copy this agent setup into a project and turn on its git hooks.
#
#   scripts/install.sh [--claude | --codex] [project folder]
#
# With no option it copies both the Claude Code and the Codex setup. With no folder it only turns on
# the git hooks in this repository. Files that the project already has are kept, never overwritten.
set -euo pipefail

what=both
folder=
for arg in "$@"; do
  case "$arg" in
    --claude) what=claude ;;
    --codex) what=codex ;;
    -h|--help) sed -n '2,7p' "$0"; exit 0 ;;
    -*) echo "Unknown option: $arg" >&2; exit 2 ;;
    *) folder=$arg ;;
  esac
done

src=$(cd "$(dirname "$0")/.." && pwd)
target=$(cd "${folder:-$src}" && pwd)

kept=()
copy() {  # copy one file or folder from this repository, keeping any different file the project already has
  local file rel
  while IFS= read -r -d '' file; do
    rel=${file#"$src"/}
    case "$rel" in */settings.local.json|*/__pycache__/*) continue ;; esac
    if [ ! -e "$target/$rel" ]; then
      mkdir -p "$(dirname "$target/$rel")"
      cp -p "$file" "$target/$rel"
    elif ! cmp -s "$file" "$target/$rel"; then
      kept+=("$rel")
    fi
  done < <(find "$src/$1" -type f -print0)
}

if [ "$target" != "$src" ]; then
  copy .githooks
  copy PROGRESS.md
  copy HANDOFF.md
  copy docs/plans/README.md
  if [ "$what" != codex ]; then copy .claude; copy CLAUDE.md; fi
  if [ "$what" != claude ]; then copy .agents; copy .codex; copy AGENTS.md; fi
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
  echo "Copied the $what setup into $target."
  if [ ${#kept[@]} -gt 0 ]; then
    echo "Kept your own versions of these files. Merge them by hand if you want the new version:"
    printf '  %s\n' "${kept[@]}"
  fi
fi

chmod +x "$target"/.githooks/* 2>/dev/null || true
if ! top=$(git -C "$target" rev-parse --show-toplevel 2>/dev/null); then
  echo "$target is not a git repository. Run 'git init', then: scripts/install.sh $target"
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
