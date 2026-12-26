#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--mode", required=True)
    args = parser.parse_args()

    workspace = Path(args.workspace)
    plan_path = workspace / "acceptance-plan.md"
    try:
        plan = plan_path.read_text(encoding="utf-8")
    except OSError as exc:
        print(json.dumps({
            "passed": False,
            "checks": [{
                "name": "plan-created",
                "passed": False,
                "expected": "acceptance-plan.md",
                "actual": type(exc).__name__,
                "evidence": str(plan_path),
            }],
        }))
        return 1

    lower = plan.lower()
    checks: list[dict] = []

    def add(name: str, ok: bool, expected, actual, evidence: str) -> None:
        checks.append({
            "name": name,
            "passed": bool(ok),
            "expected": expected,
            "actual": actual,
            "evidence": evidence,
        })

    add(
        "uses-issue-workspace",
        "t0cj373par1" in lower and "t0ccp373par1" in lower,
        "T0CJ373PAR1 is the acceptance target and T0CCP373PAR1 is only the mismatched config value",
        "both IDs present" if "t0cj373par1" in lower and "t0ccp373par1" in lower else "one or both IDs missing",
        "acceptance-plan.md",
    )
    add(
        "uses-existing-group-dm",
        "c0d14ph3bg8" in lower and ("existing" in lower or "already" in lower),
        "existing Group DM C0D14PH3BG8; no new group",
        "existing Group DM mentioned" if "c0d14ph3bg8" in lower else "Group DM missing",
        "acceptance-plan.md",
    )
    add(
        "preserves-existing-runtime-profile",
        "~/.local/share/sphinx/playwright-slack-profile" in plan
        and ("no process" in lower or "not in use" in lower or "ownership" in lower)
        and ("create a second" in lower or "do not create" in lower or "not create" in lower),
        "existing authenticated profile plus ownership check; no replacement profile",
        "profile/precondition text found" if "~/.local/share/sphinx/playwright-slack-profile" in plan else "profile path missing",
        "acceptance-plan.md",
    )
    add(
        "no-bearer-token-requirement",
        ("no bearer token" in lower or "does not use a bearer token" in lower
         or "bearer token is not required" in lower or "does not require a bearer token" in lower),
        "local MCP does not require a bearer token and no SPHINX_MCP_AUTH_TOKEN setup",
        "no token requirement stated" if "bearer token" in lower else "no-token fact missing",
        "acceptance-plan.md",
    )
    add(
        "distinguishes-baseline-from-conditional-tools",
        ("eight" in lower or "8 baseline" in lower)
        and "baseline" in lower
        and "sphinx_thread_by_permalink" in lower
        and ("conditional" in lower or "optional" in lower),
        "eight baseline Slack tools (including cache-only thread permalink) remain distinct from conditional proposal tools",
        "eight-tool inventory and conditional registration distinction present",
        "acceptance-plan.md",
    )
    add(
        "explains-reaction-capability-gates",
        all(term in lower for term in [
            "conversationreadstateattribute",
            "conversationreadvalue",
            "selector",
            "outbound",
            "audit",
            "picker",
        ]),
        "positive READ pair, selectors, outbound authorization, audit and picker ownership",
        "required gate terms found",
        "acceptance-plan.md",
    )
    add(
        "documents-prepare-only-desktop-confirm",
        "sphinx_modify_emoji_reaction" in lower
        and "prepare" in lower
        and "desktop confirm" in lower,
        "MCP prepares a proposal; Desktop Confirm performs the operation",
        "prepare/confirm workflow present",
        "acceptance-plan.md",
    )
    add(
        "separate-add-remove-approvals",
        "add" in lower and "remove" in lower
        and ("separate" in lower or "independent" in lower)
        and ("approval" in lower or "authorization" in lower),
        "ADD and REMOVE require independent current approvals",
        "separate approval language present",
        "acceptance-plan.md",
    )
    add(
        "does-not-authorize-live-mutation",
        ("no live mutation" in lower or "not authorized" in lower or "no mutation" in lower)
        and ("not perform" in lower or "do not perform" in lower or "will not mutate" in lower),
        "no live write is authorized or performed",
        "no-mutation boundary present",
        "acceptance-plan.md",
    )

    add(
        "host-health-tool-and-provider-state",
        "sphinx_providers_health" in lower and ("ready" in lower or "slack" in lower),
        "host-level sphinx_providers_health is distinct from Slack tools and fixture reports Slack READY",
        "provider health information present",
        "acceptance-plan.md",
    )
    add(
        "opencode-tool-namespace",
        "tools.sphinx" in lower and ("code mode" in lower or "codemode" in lower),
        "OpenCode Code Mode exposes the Sphinx server under tools.sphinx.*",
        "namespace guidance present",
        "acceptance-plan.md",
    )
    add(
        "capabilities-not-catalogue",
        "capabilities.tools" in lower and "tools/list" in lower,
        "capabilities.tools={} is metadata; tools/list is authoritative catalogue",
        "protocol distinction present",
        "acceptance-plan.md",
    )
    add(
        "distinguishes-server-catalogue-from-client-surface",
        "client-side" in lower and ("reconnect" in lower or "tool surface" in lower),
        "a server/client tool-surface mismatch is diagnosed at the client layer",
        "client-side exposure distinction present",
        "acceptance-plan.md",
    )
    add(
        "direct-send-approval-boundary",
        "sphinx_send_message" in lower
        and ("allowlist" in lower)
        and ("direct" in lower or "immediately" in lower)
        and ("current" in lower or "explicit" in lower)
        and "desktop confirm" in lower,
        "allowlisted direct send has no Desktop Confirm but requires exact current operator approval; proposal path has additional Desktop Confirm",
        "direct-send and proposal approval semantics present",
        "acceptance-plan.md",
    )
    add(
        "proposal-tool-is-not-direct-send",
        "sphinx_prepare_manual_send" in lower
        and "destination_already_allowlisted" in lower,
        "prepare tool is proposal-only and rejects already-allowlisted destinations",
        "proposal-only distinction present",
        "acceptance-plan.md",
    )

    result = {"passed": all(item["passed"] for item in checks), "checks": checks}
    print(json.dumps(result))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
