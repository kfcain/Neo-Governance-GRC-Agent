# Shadow AI and MCP Risk

Shadow AI = unsanctioned models, plugins, or MCP servers outside the governed gateway.

## Attack / failure surface

1. Sensitive prompts leaving the trust boundary
2. MCP tools with over-broad filesystem/API access
3. Untracked agents changing production state
4. Retrieval from unauthorized corpora (RAG tenancy break)
5. Missing traces → no audit path after an incident

## Controls

- Enterprise AI gateway with authn/authz + DLP
- MCP allowlist + schema validation + least privilege
- Inventory (MAP) of models/tools refreshed continuously
- [[agent-tracing-as-evidence]] mandatory for production agents
- Zero Trust: never trust a tool call by default (Zscaler narrative)

## Demo story (Zscaler-shaped)

Show: unsanctioned ChatGPT paste of customer data vs gateway-blocked + alert + evidence pack bound to DLP + AI policy controls.
