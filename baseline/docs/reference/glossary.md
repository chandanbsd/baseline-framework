# Glossary
covers: the terms the baseline documents use, product and technical

## Terms

| Term | Meaning | Where it appears |
|---|---|---|
| adopt run | A documentation run in a repository that has no `baseline/docs/` yet: it documents the whole repository and raises an `overlap` flag for each existing document that covers the same ground. | [course 5](../course/05-document-the-accepted-code.md) |
| ADR | Architecture decision record: one file in `baseline/adr/` that states a decision of impact as the desired output, with a line or two of why. | [decisions and standards](../features/decisions-and-standards.md) |
| Agent Skill | A folder with a `SKILL.md` (name, description, instructions) and optional `scripts/`, `assets/`, `references/`, which an agent loads when the task fits. The baseline is six of them. | [architecture](../architecture/README.md) |
| apply | `update.py apply REPO ID`: runs the next pending migration for real and moves `baseline_version` to its target. | [course 2](../course/02-update-a-repository.md) |
| arrival decision | One decision in a desired-state file: the decision, why, and each option not taken with a line on why it lost. | [course 4](../course/04-agree-the-end-state-before-code.md) |
| `auto` | The default `flow` value. The flow starts when the engineer runs `baseline-begin`, asks for the baseline or requests work that raises questions about what to build. | [begin the flow](../features/begin-the-flow.md), [course 6](../course/06-begin-the-flow.md) |
| `baseline-begin` | The skill that starts the flow and carries a piece of work through its stages in the order `baseline/baseline.md` lists, stopping at each gate. It is also the skill of the implement stage. | [course 6](../course/06-begin-the-flow.md) |
| `baseline-design-system` | The skill that keeps a project's design system: it asks the engineer the design questions and writes `baseline/design-system/`. | [course 7](../course/07-keep-the-design-system.md) |
| `baseline/` folder | `baseline/` in a project: everything the baseline writes, apart from the `AGENTS.md` pointer, `CLAUDE.md` and the workflow. | [set up a repository](../features/set-up-a-repository.md) |
| `baseline_version` | The key in `baseline/baseline.yml` that records which version of the skills the project is at. | [course 2](../course/02-update-a-repository.md) |
| `breaks-rule` flag | A flag for code that contradicts an ADR, a standard or the design system. | [course 5](../course/05-document-the-accepted-code.md) |
| check | `baseline/check.py`, run by CI on every pull request: it looks only inside `baseline/`. | [course 3](../course/03-check-the-baseline-folder.md), [pull request check](../features/pull-request-check.md) |
| coding standard | A file in `baseline/standards/` that states a blanket rule about how code is written, with its end result, snippets and exceptions. | [decisions and standards](../features/decisions-and-standards.md) |
| compaction | An agent's context being shortened during a long task. `baseline.md` tells the agent to re-read the accepted desired-state file after one. | [course 4](../course/04-agree-the-end-state-before-code.md) |
| component catalogue | A Storybook, or a page of the project's own, in a frontend's code that shows its components. A design system of level `storybook` names it. | [course 7](../course/07-keep-the-design-system.md) |
| `covers:` line | Line 2 of every baseline document: the behaviour it describes. `covers.py` lists them. | [course 5](../course/05-document-the-accepted-code.md) |
| decisions PR | The pull request above the desired-state PR that holds the new ADRs, standards and design-system changes, for the engineer to review before any code. | [decisions and standards](../features/decisions-and-standards.md) |
| design system | `baseline/design-system/`: the desired state of a project's user interface, meaning how it looks, sounds and moves, the philosophy behind that and what it is built on. | [keep a design system](../features/design-system.md), [course 7](../course/07-keep-the-design-system.md) |
| desired-state file | `baseline/desired-state/NNNNN-name.md`: the end state, the arrival decisions and what they settle, accepted by the engineer before any code. | [questions before code](../features/questions-before-code.md) |
| document family | One of the six kinds of document: `readme`, `architecture`, `course`, `features`, `deployment`, `reference`. | [course 5](../course/05-document-the-accepted-code.md) |
| `documents_skipped` | The key in `baseline/baseline.yml` that lists the families that do not apply to the project. | [course 3](../course/03-check-the-baseline-folder.md), [course 5](../course/05-document-the-accepted-code.md) |
| dry run | A run that prints what it would do and changes nothing (`--dry-run`). | [course 1](../course/01-set-up-a-repository.md), [architecture](../architecture/README.md) |
| edited | The update status of a baseline-owned file with a body that differs from its header hash, an invalid or missing header, or non-UTF-8 content. | [architecture](../architecture/README.md), [course 2](../course/02-update-a-repository.md) |
| `empty-family` flag | The file `baseline/flags/empty-family-<family>.md` with `about: <family>`. The check fails until the family is skipped or written. | [course 3](../course/03-check-the-baseline-folder.md) |
| `explicit` | The `flow` value that starts the flow only when the engineer runs `baseline-begin` or asks for the baseline. Interaction rules and steering apply in this mode. | [begin the flow](../features/begin-the-flow.md), [course 6](../course/06-begin-the-flow.md) |
| finish | `update.py finish REPO`: replaces the owned files and sets `baseline_version` once no migration is pending. | [course 2](../course/02-update-a-repository.md) |
| flag | A file in `baseline/flags/` where the documentation agent records something the engineer should decide. | [documentation from the code](../features/documentation-from-the-code.md) |
| flow | The path a piece of work takes: stage 1 brainstorm, stage 2 implement, stage 3 documentation, each of the first two ending at a gate. `baseline-begin` runs it. | [course 6](../course/06-begin-the-flow.md), [architecture](../architecture/README.md) |
| flow mode | The `flow` key in `baseline/baseline.yml`: `auto` or `explicit`, with a missing key meaning `auto`. `init.py --flow` writes it, the migration `0.2.0-to-0.3.0` adds it and `check.py` validates it. | [course 1](../course/01-set-up-a-repository.md), [course 3](../course/03-check-the-baseline-folder.md) |
| gate | The point at the end of a stage where the agent stops until the engineer explicitly accepts: after the desired-state file and after the code. Documentation has none. | [begin the flow](../features/begin-the-flow.md) |
| `inferred` | The label on a reason in a course chapter that is the writer's guess, not stated in the code or its instructions. | [course 1](../course/01-set-up-a-repository.md) |
| interaction rule | A baseline-owned Markdown instruction in `baseline/interaction/` that an agent reads at session start and follows in either flow mode. | [discuss a change before acting](../features/discuss-a-change-before-acting.md) |
| kit | `skills/baseline-init/assets/kit/`: the file bodies that `init.py` copies into a project. | [architecture](../architecture/README.md) |
| level | The `level:` line of a design system README: `guidelines`, `renders` or `storybook`. It names what is kept up to date. | [course 3](../course/03-check-the-baseline-folder.md), [course 7](../course/07-keep-the-design-system.md) |
| Mermaid | A text format for diagrams that GitHub draws; every diagram in the baseline documents uses it. | [course 3](../course/03-check-the-baseline-folder.md) |
| migration | A folder `migrations/FROM-to-TO/` with a `migrate.py` that moves project-owned files from one version to the next. One ships at 0.3.0, `0.2.0-to-0.3.0`, which adds `flow`. | [course 2](../course/02-update-a-repository.md) |
| `mmdc` | The Mermaid command-line renderer. The check renders diagrams with it when it is on the `PATH`. | [course 3](../course/03-check-the-baseline-folder.md) |
| notice | A line the check prints that never fails it, for example `not yet documented: course`. | [pull request check](../features/pull-request-check.md) |
| outdated | The update status of an unedited owned file whose version or body hash differs from the installed copy. | [course 2](../course/02-update-a-repository.md) |
| owned file | A file the baseline writes whole and refreshes on update. The owned files are `baseline/baseline.md`, the shipped interaction rule, `baseline/check.py` and the workflow. A header records the version and body hash. | [architecture](../architecture/README.md) |
| plan | `update.py plan REPO`: shows versions, the next migration and the state of the owned files. | [course 2](../course/02-update-a-repository.md) |
| pointer | The short block `init.py` adds to `AGENTS.md` that sends agents to `baseline/baseline.md`, to the ADRs and standards before they generate code, and to the design system, if there is one, before UI code. | [course 1](../course/01-set-up-a-repository.md) |
| render | An HTML page or screenshot of a design. Renders of options are thrown away after the question; those kept in `renders/` show only the final design. | [course 7](../course/07-keep-the-design-system.md) |
| revise run | A documentation run after the engineer comments on the documentation pull requests. | [course 5](../course/05-document-the-accepted-code.md) |
| Settles | The part of a desired-state file that lists the ADRs, standards and design-system changes it leads to. | [course 4](../course/04-agree-the-end-state-before-code.md) |
| stage | One step of the flow, named in the list in `baseline/baseline.md` with the skill that runs it. There are three. | [course 6](../course/06-begin-the-flow.md) |
| steering | ADRs and standards guiding agent-written code, and the design system guiding UI code: the agent reads them before it generates code, in every flow mode. | [decisions and standards](../features/decisions-and-standards.md) |
| stub | A skill that is only a placeholder: `baseline-refactor` says it is not implemented and stops. | [architecture](../architecture/README.md) |
| tip | The last commit of the branch being documented. The documentation agent describes what exists there. | [course 5](../course/05-document-the-accepted-code.md) |
| update run | The normal documentation run: it takes the diff of the stack and rewrites the documents whose behaviour the diff changes. | [course 5](../course/05-document-the-accepted-code.md) |
