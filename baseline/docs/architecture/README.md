# Architecture
covers: how the baseline skills are built: the five skills, the files init puts in a project, the flow mode and the stages it starts, the check CI runs, and the flows between them

## What the system is

The baseline is five Agent Skills in `skills/`. An agent installs them into a project (`npx skills add chandanbsd/baseline-framework`, per `AGENTS.md`; not run here) and they do four jobs: set up a `baseline/` folder in the project and keep it current (`baseline-init`), carry a piece of work through its stages and stop at each gate until the engineer accepts (`baseline-begin`), ask the engineer questions before code and write down the agreed end state (`baseline-brainstorm`, the first stage), and write the project's documentation from the finished code (`baseline-documentation`, the last stage). The fifth, `baseline-refactor`, is a stub that says it is not implemented. This repository is also a project of its own baseline: its `baseline/` folder is what `init.py` writes, and its `flow` is `auto`.

Most of the system is instructions an agent reads (`SKILL.md` files, reference guides, templates). The order of the stages is written once, in `baseline/baseline.md`, and `baseline-begin` reads it instead of keeping a copy. The only code is a handful of small Python scripts and one check, plus a CI workflow.

| Choice | Where it shows | Why it matters to you |
|---|---|---|
| Python 3.9+, standard library only | every `scripts/*.py`, `baseline/check.py`, `tools/`, `compatibility:` in each `SKILL.md` that has scripts | Nothing to install; a test asserts the `Python 3.9` claim for every skill with a `scripts/` folder. |
| The Agent Skills layout: a folder with `SKILL.md`, `scripts/`, `assets/`, `references/` | `skills/*/` | Any agent that reads `SKILL.md` can load a skill. |
| YAML read by regular expression, not by a YAML library | `baseline/baseline.yml`, `update.py`, `check.py`, `migrate.py` | The three keys (`baseline_version`, `documents_skipped`, `flow`) must stay simple, one per line. |
| One mode switch for the flow, `flow: auto` or `flow: explicit`, with a missing key meaning `auto` | `baseline/baseline.yml`, `baseline/baseline.md`, `init.py --flow`, `check.py` | Whether the flow also starts by itself is one line a team can change; ADRs and standards steer code in both modes. |
| Mermaid for every diagram, checked by `check.py` | `baseline/check.py`, `.github/workflows/baseline.yml` | A diagram with an unknown type fails the check everywhere, and one the renderer rejects fails it in CI. |
| GitHub Actions, with Node 22 and `@mermaid-js/mermaid-cli@12` | `.github/workflows/baseline.yml` | CI renders diagrams; locally the check only tests their form. |

`baseline/adr/` and `baseline/standards/` hold only their `TEMPLATE.md` at this tip, so no choice above has an ADR to link.

## Big picture

```mermaid
flowchart LR
    ENG["Software Engineer<br/>decides, accepts, reviews"]
    AGENT["Coding agent<br/>reads SKILL.md and AGENTS.md"]
    PKG["The five skills<br/>installed into the project"]
    PROJ["A project repository<br/>baseline/ folder and an AGENTS.md pointer"]
    GH["GitHub<br/>pull requests and Actions"]
    ENG -->|"asks, answers, accepts"| AGENT
    AGENT -->|"loads and follows"| PKG
    AGENT -->|"runs scripts, writes files"| PROJ
    PROJ -->|"pull request"| GH
    GH -->|"check result"| ENG
```

*The engineer talks to the agent, not to the skills; the one gate outside the chat is the check that GitHub runs on the pull request.*

```mermaid
flowchart TB
    subgraph PKG["skills/"]
        INIT["baseline-init<br/>init.py, update.py, kit.py, assets/kit/, one migration"]
        BEGIN["baseline-begin<br/>SKILL.md only"]
        BRAIN["baseline-brainstorm<br/>next_number.py, template, two guides"]
        DOC["baseline-documentation<br/>covers.py, six family guides, flags guide"]
        REF["baseline-refactor<br/>stub"]
    end
    subgraph PROJ["a project repository"]
        BASE["baseline/<br/>baseline.md, baseline.yml, check.py,<br/>adr/, standards/, desired-state/, docs/, flags/"]
        PTR["AGENTS.md pointer<br/>CLAUDE.md with @AGENTS.md"]
        WF[".github/workflows/baseline.yml"]
    end
    INIT -->|"init.py creates, update.py replaces"| BASE
    INIT -->|"init.py creates or appends"| PTR
    INIT -->|"init.py creates, update.py replaces"| WF
    BEGIN -->|"reads the stage list and flow, agent writes ADRs and standards"| BASE
    BRAIN -->|"agent writes desired-state files"| BASE
    DOC -->|"agent writes docs/ and flags/"| BASE
    WF -->|"python3 baseline/check.py"| BASE
```

