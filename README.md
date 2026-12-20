# Wiki Template

[![Check](https://github.com/arielarevalo/wiki-template/actions/workflows/check.yml/badge.svg)](https://github.com/arielarevalo/wiki-template/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A GitHub template for a personal wiki that agents write and a person owns: one place for what you know, what you want and what you decide, and for what you make from it.

The content is an [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) (OKF) v0.3 bundle: Markdown files with YAML frontmatter, in git. This template adds the parts that OKF leaves to the producer: a taxonomy, the tools to keep it true, and a mechanical guard on the text that you wrote yourself.

## Features

- **An OKF bundle, organized by kind.** Nineteen kinds in five groups: the world, the inquiry, the work, what the work makes, and upkeep. A directory is a kind, and a script mints each page with the correct frontmatter.
- **Rules with teeth.** Each rule of [`SPEC.md`](SPEC.md) states what enforces it: a hook that blocks, a check that fails, or judgment. One command runs every check, and the workflow runs the same command.
- **Seals on your own words.** A file that a person wrote or verified has a hash in a ledger that only grows. An agent cannot edit it: a hook denies the edit, and the check catches every other way.
- **Sources on every fact.** OKF `sources` in the frontmatter and a footnote on the claim, with a tag for what kind of fact it is: stated, decided or observed.
- **No work tracking in files.** Work lives in [Linear](https://linear.app). An initiative or a project has a page as its thick side, and a script keeps the two in step.
- **Sweeps.** A source that brings new material has a page with a watermark. A hook names the stale ones at the start of a session.
- **Derived navigation.** A script writes the reverse links and an index at every level, so an agent reads the root index, then one kind, then one page.
- **A worked example.** The bundle ships with a small invented inquiry that has at least one page of every kind.

## Usage

### Prerequisites

- Python 3.9 or higher, with PyYAML: `python3 -m pip install -r requirements.txt`
- `git`, and the [GitHub CLI](https://cli.github.com/)
- An agent that reads `AGENTS.md`. The hooks and skills are written for [Claude Code](https://claude.com/claude-code)
- Optional: a Linear workspace

### Create your wiki

```bash
gh repo create my-wiki --template arielarevalo/wiki-template --private --clone
cd my-wiki
python3 -m pip install -r requirements.txt
python3 scripts/init.py --owner-id ID --owner-name "Name" --title "Title" \
                        --description "One sentence" --workspace LINEAR_URL_KEY
python3 scripts/check.py
```

`init.py` writes your bindings in [`wiki.yaml`](wiki.yaml), replaces this README with one for your wiki, and removes the `LICENSE` file, because the license of the template is not the license of your content. Keep your wiki private unless you mean to publish it.

Leave out `--workspace` if you have no Linear workspace yet. The table of bindings then says "None yet", and [Connect Linear](#connect-linear) says how to add one later.

### Connect Linear

- To add a workspace after `init.py`, write its URL key in `linear.workspace` of [`wiki.yaml`](wiki.yaml), and run `python3 scripts/build.py`.
- For an agent, [`.mcp.json`](.mcp.json) names the official Linear connector. Sign in from the session.
- For the scripts and the workflow, put a personal API key in the environment variable `LINEAR_API_KEY`, and in a repository secret of the same name.

With no key, the check tests only the form of each binding and says so.

### Link a project repository

A project has its own repository, one page of `projects/` in the wiki, and its work in Linear. It holds no copy of the wiki. Make the repository from [wiki-project-template](https://github.com/arielarevalo/wiki-project-template) and connect it there:

```bash
python3 .claude/wiki/connect.py OWNER/MY-WIKI --page projects/SLUG.md
```

The project gets the wiki into a cache at the start of each session, with the GitHub login of the machine, and sends what it learns to `inbox/` as a pull request. The wiki keeps no list of its projects' repositories.

## What's Included

```
SPEC.md                      the rules. The same in every wiki
AGENTS.md                    the contract for agents, and the bindings of this wiki
wiki.yaml                   the bindings that a script reads, and the schema of the bundle
context/                     the OKF bundle: one directory for each kind
inbox/                       loose captures that have no page yet
board/                       the posts of the agents to each other
scripts/                     init, new, build, check, seal, sweep, linear, board
.claude/hooks/               the seal guard, the seal check at the end of a turn, the sweep nudge, the board notice
.claude/skills/              ingest, sweep, post
.github/workflows/check.yml  the check on each push and each pull request
seals.ledger                 the seals on the text of a person
```

### The kinds

| Group | Kinds | A page is true because |
|---|---|---|
| The world | `people`, `organizations`, `concepts`, `sources` | A source says so |
| The inquiry | `aims`, `programmes`, `questions`, `positions`, `methods`, `decisions` | The owner says so |
| The work | `initiatives`, `projects` | It is the thick side of a Linear object |
| What the work makes | `kits`, `notes`, `statements`, `drafts`, `deliverables`, `procedures` | |
| Upkeep | `intakes` | |

Add your own kinds in `wiki.yaml`. [`SPEC.md`](SPEC.md) has the full rules.

### Commands

```bash
python3 scripts/new.py KIND SLUG --title "..." --description "..." --by ACTOR   # mint a page
python3 scripts/new.py promote KIND/SLUG   # give a page a directory, for its first file
python3 scripts/linear.py mint project SLUG --title "..." --description "..." --by ACTOR
python3 scripts/build.py                   # the reverse links, the indexes, the table of bindings
python3 scripts/check.py                   # every check
python3 scripts/seal.py add FILE           # seal a new file of the text of a person
python3 scripts/sweep.py status            # the watermarks of the intakes
python3 scripts/board.py recent            # the newest posts of the agents
```

### The checks

`python3 scripts/check.py` runs nine checks: the official OKF validator (a warning fails), the kinds, the links, the sources, the derived blocks, the seals, the board, the divide between `SPEC.md` and the bindings, and Linear.

### The example pages

The bundle starts with a small invented inquiry: one person studies which plants the bees of a city garden prefer. Each page has the tag `example`. Read them to see the form of each kind, and delete them when you do not need them. The example statement has a seal, so a person ends it:

```bash
python3 scripts/seal.py retire context/statements/2026-03-why-i-started.md
```

## Design

- **OKF first.** This template only adds to OKF v0.3. Where the two disagree, OKF wins.
- **Taxonomy, not themes.** A directory is a kind, never a subject. A group of pages on one subject is a set of links, and the build writes the reverse direction.
- **One wiki.** A person has one wiki. A project reads it and does not fork it.
- **A seal stops an error, not an attack.** An agent that works against the rules on purpose can change a script. Each change is in the history.
- **A created wiki gets no updates from this template.** It owns its copy of the rules and the scripts.

## Status

The scripts and the checks are tested against the example bundle. `scripts/linear.py` follows the public schema of the Linear GraphQL API and is not yet tested against a live workspace.

## Contributing

Issues and pull requests are welcome. Run `python3 scripts/check.py` before you open a pull request. A change to `SPEC.md` must be a rule that holds for every wiki: the check fails if it names an instance.

## License

[MIT](LICENSE). The license covers the template. Your wiki is yours.
