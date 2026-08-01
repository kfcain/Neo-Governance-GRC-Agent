# AI Governance Spine

One shared spine for AI risk, expressed three ways:

| Layer | Artifact |
|---|---|
| Law / regulation | [[eu-ai-act-obligations]] |
| Management system | [[iso-42001-aims]] |
| Risk practice | [[nist-ai-rmf]] |
| Engineering implementation | [[controls-as-code]] + [[agent-tracing-as-evidence]] + [[eval-gates-as-controls]] |

## Design rule

Map every engineering control upward to at least one RMF function and one management-system clause. If you cannot, it is probably a feature, not a control.

## GenAI-specific deltas (NIST-AI-600-1 flavor)

- Prompt injection / tool abuse
- Training/inference data leakage
- Hallucination → harmful action via tools
- Shadow AI / unsanctioned MCP
- Overreliance without human oversight

Zscaler field motion sells these risks; Plaid GRC Eng instruments them.
