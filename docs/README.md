# Global Skills documentation

Global Skills is the canonical source repository for reusable agent skills and
multi-runtime agent definitions.

## Start here

- [Root README](../README.md) — installation, generated destinations, runtime support and operator setup.
- [Canonical agent definitions](../agents/) — one maintained source per agent; installer-generated files are derived outputs.
- [Skills](../skills/) — self-contained skills, each with its own `SKILL.md` and optional references/scripts.\n  - [Documentation Standard](../skills/documentation-standard/SKILL.md) — shared documentation quality and lifecycle rules.\n  - [Specification-Driven Development](../skills/specification-driven-development/SKILL.md) — formal Full SDD lifecycle and approval gates.
- [Installer](../install.sh) — installation/update behavior and runtime resource deployment.

## Source-of-truth rules

Edit canonical source files and the installer, not generated user-level copies.
When changing an installer destination, generated format, skill discovery rule,
or supported runtime, update the README and any relevant skill documentation.
Check that install/update behavior remains safe and idempotent.
