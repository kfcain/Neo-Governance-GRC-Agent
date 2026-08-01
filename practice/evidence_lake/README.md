# Evidence lake

Content-addressed evidence backend for Neo Governance GRC Agent (standalone package — **not** the academy).

```bash
PYTHONPATH=. python3 -m practice.evidence_lake cycle
PYTHONPATH=. python3 -m practice.evidence_lake list-runs
PYTHONPATH=. python3 -m practice.evidence_lake show-eval
PYTHONPATH=. python3 -m practice.evidence_lake export-trust
```

Exports Trust Center JSON + UI assets to `trust/` (see `trust/index.html`).

Scheduling: local cron, copy `deploy/evidence-cron/github-actions-evidence-cron.yml` → `.github/workflows/`, or `deploy/evidence-cron` (Lambda).

Wiki: `wiki/evidence-lake.md` · `wiki/trust-center.md` · Package boundary: `PACKAGE.md`
