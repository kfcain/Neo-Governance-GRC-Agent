# CloudGRC collector — incorporation map

Upstream: [networkbm/Cloud-GRC-tool](https://github.com/networkbm/Cloud-GRC-tool) (CloudGRC)

Multi-cloud **read-only** evidence collector (AWS · Azure · GCP · host/OS) with **200+ NIST 800-53 checks**, ZIP/MANIFEST deliverables, and a small **AI/Bedrock** category (invocation logging, guardrails, custom-model CMK).

It is a **cloud posture sensor**, not an agent runtime. Our lab remains the governance / promote / trace spine; CloudGRC feeds the multi-cloud signal bus.

---

## Capability fit

| CloudGRC capability | Lab twin today | Incorporate how |
|---|---|---|
| Multi-cloud collect (IAM, network, storage, …) | Board 7 investigation bus (conceptual); AWS teaching lab only | Adapter: `cloudgrc --demo` / real run → normalize findings |
| PASS/FAIL/N-A per NIST control | OPA/CCM verdicts; SCF bindings | Map finding.controls[] → SCF → SOC2/FedRAMP via `scf_mapper` |
| `assessment.json` + CSV + MANIFEST + ZIP | Hashed evidence packs | Ingest ZIP → evidence pack + sha256 + git_commit metadata |
| Auditor rationale / assessor_note | Assessor language in boards/wiki | Keep columns; attach to control board rows |
| AI/Bedrock category | Agent gateway / Stage 5 / HF traces | Merge as **cloud AI estate** signals beside agent packs |
| Host/OS hardening | Not covered | Optional sandbox/host profile for agent runners |
| Demo mode (no creds) | Offline-first lab ethos | Default teaching path |

---

## Where it sits next to the governance agent

```text
CloudGRC (cloud/OS posture)
        ↓ assessment.json / ZIP
  practice/cloudgrc_adapter  →  normalize Finding
        ↓
  control board + evidence pack (hash)
        ↓
  scf_mapper (800-53 → SCF → SOC2 / FedRAMP / KSI / CR26)
        ↓
  funnel / CCM / human decision

Governance agent plane (parallel):
  traces · MCP allowlist · pin-and-promote · sandbox deny
```

Do **not** merge CloudGRC into the agent runtime. Keep it as a **connector** that emits findings our spine already knows how to hash, bind, and decide.

---

## Highest-leverage next builds

1. **`practice/cloudgrc_adapter`** — `--demo` ZIP → lab evidence pack + NIST family rollup on control board  
2. **Bedrock/AI category bridge** — map invocation logging / guardrails checks → CTRL-AI-TRACE / AIBOM / TPRM  
3. **Finding schema** — align with common fields (`resource`, `controls[]`, `verdict`, `rationale`, `cloud`) so Azure/GCP land on board 7 without new taxonomies  
4. **SCF expand** — each FAIL’s 800-53 IDs through `practice.scf_mapper` for SOC2/FedRAMP reporting  
5. **Optional host profile** — harden agent-job VMs (FIPS/SSH) as sandbox prerequisites

---

## What not to copy wholesale

- Replacing our agent promote / trace / MCP story with cloud CSPM alone  
- Vendoring the full collector into the lab (shallow clone under `research/upstream/` or call as external CLI)  
- Treating demo JSON as production ConMon without credentialed runs + sanitized public copies  

---

## Related

- [[multicloud-agents-control-planes]] · [[scf-framework-mappings]] · [[grc-pipeline-alignment]] · [[upstream-capability-map]] · [[aws-lab-environment]]
