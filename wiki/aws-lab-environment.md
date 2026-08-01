# AWS Lab Environment

Low-budget Terraform lab that makes [[continuous-controls-monitoring]], [[agent-tracing-as-evidence]], and [[controls-as-code]] real on AWS.

## Design constraints

- No VPC/NAT/ALB
- Lambda Function URL instead of API Gateway
- SSE-S3 instead of CMK
- CloudTrail management events only
- Short log/evidence retention + DynamoDB TTL
- $5 AWS Budget with SNS alerts
- `force_destroy` on the evidence bucket; destroy scripts first-class

## Teaching architecture

```
lab_mode=broken|compliant
        │
        ├─ evidence (S3) ──────────────┐
        ├─ identity (IAM drift) ───────┤
        ├─ gateway (Lambda URL) ──► CW Logs (spans)
        └─ ccm (Lambda + EventBridge) ─┴─► findings (DDB) + ccm-packs (S3)
```

## How to learn with it

Follow `docs/aws-lab.md`. Pair with the offline harness in [[practice-agent-trace-evidence]] before spending a cent.

## Controls exercised live

- `CTRL-AWS-S3-PUBLIC-001`
- `CTRL-AWS-S3-ENCRYPT-001`
- `CTRL-AWS-TRAIL-001`
- `CTRL-AWS-IAM-LEASTPRIV-001`
- `CTRL-AI-TRACE-001`
- `CTRL-AI-REDACT-001`

Bindings live in SSM baselines and land inside CCM evidence packs — [[assess-once-comply-many]].

## Next upgrades (still cheap)

1. OPA/Conftest gate on `terraform plan` JSON (local CI, $0)
2. Optional AWS Config **one** managed rule (costs a little — leave off by default)
3. Port packs into Sourceline Monitor UI
4. Add domain pack YAMLs into the grc-recovery lab CLI
