#!/usr/bin/env python3
"""A SessionStart hook that names each intake with a sweep that is due.

An intake is a page of `intakes/` with a watermark and an interval. Nothing
reads a source when no session is open. Thus this hook only tells the agent,
at the start of a session, which watermark did not move in its interval. It
is a nudge: it blocks nothing.

The hook says nothing when no sweep is due, and when it has a fault.
"""
import json
import os
import subprocess
import sys


def main():
    payload = json.load(sys.stdin)
    root = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd()
    script = os.path.join(root, "scripts", "sweep.py")
    if not os.path.isfile(script):
        return
    done = subprocess.run([sys.executable, script, "due"], capture_output=True, text=True, timeout=10)
    lines = [line for line in done.stdout.strip().split("\n") if line and line != "No sweep is due."]
    if done.returncode or not lines:
        return
    text = ("A sweep is due for these intakes of this repository:\n" + "\n".join(f"- {line}" for line in lines)
            + "\nTell the user, and offer to run the `sweep` skill. Do not start a sweep that the user did not ask for "
              "while a different task is open.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a fault of this hook must not stop a session
        print(f"sweep_nudge: {type(error).__name__}: {error}", file=sys.stderr)
    sys.exit(0)
