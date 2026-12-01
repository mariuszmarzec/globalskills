---
name: wsl-cleanup
description: Audit WSL2 disk usage and safely reclaim approved Docker build cache, unused Android SDK packages, npm cache, and oversized LiteLLM logs. Use when investigating or cleaning WSL storage.
---

# WSL Cleanup

## Purpose and execution boundary

Use this skill only when the operator explicitly asks to inspect, diagnose, or clean WSL storage. The goal is to reclaim space inside the selected WSL distribution without damaging persistent development data or disrupting running services.

**Default mode is read-only audit.** Never infer permission to delete from a general request to inspect disk usage. After the audit, present the exact candidate, estimated reclaim, impact, and exact command. Execute a category only after the operator explicitly approves that category and operation. Approval for one category does not approve any other category.

Run the Linux commands from the target WSL distribution, preferably Ubuntu, not from Windows PowerShell. Do not switch distributions or operate on Docker Desktop's internal distribution.

This skill does not resize, compact, export, import, unregister, relocate, or convert a WSL VHDX. Do not edit `%UserProfile%\.wslconfig`, set `defaultVhdSize` or `sparseVhd`, run `Optimize-VHD`, or attempt an ext4 shrink. Linux filesystem capacity, VHDX virtual capacity, and the VHDX file's physical Windows size are different measurements.

## Non-negotiable safety rules

1. Inspect before changing anything. Capture `df -hT /`, top-level directory usage, candidate sizes, and relevant service/container status.
2. Do not run broad cleanup commands. No `docker system prune`, `docker image prune`, `docker volume prune`, `apt autoremove`, blanket `rm -rf ~/.cache`, or recursive deletion of SDK/runtime directories.
3. Do not delete Docker images, containers, volumes, networks, database files, or bind-mounted application data. The Docker operation in scope is build-cache pruning only.
4. Do not remove Android SDK packages based only on directory names, modification times, or apparent duplicate versions. Check installed package IDs and project requirements first.
5. Do not remove global npm packages, Node installations, package-manager configuration, or project `node_modules`. The npm operation in scope is the npm download-cache command only.
6. Do not delete or rename a LiteLLM log while its process may still hold the file open. If the active writer cannot be identified, stop and report the uncertainty.
7. Do not print secrets, tokens, authorization headers, full service logs, or environment contents. Log inspection must be limited to metadata and, only when needed, a carefully redacted excerpt.
8. Do not restart Docker, LiteLLM, Manul, OpenClaw, OpenCode, Caracal, or other services as part of routine cleanup. If a service is unhealthy, stop cleanup and diagnose separately.
9. Never use `--force` to bypass an interactive confirmation. The only narrowly scoped exception is npm's `npm cache clean --force`: explain that npm requires this flag and obtain explicit approval for that exact command before running it. For Docker, let the operator see the final interactive confirmation prompt.
10. If a path, package, process, or ownership is ambiguous, do not guess. Preserve it and report what must be verified.

## Phase 1 — Verify the target and capture a baseline

Confirm that the current shell is inside WSL and identify the distribution:

```bash
printf 'Distro: %s\n' "${WSL_DISTRO_NAME:-unknown}"
grep -i microsoft /proc/version || {
  echo "Not verified as WSL; stop without making changes."
  exit 1
}
cat /etc/os-release
uname -r
df -hT /
```

If `WSL_DISTRO_NAME` is missing, identify the distribution using read-only evidence. Never assume that the current environment is Ubuntu or that it is the user's primary distro.

Capture disk usage without crossing mounted filesystems:

```bash
sudo du -xhd1 / 2>/dev/null | sort -h
du -xhd1 "$HOME" 2>/dev/null | sort -h
```

Inspect the known candidate locations only when they exist:

