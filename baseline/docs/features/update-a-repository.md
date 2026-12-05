# Update a repository
covers: what the engineer sees when an agent brings a repository to the installed baseline version

## What it is and why

When the skills are updated by the package manager, a repository that already uses the baseline can be brought to the new version. The agent shows a plan, asks the engineer about each migration (the one that ships asks how the flow should start), and then replaces the files the baseline owns (`baseline/baseline.md`, `baseline/check.py` and the workflow) and moves `baseline_version` in `baseline/baseline.yml`. The files that belong to the project, such as ADRs and standards, change only through a migration the engineer has seen and approved.

## Who can use it

The engineer, through an agent with the `baseline-init` skill. A repository newer than the installed skills is refused.

## What a person can do

```mermaid
flowchart TD
    A["ask: update the baseline"] --> B["read the plan"]
    B -->|"a migration is pending"| C["decide on that migration<br/>recommendation first, one reason"]
    C -->|"yes"| D["migration applied, plan again"]
    C -->|"no"| E["update stops: the repo stays at its version"]
    D --> B
    B -->|"none pending"| F["finish: owned files replaced"]
    F -->|"a file was edited"| G["see the difference and decide<br/>replace it or leave it"]
```

*A declined migration stops the update; the repository is never moved past it.*

The plan lists: the repository's version and the installed one, the next migration with its dry run and, when it has one, its instructions file, later ones by name, whether `baseline.md`, `check.py` and the workflow are `unchanged`, `outdated`, `edited` or `missing`, and whether the `AGENTS.md` pointer is there. It ends with `up to date` when nothing is left to do.

- **Choose the flow mode.** Moving a repository from 0.2.0 to 0.3.0 has one migration, `0.2.0-to-0.3.0`. The agent asks whether the flow should start only when you ask (`explicit`) or also by itself when you describe new work and it has questions (`auto`), and recommends `auto` because it keeps how the baseline behaved. The migration adds `flow: auto` to `baseline/baseline.yml` unless the line is already there; for `explicit` the agent writes the line first, and the migration keeps it.
- **Move from 0.3.0 to 0.4.0.** There is no migration: the plan shows the three owned files as `outdated`, and `finish` replaces them. Your agents are then told about the design system.

## When things go wrong

| What the person sees | What it means | What they can do |
|---|---|---|
| `the repo is at X, newer than the installed skills` (exit 3) | the skills are older than the repository | update the skills first |
| a migration fails (exit 1) | the version stays and nothing is rolled back | check `git status` |
| `... was edited; run again with --discard-edits` (exit 4) | an owned file differs from what the baseline shipped | read the difference; discard the edit or leave the file |
| `AGENTS.md pointer: missing` | update never writes `AGENTS.md` | show the pointer text, append it after a yes |
| `baseline_version` unreadable (exit 2) | the line is missing or not `1.2.3` | fix it by hand |

## Limits today

Only the one migration ships, and it adds the flow mode. `AGENTS.md` is not rewritten, so a pointer written before 0.4.0 does not name the design system; `baseline.md` does. A kept edit to an owned file cannot be recorded: the plan keeps reporting it as `edited`, and the repository is not fully at the installed version. A deleted `check.py` or workflow stays deleted.
