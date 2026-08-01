# GRC Engineering Principles

GRC Engineering treats governance, risk, and compliance as **software systems** with:

1. **Structured sources of truth** — controls, policies, mappings as versioned data
2. **Live inputs** — cloud/SaaS/IdP/CI state, not screenshots
3. **Deterministic evaluators** — detectors that compare state to baseline
4. **Evidence as a byproduct** — every check emits custody-preserving artifacts
5. **Framework overlays** — one technical control → many attestations ([[assess-once-comply-many]])
6. **Shift-left gates** — policy-as-code before deploy; CCM after
7. **Risk signal** — dashboards/KPIs for humans, not binder theater
8. **Agent leverage with auditability** — AI may draft/triage; collectors and policies own pass/fail; traces prove what happened

## The Respawn / Sourceline echo

- RespawnIT pattern: Scan → Test → Fix, evidence as byproduct (see [[grc-recovery-lab-bridge]]).
- Sourceline pedagogy: Fail → Forge → Monitor; AI drafts only (see [[sourceline-bridge]]).

## AI governance is not a separate silo

AI systems are just another estate under GRC engineering — including **third parties**:

- Models / prompts / tools / MCP servers / **vendors & 4P providers** = assets
- Allowlists / eval gates / redaction / **AIBOM + no-train + change notify** = controls
- Spans / eval reports / human overrides / **Vendor Risk Packets** = evidence
- NIST AI RMF / ISO 42001 / EU AI Act / **TPRM tiering** = overlays

See [[tprm-ai-governance]] and [[model-deployment-risk]].
