# Practice: TPRM Vendor Risk Packet

Offline (and AWS-extendable) loop: **declare → observe → compare → escalate**.

## Commands

```bash
cd /agent/ai-grc-governance-lab
PYTHONPATH=. python3 -m practice.tprm seed
PYTHONPATH=. python3 -m practice.tprm assess --vendor acme-copilot
PYTHONPATH=. python3 -m practice.tprm assess --vendor acme-copilot --scenario model_swap
PYTHONPATH=. python3 -m practice.tprm assess --vendor acme-copilot --scenario hallucination_regression
PYTHONPATH=. python3 -m practice.tprm assess --vendor acme-copilot --scenario modality_expand
```

## Outputs

- `practice/tprm/packets/*.json` — Vendor Risk Packet (inventory, diffs, residual risk, escalation)
- Control verdicts for inventory, no-train, model-change notify, hallucination eval, escalation ownership

## Tie-ins

- [[tprm-ai-governance]] · [[ai-dependency-graph]] · [[model-deployment-risk]]
- Feed packet hash into the same evidence pattern as [[evidence-as-telemetry]]
- On AWS, store packets under `s3://…/tprm-packets/` (same evidence bucket)
