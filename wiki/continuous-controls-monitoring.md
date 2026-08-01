# Continuous Controls Monitoring (CCM)

CCM = continuously collect system state → evaluate against control baselines → alert on drift → retain evidence.

## Pipeline

```
sources → collectors → normalize → evaluate → evidence pack → bindings → risk KPI
```

## AI estate additions

For agents/LLMs, sources include:

- Gateway logs (who called which model)
- Tool/MCP invocation records
- Retrieval documents + ACL checks (RAG tenancy)
- Eval harness results ([[eval-gates-as-controls]])
- Full [[otel-openllmetry-audit-trails|OTEL traces]] with redaction

## Pass/fail ownership

Never let the LLM be the control. Pattern from [[sourceline-bridge]]:

> AI drafts; collectors/policies own pass/fail.

## Practice

Run `PYTHONPATH=. python3 -m practice.agent_tracer run` then inspect the emitted pack under `practice/evidence/`.
