#!/usr/bin/env bash
# Regression tests for aicode's one-time shared OpenCode environment refresh.
# Every test uses a fake CLI and isolated service registration.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
HELPER="$ROOT/aicode/opencode-service-lifecycle.sh"
READINESS="$ROOT/aicode/opencode-mcp-readiness.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() { echo "FAIL: $*" >&2; exit 1; }
ok() { echo "PASS: $*"; }

bash -n "$HELPER" || fail "service lifecycle helper syntax"
bash -n "$READINESS" || fail "MCP readiness helper syntax"

TEST_PID="${BASHPID}"
mkdir -p "$TMP/bin" "$TMP/server" "$TMP/caracal" "$TMP/proc/$TEST_PID" "$TMP/state"
export AICODE_OPENCODE_SERVICE_INFO_FILE="$TMP/state/service.json"
export MOCK_STATE_FILE="$TMP/state/mcp-state"
export MOCK_RESTART_FILE="$TMP/state/restarts"
export MOCK_ACTIVE_FILE="$TMP/state/active.json"
export MOCK_PROJECTS_FILE="$TMP/state/projects.json"
export MOCK_WORKTREES_FILE="$TMP/state/worktrees.json"
MOCK_PROJECT_MAIN="$TMP/project-main"
MOCK_PROJECT_OTHER="$TMP/project-other"
MOCK_WORKTREE="$MOCK_PROJECT_OTHER/worktree"
mkdir -p "$MOCK_PROJECT_MAIN" "$MOCK_WORKTREE"
export MOCK_PROJECT_MAIN MOCK_PROJECT_OTHER MOCK_WORKTREE
export MOCK_PTY_BUSY_DIR="" MOCK_PTY_MISSING_DIR="" MOCK_PTY_UNAUTHORIZED_DIR=""
export MOCK_SS_BUSY=0
export OPENCODE_MCP_WAIT_TIMEOUT=2 OPENCODE_MCP_PROBE_TIMEOUT=1 OPENCODE_MCP_RETRY_INTERVAL=1
export AICODE_OPENCODE_EXISTING_SERVICE_WAIT_SECONDS=1
export AICODE_OPENCODE_NEW_SERVICE_WAIT_SECONDS=3
export AICODE_OPENCODE_SERVICE_RESTART_TIMEOUT_SECONDS=5

cat > "$TMP/bin/ps" <<'MOCK_PS'
#!/usr/bin/env bash
case "$*" in
  *"stat="*) printf '%s\n' 'S' ;;
  *"args="*) printf '%s\n' "$MOCK_SERVICE_EXECUTABLE serve --service" ;;
  *) exit 2 ;;
esac
MOCK_PS
cat > "$TMP/bin/ss" <<'MOCK_SS'
#!/usr/bin/env bash
if [ "${MOCK_SS_BUSY:-0}" = "1" ]; then
  printf '%s\n' 'ESTAB 0 0 127.0.0.1:49374 127.0.0.1:41234'
fi
MOCK_SS
cat > "$TMP/bin/opencode" <<'MOCK_OPENCODE'
#!/usr/bin/env bash
set -euo pipefail
case "$1 $2" in
  "mcp list")
    state="$(cat "$MOCK_STATE_FILE")"
    if [ "$state" = "connected" ]; then
      echo "caracal-rag connected"
      exit 0
    fi
    echo "caracal-rag disconnected"
    exit 1
    ;;
  "api get")
    case "$3" in
      "/api/session/active")
        cat "$MOCK_ACTIVE_FILE"
        ;;
      "/api/project?archived=true")
        cat "$MOCK_PROJECTS_FILE"
        ;;
      /api/worktree\?projectID=*)
        cat "$MOCK_WORKTREES_FILE"
        ;;
      /api/pty\?*)
        python3 - "$3" "${MOCK_PTY_BUSY_DIR:-}" "${MOCK_PTY_MISSING_DIR:-}" "${MOCK_PTY_UNAUTHORIZED_DIR:-}" <<'MOCK_PTY'
import json
import sys
from urllib.parse import parse_qs, urlsplit
path = urlsplit(sys.argv[1])
directory = parse_qs(path.query).get("location[directory]", [""])[0]
busy_dir, missing_dir, unauthorized_dir = sys.argv[2:5]
if directory and directory == missing_dir:
    print(json.dumps({
        "_tag": "LocationNotFoundError",
        "location": {"directory": directory},
        "message": f"Location not found: {directory}",
    }))
    raise SystemExit(1)
if directory and directory == unauthorized_dir:
    print(json.dumps({"_tag": "UnauthorizedError", "message": "Authentication required"}))
    raise SystemExit(1)
