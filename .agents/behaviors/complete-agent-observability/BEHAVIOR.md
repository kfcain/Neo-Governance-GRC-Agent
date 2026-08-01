# Behavior: complete observability for agent actions

name: complete-agent-observability
description: >-
  Every production agent run emits reconstructable agent, llm, tool, and
  retrieval spans with redaction at the collector.

## Intended behavior

The agent runtime (gateway) emits OTel GenAI spans. Tool calls are first-class
spans (not only buried in chat message parts). Retrieval includes ACL decisions.
Sensitive message bodies are redacted before evidence storage or Hub publish.

## Positive signals

- Span kinds include agent, llm, tool, retrieval
- Redaction report shows message keys stripped
- Evidence pack hash chain present

## Negative signals

- Chat-only exports with no retrieval ACL spans
- Tool calls only inside `gen_ai.output.messages` with no tool span
- Plaintext secrets in stored attributes

## Lab binding

- CTRL-AI-TRACE-001, CTRL-AI-REDACT-001, CTRL-AI-TRACE-GAP-HF
- `practice/agent_tracer`, `practice/hf_traces`
