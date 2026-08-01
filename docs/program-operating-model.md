# Program operating model (capability boards)

Companion prose for the interactive tldraw boards in [`boards/`](../boards/).

Run them:

```bash
cd boards && npm install && npm run dev
# → http://localhost:5177
```

Eight scenes. Same program. Different cuts.

---

## Compression first

Everything compresses to one spine:

**asset → control → signal → evidence → framework binding → decision**

| When | What you run |
|---|---|
| **Before** | TPRM / AIBOM / contracts / registry |
| **Runtime** | Gateway · Meridian hooks · DLP · allowlists |
| **Continuous** | CCM · traces · evals · drift detectors |
| **After** | Evidence packs · audit export · CAPA |

If an acronym doesn’t map onto the spine, it isn’t operational yet.

---

## Board 1 — Operating model

Four planes hang off the spine:

1. **AI / agent estate** — AIBOM, agent registry, gateway, traces, evals, Meridian hooks  
2. **TPRM / TPM** — vendor packets, 4P model chains, reassessment triggers, contracts  
3. **Product / cloud GRC** — CCM, identity, logging, encryption, exposure  
4. **Delivery system** — CI/CD attestations, IaC, PaC, SBOM, deploy provenance  

**Plaid-shaped work** builds the spine as a product (controls-as-code, CCM, evidence→telemetry).  
**Zscaler-shaped work** narrates and fields the same spine (Zero Trust, DLP, shadow AI, model governance).

Assess once → bind many. SOC 2, ISO 27001, ISO 42001, NIST AI RMF, EU AI Act are **bindings**, not separate programs.

---

## Board 2 — AI / agent telemetry

Mandatory path: **inventory → gateway → runtime → observability → metrics**.

What you actually measure:

- % traffic through the gateway (shadow AI ↓)  
- Span completeness (agent / llm / tool / retrieval)  
- Autonomy mix (draft vs act)  
- Eval trends (hallucination / safety / PII)  
- Model drift vs AIBOM + authority denials  
- Tokens / tool calls, DLP hits, human-override rate, budget blocks, incidents tagged to agent/vendor  

Agentic data collection = gateway logs + schema-hashed tool args + retrieval ACL decisions — **not** raw chat dumps. Redact at the collector.

Lab map: `practice/agent_tracer`, gateway Lambda + Meridian hooks, CloudWatch / evidence S3.

---

## Board 3 — Evidence fabric

**Control library → detectors → evidence packs → framework bindings.**  
Detectors also feed findings → dashboards; packs feed audit export.

Cadence:

| Cadence | Work |
|---|---|
| Continuous | CCM + pipeline gates |
| Weekly | AI / vendor drift |
| Monthly | Risk review |
| Quarterly | TPRM deep dive |
| Audit | Regenerate packages — don’t scramble |

Custody breaks are findings: mutable vaults, unsigned packs, retention shorter than duty.

Lab map: tracer evidence packs, CCM evaluator, DynamoDB findings, S3 evidence bucket.

---

## Board 4 — AI TPRM lifecycle

**Discover → intake → contract → approve → monitor → offboard.**

Dependency graph under every vendor: **3P vendor → model → 4P provider**, plus **MCP/tools** and **modalities**.

Reassessment triggers (auto-reopen risk):

- Model swap  
- New MCP / tool  
- Modality expansion  
- Eval regression / hallucination spike  
- Training-on-customer-data enabled  

Escalation: signal → finding → named TPM owner → `pause_and_reassess` | kill switch | offboard.

Lab map: `practice/tprm` scenarios (`model_swap`, `new_mcp`, `modality`, `hallucination`, `training_enabled`).

---

## Board 5 — CI/CD assurance

Pipeline as detectors:

**source → build → test (+ AI evals) → SAST/SCA → PaC → IaC → SBOM/deps → attested deploy**

Every prod deploy emits an **attestation bundle** into the evidence fabric (commit SHA, policy results, SBOM hash, approvers, ticket, eval report hash).

Capabilities you contract:

