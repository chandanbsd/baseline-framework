# Course
covers: the course index, one chapter per outcome the baseline delivers

Each chapter follows one outcome from the command or request that starts it to the result, and deepens a flow in [the architecture overview](../architecture/README.md#key-flows). Run the practice commands from the repository root.

## Chapters

1. [Set up a repository](01-set-up-a-repository.md) follows the dry run through installation of the instructions, interaction rule, workflow and pointer.
2. [Update a repository](02-update-a-repository.md) follows migrations and the refresh of baseline-owned files, including the interaction rule.
3. [Check the baseline folder](03-check-the-baseline-folder.md): `check.py`, which also validates the flow mode and the design system's shape, and the workflow that runs it on every pull request.
4. [Agree the end state before code](04-agree-the-end-state-before-code.md): the questions protocol and `next_number.py` that end in an accepted desired-state file, the first stage of the flow.
5. [Document the accepted code](05-document-the-accepted-code.md): a fresh agent writes `baseline/docs/` and `baseline/flags/` from the code.
6. [Begin the flow](06-begin-the-flow.md): `baseline-begin` starts the flow and carries work through brainstorm, implement and documentation, stopping at each gate until the engineer accepts.
7. [Keep the design system](07-keep-the-design-system.md): `baseline-design-system` turns a UI design decision into `baseline/design-system/`, which agents read before UI code.
8. [Discuss a change before acting](08-discuss-a-change-before-acting.md) traces a question from the standing interaction rule to an answer and an explicit go-ahead.
