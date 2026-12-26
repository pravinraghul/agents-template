"""Stop hook: run ./run_tests.sh before Claude finishes, and send it back to work if the tests fail.

- Runs only when the working tree differs from the last commit and from the last state that passed,
  so a turn that changes no files does not run the tests again.
- Lets the second stop through (stop_hook_active), so it can never loop.
- Does nothing when the project has no run_tests.sh.
Exit code 2 keeps Claude working and shows it the message on stderr.
"""
import hashlib
import json
import os
import signal
import subprocess
import sys
from pathlib import Path

TIMEOUT = 540  # seconds; keep below the hook timeout in settings.json


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True)


def tree_state(root):
    """Return a fingerprint of the uncommitted changes, '' when there are none, or None outside git."""
    status = git(root, "status", "--porcelain", "-z")
    if status.returncode != 0:
        return None
    if not status.stdout.strip():
        return ""
    digest = hashlib.sha256(status.stdout + git(root, "diff", "HEAD", "--binary").stdout)
    for name in git(root, "ls-files", "-o", "--exclude-standard", "-z").stdout.split(b"\0"):
        path = root / os.fsdecode(name)
        if name and path.is_file():
            digest.update(name + path.read_bytes())
    return digest.hexdigest()


def run_tests(root):
    proc = subprocess.Popen(["sh", "run_tests.sh"], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, start_new_session=True)
    try:
        output, _ = proc.communicate(timeout=TIMEOUT)
        return proc.returncode, output
    except subprocess.TimeoutExpired:
        if hasattr(os, "killpg"):
            os.killpg(proc.pid, signal.SIGKILL)  # also stops the test processes that the script started
        else:
            proc.kill()
        proc.communicate()
        return None, ""


def main():
    event = json.load(sys.stdin)
    if event.get("stop_hook_active"):
        return
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ".")
    if not (root / "run_tests.sh").exists():
        return
    state = tree_state(root)
    marker = None
    if state is not None:
        if state == "":
            return
        marker = root / git(root, "rev-parse", "--git-path", "agent-tests-passed").stdout.decode().strip()
        if marker.exists() and marker.read_text() == state:
            return
    code, output = run_tests(root)
    if code is None:
        print(f"./run_tests.sh ran longer than {TIMEOUT} s. Tell the user the tests did not finish.", file=sys.stderr)
        sys.exit(2)
    if code != 0:
        tail = "\n".join(output.splitlines()[-40:])
        print(f"./run_tests.sh failed (exit {code}). Fix it before you finish, "
              f"or tell the user why you cannot.\n{tail}", file=sys.stderr)
        sys.exit(2)
    if marker:
        marker.write_text(state)


if __name__ == "__main__":
    main()
