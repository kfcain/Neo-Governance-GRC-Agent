# Raw: AI TPRM / TPM research digest

Captured: 2026-07-31

## Definitions

- TPM: Third-Party Management (lifecycle: intake → contract → monitor → offboard)
- TPRM: Third-Party Risk Management (tiering, due diligence, residual risk, escalation)
- Not: Trusted Platform Module (hardware root of trust) — out of scope unless device attestation for agents is added later

## Key shifts vs classical TPRM

1. Behavior is non-stationary — model swaps change risk without a new SOW
2. Fourth parties (foundation models) sit behind SaaS AI features
3. Autonomy + hallucination turns content risk into action risk
4. Modalities expand data classes (images/audio) without obvious "new vendor"
5. MCP/connectors are a new supply-chain surface
6. Questionnaires are necessary but insufficient — need telemetry + evals

## Framework anchors

- ISO 42001 Annex A.10 third-party/customer relationships
- NIST AI RMF GOVERN 6, MAP 4, MANAGE 3 (+ GenAI Profile NIST-AI-600-1)
- EU AI Act Art. 25 value chain; Arts. 53–55 GPAI; deployer Art. 26
- Contractual: no-train, model-change notify, deletion incl. embeddings, kill switch, agent boundary

## Escalation triggers (industry consensus)

Model/provider change · new AI subprocessor · autonomy increase · modality expand · eval regression · incident · regulatory reclassification · residual risk → High/Critical

## Sources consulted

- ISO 42001 / NIST AI RMF crosswalks (third-party coverage)
- Vendor AI questionnaire practices (Reco, Compyl, PwC Responsible AI TPRM)
- Continuous AI TPRM / MCP gateway monitoring patterns
