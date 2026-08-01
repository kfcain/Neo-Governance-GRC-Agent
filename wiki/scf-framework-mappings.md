# SCF framework mappings — assess once, bind many

Lab controls map through the [Secure Controls Framework](https://securecontrolsframework.com) using local crosswalk cache under `mappings/scf-cache/` (optional online refresh via `SCF_API_BASE`).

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
                 ↓
         Evidence lake run → Trust Center
```

Assess the SCF hub **once**; bind many frameworks. Same spine as [[assess-once-comply-many]].

AI-specific hubs come from the SCF **AAT** (AI & Autonomous Technologies) family so ISO 42001 and NIST AI RMF resolve with real clause/subcategory IDs.

## Commands

```bash
# Offline (default / CI)
PYTHONPATH=. python3 -m practice.scf_mapper map --offline

# Optional online refresh of hubs (requires SCF_API_BASE)
PYTHONPATH=. python3 -m practice.scf_mapper cache-hubs --force

PYTHONPATH=. python3 -m practice.scf_mapper show CTRL-AI-PROMOTE-001
```

Artifacts:

- `mappings/lab-control-scf.json` — curated hubs + satisfy_how + KSI/CR26/AIUC-1
- `mappings/scf-cache/controls/` — compact offline SCF snapshots
- `mappings/framework-satisfaction.json` — generated report

## Related

- [[iso-42001-aims]] · [[nist-ai-rmf]] · [[aiuc-1]] · [[evidence-lake]] · [[trust-center]] · [[fedramp-20x-ksi]] · [[assess-once-comply-many]]
