#!/usr/bin/env python3
"""Run each check of the repository. One command for each agent and for the workflow.

  python3 scripts/check.py

Exit code 1 if a check fails. The script changes no tracked file.

The checks:

 1. okf      The validator of the official `okf` plugin on the bundle. An
             error or a warning fails the check.
 2. kinds    Each Markdown file of the bundle has a place in a kind of
             kinds.yaml, and the frontmatter of that kind.
 3. links    Each relative Markdown link of the repository resolves. A post
             of the board is not checked: a post is never changed.
 4. sources  Each footnote of a page names a source of its frontmatter, and
             each source path resolves. A page that only the owner decides
             cites a statement, or states in `x-<producer>-unsourced` why it
             cites none.
 5. build    Each derived block is current (scripts/build.py --check).
 6. seals    No agent changed the text of a person (scripts/seal.py check).
 7. board    The posts of the agents (scripts/board.py check).
 8. divide   SPEC.md names nothing that this instance binds.
 9. linear   Each initiative page and project page agrees with Linear
             (scripts/linear.py check). With no LINEAR_API_KEY, only the form
             of the binding is checked.

An instance adds its own checks with the key `checks` of kinds.yaml: a list
of [name, script of scripts/, argument, ...].

The validator is not in this repository. The script uses the copy at the
commit OKF_PLUGIN_REF, in .cache/okf-plugin, which git ignores. If the copy is
not there, the script gets that one commit from GitHub. The validator needs
PyYAML (pip install pyyaml).
"""
import datetime
import json
import os
import re
import subprocess
import sys

import ctx

ROOT = ctx.ROOT
# The commit of open-knowledge-format/open-knowledge-format that holds the
# validator. Change it only after you read the diff of `validate.py`.
OKF_PLUGIN_REF = "527e81aff55992be21507e97004286789126f88c"
OKF_PLUGIN_URL = "https://github.com/open-knowledge-format/open-knowledge-format.git"
PLUGIN = os.path.join(ROOT, ".cache", "okf-plugin")
VALIDATOR = os.path.join(PLUGIN, "skills", "okf-generate", "scripts", "validate.py")
SKIP_DIRS = {".git", ".cache", ".venv", "node_modules", "__pycache__"}
FOOTNOTE = re.compile(r"\[\^([^\]\s]+)\]")
EVERY = re.compile(r"^\d+[hd]$")


def git(*args, cwd=ROOT):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def validator():
    if os.path.isfile(VALIDATOR) and git("rev-parse", "HEAD", cwd=PLUGIN).stdout.strip() == OKF_PLUGIN_REF:
        return VALIDATOR
    os.makedirs(PLUGIN, exist_ok=True)
    for step in (("init", "--quiet"), ("fetch", "--quiet", "--depth", "1", OKF_PLUGIN_URL, OKF_PLUGIN_REF),
                 ("checkout", "--quiet", "--force", "FETCH_HEAD")):
        done = git(*step, cwd=PLUGIN)
        if done.returncode:
            raise RuntimeError(f"git {step[0]} of the okf plugin failed: {done.stderr.strip()[:300]}")
    return VALIDATOR


def okf(cfg):
    done = subprocess.run([sys.executable, validator(), ctx.bundle_dir(cfg), "--json"], capture_output=True, text=True)
    if done.returncode == 2 or not done.stdout.strip():
        return [(done.stderr.strip() or "the validator gave no report")[:400]], ""
    report = json.loads(done.stdout)
    bad = [f for f in report.get("findings", []) if f.get("level") in ("error", "warning")]
    errors = [f"{cfg['bundle']}/{f.get('path')}:{f.get('line') or 1} {f.get('level')} {f.get('code')}: {f.get('message')}"
              for f in bad]
    return errors, f"OKF {report.get('okf_version')}, {report.get('files_checked')} files"


def timestamp(value):
    if isinstance(value, datetime.datetime):
        return True
    try:
        datetime.datetime.strptime(str(value), "%Y-%m-%dT%H:%M:%SZ")
        return True
    except ValueError:
        return False


