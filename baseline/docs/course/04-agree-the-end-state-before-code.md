# Agree the end state before code
covers: turning new work into an accepted desired-state file with the baseline-brainstorm questions protocol and next_number.py, with what it settles as ADRs, standards or design-system changes, as the first stage of the flow and before any code is written

## The flow

```mermaid
flowchart TD
    A["the flow starts (chapter 6) and reaches stage 1"] --> B{"does the request settle everything"}
    B -->|"yes"| X["no brainstorm"]
    B -->|"no"| C["agent lists its questions and a proposed file name"]
    C --> N["next_number.py REPO prints NNNNN"]
    N --> Q["one question at a time, each led by<br/>a diagram, or a render for design"]
    Q -->|"engineer says done"| M{"another question"}
    M -->|"yes"| Q
    M -->|"no"| F["write baseline/desired-state/NNNNN-name.md"]
    F --> G{"engineer reads it"}
    G -->|"comments"| F
    G -->|"accepts"| D["stage 1 ends: baseline-begin carries on<br/>with the implement stage"]
```

*Nothing is written until the last question is answered, and no code starts until the engineer accepts the file. The skill never starts by itself: `baseline-begin` runs it, or the engineer names it. It follows [the stages and their gates](../architecture/README.md#the-stages-and-their-gates) in the architecture overview.*

## Walkthrough

Only one piece of this chapter is code, `next_number.py`; the rest is instruction text that `skills/baseline-brainstorm/SKILL.md` gives the agent. An agent skill is a folder whose `SKILL.md` header (`name`, `description`) tells the agent when to load it.

**1. When.** The skill is stage 1 of the flow: `baseline-begin` runs it (chapter 6), or the engineer names it. It never starts by itself. It runs again when a decision during coding deviates from the accepted file. It runs in the main session, never in a subagent, because it needs back and forth with the engineer. When the request raises no questions, the agent says so in one line and the stage and its gate are skipped (`baseline.md`).

**2. The number.** The file name starts with five digits. `next_number.py` lists `baseline/desired-state/`, takes the highest number it finds plus one, and prints it padded to five digits.

```python
# skills/baseline-brainstorm/scripts/next_number.py
NUMBERED_RE = re.compile(r"^(\d{5})-")
...
return "%05d" % (max(used) + 1 if used else 1)
```

`^(\d{5})-` is a regular expression: exactly five digits at the start of a name, then a dash. A file and a folder both count, so a number is never reused. The agent then names the topic in two to four words, for example `00012-order-refunds`.

**3. One question at a time.** For each question the agent leads with a diagram chosen from `references/diagram-guide.md`: an ER diagram for a data change, a sequence diagram or flowchart for a flow, a state diagram for a lifecycle, a component flowchart for parts and dependencies, side-by-side boxes for options. One idea per diagram, about twelve nodes at most, one italic line under it. The agent gives the options, its recommendation first with one reason, and stays on the question until the engineer says done. It keeps notes and writes no file yet. A question about the design system (how the UI looks, sounds or moves, or what it is built on) is asked as the `baseline-design-system` skill says, which the agent loads then, and a render of the options may stand in for the diagram (chapter 7).

**4. The file.** `assets/desired-state-template.md` has three parts.

```markdown
## End state          diagrams first, then a checklist of what is true when this is done
## Arrival decisions  ### D1. the decision / Why: / Not taken: an option, why it lost
## Settles            the ADRs, standards and design-system changes this leads to, or "none"
```

**5. What to record.** `references/deciding-adrs-and-standards.md` separates what a conversation can settle.

| The engineer said | Record |
|---|---|
| "Every payload type is a record." | a standard |
| "We will use Postgres, not DynamoDB." | an ADR |
| "We will use shadcn." | a design-system change |
| "Call that variable `total`." | neither |

A component library or a styling system is design-system material and not an ADR. The agent may suggest an ADR or a standard in the chat ("I would make this a standard", "I would make this an ADR") and the engineer may say it first. Only their yes puts one in the file's Settles part, which also lists the design-system changes they decided.

**6. After acceptance.** The stage ends. When `baseline-begin` is running the flow it carries on with the next stage in `baseline/baseline.md`, which writes each listed ADR, standard and design-system change in a decisions PR and then the code (chapter 6). No design-system file is written before that: its exact values wait in the arrival decisions. When the engineer named this skill directly, the skill stops here.

**7. A deviation.** A decision that contradicts the file is put to the engineer with a before-and-after diagram. Only after an explicit yes does the agent amend the file, keeping the old option under "Not taken" with the reason it changed.

Recorded on 053b3ee, in a temporary folder with `00001-a.md`, `00007-b.md` and a folder `00009-old` in `baseline/desired-state/`:

```text
$ python3 skills/baseline-brainstorm/scripts/next_number.py REPO
00010
```

## Alternatives and why this one

- **One question at a time, or a questionnaire.** One at a time, until the engineer says done. Reason, `inferred`: a diagram per question stays readable and each answer can change the next question.
- **Keep the decisions in the chat, or in a file.** A file, which `baseline.md` says to re-read after a compaction. Reason, `inferred`: the chat does not survive compaction and the file can be reviewed.
- **A subagent, or the main session.** The main session; `SKILL.md` gives the reason: it needs back and forth with the engineer.
- **Count the files, or take the highest number plus one.** The highest plus one, and a numbered folder counts too. `test_a_folder_with_a_number_counts_so_a_number_is_never_reused` names the reason.
- **Paste the Q&A into the file, or only the decisions.** Only the decisions and the options not taken. Reason, `inferred`: the file is the single context the coding agent gets, so it must stand alone and stay short.

## Pitfalls and failure modes

| What happens | How it shows | What to do |
|---|---|---|
| Nothing in code stops an agent from coding before acceptance | no error anywhere | The rule is in `SKILL.md` and `baseline.md`; the engineer's acceptance is the gate. |
| A name has six digits or no dash | `next_number.py` ignores it | Name files `NNNNN-name.md`. |
| The repository path is wrong | `error: ... is not a directory`, exit 2 | Pass the repository root. |
| The folder is empty or missing | it prints `00001` | Nothing: that is the first number. |
| A deviation is settled silently | the file no longer matches the code | Ask with a diagram, then amend the file. |
| The design system is edited during the brainstorm | `baseline/design-system/` changes before the file is accepted | Undo the edit; keep the values as arrival decisions and list the change under Settles. |
| Context is compacted mid-task | the agent forgets the file | Re-read the accepted file. |

## Practice

1. In a temporary folder, create `baseline/desired-state/00001-a.md`, `00007-b.md` and a folder `00009-old`, then run `next_number.py` on it. *`00010`.*
2. Add `1-short.md` and `000011-x.md` and run it again. *Still `00010`: neither name matches five digits and a dash.*
3. Which diagram does the guide choose for a question about the statuses an order passes through? *A state diagram (`stateDiagram-v2`).*
4. The engineer says "from now on every handler returns a result object". An ADR, a standard or neither? *A standard: a blanket rule about how code is written.*
5. The engineer says "we will use shadcn". Where does it go? *The design system, not an ADR.*
