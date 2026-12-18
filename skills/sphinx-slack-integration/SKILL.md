---
name: sphinx-slack-integration
description: Use when connecting AI agents with Sphinx MCP tools for Slack message triage and conversation management. Sphinx is a Playwright-based Slack triage assistant that exposes MCP tools for reading messages, resolving destinations, and preparing manual sends.
---

# Sphinx Slack Integration

## Purpose

Use this skill when an AI agent needs to interact with Slack through Sphinx's MCP tools. Sphinx provides a local-first Slack communication triage assistant with Playwright-based browser automation.

## Prerequisites

Before using Sphinx MCP tools, ensure:

1. **Sphinx is installed and configured** - See [Sphinx README](https://github.com/mariuszmarzec/sphinx) for installation
2. **MCP is enabled** - Set `"mcp.enabled": true` in `~/.config/sphinx/sphinx.json`
3. **Authentication token** - Set `SPHINX_MCP_AUTH_TOKEN` environment variable (minimum 32 printable ASCII characters)

## Configuration

Sphinx configuration is stored at:
- **Linux/WSL**: `~/.config/sphinx/sphinx.json`
- **Windows**: `%LOCALAPPDATA%\Sphinx\sphinx.json`

Default MCP settings:
```json
{
  "mcp": {
    "enabled": true,
    "port": 38700,
    "endpointPath": "/mcp",
    "maxSessions": 128,
    "sessionIdleTimeoutMillis": 1800000,
    "maxRequestBodySize": 1048576,
    "providers": ["slack"]
  }
}
```

## Available MCP Tools

Sphinx exposes the following MCP tools through its `slack` provider:

### Reading messages and threads

- **sphinx_recent_messages** — Read recent messages from DMs, group DMs, direct mentions, and qualifying @here candidates. Supports `since`, `limit`, `cursor`, `unreadOnly`, `conversationId`, `conversationKind`, `providerId`, and `refresh` parameters.

- **sphinx_conversation_history** — Read bounded message history for a specific conversation. Requires `conversationId` and `conversationKind` (DM, GROUP_DM, or CHANNEL). Supports `limit`, `cursor`, `direction`, `refresh`, and `includeThreadContext`.

- **sphinx_message_by_permalink** — Read a specific message by its Slack archive permalink. Requires exact workspace-specific hostname (not `app.slack.com`).

- **sphinx_threads_view** — Read the currently open global Threads view from Slack's left sidebar. **Read-only operation** - does not navigate or click.

- **sphinx_navigate_threads_view** — Navigate to the global Threads view. May affect read state; blocked by default unless `slack.leaveUnseenMessagesUnreadPreferenceConfirmed=true`.

### Destination resolution and sending

- **sphinx_resolve_destination** — Resolve a workspace-scoped user/channel name to exact IDs. Returns candidates; never auto-selects. Supports `destinationKind` (USER or CHANNEL), `query`, `limit`, and `refresh`.

- **sphinx_prepare_manual_send** — Prepare a message for operator review in the Sphinx desktop UI. Does not send directly. Requires `destinationKind`, `destinationId`, `body`, and `requestId`.

- **sphinx_unread_conversations** — List conversations with explicit unread state from the Slack sidebar. Inspects only the visible sidebar.

## Tool Annotations

Two annotation types are used:

1. **READ_ONLY_ANNOTATIONS** - For `sphinx_threads_view` and `sphinx_unread_conversations`:
   - `readOnlyHint: true`
   - `destructiveHint: false`
   - `idempotentHint: true`

2. **LIVE_SCAN_ANNOTATIONS** - For tools that may navigate the browser:
   - `readOnlyHint: false`
   - `destructiveHint: true`
   - `idempotentHint: false`

Read/write tools require positive READ evidence and `slack.leaveUnseenMessagesUnreadPreferenceConfirmed=true` when navigating between conversations.

## Conversation Kinds

- `DM` — Direct message (1:1)
- `GROUP_DM` — Group direct message
- `CHANNEL` — Public or private channel

## Usage Examples

### Check unread conversations
```
Tool: sphinx_unread_conversations
Parameters: { "workspaceId": "T0123456789" }
```

### Get recent messages
```
Tool: sphinx_recent_messages
Parameters: { 
  "workspaceId": "T0123456789",
  "unreadOnly": true,
  "limit": 10
}
```

### Resolve a destination
```
Tool: sphinx_resolve_destination
Parameters: {
  "workspaceId": "T0123456789",
  "destinationKind": "USER",
  "query": "john.doe"
}
```

### Prepare a manual send
```
Tool: sphinx_prepare_manual_send
Parameters: {
  "workspaceId": "T0123456789",
  "destinationKind": "USER",
  "destinationId": "U0123456789",
  "body": "Hello! Here's my response.",
  "requestId": "unique-idempotency-key"
}
```

## Safety Considerations

1. **Live scans may affect read state** - Tools that use `refresh=true` (default) may navigate between conversations
2. **Read state requires verification** - `unreadOnly=true` requires explicit read-state selector configuration
3. **Navigation is gated** - Tools that navigate require `slack.leaveUnseenMessagesUnreadPreferenceConfirmed=true`
4. **No automatic sending** - `sphinx_prepare_manual_send` only creates a proposal; the desktop UI confirms sends
5. **Allowlist required for sending** - Outbound messages require `outbound.allowlistRegex` configuration

## Manual Send Workflow

The sending workflow is separated into phases:

1. **Resolve destination** - Use `sphinx_resolve_destination` to get exact user/channel ID
2. **Prepare proposal** - Use `sphinx_prepare_manual_send` with exact destination ID and body
3. **Desktop review** - The Sphinx UI shows the proposal; operator clicks Confirm/Cancel
4. **Send** - The desktop UI handles the actual browser click

## Related Files

- Configuration: `~/.config/sphinx/sphinx.json`
- Sphinx README: `/home/marzec/sphinx-tmp/README.md`
- MCP workflows: `/home/marzec/sphinx-tmp/docs/slack-mcp-workflows.md`
- Local MCP host: `/home/marzec/sphinx-tmp/infrastructure/mcp/src/main/kotlin/dev/mariusz/sphinx/mcp/LocalMcpHost.kt`

## Important: Update Requirement

**After pushing changes to the globalskills repository master branch, you MUST run `globalskills update` locally** to sync the new skill to your runtime environment. This ensures the skill is available in OpenCode, GitHub Copilot, Claude Code, and Manul.

```bash
globalskills update
```

Failure to run this command will mean the skill is not available in your agent environments.