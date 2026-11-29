# 00002 baseline-begin: the flow written once, one way in, a mode per repo
date: 2026-11-29

**Readers.** The engineer reviews this before any code. The coding agent that implements it gets it as its single context. It says what and why, never how: the implementation stays the agent's call. If something here is unclear or wrong, ask the engineer, and do not guess.

**Terms.** *Engineer*: the person who decides (in this repository, the Software Engineer). *Flow*: the sequence new work goes through: brainstorm, implement, documentation. *Stage*: one step of the flow, run by a skill. *Gate*: a point where the engineer must explicitly accept before the work goes on. *Steering*: reading `baseline/adr/` and `baseline/standards/` before generating code. *Mode*: `flow: auto` or `flow: explicit` in `baseline/baseline.yml`.

## End state

Today an agent in an installed repository gets a flat list of seven bullets in `baseline/baseline.md`. The order of the stages and the two gates are written only in `baseline-brainstorm`'s `SKILL.md`, which loads after the agent has already chosen to brainstorm, and in this repository's own `AGENTS.md`, which is not shipped. The only trigger is the agent's own judgement that it has questions. After this work the order is written once, where every agent reads it, the engineer can start the flow on purpose, and each repository chooses whether it also starts by itself.

### How the flow starts

```mermaid
flowchart TB
    CMD["engineer says baseline-begin, or any request<br/>that names the baseline as the way to do the work"] -->|"either mode"| F["the flow"]
    NEW["engineer describes new work<br/>and the agent has questions"] -->|"flow: auto"| F
    NEW -->|"flow: explicit"| ST["steering only:<br/>read ADRs and standards, then code"]
    F --> Q{"does the agent<br/>have questions?"}
    Q -->|"yes"| S1["1 brainstorm, then gate 1:<br/>engineer accepts the desired state"]
    Q -->|"no: says so in one line"| S2
    S1 --> S2["2 implement, decisions PR first if any,<br/>then report against the file"]
    S2 --> G2{"gate 2:<br/>engineer accepts the code"}
    G2 -->|"accepted"| S3["3 documentation<br/>in a fresh session"]
```

*Notice the two ways in, and that `explicit` leaves a request that only describes new work with steering alone. A started flow with no questions skips the desired-state file and gate 1, and still ends with gate 2 and documentation.*

### What ships and who reads what

```mermaid
flowchart LR
    AG["AGENTS.md pointer"] --> BM["baseline/baseline.md<br/>entry rule, the stage list,<br/>the gates"]
    BM -->|"the agent reads"| BY["baseline/baseline.yml<br/>flow: auto or explicit"]
    BM -->|"names"| BEG["baseline-begin<br/>follows the list"]
    BEG --> BR["baseline-brainstorm"]
    BEG --> DOC["baseline-documentation"]
    BEG -.->|"added later: one line + its skill"| NXT["review, refactor"]
```

*Notice that the stage list exists once, in `baseline.md`. `baseline-begin` has no per-stage logic: it runs the list top to bottom and stops at each gate.*

### How the mode gets set

```mermaid
flowchart LR
    I["new repo: baseline-init<br/>asks the mode"] --> Y["baseline/baseline.yml<br/>flow: auto or explicit"]
    U["repo on 0.2.0: update runs 0.2.0-to-0.3.0,<br/>whose one decision is the mode"] --> Y
    Y --> R["baseline.md reads it;<br/>a missing key means auto"]
```

*Notice that both paths end in the same key, and that `auto` is today's behaviour.*

### Expected result

