# Multi-cloud posture collector — incorporation map

Pattern retained in-lab.

Multi-cloud **read-only** evidence collector (AWS · Azure · GCP · host/OS) with **200+ NIST 800-53 checks**, ZIP/MANIFEST deliverables, and a small **AI/Bedrock** category (invocation logging, guardrails, custom-model CMK).

It is a **cloud posture sensor**, not an agent runtime. This lab remains the governance / promote / trace spine; the collector feeds the multi-cloud signal bus and the evidence lake.

---

## Capability fit

| Collector capability | Lab twin today | Incorporate how |
|---|---|---|
| Multi-cloud collect (IAM, network, storage, …) | Board 7 investigation bus (conceptual); AWS teaching lab only | Adapter: demo / real run → normalize findings |
| PASS/FAIL/N-A per NIST control | OPA/CCM verdicts; SCF bindings | Map finding.controls[] → SCF → SOC2/FedRAMP via `scf_mapper` |
| `assessment.json` + CSV + MANIFEST + ZIP | Hashed evidence packs | Ingest ZIP → evidence lake object + sha256 + git_commit metadata |
| Auditor rationale / assessor_note | Assessor language in boards/wiki | Keep columns; attach to control board rows |
| AI/Bedrock category | Agent gateway / Stage 5 / HF traces | Merge as **cloud AI estate** signals beside agent packs |
| Host/OS hardening | Not covered | Optional sandbox/host profile for agent runners |
| Demo mode (no creds) | Offline-first lab ethos | Default teaching path |

---

## Where it sits next to the governance agent

```text
Posture collector (cloud/OS)
        ↓ assessment.json / ZIP
  practice/cloudgrc_adapter  →  normalize Finding
        ↓
  evidence lake + control board
        ↓
  scf_mapper (800-53 → SCF → SOC2 / FedRAMP / ISO 42001 / AI RMF / KSI / CR26 / AIUC-1)
        ↓
  Trust Center / funnel / CCM / human decision

Governance agent plane (parallel):
  traces · MCP allowlist · pin-and-promote · sandbox deny
```

## Related

- [[multicloud-agents-control-planes]] · [[scf-framework-mappings]] · [[evidence-lake]] · [[trust-center]] · [[grc-pipeline-alignment]]
