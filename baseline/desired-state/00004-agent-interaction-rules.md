# 00004 Agent interaction rules

date: 2026-12-06

## End state

```mermaid
flowchart LR
    A["Agent starts a session"] --> B["baseline/baseline.md"]
    B --> C["Read baseline/interaction/ in either flow mode"]
    C --> D{"Did the engineer explicitly request<br/>or approve this change?"}
    D -->|"Yes"| E["Follow the applicable baseline flow<br/>for the authorized change"]
    D -->|"No"| F["Answer the question or discuss the option"]
    F --> G["Wait for explicit approval<br/>before making the proposed change"]
```

- [ ] The baseline ships and updates `baseline/interaction/`, with one Markdown file per rule. The folder is present in new installations, in existing installations after update, and in this repository.
- [ ] `baseline/baseline.md` directs agents to read the interaction rules at the start of each session. They apply to all tasks in both `auto` and `explicit` modes, including when no baseline skill runs.
- [ ] The first rule, **Answer questions before acting**, directs agents to answer questions and discuss options first. Agents may inspect the repository to ground an answer. They wait for explicit approval before writing code or making any other change proposed in the discussion.
- [ ] An acknowledgment such as “That makes sense” keeps the discussion open. A direct request to make a change or an explicit go-ahead such as “Yes, move it into a helper” authorizes the scoped work, subject to the usual baseline gates.

## Arrival decisions

### D1. Ship standing agent interaction rules in `baseline/interaction/`

The rules govern how agents interact with the engineer throughout a session. A dedicated folder gives each rule its own file and the shared baseline instructions give the folder an entry point in both flow modes. Coding standards are read before generating code, and skills load when invoked. A question may involve neither.

### D2. Answer exploratory questions and wait for a go-ahead on proposed changes

The engineer can ask about an option and consider the answer before committing to a change. A direct request already expresses the engineer’s intent to act on that change.

## Settles

none
