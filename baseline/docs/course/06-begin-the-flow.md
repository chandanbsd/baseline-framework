# Begin the flow
covers: starting the baseline flow with baseline-begin and carrying a piece of work through its stages, brainstorm, implement and documentation, stopping at each gate until the engineer accepts

## The flow

```mermaid
flowchart TD
    R["engineer: runs baseline-begin, asks for the baseline,<br/>or in auto describes new work and the agent has questions"] --> M{"flow in baseline/baseline.yml<br/>and how it started"}
    M -->|"explicit, and the engineer neither ran the skill<br/>nor asked for the baseline"| X["started by mistake: say so in one line,<br/>run no stage, steering only"]
    M -->|"auto, or the engineer asked"| P["read baseline/baseline.md, flow, ADRs, standards,<br/>and the design system if the work touches the UI"]
    P --> S1["stage 1: baseline-brainstorm<br/>the desired-state file"]
    S1 -->|"gate: engineer accepts the file"| S2["stage 2: implement<br/>decisions PR with any design changes,<br/>then the code, then a report"]
    S2 -->|"gate: engineer accepts the code"| S3["stage 3: baseline-documentation<br/>fresh session or subagent"]
    S3 --> E["documentation PRs: the engineer reviews them"]
    D["a UI design decision on its own"] --> DS["baseline-design-system (chapter 7):<br/>the flow does not start"]
```

