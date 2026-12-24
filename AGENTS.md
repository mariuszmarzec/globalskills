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


## Soft documentation sync
For every change, check whether users, skill authors, or agent runtimes would
need different instructions. Update the affected documentation in the same
change. Behavior-neutral refactors do not need a docs edit if the docs remain
accurate; explain that in the completion summary. Avoid duplicate generated
files and speculative instructions.

Before finishing, report verification and documentation paths changed (or why
no update was required).
