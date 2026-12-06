#!/usr/bin/env bash
# Regression tests for the non-blocking OpenCode startup compatibility shim.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
HELPER="$ROOT/aicode/opencode-service-lifecycle.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() { echo "FAIL: $*" >&2; exit 1; }
ok() { echo "PASS: $*"; }

bash -n "$HELPER" || fail "service lifecycle helper syntax"
source "$HELPER"

# Legacy aicode copies may still call the old readiness function. It must
# return immediately without invoking OpenCode, querying APIs, scanning PTYs,
# or restarting the registered shared service.
MOCK_OPENCODE="$TMP/opencode"
MOCK_CALLS="$TMP/calls"
cat > "$MOCK_OPENCODE" <<'MOCK'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$MOCK_CALLS"
exit 99
MOCK
chmod +x "$MOCK_OPENCODE"
export MOCK_CALLS
export OPENCODE_BIN="$MOCK_OPENCODE"
export AICODE_OPENCODE_SERVICE_INFO_FILE="$TMP/service.json"
printf '{"pid":999999,"url":"http://127.0.0.1:49374"}\n' > "$AICODE_OPENCODE_SERVICE_INFO_FILE"

output="$(aicode_opencode_caracal_service_ready "$ROOT/aicode" "$MOCK_OPENCODE" 2>&1)" ||
  fail "optional Caracal readiness shim returned non-zero"
printf '%s\n' "$output" | grep -Fq "Caracal connectivity is optional; skipping shared OpenCode refresh." ||
  fail "compatibility shim did not explain that Caracal is skipped"
[ ! -s "$MOCK_CALLS" ] || fail "compatibility shim invoked OpenCode"
ok "legacy startup readiness calls are immediate no-ops and never invoke OpenCode"

# The executable resolver remains independent of Caracal readiness.
resolved="$(aicode_opencode_resolve_cli)"
[ "$resolved" = "$MOCK_OPENCODE" ] || fail "explicit OPENCODE_BIN override was not preserved"
ok "OpenCode executable resolution still honors OPENCODE_BIN"