def kinds(cfg):
    errors, unbound = [], []
    bundle, pages = cfg["bundle"], ctx.concepts(cfg)
    prefix = f"x-{cfg['producer']}-"
    for name in os.listdir(ctx.bundle_dir(cfg)):
        full = os.path.join(ctx.bundle_dir(cfg), name)
        if os.path.isdir(full) and name not in cfg["kinds"] and not name.startswith("."):
            errors.append(f"{bundle}/{name}/: not a kind of kinds.yaml")
        if os.path.isfile(full) and name not in ctx.RESERVED:
            errors.append(f"{bundle}/{name}: only index.md and log.md are in the root of the bundle. Give the file a kind")
    for path, (front, _body, role, kind, slug) in sorted(pages.items()):
        where = f"{bundle}/{path}"
        if role == "stray":
            errors.append(f"{where}: the file is in no kind")
            continue
        spec = cfg["kinds"][kind]
        if not ctx.SLUG.match(slug):
            errors.append(f"{where}: the name `{slug}` is not lower case words with hyphens")
        if role == "part":
            want = spec.get("part_type")
            if not want:
                errors.append(f"{where}: a page of `{kind}/` has one Markdown file. Move this file to its own kind")
            elif front.get("type") != want:
                errors.append(f"{where}: type must be `{want}`")
            continue
        if front.get("type") != spec["type"]:
            errors.append(f"{where}: type must be `{spec['type']}`")
        for key in ("title", "description"):
            if not front.get(key):
                errors.append(f"{where}: no {key}")
        by = (front.get("generated") or {}).get("by") if isinstance(front.get("generated"), dict) else None
        if not by and not front.get(prefix + "writer-unknown"):
            errors.append(f"{where}: no generated.by. Each page states who wrote it, "
                          f"or states in `{prefix}writer-unknown` why no one knows")
        if spec.get("writer") == "person" and not ctx.is_human(front):
            errors.append(f"{where}: a page of `{kind}/` is the text of a person. generated.by must be `human:<id>`")
        if spec.get("linear") and front.get("status") != "deprecated":
            if front.get(prefix + "unbound"):
                unbound.append(where)
            elif not str(front.get("resource") or "").startswith("https://linear.app/"):
                errors.append(f"{where}: no binding. `resource` must be the URL of the Linear {spec['linear']}. "
                              f"Mint the page with scripts/linear.py")
        if kind == "intakes" and front.get("status") != "deprecated":
            if not timestamp(front.get(prefix + "watermark")):
                errors.append(f"{where}: `{prefix}watermark` must be a UTC date-time, for example \"2026-01-01T00:00:00Z\"")
            if not EVERY.match(str(front.get(prefix + "every") or "")):
                errors.append(f"{where}: `{prefix}every` must be an interval, for example 1d or 12h")
        if path.count("/") == 1 and os.path.isdir(os.path.join(ctx.bundle_dir(cfg), kind, slug)) \
                and front.get("status") != "deprecated":
            errors.append(f"{where}: `{kind}/{slug}/` is there too. One of the two pages must be a deprecated page")
    note = f", {len(unbound)} pages of the work have no Linear object and say why" if unbound else ""
    return errors, f"{len(pages)} pages{note}"


def links(_cfg):
    errors, count = [], 0
    anchors = {}

    def anchors_of(path):
        if path not in anchors:
            text = ctx.GENERATED.sub("\n", open(path, encoding="utf-8", errors="replace").read())
            anchors[path] = {ctx.anchor(h) for h in re.findall(r"^#+ (.*)$", text, re.M)} | {"linked-from", "in-linear"}
        return anchors[path]

    board = os.path.join(ROOT, "board")
    for directory, subdirs, names in os.walk(ROOT):
        subdirs[:] = [d for d in subdirs if d not in SKIP_DIRS]
        for name in sorted(names):
            if not name.endswith(".md"):
                continue
            if directory == board and name != "README.md":
                continue  # a post is never changed, so its links are those of its day
            path = os.path.join(directory, name)
            text = ctx.INLINE.sub("", ctx.FENCE.sub("", open(path, encoding="utf-8", errors="replace").read()))
            for target, fragment in ctx.links(text):
                count += 1
                if not target:
                    continue
                base = ROOT if target.startswith("/") else directory
                full = os.path.normpath(os.path.join(base, target.lstrip("/")))
                if not os.path.exists(full):
                    errors.append(f"{os.path.relpath(path, ROOT)}: no file at {target}")
                elif fragment and full.endswith(".md") and fragment not in anchors_of(full):
                    errors.append(f"{os.path.relpath(path, ROOT)}: no heading #{fragment} in {target}")
    return errors, f"{count} relative links"


