# Security Decision Record

CPO URI: `https://example.com/neo-grc/package/cpo/cpo.json`

## FedRAMP Requirements

### SDR-CSO-FRR — Implemented
- Implementation: This Security Decision Record is maintained as machine-readable JSON under package/sdr with human-readable render under rendered/sdr.md. Each applicable FRR and KSI entry includes implementation, verification, and validation statements.
- Verification/Validation: tools/cr26_docctl.py validate-package confirms required SDR fields and scope ID references.

### SDR-CSO-MTD — Implemented
- Implementation: Package metadata envelopes record version, lastUpdated, and sourceOfUpdate for SDR, CPO, SCG, and scope.
- Verification/Validation: validate-package checks metadata envelopes and content hashes.

### SCG-CSO-RSC — Implemented
- Implementation: Secure Configuration Guide covers top-level admin lifecycle and security-related settings for SSO, API, evidence lake, CI gates, Trust Center, and agent runtime.
- Verification/Validation: SCG settings are compared to fixtures/system values by alignment-system-docs.

### SCG-ENH-VRH — Implemented
- Implementation: SCG releaseHistory records every secure-default change with version, timestamp, setting IDs, and change record ID.
- Implementation: SCG v1.1.0 records idle timeout change via releaseHistory and CHG-2026-08-01-002.
- Verification/Validation: Git history of package/scg/scg.json plus releaseHistory provide the release trail.

### CPO-CSO-OVR — Implemented
- Implementation: Certification Package Overview summarizes the offering, contacts, third parties, and Minimum Assessment Scope IDs that resolve through scope/inventory.json.
- Verification/Validation: CPO scope references are validated against the inventory.

### CPO-CSX-CPM — Implemented
- Implementation: Class B package persistence is automated: CI gates on every material change, monthly Trust Center refresh, and change records that close only when docs and system hashes align.
- Verification/Validation: alignment-system-docs and change-ledger checks run in CI.

### MAS-CSO-IIR — Implemented
- Implementation: Information resources are inventoried in scope/inventory.json and referenced from the CPO minimumAssessmentScope block.
- Verification/Validation: validate-scope verifies IR IDs and asset bindings.

## Key Security Indicators

### KSI-IAM — Implemented
- SSO MFA, named admin roles, and pin-and-promote for agents demonstrate identity and access measures on AST-IDP and AST-AGENT-RUNTIME.
- Persistent cycle: Weekly automated comparison of live/fixture IdP settings to SCG; evidence hashed into the lake.

### KSI-CMT — Implemented
- Change management uses CR26 change records that bind system path hashes to package document versions and requirement IDs. CI fails if material system changes lack a closed or in-progress change record.
- Persistent cycle: Every pull request and every closed change record.

### KSI-MLA — Implemented
- Monitoring and logging persist agent traces and control evaluations as hashed evidence (AST-EVIDENCE-LAKE) with Trust Center visibility.
- Persistent cycle: Continuous write on evaluation events; monthly Trust Center rollup.

