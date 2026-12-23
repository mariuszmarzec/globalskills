---
name: documentation-standard
description: Create and maintain clear, accurate, traceable project documentation. Use whenever an agent creates, updates, reviews, or reorganizes project documentation, specifications, architecture notes, decisions, API contracts, operational guides, or documentation indexes.
---

# Documentation Standard

## Purpose and authority

This skill defines the shared quality and structure standard for project
documentation across repositories and runtimes. It is the canonical source for
documentation practices; repository-local `AGENTS.md` files should reference
this skill instead of copying its detailed rules.

The repository owns its documentation and its source of truth. This skill
defines quality expectations, not a mandatory directory layout. Preserve
existing conventions when they are coherent; introduce a new structure only
when it materially improves discoverability or removes ambiguity.

## Before editing documentation

1. Read the repository's root `AGENTS.md` and documentation index, usually
   `docs/README.md`, `README.md`, or the documented equivalent.
2. Inspect the canonical pages, source files, schemas, tests, generators, and
   existing decisions relevant to the change.
3. Identify the intended audience and the question the document must answer.
4. Reuse and update the existing source of truth. Search for duplicates before
   creating a new page.
5. Separate confirmed current behavior, desired behavior, assumptions, and
   unresolved decisions. Never present an inference as a verified fact.

If this skill is required by repository instructions but is unavailable in the
runtime, report the missing prerequisite. Do not claim to have applied it.

## Documentation quality

- Be accurate, concise, task-oriented, and understandable without access to
  the authoring conversation or agent session.
- Use descriptive titles and a predictable hierarchy. Put the most useful
  information first.
- Explain purpose, scope, prerequisites, key concepts, behavior, constraints,
  and next actions where relevant. Omit sections that add no value.
- Prefer concrete examples that match the actual implementation. Label
  placeholders and assumptions explicitly.
- Define domain-specific terms and acronyms on first use when the audience may
  not know them.
- Use normative language (`MUST`, `MUST NOT`, `SHOULD`, `MAY`) only for
  actual requirements or policies. Keep explanatory prose distinct from
  normative rules.
- Keep examples, diagrams, tables, configuration snippets, and commands
  synchronized with the implementation. Do not invent flags, paths, outputs,
  or supported behavior.
- Avoid duplicated explanations. Link to canonical API references, schemas,
  generated docs, specifications, or other authoritative pages.
- Do not document secrets, personal runtime configuration, or machine-specific
  values. Use safe placeholders.

## Choosing the right document

Use the smallest durable artifact that serves the need:

- **README / documentation index:** project purpose, quick start, and links to
  authoritative documentation.
- **Guide / how-to:** a goal-oriented procedure with prerequisites, steps,
  expected outcomes, and recovery guidance where useful.
- **Reference:** precise API, configuration, CLI, schema, or integration
  details, preferably generated from its canonical source.
- **Architecture overview:** important components, boundaries, dependencies,
  and data flows. Keep it aligned with the actual code.
- **Decision record (ADR or equivalent):** a material, long-lived decision
  with context, chosen option, rationale, consequences, and status. Do not
  create an ADR for routine implementation choices.
- **Specification:** desired product behavior and testable requirements. Use
  the repository's existing specification convention; do not create a second
  specification system.
- **Operational runbook:** safe procedures, preconditions, observability,
  expected outcomes, and recovery/rollback steps.

Do not force every repository to have every document type or the same folder
structure.

## Requirements and acceptance criteria

When a change needs an explicit behavioral contract, express each requirement
as a stable, testable statement. Use the repository's established ID scheme;
do not invent a competing one.

Recommended format when no repository convention exists:

```markdown
### REQ-<DOMAIN>-NNN — <short name>

**Requirement**

The system MUST ...

**Rationale**

Why this behavior is needed, without repeating the requirement.

**Acceptance criteria**

- Given ..., when ..., then ...
- Boundary or edge case ...
- Regression expectation ...

**Verification**

- Test or observable evidence that demonstrates each criterion.
```

Keep IDs stable when wording changes. Retire obsolete IDs explicitly and never
reuse them. Do not impose requirement IDs or formal acceptance gates on every
small change; use the level of rigor appropriate to the repository's chosen
workflow.

## Decisions and uncertainty

- Record a decision when its rationale is likely to matter to future
  contributors or when it changes an important architectural/product
  constraint.
- Distinguish current behavior from desired behavior when they differ.
- Surface unresolved product, security, compatibility, or operational choices
  instead of silently choosing among materially different options.
- Mark assumptions and provisional decisions so they cannot be mistaken for
  approved facts.

## Documentation lifecycle

- Documentation affected by an implementation change is part of that change
  and should be updated in the same PR.
- A behavior-neutral refactor does not require documentation churn if the
  existing docs remain accurate. Still perform the impact check and report
  why no update was needed.
- Update the canonical source, not generated output. Regenerate generated
  documentation through its supported workflow.
- Keep the documentation index and inbound/outbound links current.
- Verify relative links, documented commands, examples, and configuration
  snippets when practical. State what was and was not verified.
- Remove or mark stale guidance when behavior changes; do not leave competing
  instructions behind.
- Before completion, report documentation paths changed or explain why no
  documentation update was required.

## Workflow levels

This standard is used by both Soft SDD and Full SDD, but it does not itself
activate a formal specification workflow.

- **No SDD:** use the repository's ordinary contribution process. Apply this
  skill when documentation is requested or when repository instructions
  require it.
- **Soft SDD:** check documentation impact for every change and update the
  relevant canonical pages in the same change. No mandatory Specification PR,
  approval gate, requirement registry, or separate implementation lifecycle.
- **Full SDD:** additionally follow the
  `specification-driven-development` skill. Its specification approval,
  traceability, implementation, and post-merge close-out rules take precedence
  where they add stricter requirements.

Soft SDD is documentation discipline, not a lightweight way to bypass Full
SDD approval gates. A repository with Full SDD enabled must never downgrade a
functional change to Soft SDD.
