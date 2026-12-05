# Keep the design system
covers: keeping a project's design system with baseline-design-system, from a UI design decision (stated, asked in a brainstorm or listed under Settles) to the files agents read before UI code and the check

## The flow

```mermaid
flowchart TD
    D["engineer states or asks for a UI design decision,<br/>or names the skill"] --> L{"a user-facing frontend"}
    L -->|"no"| X["say so in one line,<br/>write nothing"]
    L -->|"yes"| Q["one question at a time,<br/>with a render for a visual one"]
    Q --> W["write baseline/design-system/"]
    B["a brainstorm raises<br/>a design question"] --> H["arrival decisions and Settles:<br/>no file yet"]
    H -->|"desired state accepted"| P["write it in the decisions PR"]
    W --> C["python3 baseline/check.py"]
    P --> C
    C --> G{"engineer accepts"}
    G --> R["agents read it before UI code"]
```

*Two ways in, one place written. The engineer decides and the agent asks and writes; making the code match is normal work afterwards. It follows [the design system](../architecture/README.md#the-design-system) in the architecture overview.*

## Walkthrough

The only code here is part of `check.py` (chapter 3). The rest is instruction text: `skills/baseline-design-system/SKILL.md`, its template and one reference. Snippets are shortened.

**1. When it runs.** The engineer names the skill, or states or asks for a UI design decision such as a new primary colour, a typeface, dark mode or shadcn; or a brainstorm raises a design question; or an accepted desired-state file lists design-system changes under Settles. This holds in both flow modes. The `description` in the skill's YAML header is what an agent reads to decide to load it. It stays in the main session, never a subagent, because it needs back and forth with the engineer.

**2. Look first.** With no user-facing frontend, and none being added, the agent writes nothing. When `baseline/baseline.md` is missing or does not mention the design system, it says that agents will not be told to read it and offers `baseline-init`. When a UI exists and no design system does, it reads the theme files, tokens, component library and design documents, and the engineer confirms each part, changes it or leaves it unsaid. Documents outside `baseline/` are not edited or deleted; the superseded ones are named.

**3. One home for each choice.**

| A choice about | Belongs in |
|---|---|
| How the UI looks, sounds or moves, or what it is built on (palette, type, dark mode, shadcn, Tailwind) | the design system |
| How code is written, always ("tokens only, never literal colours") | a standard |
| Architecture that holds under any look (Angular or React, server rendering, hosting) | an ADR |
| One screen or feature | that feature's desired state, or a standard if it is always so |

**4. Ask.** First one short list of the questions, then one question at a time, the recommendation first with one reason, until the engineer says done. A decision stated in full needs no question; only what it leaves open is asked, such as a contrast failure or the dark variant. Only what was decided is written: what is left unsaid is the code's.

A visual question comes with a render (`references/showing-options.md`); any other comes with a diagram or a snippet. A render is one self-contained HTML file per question, with the same content in each labelled option, in light and dark where that matters. It is written to a temporary folder outside the repository, never committed, and not published without a yes.

**5. The level.** For a new design system, or a frontend's own file, the agent recommends a level and the engineer chooses.

| Level | What it holds | Recommended when |
|---|---|---|
| `guidelines` | the README | a component library or a few rules carry the look |
| `renders` | the README, and `renders/` with HTML pages or screenshots | the look is the project's own and must be seen |
| `storybook` | the README, naming a component catalogue in the frontend's code and how to open it | the project has many components of its own, or a catalogue already |

**6. The files.**

```text
baseline/design-system/README.md          the design system, with its level: line
baseline/design-system/renders/           for level renders
baseline/design-system/admin/README.md    only for a frontend that differs: what differs, its own level: line
baseline/design-system/admin/renders/
```

The new README starts from `assets/design-system-template.md`:

```markdown
# <Project> design system
level: guidelines

<!--
The desired state of this project's UI. State only what you want to control: what is left unsaid is the code's.
...
-->

<What the UI is built on and how it looks, for example "Use shadcn/ui with its default theme.">
```

`<!-- -->` is an HTML comment: it does not show when the Markdown is rendered. The check ignores such comments only when it reads the `level:` line, so a dead link inside a comment still fails the check. One line of content can be enough, and no section is required. Chosen values are exact: hex codes, typeface names, sizes. A frontend's own README says which code it covers, and the root README links to it. Only the final design is kept, edited in place. A catalogue stays with the app code, and the skill never writes app code.

**7. When it takes effect.**

| Where the decision happens | What happens |
|---|---|
| Inside a brainstorm | no file yet: arrival decisions with exact values, each change listed under Settles; written in the decisions PR once the desired state is accepted (chapters 4 and 6) |
| On its own, outside a flow | its own branch and PR, as the repository's conventions allow |
| While code is being written | into that stack; if it contradicts the accepted desired-state file, it is a deviation: before and after, an explicit yes, then the file is amended |

A change takes effect when the engineer accepts it. The agent runs the check before asking, then says what it wrote, which documents it supersedes and where the code does not match yet.

**8. What the check holds it to.** The root README, a `level:` line in it and in each frontend's README, and a file under `renders/` for that level (chapter 3). Recorded on 053b3ee: in a temporary repo from `init.py`, a design system README holding a title and `level: guidelines` gives `baseline check: 0 errors, 6 notices` (`--no-render`).

**9. Who reads it.** `baseline.md`, copied into every project:

```markdown
- **The design system.** `baseline/design-system/`, if the project has one, is the desired state of its UI: ...
  Before you write UI code, read its `README.md`, then the `README.md` of the frontend you are changing ...
  The code matches what the design system states, and what it leaves unsaid, the code decides. ...
```

The `AGENTS.md` pointer from `init.py` names the folder too (chapter 1), `baseline-begin` reads it for work that touches the UI (chapter 6), and `baseline-documentation` flags code that contradicts it (chapter 5).

## Alternatives and why this one

- **A component library as an ADR, or in the design system.** The design system (`baseline.md`). Reason, `inferred`: every choice about the UI is then in the one place agents read before UI code.
- **A `level:` line in each design README, or one setting in `baseline.yml`.** In each README. Reason, `inferred`: frontends can differ in level, and the line sits with the text it describes.
- **A stage of the flow, or a skill of its own.** Its own skill, used inside and outside the flow. `SKILL.md` gives the reason: this skill is the brainstorm for the design system.
- **Describe the options, or render them.** Render, for a visual question. `showing-options.md` gives the reason: "A palette cannot be judged from hex codes".
- **Keep the passed-over options, or only the final design.** Only the final design, option renders thrown away. `SKILL.md` gives the reason: Git is the history.
- **Require sections, or state only what you want to control.** No required sections. The template gives the reason: what is left unsaid is the code's.
- **Let the skill change the app, or only the design system.** Only the design system. `SKILL.md`: making the code match is normal work, after the change is accepted.

## Pitfalls and failure modes

| What happens | How it shows | What to do |
|---|---|---|
| The project was set up before 0.4.0 | `baseline.md` does not mention the design system, so agents are not told to read it | Update it (chapter 2). |
| One choice is stated in an ADR and in the design system | two homes that can disagree | The agent says so and the engineer decides. |
| The design system is written during a brainstorm | a change before the desired state is accepted | Keep it as arrival decisions (chapter 4). |
| `level: renders` with no render, or no `level:` line | the check fails (chapter 3) | Add the file or the line, or lower the level. |
| UI code ignores the design system | no error: the check reads the shape, not the code | The documentation run raises `breaks-rule` (chapter 5). |
| A `storybook` README names a catalogue that does not exist yet | the check passes | Building the catalogue is normal work. |

## Practice

1. In a temporary repo from `init.py`, write `baseline/design-system/README.md` with a title and no `level:` line, and run the check. What is the error? *`no level: line; it takes one of guidelines, renders, storybook`.*
2. Set `level: renders` there and put only `.gitkeep` in `renders/`. Does the check pass? *No: hidden files do not count.*
3. The engineer says "we use shadcn" and "never use literal colours, only tokens". Where does each go? *The design system; a standard.*
