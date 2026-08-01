# Sourceline Bridge

Prior agent: **Sourceline Academy Site** · live `https://sourceline-academy.vercel.app`

## Already built (reuse, don't rewrite)

- Evidence pack schemas + hash custody
- Multi-framework bindings (HIPAA/SOC2/ISO/FedRAMP/CMMC)
- AI / orchestration governance lesson (`05-ai-orchestration-governance.md`)
- Pedagogy: Fail → Forge → Monitor; AI drafts only
- Collectors and practice labs in Python

## Gap this lab fills

Sourceline teaches AI governance conceptually. This lab adds **executable agent-trace CCM** and a control graph that binds traces to NIST AI RMF / ISO 42001 / EU AI Act explicitly — the language both Plaid and Zscaler expect.

## Integration move (when repo access returns)

1. Port `practice/agent_tracer` into academy Monitor as a live Drill.
2. Add Orch/AI stack filter cards for span coverage + redaction.
3. Feed packs into existing `multi_framework_pack.py`.
