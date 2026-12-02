---
name: test-driven-development
description: Use before implementing or changing production behavior for features, bug fixes, and refactors when a meaningful automated test can be written.
license: MIT
---

# Test-Driven Development

## Purpose

Define expected behavior with a test before changing production behavior. The test should demonstrate the missing or incorrect behavior, then remain as a regression guard.

Use this skill for:
- new behavior and feature work;
- bug fixes, including regressions found during debugging;
- refactors where externally observable behavior must remain unchanged;
- changes to business rules, state transitions, ordering, retries, persistence, APIs, or concurrency.

Do not turn non-behavioral work into a test ceremony. Documentation-only changes, formatting, generated output, and configuration-only changes should use their appropriate validation. If no practical automated test seam exists, state why and choose the closest reliable observable verification. The absence of an existing test suite is not, by itself, a reason to skip a regression test for a reproducible bug.

Use this skill together with `testable-design`, `unit-testing-language-agnostic`, and the project's platform-specific testing guidance.

## The RED-GREEN-REFACTOR loop

For each independently meaningful behavior:

### 1. RED — express the expected behavior

- Read the relevant requirements, existing tests, and current implementation.
- Choose one observable behavior and write the smallest representative test for it.
- For a bug, make the test reproduce the original symptom. For a feature, make it express the requested contract.
- Run the focused test before changing production code.
- Confirm that it fails for the expected behavioral reason. A syntax error, broken fixture, missing dependency, or unrelated setup failure is not a valid RED result.
- If it unexpectedly passes, determine whether the behavior already exists or the test is ineffective. Correct the test or report that no implementation change is needed.

### 2. GREEN — make the smallest change

- Change only what is required to satisfy the failing test.
- Avoid speculative options, abstractions, unrelated cleanup, and bundled refactors.
- Run the focused test again and confirm that it passes.
- If it still fails, inspect the failure and make the smallest justified correction. Do not weaken the test to make the implementation appear correct.

### 3. REFACTOR — improve without changing behavior

- Refactor only after the focused test passes.
- Remove duplication and improve names or structure only when there is a concrete benefit.
- Keep the behavior unchanged and rerun the focused test after refactoring.
- Repeat the loop for the next distinct behavior rather than writing one oversized test for several unrelated requirements.

## Verification

- Run the focused test first, then the relevant module/package suite.
- Run broader project tests, lint, static analysis, and build checks when the change can affect adjacent behavior or the repository requires them.
- Inspect the final diff for unrelated edits, weakened assertions, deleted coverage, and accidental generated files.
- Tests must assert observable behavior. Prefer real lightweight collaborators, fakes, and meaningful contract assertions over tests that merely exercise mocks or mirror implementation details.
- Keep regression tests for the original failure even after the immediate fix is complete.

A test written after implementation can still be useful, but it does not demonstrate the RED step. Do not describe a test-after workflow as TDD.

## Reporting

For behavior-changing work, report:
- the behavior covered by the test;
- the focused RED result and why it failed, when TDD was applicable;
- the GREEN result;
- relevant broader test/build/lint results;
- any omitted verification and the reason.

Never invent a RED result or claim that a test was run when it was not. Apply `verification-before-completion` before making completion claims.

## Guardrails

- TDD is a way to discover and protect behavior, not a reason to add layers or expose private APIs for testing.
- Do not require a separate test for every trivial expression or getter.
- Do not delete working production code just to satisfy a ritual. If implementation preceded the test, be transparent, add a meaningful test, and do not claim the work followed test-first development.
- When the expected behavior is ambiguous, resolve the requirement before encoding an assumption in a test.
