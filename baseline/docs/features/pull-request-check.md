# The pull request check
covers: the baseline check a pull request shows, what it fails on, and how to run it locally

## What it is and why

Every pull request and every push to `main` or `master` runs `python3 baseline/check.py` through `.github/workflows/baseline.yml`, under the name `baseline check`. It looks only inside `baseline/` and fails on:

- a `flow` in `baseline/baseline.yml` that is neither `auto` nor `explicit`, or a skipped family that does not exist
- a document that exists but lacks a required section
- an unclosed code fence, or a Mermaid diagram that is malformed or does not render
- a link between baseline documents that points at nothing
- an `empty-family` flag for a family that is neither skipped nor written, or that names no family
- a design system without its README, a design README without a valid `level:` line, or level `renders` with no render

The required headings are the ones the documentation skill's references list, and a test keeps the two lists equal.

## Who can use it

Anyone who opens a pull request in a repository that has the workflow sees it. Anyone with Python 3.9 or later can run the same file locally.

## What a person can do

```mermaid
flowchart LR
    A["open or update a pull request"] --> B["baseline check runs"]
    B -->|"0 errors"| C["green: notices only"]
    B -->|"errors"| D["red: read the error lines"]
    D --> E["fix, or run locally:<br/>python3 baseline/check.py"]
    E --> A
```

*The same command runs on a laptop and in CI. Diagrams are rendered wherever `mmdc` is installed, which CI does.*

- **Read the lines.** `error:` lines fail the check and name a file, and a line number for diagram and link errors. `notice:` lines never fail it: `not yet documented: course` says a needed family has no page yet.
- **Run it locally.** `python3 baseline/check.py` checks the repository it lives in; `python3 baseline/check.py REPO` checks another; `--no-render` skips the renderer.
- **See the diagrams checked.** With the Mermaid renderer (`mmdc`) installed the check renders each block and reports how many it rendered. Without it the check reads each block's form and says that the blocks were not rendered.
- **Skip a family.** List it in `documents_skipped` in `baseline/baseline.yml`; the check then stops noting it as not yet documented, and an `empty-family` flag for it stops failing.

## When things go wrong

| What the person sees | What it means | What they can do |
|---|---|---|
| `missing section "## X"` | a document lacks an exact heading line | add the heading as its own line, outside a code fence |
| `the link to X does not resolve` | a link inside `baseline/` points at a missing file | fix the path |
| `Mermaid block does not render: ...` | the renderer rejected the diagram | fix the syntax; run with `mmdc` to see it before CI |
| `unknown Mermaid diagram type` / `empty Mermaid block` | the first line of the block is not a known diagram type | start it with `flowchart`, `sequenceDiagram` and so on |
| `the empty-family flag for X stands` | the family has no page and is not skipped | write the family, or add it to `documents_skipped` |
| `documents_skipped names an unknown family` | a typo in `baseline.yml` | use the six names |
| `flow must be one of auto, explicit, not 'X'` | the `flow` line has another value | write `flow: auto` or `flow: explicit`, or delete the line: a missing `flow` means `auto` |
| `design-system/README.md: missing` | the folder exists without its README | write it, or remove the folder |
| `no level: line` or `level must be one of ...` | a design README does not state its level, or states another word | add `level: guidelines`, `renders` or `storybook` on its own line |
| `level is renders but ... holds no file` | `renders/` is empty | add a render, or lower the level |

## Limits today

It reads nothing outside `baseline/`, so it neither looks for a `storybook` catalogue nor compares the UI with the design system. It does not check that a document has its `covers:` line, and follows only links that point inside `baseline/`. A local run without `mmdc` cannot say that a diagram renders.
