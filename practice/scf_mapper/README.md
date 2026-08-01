# SCF control mapper

Maps lab `CTRL-*` controls through the [Secure Controls Framework](https://securecontrolsframework.com) static JSON API ([hackIDLE/scf-api](https://github.com/hackIDLE/scf-api) by ethanolivertroy) into:

- **SOC 2** — AICPA TSC 2017 (`general-aicpa-tsc-2017`)
- **NIST SP 800-53 Rev. 5** — `general-nist-800-53-r5-2`
- **FedRAMP Rev5 Moderate** — `usa-federal-gsa-fedramp-5-mod`
- **ISO/IEC 42001:2023** — `general-iso-42001-2023`
- **NIST AI RMF 1.0** — `general-nist-100-1-ai-rmf`
- **FedRAMP 20x KSIs** — local overlay (not an SCF sheet)
- **FedRAMP CR26** — Consolidated Rules for 2026 themes (local overlay)
- **AIUC-1** — AI agent standard requirement IDs (local overlay; not an SCF sheet)

## Commands

```bash
# Prefetch SCF hubs used by the lab (writes mappings/scf-cache/)
PYTHONPATH=. python3 -m practice.scf_mapper cache-hubs --force

# Build full satisfaction report
PYTHONPATH=. python3 -m practice.scf_mapper map
# → mappings/framework-satisfaction.json

# Offline (cache only)
PYTHONPATH=. python3 -m practice.scf_mapper map --offline

# One control
PYTHONPATH=. python3 -m practice.scf_mapper show CTRL-AI-TRACE-001
```

Curated hub list: `mappings/lab-control-scf.json`  
Wiki: `wiki/scf-framework-mappings.md`

Attribution footer on reports: SCF CC BY-ND 4.0.
