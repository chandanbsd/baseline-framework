# Check the baseline folder
covers: the check CI runs on every pull request: the flow mode, required headings, the design system's README, levels and renders, Mermaid blocks, links between baseline documents and empty-family flags

## The flow

```mermaid
flowchart TD
    PR["pull request, or a push to main or master"] --> WF["workflow: checkout, Python 3.12,<br/>Node 22, install mermaid-cli 12"]
    WF --> CK["python3 baseline/check.py"]
    CK --> Y{"baseline/baseline.yml exists"}
    Y -->|"no"| P0["notice, pass"]
    Y -->|"yes"| FM["flow is auto or explicit, or missing"]
    FM --> H["required headings of every document that exists"]
    H --> F["empty-family flags"]
    F --> DS["design system, when the folder exists:<br/>READMEs, level lines, renders"]
    DS --> M["every baseline/**/*.md: fences, Mermaid form, links"]
    M --> R["render Mermaid blocks with mmdc, when it is on the PATH"]
    R --> V{"any error"}
    V -->|"no"| OK["exit 0"]
    V -->|"yes"| KO["exit 1: the check on the pull request fails"]
```

*The check reads only `baseline/`. A family that is needed and not written yet is a notice, never an error. It follows [the check on a pull request](../architecture/README.md#the-check-on-a-pull-request) in the architecture overview.*

## Walkthrough

Snippets are shortened, and a comment after `#` that is not in the source is added for you.

**1. The workflow.** `.github/workflows/baseline.yml` is GitHub Actions configuration: `on:` says when it runs, a job is a list of `steps`, a step either `uses:` a published action or `run:`s a shell command.

```yaml
on:
  pull_request:
  push:
    branches: [main, master]
steps:
  - uses: actions/checkout@v7
  - uses: actions/setup-python@v7
  - uses: actions/setup-node@v7
  - run: npm install --global @mermaid-js/mermaid-cli@12
  - run: python3 baseline/check.py
```

Node and `mermaid-cli` are there only to provide `mmdc`, the command that turns Mermaid text into an image.

**2. The flow mode.** `baseline/baseline.yml` carries `flow`, which is `auto` or `explicit`, and a missing `flow` means `auto`. `read_flow` finds the line with a regular expression that ignores a trailing `# comment` and strips quotes; the check is an error only when the line exists and its value is neither mode.

```python
# baseline/check.py
FLOWS = ("auto", "explicit")
flow = read_flow(read(config))
if flow is not None and flow not in FLOWS:
    errors.append("baseline/baseline.yml: flow must be one of %s, not %r" % (", ".join(FLOWS), flow))
```

The check does not read what the mode does: the agent follows `baseline/baseline.md` for that.

**3. What a document must contain.** `REQUIRED` maps each family to a file pattern under `baseline/docs/` and the exact headings it needs.

```python
# baseline/check.py
"course": [
    ("course/README.md", (), ["## Chapters"]),
    ("course/*.md", ("course/README.md",), ["## The flow", "## Walkthrough", ...]),
],
```

`Path.glob` expands the pattern; the middle element lists paths the pattern must skip (the index is not a chapter; `features/users-and-access.md` is not a feature page). A family counts as written when any file matches.

**4. Prose against code.** `scan` walks the lines once and splits them into prose and fenced blocks, tracking the open fence marker. A heading is present only if some prose line, with trailing spaces removed, equals it, so a heading shown inside a code fence does not count and `## Walkthrough (draft)` does not match `## Walkthrough`.

**5. Mermaid form.** `mermaid_problem` skips blank lines, `%%` comments and a `---` front matter, then requires the first word of the next line to be a known diagram type from the `DIAGRAMS` set. That tests the form only; it does not parse the diagram.

**6. Links.** `LINK_RE` finds Markdown links after inline code is removed. `link_target` ignores anchors (`#...`), `//...` and anything with a scheme (`https:`, `mailto:`), strips a `#fragment` or `?query`, and resolves the rest from the document's folder. A link is an error only when it points inside `baseline/` at something that does not exist, so links to code elsewhere in the repository are not followed.

**7. Rendering.** With `mmdc` found by `shutil.which`, each block is written to a temporary `.mmd` file and rendered to SVG with a 180-second limit; any non-zero exit is an error that shows the renderer's first useful lines without its stack frames (`error_detail`). When the environment variable `CI` or `GITHUB_ACTIONS` is set, a small browser config with `--no-sandbox` is passed. Without `mmdc` the blocks are not rendered and one notice says how many.

**8. Empty-family flags.** For each `baseline/flags/empty-family-*.md`, the check reads `about:`; the flag is an error while that family is neither in `documents_skipped` nor written. This is how a documentation run tells the engineer to either skip a family or fill it.

**9. The design system.** `check_design_system` runs only when `baseline/design-system/` exists, so a project without a frontend is asked for nothing. The root `README.md` must be there. It, and each frontend's own README one folder down (`design-system/admin/README.md`), needs a `level:` line.

```python
# baseline/check.py
LEVELS = ("guidelines", "renders", "storybook")  # of a design README
LEVEL_RE = re.compile(r"^level:[ \t]*(.*?)[ \t]*$", re.M)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
own = sorted(path for path in folder.glob("*/README.md") if path.parent.name != "renders")
```

`re.M` makes `^` and `$` match at every line, and `re.S` lets `.` cross line ends, so one pattern removes a comment that spans lines. `glob("*/README.md")` looks exactly one folder down. `read_level` searches only the prose that `scan` returns, so a `level:` inside a code fence or an HTML comment does not count, and the first one left wins.

| Level | The check also asks for |
|---|---|
| `guidelines` | nothing |
| `renders` | a file at any depth under `renders/` beside that README |
| `storybook` | nothing: the catalogue lives in the app code, which the check does not read |

```python
# baseline/check.py, holds_a_file
return any(
    path.is_file() and not any(part.startswith(".") for part in path.relative_to(folder).parts)
    for path in folder.rglob("*")
)
```

`rglob("*")` walks every depth, `any` stops at the first match, and a hidden file such as `.gitkeep` does not count. Design documents then get the same Mermaid and link checks as every other file under `baseline/`.

**10. Result.** Lines start with `error:` or `notice:`, the last line counts both, and the exit code is 0, 1 or 2 (2 when the repository argument is not a folder).

Recorded on 053b3ee (output shortened): a temporary repo from `init.py` whose `flow` was changed to `sometimes`, with an architecture page that has only `## What the system is`, a Mermaid block and a link to `missing.md`, and a design system README saying `level: renders # medium`, run with `--no-render`:

```text
error: baseline/baseline.yml: flow must be one of auto, explicit, not 'sometimes'
error: baseline/docs/architecture/README.md: missing section "## Big picture"
error: baseline/docs/architecture/README.md: missing section "## Components"
error: baseline/docs/architecture/README.md: missing section "## Key flows"
error: baseline/design-system/README.md: level must be one of guidelines, renders, storybook, not 'renders # medium'
error: baseline/docs/architecture/README.md:5: the link to missing.md does not resolve
notice: not yet documented: readme
baseline check: 6 errors, 5 notices
```

## Alternatives and why this one

- **Check the whole repository, or only `baseline/`.** Only `baseline/` (the module docstring and `test_documents_outside_baseline_are_never_read`). Reason, `inferred`: a team's own documents must never fail a check they did not opt into.
- **Fail when `mmdc` is missing, or check the form and say so.** Form and a notice. Reason, `inferred`: the check must run on a laptop without Node.
- **Parse headings with a Markdown library, or compare whole lines.** Whole lines, outside fences. Reason, `inferred`: the standard library has no Markdown parser, and an exact line is unambiguous.
- **Fail on a missing family, or notice.** A notice, and an error only through an `empty-family` flag. Reason, `inferred`: a repository that has just been initialised has nothing written and must still pass.
- **Check that `covers:` exists.** Not checked; `covers.py` lists the lines and shows `(no covers line)`.
- **Require sections in a design system, or only a level.** Only a level (`test_a_one_line_design_system_passes_with_no_required_sections`). Reason, stated in the design system template: "State only what you want to control: what is left unsaid is the code's."
- **Check that a `storybook` catalogue exists, or not.** Not checked. Reason, stated: the skill keeps the catalogue with the app code, and the check reads only `baseline/` (its docstring).

## Pitfalls and failure modes

| What happens | How it shows | What to do |
|---|---|---|
| A required heading has another level or extra words | `missing section "## ..."` | Make the line exactly the heading. |
| The heading is only inside a code fence | the same error | Put it outside the fence. |
| A link to a document inside `baseline/` is wrong | `the link to X does not resolve` with the line number | Fix the path. Anchors are not checked. |
| `mmdc` is not installed locally | a notice, exit 0 | The diagrams were not rendered; CI renders them. |
| A diagram has a syntax error `mmdc` rejects | `Mermaid block does not render: ...` | Fix it; only CI sees this without `mmdc` locally. |
| An unclosed fence | `unclosed code fence` | Close it. |
| `documents_skipped` names something that is not a family | an error naming the six families | Use the six names. |
| `flow` is anything but `auto` or `explicit` | `flow must be one of auto, explicit, not 'X'` | Write `flow: auto` or `flow: explicit`, or delete the line (a missing `flow` means `auto`). |
| An `empty-family` flag whose `about:` is not a family | an error | Write `about:` followed by the family key, for example `deployment`. |
| `baseline/design-system/` without a `README.md` | `missing; a design system starts with this file` | Write it, or remove the folder. |
| No `level:` line outside comments and code fences | `no level: line; it takes one of guidelines, renders, storybook` | Add the line to the README's text. |
| Something follows the level on its line | `level must be one of guidelines, renders, storybook, not 'renders # medium'` | Keep only the word. An HTML comment may follow it. |
| `level: renders` with nothing but `.gitkeep` under `renders/` | `level is renders but ... holds no file` | Add the render, or lower the level. |

## Practice

1. Make a temporary repo with `init.py`, write `baseline/docs/architecture/README.md` containing only the line `## What the system is`, and run `python3 baseline/check.py REPO`. How many errors? *Three: the three other required headings.*
2. Add a Mermaid block whose first line is `flowchart LR` and run it again with `--no-render`. Is there a notice about rendering? *No: `--no-render` skips the renderer and its notice.*
3. Add `[x](missing.md)` on line 6. What does the error say? *The path of the document, `:6:` and `the link to missing.md does not resolve`.*
4. Create `baseline/flags/empty-family-course.md` containing `about: course`. Why does the check fail, and what two things end the failure? *The family is neither skipped nor written; list `course` in `documents_skipped`, or write a course document.*
5. Change `flow: auto` in the temporary repo's `baseline/baseline.yml` to `flow: sometimes` and run the check. What does it say, and does deleting the line pass? *`flow must be one of auto, explicit, not 'sometimes'`; yes, a missing `flow` means `auto`.*
6. Write `baseline/design-system/README.md` containing only `level: renders` in the temporary repo and run the check. Name two things that end the error. *A file under `design-system/renders/`, or `level: guidelines`.*
