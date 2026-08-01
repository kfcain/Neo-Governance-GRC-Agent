# Sandbox agent job

Disposable OCI job for untrusted tool runs. Same image for Docker/CI today; optional Apple `container` on Mac later.

## Contract

| Mount / env | Purpose |
|---|---|
| `/workspace` (rw) | Task prompt, progress handoff, outputs |
| `/policy` (ro) | `tool_graph.json`, `agent_tools.rego`, features |
| `AGENT_ID`, `AGENT_VERSION`, `GIT_COMMIT`, `TASK_ID` | Pin metadata — no cloud keys in the image |
| Network | Prefer `none` or egress allowlist proxy |

## Run (local)

```bash
# from lab root
docker build -t ai-grc-agent-sandbox:lab sandbox/agent-job

docker run --rm \
  --network none \
  --read-only \
  --tmpfs /tmp:rw,size=64m \
  -v "$PWD/sandbox/agent-job/fixtures/workspace:/workspace:rw" \
  -v "$PWD/scenarios/five-stages-northstar/stage5-agent-gate:/policy:ro" \
  -e AGENT_ID=care-ops-assistant \
  -e AGENT_VERSION=1.4.2 \
  -e GIT_COMMIT="$(git rev-parse HEAD 2>/dev/null || echo nogit)" \
  -e TASK_ID=sandbox-001 \
  ai-grc-agent-sandbox:lab
```

Without Docker, run the harness offline:

```bash
python3 sandbox/agent-job/run_job.py \
  --workspace sandbox/agent-job/fixtures/workspace \
  --policy scenarios/five-stages-northstar/stage5-agent-gate \
  --agent-id care-ops-assistant \
  --agent-version 1.4.2
```

## What it proves

- Prompt injection can trash `/workspace`, not the host
- Tool allowlist / deny list enforced before “invoke”
- Evidence stub written with `agent_version` + `git_commit`
