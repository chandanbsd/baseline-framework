# baseline-framework
covers: the whole repository, how to run it and where things are

## What this is

The baseline is six Agent Skills for working with coding agents. `baseline-init` installs and updates the project's instructions, standing interaction rule, check, workflow and templates. The rule applies in every session and tells the agent to answer exploratory questions and wait for a go-ahead before changing files. `baseline-begin` runs the work through the baseline flow and waits for the engineer at each gate. `baseline-brainstorm` helps agree on the end state, and `baseline-documentation` writes from the accepted code. `baseline-design-system` keeps a project’s design system. `baseline-refactor` is a placeholder. The small Python scripts and the baseline check use only the standard library. This repository uses the same baseline layout.

```mermaid
flowchart LR
    ENG["Software Engineer"] --> AG["Coding agent"]
    AG -->|"follows"| SK["skills/<br/>init, begin, brainstorm, design system,<br/>documentation, refactor stub"]
    SK -->|"writes"| PRJ["a project's baseline/ folder"]
    PRJ -->|"standing interaction rules"| AG
    PRJ -->|"pull request"| CI["GitHub Actions<br/>python3 baseline/check.py"]
    CI -->|"pass or fail"| ENG
```

*The skills are read by the agent and write into a project; the one automatic gate is the check on the pull request.*

How it is built is in [the architecture overview](architecture/README.md); to learn it by following one outcome at a time, start at [the course](course/README.md); what it does for a person is in [the features](features/README.md); terms and folders are in [the glossary](reference/glossary.md) and [the file map](reference/file-map.md).

## Prerequisites

| Tool | Needed for | Checked with | How to install |
|---|---|---|---|
| Python 3.9 or later | the scripts, the check and the tests; standard library only | 3.9.6 (`python3 --version`) | from python.org or your package manager |
| git | the documentation skill's diff, and cloning | 2.54.0 (`git --version`) | from git-scm.com or your package manager |
| Node.js with `npx` | installing the skills into a project | v26.13.0 (`node --version`); the install was not run | from nodejs.org or your package manager |
| an agent that reads `SKILL.md` and `AGENTS.md` | using the skills | not checked here | per the agent's own documentation |
| `mmdc` (optional) | rendering Mermaid diagrams locally; CI installs it | 12.2.0 (`mmdc --version`) | `npm install --global @mermaid-js/mermaid-cli@12`, the command the workflow runs (not run) |

No account is needed to run the scripts and the tests.

## Get it running

```mermaid
flowchart LR
    A["clone"] --> B["run the tests"]
    B --> C["run the check"]
    C --> D["dry-run init on a temporary folder"]
    D --> E["install the skills in a project"]
```

1. Clone the repository and change into it.

   ```bash
   git clone git@github.com:chandanbsd/baseline-framework.git
   cd baseline-framework
   ```

   Not run. The URL is the one `git remote get-url origin` gives.

2. Run the tests, from the repository root.

   ```bash
   python3 -m unittest discover -s tests -p '*_test.py'
   ```

   Ran on c611eb8 with 159 tests passing.

3. Run the check.

   ```bash
   python3 baseline/check.py
   ```

   Ran on c611eb8 with these documentation changes. `mmdc` rendered 42 Mermaid blocks, and the check reported zero errors.

4. See what setting up a project would write, without writing it.

   ```bash
   python3 skills/baseline-init/scripts/init.py "$(mktemp -d)" --dry-run
   ```

   Ran on c611eb8. The dry run printed nine `create` lines, including `baseline/interaction/answer-questions-before-acting.md`, then `flow: auto` and `dry run: nothing written`. Add `--flow explicit` to see the other mode.

5. Install the skills into a project, from that project's root, and ask its agent to initialise the baseline there.

   ```bash
   npx skills add chandanbsd/baseline-framework
   ```

   Not run. The command is the one `AGENTS.md` gives.

## Repo map

