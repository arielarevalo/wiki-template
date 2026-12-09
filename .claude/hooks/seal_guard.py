#!/usr/bin/env python3
"""A PreToolUse hook that denies an edit of a sealed file.

A repository can have a seal ledger, `seals.ledger`, at its root. Each line
names a file that holds text that a person wrote or verified. An agent must not
change such a file, and must not change the ledger. This hook denies the
tools Edit, Write, MultiEdit and NotebookEdit on those paths.

A shell command can also write a file, and this hook does not see that. The
check `scripts/seal.py check` finds such a change: the Stop hook
`seal_stop.py` runs it, and the workflow of the repository runs it.

The hook lets the tool run when it cannot decide: no ledger, no path, or a
fault of its own.
"""
import json
import os
import subprocess
import sys

LEDGER = "seals.ledger"


def toplevel(directory):
    done = subprocess.run(["git", "-C", directory, "rev-parse", "--show-toplevel"],
                          capture_output=True, text=True, timeout=5)
    return done.stdout.strip() if done.returncode == 0 else None


def sealed_paths(root):
    current = {}
    with open(os.path.join(root, LEDGER), encoding="utf-8") as handle:
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if line.startswith("#") or len(parts) < 4:
                continue
            if parts[1] == "retire":
                current.pop(parts[3], None)
            elif parts[1] == "move":
                if len(parts) > 4 and parts[4].startswith("from="):
                    current.pop(parts[4][5:], None)
                current[parts[3]] = parts[2]
            else:
                current[parts[3]] = parts[2]
    return current


def main():
    payload = json.load(sys.stdin)
    target = (payload.get("tool_input") or {}).get("file_path") or (payload.get("tool_input") or {}).get("notebook_path")
    if not target:
        return
    target = os.path.realpath(os.path.join(payload.get("cwd") or os.getcwd(), target))
    directory = os.path.dirname(target)
    while directory and not os.path.isdir(directory):
        directory = os.path.dirname(directory)
    root = toplevel(directory) if directory else None
    if not root or not os.path.isfile(os.path.join(root, LEDGER)):
        return
    relative = os.path.relpath(target, os.path.realpath(root))
    if relative == LEDGER:
        reason = ("Blocked: `seals.ledger` is the ledger of the seals on the text of a person. An agent does not edit it. "
                  "To seal a new file with the mark `human:<id>`, run `python3 scripts/seal.py add <file>`. "
                  "Only a person changes or ends a seal, in a terminal.")
    elif relative in sealed_paths(root):
        reason = (f"Blocked: `{relative}` holds text that a person wrote or verified, and it has a seal. "
                  "An agent cannot change it: not a word, not a comma, not its `generated` or `verified` line. "
                  "Put your text in a different file. If the text must change, tell the person what you want to change and why. "
                  "The person makes the change and runs `python3 scripts/seal.py reseal <file>` in a terminal. "
                  "Do not work around this check.")
    else:
        return
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": reason}}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a fault of the guard must not stop all edits
        print(f"seal_guard: {type(error).__name__}: {error}", file=sys.stderr)
    sys.exit(0)
