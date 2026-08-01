# Plaid — Security Engineer, GRC

Job signal: own [[grc-engineering-principles]] as a productized discipline, not a ticket queue.

## What "good" looks like for this role

| JD ask | Lab translation |
|---|---|
| Codified controls/policies/mappings | [[controls-as-code]] + SCF-style hub |
| Continuous controls monitoring | [[continuous-controls-monitoring]] |
| Evidence → telemetry | [[evidence-as-telemetry]] |
| Crosswalk SOC2/ISO/NIST | [[assess-once-comply-many]] |
| Policy-as-code in CI/CD | OPA/Rego gates + IaC validation |
| Agentic AI workflows | [[practice-agent-trace-evidence]] compliance agents |
| FedRAMP 20x KSIs | [[fedramp-20x-ksi]] |

## AI angle (explicit in JD)

Plaid wants **compliance-agents-as-code** and scaled agentic workflows. That is not "chatbots for GRC docs" — it is agents that:

1. Pull live system state
2. Compare to control baselines
3. Emit machine-readable evidence
4. Leave [[agent-tracing-as-evidence]] for audit/IR

## Bridge from prior work

- [[grc-recovery-lab-bridge]] already built CCM packs, FedRAMP lifecycle, SCF mapping.
- Gap to close: agent tracing, AI RMF/42001 bindings, redaction-aware audit trails.

## Portfolio proof for Plaid

Ship one vertical slice weekly: broken baseline → detector → evidence pack → dashboard KPI → agent that performs the same slice with full traces.
