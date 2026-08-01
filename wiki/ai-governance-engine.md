# AI Governance Engine — flows, agents, secure deploy

Campaign-shaped operating picture for this lab (same grammar as a marketing engine: plan → human gate → loops/graphs → verticals → results → brain).

Interactive board: scene **9** · `governance-engine` · `/boards.html#governance-engine`

---

## The flow (what you should see)

```text
1 Trigger → 2 Options → 3 Context → 4 Synthesis → 5 Sign-off → 6 Execute
                 ↑ frozen context                    │
         gCONTROL + market intel                     │
                                              loops + graphs
                                                     ↓
                         evidence · bindings · TPRM · funnel · IR · releases · CCM
                                                     ↓
                                              RESULTS → gCONTROL
```

| Step | Marketing twin | Our twin | Lab artifacts |
|---|---|---|---|
| 1 Trigger | Raw campaign idea | Finding, new agent, vendor, drift, ticket | CCM / GuardDuty-style finding / TPRM intake |
| 2 Options | Ideation (kill most) | Remediate / accept / kill paths | control graph query |
| 3 Context | gBRAIN + market | **gCONTROL** + frameworks/threats/vendors | `mappings/control-graph.json`, AIBOM, policies |
| 4 Synthesis | Frontier + cheap models | Plan + bindings; route judgment vs grunt | model routing note on board 9 |
| 5 Sign-off | Human approve | Security + GRC + owner | Stage 5 human approve · dual reviewers |
| 6 Execute | Loops + graphs | Single-task loops · multi-stage graphs | `run_scenario.py`, tracer, HF packs |
| Verticals | LP / SEO / ads… | Assurance deliverables | packs, OSCAL stubs, funnel, releases |
| Results | What worked | Pass/fail/kill → brain | evidence S3 + wiki log |

**Who does it:** AI owns volume (redact, hash, draft, score, fan-out). Humans own taste, exceptions, client/regulatory calls, and high-impact tool actions.

**Loop:** draft → policy/eval check → fix until pass.  
**Graph:** fixed stage map (identity → PaC → CCM → agent promote) — agents travel the map; they do not invent the map.

---

## Agentic capabilities (what the engine can actually do)

| Capability | Mode | Skill bundle |
|---|---|---|
| Ingest public agent traces | loop | `practice/hf_traces` |
| Redact + span-cover + tool-risk score | loop | behaviors + tracer |
| Route packs to audit / auto-pass | graph node | `practice/funnel` |
| Vendor / AIBOM packet | loop | `practice/tprm` |
| IaC / PaC change gate | graph | Checkov + OPA Stage 3 |
| Runtime deny + Meridian hooks | loop | gateway Lambda |
| Agent promote with allowlisted MCP | graph gate | Stage 5 `agent.yaml` |
| Multi-cloud investigation pack | loop→bus | board 7 pattern |
| Evidence custody | always | hashed packs |

---

## Deploy agents effectively *and* securely

Effective ≠ many agents. Effective = **few typed releases × many governed sessions**.

### Control plane (non-negotiable)

```text
Registry (AgentRelease + AIBOM + owner)
    → Identity (agent principal, least privilege)
        → MCP / tool gateway (allowlist, rate limit, audit)
            → Sandbox runtime (OCI job; optional Apple container on Mac)
                → Traces (agent/llm/tool/retrieval) → scores → funnel
                    → Promote gate (OPA + eval + human) → prod
```

### Hard rules

1. **No raw tool mesh** — agents talk to a gateway, never directly to prod MCP/shell.
2. **Identity before intelligence** — every session has `AGENT_ID` + environment; shared user tokens are a defect.
3. **Sandbox untrusted work** — tool/code execution in disposable OCI (read-only root, no docker socket, egress allowlist). Apple `container` is an optional Mac VM isolation path for the *same* image — not the app platform.
4. **Autonomy is staged** — default `draft_then_act`; write/mutate tools need ticket + policy.
5. **Promote is a product** — eval artifact + OPA tool graph + dual human approve before staging/prod.
6. **Traces are evidence** — redact at collector; require span kinds; hash packs; funnel failed packs to deterministic audit.
7. **Kill switch** — revoke agent ID + gateway route + ZTNA segment together.

### Two sandbox recipes (runnable twins)

**A · Ticket / care-ops agent (governed path)**  
Config: `scenarios/five-stages-northstar/stage5-agent-gate/agent/agent.yaml`  
Prove: allowlist + OPA deny credential MCP + eval + human approve.

```bash
cd scenarios/five-stages-northstar && python3 run_scenario.py
python -m practice.hf_traces
python practice/funnel/build_funnel.py
```

**B · Untrusted tool job (isolation)**  
OCI job with `/workspace` RW, `/policy` RO, network none or egress proxy, no host secrets. Emit pack → funnel. Same image on Docker/CI today; Apple `container` on Mac later.

---

## Mermaid (shareable)

```mermaid
flowchart LR
  T[1 Trigger] --> O[2 Options]
  O --> C[3 Context]
  B[(gCONTROL)] --> C
  M[(Market / findings)] --> C
  C --> S[4 Synthesis]
  S --> H{5 Sign-off}
  H -->|approve| X[6 Execute]
  H -->|kill/pause| K[Stop]
  X --> L[LOOP draft-check-fix]
  X --> G[GRAPH stages]
  L --> V[Verticals]
  G --> V
  V --> R[Results]
  R --> B
```

---

## Related

- Board 1 spine · Board 5 CI/CD · Board 8 control planes  
- [[agent-sdlc-best-practices]] — pin-and-promote, git handoff, stacked release PRs, sandbox job  
- [[five-stages-northstar]] · [[hf-agent-trace-governance]] · [[upstream-capability-map]]  
- [[shadow-ai-and-mcp-risk]] · [[eval-gates-as-controls]] · [[agent-tracing-as-evidence]]
