# Trust Center (standalone package)

Static export from the evidence lake. **Not** part of `academy/`.

```bash
PYTHONPATH=. python3 -m practice.evidence_lake cycle
# open index.html in a browser, or:
python3 -m http.server 8090 --directory trust
# → http://localhost:8090
```

Files:

| File | Purpose |
|---|---|
| `index.html` | Read-only Trust Center UI |
| `trust-snapshot.json` | Latest control / KSI / framework snapshot |
| `trust-history.json` | Recent snapshots |
| `collection-runs.json` | Recent collector runs |

See `../PACKAGE.md` and `../wiki/trust-center.md`.
