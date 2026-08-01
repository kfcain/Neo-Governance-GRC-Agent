---
name: hf-agent-trace-governance
description: >-
  Pull Hugging Face agent traces (Exgentic OTel GenAI datasets), normalize to
  lab spans, redact, evaluate CTRL-AI-* controls, and emit evidence packs.
  Use when the user asks about HF agent traces, OpenTelemetry gen_ai spans,
  governing agentic tool calls, or protecting/tracing public agent datasets.
---

# HF agent trace governance

## Mission

Turn Hugging Face agent traces into governed evidence: protect (redact), trace (span coverage), govern (tool risk / MCP).

## Do this

1. Research with Exa if the dataset name is unclear (`Exgentic/agent-llm-traces-v2` is the default OTel GenAI corpus).
2. Prefer streaming pulls: `load_dataset(..., streaming=True)`.
3. Run lab harness:

```bash
cd /agent/ai-grc-governance-lab
PYTHONPATH=. python3 -m practice.hf_traces govern --limit 3
```

4. Explain failures honestly:
   - Missing `retrieval` on chat-filtered exports → TRACE fail
   - Credential-adjacent MCP tools → TOOL-RISK fail
   - Unredacted `gen_ai.*.messages` → REDACT fail / Hub publish ban

5. Never paste raw `gen_ai.input.messages` / tool arguments into chat or commits — only hashes and redacted packs.

## Outputs to show the user

- `practice/evidence/hf-*/evidence_pack.json`
- Failed control IDs + remediation (full OTel export, tool allowlist, DLP)
- Link wiki `hf-agent-trace-governance.md`
