# Raw: Framework digests (AI governance ∩ GRC engineering)

Captured: 2026-07-31 · Research synthesis for lab use (not official text)

## FedRAMP 20x

- Shift from narrative packages → continuous, machine-readable evidence.
- Key Security Indicators (KSIs): outcome-focused, often true/false validations mapped to NIST 800-53.
- Principles: transparency, flexibility, accountability, accuracy, automatic validation.
- Phase 3 active (FY26): Consolidated Rules 2026; submission pipeline opening FY26 Q4.
- Engineering implication: IaC + policy-as-code + runtime CCM + OSCAL-shaped packages.

## NIST AI RMF 1.0 (+ GenAI Profile NIST-AI-600-1)

Functions: GOVERN · MAP · MEASURE · MANAGE.
GenAI adds unique risks (hallucination, prompt injection, data leakage, overreliance).
Engineering implication: monitoring, explainability, privacy in production — traces with redaction.

## ISO/IEC 42001:2023 (AIMS)

Certifiable AI management system (PDCA like ISO 27001).
Produces auditable evidence for roles, lifecycle, risk, human oversight, logging.
Supports but does not equal EU AI Act legal compliance.

## EU AI Act

Risk-tiered obligations (prohibited / high-risk / limited / GPAI).
High-risk: QMS, risk mgmt, logging (Art. 12), technical docs (Art. 11), human oversight (Art. 14), post-market monitoring.
ISO 42001 operationalizes much of the QMS/evidence; Act adds classification, conformity, registration.

## OSCAL

Machine-readable catalogs, profiles, SSPs, assessment results, POA&Ms.
Closes loop: policy-as-code outputs become authorization package inputs.
Pairs with OPA / Compliance-to-Policy (C2P).

## Agent tracing stack (assurance-relevant)

- OpenTelemetry + OpenLLMetry semantic conventions for LLM/tool spans
- LangSmith / X-Ray / CloudWatch GenAI Observability as sinks
- Collector-side redaction before storage (NIST AI RMF GOVERN + privacy)
- Traces as audit trails: inputs/outputs/tool calls/overrides with custody

## Control pattern (shared)

`obligation → control → detector/policy → telemetry/trace → evidence pack → framework bindings → risk signal`
