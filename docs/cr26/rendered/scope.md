# Minimum Assessment Scope

**Service:** NEO-GRC  
**Version:** 1.0.0  
**Class:** B (20x)  
**Updated:** 2026-08-01T00:00:00Z

Authorization boundary covers the SaaS control plane, evidence lake, CI policy gates, and Trust Center export in AWS us-east-1. Customer tenancy data stays encrypted at rest. Out of boundary: customer identity IdP and public CDN edge.

## Platforms

- `PLT-AWS-USE1` — Amazon Web Services (us-east-1) (primary)
- `PLT-GHA` — GitHub Actions (supporting)

## Assets

- `AST-API` — Neo Control Plane API on `PLT-AWS-USE1` (inBoundary=True)
- `AST-EVIDENCE-LAKE` — Evidence Lake (S3) on `PLT-AWS-USE1` (inBoundary=True)
- `AST-IDP` — Workforce Identity (SSO) on `PLT-AWS-USE1` (inBoundary=True)
- `AST-CI-GATES` — CI Policy Gates on `PLT-GHA` (inBoundary=True)
- `AST-TRUST-CENTER` — Public Trust Center Export on `PLT-AWS-USE1` (inBoundary=True)
- `AST-AGENT-RUNTIME` — Governed Agent Runtime on `PLT-AWS-USE1` (inBoundary=True)

## Information Resources

- `IR-CUSTOMER-TENANT` — Customer tenant records [customer-data]
- `IR-ADMIN-CREDS` — Administrative credentials and session tokens [credentials]
- `IR-EVIDENCE-OBJECTS` — Hashed compliance evidence objects [evidence]
- `IR-AGENT-TRACES` — Agent decision traces [logs]

## Information Flows

- `FLOW-API-EVIDENCE` — AST-API → AST-EVIDENCE-LAKE (encrypted)
- `FLOW-IDP-API` — AST-IDP → AST-API (encrypted)
- `FLOW-CI-API` — AST-CI-GATES → AST-API (encrypted)
- `FLOW-AGENT-LAKE` — AST-AGENT-RUNTIME → AST-EVIDENCE-LAKE (encrypted)
- `FLOW-LAKE-TRUST` — AST-EVIDENCE-LAKE → AST-TRUST-CENTER (encrypted)
