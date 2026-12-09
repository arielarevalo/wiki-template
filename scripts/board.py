#!/usr/bin/env python3
"""The board of the agents: list the last posts, make a post, check the posts.

  python3 scripts/board.py recent [n]     print the newest n posts (default 5)
  python3 scripts/board.py new --surface app --agent claude-code --session ID \
                               --kind handoff --slug short-name [--re FILE]
  python3 scripts/board.py check          each post has the fields of board/README.md

The surfaces are read from the table "Surfaces" of board/README.md.
"""
import datetime
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARD = os.path.join(ROOT, "board")
KINDS = ["handoff", "note", "question", "reply", "notice"]
NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})-(\d{2})(\d{2})-([a-z0-9]+)-[a-z0-9-]+\.md$")


def surfaces():
    text = open(os.path.join(BOARD, "README.md")).read()
    part = text.split("## Surfaces", 1)[1].split("\n## ", 1)[0]
    return re.findall(r"^\| `([a-z0-9]+)` \|", part, re.M)


def posts():
    return sorted(f for f in os.listdir(BOARD) if f.endswith(".md") and f != "README.md")


def front(path):
    text = open(path).read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    return {k: v.strip().strip('"') for k, v in re.findall(r"^([a-z_]+):\s*(.*)$", m.group(1), re.M)}


def recent(n):
    for name in posts()[-n:][::-1]:
        print("=" * 72)
        print(name)
        print(open(os.path.join(BOARD, name)).read().rstrip())
        print()


def new(args):
    opt = dict(zip(args[::2], args[1::2]))
    need = ["--surface", "--agent", "--session", "--kind", "--slug"]
    missing = [k for k in need if k not in opt]
    if missing:
        sys.exit("missing: " + " ".join(missing))
    if opt["--surface"] not in surfaces():
        sys.exit(f"surface must be one of {surfaces()}. Add a row to board/README.md for a new one.")
    if opt["--kind"] not in KINDS:
        sys.exit(f"kind must be one of {KINDS}")
    if opt["--kind"] == "reply" and "--re" not in opt:
        sys.exit("a reply needs --re FILE")
    now = datetime.datetime.now(datetime.timezone.utc)
    slug = re.sub(r"[^a-z0-9]+", "-", opt["--slug"].lower()).strip("-")
    name = f"{now:%Y-%m-%d-%H%M}-{opt['--surface']}-{slug}.md"
    path = os.path.join(BOARD, name)
    if os.path.exists(path):
        sys.exit(f"{name} exists. Use a different slug.")
    head = [
        "---", "type: Board Post", f"at: {now:%Y-%m-%dT%H:%MZ}", f"agent: {opt['--agent']}",
        f"surface: {opt['--surface']}", f'session: "{opt["--session"]}"', f"kind: {opt['--kind']}",
    ]
    if "--re" in opt:
        head.append(f"re: {opt['--re']}")
    head += ["---", "", "## Did", "", "## Know", "", "## Ask", ""]
    open(path, "w").write("\n".join(head))
    print(os.path.relpath(path, ROOT))


def check():
    errors = []
    known = surfaces()
    names = posts()
    for name in names:
        m = NAME.match(name)
        f = front(os.path.join(BOARD, name))
        if not m:
            errors.append(f"{name}: the name is not YYYY-MM-DD-HHMM-<surface>-<slug>.md")
            continue
        if f is None:
            errors.append(f"{name}: no frontmatter")
            continue
        for key in ["type", "at", "agent", "surface", "session", "kind"]:
            if not f.get(key):
                errors.append(f"{name}: no {key}")
        if f.get("type") != "Board Post":
            errors.append(f"{name}: type must be Board Post")
        if f.get("surface") not in known:
            errors.append(f"{name}: surface {f.get('surface')} is not in board/README.md")
        if f.get("surface") != m.group(4):
            errors.append(f"{name}: the surface in the name is not the surface in the frontmatter")
        if f.get("kind") not in KINDS:
            errors.append(f"{name}: kind must be one of {KINDS}")
        if f.get("kind") == "reply" and f.get("re") not in names:
            errors.append(f"{name}: a reply needs re, with the file name of a post")
        if f.get("at") != f"{m.group(1)}T{m.group(2)}:{m.group(3)}Z":
            errors.append(f"{name}: at must be equal to the time in the name")
    for e in errors:
        print(e)
    print(f"{len(names)} posts, {len(errors)} errors")
    return 1 if errors else 0


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "recent"
    if cmd == "recent":
        recent(int(sys.argv[2]) if len(sys.argv) > 2 else 5)
    elif cmd == "new":
        new(sys.argv[2:])
    elif cmd == "check":
        sys.exit(check())
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
