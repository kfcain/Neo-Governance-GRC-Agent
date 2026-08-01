# Role Overlap Map

Both jobs sit on the same spine: **govern AI and automation with measurable controls**.

```
                    ┌─────────────────────────┐
                    │   AI / Agent Systems    │
                    │  LLM · RAG · MCP · tools│
                    └───────────┬─────────────┘
                                │
              ┌─────────────────┼─────────────────┐
              │                 │                 │
              ▼                 ▼                 ▼
        Identity/ZT          Data/DLP         Observability
        tool allowlists      redaction        traces + logs
              │                 │                 │
              └────────┬────────┴────────┬────────┘
                       │                 │
                       ▼                 ▼
              Continuous Controls   Risk / Trust Signal
              (CCM / KSIs / PaC)    (dashboards / demos)
                       │                 │
           ┌───────────┴───────┐   ┌─────┴──────────┐
           │ Plaid GRC Eng     │   │ Zscaler AI Sec │
           │ build the system  │   │ sell+teach it  │
           └───────────────────┘   └────────────────┘
```

## Shared mastery areas

1. [[controls-as-code]] and policy-as-code
2. [[agent-tracing-as-evidence]]
3. [[ai-governance-spine]] (NIST / ISO 42001 / EU AI Act crosswalk)
4. [[assess-once-comply-many]] storytelling
5. MCP / tool boundary security ([[shadow-ai-and-mcp-risk]])

## Divergence

| | Plaid | Zscaler |
|---|---|---|
| Primary customer | Internal assurance + auditors | Fortune 500 buyers |
| Artifact | Pipelines, evidence packs, KPIs | Demos, POVs, enablement |
| Depth | Own architecture of GRC Eng | Own narrative + technical authority |
| AI use | Agents that *do* compliance work | Secure customers' AI estates |

Learning path: build like Plaid, explain like Zscaler. That is the [[learning-loop]].