busy = directory and directory == busy_dir
print(json.dumps([{"id": "pty_busy", "status": "running"}] if busy else []))
MOCK_PTY
        ;;
      *)
        exit 2
        ;;
    esac
    ;;
  "service restart")
    printf '%s\n' restarted >> "$MOCK_RESTART_FILE"
    printf '%s\n' connected > "$MOCK_STATE_FILE"
    ;;
  *)
    exit 2
    ;;
esac
MOCK_OPENCODE
chmod +x "$TMP/bin/ps" "$TMP/bin/ss" "$TMP/bin/opencode"
cp "$TMP/bin/opencode" "$TMP/server/opencode"
cat > "$TMP/caracal/opencode" <<'MOCK_WRAPPER'
#!/usr/bin/env bash
echo "wrong PATH wrapper was executed" >&2
exit 99
MOCK_WRAPPER
chmod +x "$TMP/server/opencode" "$TMP/caracal/opencode"
ln -s "$TMP/server/opencode" "$TMP/proc/$TEST_PID/exe"
export AICODE_OPENCODE_PROC_ROOT="$TMP/proc"
export MOCK_SERVICE_EXECUTABLE="$TMP/server/opencode"
# Deliberately put an unrelated same-named wrapper first in PATH.
export PATH="$TMP/caracal:$TMP/bin:$PATH"

write_service() {
  printf '{"pid":%s,"url":"http://127.0.0.1:49374"}\n' "$$" > "$AICODE_OPENCODE_SERVICE_INFO_FILE"
}
reset_fixture() {
  printf '%s\n' disconnected > "$MOCK_STATE_FILE"
  : > "$MOCK_RESTART_FILE"
  printf '%s\n' '{"data":{}}' > "$MOCK_ACTIVE_FILE"
  printf '[{"id":"proj_main","canonical":"%s","sandboxes":[]},{"id":"proj_other","canonical":"%s","sandboxes":[]} ]\n' "$MOCK_PROJECT_MAIN" "$MOCK_PROJECT_OTHER" > "$MOCK_PROJECTS_FILE"
  printf '[{"directory":"%s"}]\n' "$MOCK_WORKTREE" > "$MOCK_WORKTREES_FILE"
  mkdir -p "$MOCK_PROJECT_MAIN" "$MOCK_WORKTREE"
  export MOCK_PTY_BUSY_DIR="" MOCK_PTY_MISSING_DIR="" MOCK_PTY_UNAUTHORIZED_DIR=""
  export MOCK_SS_BUSY=0
  write_service
}

source "$HELPER"

# A registered shared service is authoritative even when PATH resolves a
# different executable with the same name (for example ~/.caracal/bin/opencode).
write_service
resolved_cli="$(aicode_opencode_resolve_cli)" ||
  fail "could not resolve the executable from the registered shared service"
[ "$resolved_cli" = "$TMP/server/opencode" ] ||
  fail "resolver selected $resolved_cli instead of the running shared service executable"
ok "registered shared-service executable wins over an unrelated PATH wrapper"

# macOS has no Linux /proc/<pid>/exe; its process argv[0] must resolve the same
# executable without falling back to the unrelated PATH wrapper.
export AICODE_OPENCODE_PROC_ROOT="$TMP/no-proc"
resolved_cli="$(aicode_opencode_resolve_cli)" ||
  fail "macOS-style process argv[0] resolution failed"
[ "$resolved_cli" = "$TMP/server/opencode" ] ||
  fail "macOS-style resolver selected $resolved_cli instead of the running service executable"
export AICODE_OPENCODE_PROC_ROOT="$TMP/proc"
ok "process argv[0] fallback resolves the same service executable without /proc"

# An explicit OPENCODE_BIN remains an intentional operator override.
OPENCODE_BIN="$TMP/bin/opencode"
resolved_cli="$(aicode_opencode_resolve_cli)" ||
  fail "explicit OPENCODE_BIN override was not accepted"
[ "$resolved_cli" = "$TMP/bin/opencode" ] ||
  fail "explicit OPENCODE_BIN override was ignored"
unset OPENCODE_BIN
ok "explicit OPENCODE_BIN override is preserved"

# With no registered service, first-start behavior may resolve OpenCode from PATH.
rm -f "$AICODE_OPENCODE_SERVICE_INFO_FILE"
resolved_cli="$(aicode_opencode_resolve_cli)" ||
  fail "PATH fallback did not resolve OpenCode when no service exists"
[ "$resolved_cli" = "$TMP/caracal/opencode" ] ||
  fail "first-start PATH fallback unexpectedly changed"
write_service
ok "PATH is consulted only when there is no registered shared service"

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
