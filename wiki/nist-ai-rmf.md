# NIST AI RMF

Four functions: **GOVERN · MAP · MEASURE · MANAGE** (NIST AI 100-1).

## Engineering hooks

| Function | Agent/trace hook |
|---|---|
| GOVERN | Roles for who can deploy agents; redaction ownership at collector |
| MAP | Inventory models, tools, MCP servers, data classes |
| MEASURE | Eval harnesses, span coverage, PII leak tests |
| MANAGE | Kill switches, allowlists, incident playbooks, CAPA from failed packs |

Use with [[otel-openllmetry-audit-trails]] so MEASURE is continuous, not quarterly.

## How this lab binds it

SCF crosswalk: `general-nist-100-1-ai-rmf`.

```text
CTRL-* → SCF hubs (incl. AAT-*, GOV-05, …) → AI RMF subcategory IDs
         e.g. GOVERN 1.5, MEASURE 2.4, MANAGE 4.1
```

Generated bindings live in `mappings/framework-satisfaction.json` under `NIST_AI_RMF_100_1`.

Typical lab coverage:

| Lab control | AI RMF themes (via hubs) |
|---|---|
| CTRL-AI-TRACE-001 | MEASURE / MANAGE post-deployment monitoring |
| CTRL-AI-PROMOTE-001 | MEASURE TEVV + MANAGE update |
| CTRL-CCM-OVERSIGHT-001 | GOVERN + MEASURE performance |
| CTRL-TPRM-MODEL-CHANGE-001 | MAP risk + MANAGE third parties |

Design with the RMF; certify the management system with [[iso-42001-aims]]; attest agent controls with [[aiuc-1]]. Full table: [[scf-framework-mappings]].
