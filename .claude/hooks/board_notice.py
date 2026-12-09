#!/usr/bin/env python3
"""A SessionStart hook that says how many posts of the board are new.

It gives one line: the count of the posts of the last two days, and the
command that shows them. It does not put a post in the context. The agent
reads the board when it needs it.

The name of a post starts with its time, `YYYY-MM-DD-HHMM-`, in UTC. The hook
reads only the names, and keeps no state. It says nothing when no post is
new, and when it has a fault.
"""
import datetime
import json
import os
import re
import sys

DAYS = 2
NAME = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-(\d{2})(\d{2})-.*\.md$")


def main():
    payload = json.load(sys.stdin)
    root = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd()
    board = os.path.join(root, "board")
    if not os.path.isdir(board):
        return
    now = datetime.datetime.now(datetime.timezone.utc)
    new = []
    for name in os.listdir(board):
        match = NAME.match(name)
        if match:
            at = datetime.datetime(*map(int, match.groups()), tzinfo=datetime.timezone.utc)
            if now - at <= datetime.timedelta(days=DAYS):
                new.append(at)
    if not new:
        return
    text = (f"The board has {len(new)} post{'s' if len(new) > 1 else ''} of the last {DAYS} days. "
            f"The newest is of {max(new):%Y-%m-%d %H:%M} UTC. To read them: `python3 scripts/board.py recent`.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a fault of this hook must not stop a session
        print(f"board_notice: {type(error).__name__}: {error}", file=sys.stderr)
    sys.exit(0)
