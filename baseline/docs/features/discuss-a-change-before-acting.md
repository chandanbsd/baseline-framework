# Discuss a change before acting
covers: asking the agent about a possible change, getting an answer and deciding when to authorize the work

## What it is and why

You can ask about a possible change and get an answer before deciding whether to make it. The agent may inspect the repository for context and waits for a direct request or an explicit go-ahead before making the change.

## Who can use it

Any engineer working with an agent in a repository with the standing interaction rule installed. The rule applies in `auto` and `explicit`, including sessions that run no baseline skill.

## What a person can do

```mermaid
flowchart LR
    Q["Would moving this into a helper simplify it?"] --> A["agent inspects if needed and answers"]
    A --> K["That makes sense"]
    K --> W["discussion stays open"]
    A --> G["Yes, move it into a helper"]
    G --> S["work can proceed through any applicable gates"]
```

*A go-ahead authorizes the change. The flow mode and applicable gates govern what happens next.*

## When things go wrong

| What you see | What you can do |
|---|---|
| The agent starts editing while you're exploring an option. | Ask it to pause, answer the question and follow `baseline/interaction/answer-questions-before-acting.md`. |
| The repository lacks the rule. | Ask the agent to update the baseline. [Update a repository](update-a-repository.md) |

## Limits today

The rule is Markdown the agent reads at session start. The setup and update scripts install the rule.
