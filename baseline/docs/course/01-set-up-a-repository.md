# Set up a repository
covers: setting up a repository with init.py, from choosing document families and a flow mode to installing the baseline instructions and interaction rule

## The flow

```mermaid
flowchart TD
    E["engineer: initialise the baseline in this repo"] --> Q["agent asks which document families do not apply"]
    Q --> FQ["agent asks how the flow starts:<br/>auto or explicit"]
    FQ --> D["init.py REPO --dry-run"]
    D --> L["one line per action:<br/>create, keep, append, note, skipped families, flow"]
    L --> Y{"engineer says yes"}
    Y -->|"no"| S["nothing written"]
    Y -->|"yes"| W["init.py REPO"]
    W --> R["baseline/ with interaction rules, workflow,<br/>AGENTS.md pointer, CLAUDE.md: nothing committed"]
```

*The same script runs twice with the same arguments, so the lines the engineer approves are the lines that are executed. Everything lands inside `baseline/` except the pointer, `CLAUDE.md` and the workflow. It follows [Init](../architecture/README.md#init) in the architecture overview.*

## Walkthrough

Snippets are shortened, and a comment after `#` that is not in the source is added for you.

**1. The agent's part.** `skills/baseline-init/SKILL.md` has the agent ask which of the six document families to skip and how the flow should start. The skill recommends the default, `auto`, which can also start the flow when the engineer requests work and the agent has questions about what to build. In both modes the interaction rules apply and ADRs and standards steer code. The agent runs the dry run with the chosen settings, shows the output including the `flow:` line and writes the files after approval. An agent identifies a skill through the YAML header of its `SKILL.md` and follows the Markdown instructions below it.

**2. Arguments.** `init.py` is a plain Python script. `argparse` reads `target`, `--skip`, `--flow` and `--dry-run`; `pathlib.Path` is a path object where `/` joins parts.

```python
# skills/baseline-init/scripts/init.py
parser.add_argument("target", type=Path, help="the repository to set up")
parser.add_argument("--skip", default="", help="document families that do not apply, ...")
parser.add_argument("--flow", default=kit.DEFAULT_FLOW, help="how the flow starts: auto, explicit (...)")
parser.add_argument("--dry-run", action="store_true", help="print what would happen and write nothing")
```

`--skip` goes through `kit.parse_skip`, which accepts only the names in `kit.FAMILIES = ("readme", "architecture", "course", "features", "deployment", "reference")` and returns them in that order, so `--skip course,deployment` and `--skip deployment,course` give the same `baseline.yml`. `--flow` goes through `kit.parse_flow`, which accepts only `kit.FLOWS = ("auto", "explicit")` and defaults to `auto`.

**3. Refusals come first.** The script returns exit 2 for an invalid target, an unknown family or flow, an existing `baseline/baseline.yml` or a non-UTF-8 `AGENTS.md`. While planning each kit file it calls `kit.file_path_conflict`. That check finds a directory in place of an expected file or a file blocking one of its parent directories. The write loop starts only after the plan completes.

**4. The file list.** `kit.kit_files(version, skipped, flow)` returns a dictionary from relative path to content. `baseline/baseline.yml` is built by `kit.baseline_yml` and holds the three keys the project owns.

```python
# skills/baseline-init/scripts/kit.py
return "baseline_version: %s\ndocuments_skipped: [%s]\nflow: %s\n" % (version, ", ".join(skipped), flow)
```

`kit.OWNED` names four baseline-owned files, including `baseline/interaction/answer-questions-before-acting.md`. `render_owned` puts a header line in front of each shipped body.

```python
# skills/baseline-init/scripts/kit.py
text = template % (version, _digest(body)) + "\n" + body   # header, then the shipped body
```

The Markdown files use `<!-- baseline version=0.4.0 sha256=<hash of the body> -->`. The check and the workflow use `# baseline version=... sha256=...`. `hashlib.sha256` hashes the body after line endings are turned into `\n`, so a file checked out with Windows line endings is not seen as edited. `kit.installed_version()` reads `metadata.version` from the skill's `SKILL.md` with a regular expression.

**5. Keep, create, append.** For each file the script prints `keep` when the path exists and `create` when it does not, and queues only the creates. `AGENTS.md` has three outcomes.

```python
# skills/baseline-init/scripts/init.py
verb = "keep" if kit.has_pointer(current) else "append"      # the file exists
...
current, verb = NEW_AGENTS_MD, "create"                      # it does not
```

`has_pointer` looks for the text `baseline/baseline.md`. `with_pointer` appends the four-line `AGENTS.pointer.md` after a blank line and uses the file's own line endings (`newline_of`). Files are opened with `newline=""` so Python does not translate line endings. The four lines are what every later agent session reads first.

```markdown
## Baseline

Before you generate code, read `baseline/adr/` and `baseline/standards/`, and before UI code also `baseline/design-system/` if it exists.
The rest of the baseline's instructions are in `baseline/baseline.md`. Read it before your first task.
```

**6. Write.** Only after every check does the loop at the end create parent folders and write. `CLAUDE.md` is created with the single line `@AGENTS.md` when it is absent; when it exists without that line the script prints a `note:` and does not touch it. Init creates no `baseline/design-system/`: `SKILL.md` says a project with a user-facing frontend gets one from the `baseline-design-system` skill (chapter 7).

A dry run on a new folder (ran on c611eb8, with `--skip course,deployment --flow explicit`):

```text
create AGENTS.md
create baseline/interaction/answer-questions-before-acting.md
create baseline/baseline.md
create baseline/check.py
create .github/workflows/baseline.yml
create baseline/baseline.yml
create CLAUDE.md
create baseline/adr/TEMPLATE.md
create baseline/standards/TEMPLATE.md
skipped families: course, deployment
flow: explicit
dry run: nothing written
```

`flow:` is always printed, `auto` when `--flow` is not given, so the engineer sees the mode before the real run writes it.

## Alternatives and why this one

- **Overwrite files that exist, or keep them.** It keeps them (`test_an_existing_workflow_is_kept`). Reason, `inferred`: a project's own `AGENTS.md` and workflow must survive an install.
- **Put the workflow's source under `assets/kit/.github/`.** It is in `assets/kit/github-workflow/`. Reason, stated in a comment in `kit.py`: an asset is never in a hidden folder, so every installer copies it.
- **Copy `check.py` into the project, or run it from the skill's folder.** It is copied to `baseline/check.py` and the workflow runs `python3 baseline/check.py`. Reason, `inferred`: CI in the project should not need the skills installed.
- **Write the instructions into `AGENTS.md`, or a short pointer to a file.** A pointer to `baseline/baseline.md`. Reason: `baseline.md` says it is "replaced whole when the baseline is updated", and `update.py` never writes `AGENTS.md`, so the pointer can stay put.
- **A YAML or hash manifest for the owned files, or a header in each.** A header. Reason, `inferred`: a file carries its own version and hash wherever it is moved.
- **Choose a flow mode per repository.** `init.py --flow` writes the choice into `baseline/baseline.yml`. The skill recommends `auto` because it is the default. Each mode follows the same interaction and steering rules (`baseline.md`).
- **Create a design system at init, or leave it to its own skill.** Init creates none and asks nothing about a frontend. Reason, from `SKILL.md`: it is a project with a user-facing frontend that gets one, from `baseline-design-system`.

## Pitfalls and failure modes

| What happens | How it shows | What to do |
|---|---|---|
| The repository was initialised before | `error: ... is already initialised (baseline/baseline.yml exists); use the update mode`, exit 2 | Use `update.py` (chapter 2). |
| A typo in `--skip` | `error: unknown document family 'nope'; the families are ...`, exit 2 | Use the six names. |
| A mode other than `auto` or `explicit` | `error: unknown flow 'sometimes'; the modes are auto, explicit`, exit 2, nothing written | Use `auto` or `explicit`. |
| `CLAUDE.md` exists without `@AGENTS.md` | `note: CLAUDE.md does not import AGENTS.md ...` | Add the line, after the engineer agrees. |
| `AGENTS.md` is not UTF-8 | `error: AGENTS.md is not UTF-8 text ...`, exit 2 | Fix the file by hand. |
| A file occupies `baseline/interaction` | `error: ... blocks the file ...`, exit 2 | Move the blocking file before rerunning init. |
| Something is already at the path of a template | `keep <path>` instead of `create` | Nothing: it is never overwritten. |

Init commits nothing and opens no pull request.

## Practice

1. Run `python3 skills/baseline-init/scripts/init.py "$(mktemp -d)" --dry-run --skip deployment,course`. Which line names the skipped families, and in what order? *`skipped families: course, deployment`: family order, not the order typed.*
2. Initialise a temporary folder for real, then run the same command on it again. What happens? *Exit 2 with the "already initialised" error, and no file changes.*
3. Find where the hash in `baseline/baseline.md` is computed, and why CRLF does not change it. *`_digest` in `kit.py`, over `_lf(body)`, which replaces `\r\n` with `\n` first.*
4. Initialise a temporary folder for real with `--flow explicit` and read its `baseline/baseline.yml`. *Three lines: `baseline_version: 0.4.0`, `documents_skipped: []` and `flow: explicit`.*
5. Run `init.py` with `--flow sometimes`. What is printed, and is anything written? *`error: unknown flow 'sometimes'; the modes are auto, explicit`, exit 2, and the folder is untouched.*
