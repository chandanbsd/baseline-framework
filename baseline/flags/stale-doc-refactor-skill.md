# The baseline-refactor skill says it is a placeholder in version 0.2.0
kind: stale-doc
about: skills/baseline-refactor/SKILL.md

The body says "This skill is a placeholder in version 0.2.0", and `metadata.version` in the same file is 0.4.0. `tools/bump_version.py` rewrites only the version line in the header, so the sentence in the body stays behind at every release. The file was not edited.