*Everything the baseline writes goes inside `baseline/`; outside it only the pointer, `CLAUDE.md` and the workflow, which GitHub reads from `.github/workflows/`.*

## Components

```mermaid
flowchart LR
    INITPY["init.py"] --> KIT["kit.py"]
    UPDATEPY["update.py"] --> KIT
    KIT -->|"reads"| ASSETS["assets/kit/"]
    UPDATEPY -->|"subprocess, one at a time"| MIG["migrations/FROM-to-TO/migrate.py<br/>0.2.0-to-0.3.0 ships"]
    ASSETS -.->|"copied into a project as"| CHECKPY["baseline/check.py<br/>standalone"]
    COVERS["covers.py<br/>standalone"]
    NEXTN["next_number.py<br/>standalone"]
    BUMP["tools/bump_version.py<br/>standalone"]
    TESTS["tests/"] -.->|"import kit and check, or run the scripts"| KIT
```

*Only the two `baseline-init` scripts share code, through `kit.py`; the skills share nothing with each other.*

| Module | Responsibility |
|---|---|
| `skills/baseline-init/scripts/init.py` | Writes the `baseline/` layout, the workflow and the pointer; never overwrites; `--skip` names the families that do not apply, `--flow` the mode; `--dry-run` writes nothing. |
| `skills/baseline-init/scripts/update.py` | `plan`, `apply`, `finish`: moves a project to the installed version through migrations, then replaces the owned files. |
| `skills/baseline-init/scripts/kit.py` | The six family names, the two flow modes, the three owned files, the header and hash, the `AGENTS.md` pointer, the shipped version, and the text of a new `baseline/baseline.yml`. |
| `skills/baseline-init/assets/kit/` | The bodies init copies: `baseline.md` (which holds the stage list), `check.py`, the workflow, both templates, the pointer. |
| `skills/baseline-init/migrations/` | A contract in `README.md` and one migration, `0.2.0-to-0.3.0/` (`migrate.py` adds `flow: auto`; `MIGRATION.md` has the agent ask the engineer for the mode first). |
| `skills/baseline-begin/` | `SKILL.md` only: reads the stage list in `baseline/baseline.md` and the `flow` mode, runs each stage in order, stops at each gate, writes the decisions PR and the code in the implement stage, and hands documentation to a fresh session or subagent. |
| `skills/baseline-brainstorm/` | `SKILL.md` (the questions protocol; it never starts by itself), `scripts/next_number.py`, `assets/desired-state-template.md`, and two guides: which diagram fits a question, ADR or standard or neither. |
| `skills/baseline-documentation/` | `SKILL.md`, `scripts/covers.py` (lists each document's `covers:` line), one guide per family and one for flags. |
| `skills/baseline-refactor/` | `SKILL.md` only: a placeholder. |
| `baseline/check.py` | The check CI runs. Reads only `baseline/`. The shipped asset with a header line added. |
| `tools/bump_version.py` | Sets `metadata.version` in all five `SKILL.md` files. |
| `tests/` | `unittest` suites; `helpers.py` runs scripts the way an agent does. |
| `AGENTS.md`, `docs/agents/` | Instructions to agents working in this repository. |

The dependency rule is enforced by `tests/skill_spec_test.py`: no file inside a skill contains `../` or `skills/baseline-`, so each skill can be installed alone. Two couplings between skills are tests, not imports. `tests/documentation_test.py` fails if the headings in `baseline-documentation/references/*.md` differ from the ones `check.py` requires, or if a family named by `init.py` has no reference file. `tests/begin_test.py` reads the stage list in the shipped `baseline.md` and fails if it is not numbered 1 to 3 with the skills `baseline-brainstorm`, `baseline-begin` and `baseline-documentation`, if a skill it names has no `SKILL.md`, or if `baseline-brainstorm` or `baseline-documentation` names the other, so the order stays written in one place.

An earlier design's documents (`standard/`, `docs/adr/`, `docs/architecture/`, `docs/course/`, `docs/deploy/`, `docs/features/`, `docs/standards/`) sit in the repository, and no script reads them.

## Key flows

### Init

```mermaid
sequenceDiagram
    participant E as Engineer
    participant A as Agent
    participant S as init.py
    participant R as Repository
    E->>A: initialise the baseline
    A->>E: which document families do not apply
    E->>A: none, or a list
    A->>E: should the flow start only when asked (explicit) or also by itself (auto)
    E->>A: auto, or explicit
    A->>S: init.py REPO --dry-run, with --skip and --flow when chosen
    S-->>A: one line per action, then the flow line, nothing written
    A->>E: shows the lines
    E->>A: yes
    A->>S: init.py REPO
    S->>R: baseline/, workflow, AGENTS.md pointer, CLAUDE.md
    S-->>A: the same lines, exit 0
```

*The dry run and the real run print the same lines, so what the engineer approved is what is written.*

### Update

```mermaid
flowchart TD
    P["update.py plan REPO"] -->|"exit 3"| N["repo is newer than the skills:<br/>update the skills first"]
    P -->|"exit 2"| X["refused: show the message"]
    P -->|"a migration is pending"| M["engineer decides, after the agent follows<br/>MIGRATION.md when the plan names one:<br/>update.py apply REPO ID"]
    M -->|"exit 0, version moves to the migration's target"| P
    M -->|"exit 1, version stays, nothing rolled back"| F["engineer checks git status"]
    P -->|"none pending"| FIN["update.py finish REPO"]
    FIN -->|"exit 4, an owned file was edited"| D["engineer decides:<br/>--discard-edits or leave it"]
    FIN -->|"exit 0"| OK["owned files replaced,<br/>baseline_version is the installed version"]
```

*Migrations run one at a time and in order; the owned files are replaced only once none is pending.*

### The check on a pull request

```mermaid
sequenceDiagram
    participant D as Author
    participant G as GitHub
    participant W as workflow baseline.yml
    participant C as baseline/check.py
    D->>G: opens or updates a pull request
    G->>W: pull_request event
    W->>W: checkout, Python 3.12, Node 22, install mermaid-cli 12
    W->>C: python3 baseline/check.py
    C->>C: flow value, headings, Mermaid blocks, links, empty-family flags
    C-->>W: exit 0 or 1
    W-->>G: check passes or fails
```

*The workflow also runs on pushes to `main` and `master`.*

### Starting the flow

```mermaid
flowchart TD
    Q["the engineer's request"] --> S{"does it start the flow"}
    S -->|"no: explicit without a request for the baseline,<br/>or auto with no questions"| ST["steering only: read baseline/adr/ and<br/>baseline/standards/ before generating code"]
    S -->|"yes: baseline-begin, a request naming the baseline,<br/>or in auto new work with questions"| B["baseline-begin reads baseline/baseline.md<br/>and flow in baseline/baseline.yml"]
    B --> RUN["runs the stage list, top to bottom"]
```

*Steering holds in both modes. In `explicit` nothing starts a stage unless the engineer asks; in `auto` new work with questions also does. A `flow` that is missing means `auto`.*

### The stages and their gates

```mermaid
flowchart TD
    BR["1 baseline-brainstorm, main session<br/>next_number.py gives the number"] --> DS["baseline/desired-state/NNNNN-name.md"]
    DS -->|"gate: engineer accepts the file"| IMP["2 implement, by baseline-begin, same session:<br/>decisions PR if any, then the code, then a report"]
    IMP -->|"gate: engineer accepts the code"| DOC["3 baseline-documentation<br/>fresh session or subagent, no gate"]
    DOC --> OUT["baseline/docs/ and baseline/flags/<br/>one PR per family, then flags; the engineer reviews them"]
```

*Two acceptances gate the flow, and documentation starts only after the second. When the engineer's request raises no questions, stage 1 and its gate are skipped and the request is the contract for stage 2.*

### A documentation run

```mermaid
flowchart TD
    A["fresh agent reads code, ADRs, standards, baseline.yml"] --> B{"which run"}
    B -->|"adopt: no baseline/docs/"| C["document the whole repository,<br/>overlap flags for existing documents"]
    B -->|"update"| D["git diff --name-only BASE...HEAD,<br/>covers.py picks the documents"]
    B -->|"revise: review comments"| E["edit in place,<br/>not-backed flags"]
    C --> F["write families in order"]
    D --> F
    E --> F
    F --> G["run commands that stay in the checkout"]
    G --> H["replace baseline/flags/"]
```

*The families are written in the order architecture, course, features, deployment, reference, readme, and any family in `documents_skipped` is left out.*

## Data

```mermaid
erDiagram
    BASELINE_YML {
        string baseline_version "x.y.z"
        list documents_skipped "family names"
        string flow "auto or explicit, missing means auto"
    }
    OWNED_FILE {
        string path "baseline.md, check.py, workflow"
        string version "from the header line"
        string sha256 "of the body, LF normalised"
    }
    DESIRED_STATE {
        string name "NNNNN-short-name.md"
    }
    DOCUMENT {
        string path "under baseline/docs"
        string covers "line 2"
    }
    FLAG {
        string name "kind-slug.md"
        string about "a family or a path"
    }
    BASELINE_YML ||--o{ OWNED_FILE : "its version is stamped into"
    BASELINE_YML ||--o{ DOCUMENT : "names the families to skip"
    DOCUMENT ||--o{ FLAG : "may be the subject of"
```

*There is no database: every record is a file in the project's repository.*

| File | Written by |
|---|---|
| `baseline/baseline.yml` | `init.py` creates it with all three keys; `update.py` rewrites only the `baseline_version` line; migration `0.2.0-to-0.3.0` appends `flow: auto` when the key is missing |
| `baseline/baseline.md`, `baseline/check.py`, `.github/workflows/baseline.yml` | `init.py` creates them, `update.py finish` replaces them whole |
| `baseline/adr/*.md`, `baseline/standards/*.md` | the agent, from the two templates |
| `baseline/desired-state/NNNNN-name.md` | the agent, from the template, after the engineer's answers |
| `baseline/docs/**`, `baseline/flags/*.md` | the documentation agent |
| `AGENTS.md` | `init.py` appends the pointer once; `update.py` never writes it |

## Interfaces and contracts

Each owned file starts with one header line that records the version and a SHA-256 of everything after that line, so `update.py` can tell an edit from an old version.

```text
<!-- baseline version=0.3.0 sha256=<64 hex digits> -->     baseline/baseline.md
# baseline version=0.3.0 sha256=<64 hex digits>            baseline/check.py and the workflow
```

| Command | Exit codes |
|---|---|
| `init.py TARGET [--skip a,b] [--flow auto\|explicit] [--dry-run]` | 0 done; 2 refused (not a directory, already initialised, unknown family, unknown flow, `baseline` is a file, `AGENTS.md` not UTF-8) |
| `update.py plan REPO` | 0 ok; 1 the next migration's dry run failed; 2 refused; 3 repo newer than the skills |
| `update.py apply REPO ID [--dry-run]` | 0 ok; 1 the migration (or its dry run) failed; 2 not the next pending migration; 3 repo newer than the skills |
| `update.py finish REPO [--discard-edits] [--dry-run]` | 0 ok; 2 migrations pending; 3 repo newer than the skills; 4 an owned file was edited |
| `check.py [REPO] [--no-render]` | 0 passed; 1 failed (including a `flow` that is neither `auto` nor `explicit`); 2 not a directory |
| `migrate.py REPO --dry-run` or `--confirm` | 0 done; 1 `baseline/baseline.yml` is missing or not UTF-8; 2 a bad command line |
| `covers.py REPO` | 0 ok; 2 not a directory |
| `next_number.py REPO` | 0 ok; 2 not a directory |
| `bump_version.py VERSION [--root PATH]` | 0 ok; 2 not a version like 1.2.3 |

The shipped `baseline.md` states the contract between the mode and the agent: `flow` is `auto` or `explicit`, a missing `flow` means `auto`, the flow starts with the `baseline-begin` skill or a request that names the baseline (and, in `auto`, with new work that raises questions), and the list of stages in it is the only place the order is written. No script reads that text: it is followed by the agent, and the only code that touches `flow` is `init.py` with `kit.py` and `migrate.py` (which write it) and `check.py` (which validates it).

A migration is a folder `migrations/FROM-to-TO/` with `migrate.py` (`REPO --dry-run` prints and changes nothing; `REPO --confirm` applies; non-zero on failure) and an optional `MIGRATION.md`. `update.py` runs only the ones with `FROM` at or above the repo's version and `TO` at or below the installed version, in order of `FROM`.

## State machines

An owned file is in one state, reported by `update.py plan`.

```mermaid
stateDiagram-v2
    [*] --> unchanged: init writes it
    unchanged --> edited: body no longer matches its hash
    unchanged --> outdated: header version is older than installed
    outdated --> unchanged: finish
    edited --> unchanged: finish with discard-edits
    unchanged --> missing: the team deletes it
    missing --> unchanged: finish writes baseline.md again
```

*`check.py` and the workflow stay missing when deleted; only `baseline.md` is written again.*

## Failure model

- `init.py` decides every refusal before it writes the first file, and never overwrites: an existing file is reported as `keep`. An unknown flow mode is refused the same way as an unknown family.
- `migrate.py` never overwrites a `flow` that is already set, so the engineer can choose `explicit` before it runs; a second run changes nothing. It keeps the file's line endings and adds a missing final newline before the new line. A missing or non-UTF-8 `baseline/baseline.yml` exits 1 with a message and no traceback.
- `update.py apply` leaves `baseline_version` where it was when a migration exits non-zero, and rolls nothing back; the engineer checks `git status`.
- `update.py finish` stops with exit 4 before writing anything when an owned file was edited. A missing header counts as an edit.
- `check.py` reads files with `errors="replace"`, so an unreadable byte does not crash it. A renderer that cannot run, or takes longer than 180 seconds on a block, is an error for that block. With no `mmdc` on the `PATH` it checks each block's form and says so in a notice.
- Nothing retries, and no script runs in parallel.

## Security

- `update.py apply` runs `migrate.py` with the current Python interpreter. The rule that the engineer approves the dry run first is in `SKILL.md`; the script does not enforce it.
- The header hash has no secret, so it detects an edit and does not prove who made it.
- `check.py` reads only `baseline/`. The one thing it runs on that content is the Mermaid renderer, over each diagram block.
- In CI the workflow installs `@mermaid-js/mermaid-cli` at major version 12 and, when `CI` or `GITHUB_ACTIONS` is set, starts the renderer's browser with `--no-sandbox`. Actions are pinned to `@v7`.

## Quality

`python3 -m unittest discover -s tests -p '*_test.py'` ran on 276c586: 149 tests, OK (init 32, update 26, check 35, documentation 14, migration 16, skill rules 9, begin 7, brainstorm 6, version bump 4). The tests build their repositories in temporary directories and compare file snapshots to prove that dry runs and the read-only scripts write nothing. The check's Mermaid rendering is tested with a fake `mmdc`, so the real renderer is exercised only in CI (not run here).

## Known limits

- `baseline-refactor` does nothing yet. Its `SKILL.md` body still says it is a placeholder "in version 0.2.0", although the skill's version is 0.3.0.
- One migration ships, `0.2.0-to-0.3.0`, and it only adds `flow`. After it, `update.py finish` replaces the owned files and moves the version.
- No code enforces the flow: the mode, the gates and the stage order are instructions an agent follows. `check.py` validates only the value of `flow`.
- `update.py` cannot record that the team keeps an edit to an owned file: `plan` keeps reporting it as edited (`SKILL.md` says recording an override is not built).
- `check.py` verifies the value of `flow`, required headings, diagram form, links inside `baseline/` and `empty-family` flags. It does not check the `covers:` line, the flag files other than `empty-family`, or any document outside `baseline/`.
- A heading counts only when it is the whole line and outside a code fence.
