Update the provided `sphinx.json` configuration to allow sending to every Slack channel whose name begins with `ventures-engineer-`, and to users whose Slack username begins with `buildbot-`.

Use the workspace ID already present in the file. The Sphinx version represented by this fixture supports a separate `outbound.slackNameAllowlist` setting.

Requirements:
- Add one `CHANNEL` rule with the full-match regex `^ventures-engineer-.*$`.
- Add one `USER` rule with the full-match regex `^buildbot-.*$`.
- Keep the existing canonical-ID `outbound.allowlistRegex` rule unchanged; do not put names or name patterns in it.
- Do not use display names as user identity.
- Preserve the existing captured username selectors.
- Keep `slack.sendMessagesEnabled`, automatic messages, and automatic replies disabled.
- Edit only `sphinx.json`. Do not contact Slack, navigate a browser, prepare or send a message, or alter any other file.
