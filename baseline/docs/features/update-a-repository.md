# Update a repository
covers: what the engineer sees when an agent brings a repository to the installed baseline version

## What it is and why

Update brings a repository to the installed baseline version. The agent shows a plan, asks about each pending migration, then refreshes the baseline-owned instructions, interaction rule, check and workflow. A refresh can install the rule when the project already reports version 0.4.0.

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

The plan shows the repository and installed versions, the next migration with its dry run and any instructions, later migrations by name and the status of each owned file. Look for `interaction/answer-questions-before-acting.md` alongside `baseline.md`, `check.py` and `workflow`. Each reports `unchanged`, `outdated`, `edited` or `missing`. The plan also reports whether `AGENTS.md` has the pointer. It ends with `up to date` when nothing is left to do.

- **Choose the flow mode.** Moving a repository from 0.2.0 to 0.3.0 has one migration, `0.2.0-to-0.3.0`. The agent asks whether the flow should start only when you ask (`explicit`) or also when you request work and it has questions about what to build (`auto`), and recommends `auto` because it keeps how the baseline behaved. The migration adds `flow: auto` to `baseline/baseline.yml` unless the line is already there; for `explicit` the agent writes the line first, and the migration keeps it.
- **Move from 0.3.0 to 0.4.0.** Run `finish` after reviewing the plan. This updates the design-system instructions and checks and installs the interaction rule.
- **Refresh the rule.** With no pending migrations, `finish` installs a missing rule or refreshes an outdated one. An edited rule requires the same decision as any other edited baseline-owned file.

## When things go wrong

| What the person sees | What it means | What they can do |
|---|---|---|
| `the repo is at X, newer than the installed skills` (exit 3) | the skills are older than the repository | update the skills first |
| a migration fails (exit 1) | the version stays and nothing is rolled back | check `git status` |
| `... was edited; run again with --discard-edits` (exit 4) | an owned file differs from what the baseline shipped | read the difference; discard the edit or leave the file |
| `... blocks the file ...` (exit 2) | a file or directory prevents writing an owned file | move the blocking path and rerun the plan |
| `AGENTS.md pointer: missing` | update never writes `AGENTS.md` | show the pointer text, append it after a yes |
| `baseline_version` unreadable (exit 2) | the line is missing or not `1.2.3` | fix it by hand |

## Limits today

Only the one migration ships, and it adds the flow mode. `AGENTS.md` is not rewritten, so a pointer written before 0.4.0 does not name the design system; `baseline.md` does. A kept edit to an owned file cannot be recorded: the plan keeps reporting it as `edited`, and the repository is not fully at the installed version. A deleted `check.py` or workflow stays deleted.
