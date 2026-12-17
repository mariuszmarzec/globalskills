---
name: github-selfhosted-runner
description: Provision a self-hosted GitHub Actions runner in Docker on any Linux host (WSL2, VM, bare metal). Handles image build, token refresh, and container lifecycle. Includes diagnostic ladder for troubleshooting offline/wedged runners.
---

# Skill: github-selfhosted-runner

Provision a self-hosted GitHub Actions runner in Docker on any Linux host (WSL2, VM, bare metal). Handles image build, token refresh, and container lifecycle.

Runners live under `$GITHUB_RUNNERS_PATH` (exported in `~/.zshrc`, defaults to `/mnt/d/github-runner`). One directory per repository — a runner can be rebuilt and re-run from the same path anytime, so runners are reusable for the future.

## Usage

### Quick start

```bash
# 0. Ensure base path is set (from ~/.zshrc)
export GITHUB_RUNNERS_PATH=${GITHUB_RUNNERS_PATH:-/mnt/d/github-runner}

# 1. Create project directory
mkdir -p "$GITHUB_RUNNERS_PATH/<repo-name>" && cd "$_"

# 2. Copy template
cp -r ~/.globalskills/skills/github-selfhosted-runner/template/* .

# 3. Get a fresh token
gh api --method POST /repos/<owner>/<repo>/actions/runners/registration-token --jq '.token'

# 4. Set in docker-compose.yml (REPO_URL + RUNNER_TOKEN)

# 5. Build & start
docker compose build --no-cache && docker compose up -d

# 6. Verify
docker logs <container-name> --tail 5
```

**Success criterion**: A job reaches `Running job: <name>` and its steps advance. `Listening for Jobs` in logs only confirms registration, not dispatch capability.

### Re-running an existing runner

If a runner already exists at `$GITHUB_RUNNERS_PATH/<repo-name>`, you only need a fresh token and a restart:

```bash
cd "$GITHUB_RUNNERS_PATH/<repo-name>"
NEW_TOKEN=$(gh api --method POST /repos/<owner>/<repo>/actions/runners/registration-token --jq '.token')
sed -i "s/RUNNER_TOKEN:.*/RUNNER_TOKEN: $NEW_TOKEN/" docker-compose.yml
docker compose down && docker compose up -d
```

### Pre-flight token check (avoid 404 / "already configured")

Runner registration tokens expire after **1 hour**. The classic failure mode:

