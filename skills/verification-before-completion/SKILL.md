---
name: verification-before-completion
description: Use before claiming a task is complete, a bug is fixed, tests or a build pass, or a change is delivered.
license: MIT
---

# Verification Before Completion

## Core rule

**Evidence must precede the claim.** A code edit, a successful-looking log, a previous run, or another agent's confidence is not proof that the requested outcome is correct.

Use this skill before any material completion claim and before commit, push, pull-request creation, merge, or task completion when those actions are part of the request.

## Verification gate

For every material claim:

1. **Name the claim.** Be precise: a focused test passes, a module suite passes, a build succeeds, a requirement is satisfied, or a remote branch contains a commit. These are different claims.
2. **Choose evidence that can prove it.** Identify the exact test, build, static check, acceptance criterion, diff inspection, or remote-state query required.
3. **Run it now.** Execute the relevant command in the current task state. Do not reuse stale output from before the latest fix or from another workspace.
4. **Read the result.** Inspect the command, complete relevant output, exit code, and failure count. Do not infer success from partial output or a command that merely started.
5. **Compare evidence with the claim.** Confirm that the check exercises the requirement. A passing formatter does not prove compilation; a passing unit test does not prove an unrelated acceptance criterion.
6. **Report the actual scope.** State exactly what passed, what failed, what was not run, and why. Use `[VERIFY]` for material checks that remain unverified.

## Practical rules

- After a code change, run the focused checks first. Run the relevant module or project suite when the change can affect adjacent behavior or the repository's policy requires it.
- After every fix, rerun the checks affected by that fix. A test result from before the fix is stale.
- Inspect the final diff and working tree. Check that the implementation is scoped to the task and that tests were not weakened, deleted, or bypassed.
- When a suite contains an unrelated or pre-existing failure, report it by test/check name. Do not hide it, silently fix unrelated behavior, or describe the entire suite as passing. Distinguish "requested change verified" from "whole repository suite green".
- When a check cannot run because a dependency, credential, service, platform, or tool is unavailable, state the blocker and the closest alternative evidence. An alternative check does not prove the unavailable check.
- Do not use `|| true`, output filtering, reduced test selection, or changed assertions to turn a failure into a pass.
- A clean working tree is not proof of correctness. A successful command is not proof unless its assertions cover the requested behavior.
- A delegated agent's summary is a lead, not evidence. Inspect its diff and independently verify material claims in the assigned workspace.

## Delivery evidence

When delivery includes Git operations:
- verify the intended branch and commit before publishing;
- after a push, verify the remote branch points to the expected commit SHA;
- after creating or updating a PR, read back its title, base/head, and cumulative description;
- do not claim a merge or deployment unless the remote state confirms it.

Do not require remote checks for tasks that do not include remote delivery.

## Final status

Use a status that matches the evidence:
- **Complete** — requested behavior and all required verification are demonstrated;
- **Complete with limitations** — requested scope is verified, but a non-required or unrelated check remains failing/unavailable and is clearly disclosed;
- **Blocked / [VERIFY]** — a required behavior or check remains unverified;
- **Incomplete** — implementation or required work remains.

Never use "done", "fixed", "passing", or equivalent language to imply a broader result than the evidence supports.
