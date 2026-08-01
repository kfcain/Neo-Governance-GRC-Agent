# Operation Log

## 2026-07-31 — Lab bootstrap

- Ingested Plaid Security Engineer GRC JD and Zscaler Principal AI Security Specialist JD into `raw/`.
- Synthesized wiki spine connecting GRC engineering ↔ AI governance ↔ agent tracing.
- Scaffolded `practice/agent_tracer` offline loop: synthetic agent run → OTEL-like spans → hashed evidence pack → control/framework bindings.
- Built knowledge graph (`mappings/control-graph.json` + `.understand-anything/knowledge-graph.json`).
- Bridged to prior agents: Sourceline Academy + GRC recovery lab (no repo checkout in this environment).

## 2026-07-31 — AWS Terraform teaching lab

- Added budget-safe Terraform under `terraform/` (no VPC/NAT/ALB/Config/GuardDuty/CMK).
- Modules: budget, evidence, observability, identity, gateway, ccm.
- Lambdas: fake AI gateway (Function URL) + CCM evaluator with framework-bound evidence packs.
- Scripts: `lab_up` / `lab_invoke_gateway` / `lab_run_ccm` / `lab_flip_mode` / `lab_destroy`.
- Docs: `docs/aws-lab.md`, wiki `aws-lab-environment`.
- Default budget $5 account-wide; destroy-after-session is the cost control.

## 2026-07-31 — Meridian adapter

- Cloned public Meridian to `/agent/meridian` and bootstrapped kernel (`quickstart.py --init-only`).
- Added `practice/meridian_adapter` implementing all 7 constitutional hooks (stub default; live optional).
- Bridged offline tracer (`--governed`) and AWS gateway (`meridian_hooks.py` zipped into Lambda).
- Wiki: `meridian-adapter`.

## 2026-07-31 — Capability boards (tldraw)

- Added interactive Vite + React + tldraw boards under `boards/` (port 5177).
- Six scenes: operating model spine, AI telemetry, evidence fabric, TPRM lifecycle, CI/CD assurance, capability/KPI catalog.
- Companion doc: `docs/program-operating-model.md`.

## 2026-07-31 — Multi-cloud + control planes

- Ingested GuardDuty Investigation Agent post into `raw/`.
- Boards 7–8: multi-cloud investigation bus; agents × network/ZTNA/CSPM/DLP.
- Wiki: `multicloud-agents-control-planes`.
- Control graph: CTRL-MC-*, CTRL-ZTNA-AGENT-001, CTRL-NET-EGRESS-001, CTRL-DLP-AGENT-001, CTRL-CSPM-SCOPE-001.

## 2026-07-31 — Sourceline AI × GRC academy site

- Added `academy/` dedicated Sourceline Academy subsite (Vite SPA + React/tldraw boards).
- Learn / Guide / Practice / Boards routes; ConMon brand tokens; link to main academy.
- Deploy via `cd academy && npx vercel deploy --prod`.

## 2026-07-31 — HF agent traces governance

- Exa research → Exgentic/agent-llm-traces-v2 (OTel GenAI chat spans).
- Added `practice/hf_traces`: pull (streaming) → normalize → redact → CTRL-AI-* + tool-risk packs.
- Wiki `hf-agent-trace-governance`; Cursor subagent `.cursor/agents/hf-agent-trace-governance.md`.
- Finding pattern: missing retrieval on chat-only export; credential-adjacent MCP tools (e.g. show_account_passwords).

## 2026-07-31 — Upstream capability map

- Catalogued Codeman, GRC engineering pipeline, journey-mapper, mesh-security, ControlBot, Graphify, MS security skills, apple/container, Braintrust.
- Cloned high-value repos under research/upstream (gitignored); fetch script added.
- Seeded `.agents/behaviors/` (Agent Behavior format) + `practice/funnel` for audit Sankey routing.

## 2026-07-31 — Governance engine board + secure deploy

- Added board scene 9 (`governance-engine`): campaign-shaped flow matching marketing-engine grammar (trigger → sign-off → loops/graphs → verticals → brain).
- Wiki `ai-governance-engine` with deploy control plane, hard rules, two sandbox recipes.
- Wired into academy boards, curriculum lesson, BOARD_CARDS, program-operating-model, index.

## 2026-07-31 — Agent SDLC best practices + sandbox job

- Wiki `agent-sdlc-best-practices` (pin-and-promote, git handoff, generator≠evaluator, stacked PRs, least agency).
- Behavior `pin-and-promote-agent`; Stage 5 handoff (`features.json`, `agent-progress.md`); agent.yaml pin_policy + stacked_pr_layers.
- Promote workflow requires explicit `agent_version`, attestation includes `git_commit`.
- Stacked PR template `.github/PULL_REQUEST_TEMPLATE/agent-release-stack.md`.
- `sandbox/agent-job` offline harness + Dockerfile (allow / deny fixtures).
- Curriculum lesson `agent-sdlc`; AGENTS.md checklist.

## 2026-07-31 — Public parity with grc-engineering-pipeline

- Aligned with https://github.com/jtflack-grc/grc-engineering-pipeline public proof patterns.
- Added `oscal/` (ac-3, au-3, cm-3, si-4 → lab CTRLs), `evidence/public/` pass + signed-failure custody.
- `scripts/build-public-evidence.sh` + `scripts/verify-assurance-graph.sh` → `ASSURANCE GRAPH VERIFIED`.
- `ASSURANCE-CHECKLIST.md`, `PORTFOLIO-CASE-STUDY.md`, wiki `grc-pipeline-alignment`.
- README choose-your-review-path; Cosign keyless documented as CI upgrade (offline sha256-manifest stub).

## 2026-07-31 — SCF API framework mappings (SOC2 / 800-53 / FedRAMP / KSI / CR26)

- Integrated ethanolivertroy/hackIDLE SCF static API (`practice/scf_mapper`).
- Curated `mappings/lab-control-scf.json` hubs + satisfy_how; offline cache + `framework-satisfaction.json`.
- Overlaid FedRAMP 20x KSIs and CR26 themes (not SCF sheets).
- Wiki `scf-framework-mappings`; control JSON bindings updated; academy lesson + practice commands.
- Attribution: `docs/SCF-ATTRIBUTION.md` (SCF CC BY-ND 4.0).
