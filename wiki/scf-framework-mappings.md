# SCF framework mappings — assess once, bind many

Lab controls map through the [Secure Controls Framework](https://securecontrolsframework.com) using the public static JSON API: [hackIDLE/scf-api](https://github.com/hackIDLE/scf-api) (ethanolivertroy).

**Attribution:** Control mappings provided by the Secure Controls Framework, licensed under CC BY-ND 4.0.

## Frameworks we bind

| Framework | Source | SCF crosswalk id |
|---|---|---|
| **SOC 2** | AICPA Trust Services Criteria 2017 | `general-aicpa-tsc-2017` |
| **NIST SP 800-53 Rev. 5** | Catalog crosswalk | `general-nist-800-53-r5-2` |
| **FedRAMP Rev5 Moderate** | GSA baseline via SCF | `usa-federal-gsa-fedramp-5-mod` |
| **FedRAMP 20x KSIs** | Local overlay (outcomes) | — not an SCF sheet |
| **FedRAMP CR26** | Consolidated Rules for 2026 | — local overlay (themes) |

CR26 is the umbrella that brings FedRAMP 20x requirements into one review ruleset (mandatory 2027). KSIs remain the machine-readable *outcomes*; SCF/800-53 remain the control vocabulary.

## How satisfaction works

```text
Lab CTRL-*  →  SCF hub(s)  →  SOC2 / 800-53 / FedRAMP Rev5
                 ↓
         satisfy_how (detectors, packs, gates)
                 ↓
         FedRAMP 20x KSI + CR26 themes (overlay)
```

Assess the SCF hub **once**; bind many frameworks. Same spine as [[assess-once-comply-many]].

## Example: CTRL-AI-TRACE-001

| Layer | Binding |
|---|---|
| SCF hubs | MON-01, MON-03, MON-06 |
| SOC 2 | CC7.2, CC7.3, PI1.4 |
| 800-53 / FedRAMP Mod | AU-03, AU-12, SI-04, … |
| 20x KSI | KSI-Logging-Continuous |
| CR26 | Machine-readable ConMon evidence; CA-7 sharing pattern |
| How we satisfy | `practice/agent_tracer`, `practice/hf_traces`, Stage 5 required spans, hashed packs |

## Example: CTRL-AI-TOOL-RISK-001

| Layer | Binding |
|---|---|
| SCF hubs | IAC-20, NET-03, NET-12 |
| SOC 2 | CC6.x boundary / logical access criteria (via hubs) |
| 800-53 | AC-03, SC-07 family refs via hubs |
| 20x KSI | KSI-LeastPrivilege, KSI-NetworkBoundary |
| CR26 | Fail-closed enforcement + durable deny evidence |
| How we satisfy | OPA tool graph, sandbox deny, `evidence/public/signed-failure/` |

## Example: CTRL-CCM-OVERSIGHT-001

| Layer | Binding |
|---|---|
| SCF hubs | CPL-02, MON-01 |
| 800-53 / FedRAMP | **CA-07** continuous monitoring |
| CR26 | RFC-0026-style ConMon expectations |
| How we satisfy | CCM board, funnel audit routing, `verify-assurance-graph.sh` |

## Commands

```bash
PYTHONPATH=. python3 -m practice.scf_mapper cache-hubs
PYTHONPATH=. python3 -m practice.scf_mapper map
PYTHONPATH=. python3 -m practice.scf_mapper map --offline
PYTHONPATH=. python3 -m practice.scf_mapper show CTRL-AI-PROMOTE-001
```

Artifacts:

- `mappings/lab-control-scf.json` — curated hubs + satisfy_how + KSI/CR26
- `mappings/scf-cache/controls/` — compact offline SCF snapshots
- `mappings/framework-satisfaction.json` — generated report

## Related

- [[fedramp-20x-ksi]] · [[assess-once-comply-many]] · [[grc-pipeline-alignment]] · [[ai-governance-spine]] · [[controls-as-code]]
