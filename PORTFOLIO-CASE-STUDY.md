# AI GRC Governance Lab — portfolio case study

## What this is

A public, evidence-first lab that takes **AI/agent governance** from “we have a policy doc” to claims another person can verify offline: pin-and-promote agent releases, MCP/tool allowlists, sandbox deny custody, OTel-style evidence packs, and OSCAL traversal.

It deliberately mirrors the public proof shape of [jtflack-grc/grc-engineering-pipeline](https://github.com/jtflack-grc/grc-engineering-pipeline) (Terraform → Rego → PR gate → signed pass/fail evidence → OSCAL), then specializes where agents differ.

## Six-stage spine (aligned)

| Stage | Pipeline (upstream) | This lab |
|---|---|---|
| 1 | Terraform implements NIST controls | Control YAML + agent.yaml / tool_graph as the “desired state” |
| 2 | Rego + Conftest on plan | OPA on agent tools + IaC plan fixtures (Northstar Stage 3) |
| 3 | PR gate fail-closed | Promote workflow + stacked PR layers + dual human approve |
| 4 | Cosign pass **and** fail evidence | Hashed public bundles + signed-failure custody (`evidence/public/`) |
| 5 | CloudTrail / Security Hub | Gateway/CCM/HF funnel continuous signals (credentialed optional) |
| 6 | OSCAL traversal | `oscal/` profile + component → pass archive |

## What we add for the public (AI-specific)

- **Pin-and-promote** agent versions (never float `latest`)
- **Sandbox job** that denies prod_shell / credential MCP and still emits a pack
- **HF agent-trace governance** (redact → TRACE/REDACT/TOOL-RISK → funnel)
- **Behavior specs** under `.agents/behaviors/`
- **Interactive boards + academy** for teaching the operating model

## Proof (offline)

```bash
# rebuild public bundles after scenario/sandbox runs
cd scenarios/five-stages-northstar && python3 -c 'from run_scenario import ensure_opa,stage5,OUT; OUT.mkdir(exist_ok=True); stage5(ensure_opa())'
# (allow/deny sandbox packs — see scripts/build-public-evidence.sh header)
./scripts/build-public-evidence.sh
./scripts/verify-assurance-graph.sh
```

Committed artifacts under `evidence/public/` are meant to remain reviewable after CI artifacts expire — same durability lesson as the upstream signed-failure archive.

## Honest limitations

- Offline signature stub is **sha256-manifest**, not live Cosign keyless (documented upgrade path).
- Native cloud monitoring evidence is optional/teaching-budget; sanitized summaries preferred over raw logs.
- OSCAL documents are intentionally small (four controls); trestle validation is optional, not required for the graph script.
- This is a lab/portfolio system, not a multi-tenant GRC SaaS.

## Lesson learned

A green checkmark is not the assurance conclusion. **Denied agent actions need custody too** — otherwise auditors only see survivors.
