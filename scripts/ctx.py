"""What each script of this repository shares: the bindings, the pages, the links.

This file is a module. It is not a command.
"""
import os
import re
import subprocess
from urllib.parse import unquote

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESERVED = {"index.md", "log.md"}
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.S | re.M)
INLINE = re.compile(r"`[^`\n]*`")
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
EXTERNAL = re.compile(r"^([a-z][a-z0-9+.-]*:|//)", re.I)
# The blocks that a script writes. No person and no agent writes between these markers.
GENERATED = re.compile(r"\n*<!-- (backlinks|catalog|linear|bindings) -->.*?<!-- /\1 -->\n?", re.S)
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def config():
    with open(os.path.join(ROOT, "wiki.yaml"), encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def bundle_dir(cfg=None):
    return os.path.join(ROOT, (cfg or config())["bundle"])


def read(path):
    """Return the frontmatter of a file as a mapping (or None), and its body."""
    text = open(path, encoding="utf-8").read()
    match = FRONT.match(text)
    if not match:
        return None, text
    try:
        front = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None, text[match.end():]
    return (front if isinstance(front, dict) else None), text[match.end():]


def files(directory):
    """Each file below a directory that git tracks or would track, relative to ROOT."""
    done = subprocess.run(["git", "-C", ROOT, "ls-files", "-co", "--exclude-standard", "--", directory],
                          capture_output=True, text=True)
    return sorted(name for name in done.stdout.split("\n") if name and os.path.isfile(os.path.join(ROOT, name)))


def place(relative, cfg):
    """Say what a Markdown file of the bundle is, from its path below the bundle root.

    Returns (role, kind, slug). The role is one of:
      reserved  index.md or log.md
      page      <kind>/<slug>.md, or <kind>/<slug>/<slug>.md
      part      a second Markdown file in the directory of a page
      stray     a file that has no place
    """
    parts = relative.split("/")
    name = parts[-1]
    if name in RESERVED:
        return "reserved", (parts[0] if len(parts) > 1 else None), None
    if len(parts) < 2 or parts[0] not in cfg["kinds"]:
        return "stray", None, None
    kind = parts[0]
    if len(parts) == 2:
        return "page", kind, name[:-3]
    if len(parts) == 3 and name == parts[1] + ".md":
        return "page", kind, parts[1]
    return "part", kind, parts[1]


def concepts(cfg=None):
    """Each concept of the bundle: path below the bundle root -> (frontmatter, body, role, kind, slug)."""
    cfg = cfg or config()
    out = {}
    for name in files(cfg["bundle"]):
        if not name.endswith(".md"):
            continue
        relative = os.path.relpath(name, cfg["bundle"])
        role, kind, slug = place(relative, cfg)
        if role == "reserved":
            continue
        front, body = read(os.path.join(ROOT, name))
        out[relative] = (front or {}, body, role, kind, slug)
    return out


def derived_key(cfg, name):
    """The frontmatter key of a derived value: `linked-from` or `linear`."""
    return f"x-{cfg['producer']}-{name}"


def set_front(text, key, lines):
    """Return the text with the frontmatter key set to the YAML lines below it, at the end. None removes the key.

    A script owns such a key, so the value has only indented lines."""
    match = FRONT.match(text)
    if not match:
        return text
    kept, skip = [], False
    for line in match.group(1).split("\n"):
        if line.startswith(key + ":"):
            skip = True
            continue
        if skip and line.startswith((" ", "\t")):
            continue
        skip = False
        kept.append(line)
    if lines:
        kept += [key + ":"] + list(lines)
    return "---\n" + "\n".join(kept) + "\n---\n" + text[match.end():]


def front_of(text):
    match = FRONT.match(text)
    data = yaml.safe_load(match.group(1)) if match else None
    return data if isinstance(data, dict) else {}


def prose(body):
    """The body with no generated block and no code. Only this text holds links that a writer made."""
    return INLINE.sub("", FENCE.sub("", GENERATED.sub("\n", body)))


def links(text):
    """Each relative link target of a text, as (path, fragment)."""
    for match in LINK.finditer(text):
        target = match.group(1)
        if EXTERNAL.match(target) or target.startswith("#"):
            continue
        path, _, fragment = target.partition("#")
        yield unquote(path), fragment


def resolve(source, target, cfg):
    """Resolve a link target of a bundle file to a path below the bundle root. None if it leaves the bundle."""
    if target.startswith("/"):
        path = os.path.normpath(target.lstrip("/"))
    else:
        path = os.path.normpath(os.path.join(os.path.dirname(source), target))
    return None if path.startswith("..") else path


def anchor(heading):
    heading = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return heading.replace(" ", "-")


def path_fields(front):
    """The path fields of OKF that a page has: resource, superseded_by, and the resource of each source."""
    out = [front.get(key) for key in ("resource", "superseded_by")]
    sources = front.get("sources") or []
    if isinstance(sources, dict):
        sources = [sources]
    out += [entry.get("resource") for entry in sources if isinstance(entry, dict)]
    return [value for value in out if isinstance(value, str) and value and not EXTERNAL.match(value)
            and not re.search(r"\s", value)]


def source_entries(front):
    sources = front.get("sources") or []
    if isinstance(sources, dict):
        sources = [sources]
    return [entry for entry in sources if isinstance(entry, dict)]


def is_human(front):
    by = (front.get("generated") or {}).get("by") if isinstance(front.get("generated"), dict) else None
    return isinstance(by, str) and by.startswith("human:")
