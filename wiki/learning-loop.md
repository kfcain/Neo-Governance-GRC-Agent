# Learning Loop

Not a reading list — a repeating build loop.

## Weekly cadence (Plaid-shaped build, Zscaler-shaped explain)

1. **Pick one failure mode** (e.g. missing tool spans, plaintext secret in trace, unsanctioned MCP).
2. **Break it** offline (`practice/agent_tracer`) then in AWS (`./scripts/lab_invoke_gateway.sh`).
3. **Detect it** with CCM (`./scripts/lab_run_ccm.sh`) / control JSON + Rego.
4. **Emit evidence** pack with framework bindings (S3 `ccm-packs/`).
5. **Flip mode** (`./scripts/lab_flip_mode.sh compliant`) and re-prove.
6. **Graph it** — update `mappings/control-graph.json` edges.
7. **Explain it** in 5 minutes as if to a Fortune 500 CISO (Zscaler) and as a backlog RFC (Plaid).
8. **Destroy** (`./scripts/lab_destroy.sh`) and log the run in `log.md`.

## Curriculum order

1. [[grc-engineering-principles]] + [[continuous-controls-monitoring]]
2. [[agent-tracing-as-evidence]] + [[otel-openllmetry-audit-trails]]
3. [[trace-redaction-and-pii]]
4. [[ai-governance-spine]] crosswalks
5. [[shadow-ai-and-mcp-risk]]
6. [[tprm-ai-governance]] + [[ai-dependency-graph]] + [[model-deployment-risk]]
7. [[aws-lab-environment]] (Terraform on AWS, still cheap)
8. [[fedramp-20x-ksi]] continuous validation mindset
9. [[eval-gates-as-controls]]
10. Integrate into Sourceline Monitor/Forge + grc-lab domain packs

## TPRM drill (add to weekly loop)

```bash
PYTHONPATH=. python3 -m practice.tprm seed
PYTHONPATH=. python3 -m practice.tprm assess --scenario model_swap
PYTHONPATH=. python3 -m practice.tprm assess --scenario hallucination_regression
PYTHONPATH=. python3 -m practice.tprm assess --scenario modality_expand
```

Explain the Vendor Risk Packet once for procurement (TPM) and once for security architecture (deployment gates).

## Done means

You can answer without notes:

- How is an agent trace an audit control?
- How does one detector satisfy SOC2 + AI Act + AI RMF?
- Where does the LLM stop and the policy start?
