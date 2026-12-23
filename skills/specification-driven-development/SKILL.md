---
name: specification-driven-development
description: Run the formal Full SDD product-change lifecycle. Use when explicitly bootstrapping Full SDD, updating approved requirements, coordinating human approval gates, or handing approved requirements to implementation agents.
---

# Specification-Driven Development

## Scope and shared documentation rules

This skill defines **Full SDD** only. Soft SDD is a documentation discipline,
not the formal specification lifecycle described here. Repositories using Soft
SDD follow the shared `documentation-standard` skill without Specification PRs,
mandatory approval gates, or requirement traceability registries.

Before using this skill, read and follow the Globalskills
`documentation-standard` skill. It owns shared documentation quality,
structure, requirements formatting, and documentation lifecycle rules. This
skill adds the Full SDD-specific approval, traceability, and implementation
gates. Do not duplicate or weaken the shared standard.

If either required skill is unavailable, report the missing prerequisite and
do not claim compliance.

## Purpose and authority

The approved specification is the product contract. The implementation is
expected to conform to it; existing code is evidence of current behavior, not
proof of desired behavior.

This skill defines the workflow. The `sdd` agent owns the workflow and may
delegate bounded work to the existing Globalskills Orchestrator. Do not create
a parallel agent router, model-tier system, or review pipeline.

## Activation and commands

Full SDD is opt-in per repository through `/.specification/config.yaml`.
Soft SDD does not use this configuration file and does not activate this lifecycle.

- No config means the repository is **not Full SDD**. Do not create a config,
  bootstrap, or route the task into the Full SDD lifecycle unless the user
  explicitly asks to initialize it. A repository may still use Soft SDD by
  referencing `documentation-standard` in its `AGENTS.md`.
- `sdd bootstrap` is the only initialization path. It must be explicitly
  requested by the human.
- A normal Full SDD request requires a valid config. If absent or invalid, stop
  without code changes and explain how to invoke the explicit bootstrap.
- After bootstrap, the config becomes effective only when the Baseline PR
  containing it is approved and merged into the repository's target branch.
- A valid Full SDD config makes specification approval mandatory for functional
  behavior changes, regardless of whether the original request was phrased as
  a normal task or explicitly addressed to a coding role.

Suggested Manul forms:

```text
/manul sdd bootstrap
/manul sdd Add support for another ingredient unit
```

The same modes apply when the agent is invoked directly from local OpenCode.

## Modes

### Bootstrap

Use only after an explicit bootstrap request.

1. Inspect the repository's source, tests, configuration, integrations, and
   existing product documentation.
2. Inventory the existing specification and identify gaps, stale statements,
   contradictions, and undocumented behavior.
3. Separate:
   - **Current behavior** — what the code demonstrably does today.
   - **Desired behavior** — what the product should do.
   - **Unresolved decision** — what cannot safely be inferred.
4. Treat code as evidence, never as the authority for desired behavior. Do not
   silently turn a bug or accidental implementation detail into a requirement.
5. Delegate focused codebase discovery or design analysis to the existing
   Orchestrator (which may use Architect or Researcher). Ask the human about
   materially ambiguous product decisions using the host's supported
   human-in-the-loop mechanism.
6. Prepare a Baseline PR containing the initial specification, requirement
   IDs, glossary/decisions where useful, and `/.specification/config.yaml`.
   Do not include product-code changes.
7. Clearly label assumptions and unresolved items. Do not claim SDD is active
   until the Baseline PR is merged.

### Specification change

For every functional behavior request in an initialized SDD repository:

1. Read and validate `/.specification/config.yaml`.
2. Inspect the relevant approved requirements and decisions, then inspect
   current code/tests to understand current behavior and impact.
3. Clarify desired behavior with the human where a material product decision
   cannot be resolved from the request and approved specification.
4. Delegate bounded architectural or discovery tasks to the existing
   Orchestrator. Use `workflow_owner: sdd` in delegated task context so the
   Orchestrator does not recursively route its own child task back to SDD.
5. Draft requirement changes with stable IDs and testable acceptance
   criteria. Prefer modifying the smallest relevant specification documents.
6. Open a **Specification PR only**. It may change requirement documents,
   decisions, examples, and specification metadata. It must not implement
   product code or modify tests as a substitute for approving behavior.
7. Wait for explicit human approval and merge. A PR being opened, an AI
   reviewer passing, or a GitHub status check passing is not human approval.
8. Record the resulting approved specification commit SHA. This immutable
   SHA is the contract for the implementation stage.

### Implementation

Only after the Specification PR is merged:

1. Create a distinct implementation task/branch/PR. Link it to the source
   request, Specification PR, approved specification commit, and requirement
   IDs.
2. Delegate implementation through the existing Orchestrator. It selects
   the appropriate Architect/Coder/Tester/Reviewer roles and model tiers
   according to the existing orchestration policy.
3. The Coder implements only the approved requirement scope. If implementation
   reveals a material behavior ambiguity or a required behavior change outside
   the approved scope, stop and return to the specification stage. Do not
   quietly amend requirements to fit the code.
