# Hugging Face agent traces → AI governance

Learn how public agent traces land on the Hub, then force them through the same protect / trace / govern spine as production.

## What Exa + HF taught us

| Source | Takeaway |
|---|---|
| [Exgentic/agent-llm-traces-v2](https://huggingface.co/datasets/Exgentic/agent-llm-traces-v2) | 10,057 sessions, OTel GenAI **chat** spans (`gen_ai.input/output.messages`, tool definitions, token usage) |
| [Hub Agent Traces docs](https://huggingface.co/docs/hub/en/agent-traces) | Claude Code / Codex / Pi JSONL upload; **redact before publish** — traces hold secrets, paths, PII |
| [Braintrust HF cookbook](https://github.com/braintrustdata/braintrust-cookbook/blob/main/examples/HuggingFaceAgentTraces/HuggingFaceAgentTraces.mdx) | Stream Hub rows → span trees → score / topics |
| [juliensimon/open-agent-traces](https://huggingface.co/datasets/juliensimon/open-agent-traces) | OCEL 2.0 multi-agent workflows (alternate format) |

Pull pattern:

```python
from datasets import load_dataset
ds = load_dataset("Exgentic/agent-llm-traces-v2", split="train", streaming=True)
row = next(iter(ds))
row["spans"][0]["attributes"]["gen_ai.request.model"]
```

## Lab command

```bash
pip install datasets huggingface_hub
cd /agent/ai-grc-governance-lab
PYTHONPATH=. python3 -m practice.hf_traces pull --limit 3
PYTHONPATH=. python3 -m practice.hf_traces govern --limit 3
# or: govern --from-cache
```

## What we do to each session

1. **Normalize** — agent root + llm spans from OTel chat; **infer tool spans** from `tool_call` parts in `gen_ai.output.messages` (arg values hashed, not stored).
2. **Protect** — redact `gen_ai.input/output.messages`, system instructions, tool definitions (CTRL-AI-REDACT-001).
3. **Trace** — require `agent|llm|tool|retrieval` (CTRL-AI-TRACE-001). Chat-only Hub exports usually **fail** missing `retrieval` — that is the lesson.
4. **Govern actions** — flag credential-adjacent MCP tools (e.g. `mcp__…__show_account_passwords`) as CTRL-AI-TOOL-RISK-001 fail → needs human gate + DLP.
5. **Evidence pack** — hashed artifacts under `practice/evidence/hf-*`.

## How orgs should use this

| Goal | Practice |
|---|---|
| Eval / replay | Keep full private traces in a **private** bucket; publish only redacted subsets |
| CCM | Nightly job: Hub or internal store → normalize → controls → board |
| Agent release | Block promote if tool allowlist includes password/secret tools without approval |
| Shadow AI | Compare gateway spans to Hub-style exports; incomplete kinds = finding |

Related: [[agent-tracing-as-evidence]] · [[trace-redaction-and-pii]] · [[eval-gates-as-controls]] · [[shadow-ai-and-mcp-risk]] · [[five-stages-northstar]]
