#!/usr/bin/env python3
"""A Stop hook that runs the check of the seals at the end of each turn.

`seal_guard.py` denies an edit of a sealed file by the edit tools. A shell
command can also write a file. This hook finds that change: it runs
`scripts/seal.py check`, and a broken seal blocks the end of the turn.

It blocks one time. The second stop passes, so an agent that cannot fix a
finding is not held in a loop. The workflow of the repository runs the same
check, and it does not pass.

The hook lets the turn end when it cannot decide: no ledger, no script, or a
fault of its own.
"""
import json
import os
import subprocess
import sys

MAX_FINDINGS = 12


def main():
    payload = json.load(sys.stdin)
    if payload.get("stop_hook_active"):
        return
    root = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd()
    script = os.path.join(root, "scripts", "seal.py")
    if not (os.path.isfile(os.path.join(root, "seals.ledger")) and os.path.isfile(script)):
        return
    done = subprocess.run([sys.executable, script, "check"], capture_output=True, text=True, timeout=25)
    found = [line[6:] for line in done.stdout.split("\n") if line.startswith("ERROR")]
    if done.returncode != 1 or not found:
        return
    reason = ("A seal on the text of a person is broken. An agent cannot change that text:\n"
              + "\n".join(f"- {line}" for line in found[:MAX_FINDINGS])
              + ("\n- and more: run `python3 scripts/seal.py check`" if len(found) > MAX_FINDINGS else "")
              + "\nRestore each file now. Do not make a new seal for changed text.")
    print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a fault of this hook must not hold a session
        print(f"seal_stop: {type(error).__name__}: {error}", file=sys.stderr)
    sys.exit(0)
