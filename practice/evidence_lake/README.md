# Evidence lake

Content-addressed evidence backend for Neo Governance GRC Agent.

```bash
PYTHONPATH=. python3 -m practice.evidence_lake cycle
PYTHONPATH=. python3 -m practice.evidence_lake list-runs
PYTHONPATH=. python3 -m practice.evidence_lake show-eval
PYTHONPATH=. python3 -m practice.evidence_lake export-trust
```

Scheduling: local cron, copy `deploy/evidence-cron/github-actions-evidence-cron.yml` → `.github/workflows/`, or `deploy/evidence-cron` (Lambda).

Wiki: `wiki/evidence-lake.md` · Trust Center: `wiki/trust-center.md` · UI: academy `#/trust`
