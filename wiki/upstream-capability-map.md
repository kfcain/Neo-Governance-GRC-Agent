# Upstream capability map — AI governance · control mapping · agent tracing

Research catalog for repos that can accelerate (or be forked into) the Sourceline AI × GRC Lab.  
Local shallow clones (study only, not vendored into the product): `research/upstream/` (gitignored).

The Sankey **FUNNEL** pattern (All → first-turn class → confidence bands → Random/Deterministic audit · Auto-pass) is the **Braintrust-shaped** continuous assurance view we should build on top of HF traces + evidence packs.

---

## Decision matrix

| Repo | What it is | Fit to our spine | Action |
|---|---|---|---|
| [jtflack-grc/grc-engineering-pipeline](https://github.com/jtflack-grc/grc-engineering-pipeline) | Terraform → Rego/Conftest → PR gate → **Cosign-signed** evidence (pass *and* fail) → CloudTrail/Security Hub → **OSCAL** | Near-perfect twin of Stages 2–4 + custody | **Adapted** — `evidence/public/`, `oscal/`, `scripts/verify-assurance-graph.sh`, `ASSURANCE-CHECKLIST.md` (see [[grc-pipeline-alignment]]) |
| [hackIDLE/scf-api](https://github.com/hackIDLE/scf-api) (ethanolivertroy) | Static SCF JSON API — 1468 controls, 249 crosswalks | Assess-once hub for SOC2/800-53/FedRAMP/ISO 42001/NIST AI RMF | **Integrated** — `practice/scf_mapper` + AIUC-1 overlay ([[scf-framework-mappings]]) |
| [networkbm/Cloud-GRC-tool](https://github.com/networkbm/Cloud-GRC-tool) | Multi-cloud read-only collector + 200+ NIST checks + ZIP/MANIFEST (+ Bedrock AI category) | Cloud posture **signal** into investigation bus / CCM | **Adapt as connector** — demo→pack adapter; SCF-expand FAILs ([[cloudgrc-incorporation]]) |
| [braintrustdata](https://github.com/braintrustdata) (+ [cookbook](https://github.com/braintrustdata/braintrust-cookbook), [agentbehavior](https://github.com/braintrustdata/agentbehavior), [HF blog](https://www.braintrust.dev/blog/hf-agent-traces)) | Eval platform; HF Exgentic import; Topics; **behavior specs** as meta-evals; funnel/audit UX | Trace → score → audit routing (your FUNNEL image) | **Integrate patterns** (not full SaaS fork): score HF packs; adopt `.agents/behaviors/`; build funnel board |
| [Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify) | `/graphify` skill → local AST knowledge graph (EXTRACTED vs INFERRED edges) | Control graph / wiki / code→control paths | **Use as skill** on this lab; enrich `mappings/control-graph.json` — don’t re-implement |
| [vinayaklatthe/microsoft-security-skills](https://github.com/vinayaklatthe/microsoft-security-skills) | 88 MS Security skills (Defender, Sentinel, Entra, Purview, **Agent 365 / DSPM AI**) | Multi-cloud board (Azure column) + DLP/ZTNA | **Install as skill pack**; map Purview/Agent skills → CTRL-DLP / CTRL-ZTNA |
| [ethanolivertroy/mesh-security](https://github.com/ethanolivertroy/mesh-security) | Istio/Consul/Linkerd analyzer + NIST/FedRAMP + **MCP server** | Network plane + control mapping MCP | **Pattern reuse**: finding→NIST mapper MCP for AI gateway / MCP configs |
| [joeyvansommeren/journey-mapper](https://github.com/joeyvansommeren/journey-mapper) | Codebase → HTML customer journey + service blueprint | Assurance / agent journey maps | **Adapt skill** to “assurance journey” (human + agent + control planes) |
| [Ark0N/Codeman](https://github.com/Ark0N/Codeman) | Mission control for Claude/OpenCode/Codex in tmux; live transcripts | Agent estate observability / shadow coding agents | **Observe & instrument** (optional deploy); feed session traces into `hf_traces` / tracer governance |
| [apple/container](https://github.com/apple/container) | Mac Linux containers (OCI) via lightweight VMs | Sandbox for agent tool execution | **Optional runtime** for isolated agent evals — not core GRC logic |

---

## How they attach to *our* projects

```text
                    ┌─────────────────┐
  HF / Codeman ───► │ Agent traces    │──► practice/hf_traces + agent_tracer
  sessions          │ (protect/trace) │──► Braintrust-style scores + FUNNEL
                    └────────┬────────┘
                             │
  Graphify / wiki ──────────►│ Control / code knowledge graph
                             │
  ControlBot + GRC pipeline ─►│ IaC/PaC gates + signed evidence + OSCAL
  CloudGRC collector ────────►│ Multi-cloud NIST findings → packs + SCF expand
  mesh-security pattern ─────►│ Finding → framework binding MCP
  MS Security skills ────────►│ Azure/Purview/Agent-365 playbooks
  Journey-mapper ────────────►│ Assurance journey HTML for execs
                             ▼
                    Evidence fabric → control board → decision
```

CloudGRC details: [[cloudgrc-incorporation]].

### 1. Control mapping (assess once → bind many)

| Need | Steal from |
|---|---|
| Checkov/NIST YAML maps | ControlBot `mappings/checkov-to-nist.yaml` |
| OSCAL traversal + signed packs | GRC engineering pipeline `oscal/` + Cosign failure archives |
| Queryable code↔control graph | Graphify on this repo |
| Mesh/NIST finding schema | mesh-security core types → generalize to “AI gateway config findings” |

### 2. Tracing agents

| Need | Steal from |
|---|---|
| Import Exgentic HF spans → score | Braintrust cookbook `HuggingFaceAgentTraces` + our `practice/hf_traces` |
| Behavior as source of truth | Braintrust `agentbehavior` → `.agents/behaviors/` in lab |
| Live coding-agent sessions | Codeman transcripts → redaction → packs |
| Funnel: auto-pass / deterministic audit / random audit | Braintrust Topics UX → academy board + Stage 4 board extension |

### 3. Protect / govern actions

| Need | Steal from |
|---|---|
| PR merge gate + inline control comments | ControlBot workflow |
| Signed *failed* decisions (custody of denies) | GRC pipeline signed-failure evidence |
| Purview DLP / Agent 365 guardrails language | microsoft-security-skills |
| Credential-adjacent MCP bans | Our TOOL-RISK-001 + ControlBot checklist style |

---

## FUNNEL (your diagram) → lab controls

Map the Sankey to durable objects:

| Funnel node | Lab object |
|---|---|
| All Claims / sessions | HF pull or gateway span lake |
| First turn: Plan / Question / Other | Classifier on first llm span (behavior tag) |
| Conf bands (e.g. ≥85%) | Eval / judge score on session |
| Auto-Passed / TAP eligible | `verdict=pass` + freshness OK → board green |
| Deterministic Audit | Rego/Checkov/CTRL failures always escalate |
| Random Audit | Sample N% of auto-pass packs for human review (custody) |

Implement as `practice/funnel/` later: read evidence packs → emit funnel JSON → academy chart.

---

## Recommended build order (no big-bang forks)

1. **Already done:** HF pull + redact + TRACE/TOOL-RISK packs (`practice/hf_traces`).
2. **Next:** Add `.agents/behaviors/` specs (no-credential-MCP, require-retrieval-ACL, draft-before-act) using Agent Behavior format; score HF packs against them.
3. **Next:** Port GRC pipeline ideas — **sign evidence packs** (even stub Cosign) including failed gates; add minimal OSCAL stub for CTRL-AI-*.
4. **Next:** ControlBot-style checklist YAML for AI PRs (AIBOM present, eval artifact, tool graph diff).
5. **Then:** Graphify the lab; Journey-mapper for “AI change → promote” assurance journey; optional Codeman for operator telemetry.

---

## Fork vs use as-is

| Fork (create our thin derivative) | Use upstream as skill/tool | Watch only |
|---|---|---|
| Patterns from GRC pipeline + ControlBot (AI-focused profiles) | Graphify, MS Security skills, journey-mapper skill | Codeman (ops), apple/container (Mac sandbox), full Braintrust SaaS |

Do **not** vendor Graphify (huge) or apple/container into this repo. Clone locally under `research/upstream/` for reading; keep product code in `practice/`, `scenarios/`, `academy/`, `mappings/`.

---

## Local clones present

```text
research/upstream/
  grc-engineering-pipeline/
  controlbot/
  mesh-security/
  journey-mapper/
```

(gitignored — re-clone with `scripts/fetch_upstream.sh` if needed)

---

## Sources

- https://github.com/jtflack-grc/grc-engineering-pipeline  
- https://github.com/ethanolivertroy/controlbot  
- https://github.com/ethanolivertroy/mesh-security  
- https://github.com/joeyvansommeren/journey-mapper  
- https://github.com/Graphify-Labs/graphify  
- https://github.com/vinayaklatthe/microsoft-security-skills  
- https://github.com/Ark0N/Codeman  
- https://github.com/apple/container  
- https://github.com/braintrustdata · https://www.braintrust.dev/blog/hf-agent-traces  
- https://github.com/braintrustdata/agentbehavior  
