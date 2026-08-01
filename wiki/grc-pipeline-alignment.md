# Alignment with grc-engineering-pipeline

Upstream: [jtflack-grc/grc-engineering-pipeline](https://github.com/jtflack-grc/grc-engineering-pipeline)

We do **not** fork their S3/Cosign CI wholesale. We copy the **public-useful proof patterns** and specialize for AI/agents.

## Gap matrix

| Public-useful pattern | Upstream | Our status | Where |
|---|---|---|---|
| Choose-your-review-path README | Yes | Yes | `README.md`, `PORTFOLIO-CASE-STUDY.md`, `ASSURANCE-CHECKLIST.md` |
| Pass **and** fail evidence custody | Cosign signed-failure | Hashed durable deny bundle (+ Cosign upgrade path) | `evidence/public/signed-failure/` |
| Offline verify without AWS | `verify-assurance-graph.sh` | `scripts/verify-assurance-graph.sh` | Ends `ASSURANCE GRAPH VERIFIED` |
| OSCAL profile + component → evidence URI | 4 NIST controls | ac-3, au-3, cm-3, si-4 bound to lab CTRLs | `oscal/` |
| Rego unit + plan gate | Conftest namespaces | Agent tool OPA + Stage 3 plan fixtures | `stage5-agent-gate/policy`, Northstar |
| Immutable vault / Object Lock | Terraform vault | Teaching terraform evidence bucket; public proof is git-committed hashes | `terraform/` + `evidence/public/` |
| Native monitoring sanitized | CloudTrail/SecHub summaries | Optional AWS lab; HF/funnel as agent-native signals | `practice/hf_traces`, `practice/funnel` |
| Requirements / checklist for reviewers | Yes | Yes | `ASSURANCE-CHECKLIST.md` |
| AI agent pin-and-promote | N/A (infra focus) | **Our differentiator** | Stage 5 + `wiki/agent-sdlc-best-practices` |
| MCP/tool sandbox deny | N/A | **Our differentiator** | `sandbox/agent-job` |
| Trace packs as evidence | N/A | **Our differentiator** | `practice/agent_tracer`, HF harness |

## What to keep copying as we go public

1. Always retain **fail/deny** artifacts in-repo (sanitized).
2. One script a stranger can run → `ASSURANCE GRAPH VERIFIED`.
3. OSCAL (or equivalent) links control IDs to exact evidence files.
4. Honest limitations in the case study.
5. No credentials or account IDs in public evidence.

## What not to duplicate

- Re-implementing their exact SC-28 S3 encryption demo (already taught upstream).
- Requiring Cosign locally for first-time reviewers (stub + CI upgrade is enough to start).
- Publishing raw multi-cloud findings.

## Related

- [[ai-governance-engine]] · [[agent-sdlc-best-practices]] · [[five-stages-northstar]] · [[upstream-capability-map]]
