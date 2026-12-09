#!/usr/bin/env python3
"""Seal the text of a person, so that an agent cannot change it.

A file that holds the text of a person, or that a person verified, has a seal: the SHA-256 of
its body. The seals are in seals.ledger at the root of the repository. That
file is a ledger: a line is added, and a line is never changed or removed.

  python3 scripts/seal.py check            each seal holds (in scripts/check.py)
  python3 scripts/seal.py list             the sealed files
  python3 scripts/seal.py add FILE...      seal a file that has no seal
  python3 scripts/seal.py move OLD NEW     move a sealed file. The text does not change
  python3 scripts/seal.py reseal FILE      a person only: seal the new text of a file
  python3 scripts/seal.py retire FILE      a person only: end the seal of a file

`check` fails when:

1. the body of a sealed file is not equal to its seal;
2. a sealed file is not there, or it lost the mark of a person;
3. a file has the mark of a person and no seal;
4. a line of the ledger was changed or removed, compared with the base
   revision (--base REF, or SEAL_BASE, or origin/main).

The mark of a person is an actor `human:<id>` in `generated.by` or in a
`verified` entry of the frontmatter. AGENTS.md names the persons of the
instance.

The seal covers the body, which is all text after the frontmatter, and the
two lines of the frontmatter that hold the mark: `generated` and
`verified`. It does not cover the other lines of the frontmatter. It does
not cover the blocks that a script writes, between the markers
`<!-- backlinks -->`, `<!-- catalog -->` and `<!-- linear -->`. Spaces at the end of a line do
not count.

`move` moves the file with git and adds a `move` line to the ledger. The seal
of the new path is the seal of the old path, so the check proves that no word
changed. An agent can thus run it. A link in the body of a sealed file cannot
change, so a move can break such a link: test the links after a move.

`reseal` and `retire` need a terminal and a typed answer. The shell of an
agent has no terminal, so an agent cannot run them. An agent that finds a
broken seal restores the file. It never makes a new seal for changed text.
"""
import hashlib
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "seals.ledger")
HEADER = (
    "# The seals on the text of a person. Rules: scripts/seal.py and SPEC.md.\n"
    "# A line is added. A line is never changed or removed. An agent never adds a `reseal` or a `retire` line.\n"
    "# at\tkind\tsha256\tpath\tnote\n"
)
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
DERIVED = re.compile(r"<!-- (backlinks|catalog|linear) -->.*?<!-- /\1 -->", re.S)
HUMAN = re.compile(r'^(generated|verified):.*\bby:\s*"?human:[\w.-]+', re.M)


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)


def body_hash(path):
    text = open(os.path.join(ROOT, path), encoding="utf-8").read()
    front = FRONT.match(text)
    body = text[front.end():] if front else text
    body = DERIVED.sub("", body)
    marks = [line.rstrip() for line in (front.group(1).split("\n") if front else [])
             if line.startswith(("generated:", "verified:"))]
    lines = [line.rstrip() for line in body.split("\n")]
    sealed = "\n".join(sorted(marks)) + "\n---\n" + "\n".join(lines).strip("\n")
    return hashlib.sha256(sealed.encode("utf-8")).hexdigest()


def has_mark(path):
    text = open(os.path.join(ROOT, path), encoding="utf-8").read()
    front = FRONT.match(text)
    return bool(front and HUMAN.search(front.group(1)))


def parse(text):
    """Return the lines of a ledger, and the current seal of each path."""
    lines = [line for line in text.split("\n") if line and not line.startswith("#")]
    current = {}
    for line in lines:
        parts = line.split("\t")
        if len(parts) < 4:
            raise ValueError(f"not a ledger line: {line[:80]}")
        kind, digest, path = parts[1], parts[2], parts[3]
        if kind == "retire":
            current.pop(path, None)
        elif kind == "move":
            old = parts[4][5:] if len(parts) > 4 and parts[4].startswith("from=") else None
            if old is None or current.get(old) != digest:
                raise ValueError(f"a move line must name a sealed file with the same seal: {line[:80]}")
            current.pop(old)
            current[path] = digest
        elif kind in ("seal", "reseal"):
            current[path] = digest
        else:
            raise ValueError(f"not a kind: {kind}")
    return lines, current


def read_ledger():
    if not os.path.isfile(LEDGER):
        return [], {}
    return parse(open(LEDGER, encoding="utf-8").read())


def append(kind, path, note):
    if not os.path.isfile(LEDGER):
        open(LEDGER, "w", encoding="utf-8").write(HEADER)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    digest = "-" if kind == "retire" else body_hash(path)
    with open(LEDGER, "a", encoding="utf-8") as handle:
        handle.write("\t".join([now, kind, digest, path, note.replace("\t", " ").replace("\n", " ")]) + "\n")
    return digest


def relative(name):
    path = os.path.relpath(os.path.abspath(name), ROOT)
    if path.startswith("..") or not os.path.isfile(os.path.join(ROOT, path)):
        raise SystemExit(f"seal.py: not a file of this repository: {name}")
    return path


