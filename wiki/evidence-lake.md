# Evidence lake

Content-addressed store for Neo Governance evidence: objects hashed by SHA-256, collection runs, control/KSI evaluations, and Trust Center snapshots.

Part of the **standalone package** — does not write to or depend on `academy/`. See `PACKAGE.md`.

## Layout

```text
evidence/lake/
  objects/<aa>/<sha256>          # bytes + sidecar .json metadata
  runs/<run_id>.json             # collector run manifests
  evaluations/latest.json        # control + KSI status
  trust/latest.json              # lake-internal snapshot
trust/                           # package Trust Center export (JSON + index.html)
```

## Cycle

```bash
PYTHONPATH=. python3 -m practice.evidence_lake cycle
# → collectors → evaluate controls/KSIs → export trust/
```

Collectors (default set):

| Collector | What it hashes |
|---|---|
| `public_evidence` | Pass + fail public bundles |
| `framework_satisfaction` | Multi-framework bindings report |
| `assurance_graph` | Offline `verify-assurance-graph.sh` result |
| `lab_control_catalog` | `mappings/lab-control-scf.json` |

## Scheduling

| Mechanism | Where |
|---|---|
| Local cron | `0 * * * * … python3 -m practice.evidence_lake cycle` |
| GitHub Actions | Copy `deploy/evidence-cron/github-actions-evidence-cron.yml` → `.github/workflows/` |
| AWS Lambda + EventBridge | `deploy/evidence-cron/` (SAM) |

Optional: `EVIDENCE_LAKE_URI=s3://bucket/prefix` for cloud mirror metadata.

## Related

- [[trust-center]] · [[evidence-as-telemetry]] · [[scf-framework-mappings]] · [[continuous-controls-monitoring]]
