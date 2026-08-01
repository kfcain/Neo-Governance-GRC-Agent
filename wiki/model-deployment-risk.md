# Model Deployment Risk (Security, Hallucination, Modality, Escalation)

How TPRM decisions constrain **what you may deploy**, and what you must monitor after deploy.

## Deployment gates (before prod)

| Gate | Question | Fail → |
|---|---|---|
| Inventory | Is the model/provider in the approved AIBOM? | Block deploy |
| Contract | No-train / residency / subprocessors signed? | Block or pilot-only |
| Security | Authn to gateway, DLP, tool allowlist, redaction? | Block |
| Eval | Safety + hallucination + modality tests pass baseline? | Block |
| Oversight | Human-in-loop defined for autonomy level? | Block |
| Logging | Trace/spans meet [[agent-tracing-as-evidence]]? | Block |

## Security effects

- **Data path**: prompts, retrieval chunks, tool args may leave your boundary to a 3P/4P.
- **Identity**: non-human identities for agents need least privilege ([[controls-as-code]]).
- **Tool/MCP abuse**: hallucination + tools = confident wrong action (high severity).
- **Supply chain**: compromised MCP or model host = remote influence on decisions.
- **Shadow AI**: bypasses every gate above — see [[shadow-ai-and-mcp-risk]].

## Hallucination as a risk class (not a UX bug)

| Pattern | Escalation |
|---|---|
| Wrong citation in draft email | Low — human review catches |
| Wrong access-revoke recommendation executed by tool | High — autonomy + hallucination |
| Fabricated vendor "SOC2" in TPRM agent summary | High — poisons risk decisions |
| Multimodal misread of ID document | Critical — modality + identity |

Control pattern: **eval gates + autonomy caps + mandatory oversight** for high-impact actions. See [[eval-gates-as-controls]].

## Modality

| Modality | Extra TPRM asks |
|---|---|
| Text | Prompt retention, training opt-out |
| Image / video | Biometric/PII in pixels; storage of uploads |
| Audio | Voiceprints; call recording law |
| Multimodal | Cross-modal leakage; larger blast radius on one prompt |
| Tool-augmented | Not a modality but multiplies all of the above |

Changing modality = **reassessment trigger**, same as adding a subprocessor.

## Escalation matrix (reopen TPRM)

Trigger reassessment **off-cycle** when any of:

1. Model or provider change (including silent channel update)
2. New AI subprocessor / MCP connector
3. Autonomy increase (draft → act)
4. New modality enabled
5. Hallucination/safety eval regression beyond threshold
6. Security incident or suspected data leakage
7. Regulatory classification change (e.g., high-risk under AI Act)
8. Residual risk score → High/Critical

Escalation path (lab default):

```
detector/signal → finding (Dynamo/S3) → owner (TPM queue) →
  approve_with_conditions | pause_feature | kill_switch | offboard
```

## Residual risk statement (template)

> We accept residual hallucination risk on **draft-only** text summarization for vendor X model Y, mitigated by human send-gate, eval harness Z (pass@k ≥ threshold), and no tool calling. Autonomy increase requires new TPRM packet.

## Practice

Run `python3 -m practice.tprm assess` — compares declared AIBOM to observed gateway telemetry and emits a **Vendor Risk Packet**.
