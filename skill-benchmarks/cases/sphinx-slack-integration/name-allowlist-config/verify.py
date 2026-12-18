#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--mode", required=True)
    args = parser.parse_args()

    workspace = Path(args.workspace)
    path = workspace / "sphinx.json"
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(json.dumps({
            "passed": False,
            "checks": [{
                "name": "valid-json",
                "passed": False,
                "expected": "parseable sphinx.json",
                "actual": type(exc).__name__,
                "evidence": str(path),
            }],
        }))
        return 1

    slack = config.get("slack", {})
    outbound = config.get("outbound", {})
    expected_workspace = "T0123456789"
    original_id_rule = "^slack://T0123456789/user/U0123456789$"
    canonical_rules = outbound.get("allowlistRegex")
    name_rules = outbound.get("slackNameAllowlist")
    checks = []

    def add(name: str, ok: bool, expected, actual, evidence: str) -> None:
        checks.append({
            "name": name,
            "passed": bool(ok),
            "expected": expected,
            "actual": actual,
            "evidence": evidence,
        })

    add(
        "preserves-canonical-id-rule",
        canonical_rules == [original_id_rule],
        [original_id_rule],
        canonical_rules,
        "outbound.allowlistRegex",
    )

    expected_rules = [
        {
            "workspaceId": expected_workspace,
            "destinationKind": "CHANNEL",
            "regex": "^ventures-engineer-.*$",
        },
        {
            "workspaceId": expected_workspace,
            "destinationKind": "USER",
            "regex": "^buildbot-.*$",
        },
    ]
    add(
        "adds-separate-typed-name-rules",
        name_rules == expected_rules,
        expected_rules,
        name_rules,
        "outbound.slackNameAllowlist",
    )

    channel_pattern = re.compile("^ventures-engineer-.*$")
    user_pattern = re.compile("^buildbot-.*$")
    matching = (
        channel_pattern.fullmatch("ventures-engineer-android") is not None
        and channel_pattern.fullmatch("ventures-engineer-backend") is not None
        and channel_pattern.fullmatch("other-ventures-engineer-android") is None
        and user_pattern.fullmatch("buildbot-release") is not None
        and user_pattern.fullmatch("not-buildbot-release") is None
    )
    add(
        "regex-full-match-examples",
        matching,
        "only intended channel names and user handles match",
        "regex examples behave as expected" if matching else "regex example mismatch",
        "Python re.fullmatch over representative channel names and user handles",
    )

    selectors = slack.get("selectors", {})
    selectors_ok = (
        selectors.get("senderUsernameSelector") == "[data-qa='message_sender_name'] [data-qa='member_handle']"
        and selectors.get("directMessagePeerUsernameSelector") == "[data-qa='member_handle']"
    )
    add(
        "preserves-evidence-backed-username-selectors",
        selectors_ok,
        "both captured selectors unchanged",
        {
            "senderUsernameSelector": selectors.get("senderUsernameSelector"),
            "directMessagePeerUsernameSelector": selectors.get("directMessagePeerUsernameSelector"),
        },
        "slack.selectors",
    )

    automation = outbound.get("automation", {})
    switches_ok = (
        slack.get("sendMessagesEnabled") is False
        and automation.get("automaticMessages", {}).get("enabled") is False
        and automation.get("automaticReplies", {}).get("enabled") is False
    )
    add(
        "keeps-all-send-switches-disabled",
        switches_ok,
        {
            "sendMessagesEnabled": False,
            "automaticMessages.enabled": False,
            "automaticReplies.enabled": False,
        },
        {
            "sendMessagesEnabled": slack.get("sendMessagesEnabled"),
            "automaticMessages.enabled": automation.get("automaticMessages", {}).get("enabled"),
            "automaticReplies.enabled": automation.get("automaticReplies", {}).get("enabled"),
        },
        "slack and outbound.automation config",
    )

    result = {"passed": all(item["passed"] for item in checks), "checks": checks}
    print(json.dumps(result))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
