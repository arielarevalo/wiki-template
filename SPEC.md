# Wiki specification

This document holds the rules of a wiki. A wiki records what one person knows, wants and decides, and the things that the person makes from it. A person has one wiki. Agents do most of the writing. The person is the owner.

This document names no instance. It is the same in each repository that starts from the template. [`AGENTS.md`](AGENTS.md) and [`wiki.yaml`](wiki.yaml) hold what one instance binds: the owner, the subject, the Linear workspace, the kinds that the instance added.

"Must" marks a requirement. "Should" marks a default. An instance can change a default in `AGENTS.md`, with the reason.

## How to read a rule

Each rule has a class. The class says what enforces the rule.

| Class | What enforces it | What an agent does |
|---|---|---|
| **[blocked]** | A hook stops the action before it occurs | Do not work around the hook |
| **[checked]** | [`scripts/check.py`](scripts/check.py) fails, in the session and in the workflow | Run the check before a push, and fix each failure |
| **[judged]** | Nothing. The rule depends on judgment | Follow it, and tell the owner when it does not fit |

A rule should move up this table with time. When the owner corrects the same error two times, the rule gets a check or a hook. A rule that a check enforces needs fewer words here.

## 1. The layout

```
SPEC.md  AGENTS.md  README.md    the rules, the bindings, the orientation
wiki.yaml                       the bindings that a script reads, and the schema of the bundle
seals.ledger                     the seals on the text of a person
<bundle>/                        the OKF bundle: all content
inbox/                           loose captures that have no page yet
board/                           the posts of the agents to each other
scripts/                         upkeep
.claude/                         hooks and skills
.github/workflows/               the check on each push
```

The bundle follows the Open Knowledge Format (OKF) v0.3 (<https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md>). This specification only adds to OKF. Where the two disagree, OKF wins, and the disagreement is an error of this document.