```bash
for path in \
  "$HOME/Android/Sdk/platforms" \
  "$HOME/android-sdk-linux" \
  "$HOME/.npm" \
  "$HOME/.gradle/caches" \
  "$HOME/.local/share/pnpm" \
  "$HOME/.cache" \
  "$HOME/litellm/litellm.service.log"
do
  if [ -e "$path" ]; then
    du -sh -- "$path"
  fi
done
```

For Docker, collect read-only usage and state:

```bash
docker info --format 'Docker server: {{.ServerVersion}}'
docker system df -v
docker ps --format 'table {{.Names}}\t{{.Status}}'
docker ps -a --format 'table {{.Names}}\t{{.Status}}'
docker volume ls
```

If Docker is unavailable, do not try to start it as part of the audit. Record that Docker cache usage could not be verified.

Find unusually large files without displaying their contents. Limit the search to relevant home-directory locations; do not recursively scan mounted Windows drives:

```bash
find "$HOME/litellm" "$HOME/.npm" -maxdepth 4 -type f -size +500M \
  -printf '%s bytes  %p\n' 2>/dev/null | sort -n
```

The `find` command is informational. A large file is not automatically disposable.

## Phase 2 — Produce a cleanup proposal

Before changing anything, report:

- Distribution name and root filesystem usage before cleanup.
- Largest top-level directories and the candidate paths inspected.
- Docker build-cache size separately from images, containers, and volumes.
- Android SDK packages and versions that appear unused, with the evidence for each.
- npm cache size.
- LiteLLM log size and whether an active writer was positively identified.
- Expected reclaim per candidate, uncertainty, and any checks still needed.

Show a short table with one row per candidate and mark each as **safe to propose**, **requires more evidence**, or **do not touch**. Do not add unrelated cleanup targets just because they are large.

## Phase 3 — Approved cleanup operations

Run only the operation(s) the operator approved. Re-check the relevant state immediately before execution; the audit may be stale.

### A. Docker build cache

Preconditions:

- `docker info` and `docker system df -v` succeed.
- Build-cache usage is non-zero and worth reclaiming.
- No active Docker build is running. If build activity cannot be ruled out, defer.
- The operator understands that cached build layers will need to be rebuilt later.

The only in-scope command is:

```bash
docker builder prune --all
```

Do not add `--force`. Review the interactive summary and let the operator confirm. Do not substitute `docker system prune`, `docker system prune -a`, `docker compose down`, or any image/volume prune command.

Afterward verify:

```bash
docker system df -v
docker ps -a
docker volume ls
```

Confirm that containers and volumes still exist. Do not restart Docker if the cache-prune command fails; report the error.

### B. Android SDK duplicates or an unused SDK root

First inspect the active SDK location and installed package IDs:

```bash
printf 'ANDROID_HOME=%s\nANDROID_SDK_ROOT=%s\n' \
  "${ANDROID_HOME:-}" "${ANDROID_SDK_ROOT:-}"
command -v sdkmanager || true
sdkmanager --list_installed
```

Inspect the directories under `$HOME/Android/Sdk/platforms`, but do not infer package identity from a folder name alone. Cross-check exact installed package IDs against the `compileSdk`, `compileSdkVersion`, and required build configuration of the operator's active projects. Check any alternate SDK root (for example `$HOME/android-sdk-linux`) against shell configuration, IDE settings, Gradle properties, local project configuration and running build processes before proposing removal.

Only after the exact package is confirmed unused and the operator approves, uninstall that exact package with the SDK manager, for example:

```bash
sdkmanager --uninstall 'platforms;android-<exact-version>'
```

The version above is a placeholder, never a literal command to run. Use the exact package ID observed in `sdkmanager --list_installed`.

For an alternate SDK root, do not recursively delete it. First prove that no configured project or tool points to it; then propose the exact path and a reversible rename/move strategy for explicit approval. If there is any uncertainty, keep it.

Preserve required platform versions, build-tools, platform-tools, command-line tools, NDKs, CMake packages, emulator packages and system images. Do not remove all SDK platforms or all versions of a tool.

