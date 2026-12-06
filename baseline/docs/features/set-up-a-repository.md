# Set up a repository
covers: what the engineer sees when an agent sets a repository up for the baseline, and what lands in it

## What it is and why

The engineer asks their agent to initialise the baseline. The agent asks which document families to skip and how the flow should start, previews the files, and writes them after approval. The `AGENTS.md` pointer leads every session to the baseline instructions and standing interaction rule. It also directs agents to read ADRs and standards before code and the design system before UI code. The setup also installs a check, decision and coding standard templates, and a CI workflow.

## Who can use it

The engineer, by asking an agent that has the `baseline-init` skill. There are no accounts or roles: anything that can run Python 3.9 or later on the repository can run the script.

## What a person can do

```mermaid
flowchart LR
    A["ask: initialise the baseline"] --> B["answer: which families do not apply<br/>(usually none)"]
    B --> F["answer: does the flow start only when asked<br/>(explicit) or also by itself (auto)"]
    F --> C["read the dry run:<br/>create, keep, append, note, flow"]
    C -->|"yes"| D["the files are written<br/>nothing is committed"]
    C -->|"no"| E["nothing is written"]
```

*Nothing is written until the second yes, and nothing is ever committed.*

- **Skip families.** The six are `readme`, `architecture`, `course`, `features`, `deployment` and `reference`. A skipped family is recorded in `baseline/baseline.yml`, so the check and the documentation skill leave it out.
- **Choose how the flow starts.** Use the default `auto` to also start the flow when you request work and the agent has questions that affect what gets built. With `explicit`, run `baseline-begin` or ask for the baseline to start the flow. The dry run shows the selected `flow:` value. The same interaction and steering rules apply in both modes.
- **Read the lines.** `create` is a new file, `keep` an existing one that stays as it is, `append` an `AGENTS.md` that gets the pointer added at its end.
- **See what was written.**

| File | What it is |
|---|---|
| `baseline/baseline.md` | the baseline's instructions to agents, including the stages of the flow; replaced whole on update |
| `baseline/interaction/answer-questions-before-acting.md` | the standing rule agents read at session start |
| `baseline/check.py` | the check CI runs |
| `.github/workflows/baseline.yml` | runs the check on pull requests |
| `baseline/baseline.yml` | the project's own settings: version, skipped families and the flow mode |
| `baseline/adr/TEMPLATE.md`, `baseline/standards/TEMPLATE.md` | where decisions and standards start |
| `AGENTS.md` | gets a four-line pointer to `baseline/baseline.md` |
| `CLAUDE.md` | created with `@AGENTS.md` when absent |

## When things go wrong

| What the person sees | What it means | What they can do |
|---|---|---|
| `already initialised (baseline/baseline.yml exists); use the update mode` | the repository was set up before | ask for an update instead |
| `unknown document family 'x'` | a typo in the skipped families | use the six names above |
| `unknown flow 'x'; the modes are auto, explicit` | the mode is neither | use `auto` or `explicit`; nothing was written |
| `note: CLAUDE.md does not import AGENTS.md ...` | Claude Code will not see the pointer | agree that the line `@AGENTS.md` is added |
| `AGENTS.md is not UTF-8 text` | the script will not guess | fix the file by hand |
| `... blocks the file ...` | a file or directory prevents writing a kit file | move the blocking path and run the dry run again |
| `keep` on a file they expected to be new | a file of that name exists | compare it by hand; it is never overwritten |

## Limits today

It does not commit, open a pull request or install the skills. It creates no design system: a project with a user interface gets one from [Keep a design system](design-system.md). An old root `baseline.yml` of an earlier layout is left alone.
