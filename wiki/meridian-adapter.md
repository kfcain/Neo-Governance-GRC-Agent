# Meridian-style governance adapter

A **governance adapter** sits on the boundary: it **governs** agents (allow/deny, policy hooks); this lab **assures** them (evidence packs, CCM, Trust Center).

## Boundary

```text
Agent runtime ──► govern hooks (sanction / allow)
                      │
                      ▼
              Evidence lake ingest
                      │
                      ▼
         Control / KSI evaluation → Trust Center
```

Lab entrypoints:

- `practice/meridian_adapter` — offline govern-tracer demos
- `practice/agent_tracer` — span packs as evidence
- `practice/evidence_lake` — durable hashed storage

See [[agent-tracing-as-evidence]] · [[evidence-lake]] · [[eval-gates-as-controls]].
