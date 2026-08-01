# SCF framework mappings — assess once, bind many

Lab controls map through the [Secure Controls Framework](https://securecontrolsframework.com) using the public static JSON API: [hackIDLE/scf-api](https://github.com/hackIDLE/scf-api) (ethanolivertroy).

**Attribution:** Control mappings provided by the Secure Controls Framework, licensed under CC BY-ND 4.0.

## Frameworks we bind

| Framework | Source | SCF crosswalk id |
|---|---|---|
| **SOC 2** | AICPA Trust Services Criteria 2017 | `general-aicpa-tsc-2017` |
| **NIST SP 800-53 Rev. 5** | Catalog crosswalk | `general-nist-800-53-r5-2` |
| **FedRAMP Rev5 Moderate** | GSA baseline via SCF | `usa-federal-gsa-fedramp-5-mod` |
| **ISO/IEC 42001:2023** | AIMS clauses + Annex A | `general-iso-42001-2023` |
| **NIST AI RMF 1.0** | AI 100-1 GOVERN/MAP/MEASURE/MANAGE | `general-nist-100-1-ai-rmf` |
| **FedRAMP 20x KSIs** | Local overlay (outcomes) | — not an SCF sheet |
| **FedRAMP CR26** | Consolidated Rules for 2026 | — local overlay (themes) |
| **AIUC-1** | AI agent security/safety/reliability | — local overlay (requirement IDs) |

AIUC-1 is the enterprise **agent attestation** layer on top of AIMS (42001) and RMF design (NIST). It is not duplicated in the SCF workbook, so we bind requirement codes (`A006`, `D003`, …) as an overlay the same way we bind KSIs.

CR26 is the umbrella that brings FedRAMP 20x requirements into one review ruleset (mandatory 2027). KSIs remain the machine-readable *outcomes*; SCF/800-53 remain the control vocabulary.

## How satisfaction works

```text
Lab CTRL-*  →  SCF hub(s)  →  SOC2 / 800-53 / FedRAMP Rev5 / ISO 42001 / NIST AI RMF
                 ↓
         satisfy_how (detectors, packs, gates)
                 ↓
         FedRAMP 20x KSI + CR26 + AIUC-1 (overlays)
```

Assess the SCF hub **once**; bind many frameworks. Same spine as [[assess-once-comply-many]].

AI-specific hubs come from the SCF **AAT** (AI & Autonomous Technologies) family so ISO 42001 and NIST AI RMF resolve with real clause/subcategory IDs — not empty shells.

## Example: CTRL-AI-TRACE-001

| Layer | Binding |
|---|---|
| SCF hubs | MON-01, MON-03, MON-06, **AAT-16**, **AAT-10.13** |
| SOC 2 | CC7.2, CC7.3, PI1.4 |
| 800-53 / FedRAMP Mod | AU-03, AU-12, SI-04, … |
| ISO 42001 | A.6.2.6, A.9.4 (post-deployment / production monitoring) |
| NIST AI RMF | MEASURE 2.4 / 2.6, MANAGE 4.1 |
| 20x KSI | KSI-Logging-Continuous |
| CR26 | Machine-readable ConMon evidence; CA-7 sharing pattern |
| AIUC-1 | **E015** Log AI system activity |
| How we satisfy | `practice/agent_tracer`, `practice/hf_traces`, Stage 5 required spans, hashed packs |

## Example: CTRL-AI-TOOL-RISK-001

| Layer | Binding |
|---|---|
| SCF hubs | IAC-20, NET-03, NET-12, **AAT-14**, **OPS-03** |
| SOC 2 | CC6.x boundary / logical access criteria (via hubs) |
| 800-53 | AC-03, SC-07 family refs via hubs |
| ISO 42001 | A.6.2.x lifecycle + A.9 responsible use (via OPS-03 / AAT-14) |
| NIST AI RMF | MAP 1.6 (requirements) |
| 20x KSI | KSI-LeastPrivilege, KSI-NetworkBoundary |
| CR26 | Fail-closed enforcement + durable deny evidence |
| AIUC-1 | **D003** Restrict unsafe tool calls · **B006** Prevent unauthorized agent actions · **A008** Secrets |
| How we satisfy | OPA tool graph, sandbox deny, `evidence/public/signed-failure/` |

## Example: CTRL-CCM-OVERSIGHT-001

| Layer | Binding |
|---|---|
| SCF hubs | CPL-02, MON-01, **GOV-05**, **AAT-01**, **AAT-10.13** |
| 800-53 / FedRAMP | **CA-07** continuous monitoring |
| ISO 42001 | 4.x / 5.x / 8.x AIMS context + leadership + operation (via AAT-01) |
| NIST AI RMF | GOVERN 1.0 / 1.5, MEASURE 1.x / 4.x |
| CR26 | RFC-0026-style ConMon expectations |
| AIUC-1 | **C008** Monitor AI risk categories · **E011** Review internal processes |
| How we satisfy | CCM board, funnel audit routing, `verify-assurance-graph.sh` |

## Commands

```bash
PYTHONPATH=. python3 -m practice.scf_mapper cache-hubs --force
PYTHONPATH=. python3 -m practice.scf_mapper map
PYTHONPATH=. python3 -m practice.scf_mapper map --offline
PYTHONPATH=. python3 -m practice.scf_mapper show CTRL-AI-PROMOTE-001
```

Artifacts:

- `mappings/lab-control-scf.json` — curated hubs + satisfy_how + KSI/CR26/AIUC-1
- `mappings/scf-cache/controls/` — compact offline SCF snapshots
- `mappings/framework-satisfaction.json` — generated report

## Related

- [[iso-42001-aims]] · [[nist-ai-rmf]] · [[aiuc-1]] · [[fedramp-20x-ksi]] · [[assess-once-comply-many]] · [[grc-pipeline-alignment]] · [[ai-governance-spine]] · [[controls-as-code]]