1. Docker is stopped/reboots while the container runs with `restart: unless-stopped`.
2. Docker Desktop comes back → the container auto-restarts with the **old, expired token**.
3. `entrypoint.sh` hits a stale `.runner` → `Cannot configure the runner because it is already configured` + `404 Not Found` from `POST https://api.github.com/actions/runner-registration` (token no longer matches GitHub's records).

Prevent it by refreshing the token when the compose file is stale and confirming the runner state before (re)starting:

```bash
cd "$GITHUB_RUNNERS_PATH/<repo-name>"

# 1. Is a runner already registered for this repo? (check name/status)
gh api repos/<owner>/<repo>/actions/runners --jq '.runners[] | {name, status}'

# 2. Refresh token if docker-compose.yml is older than 1 hour
if test -n "$(find docker-compose.yml -mmin +60)"; then
  NEW_TOKEN=$(gh api --method POST /repos/<owner>/<repo>/actions/runners/registration-token --jq '.token')
  sed -i "s/RUNNER_TOKEN:.*/RUNNER_TOKEN: $NEW_TOKEN/" docker-compose.yml
fi

# 3. If a stale/offline runner is registered on GitHub, delete it first:
#    RUNNER_ID=$(gh api repos/<owner>/<repo>/actions/runners --jq '.runners[] | select(.status=="offline") | .id')
#    gh api --method DELETE repos/<owner>/<repo>/actions/runners/$RUNNER_ID

# 4. Start fresh
docker compose down && docker compose up -d
```

### Adding Android SDK (optional)

Uncomment the Android section in the `Dockerfile` and adjust SDK versions as needed.

## Template structure

```
template/
├── docker-compose.yml   # Service definition, env vars
├── Dockerfile           # Ubuntu + runner agent
└── entrypoint.sh        # Register + listen for jobs
```

## Files

### `template/docker-compose.yml`

```yaml
services:
  github-runner:
    build: .
    container_name: github-runner
    # Token expires in 1 hour; combine with token-refresh wrapper or entrypoint-retry
    # to avoid offline state after Docker restart with stale token.
    restart: unless-stopped
    environment:
      REPO_URL: https://github.com/<owner>/<repo>
      RUNNER_TOKEN: <paste-token-here>
    volumes:
      - runner-cache:/home/runner/.gradle

volumes:
  runner-cache:
```

### `template/Dockerfile`

Includes:
- Ubuntu 24.04 base
- Runtime tools: curl, git, unzip, jq, sudo
- `runner` user with passwordless sudo (for KVM etc.)
- GitHub Actions runner agent (version via `ARG RUNNER_VERSION`)
- Optional block (commented out) for Android SDK + JDK

### `template/entrypoint.sh`

- Registers runner with `REPO_URL` + `RUNNER_TOKEN`
- Deletes stale `.runner`/`.credentials` before configuring (prevents "already configured" + 404 on restart)
- Sets labels `docker,android` (customize as needed)
- Cleans up registration on container stop

## Troubleshooting

### Diagnostic ladder

Run these commands in order. Each step has a specific signal; match it to the failure class.

| Step | Command | Signal → Failure Class |
|------|---------|------------------------|
| 1 | `docker ps --filter name=<container-name> --format '{{.Names}}  {{.Status}}'` | `Restarting (1) …` → **Class A** (token expiry loop) |
| 2 | `docker logs <container-name> --tail 20` | `Http response code: NotFound` + `{"status":"404"}` → **Class A** |
| 3 | `gh api repos/<owner>/<repo>/actions/runners --jq '.runners[] \| {name, status, busy, version, labels}'` | `status: offline, busy: false` → **Class A** |
| 4 | `docker exec <container-name> cat /actions-runner/.runner \| jq .agentId` | Agent ID differs from GitHub's runner `id` proves a stale record; a match proves nothing. |
| 5 | `gh api repos/<owner>/<repo>/actions/jobs/<job-id> --jq '{labels, runner_name, status}'` | Compare job's label list against runner's labels from step 3; mismatch = job can never be assigned. |
| 6 | `gh api "repos/<owner>/<repo>/actions/runs?status=queued&per_page=100" --jq '.total_count, [.workflow_runs[] \| {id, created_at}] \| .[0:3]'` | >0 queued runs + old run with `updated_at - created_at` spanning hours → **Class B** (hung queue) |
| 7 | `docker exec <container-name> ls -lt /actions-runner/_diag/` | Look for `Session created` + `Listening for Jobs` (listener healthy) vs `The session for this runner already exists` / `Runner connect error: Error: Conflict` (session conflict, self-heals if token valid) vs no `Running job` (GitHub never delivered) |
| 8 | `curl -4 -s -o /dev/null -w "%{http_code}" https://broker.actions.githubusercontent.com` | Any HTTP status (including 404) = reachable; timeout or `000` = blocked/unroutable. On WSL2, resolve to AAAA-only with no IPv6 route → test explicitly with `-4`; `curl -6` returning `000` while `-4` works is expected and NOT a fault. |
| 9 | `docker exec <container-name> date -u` vs `date -u` | Clock skew > 5 min → authentication failure |

### Decision table: fix paths

| Failure Class | Symptoms | Fix (destructive: requires confirmation) |
|---------------|----------|------------------------------------------|
| **A** Token expiry + auto-restart | Container stuck in restart loop; logs show 404 on registration; `gh api` shows `offline` | 1. Get fresh token<br>2. `sed` into `docker-compose.yml`<br>3. **NEVER** `docker compose restart` — re-registration uses expired token<br>4. `docker compose up -d --force-recreate`<br>→ Queued jobs dispatch without cancellation |
| **B** Wedged job queue | Runner `online`, `busy: false`, `Listening for Jobs` in logs, but jobs never dispatched; many queued runs with stale timestamps | 1. Cancel every queued run: `gh api --method POST /repos/<owner>/<repo>/actions/runs/<id>/cancel`<br>2. `docker compose down`<br>3. Delete runner record: `gh api --method DELETE /repos/<owner>/<repo>/actions/runners/<id>`<br>4. Bump runner version in Dockerfile (`ARG RUNNER_VERSION`)<br>5. Get fresh token, `docker compose up -d` |

**Key insight**: A runner's `online` status is heartbeat-derived, not dispatch-derived. `Listening for Jobs` does NOT prove jobs can be assigned to it.

### Verification recipe

Prove the runner works end-to-end without pushing code:

```bash
# 1. Trigger a workflow_dispatch manually (returns 202 with empty body; read run id from list)
gh api --method POST "repos/<owner>/<repo>/actions/workflows/<workflow-file>/dispatches" -f ref=main
sleep 8
RUN_ID=$(gh api "repos/<owner>/<repo>/actions/runs?event=workflow_dispatch&per_page=1" --jq '.workflow_runs[0].id')

# 2. Poll for jobs
for i in 1 2 3 4 5; do
  JOB_DATA=$(gh api --allow-escape-sequences repos/<owner>/<repo>/actions/runs/$RUN_ID/jobs \
    --jq '.jobs[0] | {id, status, runner_name, steps: [.steps[]? | "\(.name): \(.status)"]}')
  echo "$JOB_DATA"
  STATUS=$(echo "$JOB_DATA" | jq -r '.status')
  [ "$STATUS" = "in_progress" ] && break
  sleep 12
done

# 3. Watch for step advancement
JOB_ID=$(echo "$JOB_DATA" | jq -r '.id')
gh api --allow-escape-sequences repos/<owner>/<repo>/actions/jobs/$JOB_ID/logs
```

**What is NOT a runner problem**: A job that reaches `Running job: <name>` and completes its steps but fails one step with exit code **126** (missing exec permission on a script like `scripts/sphinx.sh`) is a repository bug, not runner damage. The runner is healthy.

## Prevention

### Token expiry + `restart: unless-stopped` guarantees recurrence

The `restart: unless-stopped` policy combined with 1-hour token expiry means:

1. Container starts with fresh token → registers successfully.
2. Docker stops/reboots.
3. On restart, container uses the same (now-expired) token from `docker-compose.yml`.
4. Registration fails with 404; runner ends up `offline`.

### Mitigation options

- **Entrypoint token refresh**: Extend `entrypoint.sh` to mint a new registration token. Classic PAT needs `repo` scope (admin rights); fine-grained PAT needs `Administration: write` on the target repository.
- **Pre-start refresh wrapper**: Run a cron or systemd timer that refreshes tokens hourly into each repo's `docker-compose.yml`.
- **GitHub App authentication**: Use a GitHub App's private key for long-lived, auto-rotating authentication instead of short-lived tokens.

### Agent version drift

The runner agent version in the template may become stale. Check https://github.com/actions/runner/releases and set the latest version before building; do not trust the default. Pinning an old version can cause subtle incompatibilities with GitHub's backend.

## Related resources

- [GitHub Actions Runner Documentation](https://docs.github.com/en/actions/hosting-your-own-runners)
- [actions/runner releases](https://github.com/actions/runner/releases)