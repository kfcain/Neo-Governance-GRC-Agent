# Alignment with public GRC engineering pipeline patterns

Pattern retained in-lab.

We do **not** fork external S3/Cosign CI wholesale. We copy the **public-useful proof patterns** and specialize for AI/agents.

## Gap matrix

| Public-useful pattern | Status | Where |
|---|---|---|
| Choose-your-review-path README | Yes | `README.md`, `PORTFOLIO-CASE-STUDY.md`, `ASSURANCE-CHECKLIST.md` |
| Pass **and** fail evidence custody | Hashed durable deny bundle (+ Cosign upgrade path) | `evidence/public/signed-failure/` |
| Offline verify without AWS | `scripts/verify-assurance-graph.sh` | Ends `ASSURANCE GRAPH VERIFIED` |
| OSCAL profile + component → evidence URI | ac-3, au-3, cm-3, si-4 bound to lab CTRLs | `oscal/` |
| Rego unit + plan gate | Agent tool OPA + Stage 3 plan fixtures | `stage5-agent-gate/policy`, Northstar |
| Immutable vault / Object Lock | Teaching terraform evidence bucket; public proof is git-committed hashes | `terraform/` + `evidence/public/` |
| Native monitoring sanitized | Optional AWS lab; HF/funnel as agent-native signals | `practice/hf_traces`, `practice/funnel` |
| Requirements / checklist for reviewers | Yes | `ASSURANCE-CHECKLIST.md` |
| Continuous evidence lake + Trust Center | **Our differentiator** | `practice/evidence_lake`, standalone `trust/` |
| AI agent pin-and-promote | **Our differentiator** | Stage 5 + `wiki/agent-sdlc-best-practices` |
| MCP/tool sandbox deny | **Our differentiator** | `sandbox/agent-job` |
| Trace packs as evidence | **Our differentiator** | `practice/agent_tracer`, HF harness |

## What to keep as we go public

1. Always retain **fail/deny** artifacts in-repo (sanitized).
2. One script a stranger can run → `ASSURANCE GRAPH VERIFIED`.
3. OSCAL (or equivalent) links control IDs to exact evidence files.
4. Honest limitations in the case study.
5. No credentials or account IDs in public evidence.
6. Show **persistence** of collection (Trust Center cadence + hashes).

## Related

- [[ai-governance-engine]] · [[agent-sdlc-best-practices]] · [[five-stages-northstar]] · [[evidence-lake]] · [[trust-center]]
