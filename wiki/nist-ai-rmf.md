# NIST AI RMF

Four functions: **GOVERN · MAP · MEASURE · MANAGE**.

## Engineering hooks

| Function | Agent/trace hook |
|---|---|
| GOVERN | Roles for who can deploy agents; redaction ownership at collector |
| MAP | Inventory models, tools, MCP servers, data classes |
| MEASURE | Eval harnesses, span coverage, PII leak tests |
| MANAGE | Kill switches, allowlists, incident playbooks, CAPA from failed packs |

Use with [[otel-openllmetry-audit-trails]] so MEASURE is continuous, not quarterly.
