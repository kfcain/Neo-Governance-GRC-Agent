# Agent Tracing as Evidence

An agent trace is a **structured chronicle** of what an autonomous system did: prompts, model calls, tool/MCP invocations, retrievals, approvals, and outcomes.

## Why this is GRC

If you cannot reconstruct an agent decision path, you cannot:

- Prove Art. 12-style logging
- Investigate an incident
- Show human oversight was available
- Pass MEASURE functions in [[nist-ai-rmf]]

Therefore traces are first-class evidence objects under [[evidence-as-telemetry]].

## Minimum viable assurance fields

- `trace_id` / `span_id` / parent links
- actor / session / tenant
- model id + version
- tool name + args schema hash (not always raw args)
- retrieval source ids + ACL decision
- policy decision (allow/deny)
- human override (who/when/why)
- redaction status
- terminal status + error class

## Anti-pattern

Logging only the final answer. That is a chat history, not an audit trail.
