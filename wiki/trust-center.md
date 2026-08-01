# Trust Center

Public-facing persistence view for Neo Governance: continuous collection cadence, control status, and **cross-framework / KSI** bindings.

## What it shows

1. **Persistence** — last evaluation time, assurance-graph streak, recent collector runs  
2. **Controls** — pass / fail / unknown with satisfy_how notes  
3. **KSIs** — rollup of FedRAMP 20x outcomes across lab CTRLs  
4. **Frameworks** — SOC2 · 800-53 · FedRAMP · ISO 42001 · NIST AI RMF · AIUC-1 · CR26

## Where

| Surface | Path |
|---|---|
| Academy UI | `#/trust` (Sourceline AI × GRC Lab) |
| Static JSON | `academy/public/trust/trust-snapshot.json` |
| Lake source | `evidence/lake/trust/latest.json` |

Refresh:

```bash
PYTHONPATH=. python3 -m practice.evidence_lake cycle
```

## Spine

```text
Collectors (cron / Actions / Lambda)
        ↓ hashed objects
  Control + KSI evaluation
        ↓
  Trust snapshot → academy #/trust
```

See [[evidence-lake]] · [[scf-framework-mappings]] · [[fedramp-20x-ksi]] · [[assess-once-comply-many]].
