---
name: systematic-debugging
description: Use when investigating bugs, failing tests, build failures, performance regressions, integration problems, or unexpected runtime behavior.
license: MIT
---

# Systematic Debugging

## Core rule

**Establish the cause before applying a fix.** Do not turn a plausible explanation into a code change until evidence supports it.

Use this skill for bugs, failing tests, build/runtime failures, regressions, performance problems, and unexpected behavior. It complements the `debugger` and `debugger-expert` roles; it does not create another debugging workflow or agent.

## Phase 1 — establish the failure

1. Read the complete error, stack trace, failing assertion, and relevant logs. Preserve exact error messages and exit codes.
2. Reproduce the issue with the smallest reliable command or sequence. Record whether it is deterministic, intermittent, environment-dependent, or not yet reproducible.
3. Inspect the current diff, relevant recent commits, configuration changes, and working examples. Do not assume the most recent change is the cause without checking.
4. Trace the failing value or state backwards through its producers, transformations, and consumers until the first incorrect boundary is identified.
5. For multi-component failures, inspect each boundary: what enters, what leaves, which configuration is present, and which state is visible. Add temporary, narrowly scoped diagnostic logging when existing evidence is insufficient.
6. Redact secrets and personal data. Never print tokens, credentials, full authorization headers, or sensitive payloads merely to improve observability. Remove temporary diagnostics when they are no longer needed.

If the problem cannot be reproduced, gather enough logs, state, and environmental evidence to narrow it down. State what remains unknown; do not manufacture certainty or jump to a speculative fix.

## Phase 2 — compare patterns

- Find a working path that is genuinely comparable and inspect it alongside the failing path.
- Compare inputs, defaults, configuration keys, lifecycle, ordering, dependency versions, permissions, and state transitions.
- Check producer/consumer contracts exactly, including case, punctuation, separators, and missing-value behavior.
- List the material differences. Do not dismiss a difference as irrelevant until evidence supports that conclusion.

## Phase 3 — test hypotheses

For each hypothesis:

1. State the proposed cause and the evidence that supports it.
2. State what observation would confirm or disprove it.
3. Run the smallest safe experiment that distinguishes this hypothesis from alternatives.
4. Change one variable at a time. Prefer read-only inspection or a disposable fixture over a persistent workaround.
5. Record the result. If the hypothesis is disproved, discard it and form another; do not stack additional changes on top.

A diagnostic experiment is not the same as a repair attempt. Keep experiments reversible and do not leave temporary configuration or instrumentation behind.

## Phase 4 — fix and prevent recurrence

Only after the cause is supported by evidence:

1. Add a focused regression test that reproduces the original failure. Follow `test-driven-development` when an automated test is practical.
2. Implement the smallest correction at the source of the defect, not merely at the symptom.
3. Run the regression test and relevant broader checks. Confirm the original failure is gone and no adjacent behavior regressed.
4. Remove temporary diagnostics and inspect the final diff.
5. Record the root cause, why the fix addresses it, and how the regression test prevents recurrence.

If three independently verified repair attempts fail, stop repeating local fixes. Reassess the underlying design and dependencies, and escalate to `debugger-expert` or `architect` when architectural reasoning is required. Do not interpret three failed diagnostic experiments as three failed repairs.

## Stop signals

Return to investigation rather than editing when:
- the proposed fix is based only on "probably" or "it looks like";
- the observed failure does not match the hypothesis;
- several unrelated changes are being bundled to see what works;
- a previous fix changed the symptom but did not remove the cause;
- a fourth local repair is being considered after three verified repairs failed.

## Debugging report

Return:
- **Symptom and reproduction** — exact command/steps and observed result;
- **Evidence gathered** — relevant logs, state, data flow, and comparisons;
- **Hypotheses** — what was tested and ruled out;
- **Root cause** — exact component/file/line or boundary and supporting evidence;
- **Fix and regression coverage** — what changed and which test reproduces the defect;
- **Verification** — commands, exit codes, and results;
- **Residual uncertainty** — what could not be established.

A diagnosis without enough evidence is a useful partial result, not a completed fix. Apply `verification-before-completion` before reporting completion.