```text
baseline-framework/
  AGENTS.md              instructions for agents working here
  CLAUDE.md              imports AGENTS.md
  README.md              the root README, the team's own
  baseline.yml           the first design's configuration
  .github/workflows/     baseline.yml: runs the check on pull requests
  baseline/              this repository's own baseline
    baseline.md          the baseline's instructions to agents (owned by the baseline)
    baseline.yml         version, skipped families and the flow mode
    check.py             the check CI runs (owned by the baseline)
    interaction/         standing rules agents read at session start (shipped rules owned by the baseline)
    adr/  standards/     templates only so far
    desired-state/       accepted desired-state files
    docs/                these documents
    flags/               what the documentation agent could not settle
  skills/
    baseline-init/       init.py, update.py, kit.py, assets/kit/, migrations/ (0.2.0-to-0.3.0)
    baseline-begin/      SKILL.md only: starts the flow, runs its stages
    baseline-brainstorm/ next_number.py, the template, two guides
    baseline-design-system/ SKILL.md, the design system template, one guide
    baseline-documentation/ covers.py, one guide per family, flags guide
    baseline-refactor/   placeholder
  tests/                 unittest suites and helpers.py
  tools/                 bump_version.py
  docs/agents/           playbooks for agents working here
  standard/, docs/adr|architecture|course|deploy|features|standards/
                         the first design, kept as an archive
```

The full list, one row per folder, is [the file map](reference/file-map.md).

## Configuration

Nothing here is a secret.

| Name | Purpose | Default | Where set |
|---|---|---|---|
| `baseline_version` | the version the project is at; `update.py` compares it with the installed one | the installed version (0.4.0) | `baseline/baseline.yml` |
| `documents_skipped` | document families that do not apply | `[]`; `[deployment]` in this repository | `baseline/baseline.yml`, from `init.py --skip` |
| `flow` | `auto`: the flow also starts when the engineer requests work and the agent has questions that affect what gets built; `explicit`: only when they run `baseline-begin` or ask for the baseline. Both modes apply the standing interaction rules. | `auto`, including when the key is absent | `baseline/baseline.yml`, from `init.py --flow` or the migration `0.2.0-to-0.3.0` |
| `metadata.version` | the version of a skill; the six must match | `0.4.0` | each `skills/*/SKILL.md`, set by `python3 tools/bump_version.py VERSION` |
| `level:` | how much of a design system is kept up to date: `guidelines`, `renders` or `storybook` | `guidelines` in the template | `baseline/design-system/README.md` and each frontend's own; this repository has none |
| `mmdc` on the `PATH` | when present, the check renders each Mermaid block | optional locally | your environment |
| `CI` or `GITHUB_ACTIONS` | when set, the check starts the renderer's browser with `--no-sandbox` | unset | the CI runner |

## Troubleshooting

| Symptom | Check | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'helpers'` when running a test file | you gave `unittest` a file path | run the `discover` command from step 2, from the repository root |
| `error: ... is already initialised (baseline/baseline.yml exists)` | the repository was set up before | use `update.py plan` instead; see [course 2](course/02-update-a-repository.md) |
| `error: ... missing section "## X"` from the check | the heading is not exactly that line, or is inside a code fence | see [course 3](course/03-check-the-baseline-folder.md) |
| `error: baseline/design-system/...` from the check | no README, no valid `level:` line, or `renders/` is empty | see [course 3](course/03-check-the-baseline-folder.md) |
| `error: ... flow must be one of auto, explicit` | the `flow` line of `baseline/baseline.yml` has another value | write `flow: auto` or `flow: explicit`; see [course 3](course/03-check-the-baseline-folder.md) |
| `notice: mermaid: N block(s) not rendered` | `mmdc` is not on the `PATH` | nothing is wrong; CI renders them |
| the agent ignores the design system | `baseline/baseline.md` is older than 0.4.0 | update the project; see [course 2](course/02-update-a-repository.md) |
| `error: the repo is at X, newer than the installed skills` | the skills are older than the project | update the skills first |
| the agent does not see the baseline instructions | `AGENTS.md` lacks the pointer, or `CLAUDE.md` lacks `@AGENTS.md` | see [set up a repository](features/set-up-a-repository.md) |
| the agent answers a question about a possible change and waits | the standing rule requires authorization to make the proposed change | give an explicit go-ahead when ready. [Discuss a change before acting](features/discuss-a-change-before-acting.md) |
| the agent does not start the flow for a request for work | check the flow mode and the installed instructions | run `baseline-begin` or ask for the baseline to start the flow. [Begin the flow](features/begin-the-flow.md) |
| `interaction/answer-questions-before-acting.md: missing` in the update plan | the installed kit supplies the rule | ask the agent to finish the update after any pending migration. [Update a repository](features/update-a-repository.md) |