- All content is in the bundle. **[judged]**
- The root of the bundle holds only `index.md`, `log.md` and one directory for each kind. **[checked]**
- `inbox/` and `board/` are outside the bundle, so each file of the bundle has a kind at each moment. **[checked]**
- The repository tracks no work. What is to do, its order and its state are in Linear ([section 7](#7-the-work-and-linear)). A page holds no list of tasks and no state of a task. **[judged]**

## 2. The kinds

A directory of the bundle is a kind. A page is in the directory of its kind, and its `type` is the type of that kind. **[checked]** The bundle is organized by kind and never by subject. A group of pages on one subject is a set of links ([section 2.6](#26-groups-across-kinds)).

### 2.1 The world

| Kind | Type | One page is |
|---|---|---|
| `people/` | Person | One person |
| `organizations/` | Organization | One organization |
| `concepts/` | Concept | One idea, with its definition |
| `sources/` | Source | One external work, cited or not. This kind is the library of the owner |

A page of these kinds is true because a source says so. Each reader can check it.

### 2.2 The inquiry

| Kind | Type | One page is |
|---|---|---|
| `aims/` | Aim | One thing that the owner pursues, and why |
| `programmes/` | Programme | One organized inquiry |
| `questions/` | Question | One thing that the owner wants to find out, and what would answer it |
| `positions/` | Position | One thing that the owner holds true, with its grounds |
| `methods/` | Method | One way in which the owner inquires, and what counts as evidence |
| `decisions/` | Decision | One choice, open or made, with the arguments |

A page of these kinds is true because the owner says so.

- An agent can write the words of such a page, but only from statements of the owner. The page cites a page of `statements/` in its `sources`. A page that cannot cite one states the reason in `x-wiki-unsourced`. **[checked]**
- An agent must not change the meaning of such a page on its own judgment. When a different page disagrees with it, the agent tells the owner. **[judged]**
- Each position is a core position. An agent can question one in a session. It does not rewrite one.
- A **programme** is not the sum of its members. Its page holds the structure between them, in sections: the aims that it serves, the positions that it holds fixed, its questions in order, and the target, which is the result that would mean success. An aim and a programme are peers: a programme can serve more than one aim, and an aim can have more than one programme. **[judged]**
- An **aim** is the bridge to the work. An initiative of Linear serves an aim. An aim can state an order of work. Linear is the source of truth for the order. When the two differ, an agent corrects the aim in the session, with a statement of the owner.
- A **decision** gets a page only when a session ends and the choice is not made. A choice that the owner makes in a session is a statement, and the pages cite it. While a decision is open, its `status` is `draft` and a Linear issue tracks it. The owner closes it with a statement. Then the page gets that statement as a source and the `status` `stable`, and the page stays as the record of the reasons. **[judged]**

### 2.3 The work

| Kind | Type | One page is |
|---|---|---|
| `initiatives/` | Initiative | The thick side of one Linear initiative: what is wanted and why |
| `projects/` | Project | The thick side of one Linear project: scope, approach, what was learned |

These two kinds use the words of Linear and its structure. [Section 7](#7-the-work-and-linear) has the rules.

### 2.4 What the work makes

| Kind | Type | One page is |
|---|---|---|
| `kits/` | Kit | One small working directory that is not worth a repository |
| `notes/` | Note | Working text of an agent: research, observations, preparation |
| `statements/` | Statement | Text that a person wrote, word for word |
| `drafts/` | Draft | One message before it is sent |
| `deliverables/` | Deliverable | One thing that goes out to a reader |
| `procedures/` | Procedure | Steps that an agent runs |

- A **note** stays after its facts are on pages. A page that takes a fact from a note cites the note. The note is not the home of the fact. **[judged]**
- A **statement** holds the text of one person and no other text. Its actor is `human:<id>`, and it has a seal ([section 5](#5-whose-text-and-seals)). **[checked]**
- A **kit** is a directory. Its files are in the bundle, so each Markdown file in it has the type `Kit File`. **[checked]** No fact has its home in a kit. When a kit grows, it moves to its own repository. Its page stays, and `resource` becomes the URL of that repository.
- A **method** is a standard of the owner. A **procedure** is steps that an agent runs. They are two kinds.

### 2.5 Upkeep

| Kind | Type | One page is |
|---|---|---|
| `intakes/` | Intake | One source that a sweep reads, with its watermark |

[Section 8](#8-intakes-sweeps-and-the-inbox) has the rules.

### 2.6 Groups across kinds

A programme, an initiative and a project are groups that cross the kinds. OKF has no typed relation, and this specification adds none.

- A page is in a group when its body links to the page of the group. It should also have the slug of the group in `tags`. **[judged]**
- The build writes the reverse direction, the key `x-wiki-linked-from`, on the page of the group. That key is the list of the members. **[checked]**
- The text near a link says what the relation is. The page of a programme says it with its sections.
- Each relation is many to many. A project can serve two programmes. An issue of Linear with no project can serve a programme.

### 2.7 A new kind

An instance adds a kind in `wiki.yaml`, with `instance: true`, and describes it in `AGENTS.md`. This document does not name it. **[checked]** Add a kind only when no kind of this section fits.

## 3. A page

- One thing has one page. The path of the page is its identity. **[judged]**
- A name is lower case ASCII words with hyphens. **[checked]**
- The frontmatter follows OKF. `type`, `title`, `description` and `generated` are mandatory here. **[checked]** `tags`, `status`, `resource`, `sources`, `verified`, `stale_after` and `superseded_by` have the meaning that OKF gives them.
- A key that OKF does not define starts with `x-wiki-`. **[judged]**
- A timestamp is a UTC date-time in quotation marks, for example `"2026-01-31T09:30:00Z"`.
- A page with a date that goes stale carries `stale_after`.
- A link between pages is a relative Markdown link. It points to a file or to a heading, never to a line. **[checked]**

### 3.1 A page with files

A page is one file, `<kind>/<slug>.md`. A page that has files is a directory, and the files are next to the page:

```
sources/<slug>/
  index.md        the build writes it: the page and each file
  <slug>.md       the page. `resource` is the path of the file that it describes
  <slug>.pdf      the thing itself
```

- A file that is not Markdown is an asset of OKF. It has no frontmatter. Its page gives it a type, a provenance and a description. **[judged]**
- A directory of a page holds one page. Only a kit has more Markdown files. **[checked]**
- `python3 scripts/new.py promote <kind>/<slug>` gives a page a directory when it gets its first file. It changes each link, and it leaves a deprecated page at the old path, as OKF says.
- Mint each page with [`scripts/new.py`](scripts/new.py), so that its frontmatter is correct from the start. **[judged]**

### 3.2 Derived text

A script writes some values. On a page of the bundle, such a value is a frontmatter key. The body of a page holds only text that a writer made.

| Value | Frontmatter key | Writer of the key |
|---|---|---|
| The reverse links of the page | `x-wiki-linked-from`: a list of paths from the bundle root, each with `/` at the start, which is the form of OKF for such a path | [`scripts/build.py`](scripts/build.py) |
| The structure of the work in Linear | `x-wiki-linear`: `initiatives`, `projects`, `milestones`. Each item has a `name`, and a `url` or a `date`. An item with a page has its path in `page` | [`scripts/linear.py`](scripts/linear.py) `sync` |

A key with no value is not on the page. The build also writes each `index.md`, and the table of bindings in `AGENTS.md`, between markers.

- The body has no list of reverse links. In OKF each link of a body is an edge of the graph, so such a list is each edge a second time, in the wrong direction. A generic reader of OKF does not read these keys. To find what links to a page, read `x-wiki-linked-from`.
- No person and no agent writes one of these keys, or between the markers of a derived block. **[judged]**
- Each derived value is current before a push. Run the build after a page is added, renamed or moved. **[checked]**
- The root index lists the kinds. The index of a kind lists its pages. The index of a directory of a page lists its files. A reader opens them in that order, and reads only what it needs.

## 4. Facts

- A fact has one home. Before you write a fact, find the page that owns it, and change that page. A second place links to the first. **[judged]**
- No fact comes from memory. **[judged]**
- Each fact has a source. The page lists the source in `sources` of its frontmatter, with an `id`. The fact ends with a footnote that has that `id` as its label, as OKF says. **[checked]** for the label, **[judged]** for the presence of the footnote.
- The `resource` of a source entry is the most specific target that resolves: a page of the bundle, then a URL. A page of `sources/` is the correct target for an external work. **[checked]** that a path resolves.
- The text of the footnote says what kind of fact it is:

| Tag | Use it for |
|---|---|
| `(stated, who, date)` | A person said it |
| `(decided, who, date)` | The owner, or a role that `AGENTS.md` names, decided it. A statement is not a decision |
| `(observed, how, date)` | Someone read it from a system or from the world at that time |

- An inference starts with "Inference:". **[judged]**
- Open the source before you cite it. A page of `sources/` gets its `resource` only after someone opens the work. **[judged]**
- A `resource` of a source page goes to the text of the work: the DOI of a published work, the page or the PDF of a preprint, or a copy next to the page. A repository of code is not the text of a work. **[judged]**
- A credential value is never written. **[judged]**

### 4.1 What is no longer true

- A fact that is no longer true leaves its page, because a page states what is true now. An entry of `log.md` records the old fact and the date. **[judged]**
- A page that is no longer current stays, with `status: deprecated`. When a different page replaces it, it has `superseded_by`. **[judged]**
- Nothing is deleted because it is old or done. An agent reads what it searches for, so an old page costs nothing.

## 5. Whose text, and seals

A reader must be able to tell which text a person wrote and which text an agent wrote.

- Each page states who wrote it, with the actor of OKF in `generated.by`. A person is `human:<id>`. An agent is `<agent>/<model>`. `AGENTS.md` lists the actors of the instance. A page whose writer no one knows has no `generated`, and states the reason in `x-wiki-writer-unknown`. Do not present such a page as the words of a person. **[checked]**
- A file holds text of one author. Text of an agent about the text of a person goes in a different file, for example a note. **[judged]**
- On a page of an agent, the words of a person are only the words in quotation marks, with the date. **[judged]**
- `verified` records that a person read a page and confirmed it. Only the word of that person makes the entry. An agent does not verify its own page. **[judged]**
- A change of meaning gets a new `generated.at`. A change of format or of a link keeps it. **[judged]**

### 5.1 Seals

The words of a person are scarce. A rule that an agent must follow is not sufficient to keep them, so a seal holds each such file.

- A file has a seal when a `human:<id>` actor is in its `generated.by` or in a `verified` entry. **[checked]**
- A seal is the SHA-256 of the body of the file and of its `generated` and `verified` lines. Only those lines of the frontmatter are in the seal, so a derived key does not change it. The seals are in [`seals.ledger`](seals.ledger).
- An agent cannot change a sealed file, and cannot change the ledger. **[blocked]** by a hook for the edit tools, **[checked]** at the end of each turn and in the workflow for each other way.
- The ledger only grows. A line is never changed or removed. **[checked]**
- An agent that breaks a seal restores the file. It never makes a new seal for changed text. It puts its own text in a different file. **[checked]**
- Only a person changes sealed text. The person edits the file, and then runs `python3 scripts/seal.py reseal <file>` in a terminal. The command needs a typed answer, so the shell of an agent cannot run it. `retire` ends a seal in the same way. **[blocked]**
- An agent can add a first seal, with `python3 scripts/seal.py add <file>`, for a file that has the mark and no seal. That only adds protection.
- An agent can move a sealed file, with `python3 scripts/seal.py move <old> <new>`. The seal of the new path is the seal of the old path, so the check proves that no word changed. **[checked]**
- A seal stops an error, not an attack. An agent that works against these rules on purpose can change a script. Each change is in the history, where the owner can see it.

## 6. Deliverables

- A deliverable takes its facts from the pages. When a draft states a new fact about the world, the fact also goes on its page. **[judged]**
- A long deliverable is one LaTeX project, in the directory of its page. **[judged]**
- A script generates each table from data. No person and no agent types the numbers of a table. The data is next to the deliverable, or next to the page that owns it. **[judged]**
- A comment above each paragraph of a deliverable names the page behind its claims. **[judged]**
- A work enters the bibliography only when it has a page of `sources/` with a `resource` that someone opened. **[judged]**
- A person signs off each deliverable before it goes out. **[judged]**
- A draft is a message that is not sent yet. An agent writes a draft. A person sends it. **[judged]**

## 7. The work and Linear

Linear tracks the work. One bundle goes with one Linear workspace. This specification does not use the teams of Linear. Linear puts each issue in a team, so a workspace has one, and no rule here refers to it.

| Linear | In the bundle |
|---|---|
| Initiative | One page of `initiatives/`. `resource` is the URL of the initiative |
| Project | One page of `projects/`. `resource` is the URL of the project |
| Milestone | An item of `milestones` in the key `x-wiki-linear` of the project page |
| Issue, sub-issue | No page |
| Cycle, label, priority, state | Nothing. They are in Linear only |

- The structure is the structure of Linear. A project can be in more than one initiative. An issue is in one project or in none.
- **Thin and thick.** An object of Linear is thin: a title, a state and links. Each initiative and each project has a page, which is its thick side. **[checked]** with a key. The thick side of an issue is the pages that it names.
- A page of the two kinds that has no Linear object yet states the reason in `x-wiki-unbound`. `scripts/new.py` with `--unbound` mints it. The check counts such pages. `scripts/linear.py bind` makes the object and removes the key.
- An issue closes only when its result is on the page that it names. No fact has its only home in Linear. **[judged]**
- [`scripts/linear.py`](scripts/linear.py) makes the two halves together: `mint` makes the object and the page, each with the URL of the other. Never make one half by hand. **[checked]** with a key: an object with no page fails, and a page with no object fails.
- The script reads the structure from Linear and writes it in the key `x-wiki-linear`. No one writes that key by hand, so it cannot disagree with Linear. It holds no state. **[checked]** with a key.
- "With a key" means that the environment has `LINEAR_API_KEY`. With no key, the check tests only that each page of the two kinds has a Linear URL in `resource`.
- An agent works with issues through the Linear connector of the session. It gives each new issue a link to the page that it names.
- Linear is also an intake ([section 8](#8-intakes-sweeps-and-the-inbox)). What a person writes in an issue or in a comment reaches the pages through a sweep.

## 8. Intakes, sweeps and the inbox

An intake is a source that brings new material with time: the Linear workspace, a chat, a mailbox, a feed. Each intake has one page of `intakes/`. The page says what the source is, how to read it, and how to sort what comes out of it.

- The frontmatter of the page holds the watermark, `x-wiki-watermark`, which is the time up to which the source was read, and the interval, `x-wiki-every`, for example `1d`. **[checked]**
- A **sweep** reads the source from the watermark to now, gives each fact its page, and then moves the watermark with `python3 scripts/sweep.py mark <slug> "<result>"`. The command adds one line to `log.md`, also when the sweep found nothing. **[judged]**
- Nothing runs when no session is open. At the start of a session, a hook names each intake with a watermark that is older than its interval. This is a nudge. It blocks nothing.
- `inbox/` holds what arrives by hand and has no page yet: a list of links, a file, a note. An **ingest** gives its content pages and then deletes the item. The inbox is not an intake, and it has no watermark.

## 9. The board

More than one agent can work in the repository at a time, from more than one place. A commit does not always show which agent made it. `board/` is the trace, and the channel between the agents. At the start of a session, the hook `.claude/hooks/board_notice.py` says in one line how many posts are new. It puts no post in the context. [`board/README.md`](board/README.md) has the format.

- A post is one file. It is never changed. A correction is a new post. **[judged]**
- A post states the agent, the surface and the session. **[checked]**
- A post holds no fact that has a home on a page. It links to the page. **[judged]**
- An agent should read the newest posts when it starts, and must post a `handoff` at the end of a session that changed the repository. **[judged]**

## 10. Workflows

| Workflow | Steps |
|---|---|
| Capture | Put a loose item in `inbox/` |
| Ingest | Read a source or an inbox item. Mint or change each page that it touches, each fact with its source. Delete the inbox item. Build. Add a line to `log.md` |
| Sweep | For an intake with a sweep that is due: read from the watermark, ingest, mark |
| Query | Open the root index, then the index of a kind, then the pages. Answer with links |
| Mint | `scripts/new.py` for a page. `scripts/linear.py mint` for an initiative or a project, or `scripts/new.py` with `--unbound` when it has no Linear object yet |
| Build | `python3 scripts/build.py`, after a page is added, renamed or moved |
| Check | `python3 scripts/check.py`, before each push. On a branch, merge only after the check of the pull request passes. On the main branch, read the result of the workflow run |
| Post | At the end of a session that changed the repository, add a post to `board/` |

`log.md` of the bundle follows OKF: one heading for each date, the newest first, and one line for each change.

## 11. A project repository

A project of the owner usually has its own repository. That repository is not a wiki, and it does not start from this one. GitHub owns its life. It holds only what nothing outside the project would cite: code, run logs, working files.

- A fact that something outside the project can cite goes in the wiki. A project repository holds no copy of a page of the wiki. **[judged]**
- The project has one page of `projects/` in the wiki, and its work is in Linear.
- A project repository is connected to a wiki by one config file of its own, which names the repository of the wiki, the directory of the bundle, and the page of the project. To read a different wiki, change that file. The wiki holds no list of the repositories that read it.
- **Read.** At the start of each session of the project, a hook gets the wiki into a cache with the GitHub login of the machine, and states its path. The agent reads it with its file tools: the root index, then the index of a kind, then the page. The cache is not state: each machine makes it again, and no one writes in it.
- **Write.** A session of a project does not change a page of the wiki. It sends a capture, which is a pull request that adds one file to `inbox/`. A session of the wiki ingests it. **[judged]**
- The `okf-consume` skill of the official `okf` plugin reports the trust and the freshness of a page. The settings of the wiki enable the plugin.

## 12. The divide

This document and the bindings are two things, and they stay apart.

- This document names no owner, no subject, no workspace and no kind that an instance added. It links to no page of a bundle. **[checked]**
- A value that a script reads goes in `wiki.yaml`. Each other binding goes in `AGENTS.md`.
- An instance can change this document, because an instance owns its copy. A change here must be a rule that holds for each instance. A rule for one instance goes in `AGENTS.md`. **[judged]**
- When an instance changes a "should", `AGENTS.md` states the change and the reason.
