# Decisions and standards
covers: how a decision becomes an ADR and a repeatable rule becomes a coding standard that steers agent-written code, and which choices go to the design system instead

## What it is and why

Agents write most of the code, and what steers them is two kinds of short file: an ADR in `baseline/adr/` for a decision of impact, and a standard in `baseline/standards/` for a blanket rule about how code is written. Both start from a template, `baseline.md` tells every agent to read both folders before it generates code, and the engineer reviews them in a decisions PR before the code. Choices about how a user interface looks or what it is built on go to a third place, the design system ([Keep a design system](design-system.md)).

## Who can use it

The engineer decides; the agent writes the files. Every project's `baseline.md` says the engineer says "this is an ADR" or "make this a standard", or the agent suggests one in the chat during the questions or while coding, and writes it only after their yes. This repository's `AGENTS.md` adds that the agent gives the reason in the engineer's words and the scope.

## What a person can do

```mermaid
flowchart TD
    A["a decision or a rule comes up"] --> B{"what kind"}
    B -->|"new technology or dependency, data model or public interface,<br/>trust boundary, deployment topology, hard to reverse"| C["ADR in baseline/adr/"]
    B -->|"always, never, from now on, every"| D["standard in baseline/standards/"]
    B -->|"how the UI looks, or what it is built on"| H["design system in baseline/design-system/"]
    B -->|"one place, easy to change"| E["neither: no document"]
    C --> F["decisions PR, reviewed by the engineer"]
    D --> F
    H --> F
    F --> G["later work reads them before generating code"]
```

*A one-off choice gets no file. A component library or a styling system is a design choice, not an ADR.*

- **Hear a suggestion.** The agent may say "I would make this a standard" or "I would make this an ADR"; only your yes puts it in the desired-state file's Settles part and later in the decisions PR.
- **State a rule.** Say "every payload type is a record" and the agent treats it as a standard; say "we will use Postgres" and it is an ADR; say "we will use shadcn" and it goes to the design system; say "call that variable `total`" and nothing is written.
- **Review the files.** An ADR holds the decision, one or two lines of why and an optional diagram; a standard holds the rule, the end result, snippets and exceptions.
- **Change a rule.** Edit the file. When generated code is wrong, the agent does not patch the code: it puts the corrected rule to the engineer and regenerates the code from the changed text (`docs/agents/standards.md`).

## When things go wrong

| What the person sees | What it means | What they can do |
|---|---|---|
| generated code ignores a rule | the rule is not written, or is vague | ask for it as a standard, with its scope |
| a rule written that the engineer never approved | an agent skipped the proposal | delete it and say so |
| an ADR that no longer holds | it will keep steering code | rewrite or delete it; git history is the record |

## Limits today

This repository's `baseline/adr/` and `baseline/standards/` hold only their `TEMPLATE.md`, so nothing steers yet. No code checks generated code against them: `baseline-refactor`, which is meant to, is a placeholder.
