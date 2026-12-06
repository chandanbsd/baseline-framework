# The root README describes skills, commands and rules that no longer match the tip
kind: stale-doc
about: README.md

Lines of `README.md` that the tip contradicts. It was not edited: fix them in review, or replace it with the new overview.

- 17, 53, 61, 74, 134, 142: name `baseline-desired-state`, now `baseline-brainstorm` (134 is in the recorded output of an older run).
- 17, 74, 159: call `baseline-documentation` a stub; 74 also lists the check, its CI workflow and real migrations as still to do.
- 17, 22, 209, 231: count six playbooks (`docs/agents/` has five), and 231 links the missing `docs/agents/docs-agent.md`.
- 52, 57: only ADRs and standards steer code (a design system also steers UI code), and CI checks three things (it checks more).
- 147 to 151: show old `init.py` output. The current dry run prints nine `create` lines, including `baseline/baseline.yml`, the templates under `baseline/` and `baseline/interaction/answer-questions-before-acting.md`.
- 157 and 167: say no migration ships and list 48 tests. Migration `0.2.0-to-0.3.0` ships, and 159 tests passed at `c611eb8`.
- 229, 235, 249: an older stack order, the root `baseline.yml` (0.1.0) as the configuration (`baseline/baseline.yml` is at 0.4.0) and one kind of change per PR.
