# AI GRC Governance Lab — Agent Schema

This is a Karpathy-pattern LLM wiki + practice lab. Agents must:

1. Treat `raw/` as immutable source material (jobs, standards digests).
2. Write synthesis only into `wiki/` using `[[wikilinks]]`.
3. Log every meaningful edit in `log.md`.
4. Prefer graph edges (control ↔ evidence ↔ trace ↔ framework) over prose dumps.
5. Keep practice code in `practice/` deterministic and offline-first.

## Mission

Bridge **GRC Engineering** (controls-as-code, CCM, evidence telemetry) with **AI Governance** (NIST AI RMF, ISO 42001, EU AI Act) and **AI Agent Tracing** (OpenTelemetry / OpenLLMetry spans → immutable evidence packs).

## Prior work this lab extends

- **Sourceline Academy** (`https://sourceline-academy.vercel.app`) — GRC pedagogy, evidence packs, AI/orch chapter.
- **GRC recovery lab** (`cursor/grc-recovery-lab-3ebd`) — Terraform/Python CCM, FedRAMP 20x KSIs, SCF crosswalks.
- **Cursor skills**: understand-anything (graph), enterprise-agent-ops, agent-harness, eval-harness, agents-harden/optimize, aws-observability.

## Job targets

- Plaid — Security Engineer, GRC (own GRC Engineering; compliance-agents-as-code; FedRAMP 20x).
- Zscaler — Principal AI Security Specialist (RAG/agents/MCP security; model governance; shadow AI; Zero Trust + DLP).

## Agent SDLC (copy these practices)

Full write-up: `wiki/agent-sdlc-best-practices.md`

1. **Git versions definitions** (`agent.yaml`, tool graph, Rego, evals, behaviors) — sessions become hashed evidence packs keyed to `git_commit` + `agent_version`.
2. **Pin-and-promote** — prod callers pass an explicit version; promoting the pin is gated (OPA + eval + humans). Never float `latest`.
3. **One feature per session** — update `handoff/agent-progress.md` + `features.json`; leave mergeable state; next session reads git log + progress first.
4. **Generator ≠ evaluator** — separate do vs judge (OPA / eval / HF scores / human).
5. **Stacked PRs for releases** — allowlist → policy → evals → agent pin (template under `.github/PULL_REQUEST_TEMPLATE/`).
6. **Closed loop** — bug/TOOL-RISK class → update `.agents/behaviors/` or skills so the next run cannot repeat it.
7. **Least agency** — gateway allowlist + OCI sandbox (`sandbox/agent-job/`); narrow identities; kill switch = ID + route + ZTNA.

## Non-goals

- Replacing formal legal advice or certification bodies.
- Building a multi-tenant SaaS GRC product in this lab.
- Auto-remediating production systems without human gates.

## Documentation governance (CR26 + org docs)

Controlled documentation lives under `docs/cr26/` with agent skills in `.cursor/skills/`.

When changing policies, procedures, standards, or FedRAMP package artifacts:

1. Load `docs-as-code-governance`
2. Open a change record (`doc-change-record`)
3. Load `policy-procedure-lifecycle` and/or `fedramp-20x-cr26-package`
4. Finish with `doc-alignment-review` and `python docs/cr26/tools/cr26_docctl.py validate`