- Change integrity  
- Policy-as-code (fail closed; exceptions ticketed)  
- Supply chain (SBOM every build; critical CVE aging)  
- Deploy provenance (admission only attested)  

AI promote without an eval gate = Sev1. Break-glass is dual-control + timed.

---

## Board 6 — Capability catalog & KPIs

You define capabilities; platform builds them; GRC eng wires detectors→packs; you accept residual risk.

Exec scorecard (examples):

- Shadow AI rate ↓ · gateway coverage ↑  
- % controls automated ↑ · audit prep hours ↓ · MTTD control drift ↓  
- Vendor reassessment SLA met %  
- Deploy attestation completeness %  
- High AI risks aged >30d → 0  
- Break-glass within budget · eval gate bypasses = 0  

Weekly rhythm: risk standup → exceptions → TPRM triggers → evidence health → ship one automation.

---

## How the lab pieces attach

| Capability plane | Lab artifact |
|---|---|
| Agent telemetry / traces | `practice/agent_tracer` |
| Runtime governance hooks | `practice/meridian_adapter`, gateway `MERIDIAN_GOVERN=1` |
| TPRM / AIBOM / packets | `practice/tprm` |
| CCM / cloud controls | `terraform/` + `scripts/lab_run_ccm.sh` |
| Evidence custody | S3 evidence + hashed packs |
| Multi-cloud / ZTNA / DLP model | `wiki/multicloud-agents-control-planes.md` · boards 7–8 |
| Control topology | `mappings/control-graph.json` |
| Narrative wiki | `wiki/`, `index.md` |

Open the boards when onboarding — scene 1, drill 2–5, scorecard on 6, then **7–8** for multi-cloud IR and network/ZTNA/CSPM/DLP.

---

## Board 7 — Multi-cloud investigation

AWS · Azure · GCP each have **detectors** and **AI investigation** adapters. You own one **normalized investigation bus**:

`finding_id · cloud · account · risk · confidence · techniques[] · resources[] · actions[] · vendor · residency_note · evidence_hash`

Downstream: SIEM/SOAR · evidence fabric · AI TPRM (cloud AI feature in AIBOM) · decision (contain / escalate IR).

Reference: [GuardDuty Investigation Agent](https://aws.amazon.com/blogs/security/introducing-the-amazon-guardduty-investigation-agent-on-demand-ai-powered-threat-assessment/) (trigger prompts, MCP, CRIS residency).

**KPI:** % Sev≥High findings with completed investigation pack within SLA — **per cloud**.

---

## Board 8 — Network · ZTNA · CSPM · DLP

| Plane | Agents **use** (consume) | Agents **gated by** |
|---|---|---|
| Network / SSE / NGFW | Flow/DNS/URL as IR context | Egress allowlists for tools/MCP |
| ZTNA | Who/device accessed what | No shadow path agent→prod |
| CSPM / CNAPP | Misconfig/exposure as scope | No mutate-without PaC + ticket |
| DLP / DSPM | Sensitive-data findings | Redact prompts/RAG/MCP egress |

Pattern: CSPM/XDR finding → investigation agent → DLP class → ZTNA/net bound blast radius → evidence pack → decision.

Full write-up: `wiki/multicloud-agents-control-planes.md`.

---

## Board 9 — Governance engine

Campaign-shaped flow (same grammar as a marketing engine):

**Trigger → options → context (gCONTROL + market) → synthesis → human sign-off → execute (loops + graphs) → verticals → results → brain.**

| Marketing piece | Ours |
|---|---|
| gBRAIN | gCONTROL — control graph, AIBOM, policies, past packs, agent registry |
| Verticals (LP, SEO, ads…) | Evidence packs, bindings, TPRM, funnel, IR packs, agent releases, CCM |
| Human sign-off | Security + GRC + owner promote / pause / kill |
| Skill bundles | `hf_traces`, funnel, OPA/Checkov, Meridian/gateway, TPRM, sandbox OCI |

Secure deploy: identity + MCP gateway + sandbox + promote gate + traces. No raw tool mesh.  
Full write-up: `wiki/ai-governance-engine.md`.
