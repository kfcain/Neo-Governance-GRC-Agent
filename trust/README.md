# Trust Center (standalone package)

Static export from the evidence lake. **Not** part of `academy/`.

**Live (with scroll world):** https://kfcain.github.io/Neo-Governance-GRC-Agent/trust/

```bash
PYTHONPATH=. python3 -m practice.evidence_lake cycle
# Public site rebuild after refresh:
./scripts/publish-gh-pages.sh
# Local preview of the same tree:
./scripts/build-public-site.sh && python3 -m http.server 8765 --directory _site
```

Files:

| File | Purpose |
|---|---|
| `index.html` | Read-only Trust Center UI |
| `trust-snapshot.json` | Latest control / KSI / framework snapshot |
| `trust-history.json` | Recent snapshots |
| `collection-runs.json` | Recent collector runs |

See `../PACKAGE.md` and `../wiki/trust-center.md`.