- [ ] `baseline/baseline.md` states the flow: the entry rule, the numbered stages with the gate after each and the session each runs in (main or fresh), and that the order is written only there. Each line of the list names the stage's skill.
- [ ] `baseline-begin` exists. It starts on its name or on any request that names the baseline or the baseline framework as the way to do the work, in both modes. Its `description` and one line of `baseline.md` say so.
- [ ] `baseline-begin` follows the list in `baseline.md` top to bottom, stops at each gate for the engineer's explicit accept, and hands documentation to a fresh session.
- [ ] A started flow where the agent has no questions says so in one line, skips the desired-state file and gate 1, and still reaches gate 2 and documentation. A question is anything the agent would otherwise have to guess that would change what gets built. There is no definition of new work versus a small change.
- [ ] Naming a stage skill directly (for example `baseline-documentation` after the engineer accepts the code) runs only that stage.
- [ ] In `auto`, a request with no questions does not start the flow: steering only. In `explicit`, nothing starts the flow except the command or a request naming the baseline, and `baseline-brainstorm` does not start by itself. Steering applies in both modes. A missing `flow` means `auto`.
- [ ] `baseline-init` asks the mode once, recommends `auto`, records the answer in `baseline/baseline.yml`, and shows it in the dry run.
- [ ] Migration `0.2.0-to-0.3.0` makes the mode its one decision, recommends `auto` because it keeps today's behaviour, and never overwrites a `flow` that is already set. If the engineer picks `explicit`, `MIGRATION.md` has the agent write it before `apply`. The migration script stays non-interactive and the update contract is unchanged. It ships with a before-and-after fixture test.
- [ ] The version is 0.3.0 in all five skills. `tools/bump_version.py`, the skill-spec test and the other tests cover five skills, and the whole suite passes.
- [ ] No skill restates the order. `baseline-brainstorm` keeps the question protocol and the deviation protocol. The mechanics that belong to the flow rather than to one stage (stopping at gates, the brief for the implement stage, the report against the file) move to `baseline-begin`.
- [ ] `baseline-refactor` stays a stub and is not in the list, and no stage is listed as "not built".
- [ ] Every place in this repository that says there are four skills is corrected, and this repository's own `baseline/` is updated to 0.3.0 the way a user's repository would be, with `flow: auto`.

## Arrival decisions

### D1. The order of the stages is written once, in `baseline.md`, and `baseline-begin` follows it
Why: `baseline.md` is the one file every agent reads, even one that never loads skills. The gap was that the order existed only after an agent had already chosen to brainstorm. A single place cannot drift.
Not taken: the order in `baseline-begin`'s own `SKILL.md`: an agent that reads only `AGENTS.md` and `baseline.md` would again not know it. One big skill that absorbs the stages: they would stop being separate skills, and documentation could no longer start in a fresh session that does not share the brainstorm.

### D2. Each repository has a mode, `flow: auto` or `flow: explicit`, asked by init and stored in `baseline.yml`
Why: `explicit` is a real off-switch: no question protocol and no desired-state file appear unless the engineer asked for the flow. `auto` is today's behaviour, so nothing changes for anyone who does not choose.
Not taken: `explicit` that still starts the questions by itself: the agent could write a desired state nobody asked for. No stored mode, with `baseline-begin` as a shortcut only: that drops the init question the engineer asked for.

### D3. The command is `baseline-begin`, and natural language is an intent rule, not a list of phrases
Why: the engineer will not remember an exact phrase, and skill hosts match on intent anyway. A misread starts the flow, but its first act is a list of questions the engineer can decline.
Not taken: a closed list of phrases: predictable but brittle, and each new variation needs an edit. The command alone: it drops the natural language the engineer asked for.

### D4. Questions decide the size: no new-work versus small-change definition
Why: it is the one signal the agent already has, it decides both the entry in `auto` and the path once started, and it adds no question for the engineer. Documentation can still be run for changes that never entered the flow by naming it.
Not taken: always writing a short desired state when started: ceremony on a request that already settled everything. `baseline-begin` asking "small or new work?" at every start: an extra question each time that the agent would answer from the same signal.

### D5. The stage list holds only built stages, and a new stage is one line plus its skill
Why: it is the smallest thing that grows, and no agent ever reads a stage that does nothing. Each line carries the skill, the gate after it and the session.
Not taken: listing planned stages as "not built": agents read stages that do nothing, and a stub that says "stop" could halt the flow. A per-repo `stages_skipped` now: with two stages there is nothing to skip. It can be added later with its own migration the day a stage needs it.

### D6. Rollout is 0.3.0 with a migration that asks the mode
Why: the engineer decides, and every existing repository learns the setting exists at the moment it matters. A new skill and a new `baseline.yml` key make it a minor bump.
Not taken: no migration: existing repositories would silently get the new flow text and never meet the setting. A migration that writes `flow: auto` without asking: it decides for the engineer.

## Settles
none
