# Evidence as Telemetry

Evidence is not a screenshot folder. It is structured, hashed, timestamped signal produced by living systems.

## Evidence pack v1 (this lab)

```json
{
  "pack_id": "...",
  "control_ids": ["CTRL-AI-TRACE-001"],
  "collected_at": "ISO-8601",
  "artifacts": [{"name": "trace.json", "sha256": "..."}],
  "verdict": "pass|fail|inconclusive",
  "bindings": [{"framework": "EU-AI-Act", "refs": ["Art.12"]}],
  "custody": {"hash_chain": "...", "generator": "agent_tracer"}
}
```

## Custody rules (from Sourceline lessons)

- Immutable or hash-chained
- Signed or at least content-addressed
- Retention matches obligation (HIPAA 6y vs short vault TTLs that break custody)
- Generator identity recorded

## Mapping to Plaid language

"Evidence into telemetry" = packs stream into warehouses/dashboards; drift becomes a KPI, not an annual scramble.
