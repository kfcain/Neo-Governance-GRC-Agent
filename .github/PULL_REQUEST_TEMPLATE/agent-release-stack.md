## Agent release stack

Use stacked PRs for multi-layer agent changes (bottom → top):

1. **tool_graph / MCP allowlist** — security
2. **policy (Rego) + tests** — security
3. **evals / thresholds** — GRC / owner
4. **agent.yaml pin + promote wiring** — dual approve

See `wiki/agent-sdlc-best-practices.md`.

### This layer

- [ ] Layer type: `tool_graph` | `policy` | `evals` | `agent_pin` | `other`
- [ ] Depends on stack PR #: 
- [ ] AgentRelease name / version: 
- [ ] No floating `latest` in prod callers
- [ ] Behavior/skill updated if this fixes a repeatable failure class

### Security / GRC

- [ ] Allowlist does not add credential / prod-shell MCP
- [ ] Write tools require ticket / change id
- [ ] Eval thresholds not silently loosened
- [ ] Attestation will include this layer’s files + `git_commit`

### Rollback

- [ ] Previous pin version identified: 
