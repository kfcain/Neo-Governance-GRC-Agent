# Secure Configuration Guide

**Version:** 1.1.0  
**Updated:** 2026-08-01T12:00:00Z

Customers obtain the Secure Configuration Guide from the Trust Center (machine-readable JSON) and rendered/scg.md in this repository. Package instructions are also referenced from the Certification Package Overview.

## Admin Account Lifecycle

- Access: Access top-level administrative accounts only through the workforce SSO IdP (AST-IDP). Require MFA. Do not create long-lived local passwords for neo-org-admin.
- Configure: Assign the neo-org-admin role only to named break-glass and compliance owners. Privileged operators receive neo-priv-* roles with least privilege.
- Operate: Use short sessions (max 8 hours). Idle timeout is 15 minutes. All admin actions write audit evidence to the evidence lake.
- Decommission: Disable the IdP user, revoke sessions, remove neo-org-admin / neo-priv-* assignments, and record a change record with evidence of revocation.
- Top-level admin name: `neo-org-admin`
- Privileged name pattern: `neo-priv-*`

## Settings

- `SCG-IDP-MFA` **MFA required for all workforce accounts** — default `True` (role=top-level-admin; scope=AST-IDP, PLT-AWS-USE1)
  - Implication: Disabling MFA allows account takeover of administrative and privileged operators.
- `SCG-IDP-SESSION` **Maximum SSO session length (hours)** — default `8` (role=top-level-admin; scope=AST-IDP)
  - Implication: Longer sessions increase the window for stolen session tokens.
- `SCG-IDP-IDLE` **Idle timeout (minutes)** — default `10` (role=privileged; scope=AST-IDP)
  - Implication: Long idle windows leave unattended admin consoles active.
- `SCG-API-TLS` **API minimum TLS version** — default `1.2` (role=privileged; scope=AST-API)
  - Implication: TLS below 1.2 weakens confidentiality of customer and evidence traffic.
- `SCG-LAKE-PUBLIC` **Evidence lake public access block** — default `True` (role=top-level-admin; scope=AST-EVIDENCE-LAKE)
  - Implication: Public access to the evidence lake can expose compliance and customer artifacts.
- `SCG-AGENT-PIN` **Disallow floating latest agent tags** — default `False` (role=privileged; scope=AST-AGENT-RUNTIME)
  - Implication: Floating latest tags break provenance and pin-and-promote accountability.
- `SCG-CI-ALIGN` **Fail CI on open material doc/system misalignment** — default `True` (role=privileged; scope=AST-CI-GATES)
  - Implication: Without this gate, system changes can ship without SDR/SCG updates required by CR26 persistence rules.

## Release History

- `1.1.0` @ 2026-08-01T12:00:00Z — Reduce idle timeout secure default from 15 to 10 minutes for top-level and privileged sessions. (change CHG-2026-08-01-002)
- `1.0.0` @ 2026-08-01T00:00:00Z — Initial secure defaults for IdP, API TLS, evidence lake, agent pinning, and CI alignment gate. (change CHG-2026-08-01-001)
