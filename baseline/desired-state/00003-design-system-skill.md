# 00003 baseline-design-system: the desired state of the UI
date: 2026-12-02

**Readers.** The engineer reviews this before any code. The coding agent that implements it gets it as its single context. It says what and why, never how: the implementation stays the agent's call. If something here is unclear or wrong, ask the engineer, and do not guess.

**Terms.** *Engineer*: the person who decides (in this repository, the Software Engineer). *Frontend*: a user-facing UI, for example an Angular or React app. *Design system*: the files in `baseline/design-system/`, the desired state of a project's UI. *Level*: how detailed a design system is. *Render*: an HTML page or a screenshot that shows a design. *Flow*, *stage* and *gate*: as in `baseline/baseline.md`.

## End state

Today the baseline steers how code is built (ADRs and standards) and says nothing about how a UI looks. Design decisions land in desired-state files, which are allowed to go out of date, or in a document a project keeps by hand. After this work a sixth skill, `baseline-design-system`, creates and updates the design system: the overarching design of the application (theme, colour palette, design philosophy, and what the UI is built on), written once and read by every agent before it writes UI code. It is the brainstorm for the UI. It is not the place for per-feature choices.

### What the folder holds

```text
baseline/design-system/
├── README.md        the design system              level: guidelines | renders | storybook
├── renders/         level renders: HTML pages and screenshots of the current design
└── admin/           only for a frontend that differs from the rest
    ├── README.md    only what differs              its own level
    └── renders/

web/                 the app's own code, in any folder
├── .storybook/      level storybook: one Storybook holds every component
└── src/Button.stories.tsx
```

*Notice that the specification lives in `baseline/`, and a Storybook stays with the code it shows.*

### How a design change is made

```mermaid
flowchart TB
    BR["a design question comes up<br/>inside a brainstorm"] --> SK["the design-system skill:<br/>one question at a time,<br/>visual options rendered"]
    DIR["the engineer decides directly,<br/>or names the skill"] --> SK
    SK -->|"inside a brainstorm"| DS["the desired state lists it<br/>under Settles"]
    DS --> G1{"engineer accepts<br/>the file"}
    G1 --> DEC["written in the decisions PR"]
    SK -->|"direct"| PR["written on its own<br/>branch and PR"]
    PR --> G2{"engineer accepts<br/>the PR"}
    G2 --> W["code changes to match<br/>follow as normal work"]
```

*Notice that a change takes effect only when the engineer accepts it, on either path.*

### How an agent uses it

```mermaid
flowchart LR
    AG["about to write<br/>UI code"] --> R["read the root<br/>design README"]
    R --> F{"does this frontend<br/>have its own file?"}
    F -->|"yes"| FF["read it too"]
    F -->|"no"| Q
    FF --> Q{"does the design<br/>system state it?"}
    Q -->|"yes"| M["the code matches it;<br/>to change it, change the<br/>design system first"]
    Q -->|"no"| C["the code decides"]
```

*Notice that the engineer controls exactly what they write down, and no more.*

### Where a choice goes

```mermaid
flowchart TD
    Q["a UI choice"] --> A{"how it looks, sounds or moves,<br/>or what it is built on?"}
    A -->|"yes"| DS["design system:<br/>palette, type, dark mode, voice,<br/>motion, shadcn, Tailwind"]
    A -->|"no"| B{"how code is<br/>written, always?"}
    B -->|"yes"| ST["standard:<br/>tokens only, never literal colours"]
    B -->|"no"| C{"architecture that holds<br/>under any look?"}
    C -->|"yes"| AD["ADR:<br/>Angular or React,<br/>server rendering, hosting"]
    C -->|"no"| FE["that feature's desired state:<br/>radio list over dropdown<br/>(a standard if it is always)"]
```

*Notice one home per choice: a UI library belongs to the design system, not to an ADR.*

### Expected result

**The skill**
- [ ] A sixth skill, `baseline-design-system`, installs with the others. It loads when the engineer names it, states or asks for a design decision (theme, palette, type, what the UI is built on, and the like), or when a brainstorm raises a design-system question, in both flow modes.
- [ ] In a repository that has no frontend and is not about to add one, it says so and writes nothing. (Amended by D9.)
- [ ] It asks one question at a time, recommendation first, until the engineer says done, as `baseline-brainstorm` does. A visual question comes with a rendered view of the options, for example side by side in light and dark. Those renders are throwaway: kept outside the repository and never committed.
- [ ] It writes only what the engineer decided.
- [ ] On a frontend with no design system yet, it starts from what the code and any existing design documents already do and has the engineer confirm it. It does not edit or delete documents outside `baseline/`. It names the ones the new design system supersedes.
- [ ] When it creates a design system it recommends a level and records the engineer's choice.

**The design system**
- [ ] `baseline/design-system/README.md` carries a `level:` line. It can be as short as "use shadcn/ui with its default theme". The skill suggests areas (foundation, principles, colour, type, shape, motion, voice, accessibility) and requires none.
- [ ] A frontend that differs gets `baseline/design-system/NAME/README.md` with only what differs and its own `level:` line.
- [ ] `guidelines` is the README. `renders` adds `renders/` beside it with HTML pages or screenshots of the current design. `storybook` adds a living component catalogue in the frontend's code (a Storybook, or the project's own, such as a `/design` page), which the README names with how to open it. A `storybook` design may keep renders too.
- [ ] It holds only the final design, edited, rewritten or deleted in place. Git is the history. It keeps no record of options passed over.

