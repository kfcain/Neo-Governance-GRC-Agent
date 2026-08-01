# GuardDuty Investigation Agent (raw digest)

Source: https://aws.amazon.com/blogs/security/introducing-the-amazon-guardduty-investigation-agent-on-demand-ai-powered-threat-assessment/  
Published: ~2026-07-20 · Status: public preview · Ingested: 2026-07-31

## What it is
On-demand AI-powered investigation of GuardDuty findings (finding / account / org scope, or free-form trigger prompt ≤2048 chars). Not a new detector; not AWS Security Incident Response.

## APIs
- `CreateInvestigation` / `GetInvestigation` / `ListInvestigations`
- Console, CLI, SDK, **AWS MCP server**
- Async; poll until COMPLETED/FAILED

## Output contract
Risk (Info→Critical) · Confidence · Summary · Details · Recommended actions (often CLI) · MITRE ATT&CK + resource mapping

## Data / residency
Uses Cross-Region Inference Service (CRIS): storage stays in request Region; investigation data/summaries may be processed in another Region within geography (encrypted in transit).

## Authz
Admin: create + get + list for self and members. Members: get/list own only; cannot create.

## Preview economics
Free in preview; 10 investigations/account/day; 100 cumulative; failed don’t count. 10 Regions listed in post.

## Pipeline pattern
EventBridge finding → Lambda CreateInvestigation → enrich → SIEM. Distinct from AWS Security Agent / DevOps Agent (scope = GD findings).

## Program mapping
See [[multicloud-agents-control-planes]] · controls CTRL-MC-INVEST-001, CTRL-MC-RESIDENCY-001 · board scene 7.
