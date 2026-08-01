# AWS Lab — low-budget Terraform environment for AI×GRC learning

## What you get

A destroyable AWS sandbox that teaches the same spine as Plaid GRC Engineering and Zscaler AI Security:

| Piece | Resource | Why (teaching) | Cost posture |
|---|---|---|---|
| Budget guardrail | AWS Budgets + SNS | Fail closed on spend | Free |
| Evidence vault | S3 (SSE-S3, 14d lifecycle) | Evidence as telemetry | Pennies |
| Agent traces | CloudWatch Logs (7d retention) | Trace = audit control | Free tier / pennies |
| Findings | DynamoDB on-demand + TTL | Risk signal store | Pennies |
| Control baselines | SSM Parameter | Controls as code | Free |
| Fake AI/MCP gateway | Lambda Function URL | Emit spans / leak secrets | Free tier |
| CCM evaluator | Lambda + EventBridge | Continuous controls monitoring | Free tier |
| Audit trail | CloudTrail mgmt events | FedRAMP 20x-style logging | Free (1st copy) |
| Identity drift | IAM runtime role | Least privilege detector | Free |

**No VPC, no NAT, no ALB, no GuardDuty, no Config recorder, no KMS CMKs** — those are the usual lab budget killers.

## Modes

- `lab_mode=broken` (default): missing S3 public-access block + encryption, runtime role has AdministratorAccess, gateway emits leaky/incomplete traces depending on scenario.
- `lab_mode=compliant`: controls enforced; gateway redacts; IAM scoped.

## Prerequisites

1. An AWS account you can afford to play in (preferably **dedicated lab account**).
2. AWS credentials with rights to create IAM/S3/Lambda/Budgets/CloudTrail.
3. Terraform >= 1.5, AWS CLI v2, Python 3.12-capable Lambda runtime (AWS side), `curl`.

```bash
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
# edit email + region
```

## Session loop (90 minutes)

```bash
# 0) Offline warm-up (no AWS $)
cd /agent/ai-grc-governance-lab
PYTHONPATH=. python3 -m practice.agent_tracer run --scenario missing_tool_span

# 1) Bring up broken lab (~$0 if destroyed same day)
export BUDGET_EMAIL=you@example.com
chmod +x scripts/*.sh
./scripts/lab_up.sh

# 2) Confirm SNS email subscription if you set BUDGET_EMAIL

# 3) Emit bad agent behavior
./scripts/lab_invoke_gateway.sh missing_tool_span
./scripts/lab_invoke_gateway.sh leaky_secret

# 4) Run CCM — expect fails on S3/IAM/AI controls
./scripts/lab_run_ccm.sh

# 5) Flip to compliant and re-prove
./scripts/lab_flip_mode.sh compliant
./scripts/lab_invoke_gateway.sh happy
./scripts/lab_run_ccm.sh

# 6) ALWAYS destroy
./scripts/lab_destroy.sh
```

## What to study in the outputs

1. S3 `ccm-packs/*.json` — machine-readable evidence with framework bindings.
2. DynamoDB findings — per-control verdict timeline.
3. CloudWatch log group — raw spans (redacted vs leaky).
4. Diff `terraform plan -var=lab_mode=compliant` while in broken — see controls as code.

## Budget rules of the road

| Do | Don't |
|---|---|
| Destroy after each session | Leave Function URL public for weeks |
| Keep `rate(1 day)` CCM schedule | Enable GuardDuty / Config / NAT "for realism" |
| Use us-east-1 (or one region only) | Multi-region trails |
| SSE-S3 | Customer-managed KMS keys |
| 7–14 day retention | Infinite log retention |

Target: **under $5/month** if forgotten; **near $0** if you destroy after class.

## Mapping to jobs

- **Plaid**: you just built the GRC Eng foundation — baselines in SSM, live detectors, evidence packs, dashboards-via-Dynamo/S3.
- **Zscaler**: gateway scenarios are your demo — shadow/leaky agent vs governed redacted path.

See [[aws-lab-environment]] in the wiki.