**Agents**
- [ ] `baseline.md` says: before writing UI code, read the root design README, then the file of the frontend being changed. Code matches what the design system states, and a change goes through the design system first. What it leaves unsaid is the code's. Keep current what the level names: the README, its renders, or the catalogue. The `AGENTS.md` pointer written for new repositories mentions the design system.
- [ ] `baseline.md`, `deciding-adrs-and-standards.md` and `docs/agents/adrs.md` say a UI library or styling system is design-system material, not an ADR.
- [ ] `baseline-documentation` reads the design system and flags code that contradicts it, as it does for ADRs and standards. It writes no documents about the design.

**The flow**
- [ ] `baseline-brainstorm` runs design-system questions through this skill, and Settles in its template lists design-system changes beside ADRs and standards.
- [ ] `baseline-begin` writes them in the decisions PR.
- [ ] Outside a flow, a direct decision goes on its own branch and PR, following the repository's conventions. A design decision made while code is being written joins that stack, and the deviation protocol applies if it contradicts the accepted file.
- [ ] The skill never writes app code. Making the code match is normal work, after the design change is accepted.

**Check and release**
- [ ] `baseline/check.py` fails when `baseline/design-system/` exists without its root README, when a design README has no `level:` of `guidelines`, `renders` or `storybook`, or when a `renders` design has no file in its `renders/`. It requires no sections. A repository with no design system passes as before.
- [ ] The version is 0.4.0 in all six skills, with no migration because nothing in an existing repository moves. `update.py finish` brings the new `baseline.md` and `check.py`.
- [ ] `tools/bump_version.py` and the tests cover six skills, and the whole suite passes.
- [ ] Instruction files and the root README that say there are five skills say six and name the new one. `baseline/docs/` is left to the documentation run.
- [ ] This repository's own `baseline/` is updated to 0.4.0 the way a user's repository would be. It has no frontend, so it gets no design system.

## Arrival decisions

### D1. The specification lives in `baseline/design-system/`, and a Storybook stays with the app code
Why: a story next to its component, built by the app's own tooling, renders the component that ships. One Storybook holds every component of a frontend, with a stories file per component.
Not taken: everything inside `baseline/`, with the Storybook as its own project: a second package setup, and the check, which reads every `.md` under `baseline/`, would walk its `node_modules`.

### D2. The level is a line in the design README, chosen when the system is created
Why: the engineer chooses while shaping the look, a repository with no frontend is never asked, and the level tells an agent what to keep current.
Not taken: a key in `baseline.yml` asked by init: the choice would come before the look is known, and existing repositories would need a migration. No record: an agent could not tell "no renders yet" from "renders not wanted".

### D3. One shared design system, plus a file only for a frontend that differs
Why: a repository with one frontend has exactly one file, and a second look costs one more file, not a reshuffle.
Not taken: exactly one per repository: two apps with different looks or levels would crowd one file. One per frontend, always: a pointless folder for most repositories and a copied palette.

### D4. What the design system states wins, and what it leaves unsaid is the code's
Why: the engineer pins exactly what they want to control, from one line ("use shadcn") to every token. Both of the engineer's example projects fit: one plans its tokens in code as the single source, the other also lists them in its design document.
Not taken: code holds every value and the design system only intent: it could not hold the palette. The design system holds every value: every spacing step would be written twice.

### D5. One home per choice, and a UI library is design-system material
Why: a project whose design is "use shadcn" then has a complete design system in one file. The design system holds how the UI looks, sounds and moves, the design philosophy behind it, and what it is built on. How code is written stays in standards.
Not taken: a UI library as an ADR that the design system points to: the same project would carry an ADR and a design system that only points at it. Writing it in both: two copies drift.

### D6. A design change takes effect when the engineer accepts it: in the decisions PR inside a brainstorm, in its own PR otherwise
Why: the engineer asked that a brainstorm or a direct design decision load the skill, and everything that steers is written the same way, with the engineer's approval.
Not taken: writing after each answer: a rejected desired state would leave design changes to unwind. Sending a direct decision through a desired-state file first: two documents that say the same thing.

### D7. The design system is the desired state of the UI and holds only the final design
Why: like ADRs, standards and the architecture documents, it states the final state, and a history of what was seen and passed over is pointless. Visual options are still rendered while the engineer chooses, then thrown away. The desired-state file keeps its "Not taken" lines as today: this is about the design system only.
Not taken: keeping studies with the options passed over: history nobody uses. Choosing without renders: a palette cannot be judged from hex codes.

### D8. CI checks the root README, each level and the renders, and requires no sections
Why: a misspelled level would silently change what agents keep current.
Not taken: no new check, because a wrong level would pass unseen. Required sections such as colour and type: a one-line design system would need headings with nothing under them.

### D9. A frontend the work is about to add counts as a frontend
Why: a new app's design system can then go in its first decisions PR, before any UI code. The engineer confirmed it when they accepted the code.
Not taken: writing nothing until the repository has a frontend, the first wording: the design could only be written after the UI it is meant to steer.

## Settles
none
