# Begin the flow
covers: what the engineer sees when one skill carries a piece of work from request to documented code, the two modes that decide how it starts and the gates where it waits

## What it is and why

New work goes through three stages, and the engineer accepts at the end of the first two. The agent asks its questions and writes the desired-state file (stage 1), the engineer accepts it, the agent writes any ADRs and standards the engineer said yes to and any design-system changes they decided, then the code, and reports against the file (stage 2), the engineer accepts the code, and a fresh agent documents it (stage 3). The `baseline-begin` skill runs the stages in the order `baseline/baseline.md` lists, so the order is written once, and it never starts a stage before the engineer's explicit accept.

## Who can use it

The engineer, in any repository that has a `baseline/` folder. How the flow starts is the repository's choice, recorded as `flow` in `baseline/baseline.yml`: `auto` or `explicit`, and a missing line means `auto`. In both modes the ADRs and standards in `baseline/adr/` and `baseline/standards/` steer the agent's code, and a design system in `baseline/design-system/` steers its UI code.

## What a person can do

```mermaid
flowchart TD
    A["start: run baseline-begin, ask for the baseline<br/>or the baseline framework, or in auto describe new work"] --> B["answer the agent's questions, one at a time"]
    B --> C{"accept the desired-state file"}
    C -->|"comments"| B
    C -->|"accepted"| D["review the decisions PR, if any,<br/>then read the report on the code"]
    D --> E{"accept the code"}
    E -->|"changes"| D
    E -->|"accepted"| F["a fresh agent documents the code"]
    F --> G["review the documentation PRs"]
```

*The agent waits at both acceptances. Documentation has no gate of its own: the pull requests are the review.*

- **Start it.** Run the `baseline-begin` skill, or say in your request that you want the baseline (or the baseline framework) used. In an `auto` repository, describing new work to an agent that has questions also starts it: a question is anything the agent would otherwise have to guess that would change what gets built. In an `explicit` repository nothing else starts it.
- **Skip the questions.** When the request raises none, the agent says so in one line, skips stage 1 and its gate, and builds against the request.
- **Run one stage.** Naming a stage's skill, for example `baseline-brainstorm`, runs only that stage.
- **Change only the design.** A UI design decision on its own goes to [Keep a design system](design-system.md) and does not start the flow.
- **Accept, or comment.** Say clearly that you accept. Comments change the work, and the agent waits again.
- **Change the mode.** Edit the `flow:` line of `baseline/baseline.yml` to `auto` or `explicit`.

## When things go wrong

| What the person sees | What it means | What they can do |
|---|---|---|
| in an `explicit` repository the agent says it started the flow by mistake and runs no stage | the request did not ask for the baseline | say "use the baseline framework" when you want the flow |
| the agent goes on without an accept | nothing in code stops it; the rule is in `baseline.md` and the skill | say so and ask it to stop at the gate |
| `check.py` fails with `flow must be one of auto, explicit` | the `flow` line has another value | fix the line |
| the agent knows nothing of the flow | the project is still at 0.2.0, or `AGENTS.md` lacks the pointer | update the project, see [Update a repository](update-a-repository.md) |
| the agent loses the file after a compaction | context was trimmed | tell it to re-read the accepted file |

## Limits today

The gates, the modes and the order of the stages are instructions an agent follows. The only code that touches them is `init.py` and the migration, which write `flow`, and `check.py`, which validates its value. `baseline-refactor` and `baseline-design-system` are not stages.
