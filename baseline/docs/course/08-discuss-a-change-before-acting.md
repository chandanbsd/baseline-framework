# Discuss a change before acting
covers: how an agent loads the standing interaction rule, answers an exploratory question and waits for explicit authorization to change the repository

## The flow

```mermaid
flowchart LR
    P["AGENTS.md pointer"] --> B["baseline/baseline.md"]
    B --> R["read the Markdown in baseline/interaction/"]
    R --> Q["engineer asks about a possible change"]
    Q --> A["inspect if needed, then answer"]
    A -->|"explicit go-ahead"| W["apply the flow mode and any gates"]
```

*The agent reads the rule at session start. See [interaction rules at session start](../architecture/README.md#interaction-rules-at-session-start) in the architecture overview.*

## Walkthrough

1. `AGENTS.md` points to `baseline/baseline.md`. For Claude Code, the generated `CLAUDE.md` imports `AGENTS.md` with `@AGENTS.md`. The baseline instructions send the agent to the Markdown files in `baseline/interaction/` at the beginning of each session.
2. The shipped rule in `baseline/interaction/answer-questions-before-acting.md` gives the agent three examples.

   ```text
   “Would moving this into a helper simplify it?” asks for an answer.
   “That makes sense” acknowledges the answer and keeps the discussion open.
   “Yes, move it into a helper” authorizes the move.
   ```

3. An exploratory question can lead to repository inspection and an answer. The agent waits to make the proposed change until the engineer explicitly authorizes it. A direct request also authorizes work. After authorization, follow the flow mode and any gates that apply.

## Alternatives and why this one

- **Apply the rule in every session.** `baseline/baseline.md` explicitly includes sessions that run no skill, so the rule also applies during ordinary work in an `explicit` repository.
- **Require a direct request or go-ahead.** The shipped examples distinguish an acknowledgment from permission to change the repository. Reason, `inferred`: the engineer can evaluate a proposal before committing to it.

## Pitfalls and failure modes

| What happens | How it shows | What to do |
|---|---|---|
| The agent starts work after an exploratory question | It edits files before an explicit go-ahead | Ask it to pause and refer to the shipped rule. |
| An existing 0.4.0 repository lacks the rule | `update.py plan` reports the rule as `missing` | Follow the update process in [chapter 2](02-update-a-repository.md). |

## Practice

1. In either mode, trace “Would moving this into a helper simplify it?” through the rule. *The agent may inspect the code, answers the question and waits.*
2. After the answer, compare “That makes sense” with “Yes, move it into a helper.” *The first keeps the discussion open. The second authorizes the change, subject to the applicable flow and gates.*