def base_ledger(base):
    """The lines of the ledger at the base revision, or None when there is no base."""
    candidates = [base] if base else [os.environ.get("SEAL_BASE"), "origin/main"]
    for ref in candidates:
        if not ref or set(ref) == {"0"}:
            continue
        if git("rev-parse", "--verify", "--quiet", ref + "^{commit}").returncode:
            continue
        shown = git("show", f"{ref}:seals.ledger")
        if shown.returncode:
            return ref, []
        return ref, parse(shown.stdout)[0]
    return None, None


def check(base):
    errors = []
    try:
        lines, current = read_ledger()
    except ValueError as error:
        print(f"ERROR seals.ledger: {error}")
        return 1
    for path, digest in sorted(current.items()):
        if not os.path.isfile(os.path.join(ROOT, path)):
            errors.append(f"{path}: the sealed file is not there. Restore it: git checkout origin/main -- {path}")
        elif body_hash(path) != digest:
            errors.append(f"{path}: the text is not equal to its seal. This is text of a person, and an agent cannot "
                          f"change it. Restore it: git checkout origin/main -- {path}")
        elif not has_mark(path):
            errors.append(f"{path}: the sealed file lost the mark `human:<id>` in its frontmatter")
    tracked = git("ls-files", "-co", "--exclude-standard", "*.md").stdout.split("\n")
    for path in sorted(name for name in tracked if name and os.path.isfile(os.path.join(ROOT, name))):
        if path not in current and has_mark(path):
            errors.append(f"{path}: the file has the mark `human:<id>` and no seal. Run: python3 scripts/seal.py add {path}")
    ref, old = base_ledger(base)
    if old is not None and lines[:len(old)] != old:
        errors.append(f"seals.ledger: a line was changed or removed, compared with {ref}. The ledger only grows. "
                      "Restore it: git checkout origin/main -- seals.ledger, then add your lines again")
    if old is not None:
        for line in lines[len(old):]:
            parts = line.split("\t")
            if parts[1] in ("reseal", "retire"):
                print(f"NOTICE new {parts[1]} of {parts[3]}. Only a person makes one.")
                if os.environ.get("GITHUB_ACTIONS") == "true":
                    print(f"::warning file=seals.ledger,title=Seal ledger::A new {parts[1]} of {parts[3]}. Only a person makes one.")
    for line in errors:
        print("ERROR", line)
    print(f"{len(current)} sealed files, {len(errors)} errors" + (f", ledger compared with {ref}" if ref else ""))
    return 1 if errors else 0


def human_only(action, path):
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise SystemExit(f"seal.py: `{action}` is for a person, in a terminal. An agent cannot run it. "
                         "If you are an agent: restore the file, and tell the person what you wanted to change.")
    print(f"You are about to {action} the seal of:\n  {path}\nThis says that the text there now is text that you wrote or verified.")
    if input("Type the name of the file (no directory) to confirm: ").strip() != os.path.basename(path):
        raise SystemExit("seal.py: not confirmed. Nothing changed.")


def main(argv):
    command, args = (argv[0] if argv else "check"), argv[1:]
    if command == "check":
        base = args[args.index("--base") + 1] if "--base" in args else None
        return check(base)
    _, current = read_ledger()
    if command == "list":
        for path, digest in sorted(current.items()):
            print(digest[:12], path)
        return 0
    if command == "add":
        for name in args:
            path = relative(name)
            if path in current:
                raise SystemExit(f"seal.py: {path} has a seal. Only a person changes it, with `reseal`.")
            if not has_mark(path):
                raise SystemExit(f"seal.py: {path} has no mark `human:<id>` in its frontmatter. Only the text of a person gets a seal.")
            print("sealed", append("seal", path, "")[:12], path)
        return 0
    if command == "move" and len(args) == 2:
        old = os.path.relpath(os.path.abspath(args[0]), ROOT)
        new = os.path.relpath(os.path.abspath(args[1]), ROOT)
        if old not in current:
            raise SystemExit(f"seal.py: {old} has no seal. Move it with git")
        if body_hash(old) != current[old]:
            raise SystemExit(f"seal.py: the text of {old} is not equal to its seal. Restore it first")
        if os.path.exists(os.path.join(ROOT, new)):
            raise SystemExit(f"seal.py: {new} is there")
        os.makedirs(os.path.dirname(os.path.join(ROOT, new)) or ".", exist_ok=True)
        done = git("mv", old, new)
        if done.returncode:
            os.rename(os.path.join(ROOT, old), os.path.join(ROOT, new))
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(LEDGER, "a", encoding="utf-8") as handle:
            handle.write("\t".join([now, "move", current[old], new, "from=" + old]) + "\n")
        print("moved", current[old][:12], old, "->", new)
        return 0
    if command in ("reseal", "retire") and len(args) == 1:
        path = os.path.relpath(os.path.abspath(args[0]), ROOT)
        if path not in current:
            raise SystemExit(f"seal.py: {path} has no seal")
        human_only(command, path)
        print(command, append(command, path, "by a person, in a terminal")[:12], path)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
