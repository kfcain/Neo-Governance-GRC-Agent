# Capability pattern map — AI governance · control mapping · agent tracing

Internal catalog of **patterns** this lab reuses or implements. Ideas are absorbed into Neo Governance artifacts; third-party repositories are not cited as dependencies of the product narrative.

The Sankey **FUNNEL** pattern (All → first-turn class → confidence bands → Random/Deterministic audit · Auto-pass) is the continuous assurance view we build on top of agent traces + evidence packs.

---

## Decision matrix

| Pattern | What it is | Fit to our spine | Status in this lab |
|---|---|---|---|
| Public GRC engineering pipeline | Terraform → Rego → PR gate → signed evidence (pass *and* fail) → monitoring summaries → **OSCAL** | Twin of Stages 2–4 + custody | **Adapted** — `evidence/public/`, `oscal/`, `scripts/verify-assurance-graph.sh`, `ASSURANCE-CHECKLIST.md` ([[grc-pipeline-alignment]]) |
| SCF crosswalk backbone | Static SCF control + framework crosswalk JSON | Assess-once hub for SOC2/800-53/FedRAMP/ISO 42001/NIST AI RMF | **Integrated** — `practice/scf_mapper` + AIUC-1 overlay ([[scf-framework-mappings]]) |
| Multi-cloud posture collector | Read-only multi-cloud checks + NIST findings + ZIP/MANIFEST | Cloud posture **signal** into investigation bus / CCM | **Connector pattern** — demo→pack adapter; SCF-expand FAILs ([[cloudgrc-incorporation]]) |
| Eval / behavior funnel | Trace → score → topics → audit routing; behavior specs as meta-evals | Trace → score → audit routing | **Integrate patterns**: score packs; `.agents/behaviors/`; funnel board |
| Code knowledge graph | Local AST graph (extracted vs inferred edges) | Control graph / wiki / code→control paths | Enrich `mappings/control-graph.json` |
| Cloud security skill packs | Defender / Sentinel / Entra / Purview / agent DSPM playbooks | Multi-cloud board + DLP/ZTNA | Map skills → CTRL-DLP / CTRL-ZTNA |
| Service-mesh finding → framework mapper | Mesh analyzer + NIST/FedRAMP binding | Network plane + control mapping | Finding→framework mapper for AI gateway / MCP configs |
| Assurance journey map | Codebase → journey / service blueprint HTML | Assurance / agent journey maps | “Assurance journey” (human + agent + control planes) |
| Agent estate observability | Live session transcripts / mission control | Shadow coding agents | Feed session traces into `hf_traces` / tracer governance |
| OCI sandbox runtime | Lightweight Linux containers for tool isolation | Sandbox for agent tool execution | Optional runtime for isolated evals — not core GRC logic |

---

## How patterns attach

```text
                    ┌─────────────────┐
  Agent sessions ─► │ Agent traces    │──► practice/hf_traces + agent_tracer
                    │ (protect/trace) │──► scores + FUNNEL
                    └────────┬────────┘
                             │
  Knowledge graph ──────────►│ Control / code graph
                             │
  PaC + signed evidence ─────►│ IaC/PaC gates + OSCAL
  Multi-cloud collector ─────►│ NIST findings → packs + SCF expand
  Mesh / gateway mapper ─────►│ Finding → framework binding
  Cloud security playbooks ──►│ Azure/Purview/agent playbooks
  Journey map ───────────────►│ Assurance journey for execs
                             ▼
                    Evidence lake → control board → Trust Center → decision
```

Details: [[cloudgrc-incorporation]] · [[evidence-lake]] · [[trust-center]].

### 1. Control mapping (assess once → bind many)

| Need | Pattern |
|---|---|
| Hub vocabulary | SCF families + crosswalk sheets in `mappings/scf-cache/` |
| Lab CTRL → many frameworks | `practice/scf_mapper` + `mappings/lab-control-scf.json` |
| AI frameworks | ISO 42001 + NIST AI RMF sheets; AIUC-1 local overlay |

### 2. Evidence custody

| Need | Pattern |
|---|---|
| Pass + fail hashed bundles | `evidence/public/signed-bundle/` + `signed-failure/` |
| Continuous collection | `practice/evidence_lake` collectors + cron / Lambda |
| Public persistence view | Standalone Trust Center (`trust/`) |

### 3. Agent governance

| Need | Pattern |
|---|---|
| Span coverage / redaction | `practice/agent_tracer`, `practice/hf_traces` |
| Tool allowlists / deny | OPA + `sandbox/agent-job` |
| Pin-and-promote | Stage 5 + behaviors |

## Related

- [[scf-framework-mappings]] · [[grc-pipeline-alignment]] · [[evidence-lake]] · [[trust-center]] · [[ai-governance-spine]]
