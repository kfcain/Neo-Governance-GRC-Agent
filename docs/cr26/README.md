# CR26 Documentation History (SDR / SCG / CPO)

Git-history model for FedRAMP **CR26** package documentation. Scope (assets, platforms, flows) is the authority. CPO, SDR, and SCG stay machine-readable, versioned, and CI-checked against system fixtures.

## Quick start

```bash
pip install -r requirements.txt
python tools/cr26_docctl.py validate
python -m unittest discover -s tests -v
```

## Read first

- [docs/cr26-documentation-history.md](docs/cr26-documentation-history.md) — operating model and requirement mapping
- [changes/ledger.json](changes/ledger.json) — change index
- [scope/inventory.json](scope/inventory.json) — Minimum Assessment Scope
- [rendered/](rendered/) — human-readable package views

## One-line rule

**No material system change merges without a change record that cites scope IDs, requirement IDs, system hashes, and matching document updates.**

## Controlled documents

Starter `policies/`, `procedures/`, and `standards/` show the generic org lifecycle beside the CR26 package.

## Skills

Agent skills for docs-as-code and FedRAMP 20x package work: [`skills/`](skills/) (see [`skills/README.md`](skills/README.md)).
