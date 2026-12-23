# Agent instructions

## Project documentation
- Start with [docs/README.md](docs/README.md), then read the relevant skill or
  canonical agent definition before editing it.
- Treat `agents/<name>.md` as the canonical agent source. Generated runtime
  agent files are outputs of the installer and must not become independent
  sources of truth.
- Keep installer behavior, generated destinations, runtime compatibility, and
  skill instructions synchronized with implementation.
- Never commit credentials, personal runtime configuration, or machine-specific
  installation state.

## Shared documentation standard

This repository uses the shared Globalskills `documentation-standard` skill
for documentation quality and lifecycle rules. Before creating, updating,
reviewing, or reorganizing project documentation, load and follow that skill
from the local agent skill system. Its canonical source is
https://github.com/mariuszmarzec/globalskills/tree/master/skills/documentation-standard.

If the skill is unavailable, report the missing prerequisite and do not claim
to have applied the standard. If documentation changes are required for the
task, treat the missing skill as a blocker rather than guessing. Globalskills
owns the shared standard; this repository owns its documentation and source
of truth. Do not copy the full skill into this repository or impose a
one-size-fits-all documentation layout.

If `.specification/config.yaml` enables Full SDD, also load and follow the
Globalskills `specification-driven-development` skill. Full SDD approval and
traceability gates take precedence; Soft SDD must never weaken them.

## Soft documentation sync
For every change, check whether users, skill authors, or agent runtimes would
need different instructions. Update the affected documentation in the same
change. Behavior-neutral refactors do not need a docs edit if the docs remain
accurate; explain that in the completion summary. Avoid duplicate generated
files and speculative instructions.

Before finishing, report verification and documentation paths changed (or why
no update was required).
