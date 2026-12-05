# Keep a design system
covers: what the engineer goes through to keep a project's design system, from deciding how its UI looks and what it is built on to having agents follow it

## What it is and why

A design system is a folder, `baseline/design-system/`, that says how a project's user interface should look, sound and move, the philosophy behind that, and what it is built on. Agents read it before they write UI code, so a decision made once keeps holding. The code matches what it states, and what it leaves unsaid, the code decides.

## Who can use it

The engineer, in a project with a user-facing frontend, through an agent that has the `baseline-design-system` skill, in either flow mode. The engineer decides; the agent asks and writes.

## What a person can do

```mermaid
flowchart TD
    A["state or ask for a design decision,<br/>or name the skill"] --> B["answer one question at a time,<br/>comparing rendered options"]
    B --> C["choose how much to keep"]
    C --> D["read what was written"]
    D --> E{"accept"}
    E -->|"comments"| D
    E -->|"accepted"| F["agents follow it in later UI work"]
```

*A change takes effect only when the engineer accepts it.*

- **Start it.** Say "make the primary colour teal", "use shadcn" or "add dark mode", or name the skill. A design decision on its own does not start the flow.
- **Start from what you have.** With a user interface and no design system, the agent reads the theme files, tokens and design documents, and you confirm each part, change it or leave it unsaid. Documents outside `baseline/` are left as they are.
- **Compare options.** A visual question comes with a rendered page of the options side by side, with the same content in each, in light and dark where that matters.
- **State it in full.** A complete decision needs no question; the agent asks only what it leaves open, such as a contrast failure or the dark variant.
- **Choose how much to keep.** The agent recommends a level and you choose.

| Level | What is kept |
|---|---|
| `guidelines` | one README, whose content can be one line such as "Use shadcn/ui with its default theme." |
| `renders` | the README, and pages or screenshots of the final design |
| `storybook` | the README, naming a component catalogue in the app's code and how to open it |

- **Cover a frontend that differs.** It gets its own folder with only what differs, and its own level.
- **Decide during other work.** Design questions raised in a brainstorm become part of the desired-state file, and the design system is written after you accept it, in the decisions PR (see [Begin the flow](begin-the-flow.md)). A decision made while code is being written goes into the same stack.

## When things go wrong

| What the person sees | What it means | What they can do |
|---|---|---|
| the agent says there is no user interface and writes nothing | the project has no frontend and the work adds none | nothing |
| the agent says agents will not be told to read it | the project is not set up, or its baseline is older than 0.4.0 | set it up or update it, see [Update a repository](update-a-repository.md) |
| UI code does something you did not want | the design system does not state it | state it |
| the check fails with `no level: line` or `holds no file` | the folder is missing something its level asks for | add the line or the render, see [The pull request check](pull-request-check.md) |
| the agent says a choice would have two homes | an ADR or a standard already states it | say where it stays |
| the code and the design system disagree | the code has not been changed to match | ask for the change, which is normal work |

## Limits today

The skill writes no app code and builds no component catalogue. The check verifies the folder's shape, not that the user interface matches it.
