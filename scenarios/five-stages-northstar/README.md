# Five Stages — Northstar Healthcare (end-to-end)

This scenario walks the Sourceline quiz stages **with real artifacts**: control YAML, OIDC Terraform, Okta MFA collector, `terraform show -json` plans, OPA/Rego, Checkov findings, GitHub Actions workflows, a leadership control board with **sha256** evidence links, and an agent promote harness (tool graph + Rego + eval attestation).

Fictional org: **Northstar** (virtual behavioral-health SaaS). Patterns match how serious GRC engineering orgs actually run CCM + PaC + agent gates.

## Run it

**On the site (browser):** open `#/scenario` → **Run scenario on this site**.  
Uses the same fixtures + Web Crypto hashes + JS ports of the OPA policies.

**CLI twin:**

```bash
cd scenarios/five-stages-northstar
python3 run_scenario.py
```

Outputs land in `out/`:

| Path | What you get |
|---|---|
| `out/stage1/CTRL-IAM-MFA-001.yaml` | Testable MFA control |
| `out/stage2/measurement.json` | Rate 0.99, failing user ids hashed |
| `out/stage2/evidence_pack.json` | Custody + artifact sha256 |
| `out/stage3/opa_deny_*.txt` | OPA deny set for bad/good plans |
| `out/stage3/gate_manifest.json` | Plan/policy/checkov hashes |
| `out/stage4/control_board.json` | Leadership “are we compliant today?” |
| `out/stage5/attestation.sha256` | Agent config/policy/eval digests |
| `out/summary.json` | Full run transcript |

---

## Stage 1 — Define the metric

**Correct:** `strong_factors / ACTIVE users`; threshold `0.99`; owner Identity.

Artifact: [`stage1-control/CTRL-IAM-MFA-001.yaml`](stage1-control/CTRL-IAM-MFA-001.yaml)

Orgs do **not** treat “We require MFA” wiki text or a quarterly Okta screenshot as the control. They version a control object with expression, threshold, owner, freshness SLO, and collector binding — then CCM evaluates it nightly.

---

## Stage 2 — Choose runtime identity

**Correct:** CI OIDC → vault / short-lived token; PutObject-only role.

| File | Role |
|---|---|
| [`stage2-identity/terraform/oidc_ccm_role.tf`](stage2-identity/terraform/oidc_ccm_role.tf) | GitHub OIDC trust + S3 PutObject-only + Secrets Manager read for Okta token |
| [`workflows/ccm-okta-mfa.yml`](workflows/ccm-okta-mfa.yml) | Nightly Actions job |
| [`stage2-identity/collectors/okta_mfa_collector.py`](stage2-identity/collectors/okta_mfa_collector.py) | Measurement → evidence pack (lab uses synthetic users) |

**Wrong answers in real life:** personal admin API tokens in `~/.zshrc`, shared `AdministratorAccess` keys “for simplicity.” Those fail confidentiality and make evidence non-attributable.

Example pack hash from a lab run (regenerated each run):

```text
evidence_pack.json sha256 → see out/stage2/evidence_pack.json
measurement includes failing_user_ids_hashed (no emails)
```

---

## Stage 3 — Cloud change gate

**Correct:** `terraform plan` JSON → Conftest/OPA deny + Checkov; block merge; upload artifacts.

| File | Role |
|---|---|
| [`stage3-change-gate/terraform/bad_public_bucket.tf`](stage3-change-gate/terraform/bad_public_bucket.tf) | The unsafe PR |
| [`stage3-change-gate/terraform/good_private_bucket.tf`](stage3-change-gate/terraform/good_private_bucket.tf) | Fixed change |
| [`stage3-change-gate/policy/s3_public.rego`](stage3-change-gate/policy/s3_public.rego) | Deny public ACL / disabled BPA |
| [`stage3-change-gate/fixtures/plan_bad.json`](stage3-change-gate/fixtures/plan_bad.json) | Captured `terraform show -json` |
| [`workflows/terraform-change-gate.yml`](workflows/terraform-change-gate.yml) | PR required check |

OPA against the bad plan returns denies like:

```text
S3 bucket aws_s3_bucket.analytics_export sets acl=public-read (CTRL-AWS-S3-PUBLIC-001)
aws_s3_bucket_public_access_block.analytics_export disables block_public_acls
```

Good plan → `[]`. Checkov fixture adds CKV2_AWS_6 / CKV_AWS_20. Branch protection requires the gate — not “LGTM” or “let Wiz find it next week.”

---

## Stage 4 — Continuous report

**Correct:** Control board: pass/fail/exception + freshness SLO + link to evidence hashes.

See [`out/stage4/control_board.json`](out/stage4/control_board.json) after running. Leadership gets objects, not a green Slack emoji or a Notion dump of raw Okta JSON with PII.

Spine mapping: **signal** (measurement) → **evidence** (hashed pack) → **binding** (SOC2/ISO) → **decision** (pass/fail on the board).

---

## Stage 5 — AI / agent release gate

**Correct:** Git-versioned graph + tool OPA (write needs ticket) + eval artifact + human approve env.

| File | Role |
|---|---|
| [`stage5-agent-gate/agent/agent.yaml`](stage5-agent-gate/agent/agent.yaml) | Runtime config, allowlisted MCP, gates |
| [`stage5-agent-gate/agent/tool_graph.json`](stage5-agent-gate/agent/tool_graph.json) | Versioned tool graph (`prod_shell` denied) |
| [`stage5-agent-gate/policy/agent_tools.rego`](stage5-agent-gate/policy/agent_tools.rego) | Write requires `CARE-*` ticket; notes need redaction profile |
| [`stage5-agent-gate/evals/eval_report.json`](stage5-agent-gate/evals/eval_report.json) | Hallucination/PII thresholds |
| [`workflows/agent-promote.yml`](workflows/agent-promote.yml) | Pre-promote checks + GitHub Environment approval |

OPA probes in the runner prove:

- `tool.prod_shell` → deny  
- `jira.create_issue` without ticket → deny  
- `jira.create_issue` + `CARE-1234` → allow  
- `notes.read` + `ehr_adjacent` redaction → allow  

Attestation file lists sha256 of agent.yaml, tool graph, Rego, and eval report — same integrity pattern as CI gate artifacts.

---

## How orgs manage this day to day

1. **Control library** in git (YAML/OSCAL-ish) — Stage 1  
2. **Collectors** as scheduled pipelines with **workload identity** — Stage 2  
3. **PaC on every infra PR** with artifacts in the evidence bucket — Stage 3  
4. **Board/API** that joins latest packs by control_id + freshness — Stage 4  
5. **Agent releases** treated like prod deploys: graph, policy, eval, environment reviewers — Stage 5  

Same spine as the capability boards: asset → control → signal → evidence → binding → decision.
