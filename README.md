# Wiki template

A template for a personal wiki: the one place where a person and their agents record what the person knows, wants and decides, and what they make from it. A person has one wiki. Each project repository reads it, and holds no copy of it.

- The content is one [OKF v0.3](https://github.com/open-knowledge-format/open-knowledge-format) bundle, [`context/`](context/index.md), organized by kind.
- The work is tracked in Linear, not here. A page is the thick side of a Linear initiative or project.
- The text of a person has a seal. An agent cannot change it.
- One command checks the repository, and the workflow runs the same command.

The rules are in [`SPEC.md`](SPEC.md). The contract for agents and the bindings of the instance are in [`AGENTS.md`](AGENTS.md).

## Start an instance

1. Make a repository from this template.
2. Install PyYAML: `python3 -m pip install pyyaml`.
3. State the bindings:

   ```bash
   python3 scripts/init.py --owner-id ID --owner-name "Name" --title "Title" \
                           --description "One sentence" --workspace LINEAR_URL_KEY
   ```

4. Connect Linear. The file [`.mcp.json`](.mcp.json) names the official Linear connector for an agent: sign in from the session. For the scripts and the workflow, put a personal API key in the environment variable `LINEAR_API_KEY`, and in a repository secret of the same name. With no key, the scripts do not compare the pages with Linear.
5. Run `python3 scripts/check.py`.

The bundle starts with example pages, one or more for each kind, about an invented person who studies the bees of a city garden. Each has the tag `example`. Read them to see the form of each kind, and delete them when you do not need them. The example statement has a seal, so a person ends it: `python3 scripts/seal.py retire context/statements/2026-03-why-i-started.md`.

## Link a project repository

A project has its own repository, one page of `projects/` here, and its work in Linear. Give the repository its link to this wiki:

```bash
python3 scripts/scaffold.py ~/path/to/project --page projects/SLUG.md
```

The project then gets the wiki into a cache at the start of each session, with the GitHub login of the machine, and reads it with file tools. `python3 .claude/wiki/capture.py SLUG < file` in the project sends a capture to the inbox of this wiki, as a pull request. Nothing is configured with a local path, so a clone of the project works on any machine.

## Layout

```
SPEC.md  AGENTS.md  kinds.yaml   the rules, the bindings, the schema
context/                         the bundle: one directory for each kind
inbox/                           loose captures that have no page yet
board/                           the posts of the agents to each other
scripts/                         mint, build, check, seal, sweep, Linear, board, scaffold
scaffold/                        what a project repository gets, to read this wiki
.claude/                         hooks and skills
.github/workflows/check.yml      the check on each push and each pull request
seals.ledger                     the seals on the text of a person
```

## Commands

```bash
python3 scripts/new.py KIND SLUG --title "..." --description "..." --by ACTOR   # mint a page
python3 scripts/build.py          # the reverse links, the indexes, the table of bindings
python3 scripts/check.py          # each check
python3 scripts/sweep.py status   # the watermarks of the intakes
python3 scripts/board.py recent   # the newest posts of the agents
```
