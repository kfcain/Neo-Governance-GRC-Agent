# FedRAMP 20x and Key Security Indicators

FedRAMP 20x replaces document theater with continuous, machine-readable validation of security outcomes (KSIs).

**CR26 (Consolidated Rules for 2026)** is the umbrella ruleset that brings 20x requirements together with reset Rev5 review expectations (mandatory timeline into 2027). Map KSIs as *outcomes*; map SCF / 800-53 as *control vocabulary*; satisfy both with the same lab detectors and evidence packs.

See [[scf-framework-mappings]] for SOC2 · 800-53 · FedRAMP · KSI · CR26 bindings via the SCF API.

## Engineering stack that matches 20x

1. **Prevent** — org SCPs / guardrails
2. **Pre-deploy** — IaC + OPA/cfn-guard in CI
3. **Runtime CCM** — continuous detectors
4. **Threat** — GuardDuty/Security Hub-class signal
5. **Evidence** — regenerable machine-readable packs (OSCAL-shaped)

## AI systems under 20x thinking

Treat agent platforms as cloud services with KSIs such as:

- All privileged tool calls traced and retained → `KSI-Logging-Continuous` / CTRL-AI-TRACE-001
- Secrets never appear in plaintext spans → `KSI-DataProtection` / CTRL-AI-REDACT-001
- Human approval required for high-risk actions → `KSI-Change-Continuous` / CTRL-AI-PROMOTE-001
- Model/tool inventory is complete and current → TPRM / AIBOM controls
- Least privilege on MCP/tools → `KSI-LeastPrivilege` / CTRL-AI-TOOL-RISK-001

## Lab map command

```bash
PYTHONPATH=. python3 -m practice.scf_mapper map --offline
```

See prior lab doc bridge: [[grc-recovery-lab-bridge]].
