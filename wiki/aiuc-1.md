# AIUC-1 — AI agent security, safety & reliability

[AIUC-1](https://www.aiuc-1.com/) is an enterprise **AI agent** standard: 50 requirements across six principles (Data & Privacy, Security, Safety, Reliability, Accountability, Society), with technical testing + operational evidence. It builds on [[nist-ai-rmf]], [[iso-42001-aims]], EU AI Act themes, and MITRE ATLAS without replacing SOC 2 / ISO 27001.

## Why it sits beside SCF

AIUC-1 is **not** an SCF workbook sheet. We treat it like FedRAMP 20x KSIs: a **local overlay** of requirement IDs on each lab `CTRL-*`.

```text
CTRL-* → satisfy_how (sandbox, OPA, packs)
       → aiuc1: ["D003", "B006", …]
```

Official requirement catalog: [aiuc-1.com/evidence](https://www.aiuc-1.com/evidence).

## Lab overlay (curated)

| Lab control | AIUC-1 requirements |
|---|---|
| CTRL-AI-TRACE-001 | **E015** Log AI system activity |
| CTRL-AI-REDACT-001 | **A006** PII leakage · **A008** credentials/secrets |
| CTRL-AI-TOOL-RISK-001 | **D003** unsafe tool calls · **B006** unauthorized actions · **A008** |
| CTRL-AI-PROMOTE-001 | **C002** pre-deployment testing · **E010** change approvals |
| CTRL-IAM-MFA-001 | **B007** user access privileges |
| CTRL-AWS-S3-ENCRYPT-001 | **E005** data storage security |
| CTRL-AWS-S3-PUBLIC-001 | **B008** deployment environment · **A003** data access limits |
| CTRL-AWS-TRAIL-001 | **E015** |
| CTRL-CCM-OVERSIGHT-001 | **C008** monitor AI risk · **E011** review internal processes |
| CTRL-ZTNA-AGENT-001 | **B006** · **B007** · **B008** |
| CTRL-DLP-AGENT-001 | **A003** · **A006** · **A008** · **B009** output over-exposure |
| CTRL-TPRM-MODEL-CHANGE-001 | **E006** vendor diligence · **E009** third-party access · **C001** risk taxonomy |

Source of truth: `mappings/lab-control-scf.json` → `aiuc1` arrays. Report key: `AIUC_1` in `mappings/framework-satisfaction.json`.

## Relationship to other frameworks

| Layer | Role |
|---|---|
| NIST AI RMF | Design vocabulary (GOVERN/MAP/MEASURE/MANAGE) |
| ISO 42001 | Certifiable AIMS / QMS evidence |
| AIUC-1 | Agent-specific controls + third-party testing cadence |
| SOC2 / 800-53 / FedRAMP | Non-AI cybersecurity & authorization baselines |

See [[scf-framework-mappings]] for the assess-once spine.