def sources(cfg):
    errors, count, unsourced = [], 0, []
    bundle, pages = cfg["bundle"], ctx.concepts(cfg)
    for path, (front, body, role, kind, _slug) in sorted(pages.items()):
        where = f"{bundle}/{path}"
        entries = ctx.source_entries(front)
        ids = {str(entry.get("id")) for entry in entries if entry.get("id")}
        for label in sorted(set(FOOTNOTE.findall(ctx.prose(body)))):
            count += 1
            if label not in ids:
                errors.append(f"{where}: the footnote [^{label}] names no `id` in `sources` of the frontmatter")
            elif not re.search(rf"^\[\^{re.escape(label)}\]:", body, re.M):
                errors.append(f"{where}: the footnote [^{label}] has no definition line")
        cited = []
        for value in ctx.path_fields(front):
            resolved = ctx.resolve(path, value, cfg)
            if resolved is None or not os.path.exists(os.path.join(ctx.bundle_dir(cfg), resolved)):
                errors.append(f"{where}: the path field `{value}` resolves to no file of the bundle")
            else:
                cited.append(resolved)
        spec = cfg["kinds"].get(kind) or {}
        if role == "page" and spec.get("authority") == "owner" and front.get("status") != "deprecated":
            open_decision = kind == "decisions" and front.get("status") == "draft"
            if front.get(f"x-{cfg['producer']}-unsourced"):
                unsourced.append(where)
            elif not open_decision and not any(c.startswith("statements/") for c in cited):
                errors.append(f"{where}: a page of `{kind}/` changes only on a statement of the owner. "
                              f"Cite a page of `statements/` in `sources`")
    note = f", {len(unsourced)} pages of the inquiry cite no statement and say why" if unsourced else ""
    return errors, f"{count} footnotes{note}"


def divide(cfg):
    errors = []
    text = open(os.path.join(ROOT, "SPEC.md"), encoding="utf-8").read()
    bound = {"the owner actor": cfg["owner"], "the title": cfg["title"]}
    for label, value in bound.items():
        if value and value in text:
            errors.append(f"SPEC.md: names {label} of this instance, `{value}`. A binding goes in AGENTS.md or kinds.yaml")
    if re.search(rf"\b{re.escape(cfg['owner_name'])}\b", text):
        errors.append(f"SPEC.md: names the owner, `{cfg['owner_name']}`. SPEC.md names no instance")
    for kind, spec in cfg["kinds"].items():
        if spec.get("instance") and re.search(rf"\b{re.escape(kind)}/", text):
            errors.append(f"SPEC.md: names `{kind}/`, a kind that this instance added. Describe it in AGENTS.md")
    for target, _ in ctx.links(ctx.INLINE.sub("", ctx.FENCE.sub("", text))):
        if os.path.normpath(target).split(os.sep)[0] == cfg["bundle"]:
            errors.append(f"SPEC.md: links to `{target}`, a file of the bundle. SPEC.md links to no page of an instance")
    return errors, "SPEC.md names no instance" if not errors else ""


def script(*args):
    def run(_cfg):
        done = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", args[0]), *args[1:]],
                              capture_output=True, text=True)
        lines = [line for line in (done.stdout + done.stderr).strip().split("\n") if line]
        return (lines[:-1][-40:] or lines if done.returncode else []), (lines[-1] if lines else "")
    return run


CHECKS = (
    ("okf", okf),
    ("kinds", kinds),
    ("links", links),
    ("sources", sources),
    ("build", script("build.py", "--check")),
    ("seals", script("seal.py", "check")),
    ("board", script("board.py", "check")),
    ("divide", divide),
    ("linear", script("linear.py", "check")),
)


def main():
    cfg = ctx.config()
    failed = []
    # An instance adds its own checks in kinds.yaml: `checks: [[name, script, argument, ...], ...]`.
    extra = tuple((item[0], script(*item[1:])) for item in cfg.get("checks") or [])
    for name, check in CHECKS + extra:
        try:
            errors, summary = check(cfg)
        except Exception as error:  # a check that cannot run is a failed check
            errors, summary = [f"{type(error).__name__}: {error}"], ""
        for line in errors[:60]:
            print(f"  {line}")
            if os.environ.get("GITHUB_ACTIONS") == "true":
                print(f"::error title={name}::{line}")
        if len(errors) > 60:
            print(f"  and {len(errors) - 60} more")
        print(f"{'FAIL' if errors else 'ok  '} {name:8s} {summary if not errors else str(len(errors)) + ' errors'}")
        if errors:
            failed.append(name)
    if failed:
        print(f"\n{len(failed)} of {len(CHECKS) + len(extra)} checks failed: {', '.join(failed)}")
        return 1
    print(f"\n{len(CHECKS) + len(extra)} checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
