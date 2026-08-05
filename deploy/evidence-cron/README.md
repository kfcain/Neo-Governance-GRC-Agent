# Evidence collection schedule (AWS SAM)

Hourly (default) Lambda that runs `practice.evidence_lake` collectors, evaluates controls/KSIs, and refreshes the Trust Center snapshot.

```bash
# From repo root — package the whole lab as the function code URI
sam build -t deploy/evidence-cron/template.yaml
sam deploy --guided
```

Parameters:

- `ScheduleExpression` — e.g. `rate(1 hour)` or `cron(0 * * * ? *)`
- `LakeBucketName` — optional S3 bucket for `EVIDENCE_LAKE_URI=s3://…`

Local / non-AWS alternatives:

```bash
# One-shot
PYTHONPATH=. python3 -m practice.evidence_lake cycle

# Cron (example)
# 0 * * * * cd /path/to/Neo-Governance-GRC-Agent && PYTHONPATH=. python3 -m practice.evidence_lake cycle >> /var/log/neo-evidence.log 2>&1

# GitHub Actions — copy github-actions-evidence-cron.yml into .github/workflows/
```
