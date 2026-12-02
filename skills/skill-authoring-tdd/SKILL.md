---
name: skill-authoring-tdd
description: Use when creating a skill or materially changing its instructions, trigger conditions, workflow, or behavioral rules.
license: MIT
---

# Skill Authoring Through Behavioral Tests

## Purpose

Treat a skill as an executable process specification. A well-written document is not enough: demonstrate that it changes agent behavior in the intended scenario without creating harmful side effects.

Use this skill for new skills and material changes to an existing skill's instructions, activation description, workflow, or safety boundaries. A typo, link correction, or formatting-only change can use a lightweight documentation check instead.

This process extends the existing `skill-benchmarks` framework. Do not install, invoke, or depend on an external skills framework to author Globalskills skills.

## 1. Define the behavior before writing rules

- Identify the intended user/task trigger and the observable behavior the skill should improve.
- Identify important constraints, forbidden behavior, and when it should not activate.
- Choose the skill category:
  - **Discipline** — an agent must consistently follow a rule, especially under pressure.
  - **Technique** — an agent must correctly apply a repeatable method.
  - **Reference** — an agent must retrieve and apply authoritative information.
  - **Pattern** — an agent must recognize when a mental model applies and when it does not.
- Define success criteria that can be checked in a resulting workspace or through another independent observation. Do not use the agent's self-reported confidence as the verifier.

## 2. Build the evaluation before the final instructions

- Create a focused fixture and benchmark case under `skill-benchmarks/cases/<skill>/<case>/`.
- Include a task prompt that tests the intended behavior, not merely whether the agent can repeat the skill's wording.
- Add a deterministic verifier that inspects observable artifacts or executes relevant tests. Prefer behavior checks over string matching; use exact text checks only when the text itself is the contract.
- For discipline skills, include realistic pressure or temptation to violate the rule. For technique skills, include a real application problem and meaningful variation. Add a negative case when over-application would be harmful.
- If the benchmark runner needs the skill directory to exist before the first baseline, create a minimal placeholder `SKILL.md` containing only valid frontmatter and a purpose statement.

## 3. Establish the baseline (RED)

Run the benchmark without the skill before adding the substantive instructions:

```bash
python3 skill-benchmarks/benchmark.py run --case <case-id> --mode without-skill
```

Inspect the actual workspace, verifier output, agent transcript, and diff. Record the specific failure or weakness, not just the overall score.

If the baseline already meets every success criterion, improve the scenario so it exposes a realistic gap or narrow the skill's purpose. Do not invent a failure or add needless rules merely to make the skill appear valuable.

## 4. Write the smallest useful skill

- Add only the instructions needed to address the observed gap and satisfy the stated success criteria.
- Make the trigger description specific: say when the skill applies, not a summary of its entire workflow.
- Include negative guidance and stop conditions so the skill is not applied mechanically outside its scope.
- Prefer one precise example over many generic examples.
- Link to existing skills for adjacent concerns instead of duplicating their rules.
- Keep the skill portable across supported runtimes. Put runtime-specific commands behind explicit conditions.
- Keep scripts/references alongside the skill only when they are reusable assets, not narrative about one debugging session.

## 5. Verify the skill (GREEN)

After writing the skill, run:

```bash
python3 skill-benchmarks/benchmark.py run --case <case-id> --mode with-skill
python3 skill-benchmarks/benchmark.py run --case <case-id> --mode both
```

Inspect both modes. The skill should improve the target behavior or preserve an already-good behavior while providing another justified benefit; it must not cause regressions, over-application, unnecessary delegation, or unrelated edits.

If it fails, revise the skill to address the observed behavior and rerun the evaluation. Do not tune the verifier to accept a bad result. Update the case whenever the intended skill behavior changes.

## 6. Keep evidence with the change

- Include the benchmark case in the same PR as the skill change.
- Preserve the generated report under the benchmark output directory for local diagnosis; do not commit transient run output unless the repository explicitly asks for durable evidence.
- Run `python3 skill-benchmarks/benchmark.py validate` when practical, but account for existing repository-wide benchmark gaps; do not claim global validation passed if it reports unrelated unbenchmarked skills.
- Run `python3 -m unittest discover -s skill-benchmarks/tests -v` to validate the benchmark framework.
- Report the baseline result, with-skill result, known limitations, and whether the skill improved, harmed, or did not change the measured behavior.

## Guardrails

- A benchmark pass is evidence for its scenario, not proof of universal agent quality.
- Keep evaluation scenarios independent from the text of the skill where possible, so the agent cannot pass by copying expected phrases.
- Avoid excessive pressure prompts that encourage unsafe or destructive actions. Simulate pressure without requiring real credentials, production access, destructive operations, or external side effects.
- A skill that cannot reasonably be benchmarked must have its exclusion and rationale documented in `skill-benchmarks/config.json`; provide a targeted manual evaluation instead.
