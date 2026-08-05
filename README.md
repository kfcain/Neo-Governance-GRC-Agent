# Neo Governance GRC Agent

Graph-backed **AI governance × GRC engineering** lab (formerly AI GRC Governance Lab) — controls-as-code, agent tracing, multi-framework SCF bindings, and public assurance proofs.

Aimed at roles like:

- [Plaid Security Engineer, GRC](https://speedrun-talent-network.com/jobs/security-engineer-grc-plaid-587e83dd)
- [Zscaler Principal AI Security Specialist](https://job-boards.greenhouse.io/zscaler/jobs/5174759007)

Grounded in prior work: [Sourceline Academy](https://sourceline-academy.vercel.app) + GRC recovery lab.  
Public proof patterns aligned with public GRC engineering pipeline patterns (pass **and** fail custody, OSCAL traversal, offline verify).

## Choose your review path

| If you have… | Start here | What you get |
|---|---|---|
| 60 seconds | [PORTFOLIO-CASE-STUDY.md](PORTFOLIO-CASE-STUDY.md) | Problem, six-stage design, AI differentiators, limitations |
| 5 minutes | [wiki/grc-pipeline-alignment.md](wiki/grc-pipeline-alignment.md) | Gap matrix vs the public GRC engineering pipeline |
| 10 minutes | [ASSURANCE-CHECKLIST.md](ASSURANCE-CHECKLIST.md) | Reviewer proof matrix |
| A terminal | [`scripts/verify-assurance-graph.sh`](scripts/verify-assurance-graph.sh) | `CHAIN INTACT` + `ASSURANCE GRAPH VERIFIED` (no AWS creds) |

```bash
./scripts/verify-assurance-graph.sh
```

## Quick start (offline, $0)

```bash
cd /agent/ai-grc-governance-lab
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario happy
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario missing_tool_span
PYTHONPATH=. python3 -m practice.agent_tracer score
python3 practice/aws_lab/test_gateway_offline.py
PYTHONPATH=. python3 -m practice.tprm seed
PYTHONPATH=. python3 -m practice.tprm assess --scenario model_swap
PYTHONPATH=. python3 -m practice.meridian_adapter govern-tracer --scenario happy
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario happy --governed
python3 scripts/query_control_graph.py role job:plaid-grc
```

## AWS lab (low budget, destroyable)

See **[docs/aws-lab.md](docs/aws-lab.md)** for the full teaching session.

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
# set budget_alert_email
chmod +x scripts/*.sh
export BUDGET_EMAIL=you@example.com
./scripts/lab_up.sh                          # lab_mode=broken
./scripts/lab_invoke_gateway.sh leaky_secret
./scripts/lab_run_ccm.sh                     # expect fails
./scripts/lab_flip_mode.sh compliant
./scripts/lab_invoke_gateway.sh happy
./scripts/lab_run_ccm.sh                     # expect pass
./scripts/lab_destroy.sh                     # always
```

Budget target: **≤ $5/mo** if forgotten, **~$0** if destroyed after class. No VPC/NAT/ALB/Config/GuardDuty.

## Evidence lake + Trust Center

Continuous hashed collection against controls / KSIs, with a public Trust Center view.

```bash
PYTHONPATH=. python3 -m practice.evidence_lake cycle
# → evidence/lake/ + academy/public/trust/
# Academy UI: #/trust
```

Schedule via local cron, copy `deploy/evidence-cron/github-actions-evidence-cron.yml` into `.github/workflows/`, or deploy `deploy/evidence-cron` (Lambda + EventBridge).  
Wiki: `wiki/evidence-lake.md` · `wiki/trust-center.md`

## SCF framework mappings (SOC2 · 800-53 · FedRAMP · ISO 42001 · AI RMF · AIUC-1 · KSI · CR26)

```bash
PYTHONPATH=. python3 -m practice.scf_mapper map --offline
# → mappings/framework-satisfaction.json
# Optional online hub refresh: set SCF_API_BASE, then cache-hubs --force
```

Wiki: `wiki/scf-framework-mappings.md` · `wiki/iso-42001-aims.md` · `wiki/nist-ai-rmf.md` · `wiki/aiuc-1.md`  
Attribution: `docs/SCF-ATTRIBUTION.md` (SCF CC BY-ND 4.0; offline cache default)

## Hugging Face agent traces

```bash
pip install -r practice/hf_traces/requirements.txt
PYTHONPATH=. python3 -m practice.hf_traces govern --limit 3
```

Wiki: `wiki/hf-agent-trace-governance.md` · Cursor agent: `.cursor/agents/hf-agent-trace-governance.md`

## Sourceline Academy site (AI × GRC track)

Dedicated learning subsite (Sourceline-branded, separate from the main GRC academy):

```bash
cd academy && npm install && npm run dev
# → http://localhost:5180          learn / scenario / guide / practice
# → http://localhost:5180/#/scenario   five-stage Northstar walkthrough
# → http://localhost:5180/boards.html   interactive tldraw boards
```

## Five-stage Northstar scenario (real files + hashes)

```bash
cd scenarios/five-stages-northstar && python3 run_scenario.py
# control YAML → OIDC CCM → OPA on plan JSON → control board → agent attestation
```

See `scenarios/five-stages-northstar/README.md`.

Deployed production:

- https://sourceline-ai-grc.vercel.app
- Scenario (in-browser run): https://sourceline-ai-grc.vercel.app/#/scenario
- Boards: https://sourceline-ai-grc.vercel.app/boards.html

Redeploy:

```bash
cd academy && npx vercel deploy --prod --yes
```

Links back to [sourceline-academy.vercel.app](https://sourceline-academy.vercel.app).

## Capability boards (standalone Vite)

Interactive diagrams only (also embedded via `academy/boards.html`):

```bash
cd boards && npm install && npm run dev
# → http://localhost:5177
```

Prose companion: **[docs/program-operating-model.md](docs/program-operating-model.md)**.

## Layout

| Path | Purpose |
|---|---|
| `academy/` | Sourceline AI × GRC learning site (Vite SPA + boards) |
| `scenarios/five-stages-northstar/` | End-to-end quiz scenario with tf/rego/ci/agent |
| `evidence/public/` | Committed pass + signed-failure bundles (offline review) |
| `oscal/` | Profile + component definition → evidence URIs |
| `sandbox/agent-job/` | OCI-ready allowlist/deny sandbox harness |
| `raw/` | Immutable job + framework digests |
| `wiki/` | Synthesized knowledge with `[[wikilinks]]` |
| `practice/` | Offline agent-trace + TPRM vendor packet harnesses |
| `boards/` | tldraw capability diagrams (dev harness) |
| `terraform/` | Budget-safe AWS teaching infra |
| `scripts/lab_*.sh` | Up / invoke / CCM / flip / destroy |
| `scripts/verify-assurance-graph.sh` | Public assurance graph verifier |
| `docs/aws-lab.md` | Session guide + cost rules |
| `docs/program-operating-model.md` | Operating model + board walkthrough |
| `mappings/control-graph.json` | Assurance topology (incl. TPRM) |
| `.understand-anything/` | Knowledge graph for dashboard/skills |

## Principles

Compliance into code · evidence into telemetry · traces into audit controls · assess once / comply many.