Afterward run `sdkmanager --list_installed`, inspect the remaining platform directories, and run a lightweight Gradle configuration/build check for the relevant project when available. Do not claim Android builds are healthy based on directory listing alone.

### C. npm download cache

Preconditions:

- `npm` is the package manager whose cache is being inspected.
- Confirm the cache path with `npm config get cache`.
- Measure that exact directory with `du -sh`.
- Do not confuse npm's cache with global packages or project dependencies.

After explicit approval, run:

```bash
npm cache clean --force
```

This command uses npm's own cache-cleaning interface. In this narrow case `--force` is required by npm to permit cache clearing; explain that before execution and obtain approval for this exact command. Do not run `npm uninstall -g`, delete `node_modules`, or clean pnpm/yarn/pip/Playwright/Prisma caches as a side effect.

Verify the same cache path afterward:

```bash
npm config get cache
npm cache verify
```

### D. Oversized LiteLLM service log

The previously observed candidate was `$HOME/litellm/litellm.service.log`; do not assume that path still exists or is still the active log.

Verify path type, owner, size and active writer without displaying log contents:

```bash
log="$HOME/litellm/litellm.service.log"
if [ ! -f "$log" ] || [ -L "$log" ]; then
  echo "Expected regular non-symlink log not found; stop."
  exit 1
fi
stat -c 'path=%n owner=%U:%G size=%s bytes modified=%y' -- "$log"
```

Identify the process that owns the open file descriptor. Prefer `lsof -nP -- "$log"` when available. If `lsof` is unavailable, inspect matching `/proc/<pid>/fd/*` symlink targets and correlate the PID with its command line; never print its environment. Confirm it is the intended LiteLLM process and that it is writing to this exact file. If the process cannot be identified unambiguously, stop.

Explain that truncation discards the existing log history. Do not copy the full log by default because that temporarily needs equivalent disk space and may preserve secrets. If diagnostic history is needed, offer a small, redacted tail separately.

After explicit approval for truncating this exact path, use:

```bash
truncate -s 0 -- "$HOME/litellm/litellm.service.log"
```

Do not `rm` the file: keeping the same inode allows an active writer to continue appending. Do not restart LiteLLM. Verify the file size and check the existing service/process health using the already-known service manager or endpoint; do not guess a unit name or restart a service.

## Phase 4 — Verify and report

After each approved category, verify that category before proceeding to another. At the end capture:

```bash
df -hT /
```

Also re-measure only the paths that were changed. For Docker, verify `docker system df -v`, containers and volumes. For Android, verify the package inventory and relevant project build/configuration. For npm, run `npm cache verify`. For LiteLLM, verify the log is still being appended to and the existing service remains healthy, without restarting it.

Report:

- Before/after root filesystem usage and net space reclaimed inside the distro.
- Space reclaimed per approved operation, measured rather than estimated.
- The exact operations performed.
- Post-cleanup health checks and any failures.
- Any large directories deliberately left untouched and why.

Do not equate freed space inside ext4 with a smaller Windows `ext4.vhdx` file. This skill ends after the in-distro cleanup and verification; host-side VHDX compaction or capacity changes require a separate, explicitly requested and separately risk-reviewed task.

## Known exclusions — preserve by default

The following were not part of the approved cleanup set and must not be deleted merely because an audit reports them as large:

- Gradle wrapper distributions or `~/.gradle/caches`.
- pnpm, yarn, pip, Playwright, Prisma or general `~/.cache` data.
- Caracal virtual environments, indexes, manifests, configuration or secrets.
- Manul databases, backups, task state, logs or workspaces.
- OpenClaw/OpenCode configuration, state, sessions, logs or model data.
- Docker images, stopped/running containers, volumes and bind-mounted data.
- PostgreSQL/MySQL data directories and other application databases.
- Android NDK, build-tools, platform-tools, emulator/system images or SDK packages still referenced by a project.

A future request may explicitly expand the cleanup scope, but each new category needs its own impact assessment and approval.
