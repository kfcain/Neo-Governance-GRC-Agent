# Trust Center

Public-facing persistence view for Neo Governance: continuous collection cadence, control status, and **cross-framework / KSI** bindings.

Lives in the **standalone package** under `trust/` — completely separate from the Sourceline academy learning site.

## What it shows

1. **Persistence** — last evaluation time, assurance-graph streak, recent collector runs  
2. **Controls** — pass / fail / unknown with satisfy_how notes  
3. **KSIs** — rollup of FedRAMP 20x outcomes across lab CTRLs  
4. **Frameworks** — SOC2 · 800-53 · FedRAMP · ISO 42001 · NIST AI RMF · AIUC-1 · CR26

## Where

| Surface | Path |
|---|---|
| Static UI | `trust/index.html` |
| Snapshot JSON | `trust/trust-snapshot.json` |
| Lake source | `evidence/lake/trust/latest.json` |

Refresh:

```bash
PYTHONPATH=. python3 -m practice.evidence_lake cycle
# open trust/index.html (or host the trust/ directory)
```

## Spine

```text
Collectors (cron / Actions / Lambda)
        ↓ hashed objects
  Control + KSI evaluation
        ↓
  trust/ export (standalone Trust Center)
```

See [[evidence-lake]] · [[scf-framework-mappings]] · [[fedramp-20x-ksi]] · package boundary in `PACKAGE.md`.
