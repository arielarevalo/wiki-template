# The contract of this repository

This file is the contract for each agent that opens a session here. It holds the bindings of this instance. [`SPEC.md`](SPEC.md) holds the rules, and it is the same in each instance.

## Bindings

The build writes this table from [`wiki.yaml`](wiki.yaml). To change a value, change it there.

<!-- bindings -->
| Binding | Value |
|---|---|
| Title | Robin's garden notes |
| Subject | An example bundle: one person studies which plants the bees of a city garden prefer. Use it to see each kind of page before you write your own. |
| Owner | Robin, the actor `human:robin` |
| Bundle | [`context/`](context/index.md) |
| Extension keys | `x-wiki-<name>` |
| Linear workspace | `example` |
| Kinds that this instance added | None |
<!-- /bindings -->

## Read this first

1. [`SPEC.md`](SPEC.md). The kinds, the format of a page, and the class of each rule.
2. [`context/index.md`](context/index.md). It lists the kinds. The index of a kind lists its pages.
3. The pages of [`context/aims/`](context/aims/index.md) and [`context/programmes/`](context/programmes/index.md), to know what the owner pursues.
4. The newest posts of [the board](board/README.md): `python3 scripts/board.py recent`.
5. The state of the work is in Linear, not here. Read it through the Linear connector.

## Commands

| Task | Command |
|---|---|
| Mint a page | `python3 scripts/new.py KIND SLUG --title "..." --description "..." --by ACTOR` |
| Give a page a directory, when it gets its first file | `python3 scripts/new.py promote KIND/SLUG` |
| Mint an initiative or a project, in Linear and here | `python3 scripts/linear.py mint initiative SLUG ...` |
| Mint an initiative or a project with no Linear object yet | `python3 scripts/new.py projects SLUG ... --unbound "the reason"` |
| Make the Linear object of a page that has none | `python3 scripts/linear.py bind project SLUG` |
| Write the structure of Linear on the bound pages | `python3 scripts/linear.py sync` |
| Write each derived value: the reverse links, each index, the table of bindings | `python3 scripts/build.py` |
| Run each check, before a push | `python3 scripts/check.py` |
| See which intake has a sweep that is due | `python3 scripts/sweep.py status` |
| Move a watermark after a sweep | `python3 scripts/sweep.py mark SLUG "the result"` |
| Seal a new file of the text of a person | `python3 scripts/seal.py add FILE` |
| Read and make posts of the board | `python3 scripts/board.py recent`, `python3 scripts/board.py new ...` |

The skills `ingest`, `sweep` and `post` in [`.claude/skills/`](.claude/skills/) hold the steps of those three workflows.

## Actors

An actor states who or what did an action. Add a row before a new agent writes.

| Actor | Who |
|---|---|
| The owner actor of the table above | The owner |
| `human:robin` | The invented person of the example pages. Not a person of this instance |
| `claude-code/<model>` | Claude Code with that model, for example `claude-code/claude-fable-5-2` |

## Roles that can decide

Only these actors make a `(decided, who, date)` fact.

| Role | Actor |
|---|---|
| Owner | The owner actor of the table above |

## What an agent must not do

- Do not change a sealed file, and do not change [`seals.ledger`](seals.ledger). Put your text in a different file.
- Do not run `seal.py reseal` or `seal.py retire`.
- Do not change the meaning of a page of the inquiry (aims, programmes, questions, positions, methods, decisions) with no statement of the owner.
- Do not track work in a page. Make an issue in Linear.
- Do not send a draft. A person sends.
- Do not write a derived key (`linked-from`, `linear`), and do not write between the markers of a derived block.
- Do not put a binding of this instance in [`SPEC.md`](SPEC.md).

## Overrides

An instance can change a "should" of [`SPEC.md`](SPEC.md). State each change here, with the reason.

None.

## Language and style

Write short, plain sentences. State each binding of style of this instance here.
