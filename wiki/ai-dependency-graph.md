# AI Dependency Graph

Treat every production AI path as a **graph of dependencies**, not a single vendor row.

## Node types

- `system` — your product / agent / workflow
- `vendor` — commercial counterparty
- `model` — named model + version/channel
- `provider` — inference host / foundation-model org
- `modality` — text | image | audio | video | multimodal
- `connector` — MCP server, plugin, webhook, tool
- `dataset` — RAG corpus, fine-tune set, eval set
- `subprocess` — fourth-party in the request path

## Critical edges

| Edge | Risk if unmanaged |
|---|---|
| `system -uses-> model` | Hallucination, capability change, jailbreak surface |
| `model -hosted_by-> provider` | Residency, training-on-prompts, outage, ToS |
| `system -calls-> connector` | Over-privileged tools, supply-chain compromise |
| `system -reads-> dataset` | Poisoning, tenancy break, stale truth |
| `vendor -embeds-> provider` | Hidden 4P; questionnaire lies by omission |
| `model -supports-> modality` | New data classes (faces, PHI in images) without reassessment |

## AIBOM (AI Bill of Materials) — minimum fields

```json
{
  "component_id": "cmp-support-agent",
  "vendor": "AcmeCopilot",
  "feature": "ticket_summarizer",
  "models": [{"name": "gpt-lab", "version": "2026-07-01", "provider": "lab-provider"}],
  "modalities": ["text"],
  "data_classes": ["customer_support", "PII_possible"],
  "training_on_customer_data": false,
  "subprocessors": ["lab-provider"],
  "autonomy_level": "draft_only",
  "human_oversight": "required_before_send",
  "eval_harness": "hallucination_v1",
  "change_notify_days": 30
}
```

Lab inventory lives in `practice/tprm/aibom/` and SSM-style JSON under AWS lab extensions.

## Graph engineering link

This is the same method as [[graph-engineering-method]]: query "what breaks if provider X changes model weights?" the way you'd query a code knowledge graph.