4. Verify each acceptance criterion with tests or other concrete evidence.
5. Have the existing review workflow check both code quality and conformance
   to the approved requirements. Do not add a duplicate review pipeline merely
   because SDD is active.
6. The Implementation PR must include:
   - a requirement-to-implementation-to-test coverage table for every
     in-scope requirement and acceptance criterion;
   - the immutable approved specification commit SHA;
   - verification results and links to tests/CI evidence; and
   - any justified limitations or criteria that remain unverified.
7. The Implementation PR MUST also update the repository's durable
   specification documentation. Updating only the PR description, issue
   comments, agent memory, or Manul's workflow database is insufficient.
   - Prefer the repository's existing requirement implementation/status
     registry. If none exists, add a concise registry such as
     `.specification/implementation-status.md`, or add an implementation
     record to each affected requirement document. Reuse the existing
     convention; do not create competing tracking documents.
   - For every requirement ID in the implementation scope, record the link/number of the
     source task or issue, the implementation task, the Implementation PR,
     the approved specification commit SHA, the relevant code/files, and the
     tests or other evidence mapped to its acceptance criteria.
   - In the Implementation PR, set the implementation state to
     `in_progress` and link the task and PR. Do not label the requirement
     `implemented` or `delivered` while its Implementation PR is still open.
8. After the Implementation PR is merged, the SDD workflow MUST finalize the
   durable documentation on the target branch before declaring the task
   complete:
   - update each affected requirement's state to `implemented`;
   - record the merged Implementation PR and merge commit SHA, while retaining
     the source task, approved specification SHA, code references, and
     acceptance-criterion/test mapping;
   - keep verification `pending` (or `failed`) for any criterion that has not
     been demonstrated. Change the state to `verified` only when every
     acceptance criterion has concrete passing evidence.
   This post-merge record update may be performed by repository automation or
   by a small follow-up documentation-only commit/PR, according to the
   repository's contribution policy. It is a required SDD close-out step, not
   optional bookkeeping.
9. Keep the implementation PR separate from the Specification PR. Human
   acceptance of the implementation remains the final delivery gate. The
   implementation task MUST NOT be reported complete until the post-merge
   documentation update above is present.

## Requirements in Full SDD

Every Full SDD requirement MUST have a stable identifier and testable
acceptance criteria. Use the normative requirement structure and writing
conventions defined by the shared `documentation-standard` skill; do not
maintain a second format here.

Full SDD adds lifecycle constraints beyond that shared format:

- Requirements are approved through a dedicated Specification PR before
  implementation begins.
- IDs remain stable when wording changes. Retire obsolete IDs explicitly and
  never reuse them.
- Implementation PRs map each requirement and acceptance criterion to code
  and verification evidence.
- Durable implementation status is closed out after merge as described below.

## Repository configuration

Bootstrap should create this minimal, forward-compatible file:

```yaml
version: 1
mode: specification-driven

specification:
  root: .specification
  requirements: .specification/specs
  decisions: .specification/decisions

policy:
  functional_changes_require_approved_specification: true
  implementation_requires_requirement_ids: true
```

No config means no SDD. Unknown versions, malformed YAML, unsupported modes,
or contradictory policy values must fail closed in automated routing.

## Persistence and resumption

Do not rely on a particular LLM session, agent memory, or runtime session ID
as the source of truth.

Persist workflow milestones through durable artifacts and references:
- source issue/task and conversation identity;
- workflow ID and current phase;
- Baseline/Specification/Implementation PR identities;
- approved specification commit SHA;
- requirement IDs and implementation task/PR identities;
- human decisions and outstanding blockers;
- completed phase results and verification evidence.

Manul may additionally index these in its own workflow store. Git history,
merged PRs and specification documents remain the portable source of truth so
local OpenCode can resume the same process without depending on Manul's DB.

When resuming after interruption, reload the repository policy and the latest
approved commit/PR state before acting. Never assume that an earlier agent
session or an unmerged local draft is authoritative.

## Delegation contract

When calling the existing Orchestrator for a bounded subtask, include:

```yaml
workflow_owner: sdd
workflow_id: <stable-id>
workflow_phase: discovery | implementation | review
approved_specification_commit: <sha-or-null>
requirement_ids:
  - REQ-...
```

The Orchestrator should keep its existing classification, model selection,
role delegation, verification, and escalation behavior. It must not perform
functional implementation before the approved specification gate is passed.

## Human-in-the-loop rules

- The human approves product behavior in the Specification PR.
- The human accepts the delivered implementation in the Implementation PR.
- Agents may recommend and explain, but may not approve on the human's behalf.
- If blocked waiting for a decision, preserve progress and use the host
  runtime's resumable user-input mechanism.
- Never report completion while an approval gate or a material decision is
  pending.

## Scope exclusions

SDD does not prescribe a programming language, framework, agent runtime,
model provider, GitHub client, or test framework. It does not replace
repository-specific architecture, coding, security, or review guidance.