*Only two things are written in code, the `flow` line (chapters 1 to 3) and a test of the stage list; the rest is instruction text an agent follows. The flow follows [the stages and their gates](../architecture/README.md#the-stages-and-their-gates) in the architecture overview.*

## Walkthrough

Snippets are shortened, and a comment after `#` that is not in the source is added for you.

**1. One list holds the order.** The stages are a numbered list in `baseline/baseline.md`, whose body ships in `skills/baseline-init/assets/kit/baseline/baseline.md` and is copied into every project. It is "the only place the order is written".

```markdown
1. **Brainstorm.** Skill `baseline-brainstorm`, in the main session, never a subagent. ... Gate: the engineer accepts the file.
2. **Implement.** Skill `baseline-begin`, in the main session, never a subagent. ... Gate: the engineer accepts the code.
3. **Documentation.** Skill `baseline-documentation`, in a fresh session or subagent that does not see this conversation. No gate: the engineer reviews the documentation PRs.
```

The `baseline-brainstorm` and `baseline-documentation` skills never name each other. A test keeps it so, and keeps the list itself in order.

```python
# tests/begin_test.py
STAGE_RE = re.compile(r"^\s+(\d+)\. \*\*([^*]+?)\.\*\* Skill `([a-z-]+)`", re.M)
STAGE_SKILLS = ("baseline-brainstorm", "baseline-begin", "baseline-documentation")
```

`re.M` makes `^` match at the start of every line, so the pattern finds each numbered item. Recorded on 053b3ee, the test helper `stages()` returns `('1', 'Brainstorm', 'baseline-brainstorm')`, `('2', 'Implement', 'baseline-begin')` and `('3', 'Documentation', 'baseline-documentation')`, and `python3 -m unittest discover -s tests -p 'begin_test.py'` ran 7 tests, OK.

**2. What starts the flow.** `baseline.md` says the engineer starts it with the `baseline-begin` skill, or with any request that names the baseline or the baseline framework as the way to do the work. In `auto` it also starts when the engineer describes new work and the agent has questions: a question is "anything you would otherwise have to guess that would change what gets built". In `explicit` nothing else starts it and no stage starts by itself. When it does not start, only steering applies: the agent still reads `baseline/adr/` and `baseline/standards/` before it generates code, and `baseline/design-system/` before UI code. A design decision on its own, such as a new primary colour, goes to `baseline-design-system` in both modes and does not start the flow. Naming one stage's skill runs only that stage. `flow` is read from `baseline/baseline.yml`, and a missing `flow` means `auto`.

**3. Before the first stage.** `skills/baseline-begin/SKILL.md` has three steps. Read `baseline/baseline.md`, because its list is the order and the skill keeps no copy. Read `flow`: when it is `explicit` and the engineer neither ran the skill nor asked for the baseline, the flow was started by mistake, so say so in one line and run no stage. Read the ADRs and standards, and `baseline/design-system/` when the work touches the UI.

**4. Run the list.** For each stage, in order, `baseline-begin` runs the stage's skill, stops at the gate, says what the engineer should read and waits for an explicit accept. If the engineer comments, it changes the work and waits again. It never starts the next stage before the accept. A stage the list names that the skill does not describe is run by its own skill, so adding a stage to the list changes nothing in `baseline-begin`.

**5. Stage 2, implement.** This stage is the skill's own, in the main session.

- **The decisions PR.** The ADRs and standards the engineer said yes to (the desired-state file lists them under Settles) are written in this session from the `TEMPLATE.md` in `baseline/adr/` or `baseline/standards/`, in the next PR above the desired-state PR. None is written without the yes. Design-system changes listed there are written with the `baseline-design-system` skill into the same PR.
- **The code,** in the same session, from a short brief that names the accepted file: implement it, follow the ADRs and standards it lists and the design system for UI code, ask when something is unclear, amend the file only after the engineer's explicit confirmation of a deviation (the old option stays under "Not taken"), report against the file, ask for acceptance, and re-read the file after any compaction. How the code is cut into PRs is the agent's decision.
- **No file.** When the request raised no questions there is no desired-state file: the request is the contract, and the report is against the request.
- **A deviation.** A decision that contradicts what the file says follows the deviation protocol of `baseline-brainstorm`, chapter 4: one question with a before-and-after diagram, the engineer's explicit yes, then the amendment.
- **A later design decision** goes through `baseline-design-system` into the same stack.

**6. Stage 3, documentation.** `baseline-begin` starts `baseline-documentation` in a fresh session or subagent, never inline, and gives it nothing but the instruction to run the skill, so it cannot see this conversation (chapter 5). No gate follows: the engineer reviews the documentation PRs.

**7. Where the mode comes from.** `init.py --flow` writes it (chapter 1), the migration `0.2.0-to-0.3.0` adds `flow: auto` to a project that has none (chapter 2), and `check.py` fails a value that is neither mode (chapter 3).

## Alternatives and why this one

- **The order in every skill, or in one list.** One list, in `baseline.md`. Reason, stated in `tests/begin_test.py`: "The order lives once, in baseline.md: a stage skill that names its neighbour is restating it."
- **The flow starts by itself, or only when asked, or the repository chooses.** The repository chooses with `flow`. `auto` is recommended because it is how the baseline behaved before the mode existed (`baseline-init` `SKILL.md`). Reason for `explicit`, `inferred`: a team may not want every description of new work to start questions.
- **Stages in a subagent, or in the main session.** The main session, for brainstorm and implement. Reason, stated in `SKILL.md`: the stages need back and forth with the engineer. Documentation is the one exception and runs fresh, so that it describes what exists and not what was meant (`baseline-documentation` `SKILL.md`).
- **A gate after documentation, or none.** None: the engineer reviews the documentation PRs (`baseline.md`).
- **Run a design decision through the flow, or through its own skill.** Its own skill. Reason, stated in `baseline-design-system` `SKILL.md`: that skill is itself the brainstorm for the design system.
- **Script the order, or leave it as instructions.** Instructions. Nothing in code starts a stage or checks a gate. Reason, `inferred`: the stages are conversations with the engineer, which a script cannot hold.

## Pitfalls and failure modes

| What happens | How it shows | What to do |
|---|---|---|
| The repository is `explicit` and the agent starts a stage after a plain request | the agent says it started the flow by mistake and carries on with steering only | Say "use the baseline framework" when you want the flow. |
| The agent starts the next stage without an accept | nothing in code stops it | Say so; the rule is in `baseline.md` and `baseline-begin`. |
| You name one stage's skill | only that stage runs | Run `baseline-begin` for the whole flow. |
| `flow` is missing | it means `auto` | Nothing. |
| `flow` is a typo | `check.py` fails with `flow must be one of auto, explicit` | Fix the line. |
| The project is at 0.2.0 | `baseline.md` does not have the stage list or the mode | Update the project (chapter 2). |
| The project is older than 0.4.0 | `baseline.md` does not mention the design system, so agents are not told to read it | Update the project (chapter 2). |
| The request raises no questions | the agent says so in one line and skips stage 1 and its gate | Nothing: the request is the contract. |
| The context is compacted mid-task | the agent forgets the file | It re-reads the accepted file. |

## Practice

1. Run `python3 -m unittest discover -s tests -p 'begin_test.py'`. How many tests, and which one fails if you swap two stages in the kit's `baseline.md`? *Seven; `test_the_list_is_numbered_in_order_and_names_each_stage_skill`.*
2. In a repository with `flow: explicit` the engineer writes "add refunds to orders", and the agent has questions. Does the flow start? *No: only steering applies. It starts if the request also says to use the baseline framework.*
3. The same request in a repository with `flow: auto`. *It starts, because the agent has questions.*
4. What does the engineer see at the end of stage 2, and what happens next? *A report against the accepted file and a request to accept the code; the documentation stage starts only after they accept.*
5. Which files change to add a fourth stage? *The list in `skills/baseline-init/assets/kit/baseline/baseline.md`, the stage's skill when it is not `baseline-begin`'s own, and the expected stages in `tests/begin_test.py`; `baseline-begin` itself does not change.*
6. In a repository with `flow: auto` the engineer writes only "make the primary colour teal". Does the flow start? *No: a design decision on its own goes to `baseline-design-system`.*
