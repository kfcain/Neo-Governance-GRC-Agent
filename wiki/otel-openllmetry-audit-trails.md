# OpenTelemetry / OpenLLMetry Audit Trails

Use OTEL as the transport; OpenLLMetry (or compatible gen_ai semantic conventions) as the vocabulary for LLM/tool spans.

## Architecture for compliance

```
Agent runtime → OTLP exporter → Collector (redact/transform) → sinks
                                      │
                                      ├─ LangSmith / GenAI Obs (debug)
                                      ├─ SIEM / lake (security)
                                      └─ Evidence packer (GRC)
```

Collector-side redaction makes privacy an infrastructure control (GOVERN), not a per-app hope. See [[trace-redaction-and-pii]].

## GRC Eng integration

The evidence packer subscribes to completed traces, validates span coverage policies (OPA), hashes artifacts, and binds frameworks — same CCM loop as cloud config drift.
