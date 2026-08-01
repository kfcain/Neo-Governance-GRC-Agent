# GRC Recovery Lab Bridge

Prior agent: **GRC engineering concepts** · branch `cursor/grc-recovery-lab-3ebd`

## Already built

- Terraform compliant/broken targets
- Domain packs + CCM evaluators
- FedRAMP 20x lifecycle (SCP → IaC → runtime → threat → evidence)
- SCF assess-once hub mapping
- OWASP/ATT&CK-informed kill chains
- Explicitly **out of scope then**: AI agent swarm

## Gap this lab fills

Add the AI estate as another domain pack:

- `ai-tracing`, `ai-redaction`, `mcp-allowlist`, `eval-gate` controls
- Spans as evidence sources alongside AWS Config / CloudTrail
- Overlay bindings to AI RMF / 42001 / AI Act beside SOC2/ISO/NIST

## Integration move

Copy control YAMLs from `practice/controls/` into grc-lab domain packs; register detectors in the CLI `scan|test|evidence` flow.
