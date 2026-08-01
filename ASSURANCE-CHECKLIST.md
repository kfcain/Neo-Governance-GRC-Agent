# Assurance verification checklist

Public reviewer matrix — same job as [jtflack-grc/grc-engineering-pipeline ASSURANCE-CHECKLIST](https://github.com/jtflack-grc/grc-engineering-pipeline/blob/main/ASSURANCE-CHECKLIST.md), specialized for **AI/agent** assurance.

## Technical verification

| Capability | Implementation | Evidence | Result |
|---|---|---|---|
| Policy as code (agent tools) | `scenarios/.../policy/agent_tools.rego`, `sandbox/agent-job/` | Pass + deny public bundles under `evidence/public/` | Run verifier |
| Pin-and-promote | `agent.yaml`, `workflows/agent-promote.yml` | Attestation with `git_commit` + `agent_version` in pass bundle | Run verifier |
| Signed-failure custody | `evidence/public/signed-failure/` | Deny sandbox + OPA prod_shell still hashed/retained | Run verifier |
| OSCAL traversal | `oscal/profiles/ai-grc-lab`, `oscal/component-definitions/ai-grc-lab` | Four controls link to pass archive | Run verifier |
| Assurance graph | `scripts/verify-assurance-graph.sh` | Ends with `CHAIN INTACT` ×2 and `ASSURANCE GRAPH VERIFIED` | Required |
| Trace / redact practice | `practice/agent_tracer`, `practice/hf_traces` | Offline packs (local); patterns in wiki | Documented |
| Five-stage scenario | `scenarios/five-stages-northstar` | Hashes + OPA probes + control board | `python3 run_scenario.py` |

## Evidence quality

- [x] Pass **and** fail decisions retain durable hashed evidence (pipeline lesson)
- [x] No AWS credentials required for public graph verification
- [x] Sanitized artifacts only (no account IDs / raw CloudTrail)
- [x] OSCAL profile scope matches component implemented-requirements
- [x] Lab differentiators called out (agents, MCP, OTel, HF governance)
- [x] Cosign keyless called out as CI upgrade path (sha256-manifest stub offline)
- [x] Alignment doc: `wiki/grc-pipeline-alignment.md`
- [x] Case study: `PORTFOLIO-CASE-STUDY.md`

## Reviewer spot check

```bash
./scripts/verify-assurance-graph.sh
```

Expect: `CHAIN INTACT (pass)`, `CHAIN INTACT (fail)`, `ASSURANCE GRAPH VERIFIED`.
