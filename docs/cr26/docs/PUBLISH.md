# Publish CR26 docs into Neo Governance

This cloud run has **no GitHub credentials**. The CR26 package was prepared for:

**Target document repo:** [kfcain/Neo-Governance-GRC-Agent](https://github.com/kfcain/Neo-Governance-GRC-Agent)  
**Path:** `docs/cr26/`  
**Branch:** `cursor/cr26-doc-history-81d1`

## Option A — Start a Cloud Agent on the Neo Governance repo

1. Open https://cursor.com/agents and start an agent with repository `kfcain/Neo-Governance-GRC-Agent`.
2. Ask it to import `/docs/cr26` from this run, or fetch the bundle below.

## Option B — Push from your machine

```bash
# Fetch the prepared branch bundle (download neo-governance-cr26-docs.bundle from this agent workspace)
git clone https://github.com/kfcain/Neo-Governance-GRC-Agent.git
cd Neo-Governance-GRC-Agent
git fetch /path/to/neo-governance-cr26-docs.bundle cursor/cr26-doc-history-81d1:cursor/cr26-doc-history-81d1
git checkout cursor/cr26-doc-history-81d1
git push -u origin cursor/cr26-doc-history-81d1
gh pr create --base main --head cursor/cr26-doc-history-81d1 \
  --title "Add FedRAMP CR26 documentation package under docs/cr26" \
  --body "Adds CPO/SDR/SCG git-history documentation model with scope inventory, change ledger, validators, and CI."
```

## Option C — Standalone document repo

```bash
git clone /path/to/cr26-documentation.bundle cr26-documentation
cd cr26-documentation
gh repo create kfcain/cr26-documentation --public --source=. --remote=origin --push
```

## Verify after publish

```bash
cd docs/cr26   # or repo root for standalone
pip install -r requirements.txt
python tools/cr26_docctl.py validate
python -m unittest discover -s tests -v
```
