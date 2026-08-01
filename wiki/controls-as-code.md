# Controls as Code

Represent each control as structured data + executable check — not a wiki paragraph.

## Minimum schema

```yaml
id: CTRL-AI-TRACE-001
title: Agent runs emit complete tool-call traces
baseline:
  required_span_kinds: [llm, tool, retrieval]
  redaction: required
detectors:
  - type: span_coverage
    policy: policies/agent_trace_coverage.rego
evidence:
  artifacts: [trace.json, redaction_report.json]
bindings:
  - framework: NIST-AI-RMF
    refs: [MEASURE-2.3, GOVERN-1.5]
  - framework: ISO-42001
    refs: [A.6.2.6, A.8.2]
  - framework: EU-AI-Act
    refs: ["Art.12"]
  - framework: SOC2
    refs: [CC7.2]
```

See `practice/controls/` and `mappings/`.

## Why graphs matter

A control graph (nodes: assets, controls, detectors, evidence, frameworks; edges: implements / validates / produces / binds) is how [[graph-engineering-method]] turns GRC into queryable architecture — the same move as codebase knowledge graphs via understand-anything.
