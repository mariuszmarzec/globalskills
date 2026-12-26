---
name: sphinx-slack-integration
description: Use when connecting agents to Sphinx Slack MCP, diagnosing missing Sphinx tools, reading Slack conversations, configuring safe outbound authorization, or preparing operator-confirmed message and emoji-reaction operations.
---

# Sphinx Slack Integration

## Purpose and source of truth

Use this skill for Slack work performed through the local Sphinx application and its MCP provider. Sphinx is a Playwright-based, local-first Slack triage assistant; it is not a direct Slack API client.

Use the current Sphinx repository documentation as the authority for implementation details:

- [Sphinx README](https://github.com/mariuszmarzec/sphinx/blob/main/README.md)
- [Slack MCP workflows](https://github.com/mariuszmarzec/sphinx/blob/main/docs/slack-mcp-workflows.md)
- [Emoji reaction acceptance mapping](https://github.com/mariuszmarzec/sphinx/blob/main/docs/slack-emoji-reactions-acceptance.md)
- [Live Slack E2E runbook](https://github.com/mariuszmarzec/sphinx/blob/main/docs/live-slack-e2e-runbook.md)

The README and workflow document describe the current product contract. An active issue or explicit operator instruction controls the exact task scope, target IDs and permitted operations. Do not substitute workspace or conversation IDs from another configuration. If the task, issue and running configuration disagree, report the exact mismatch; do not silently rewrite the config or ask the operator to choose between targets that the active issue already fixes.

## Prerequisites and MCP connection

Sphinx configuration is stored at:

- Linux/WSL: `~/.config/sphinx/sphinx.json`
- Windows: `%LOCALAPPDATA%\\Sphinx\\sphinx.json`

Enable the local MCP host with `mcp.enabled=true` and include `"slack"` in `mcp.providers`. The default endpoint is `http://127.0.0.1:38700/mcp`. The host is loopback-only and does **not** use a Bearer token. Do not ask the operator to create, retrieve or configure `SPHINX_MCP_AUTH_TOKEN`.

Do not assume the MCP service is ready merely because the configuration file exists. Verify that the actual Sphinx Desktop/runtime process is running, the local endpoint completes MCP `initialize` and `tools/list`, and the Slack provider reports a ready state. Configuration edits require the relevant runtime restart before claiming that the running process has loaded them.

## Tool discovery and an empty tool list

The current Slack provider exposes seven baseline tools and up to two conditional proposal tools.

Baseline tools:

- `sphinx_recent_messages` — bounded recent-message reads from the configured workspace.
- `sphinx_unread_conversations` — passive inspection of explicit UNREAD states in the already-visible sidebar.
- `sphinx_conversation_history` — bounded history for an exact conversation ID and kind.
- `sphinx_message_by_permalink` — exact lookup in the bounded snapshot using a workspace-specific Slack archive permalink.
- `sphinx_resolve_destination` — workspace-scoped resolution that returns candidates and never auto-selects an ambiguous name.
- `sphinx_threads_view` — reads the already-open global Threads view without navigating.
- `sphinx_navigate_threads_view` — explicit navigation to the global Threads view, subject to the read-state/navigation safety gate.

Conditional proposal tools:

- `sphinx_prepare_manual_send` — registered only when its proposal/confirmation service is available.
- `sphinx_modify_emoji_reaction` — registered only when the reaction proposal service and complete reaction capability are available.

If the MCP `tools/list` response is empty, do not conclude that reaction selectors are the problem: missing reaction selectors can suppress the conditional reaction tool, but they do not explain why all seven baseline tools are absent. Check, in order, the configured provider list, `mcp.enabled`, the live MCP host/endpoint handshake, and the actual Slack provider state/logs. The provider isolates startup failures; a missing or failed provider can leave the host present while its tools are omitted.

If the seven baseline tools exist but `sphinx_modify_emoji_reaction` is absent, inspect the conditional gates: reaction proposal service availability, complete evidence-backed selector profile, exact message-to-conversation binding, positive READ attribute/value and required outbound authorization. Do not invent tool names, assume the tool is always registered, or report a source-code feature as unavailable merely because the current runtime configuration disables its capability.

## Read and navigation safety

- Treat IDs as canonical identity. Names are for candidate discovery only; ambiguous results must remain ambiguous.
- `refresh=true` can scan/navigate Slack and may affect read state. Use `refresh=false` when a cached result is sufficient, while reporting that it may be stale.
- Never infer READ/UNREAD from typography, boldness, color, generic badges or the absence of an unread marker. Missing, stale, conflicting or unrecognized evidence is UNKNOWN.
- Navigation is subject to the configured leave-unseen preference and positive READ gates. The preference is best-effort, not a guarantee.
- `sphinx_threads_view` reads only the already-open Threads view; `sphinx_navigate_threads_view` is a separate navigation action.

Conversation kinds are `CHANNEL`, `DM` and `GROUP_DM`. A group DM is not an individual user. Do not resolve a group conversation to one participant or use a USER name rule to authorize a group DM.

## Outbound authorization

Sphinx uses fail-closed authorization:

- `outbound.allowlistRegex` matches the full canonical destination, for example `slack://<workspace-id>/channel/<channel-id>` or `slack://<workspace-id>/user/<user-id>`.
- `outbound.slackNameAllowlist` is a separate typed, workspace-scoped selector for provider-resolved channel names or Slack usernames. It does not replace canonical IDs in proposals, audit records or provider calls.
- Name matching uses RE2/J full-match semantics. `CHANNEL` rules match a normalized channel name; `USER` rules match a provider-resolved username/handle, never a display name.
- Group DMs cannot be authorized as individual users. Use the exact canonical conversation-ID authorization where supported.
- An empty or missing allowlist denies outbound operations. Malformed rules invalidate the complete policy snapshot; do not apply only the valid subset.
- A config flag or allowlist is a technical gate, not operator permission.

Automatic messages, automatic replies, manual sends, thread replies and emoji reactions are separate capabilities. Keep automatic features and manual sending disabled unless the operator has explicitly configured and authorized the exact workflow. Do not enable a broad allowlist or use a send as a test of authorization.

## Emoji reactions: prepare, review, confirm

`sphinx_modify_emoji_reaction` is a **prepare-only** MCP operation. It accepts an exact workspace identity, nested message/conversation identity (including conversation kind), emoji, ADD/REMOVE action and unique request ID. It creates a durable proposal. The MCP call does not navigate Slack, open the picker, click a reaction or mutate the workspace.

The operator reviews the exact workspace, conversation, message, emoji and action in Sphinx Desktop. Only the single-use Desktop Confirm path invokes the provider operation. The final provider action revalidates exact target identity, positive READ state, selector ownership, outbound authorization and durable audit. A proposal, allowlist, broad historical authorization or Desktop panel visibility is not itself permission to write.

Each live ADD and each live REMOVE requires separate, current operator approval for that exact workspace, conversation, message and emoji. ADD approval never authorizes REMOVE. If the provider outcome is ambiguous or the durable proposal is `CONFIRMING`, do not retry it; inspect the exact UI target and audit state first. No blind toggling is permitted.

The conditional reaction capability requires all of the following:

- A complete evidence-backed `slack.selectors.reactions` profile: unique message container, reaction region (including when there are no chips), reaction button and emoji attribute, operator-owned state selector/value strategy, Add reaction control, picker root, picker emoji item and emoji attribute.
- Exact message-to-conversation binding through `messageConversationIdAttribute`.
- Positive READ evidence through `conversationReadStateAttribute` and its exact `conversationReadValue`. `conversationUnreadValue` is optional; without it, every non-READ or missing value remains UNKNOWN and is blocked.
- A complete picker ownership mode. `EXPLICIT_TARGET_ATTRIBUTES` requires both picker message and conversation owner attributes. `CAUSAL_SINGLETON` is an opt-in alternative only when live evidence proves there was no visible picker before the target message's Add reaction click, exactly one picker appeared afterwards, and the same DOM node remains immediately before the emoji click.
- A non-empty, narrowly scoped outbound authorization rule and durable audit support.

Capture selector values from the actual Slack DOM. Do not use mock selectors, infer values from screenshots, or use the thread-pane capture as a reaction-picker capture. The default/example config intentionally leaves live READ and reaction selectors unset, so the reaction tool may be absent until the complete profile is captured and loaded by the running Desktop process.

For an ADD, the UI opens the picker and selects the emoji (two clicks). For a REMOVE, the UI clicks the operator-owned reaction chip once. An already-satisfied state is a no-op with zero clicks. A uniquely observed reaction region is required even when empty; an absent or ambiguous region is UNKNOWN, not proof that the operator has no reaction.

## Live Sphinx Lab acceptance and browser profiles

For Sphinx Lab acceptance, use the exact workspace, conversation, target message and operation stated by the active Sphinx issue/runbook. The current fixture documented in the Sphinx live E2E runbook uses workspace `T0CJ373PAR1` and the already-existing Group DM `C0D14PH3BG8`; do not create another group. These are test-fixture identifiers, not blanket permission to mutate Slack. The active issue remains the authority if the fixture changes.

For the 2026-12-26 continuation, the existing authenticated Sphinx runtime profile is `~/.local/share/sphinx/playwright-slack-profile`. Before attaching to or launching against it, prove that the previous worker is stopped and no other process uses the profile. If ownership cannot be proven, stop; do not create a second profile to work around the blocker. Preserve the profile and never export, inspect or modify its cookies, tokens, local storage or browser storage. The crawler and passive inventory tools use their own purpose-specific profiles; those paths are not substitutes for the runtime profile.

A read-only capture can prove UI structure, not live mutation. In particular, the existing `:100:` chip on `C0CK3QVB8AC / 1794935682.674949` is pre-existing evidence from the Dec 24 capture; it does not prove that Sphinx performed ADD. Do not use that already-reacted message/emoji pair as proof of a new ADD. Use one clearly disposable synthetic message and record the exact before/after state plus matching provider/audit evidence.

During TEST-ONLY tasks, do not edit source, tests, runtime configuration, docs, branches or commits. If selectors, READ state, profile ownership or tool registration cannot be proven, report the exact first blocker and stop that test path. Do not turn a test task into an implementation/configuration task.

## Manual send workflow

The manual-send workflow is also proposal-based:

1. Resolve the exact destination with `sphinx_resolve_destination`.
2. Prepare an exact message proposal with `sphinx_prepare_manual_send`.
3. Review the exact destination and body in the Sphinx Desktop panel.
4. Obtain current authorization for that exact send and confirm once in Desktop.
5. Verify the resulting message and matching durable audit record.

An ambiguous provider result is never retried. Thread replies use a separate gated path and must not be treated as ordinary channel/DM sends.

## Related documentation

Use the Sphinx links in [Source of truth](#source-of-truth) rather than machine-specific checkout paths. The detailed configuration, current registration conditions, reaction acceptance criteria and live test steps are maintained in the linked Sphinx repository.

## Updating the local skill copy

After merging an update to the Globalskills `master` branch, synchronize the installed resources:

```bash
globalskills update
```

This updates managed skill copies for OpenCode, GitHub Copilot, Claude Code and Manul. Do not claim that a pushed Globalskills change is available in local agent runtimes until the update has completed.
